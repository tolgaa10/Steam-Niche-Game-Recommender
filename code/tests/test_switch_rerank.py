"""F, slot positions, merging, re-ranking formula and removal of the seen games (src/data.py, switch.py, models.py)."""
import numpy as np
from toy import batch, phase

from src.data import strict_percentile
from src.models import Engine, topk_det
from src.switch import SwitchEngine, cbf_slots, merge, rho_lambda

PH = phase()
# scores of the five EASE games and Tag-CBF scores of all eight games, for one player
EASE = np.array([[10.0, 8.0, 6.0, 4.0, 0.0]], np.float32)
CBF = np.array([[0.9, 0.1, 0.2, 0.3, 0.4, 0.5, 0.7, 0.6]], np.float32)


def engine(L):
    """A SwitchEngine without fitted models: the component scores are the two constants above."""
    e = SwitchEngine.__new__(SwitchEngine)
    e.ph, e.L = PH, L
    e.comp_ease = lambda b: np.repeat(EASE, b.B, 0)
    e.comp_cbf = lambda b: np.repeat(CBF, b.B, 0)
    return e


def player(F=1.0, seen=()):
    b = batch(PH, positives=[[0]], seen=[list(seen)])
    b.F = np.array([F], np.float32)
    return b


def test_strict_percentile_of_the_niche_share():
    # NR = 0, 0, 0.1, 0.3, 0.1: strictly lower values: 0, 0, 2, 4, 2 of 5 -> F = 0, 0, 0.4, 0.8, 0.4; NR = 0 gives F = 0
    np.testing.assert_allclose(strict_percentile(np.array([0, 0, 0.1, 0.3, 0.1])), [0, 0, 0.4, 0.8, 0.4])


def test_slot_positions():
    # slot at position p iff floor(rho p) > floor(rho (p - 1))
    # rho = 0.2 : floor(0.2 p) rises at p = 5 and 10;  rho = 0.5 : at 2, 4, 6, 8, 10
    # rho = 0.15: 0.15 x 6 = 0.9, 0.15 x 7 = 1.05 -> p = 7; the next step (2) is at p = 14
    # rho = 0.3 : 0.3 x 3 = 0.9, x 4 = 1.2 -> 4; x 6 = 1.8, x 7 = 2.1 -> 7; x 10 = 3 -> 10;  rho = 0: none
    s = cbf_slots([0.2, 0.5, 0.15, 0.3, 0.0], 10)
    assert [list(np.flatnonzero(r) + 1) for r in s] == [[5, 10], [2, 4, 6, 8, 10], [7], [4, 7, 10], []]


def test_rho_and_lambda_of_a_player():
    # per-player: rho_u = 0.2 F, lambda_u = 0.5 F: F = 0 -> 0 and 0; F = 0.8 -> 0.16 and 0.4. Global: the same for everyone
    F = np.array([0, 0.8])
    np.testing.assert_allclose(rho_lambda(("SPerPlayerRR", 0.2, 0.5), F), [[0, 0.16], [0, 0.4]])
    np.testing.assert_allclose(rho_lambda(("SGlobalRR", 0.1, 0.25), F), [[0.1, 0.1], [0.25, 0.25]])


def test_merge_and_fall_back():
    # slots at 2 and 4: positions 1, 3, 5 from the EASE side (1, 2, 3), 2 and 4 from the Tag-CBF side (7, 8)
    slots = np.array([[False, True, False, True, False]])
    assert merge(np.array([[1, 2, 3, 4, 5]]), np.array([[7, 8, 9, 10, 11]]), slots).tolist() == [[1, 7, 2, 8, 3]]
    # the Tag-CBF side has only one game: position 4 falls back to the EASE side
    assert merge(np.array([[1, 2, 3, 4, 5]]), np.array([[7, -1, -1, -1, -1]]), slots).tolist() == [[1, 7, 2, 3, 4]]


