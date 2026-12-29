"""Per-user ranking metrics and seed-weighted group aggregation (Section IV).

Per user (full ranking over the player's candidates, top-K of a 20-long list):
    ndcg@K           binary relevance; IDCG with min(|rel|, K) hits; |rel| = all target-window positives
    recall@K         hits / |rel| (positives outside the candidate set stay in |rel|)
    niche_recall@K   niche positives found / niche positives  (NaN when the player has none)
    new_recall@K     same for new games; cold_recall@K and warm_recall@K split it;
    coldstrict_recall@K  same for cold-new games with no review in the phase history
    arp@K            mean normalized popularity p_hat of the listed games
    target_share@K   share of listed games that are target games (niche or new)
    miscal@K         Jensen-Shannon divergence (log2) between the H/M/T popularity-group distribution
                     of the player's history positives and that of the list (NaN without history positives)
Group level: long-tail coverage@K = share of candidate target games that appear in at least one list.
"""
import numpy as np
import pandas as pd

BASE = ["ndcg", "recall", "niche_recall", "new_recall", "cold_recall", "coldstrict_recall", "warm_recall",
        "arp", "target_share", "miscal"]


def metric_names(Ks):
    return [f"{m}@{K}" for K in Ks for m in BASE]


def jsd(p, q):
    """Row-wise Jensen-Shannon divergence in bits; rows of p that are NaN give NaN."""
    m = 0.5 * (p + q)
    with np.errstate(divide="ignore", invalid="ignore"):
        a = np.where(p > 0, p * np.log2(p / m), 0.0).sum(1)
        b = np.where(q > 0, q * np.log2(q / m), 0.0).sum(1)
    out = 0.5 * a + 0.5 * b
    out[np.isnan(p).any(1)] = np.nan
    return out


def evaluate_lists(ph, b, L, Ks):
    """L: B x Lmax item indices (-1 = empty slot). b: models.Batch. Returns dict of float32 arrays."""
    B = L.shape[0]
    valid = L >= 0
    Lc = np.where(valid, L, 0)
    r = np.arange(B)[:, None]
    hit = b.gt_dense[r, Lc] & valid
    disc = 1.0 / np.log2(np.arange(2, L.shape[1] + 2))
    cdisc = np.cumsum(disc)
    n_rel = b.n_rel.astype(np.float64)
    with np.errstate(invalid="ignore", divide="ignore"):
        hp = b.hist_cal / b.hist_cal.sum(1, keepdims=True)  # NaN rows when no history positive
    out = {}
    for K in Ks:
        h, v, lk = hit[:, :K], valid[:, :K], Lc[:, :K]
        dcg = (h * disc[:K]).sum(1)
        idcg = cdisc[np.minimum(b.n_rel, K) - 1]
        out[f"ndcg@{K}"] = dcg / idcg
        out[f"recall@{K}"] = h.sum(1) / n_rel
        for lab, flag, cnt in (("niche", ph.is_niche, b.n_niche), ("new", ph.is_new, b.n_new),
                               ("cold", ph.is_cold, b.n_cold),
                               ("coldstrict", ph.is_coldstrict, b.n_coldstrict), ("warm", ph.is_warm, b.n_warm)):
            hl = (h & flag[lk]).sum(1)
            with np.errstate(invalid="ignore", divide="ignore"):
                out[f"{lab}_recall@{K}"] = np.where(cnt > 0, hl / np.maximum(cnt, 1), np.nan)
        nv = np.maximum(v.sum(1), 1)
        out[f"arp@{K}"] = (ph.p_hat[lk] * v).sum(1) / nv
        out[f"target_share@{K}"] = (ph.is_target[lk] & v).sum(1) / nv
        cls = ph.cal_class[lk]
        lc = np.stack([((cls == c) & v).sum(1) for c in range(3)], 1).astype(np.float64)
        lq = lc / np.maximum(lc.sum(1, keepdims=True), 1)
        out[f"miscal@{K}"] = jsd(hp, lq)
    return {k: v.astype(np.float32) for k, v in out.items()}


def coverage(lists, target_mask, K):
    """Share of candidate target games appearing in at least one top-K list."""
    L = lists[:, :K]
    L = L[L >= 0]
    shown = np.zeros(len(target_mask), bool)
    shown[L] = True
    return float((shown & target_mask).sum() / max(target_mask.sum(), 1))


def weighted_group_mean(values, weights):
    """Mean of per-user values with sampling weights (bootstrap multiplicities); NaNs are skipped.
    Returns (mean, weighted number of users the mean rests on)."""
    ok = ~np.isnan(values) & (weights > 0)
    w = weights[ok]
    if w.sum() == 0:
        return np.nan, 0.0
    return float((values[ok] * w).sum() / w.sum()), float(w.sum())


def summarize_seeds(df):
    """df: rows (model, group, metric, seed, value, n_users) -> mean, std (ddof=1) over seeds."""
    g = df.groupby(["model", "group", "metric"], sort=False)
    out = g.agg(mean=("value", "mean"), std=("value", lambda x: float(np.std(x, ddof=1)) if len(x) > 1 else 0.0),
                n_seeds=("value", "size"), n_users_mean=("n_users", "mean")).reset_index()
    return out
