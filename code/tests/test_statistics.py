"""Holm correction, the paired test and the coverage/selection rules around them (src/significance.py)."""
import numpy as np
import pytest

from src.significance import holm, paired_test, stars


def test_holm():
    # p = 0.01, 0.04, 0.03, 0.005 (m = 4). Sorted: 0.005 x 4 = 0.02; 0.01 x 3 = 0.03; 0.03 x 2 = 0.06; 0.04 x 1 = 0.04
    # running maximum: 0.02, 0.03, 0.06, 0.06 -> in the original order 0.03, 0.06, 0.06, 0.02
    np.testing.assert_allclose(holm([0.01, 0.04, 0.03, 0.005]), [0.03, 0.06, 0.06, 0.02])


def test_holm_is_capped_at_one():
    # 0.5 x 2 = 1; max(1, 0.9 x 1) = 1
    np.testing.assert_allclose(holm([0.9, 0.5]), [1.0, 1.0])


def test_rank_biserial_with_pratt_ranks():
    # d = 0, 1, -2, 3: ranks of |d| with the zero kept (Pratt): 1, 2, 3, 4; R+ = 2 + 4 = 6, R- = 3
    # r = (6 - 3) / (6 + 3) = 1/3; three non-zero pairs, two of them positive
    p, r, nonzero, positive = paired_test(np.array([0.0, 1.0, -2.0, 3.0]))
    assert r == pytest.approx(1 / 3) and (nonzero, positive) == (3, 2) and 0 < p <= 1


def test_identical_results_give_p_one():
    assert paired_test(np.zeros(5)) == (1.0, 0.0, 0, 0)


def test_stars():
    assert [stars(p) for p in (0.0005, 0.005, 0.02, 0.05)] == ["***", "**", "*", ""]
