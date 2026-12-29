"""Model names, saved results of the test run and their aggregation over the seeds.

Variant codes of the ablation and the saved model names (per_user_<name>.parquet, lists_<name>.npz):
    A0 proposed system S-Hybrid-P + RR-P      A1 W-Hybrid + RR-P (no switching)
    A2 S-Hybrid-P (no re-ranking)             A3 EASE (neither)
    A4 F_u = 1 for every player               A5 CBF slots filled at random from C_O (seed-dependent)
    A6 C_E ranked by ItemKNN instead of EASE
"""
import numpy as np
import pandas as pd

from src import switch
from src.common import load_config, source_dir
from src.metrics import coverage, metric_names, weighted_group_mean

SEL = load_config()["selected"]
_r, _l, _k, _a = SEL["rho_max"], SEL["lambda_max"], SEL["ItemKNN_k"], SEL["alpha"]
A0, A1, A2, A3 = f"SHybP_r{_r}_l{_l}", f"PerPlayer_a{_a}_l{SEL['WP_lambda_max']}", f"SHybP_r{_r}", "EASE"
A4, A5, A6 = f"SHybG_r{_r}_l{_l}", f"SHybP_r{_r}_l{_l}_randO", f"SHybP_r{_r}_l{_l}_knn{_k}"
W_RRG, S_RRG = f"Global_a{_a}_l{SEL['WG_lambda']}", f"SHybG_r{SEL['SG_rho']}_l{SEL['SG_lambda']}"
S_G, W_HYB = f"SHybG_r{SEL['SG_rho']}", f"Hybrid_a{_a}"
RECENT, KNN = f"RecentPop_W{SEL['RecentPop_W']}", f"ItemKNN_k{_k}"
ABLATION = [("A0", A0, "Full system (S-Hybrid-P + RR-P)"), ("A1", A1, "− switching (W-Hybrid + RR-P)"),
            ("A2", A2, "− re-ranking (S-Hybrid-P)"), ("A3", A3, "− switching − re-ranking (EASE)"),
            ("A4", A4, "− per-player scaling (F = 1 for all)"), ("A5", A5, "− Tag-CBF (random C_O games in the slots)"),
            ("A6", A6, f"EASE → ItemKNN (k = {_k})")]
BASELINES = [("MostPop", "MostPop"), ("RecentPop", RECENT), ("ItemKNN", KNN), ("Tag-CBF", "TagCBF"),
             ("W-Hybrid + RR-G", W_RRG), ("S-Hybrid-G + RR-G", S_RRG)]
IN_TEST_RUN = {A0, A1, A2, A3, *(nm for _, nm in BASELINES)}
# saved model name -> row of the 13-model tables
ROW_OF = {"Random": "Random", "MostPop": "MostPop", RECENT: "RecentPop", KNN: "ItemKNN", "EASE": "EASE", "TagCBF": "Tag-CBF",
          W_HYB: "W-Hybrid", W_RRG: "W-Hybrid + Global RR", A1: "W-Hybrid + Per-player RR", S_G: "S-Hybrid (Global)",
          A2: "S-Hybrid (Per-player)", S_RRG: "S-Hybrid (Global) + Global RR", A0: "S-Hybrid (Per-player) + Per-player RR"}
# columns of the small tables that the test run saves, so that every number can be computed without the dataset
ITEM_COLS = ["app_id", "pop", "p_hat", "is_head", "is_niche", "is_new", "is_cold", "is_coldstrict", "is_warm", "is_target",
             "in_ease", "cal_class"]
USER_COLS = ["user_id", "explorer", "mainstream", "nr", "F", "n_rel", "n_rel_niche", "n_rel_new", "n_rel_target"]


class SavedTest:
    """The saved test run: candidate games, scored players, sampling weights. Has the attributes of data.Phase that the
    aggregation uses (users, app_ids, is_target), so no dataset is needed."""

    def __init__(self, cfg):
        self.dir = source_dir(cfg, "test")
        self.items = pd.read_parquet(self.dir / "test_items.parquet")
        self.users = pd.read_parquet(self.dir / "test_players.parquet")
        self.app_ids = self.items.app_id.values.astype(np.int32)
        self.is_target = self.items.is_target.values
        self.ease_app = np.zeros(int(self.app_ids.max()) + 1, bool)
        self.ease_app[self.app_ids[self.items.in_ease.values]] = True
        self.W_exp, self.W_main = load_samples(cfg, self.users)


