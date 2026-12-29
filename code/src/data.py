"""Data loading, cleaning, the two-phase split, labels, player groups and caching (Section III).

The definitions reproduce the exploratory data analysis (v0.2) for the `test` phase. Every quantity of a phase is derived
from that phase's history only:

    phase  history                 target window
    val    day <  val_start        [val_start, test_start)
    test   day <  test_start       [test_start, T]

Cached files (reviews and games in <cache>/full or smoke, the phase files in <cache>/<candidate rule>/full or smoke):
    reviews.npz                 cleaned reviews (user, app, day, rec, hours), latest review per pair
    games.parquet               catalog: app_id, release_day, n_tags, tags
    phase_<p>_items.parquet     item universe of the phase (= candidate games, config candidate_rule) and its labels
    phase_<p>_users.parquet     eligible players, measures, groups, target-window counts
    phase_<p>_X.npz             training matrix: history positives of players with >= 5 history reviews
    phase_<p>_seen.npz          eligible x items: games reviewed in the history (removed from candidates)
    phase_<p>_gt.npz            eligible x items: target-window positives on candidate games
    phase_<p>_meta.json         dates and counts
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp

from src.common import cache_dir, phase_cache_dir, resolve, rule_cache_dir

EPOCH = pd.Timestamp("1970-01-01")
NO_DATE = np.int32(2**31 - 1)  # missing / invalid release date: never new


def to_day(ts):
    return int((pd.Timestamp(ts) - EPOCH).days)


def from_day(d):
    return (EPOCH + pd.Timedelta(days=int(d))).date()


def savez_atomic(path, **arrays):
    """An interrupted run must not leave a damaged cache file."""
    tmp = path.with_name(path.stem + ".tmp.npz")
    np.savez(tmp, **arrays)
    tmp.replace(path)


def user_hash_keep(user, mod):
    """Deterministic ~1/mod sample of players by a multiplicative hash of user_id (smoke test)."""
    h = (user.astype(np.uint64) * np.uint64(0x9E3779B97F4A7C15)) >> np.uint64(33)
    return (h % np.uint64(mod)) == 0


# ----------------------------------------------------------------------------------------------
# raw data -> cache
# ----------------------------------------------------------------------------------------------
def load_reviews(cfg, smoke, log=print):
    """Cleaned reviews as a dict of numpy arrays; built once from the CSV, then read from cache."""
    full = cache_dir(cfg, False) / "reviews.npz"
    if not full.exists():
        _build_reviews(cfg, full, log)
    if not smoke:
        z = np.load(full)
        return {k: z[k] for k in z.files}
    small = cache_dir(cfg, True) / "reviews.npz"
    if not small.exists():
        z = np.load(full)
        keep = user_hash_keep(z["user"], cfg["smoke"]["user_mod"])
        savez_atomic(small, **{k: z[k][keep] for k in ("user", "app", "day", "rec", "hours")})
        log(f"smoke sample: {int(keep.sum()):,} of {len(keep):,} reviews")
    z = np.load(small)
    return {k: z[k] for k in z.files}


def _build_reviews(cfg, out, log):
    import pyarrow as pa
    import pyarrow.csv as pv

    path = resolve(cfg, "data") / "recommendations.csv"
    log(f"reading {path} (streaming, typed columns)")
    conv = pv.ConvertOptions(
        include_columns=["user_id", "app_id", "date", "is_recommended", "hours"],
        column_types={"user_id": pa.int32(), "app_id": pa.int32(), "date": pa.date32(),
                      "is_recommended": pa.bool_(), "hours": pa.float32()})
    reader = pv.open_csv(path, read_options=pv.ReadOptions(block_size=64 << 20), convert_options=conv)
    parts = {k: [] for k in ("user", "app", "day", "rec", "hours")}
    n_bad_date = n_hours_na = 0
    for b in reader:
        d = b.column("date")
        n_bad_date += d.null_count
        h = b.column("hours")
        n_hours_na += h.null_count
        parts["user"].append(b.column("user_id").to_numpy())
        parts["app"].append(b.column("app_id").to_numpy())
        parts["day"].append(d.cast(pa.int32()).fill_null(NO_DATE).to_numpy())
        parts["rec"].append(b.column("is_recommended").fill_null(False).to_numpy(zero_copy_only=False))
        parts["hours"].append(h.fill_null(0).to_numpy())
    R = {k: np.concatenate(v) for k, v in parts.items()}
    del parts
    n_raw = len(R["user"])
    ok = R["day"] != NO_DATE
    R = {k: v[ok] for k, v in R.items()}
    assert R["app"].max() < 2**22 and R["app"].min() >= 0
    # latest review of a (player, game) pair; equal dates keep the later row of the file
    key = (R["user"].astype(np.int64) << 22) | R["app"].astype(np.int64)
    order = np.lexsort((R["day"], key))
    ks = key[order]
    last = np.ones(len(ks), bool)
    last[:-1] = ks[:-1] != ks[1:]
    keep = np.sort(order[last])
    del key, order, ks, last
    n_dup = len(R["user"]) - len(keep)
    R = {k: v[keep] for k, v in R.items()}
    savez_atomic(out, **R)
    info = {"raw_reviews": int(n_raw), "bad_dates": int(n_bad_date), "hours_missing": int(n_hours_na),
            "duplicate_pairs_removed": int(n_dup), "clean_reviews": int(len(R["user"]))}
    (out.parent / "reviews_info.json").write_text(json.dumps(info, indent=2))
    log(f"reviews cached: {info}")


def load_games(cfg, log=print):
    """Catalog in the order of games.csv, with release day and tag lists."""
    out = cache_dir(cfg, False) / "games.parquet"
    if out.exists():
        return pd.read_parquet(out)
    d = resolve(cfg, "data")
    games = pd.read_csv(d / "games.csv", usecols=["app_id", "date_release"])
    rel = pd.to_datetime(games["date_release"], errors="coerce")
    games["release_day"] = np.where(rel.isna(), NO_DATE, (rel - EPOCH).dt.days.fillna(0)).astype(np.int32)
    meta = pd.read_json(d / "games_metadata.json", lines=True)[["app_id", "tags"]]
    meta["tags"] = meta["tags"].apply(lambda t: list(t) if isinstance(t, (list, tuple, np.ndarray)) else [])
    games = games.merge(meta, on="app_id", how="left")
    games["tags"] = games["tags"].apply(lambda t: list(t) if isinstance(t, (list, tuple, np.ndarray)) else [])
    games["n_tags"] = games["tags"].str.len().astype(np.int32)
    games = games[["app_id", "release_day", "n_tags", "tags"]]
    games.to_parquet(out.with_suffix(".tmp"))
    out.with_suffix(".tmp").replace(out)
    log(f"games cached: {len(games):,}")
    return games


def bounds(cfg, day_max):
    T = EPOCH + pd.Timedelta(days=int(day_max))
    test_start = T - pd.DateOffset(months=cfg["split"]["test_months"])
    val_start = test_start - pd.DateOffset(months=cfg["split"]["val_months"])
    return T, val_start, test_start


def phase_dates(cfg, phase, day_max):
    T, val_start, test_start = bounds(cfg, day_max)
    if phase == "val":
        hist_end, win_end_excl = val_start, test_start
    elif phase == "test":
        hist_end, win_end_excl = test_start, T + pd.Timedelta(days=1)
    else:
        raise ValueError(phase)
    return {"T": T, "val_start": val_start, "test_start": test_start,
            "hist_end": hist_end, "win_end_excl": win_end_excl}


# ----------------------------------------------------------------------------------------------
# phase construction
# ----------------------------------------------------------------------------------------------
def derive_history(cfg, H, games, hist_end, win_end_excl, log=print):
    """Every item-side quantity from the history H only (popularity, ratios, head/niche/new, universe).

    H: dict of arrays (user, app, day, rec, pos) restricted to day < hist_end.
    """
    assert H["day"].max() < to_day(hist_end), "history contains data from the target window"
    G = cfg["games"]
    n_app = int(max(H["app"].max(), games.app_id.max())) + 1
    pop_all = np.bincount(H["app"], minlength=n_app).astype(np.float64)
    rec_all = np.bincount(H["app"], weights=H["rec"].astype(np.float64), minlength=n_app)

    # catalog frame in games.csv order, as in the exploratory data analysis
    g = games.set_index("app_id")[["release_day", "n_tags"]].copy()
    g["pop"] = pop_all[g.index.values]
    with np.errstate(invalid="ignore", divide="ignore"):
        g["pos_ratio"] = np.where(g["pop"] > 0, rec_all[g.index.values] / g["pop"].values, np.nan)
    seen = g[g["pop"] > 0].sort_values("pop", ascending=False)
    n_head = int(np.ceil(G["head_share"] * len(seen)))
    g["is_head"] = g.index.isin(seen.index[:n_head])
    g["is_niche"] = (~g["is_head"]) & (g["pop"] >= G["niche_min_pop"]) & (g["pos_ratio"] >= G["niche_min_pos_ratio"])
    he, we = to_day(hist_end), to_day(win_end_excl)
    rd, nt = g["release_day"].values, g["n_tags"].values
    valid = rd != NO_DATE
    g["is_cold"] = valid & (rd >= he) & (rd < we) & (nt >= G["min_tags_new"])
    g["is_warm"] = valid & (rd < he) & (rd >= he - G["new_days"]) & (nt >= G["min_tags_new"])
    g["is_new"] = g["is_cold"] | g["is_warm"]
    # strict cold-new: cold-new games with no review at all in this phase's history
    g["is_coldstrict"] = g["is_cold"] & (g["pop"] == 0)
    g["is_target"] = g["is_niche"] | g["is_new"]
    g["in_ease"] = g["pop"] >= G["ease_min_pop"]
    # candidate universe (III-G)
    if cfg["candidate_rule"] == "reviewed_or_new":  # >= 1 history review, or a new game (>= 3 tags)
        g["in_universe"] = (g["pop"] > 0) | g["is_new"]
    elif cfg["candidate_rule"] == "all_released":  # >= 1 history review, or released by the window end with >= 3 tags
        g["in_universe"] = (g["pop"] > 0) | (valid & (rd < we) & (nt >= G["min_tags_new"]))
    else:
        raise ValueError(cfg["candidate_rule"])
    non_catalog = np.setdiff1d(np.flatnonzero(pop_all > 0), g.index.values)
    stats = {
        "games_with_history": int(len(seen)), "head_games": n_head,
        "head_share_of_history_reviews": float(seen["pop"].iloc[:n_head].sum() / seen["pop"].sum()),
        "pop_of_head_cutoff_game": float(seen["pop"].iloc[n_head - 1]),
        "niche_games": int(g.is_niche.sum()), "cold_new": int(g.is_cold.sum()), "warm_new": int(g.is_warm.sum()),
        "ease_games": int(g.in_ease.sum()), "universe_games": int(g.in_universe.sum()),
        "cold_new_with_history_reviews": int((g.is_cold & (g["pop"] > 0)).sum()),
        "cold_new_strict": int(g.is_coldstrict.sum()),
        "cold_new_in_ease": int((g.is_cold & g.in_ease).sum()),
        "cold_new_head": int((g.is_cold & g.is_head).sum()),
        "cold_new_niche": int((g.is_cold & g.is_niche).sum()),
        "history_games_not_in_catalog": int(len(non_catalog)),
        "history_reviews_on_games_not_in_catalog": int(pop_all[non_catalog].sum()),
    }
    items = g[g["in_universe"]].sort_index().reset_index()
    items["pop"] = items["pop"].astype(np.int64)
    # normalized popularity for re-ranking and ARP (Eq. 2); pop 0 -> 0
    items["p_hat"] = np.log1p(items["pop"]) / np.log1p(items["pop"].max())
    # popularity groups H / M / T for miscalibration (Abdollahpouri et al. 2021):
    # sort by pop (ties by app_id); H = most popular games holding 20% of history reviews,
    # T = least popular games holding 20% (games with pop 0 belong to T), M = the rest.
    share = cfg["eval"]["calibration_share"]
    order = np.lexsort((items["app_id"].values, -items["pop"].values))
    p = items["pop"].values[order].astype(np.float64)
    tot = p.sum()
    before_top = np.cumsum(p) - p
    after_bottom = (np.cumsum(p[::-1]) - p[::-1])[::-1]
    cls = np.ones(len(p), np.int8)
    cls[after_bottom < share * tot] = 2
    cls[before_top < share * tot] = 0
    cal = np.empty(len(p), np.int8)
    cal[order] = cls
    items["cal_class"] = cal
    items = items.drop(columns=["in_universe"])
    return items, stats


def strict_percentile(x):
    """F of the re-ranking and the slots: share of all values that are strictly lower (the lowest value gets 0)."""
    return np.searchsorted(np.sort(x), x, side="left") / len(x)


def build_phase(cfg, phase, smoke, log=print, R=None, games=None, out_dir=None):
    cdir = Path(out_dir) if out_dir else phase_cache_dir(cfg, smoke)
    cdir.mkdir(parents=True, exist_ok=True)
    R = R if R is not None else load_reviews(cfg, smoke, log)
    games = games if games is not None else load_games(cfg, log)
    D = phase_dates(cfg, phase, R["day"].max())
    he, we = to_day(D["hist_end"]), to_day(D["win_end_excl"])
    log(f"[{phase}] history < {D['hist_end'].date()}, window [{D['hist_end'].date()}, "
        f"{(D['win_end_excl'] - pd.Timedelta(days=1)).date()}]")
    pos = R["rec"] & (R["hours"] >= cfg["labels"]["pos_hours"])
    hmask = R["day"] < he
    H = {"user": R["user"][hmask], "app": R["app"][hmask], "day": R["day"][hmask],
         "rec": R["rec"][hmask], "pos": pos[hmask]}
    wmask = (R["day"] >= he) & (R["day"] < we) & pos
    W = {"user": R["user"][wmask], "app": R["app"][wmask]}
    del hmask, wmask, pos

    items, istats = derive_history(cfg, H, games, D["hist_end"], D["win_end_excl"], log)
    n_items = len(items)
    n_app = int(max(R["app"].max(), games.app_id.max())) + 1
    app2idx = np.full(n_app, -1, np.int32)
    app2idx[items.app_id.values] = np.arange(n_items, dtype=np.int32)
    niche_app = np.zeros(n_app, bool)
    niche_app[items.app_id.values[items.is_niche.values]] = True

    # ---------- training matrix: positives of players with >= train_min history reviews ----------
    n_user = int(R["user"].max()) + 1
    n_hist = np.bincount(H["user"], minlength=n_user)
    train_users = np.flatnonzero(n_hist >= cfg["players"]["train_min"]).astype(np.int32)
    user2row = np.full(n_user, -1, np.int32)
    user2row[train_users] = np.arange(len(train_users), dtype=np.int32)
    m = H["pos"] & (user2row[H["user"]] >= 0) & (app2idx[H["app"]] >= 0)
    rows, cols, days = user2row[H["user"][m]], app2idx[H["app"][m]], H["day"][m]
    X = sp.csr_matrix((np.ones(len(rows), np.float32), (rows, cols)), shape=(len(train_users), n_items))
    X.sum_duplicates()
    assert X.data.max() == 1
    items["mostpop"] = np.bincount(cols, minlength=n_items).astype(np.int64)
    for Wd in sorted(set(cfg["grids"]["RecentPop"]["values"]) | set(cfg["smoke"]["grids"]["RecentPop"])):
        items[f"recent_{Wd}"] = np.bincount(cols[days >= he - Wd], minlength=n_items).astype(np.int64)
    del rows, cols, days, m

    # ---------- eligible players ----------
    win_pos_users = np.unique(W["user"])
    elig = win_pos_users[n_hist[win_pos_users] >= cfg["players"]["elig_min"]].astype(np.int32)
    elig_row = np.full(n_user, -1, np.int32)
    elig_row[elig] = np.arange(len(elig), dtype=np.int32)
    u = pd.DataFrame({"user_id": elig, "train_row": user2row[elig], "n": n_hist[elig]})
    assert (u.train_row >= 0).all()

    # history of eligible players
    em = elig_row[H["user"]] >= 0
    eu, ea, ed, ep = elig_row[H["user"][em]], H["app"][em], H["day"][em], H["pos"][em]
    # active months in the last 12 months of the history
    t12 = to_day(D["hist_end"] - pd.DateOffset(months=cfg["explorer"]["window_months"]))
    days_all = np.arange(int(ed.min()), he)
    dt = EPOCH + pd.to_timedelta(days_all, unit="D")
    ym_lut = (dt.year * 12 + dt.month).values.astype(np.int32)
    k = ed >= t12
    ym = ym_lut[ed[k] - days_all[0]]
    pairs = np.unique(eu[k].astype(np.int64) * 100000 + ym)
    u["active_months"] = np.bincount((pairs // 100000).astype(np.int64), minlength=len(elig))
    # niche share NR_u of the player's history positives
    npos = np.bincount(eu[ep], minlength=len(elig))
    nnich = np.bincount(eu[ep], weights=niche_app[ea[ep]].astype(np.float64), minlength=len(elig))
    with np.errstate(invalid="ignore", divide="ignore"):
        u["nr"] = np.where(npos > 0, nnich / np.maximum(npos, 1), 0.0)
    u["n_hist_pos"] = npos
    # normalized tag entropy over the top-5 tags of each reviewed game (all history reviews)
    gcat = games.set_index("app_id")
    top = gcat["tags"].apply(lambda t: list(t)[: cfg["explorer"]["entropy_top_tags"]])
    tag_codes, ga, gt = {}, [], []
    for app, tags in top.items():
        for t in tags:
            ga.append(app)
            gt.append(tag_codes.setdefault(t, len(tag_codes)))
    GT = sp.csr_matrix((np.ones(len(ga), np.float64), (np.array(ga), np.array(gt))), shape=(n_app, len(tag_codes)))
    GT.sum_duplicates()
    GT.data[:] = 1
    UA = sp.csr_matrix((np.ones(len(eu), np.float64), (eu, ea)), shape=(len(elig), n_app))
    UT = (UA @ GT).tocsr()
    del UA
    rs = np.asarray(UT.sum(axis=1)).ravel()
    pr = UT.data / np.repeat(np.where(rs > 0, rs, 1), np.diff(UT.indptr))
    ent = -np.bincount(np.repeat(np.arange(len(elig)), np.diff(UT.indptr)), weights=pr * np.log(pr),
                       minlength=len(elig))
    u["H"] = ent / np.log(max(len(tag_codes), 2))
    del UT, GT

    # ---------- groups (Table III) ----------
    E = cfg["explorer"]
    # the two shares can be set separately (sensitivity analysis); both default to top_pct
    q_h = u["H"].quantile(1 - E.get("top_pct_entropy", E["top_pct"]))
    q_nr = u["nr"].quantile(1 - E.get("top_pct_nr", E["top_pct"]))
    u["explorer"] = (u.n >= E["volume"]) & (u.active_months >= E["active_months"]) & (u.H >= q_h) & (u.nr >= q_nr)
    u["mainstream"] = (~u.explorer) & (u.nr <= u.nr.median())
    # F(NR_u): strict percentile rank among the eligible players of the phase = share with a lower NR
    u["F"] = strict_percentile(u["nr"].values)

    # ---------- seen (history reviews, any label) and ground truth ----------
    ci = app2idx[ea]
    k = ci >= 0
    seen = sp.csr_matrix((np.ones(int(k.sum()), np.int8), (eu[k], ci[k])), shape=(len(elig), n_items))
    seen.sum_duplicates()
    del eu, ea, ed, ep, em, H
    wm = elig_row[W["user"]] >= 0
    wu, wa = elig_row[W["user"][wm]], W["app"][wm]
    u["n_rel"] = np.bincount(wu, minlength=len(elig))
    wi = app2idx[wa]
    k = wi >= 0
    gt = sp.csr_matrix((np.ones(int(k.sum()), np.int8), (wu[k], wi[k])), shape=(len(elig), n_items))
    gt.sum_duplicates()
    u["n_rel_cand"] = np.diff(gt.indptr)
    u["n_rel_noncand"] = u["n_rel"] - u["n_rel_cand"]
    for lab in ("niche", "new", "cold", "coldstrict", "warm", "target"):
        u[f"n_rel_{lab}"] = np.asarray(gt @ items[f"is_{lab}"].values.astype(np.int64)).ravel()
    # the candidate games must not contain any game seen in the history
    assert seen.multiply(gt).nnz == 0, "a target positive is on a game reviewed in the history"

    meta = {"phase": phase, "smoke": smoke, "candidate_rule": cfg["candidate_rule"],
            "T": str(D["T"].date()), "val_start": str(D["val_start"].date()),
            "test_start": str(D["test_start"].date()), "hist_end": str(D["hist_end"].date()),
            "win_end_incl": str((D["win_end_excl"] - pd.Timedelta(days=1)).date()),
            "hist_end_day": he, "win_end_excl_day": we,
            **istats,
            "train_players": int(len(train_users)), "train_positives": int(X.nnz),
            "eligible": int(len(u)), "explorers": int(u.explorer.sum()), "mainstream": int(u.mainstream.sum()),
            "q_H": float(q_h), "q_NR": float(q_nr), "nr_median": float(u.nr.median()),
            "target_positives_eligible": int(u.n_rel.sum()),
            "target_positives_not_in_candidates": int(u.n_rel_noncand.sum()),
            "n_tags_entropy": len(tag_codes)}
    p = f"phase_{phase}"
    items.to_parquet(cdir / f"{p}_items.parquet")
    u.to_parquet(cdir / f"{p}_users.parquet")
    sp.save_npz(cdir / f"{p}_X.npz", X, compressed=False)
    sp.save_npz(cdir / f"{p}_seen.npz", seen, compressed=False)
    sp.save_npz(cdir / f"{p}_gt.npz", gt, compressed=False)
    (cdir / f"{p}_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    log(f"[{phase}] built: {json.dumps(meta)}")
    return meta


class Phase:
    """Everything a model or the evaluation needs about one phase, loaded from the cache."""

    def __init__(self, cfg, phase, smoke, log=print, cdir=None):
        cdir = Path(cdir) if cdir is not None else phase_cache_dir(cfg, smoke)  # cdir: a sensitivity setting
        p = f"phase_{phase}"
        if not (cdir / f"{p}_meta.json").exists():
            build_phase(cfg, phase, smoke, log)
        self.cfg, self.name, self.smoke, self.cdir = cfg, phase, smoke, cdir
        self.meta = json.loads((cdir / f"{p}_meta.json").read_text())
        assert self.meta["candidate_rule"] == cfg["candidate_rule"], "phase cache of another candidate rule"
        self.items = pd.read_parquet(cdir / f"{p}_items.parquet")
        self.users = pd.read_parquet(cdir / f"{p}_users.parquet")
        self.X = sp.load_npz(cdir / f"{p}_X.npz").tocsr()
        self.seen = sp.load_npz(cdir / f"{p}_seen.npz").tocsr()
        self.gt = sp.load_npz(cdir / f"{p}_gt.npz").tocsr()
        self.n_items = len(self.items)
        it = self.items
        self.app_ids = it.app_id.values.astype(np.int32)
        self.p_hat = it.p_hat.values.astype(np.float32)
        self.is_niche = it.is_niche.values
        self.is_new = it.is_new.values
        self.is_cold = it.is_cold.values
        self.is_coldstrict = it.is_coldstrict.values
        self.is_warm = it.is_warm.values
        self.is_target = it.is_target.values
        self.cal_class = it.cal_class.values.astype(np.int64)
        self.ease_idx = np.flatnonzero(it.in_ease.values).astype(np.int32)
        log(f"[{phase}] cold-new games: {int(self.is_cold.sum()):,}; strict cold-new (no history review): "
            f"{int(self.is_coldstrict.sum()):,}; target positives on strict cold-new (eligible players): "
            f"{int(self.users.n_rel_coldstrict.sum()):,} by {int((self.users.n_rel_coldstrict > 0).sum()):,} players")
        log(f"[{phase}] loaded: {self.n_items:,} candidate games, {len(self.users):,} eligible players, "
            f"X {self.X.shape} nnz {self.X.nnz:,}")

    def prefix(self):
        return self.cdir / f"phase_{self.name}"


def check_counts(meta, expected):
    """Compare test-phase counts with those of the exploratory data analysis (config expected_test_counts)."""
    rows, ok = [], True
    for k, v in expected.items():
        got = meta[k]
        rows.append((k, v, got, got == v))
        ok &= got == v
    return ok, rows


def leak_check(cfg, phase, smoke, log=print, cdir=None):
    """Rebuilds the whole phase after scrambling every review on or after the history end except the
    target-window positives (which define eligibility and ground truth) and checks that every cached
    output (labels, groups, measures, matrices) is unchanged. Used in the smoke test."""
    R = load_reviews(cfg, smoke, log)
    games = load_games(cfg, log)
    D = phase_dates(cfg, phase, R["day"].max())
    he, we = to_day(D["hist_end"]), to_day(D["win_end_excl"])
    pos = R["rec"] & (R["hours"] >= cfg["labels"]["pos_hours"])
    keep = (R["day"] < he) | ((R["day"] < we) & pos)
    fut = ~keep
    rng = np.random.default_rng(123)
    R2 = {k: v.copy() for k, v in R.items()}
    # scramble labels, hours and dates of the other future reviews (games stay, so pairs stay unique)
    R2["rec"][fut] = rng.random(int(fut.sum())) < 0.5
    R2["hours"][fut] = rng.random(int(fut.sum())).astype(np.float32) * 100
    R2["day"][fut] = rng.integers(he, int(R["day"].max()) + 1, int(fut.sum())).astype(np.int32)
    R2["day"][np.flatnonzero(fut)[0]] = R["day"].max()  # keep T unchanged
    # a scrambled review must not become a target-window positive
    inwin = (R2["day"] < we) & fut
    R2["rec"][inwin] = False
    out = rule_cache_dir(cfg) / "leakcheck"
    build_phase(cfg, phase, smoke, log, R=R2, games=games, out_dir=out)
    cdir = Path(cdir) if cdir is not None else phase_cache_dir(cfg, smoke)
    p = f"phase_{phase}"
    same = True
    for suf in ("_items.parquet", "_users.parquet"):
        a, b = pd.read_parquet(cdir / (p + suf)), pd.read_parquet(out / (p + suf))
        same &= a.equals(b)
    for suf in ("_X.npz", "_seen.npz", "_gt.npz"):
        a, b = sp.load_npz(cdir / (p + suf)), sp.load_npz(out / (p + suf))
        same &= a.shape == b.shape and (a != b).nnz == 0
    log(f"[{phase}] leak check (all outputs unchanged when other future reviews are scrambled): {same}")
    return bool(same)
