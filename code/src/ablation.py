"""Ablation of the proposed system (test phase, K = 10 and 20; Table VI).

A0-A3 are saved results of the test run. New lists: A4 (F_u = 1 for every player: rho_u = 0.2, lambda_u = 0.5), A5 (the
CBF slots of the full system are filled with games drawn at random from the player's C_O candidates, one draw per seed)
and A6 (the C_E part is ranked by ItemKNN, k = 200, min-max normalized over the player's C_E candidates; same re-ranking
formula). Same test players, seeds and sampling weights as the test run (samples.npz).
Checks: A0-A3 are scored again and must equal the saved results exactly; content checks of A4-A6 (check_lists).

Outputs: per_user_<variant>.parquet and lists_<variant>.npz of A4-A6, agg_seeds.csv, agg.csv (A0-A6), checks.json.
"""
import numpy as np
import pandas as pd

from src import data, models, saved as C, switch
from src.common import finish_checks, log_memory, source_dir
from src.metrics import summarize_seeds
from src.models import random_scores, topk_det


def spec_name(spec):
    if spec[0] == "A5":
        return f"SHybP_r{spec[1]}_l{spec[2]}_randO_s{spec[3]}"
    if spec[0] == "A6":
        return f"SHybP_r{spec[1]}_l{spec[2]}_knn{spec[3]}"
    return switch.spec_name(spec)


class AblationEngine(switch.SwitchEngine):
    """SwitchEngine plus ('A5', rho_max, lam_max, seed) and ('A6', rho_max, lam_max, k)."""

    def lists(self, b, spec):
        if spec[0] not in ("A5", "A6"):
            return super().lists(b, spec)
        ph, L = self.ph, self.L
        rho_u, lam_u = switch.rho_lambda(("SPerPlayerRR", spec[1], spec[2]), b.F)
        slots = switch.cbf_slots(rho_u, L)
        if spec[0] == "A5":
            key = ("swE", float(spec[2]), True)
            if key not in b.cache:  # the C_E order of the full system
                super().lists(b, ("SPerPlayerRR", spec[1], spec[2]))
            LO = np.empty((b.B, L), np.int32)
            for r0 in range(0, b.B, 128):
                S = random_scores(spec[3], b.uids[r0:r0 + 128], ph.app_ids)
                S[b.seen[r0:r0 + 128]] = -np.inf
                S[:, ph.ease_idx] = -np.inf  # C_O only
                LO[r0:r0 + 128] = topk_det(S, L)
            return switch.merge(b.cache[key], LO, slots)
        self.set_knn(spec[3])
        _, LO = self.switch_parts(b)
        cand = ~b.seen[:, ph.ease_idx]
        E = (b.Xu @ self.W).tocsc()[:, ph.ease_idx].toarray().astype(np.float64)
        lo, hi = np.where(cand, E, np.inf).min(1), np.where(cand, E, -np.inf).max(1)
        rng = hi - lo
        ok = np.isfinite(rng) & (rng > 0)
        E = (E - np.where(ok, lo, 0)[:, None]) / np.where(ok, rng, 1)[:, None]
        E[~ok] = 0.0
        E -= lam_u[:, None] * ph.p_hat[ph.ease_idx].astype(np.float64)[None, :]
        E[~cand] = -np.inf
        loc = topk_det(E, L)
        LE = np.where(loc >= 0, ph.ease_idx[np.maximum(loc, 0)], -1).astype(np.int32)
        return switch.merge(LE, LO, slots)


def side_lists(apps, in_o):
    """C_E games of every list in order (left-aligned, -1 padded) and the same for the C_O games."""
    out = []
    for keep in (~in_o & (apps >= 0), in_o):
        order = np.argsort(~keep, axis=1, kind="stable")
        a = np.take_along_axis(np.where(keep, apps, -1), order, 1)
        out.append(a)
    return out