def load_samples(cfg, users):
    """Sampling weights of every seed (explorers: bootstrap counts; mainstream: 0/1) for the given players."""
    z = np.load(source_dir(cfg, "test") / "samples.npz")
    uid = z["user_id"]
    k = np.searchsorted(uid, users.user_id.values)
    assert (uid[k] == users.user_id.values).all()
    seeds = cfg["eval"]["seeds"]
    W_exp, W_main = {s: z[f"exp_s{s}"][k] for s in seeds}, {s: z[f"main_s{s}"][k] for s in seeds}
    for W in (W_exp, W_main):  # no sampled player may be missing
        for s in seeds:
            assert W[s].sum() == z[f"exp_s{s}"].sum()
    return W_exp, W_main


def draw_samples(users, seeds, cap):
    """Seed layout: explorers with replacement first, then as many mainstream players without replacement."""
    exp_rows = np.flatnonzero(users.explorer.values)
    main_all = np.flatnonzero(users.mainstream.values)
    n = min(len(exp_rows), cap)
    W_exp, W_main = {}, {}
    for s in seeds:
        rng = np.random.default_rng(s)
        e = rng.choice(exp_rows, size=n, replace=True)
        mm = rng.choice(main_all, size=min(n, len(main_all)), replace=False)
        W_exp[s] = np.bincount(e, minlength=len(users)).astype(np.float64)
        W_main[s] = np.bincount(mm, minlength=len(users)).astype(np.float64)
    union = np.flatnonzero(np.any([W_exp[s] + W_main[s] > 0 for s in seeds], axis=0))
    return W_exp, W_main, np.union1d(union, exp_rows)


def load_lists(d, name):
    z = np.load(d / f"lists_{name}.npz")
    return z["user_id"], z["lists"]


def load_saved(d, name, ease_app, Ks, keep=None):
    """Per-user metrics and top-20 lists of one saved model; the saved cbf_share is recomputed from the lists."""
    df = pd.read_parquet(d / f"per_user_{name}.parquet")
    uid, L = load_lists(d, name)
    assert (uid == df.user_id.values).all()
    if keep is not None:
        m = np.isin(uid, keep)
        df, L = df[m].reset_index(drop=True), L[m]
    for c, v in switch.cbf_share(L, ease_app, Ks).items():
        assert (df[c].values == v).all(), f"{name}: {c} does not follow from the lists"
    return df, L


def aggregate(saved, ph, W_exp, W_main, seeds, Ks, cols=None, with_coverage=True):
    """saved: {name: (per-user df, lists of app ids or None)}. A name ending in _s<n> is one seed of a seed-dependent
    model (Random, A5) and is used only for that seed. Without lists no coverage is computed.
    Returns rows (model, group, metric, seed, value, n_users)."""
    uid_sorted = ph.users.user_id.values
    cols = cols or metric_names(Ks) + [f"cbf_share@{K}" for K in Ks]
    out = []
    for nm, (df, L) in saved.items():
        head, _, tail = nm.rpartition("_s")
        use, model = ([int(tail)], head) if head and tail.isdigit() else (seeds, nm)
        ridx = np.searchsorted(uid_sorted, df.user_id.values)
        assert (uid_sorted[ridx] == df.user_id.values).all()
        cov = with_coverage and L is not None
        if cov:
            Li = np.searchsorted(ph.app_ids, np.maximum(L, 0))
            Li[L < 0] = -1
        for s in use:
            for g, Wd in (("explorer", W_exp[s]), ("mainstream", W_main[s])):
                w = Wd[ridx]
                for c in cols:
                    out.append((model, g, c, s, *weighted_group_mean(df[c].values.astype(np.float64), w)))
                if cov:
                    for K in Ks:
                        out.append((model, g, f"coverage@{K}", s, coverage(Li[w > 0], ph.is_target, K), float((w > 0).sum())))
    return pd.DataFrame(out, columns=["model", "group", "metric", "seed", "value", "n_users"])


def rq1_seeds(users, W_exp, W_main, seeds, shares=("niche", "new", "target")):
    """RQ1: mean share of niche / new / target games among a player's test positives, per group and seed."""
    sh = {f"{x}_share": (users[f"n_rel_{x}"] / users.n_rel).values for x in shares}
    rq = [("RQ1", g, nm, s, *weighted_group_mean(v, W)) for s in seeds
          for g, W in (("explorer", W_exp[s]), ("mainstream", W_main[s])) for nm, v in sh.items()]
    return pd.DataFrame(rq, columns=["model", "group", "metric", "seed", "value", "n_users"])