def test_reranking_formula_on_the_ease_side():
    # EASE scores 10, 8, 6, 4, 0 -> min-max 1, 0.8, 0.6, 0.4, 0;  p_hat = 1, 0.8, 0.6, 0.4, 0.2
    # lambda = 0.5, F = 1: s' = s - 0.5 p_hat = 0.5, 0.4, 0.3, 0.2, -0.1 -> order unchanged 0, 1, 2, 3, 4
    # lambda = 1.5, F = 1: s' = -0.5, -0.4, -0.3, -0.2, -0.3 -> 3, then 2 and 4, then 1, 0. Games 2 and 4 are equal in theory
    #   (0.6 - 0.9 and 0 - 0.3), so only the places of the others are tested
    # F = 0: lambda_u = 0 -> the EASE order for any lambda_max
    e = engine(5)
    assert e.lists(player(), ("SPerPlayerRR", 0.0, 0.5)).tolist() == [[0, 1, 2, 3, 4]]
    strong = e.lists(player(), ("SPerPlayerRR", 0.0, 1.5))[0].tolist()
    assert strong[0] == 3 and set(strong[1:3]) == {2, 4} and strong[3:] == [1, 0]
    assert e.lists(player(F=0.0), ("SPerPlayerRR", 0.0, 1.5)).tolist() == [[0, 1, 2, 3, 4]]


def test_reranking_formula_on_the_weighted_hybrid():
    # alpha = 0.5: Tag-CBF min-max over 0.1..0.9: 1, 0, 0.125, 0.25, 0.375, 0.5, 0.75, 0.625; EASE part 1, 0.8, 0.6, 0.4, 0, -, -, -
    # hybrid = 1, 0.4, 0.3625, 0.325, 0.1875, 0.25, 0.375, 0.3125 -> order 0, 1, 6, 2, 3, 7, 5, 4
    # global lambda = 1: minus p_hat: 0, -0.4, -0.2375, -0.075, -0.0125, 0.15, 0.375, 0.3125 -> order 6, 7, 5, 0, 4, 3, 2, 1
    e = engine(8)
    assert e.lists(player(), ("Hybrid", 0.5)).tolist() == [[0, 1, 6, 2, 3, 7, 5, 4]]
    assert e.lists(player(), ("Global", 0.5, 1.0)).tolist() == [[6, 7, 5, 0, 4, 3, 2, 1]]
    assert e.lists(player(F=0.0), ("PerPlayer", 0.5, 1.0)).tolist() == [[0, 1, 6, 2, 3, 7, 5, 4]]  # F = 0: no push


def test_full_system_list():
    # rho_max = 0.5, F = 0.8 -> rho_u = 0.4: floor(0.4 p) = 0, 0, 1, 1, 2 -> slots at 3 and 5; lambda_max = 0 -> EASE order
    # Tag-CBF side = games outside the EASE set by Tag-CBF score: 6 (0.7), 7 (0.6), 5 (0.5) -> list 0, 1, 6, 2, 7
    assert engine(5).lists(player(F=0.8), ("SPerPlayerRR", 0.5, 0.0)).tolist() == [[0, 1, 6, 2, 7]]


def test_seen_games_are_removed():
    # the player has reviewed games 0 and 6 (the best of both sides): the lists start with the next ones and never hold them
    # S-Hybrid, slots at 3 and 5: EASE side 1, 2, 3; Tag-CBF side 7, 5 -> 1, 2, 7, 3, 5
    # EASE: 1, 2, 3, 4, then nothing (the other games have no CF score) -> an empty slot (-1)
    e = engine(5)
    assert e.lists(player(F=0.8, seen=(0, 6)), ("SPerPlayerRR", 0.5, 0.0)).tolist() == [[1, 2, 7, 3, 5]]
    assert e.lists(player(seen=(0, 6)), ("EASE",)).tolist() == [[1, 2, 3, 4, -1]]
    assert e.lists(player(seen=(0, 6)), ("TagCBF",)).tolist() == [[7, 5, 4, 3, 2]]
    assert Engine.lists(e, player(seen=(0, 6)), ("Hybrid", 1)).tolist()[0][:4] == [1, 2, 3, 4]


def test_ties_are_broken_by_game_id():
    # scores 1, 3, 3, 2 -> 1 before 2 (lower index = lower game id), then 3; -inf is never listed
    assert topk_det(np.array([[1.0, 3.0, 3.0, 2.0, -np.inf]]), 5).tolist() == [[1, 2, 3, 0, -1]]
