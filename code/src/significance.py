"""Paired significance tests of the full system (A0) against the ablation variants and the other models (Table VII).

Computed from the saved per-player metrics of the test run and of the ablation; no dataset is needed.
Players: every test explorer once (no bootstrap repetition) and the mainstream sample of seed 0. Seed-dependent model
(A5): the per-player metric is the mean over its 5 seeds. Difference d = A0 - other model, per player.
Two-sided Wilcoxon signed-rank test (scipy, zero_method="pratt", normal approximation); d is rounded to 6 decimals so
that float32 noise does not break ties. No non-zero pair: p = 1. Holm over all tests of one K (comparison x
metric x group). Effect sizes: mean d with a percentile bootstrap 95% CI over players (10,000 repetitions, seed 0),
relative change, matched-pairs rank-biserial r = (R+ - R-) / (R+ + R-) with the Pratt ranks of the non-zero pairs.
Coverage is a group-level metric: no p-value, only the 5 per-seed differences.
"""
import warnings

import numpy as np
import pandas as pd
from scipy.stats import rankdata, wilcoxon

from src import saved as C
from src.common import GROUPS, finish_checks, md_table, source_dir

LABEL = {"ndcg": "NDCG", "niche_recall": "Niche-R", "new_recall": "New-R", "coldstrict_recall": "CS-R", "arp": "ARP",
         "miscal": "Miscal."}
PAPER = ["ndcg", "niche_recall", "new_recall", "coldstrict_recall"]


def holm(p):
    """Holm step-down adjusted p-values."""
    p = np.asarray(p, float)
    o = np.argsort(p, kind="stable")
    adj = np.maximum.accumulate(p[o] * (len(p) - np.arange(len(p))))
    out = np.empty(len(p))
    out[o] = np.minimum(adj, 1.0)
    return out


def paired_test(d):
    """(p, r, non-zero pairs, positive pairs) for the rounded differences d."""
    nz = int((d != 0).sum())
    if nz == 0:
        return 1.0, 0.0, 0, 0
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        t = wilcoxon(d, zero_method="pratt", alternative="two-sided", method="asymptotic")
    rk = rankdata(np.abs(d))
    rp, rm = rk[d > 0].sum(), rk[d < 0].sum()
    assert np.isclose(t.statistic, min(rp, rm)), (t.statistic, rp, rm)
    return float(t.pvalue), float((rp - rm) / (rp + rm)), nz, int((d > 0).sum())


def boot_ci(D, reps, seed, chunk=200):
    """Percentile 95% CI of the mean of every column of D over resampled players (same resamples per column)."""
    rng = np.random.default_rng(seed)
    n = len(D)
    M = np.empty((reps, D.shape[1]))
    for r0 in range(0, reps, chunk):
        m = min(chunk, reps - r0)
        idx = rng.integers(0, n, size=(m, n))
        idx += np.arange(m)[:, None] * n
        cnt = np.bincount(idx.ravel(), minlength=m * n).reshape(m, n).astype(np.float64)
        M[r0:r0 + m] = cnt @ D / n
    return np.percentile(M, [2.5, 97.5], axis=0)


def stars(p):
    return "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else ""


def fp(p):
    return "1" if p >= 1 else f"{p:.3f}" if p >= 0.001 else ("<1e-300" if p < 1e-300 else f"{p:.1e}")


