"""Game labels and the candidate rule (Table III) on a small hand-made history (src/data.py, derive_history)."""
import numpy as np
import pandas as pd

from src.common import load_config
from src.data import derive_history, to_day


def test_head_niche_new_and_candidates():
    # history end 2022-09-30, window end (exclusive) 2023-01-01; thresholds of default.yaml
    # game  reviews  recommended  released     tags   expected
    #  1      50        50        2015-01-01    5     head: ceil(0.20 x 5 games with a review) = 1 game, the most reviewed one
    #  2      10         7        2015-01-01    5     niche: not head, >= 5 reviews, positive ratio 0.70 >= 0.70
    #  3      10         6        2015-01-01    5     ratio 0.60 -> no label
    #  4       4         4        2015-01-01    5     fewer than 5 reviews -> no label
    #  5       1         1        2022-08-01    5     warm-new: released 60 days (<= 90) before the end
    #  6       0         -        2022-11-01    5     cold-new, no review: cold-strict
    #  7       0         -        2022-11-01    2     fewer than 3 tags: not new, no review -> not a candidate
    #  8       0         -        2015-01-01    5     old and never reviewed -> not a candidate (rule reviewed_or_new)
    cfg = load_config()
    end, stop = pd.Timestamp("2022-09-30"), pd.Timestamp("2023-01-01")
    reviews, liked = [50, 10, 10, 4, 1], [50, 7, 6, 4, 1]
    app = np.repeat([1, 2, 3, 4, 5], reviews)
    rec = np.concatenate([np.arange(n) < k for n, k in zip(reviews, liked)])
    H = {"app": app, "rec": rec, "day": np.full(len(app), to_day(end) - 1)}
    old, warm, cold = (to_day(pd.Timestamp(d)) for d in ("2015-01-01", "2022-08-01", "2022-11-01"))
    games = pd.DataFrame({"app_id": range(1, 9), "release_day": [old, old, old, old, warm, cold, cold, old],
                          "n_tags": [5, 5, 5, 5, 5, 5, 2, 5]})
    items, stats = derive_history(cfg, H, games, end, stop)
    it = items.set_index("app_id")
    got = lambda c: it.index[it[c]].tolist()
    assert it.index.tolist() == [1, 2, 3, 4, 5, 6]
    assert (got("is_head"), got("is_niche"), got("is_warm"), got("is_cold"), got("is_coldstrict")) == ([1], [2], [5], [6], [6])
    assert got("is_target") == [2, 5, 6] and got("in_ease") == [1]  # EASE set: >= 20 reviews
    # normalized popularity: log(1 + 10) / log(1 + 50) = 2.397895 / 3.931826 = 0.609868; no review -> 0
    np.testing.assert_allclose(it.p_hat[[1, 2, 6]], [1.0, 0.609868, 0.0], atol=1e-6)
