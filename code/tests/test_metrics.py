"""Metrics of src/metrics.py against values computed by hand (toy phase of toy.py)."""
import numpy as np
import pytest
from toy import batch, phase

from src.metrics import coverage, evaluate_lists, jsd, summarize_seeds, weighted_group_mean

PH = phase()


def ev(L, K=5, **kw):
    return evaluate_lists(PH, batch(PH, **kw), np.array(L), [K])


def test_ndcg_binary_hits_at_ranks_1_and_3():
    # rel = {0, 2, 5}; list = 0, 1, 2, 3, 4 -> hits at ranks 1 and 3
    # DCG  = 1/log2(2) + 1/log2(4)             = 1 + 0.5          = 1.5
    # IDCG = 1/log2(2) + 1/log2(3) + 1/log2(4) = 1 + 0.63093 + 0.5 = 2.13093   (min(|rel|, K) = 3 hits)
    # NDCG = 1.5 / 2.13093 = 0.70392
    assert ev([[0, 1, 2, 3, 4]], positives=[[0, 2, 5]])["ndcg@5"][0] == pytest.approx(0.70392, abs=1e-5)


def test_ndcg_idcg_uses_k_when_more_positives_than_k():
    # |rel| = 4 but K = 2, both listed games are hits: DCG = IDCG = 1 + 0.63093, so NDCG = 1 (not 1.63093 / 2.56161)
    assert ev([[0, 1]], K=2, positives=[[0, 1, 2, 3]])["ndcg@2"][0] == pytest.approx(1.0)


def test_ndcg_positive_outside_the_candidates_stays_in_the_ideal():
    # one candidate positive at rank 1, one positive on a game outside the candidate set: |rel| = 2
    # DCG = 1; IDCG = 1 + 1/log2(3) = 1.63093; NDCG = 0.61315
    assert ev([[0, 1, 2, 3, 4]], positives=[[0]], outside=[1])["ndcg@5"][0] == pytest.approx(0.61315, abs=1e-5)


def test_recall():
    # rel = {0, 2, 5} plus one positive outside the candidates: |rel| = 4; hits in the top-5: 0 and 2 -> 2/4 = 0.5
    # in the top-2 only game 0 -> 1/4
    L, kw = [[0, 1, 2, 3, 4]], dict(positives=[[0, 2, 5]], outside=[1])
    assert ev(L, **kw)["recall@5"][0] == pytest.approx(0.5)
    assert ev(L, K=2, **kw)["recall@2"][0] == pytest.approx(0.25)


def test_niche_new_and_coldstrict_recall():
    # niche games 4, 5; new games 6 (cold, no review) and 7 (warm)
    # player A: positives 0, 4, 5, 6, 7; list 4, 6, 0, 1, 2 -> niche 1 of 2, new 1 of 2, cold-strict 1 of 1, warm 0 of 1
    # player B: positives 0, 4;          list 0, 1, 2, 3, 5 -> niche 0 of 1; no new positive -> undefined
    # player C: positives 0, 7;          list 7, 0, 1, 2, 3 -> new 1 of 1; no niche and no cold-strict positive -> undefined
    m = ev([[4, 6, 0, 1, 2], [0, 1, 2, 3, 5], [7, 0, 1, 2, 3]], positives=[[0, 4, 5, 6, 7], [0, 4], [0, 7]])
    np.testing.assert_allclose(m["niche_recall@5"], [0.5, 0.0, np.nan])
    np.testing.assert_allclose(m["new_recall@5"], [0.5, np.nan, 1.0])
    np.testing.assert_allclose(m["coldstrict_recall@5"], [1.0, np.nan, np.nan])
    np.testing.assert_allclose(m["warm_recall@5"], [0.0, np.nan, 1.0])


def test_undefined_players_are_left_out_of_the_group_mean():
    # values 0.5, undefined, 1.0, 0.0 with weights 2, 5, 1, 0 (bootstrap counts; 0 = not drawn)
    # mean = (2 x 0.5 + 1 x 1.0) / (2 + 1) = 2/3, resting on 3 (weighted) players
    mean, n = weighted_group_mean(np.array([0.5, np.nan, 1.0, 0.0]), np.array([2.0, 5.0, 1.0, 0.0]))
    assert mean == pytest.approx(2 / 3) and n == 3
    assert np.isnan(weighted_group_mean(np.array([np.nan]), np.array([1.0]))[0])


def test_arp():
    # list 0, 2, 4, 6, 7 -> p_hat 1.0, 0.6, 0.2, 0, 0: sum 1.8, mean over 5 = 0.36
    assert ev([[0, 2, 4, 6, 7]], positives=[[0]])["arp@5"][0] == pytest.approx(0.36)
    # an empty slot (-1) does not count: (1.0 + 0.6) / 2 = 0.8
    assert ev([[0, 2, -1]], K=3, positives=[[0]])["arp@3"][0] == pytest.approx(0.8)


def test_long_tail_coverage():
    # target games 4, 5, 6, 7. Top-2 lists: (0, 4), (4, 6), (1, 2) show the target games 4 and 6 -> 2/4 = 0.5
    # position 3 (game 5) is outside the top-2 and counts only for K = 3 -> 3/4
    L = np.array([[0, 4, 5], [4, 6, 0], [1, 2, 3]])
    assert coverage(L, PH.is_target, 2) == pytest.approx(0.5)
    assert coverage(L, PH.is_target, 3) == pytest.approx(0.75)


def test_miscal_jensen_shannon_base_2():
    # p = (1, 0, 0), q = (0.5, 0.5, 0): m = (0.75, 0.25, 0)
    # KL(p|m) = log2(1/0.75) = 0.415037; KL(q|m) = 0.5 log2(0.5/0.75) + 0.5 log2(0.5/0.25) = -0.292481 + 0.5 = 0.207519
    # JSD = (0.415037 + 0.207519) / 2 = 0.311278
    p = np.array([[1.0, 0, 0], [1.0, 0, 0], [0.2, 0.3, 0.5]])
    q = np.array([[0.5, 0.5, 0], [0, 0, 1.0], [0.2, 0.3, 0.5]])
    np.testing.assert_allclose(jsd(p, q), [0.311278, 1.0, 0.0], atol=1e-6)  # disjoint = 1 bit (base 2); equal = 0


def test_miscal_of_a_list():
    # history positives: 4 head, 0 mid, 0 tail -> p = (1, 0, 0); list 0, 1 (H), 2, 3 (M) -> q = (0.5, 0.5, 0) -> 0.311278
    # a player without history positives -> undefined
    m = ev([[0, 1, 2, 3], [0, 1, 2, 3]], K=4, positives=[[0], [0]], history=[[4, 0, 0], [0, 0, 0]])["miscal@4"]
    np.testing.assert_allclose(m, [0.311278, np.nan], atol=1e-6)


def test_mean_and_std_over_seeds():
    # values 1, 2, 3, 4, 5: mean 3; squared deviations 4 + 1 + 0 + 1 + 4 = 10; std (ddof = 1) = sqrt(10 / 4) = 1.58114
    import pandas as pd
    d = pd.DataFrame({"model": "m", "group": "g", "metric": "x", "seed": range(5), "value": [1.0, 2, 3, 4, 5], "n_users": 7.0})
    r = summarize_seeds(d).iloc[0]
    assert (r["mean"], r["n_seeds"], r["n_users_mean"]) == (3.0, 5, 7.0) and r["std"] == pytest.approx(1.58114, abs=1e-5)