def main(cfg, run, out=None, st=None):
    """Writes significance_K*.csv/.md, significance_coverage.csv and table_significance_paper.md to `out`."""
    log, out = run.log, out or run.dir
    S, Ks, seeds = cfg["significance"], cfg["eval"]["Ks"], cfg["eval"]["seeds"]
    st = st or C.SavedTest(cfg)
    adir = source_dir(cfg, "ablation")
    log(f"test run: {st.dir.name}; ablation run: {adir.name}")
    uid = st.users.user_id.values
    players = {"explorer": uid[st.users.explorer.values], "mainstream": uid[st.W_main[S["mainstream_seed"]] > 0]}
    comps = [(c, nm, lab) for c, nm, lab in C.ABLATION if c != "A0"] + [("", nm, lab) for lab, nm in C.BASELINES]
    cols = [f"{m}@{K}" for K in Ks for m in S["metrics"]]

    def per_user(nm):
        if nm in C.IN_TEST_RUN:
            return pd.read_parquet(st.dir / f"per_user_{nm}.parquet").set_index("user_id")[cols].astype(np.float64)
        if nm == C.A5:
            ds = [pd.read_parquet(adir / f"per_user_{nm}_s{s}.parquet").set_index("user_id")[cols].astype(np.float64)
                  for s in seeds]
            assert all(d.index.equals(ds[0].index) for d in ds)
            return pd.DataFrame(np.mean([d.values for d in ds], 0), index=ds[0].index, columns=cols)
        return pd.read_parquet(adir / f"per_user_{nm}.parquet").set_index("user_id")[cols].astype(np.float64)

    tab = {nm: per_user(nm) for nm in [C.A0] + [nm for _, nm, _ in comps]}
    log(f"players: explorers {len(players['explorer']):,} (each once), mainstream {len(players['mainstream']):,} "
        f"(sample of seed {S['mainstream_seed']}); comparisons {len(comps)}")
    checks = {}
    if not run.smoke:
        n = cfg["expected_test_counts"]["explorers"]
        checks[f"{n:,} players per group"] = all(len(p) == n for p in players.values())
    rows, noise_ok = [], True
    with run.step("tests_and_bootstrap"):
        for g, _ in GROUPS:
            base = tab[C.A0].loc[players[g]]
            for K in Ks:
                for m in S["metrics"]:
                    c = f"{m}@{K}"
                    ok = ~np.isnan(base[c].values)
                    x = base[c].values[ok]
                    D = np.empty((len(x), len(comps)))
                    means = []
                    for j, (_, nm, _) in enumerate(comps):
                        y = tab[nm].loc[players[g], c].values
                        assert (np.isnan(y) == ~ok).all(), "a metric is undefined for different players"
                        D[:, j] = x - y[ok]
                        means.append(y[ok].mean())
                    lo, hi = boot_ci(D, S["bootstrap"], S["bootstrap_seed"])
                    for j, (code, nm, lab) in enumerate(comps):
                        d = np.round(D[:, j], S["round_decimals"])
                        lost = np.abs(D[(d == 0) & (D[:, j] != 0), j])  # float32 noise: same games, other summation order
                        noise_ok &= len(lost) == 0 or (m == "arp" and lost.max() < 4e-7)
                        p, r, nz, npos = paired_test(d)
                        rows.append({"K": K, "comparison": f"A0 vs {code + ' ' if code else ''}{lab}", "code": code,
                                     "model": nm, "group": g, "metric": c, "n": len(x), "nonzero_pairs": nz,
                                     "pairs_A0_higher": npos, "pairs_A0_lower": nz - npos,
                                     "mean_A0": x.mean(), "mean_other": means[j], "mean_diff": D[:, j].mean(),
                                     "ci95_low": lo[j], "ci95_high": hi[j],
                                     "relative_change_pct": (100 * D[:, j].mean() / means[j]) if means[j] > 0 else np.nan,
                                     "rank_biserial_r": r, "p_raw": p,
                                     "pairs_lost_by_rounding": int((D[:, j] != 0).sum() - nz)})
                log(f"  {g}, K = {K} done")
    checks["differences set to 0 by rounding: ARP only and below 4e-7 (float32 noise)"] = bool(noise_ok)
    T = pd.DataFrame(rows)

    # group-level coverage, per seed
    src = pd.concat([pd.read_csv(st.dir / "agg_seeds.csv"), pd.read_csv(adir / "agg_seeds.csv")])
    src = src.drop_duplicates(["model", "group", "metric", "seed"], keep="first")
    cov = src[src.metric.str.startswith("coverage@")].set_index(["model", "group", "metric", "seed"]).value
    crow = []
    for K in Ks:
        for code, nm, lab in comps:
            for g, _ in GROUPS:
                x = np.array([cov[(C.A0, g, f"coverage@{K}", s)] for s in seeds])
                y = np.array([cov[(nm, g, f"coverage@{K}", s)] for s in seeds])
                d = x - y
                crow.append({"K": K, "comparison": f"A0 vs {code + ' ' if code else ''}{lab}", "model": nm, "group": g,
                             "cov_A0": x.mean(), "cov_other": y.mean(), "diff_mean": d.mean(), "diff_std": d.std(ddof=1),
                             "same_sign_all_seeds": "no difference" if (d == 0).all() else
                             ("yes" if (d > 0).all() or (d < 0).all() else "no")})
    Cv = pd.DataFrame(crow)
    Cv.to_csv(out / "significance_coverage.csv", index=False)

    for K in Ks:
        t = T[T.K == K].copy()
        t["p_holm"] = holm(t.p_raw.values)
        t["significant"] = np.where(t.p_holm < S["alpha"], "yes", "no")
        fam = len(t)
        checks[f"K = {K}: tests in the Holm family (12 comparisons x 6 metrics x 2 groups)"] = fam
        checks[f"K = {K}: family size is 144"] = fam == 144
        checks[f"K = {K}: largest number of non-zero pairs lost by rounding"] = int(t.pairs_lost_by_rounding.max())
        t.drop(columns=["pairs_lost_by_rounding"]).to_csv(out / f"significance_K{K}.csv", index=False)
        md = [f"# Significance tests, K = {K} (test phase)\n",
              f"Difference = A0 (full system) − other model, per player. Explorers: each of the {len(players['explorer']):,} test "
              f"explorers once; mainstream: the sample of seed 0 ({len(players['mainstream']):,} players). n: players with a "
              "defined metric; non-zero: pairs with a non-zero difference (A0 higher / A0 lower). Two-sided Wilcoxon signed-rank "
              f"test (Pratt zeros); Holm over the {fam} tests of this table; significant at 0.05. 95% CI: bootstrap over players "
              "(10,000 repetitions, seed 0) of the mean difference. Rel.: mean difference / mean of the other model "
              "(– when that mean is 0). r: matched-pairs rank-biserial correlation, computed on the non-zero pairs. No "
              "non-zero pair: p = 1. ARP, Miscal.: a negative difference means less popular / better calibrated lists of A0. "
              "A5: per-player mean over its 5 seeds. These means weight every explorer once, so they differ slightly from the "
              "bootstrap means of table_main.\n"]
        for g, gl in GROUPS:
            disp = [{"Comparison": r.comparison, "Metric": r.metric, "n": f"{r.n:,}",
                     "Non-zero (A0 higher / lower)": f"{r.nonzero_pairs:,} ({r.pairs_A0_higher:,} / {r.pairs_A0_lower:,})",
                     "Mean diff ×100": f"{100 * r.mean_diff:+.3f}" if r.nonzero_pairs else "0",
                     "95% CI ×100": f"[{100 * r.ci95_low:+.3f}, {100 * r.ci95_high:+.3f}]" if r.nonzero_pairs else "[0, 0]",
                     "Rel. %": "–" if np.isnan(r.relative_change_pct) else f"{r.relative_change_pct:+.1f}",
                     "r": f"{r.rank_biserial_r:+.2f}" if r.nonzero_pairs else "0", "p raw": fp(r.p_raw), "p Holm": fp(r.p_holm),
                     "Signif.": r.significant} for r in t[t.group == g].itertuples()]
            md += [f"\n## {gl}\n", md_table(pd.DataFrame(disp))]
        cv = Cv[Cv.K == K]
        md += [f"\n## Long-tail coverage@{K} (group level, no p-value)\n",
               md_table(pd.DataFrame([{"Comparison": r.comparison, "Group": r.group, "A0": f"{r.cov_A0:.4f}",
                                       "Other": f"{r.cov_other:.4f}", "Diff (5 seeds)": f"{r.diff_mean:+.4f} ± {r.diff_std:.4f}",
                                       "Same sign in all seeds": r.same_sign_all_seeds} for r in cv.itertuples()]))]
        (out / f"significance_K{K}.md").write_text("\n".join(md), encoding="utf-8")
        if K == 10:
            disp = []
            for code, nm, lab in comps:
                d = {"A0 vs": f"{code} {lab}".strip()}
                for g, gl in GROUPS:
                    for m in PAPER:
                        r = t[(t.model == nm) & (t.group == g) & (t.metric == f"{m}@10")].iloc[0]
                        d[f"{gl} {LABEL[m]}"] = ("0" if r.nonzero_pairs == 0 else
                                                 f"{100 * r.mean_diff:+.2f}{stars(r.p_holm)} ({r.rank_biserial_r:+.2f})")
                disp.append(d)
            txt = ("# Paired comparison of the full system with the ablation variants and the other models, K = 10\n\n"
                   "Cell: mean paired difference ×100 (A0 − other model), Holm marker, and in brackets the matched-pairs "
                   "rank-biserial r. * p < 0.05, ** p < 0.01, *** p < 0.001 after Holm over all 144 tests of the primary "
                   "family (12 comparisons × 6 metrics × 2 groups). 0: the two lists give the same value for every player. "
                   "Details: significance_K10.md.\n\n" + md_table(pd.DataFrame(disp)))
            (out / "table_significance_paper.md").write_text(txt, encoding="utf-8")
            log(txt)
    finish_checks(run, checks)