def check_lists(cfg, ph, lists, log):
    """The checks of the task description on the new lists."""
    ck, Ks = {}, cfg["eval"]["Ks"]
    sel = cfg["selected"]
    uids, L0 = lists[C.A0]
    u = ph.users.set_index("user_id").loc[uids]
    main, F = u["mainstream"].values, u["F"].values.astype(np.float32)
    ease_app = switch.ease_app_mask(ph)
    off = lambda L: (L >= 0) & ~ease_app[np.maximum(L, 0)]
    slots0 = switch.cbf_slots(sel["rho_max"] * F.astype(np.float64), L0.shape[1])
    E0, O0 = side_lists(L0, off(L0))
    LE = lists[C.A3][1]
    # A4
    ck[f"A4: slot rule with rho = {sel['rho_max']} for every player"] = switch.check_switch_lists(
        ph, ("SGlobalRR", sel["rho_max"], sel["lambda_max"]), uids, lists[C.A4][1], Ks, log)
    L4 = lists[C.A4][1]
    n10, n20 = (int(x) for x in np.floor(sel["rho_max"] * np.array([10.0, 20.0])))
    ck[f"A4: every mainstream player has {n10} / {n20} CBF slots in the top-10 / top-20"] = bool(
        (off(L4)[main][:, :10].sum(1) == n10).all() and (off(L4)[main].sum(1) == n20).all())
    ne = 10 - n10
    E4 = side_lists(L4, off(L4))[0][main][:, :ne]
    pushed = (E4 != LE[main][:, :ne]).any(1)
    ck["A4: share of mainstream players whose C_E order differs from EASE (push active)"] = float(pushed.mean())
    pE = ph.p_hat[np.searchsorted(ph.app_ids, LE[main][:, :ne])].mean()
    p4 = ph.p_hat[np.searchsorted(ph.app_ids, E4)].mean()
    ck["A4: mainstream C_E games less popular on average than EASE's"] = bool(p4 < pE)
    # A5
    a5 = [lists[f"{C.A5}_s{s}"][1] for s in cfg["eval"]["seeds"]]
    ck["A5: games outside the EASE set sit exactly at the full system's slots"] = all(
        bool((off(L) == slots0).all()) for L in a5)
    ck["A5: the C_E games equal those of the full system"] = all(bool((side_lists(L, off(L))[0] == E0).all()) for L in a5)
    ck["A5: mainstream lists equal EASE"] = all(bool((L[main] == LE[main]).all()) for L in a5)
    ck["A5: slot games differ between seeds (share of explorer lists with a slot, s0 vs s1)"] = float(
        (a5[0] != a5[1]).any(1)[slots0.any(1)].mean())
    # A6
    L6 = lists[C.A6][1]
    E6, O6 = side_lists(L6, off(L6))
    ck["A6: slot positions and slot games equal those of the full system"] = bool(
        (off(L6) == slots0).all() and (O6 == O0).all())
    uk, Lk = C.load_saved(source_dir(cfg, "test"), C.KNN, ease_app, Ks, keep=uids)
    assert (uk.user_id.values == uids).all()
    Ek = side_lists(Lk, off(Lk))[0]
    ck["A6: mainstream lists = saved ItemKNN order restricted to C_E"] = bool(
        ((Ek == E6) | (Ek < 0))[main].all())
    # all
    ck["all lists full (20 games)"] = all(bool((L >= 0).all()) for _, L in lists.values())
    seen = ph.seen[np.searchsorted(ph.users.user_id.values, uids)]
    r = np.arange(len(uids))[:, None].repeat(L0.shape[1], 1).ravel()
    ok_seen = ok_dup = True
    for _, L in lists.values():
        ok_seen &= seen[r, np.searchsorted(ph.app_ids, L).ravel()].sum() == 0
        s = np.sort(L, 1)
        ok_dup &= not (s[:, 1:] == s[:, :-1]).any()
    ck["no game reviewed in the history in any list"] = bool(ok_seen)
    ck["no repeated game in any list"] = bool(ok_dup)
    return ck


