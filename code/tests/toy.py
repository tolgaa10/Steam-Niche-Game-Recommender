"""A toy phase with 8 candidate games, small enough to compute every expected value by hand.

index      0     1     2     3     4     5     6     7
p_hat     1.0   0.8   0.6   0.4   0.2   0.1   0.0   0.0
class      H     H     M     M     T     T     T     T        (popularity groups of Miscal.)
label                              niche niche cold  warm     (6: cold-new without any review; 6 and 7: new)
EASE set  yes   yes   yes   yes   yes   no    no    no
app id    10    20    30    40    50    60    70    80
"""
from types import SimpleNamespace

import numpy as np


def flags(*idx, n=8):
    m = np.zeros(n, bool)
    m[list(idx)] = True
    return m


def phase():
    return SimpleNamespace(
        n_items=8, app_ids=np.arange(10, 90, 10, dtype=np.int32),
        p_hat=np.array([1.0, 0.8, 0.6, 0.4, 0.2, 0.1, 0.0, 0.0], np.float32),
        cal_class=np.array([0, 0, 1, 1, 2, 2, 2, 2]),
        is_niche=flags(4, 5), is_new=flags(6, 7), is_cold=flags(6), is_coldstrict=flags(6), is_warm=flags(7),
        is_target=flags(4, 5, 6, 7), ease_idx=np.arange(5, dtype=np.int32))


def batch(ph, positives, outside=None, history=None, seen=None):
    """positives: per player, the candidate games of the test window; outside: number of further test positives on games
    that are not candidates; history: number of history positives in the groups H, M, T; seen: games of the history."""
    B = len(positives)
    gt, sn = np.zeros((B, ph.n_items), bool), np.zeros((B, ph.n_items), bool)
    for i, p in enumerate(positives):
        gt[i, p] = True
    for i, p in enumerate(seen or []):
        sn[i, p] = True
    cnt = lambda f: (gt & f).sum(1)
    return SimpleNamespace(B=B, gt_dense=gt, seen=sn, n_rel=gt.sum(1) + np.array(outside or [0] * B),
                           n_niche=cnt(ph.is_niche), n_new=cnt(ph.is_new), n_cold=cnt(ph.is_cold),
                           n_coldstrict=cnt(ph.is_coldstrict), n_warm=cnt(ph.is_warm),
                           hist_cal=np.array(history or [[1, 1, 1]] * B, float), uids=np.arange(B), cache={})