def main(cfg, run):
    log, Ks, seeds, sel = run.log, cfg["eval"]["Ks"], cfg["eval"]["seeds"], cfg["selected"]
    log_memory(log, 3.9)
    with run.step("data_test_phase"):
        ph = data.Phase(cfg, "test", run.smoke, log)
    W_exp, W_main = C.load_samples(cfg, ph.users)
    ease_app = switch.ease_app_mask(ph)
    scored = pd.read_parquet(source_dir(cfg, "test") / f"per_user_{C.A0}.parquet", columns=["user_id"]).user_id.values
    rows = np.searchsorted(ph.users.user_id.values, scored)
    assert (ph.users.user_id.values[rows] == scored).all()
    log(f"players scored: {len(rows):,} (those of the test run); "
        f"explorers {int(ph.users.explorer.values[rows].sum()):,}")

    games = data.load_games(cfg, log)
    models.cf_precompute(ph, cfg, log)  # no-op when the test run left the matrices in the cache
    eng = AblationEngine(ph, cfg, games, log)
    with run.step("ease_inverse"):
        eng.set_ease(sel["EASE_reg"])
    r, l, k = sel["rho_max"], sel["lambda_max"], sel["ItemKNN_k"]
    again = [("SPerPlayerRR", r, l), ("SPerPlayer", r), ("EASE",), ("PerPlayer", sel["alpha"], sel["WP_lambda_max"])]
    new = [("SGlobalRR", r, l)] + [("A5", r, l, s) for s in seeds] + [("A6", r, l, k)]
    parts = run.dir / "parts"
    parts.mkdir(exist_ok=True)
    with run.step("scoring"):
        res, lists, times = switch.evaluate(eng, rows, again + new, cfg, log, parts_dir=parts, keep_lists=True,
                                            name_fn=spec_name)
    eng.Bm = None
    new_names = [spec_name(s) for s in new]
    for nm in new_names:
        res[nm].to_parquet(run.dir / f"per_user_{nm}.parquet")
        np.savez_compressed(run.dir / f"lists_{nm}.npz", user_id=lists[nm][0], lists=lists[nm][1])
    pd.Series(times).to_csv(run.dir / "spec_seconds.csv", header=["seconds"])

    # ---------- saved A0-A3 and checks ----------
    saved, checks = {}, {}
    for nm in (C.A0, C.A1, C.A2, C.A3):
        saved[nm] = C.load_saved(source_dir(cfg, "test"), nm, ease_app, Ks, keep=lists[C.A0][0])
        assert (saved[nm][0].user_id.values == lists[C.A0][0]).all()
        if nm in res:
            old = saved[nm][0]
            same = all(np.array_equal(old[c].values, res[nm][c].values.astype(old[c].dtype), equal_nan=True) for c in old)
            checks[f"{nm} scored again: per-player metrics and lists equal the saved test result"] = bool(
                same and (saved[nm][1] == lists[nm][1]).all())
    checks.update(check_lists(cfg, ph, lists, log))
    for nm in new_names:
        saved[nm] = (res[nm], lists[nm][1])
    with run.step("aggregate"):
        agg_s = C.aggregate(saved, ph, W_exp, W_main, seeds, Ks)
    agg_s.to_csv(run.dir / "agg_seeds.csv", index=False)
    agg = summarize_seeds(agg_s)
    agg.to_csv(run.dir / "agg.csv", index=False)
    v = agg_s.value.dropna().values
    checks["metrics in [0, 1]"] = bool(((v >= 0) & (v <= 1)).all())
    old = pd.read_csv(source_dir(cfg, "test") / "agg_seeds.csv").set_index(["model", "group", "metric", "seed"]).value
    mine = agg_s[agg_s.model.isin([C.A0, C.A1, C.A2, C.A3])].set_index(["model", "group", "metric", "seed"]).value
    d = float(np.nanmax(np.abs(mine.values - old.reindex(mine.index).values)))
    checks["A0-A3: seed values equal the test run's agg_seeds.csv (max abs diff)"] = d
    checks["A0-A3: max abs diff below 1e-12"] = bool(d < 1e-12)
    xp = ph.X[ph.users.train_row.values[rows]]
    checks["info: scored players without a history positive"] = int((np.diff(xp.indptr) == 0).sum())
    finish_checks(run, checks)
