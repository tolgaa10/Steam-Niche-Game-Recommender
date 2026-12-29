"""Result tables, computed from the saved runs (no dataset needed).

    tuning_table        table_tuning_seeds.csv/.md        Table IV       from trials_seeds.csv
    main_tables         table_main_K*.csv/.md, table_paper_K10.csv/.md, table_users_K*.md
                                                          Table V        from the per-player metrics and lists
    rq1_table           table_rq1.csv/.md                 RQ1 shares     from the scored players and the samples
    ablation_tables     table_ablation_K*.csv/.md         Table VI       from the per-player metrics and lists
    sensitivity_tables  table_sensitivity.csv/.md         Section V-D    from the per-seed means of every setting
    report_tables       report_table_IV ... _VII.csv/.md  the four tables in the layout and rounding of the report
Table VII comes from significance.py. All means and standard deviations are over the five seeds (ddof = 1).
"""
import json

import numpy as np
import pandas as pd

from src import saved as C
from src.common import GROUPS, fmt, grid, md_table, sig3, source_dir
from src.metrics import summarize_seeds
from src.tune import GROUP, MAXOBJ, ORDER, SHOW

ROWS = ["Random", "MostPop", "RecentPop", "ItemKNN", "EASE", "Tag-CBF", "W-Hybrid", "W-Hybrid + Global RR",
        "W-Hybrid + Per-player RR", "S-Hybrid (Global)", "S-Hybrid (Per-player)", "S-Hybrid (Global) + Global RR",
        "S-Hybrid (Per-player) + Per-player RR"]
MAIN_METRICS = [("ndcg", "NDCG"), ("recall", "Recall"), ("niche_recall", "Niche-Recall"),
                ("new_recall", "New-Recall"), ("coldstrict_recall", "ColdStrict-Recall"), ("arp", "ARP"),
                ("target_share", "Target share"), ("cbf_share", "CBF share"), ("coverage", "LT coverage"),
                ("miscal", "Miscal. (JSD)")]
REPORT_METRICS = [("ndcg", "NDCG"), ("niche_recall", "Niche-R"), ("new_recall", "New-R"), ("coldstrict_recall", "CS-R"),
                  ("arp", "ARP"), ("coverage", "Cov."), ("miscal", "Miscal.")]
ABLATION_METRICS = [("ndcg", "NDCG"), ("recall", "Recall"), ("niche_recall", "Niche-R"), ("new_recall", "New-R"),
                    ("coldstrict_recall", "CS-R"), ("arp", "ARP"), ("coverage", "Cov."), ("miscal", "Miscal."),
                    ("cbf_share", "CBF share")]
PERCENT = {"ndcg", "niche_recall", "new_recall", "coldstrict_recall"}  # printed x100 in the report
REPORT_ROWS_V = [("Random", "Random"), ("MostPop", "MostPop"), ("RecentPop", "RecentPop"), ("ItemKNN", "ItemKNN"),
                 ("Tag-CBF", "Tag-CBF"), ("EASE (= W-Hybrid)", "EASE"), ("W-Hybrid + RR-G", "W-Hybrid + Global RR"),
                 ("W-Hybrid + RR-P", "W-Hybrid + Per-player RR"), ("S-Hybrid-G + RR-G", "S-Hybrid (Global) + Global RR"),
                 ("S-Hybrid-P + RR-P", "S-Hybrid (Per-player) + Per-player RR")]


def read_csv(p):
    return pd.read_csv(p, float_precision="round_trip")


def write_md(path, title, text, df):
    path.write_text(f"# {title}\n\n{text}\n\n{md_table(df)}", encoding="utf-8")


# ----------------------------------------------------------------------------------------------
# Table IV: five-seed tuning
# ----------------------------------------------------------------------------------------------
def tuning(cfg):
    """Means, ratios to EASE and selections, computed again from trials_seeds.csv (trial x seed)."""
    t = read_csv(source_dir(cfg, "tune") / "trials_seeds.csv")
    t = t[(t.seed.astype(str) != "ref") & t.tuned.astype(bool)]
    seeds, keep = [str(s) for s in cfg["eval"]["seeds"]], cfg["switch"]["keep"]
    trials = {m: {} for m in ORDER}
    for key, d in t.groupby("key", sort=False):
        d = d.assign(seed=d.seed.astype(str)).set_index("seed").loc[seeds]
        trials[d.model.iloc[0]][float(d.value.iloc[0])] = {
            "param": d.param.iloc[0], "exp": d["exp_ndcg@10"].values, "main": d["main_ndcg@10"].values,
            "obj": (d["exp_ndcg@10"].values + d["main_ndcg@10"].values) / 2}
    sel = {}
    for m in MAXOBJ:
        sel[m] = max(sorted(trials[m]), key=lambda v: trials[m][v]["obj"].mean())
    e = trials["EASE"][sel["EASE"]]
    for m in GROUP:
        ok = [v for v, x in trials[m].items() if x["exp"].mean() >= keep * e["exp"].mean() and x["main"].mean() >= keep * e["main"].mean()]
        sel[m] = max(ok) if ok else None
    return trials, sel, e


def tuning_table(cfg, out):
    trials, sel, e = tuning(cfg)
    pm = lambda x: f"{x.mean():.5f} ± {x.std(ddof=1):.5f}"
    pct = lambda x: f"{x.mean():.1%} ± {x.std(ddof=1):.1%}"
    rows, det = [], []
    ns = len(cfg["eval"]["seeds"])
    for m in ORDER:
        t, sv = trials[m], sel[m]
        vals = sorted(t)
        r = {"Setting": f"{SHOW[m]} {t[vals[0]]['param']}", "Search space": ", ".join(f"{v:g}" for v in vals),
             "Trials": f"{len(t)} values × {ns} seeds", "Rule": "max mean objective" if m in MAXOBJ else "group rule (5-seed means)",
             "Selected": "–", "Objective (selected)": "–", "Expl. NDCG@10 / EASE": "–", "Main. NDCG@10 / EASE": "–",
             "Nearest rival": "–", "Δ obj. (paired)": "–", "Δ / std(Δ)": "–"}
        if sv is not None:
            x = t[sv]
            riv = min((v for v in vals if v != sv), key=lambda v: abs(t[v]["obj"].mean() - x["obj"].mean()))
            d = x["obj"] - t[riv]["obj"]
            sd = d.std(ddof=1)
            r |= {"Selected": f"{sv:g}", "Objective (selected)": pm(x["obj"]), "Expl. NDCG@10 / EASE": pct(x["exp"] / e["exp"]),
                  "Main. NDCG@10 / EASE": pct(x["main"] / e["main"]), "Nearest rival": f"{riv:g}", "Δ obj. (paired)": pm(d),
                  "Δ / std(Δ)": f"{d.mean() / sd:.2f}" if sd > 0 else "inf"}
        rows.append(r)
        for v in vals:
            x = t[v]
            det.append({"Setting": SHOW[m], "Value": f"{v:g}", "Objective": pm(x["obj"]), "Expl. NDCG@10": pm(x["exp"]),
                        "Main. NDCG@10": pm(x["main"]), "Expl. / EASE (per seed)": pct(x["exp"] / e["exp"]),
                        "Main. / EASE (per seed)": pct(x["main"] / e["main"]), "Selected": "✔" if v == sv else ""})
    df = pd.DataFrame(rows)
    df.to_csv(out / "table_tuning_seeds.csv", index=False)
    (out / "table_tuning_seeds.md").write_text(
        "# Tuning with five seeds (validation phase)\n\nObjective of a seed = mean of the two groups' NDCG@10; mean ± std over the "
        "seeds. RecentPop, ItemKNN, EASE and W-Hybrid: highest mean objective. Re-rankings and S-Hybrid: group rule (largest value "
        f"whose mean NDCG@10 is at least {cfg['switch']['keep']:.0%} of the selected EASE's in each group). Ratios: mean ± std of the "
        "ratio per seed. Nearest rival: the other value with the closest mean objective; Δ is paired over the seeds and for information "
        "only.\n\n" + md_table(df) + "\n## All trials\n\n" + md_table(pd.DataFrame(det)), encoding="utf-8")
    return trials, sel


# ----------------------------------------------------------------------------------------------
# Table V: main results; RQ1
# ----------------------------------------------------------------------------------------------
def test_aggregate(cfg, st):
    """Seed values of the 13 models and of the lambda grids of Fig. 2, computed again from the per-player files.
    The lists of Random for seeds 1-4 are not in the package; their coverage is taken from the run's agg_seeds.csv."""
    Ks, seeds = cfg["eval"]["Ks"], cfg["eval"]["seeds"]
    a = cfg["selected"]["alpha"]
    names = [f"Random_s{s}" for s in seeds] + [n for n in C.ROW_OF if n != "Random"]
    names += [f"{k}_a{a}_l{v}" for k, m in (("Global", "GlobalReRank"), ("PerPlayer", "PerPlayerReRank")) for v in grid(cfg, m, False)]
    saved = {}
    for nm in dict.fromkeys(names):
        if (st.dir / f"lists_{nm}.npz").exists():
            saved[nm] = C.load_saved(st.dir, nm, st.ease_app, Ks)
        elif (st.dir / f"per_user_{nm}.parquet").exists():
            saved[nm] = (pd.read_parquet(st.dir / f"per_user_{nm}.parquet"), None)
    agg_s = C.aggregate(saved, st, st.W_exp, st.W_main, seeds, Ks)
    key = ["model", "group", "metric", "seed"]
    old = read_csv(st.dir / "agg_seeds.csv")
    want = old[(old.model == "Random") & old.metric.str.startswith("coverage")]
    have = agg_s[agg_s.model == "Random"].set_index(key).index
    extra = want[~pd.MultiIndex.from_frame(want[key]).isin(have)]
    return pd.concat([agg_s, extra], ignore_index=True), saved


def main_tables(cfg, agg, out):
    main = agg[agg.model.isin(C.ROW_OF)].assign(row=lambda d: d.model.map(C.ROW_OF))
    ix = main.set_index(["group", "metric", "row"])[["mean", "std", "n_users_mean"]]
    get = lambda g, metric, row: tuple(float(x) for x in ix.loc[(g, metric, row)])
    for K in cfg["eval"]["Ks"]:
        tab, tcsv, tu = pd.DataFrame({"Model": ROWS}), {"model": ROWS}, {"Model": ROWS}
        for g, gl in GROUPS:
            for mk, ml in MAIN_METRICS:
                vals = [get(g, f"{mk}@{K}", r) for r in ROWS]
                tab[f"{gl} {ml}"] = [fmt(m, s) for m, s, _ in vals]
                tcsv[f"{g}_{mk}@{K}_mean"] = [m for m, _, _ in vals]
                tcsv[f"{g}_{mk}@{K}_std"] = [s for _, s, _ in vals]
            for mk, ml in (("ndcg", "all"), ("niche_recall", "niche"), ("new_recall", "new"), ("cold_recall", "cold"),
                           ("coldstrict_recall", "cold-strict"), ("warm_recall", "warm"), ("miscal", "miscal")):
                tu[f"{gl} n {ml}"] = [f"{get(g, f'{mk}@{K}', r)[2]:,.0f}" for r in ROWS]
            for mk, ml in (("cold_recall", "Cold-Recall"), ("coldstrict_recall", "Cold-strict-Recall"), ("warm_recall", "Warm-Recall")):
                tu[f"{gl} {ml}"] = [fmt(*get(g, f"{mk}@{K}", r)[:2]) for r in ROWS]
        pd.DataFrame(tcsv).to_csv(out / f"table_main_K{K}.csv", index=False)
        write_md(out / f"table_main_K{K}.md", f"Main results, K = {K} (test phase; mean ± std over seeds {cfg['eval']['seeds']})",
                 "Explorers: bootstrap samples of all explorers; mainstream: samples without replacement of the same size. W-Hybrid = "
                 "weighted hybrid; S-Hybrid = switching hybrid; RR = popularity re-ranking. ARP and Miscal.: lower = less popular / better "
                 "calibrated. CBF share: share of listed games outside the EASE set (pop < 20). LT coverage: share of candidate target "
                 "games (niche or new) in at least one list of the group.", tab)
        write_md(out / f"table_users_K{K}.md", f"Players per mean (weighted by bootstrap multiplicity, mean over seeds) and the cold/warm "
                 f"split of New-Recall, K = {K}", "Cold-strict = cold-new games with no review in the test-phase history. Niche-/New-/Cold-"
                 "/Cold-strict-/Warm-Recall are averaged only over players with at least one such positive; Miscal. only over players with at "
                 "least one history positive.", pd.DataFrame(tu))
    tp, tpc = {"Model": ROWS}, {"model": ROWS}
    for g, gl in GROUPS:
        for mk, ml in REPORT_METRICS:
            vals = [get(g, f"{mk}@10", r) for r in ROWS]
            tp[f"{gl[:4]}. {ml}"] = [f"{sig3(m)} ± {sig3(s)}" for m, s, _ in vals]
            tpc[f"{g}_{mk}@10_mean"] = [m for m, _, _ in vals]
            tpc[f"{g}_{mk}@10_std"] = [s for _, s, _ in vals]
    pd.DataFrame(tpc).to_csv(out / "table_paper_K10.csv", index=False)
    write_md(out / "table_paper_K10.md", "Short main table, K = 10 (mean ± std over 5 seeds, 3 significant digits)",
             "Expl. = explorers, Main. = mainstream. Values are not multiplied by 100.", pd.DataFrame(tp))


def rq1_table(cfg, st, out):
    """The per-seed shares are computed again; the whole-group values are read from the test run (rq1_full_groups.csv),
    because the package holds the scored players only, not the whole mainstream group."""
    rq = C.rq1_seeds(st.users, st.W_exp, st.W_main, cfg["eval"]["seeds"])
    full = read_csv(st.dir / "rq1_full_groups.csv").set_index(["group", "metric"]).value
    s = summarize_seeds(rq).set_index(["group", "metric"])
    rows, disp = [], []
    for mt, ml in (("niche_share", "Niche share of test positives"), ("new_share", "New-game share of test positives"),
                   ("target_share", "Target share (niche or new)")):
        d = {"Measure": ml}
        for g, gl in GROUPS:
            r = s.loc[(g, mt)]
            d[f"{gl} (5 seeds)"] = fmt(r["mean"], r["std"])
            d[f"{gl} (whole group)"] = f"{full[(g, mt)]:.4f}"
            rows.append({"group": g, "metric": mt, "mean": r["mean"], "std": r["std"], "whole_group": full[(g, mt)]})
        disp.append(d)
    pd.DataFrame(rows).to_csv(out / "table_rq1.csv", index=False)
    n = {g: s.loc[(g, "niche_share"), "n_users_mean"] for g, _ in GROUPS}
    write_md(out / "table_rq1.md", "RQ1: niche and new games among the test-period positives",
             f"Per player share, averaged over players; samples as in the main table ({n['explorer']:,.0f} explorers with replacement, "
             f"{n['mainstream']:,.0f} mainstream players per seed).", pd.DataFrame(disp))
    return rq


# ----------------------------------------------------------------------------------------------
# Table VI: ablation
# ----------------------------------------------------------------------------------------------
def ablation_aggregate(cfg, st, test_saved):
    Ks, adir = cfg["eval"]["Ks"], source_dir(cfg, "ablation")
    saved = {nm: test_saved[nm] for nm in (C.A0, C.A1, C.A2, C.A3)}
    for nm in [C.A4] + [f"{C.A5}_s{s}" for s in cfg["eval"]["seeds"]] + [C.A6]:
        saved[nm] = C.load_saved(adir, nm, st.ease_app, Ks)
    return C.aggregate(saved, st, st.W_exp, st.W_main, cfg["eval"]["seeds"], Ks), saved


def ablation_tables(cfg, st, agg_s, saved, out):
    """Mean ± std over the seeds and the seed-paired difference to A0."""
    piv = agg_s.pivot_table(index=["model", "group", "metric"], columns="seed", values="value", dropna=False)
    mm = st.users.mainstream.values[np.searchsorted(st.users.user_id.values, saved[C.A0][0].user_id.values)]
    diff = saved[C.A1][1][mm] != saved[C.A3][1][mm]
    d10, d20 = int(diff[:, :10].any(1).sum()), int(diff.any(1).sum())
    note = ("Mean ± std over the seeds (ddof = 1). In brackets: mean difference to the full system A0 (variant − A0, paired by seed); "
            "(0) = identical in every seed. A5 uses a new random draw per seed. ARP and Miscal.: lower = less popular / better calibrated. "
            "CS-R: cold-new games without any history review. Cov.: share of candidate target games in at least one list of the group. CBF "
            "share: share of listed games outside the EASE set (in A5 drawn at random). Mainstream players have F = 0, so A0, A2, A3 and A5 "
            f"give them the EASE lists; A1 gives another top-10 to {d10:,} and another top-20 to {d20:,} of the {int(mm.sum()):,} scored "
            "mainstream players.\n")
    for K in cfg["eval"]["Ks"]:
        rows, md = [], [f"# Ablation of the proposed system, K = {K} (test phase)\n", note]
        for g, gl in GROUPS:
            disp = []
            for code, nm, label in C.ABLATION:
                d = {"Code": code, "Variant": label}
                for m, ml in ABLATION_METRICS:
                    v = piv.loc[(nm, g, f"{m}@{K}")].values.astype(float)
                    df = v - piv.loc[(C.A0, g, f"{m}@{K}")].values.astype(float)
                    rows.append({"code": code, "variant": label, "model": nm, "group": g, "metric": f"{m}@{K}", "mean": v.mean(),
                                 "std": v.std(ddof=1), "diff_to_A0_mean": df.mean(), "diff_to_A0_std": df.std(ddof=1)})
                    nd = 5 if m in ("niche_recall", "new_recall", "coldstrict_recall") else 4
                    d[ml] = f"{v.mean():.{nd}f} ± {v.std(ddof=1):.{nd}f}"
                    if code != "A0":
                        d[ml] += " (0)" if (df == 0).all() else f" ({df.mean():+.{nd}f})"
                disp.append(d)
            md += [f"\n## {gl}\n", md_table(pd.DataFrame(disp))]
        pd.DataFrame(rows).to_csv(out / f"table_ablation_K{K}.csv", index=False)
        (out / f"table_ablation_K{K}.md").write_text("\n".join(md), encoding="utf-8")


# ----------------------------------------------------------------------------------------------
# sensitivity to the thresholds
# ----------------------------------------------------------------------------------------------
LABEL = {"main": "Main values", "h": "Play time h (hours)", "volume": "Explorer: distinct games", "active": "Explorer: active months",
         "tagdiv": "Explorer: tag diversity, top %", "nicheshare": "Explorer: niche share, top %", "m": "Niche game: min. reviews m"}
MAIN = {"h": "2", "volume": "20", "active": "6", "tagdiv": "25", "nicheshare": "25", "m": "5"}


def sensitivity_tables(cfg, out):
    d, seeds, sel = source_dir(cfg, "sensitivity"), cfg["eval"]["seeds"], cfg["selected"]
    rows, d1, d2 = [], [], []
    ms = lambda v, nd: f"{v.mean():.{nd}f} ± {v.std(ddof=1):.{nd}f}"
    for name in ["main"] + [s[0] for s in cfg["sensitivity"]["settings"]]:
        f = name.replace("=", "_")
        info = json.loads((d / f"info_{f}.json").read_text())
        t = read_csv(d / f"agg_seeds_{f}.csv").set_index(["model", "group", "metric", "seed"]).value
        get = lambda m, g, c: np.array([t[(m, g, c, s)] for s in seeds])
        k, _, val = name.partition("=")
        lab = {"Threshold": LABEL[k], "Value": f"{val} (main {MAIN[k]})" if val else "–"}
        row = {**info, "threshold": LABEL[k], "value": val or "main"}
        r1 = {**lab, "Explorers": f"{info['explorers']:,}", "Mainstream": f"{info['mainstream']:,}"}
        for g, gl in GROUPS:
            for sh in ("niche_share", "new_share"):
                v = get("RQ1", g, sh)
                row[f"{g}_rq1_{sh}_mean"], row[f"{g}_rq1_{sh}_std"] = v.mean(), v.std(ddof=1)
                r1[f"{gl} {sh.split('_')[0]} share"] = ms(v, 3)
        for sh in ("niche", "new"):
            row[f"rq1_{sh}_ratio"] = row[f"explorer_rq1_{sh}_share_mean"] / row[f"mainstream_rq1_{sh}_share_mean"]
            r1[f"Ratio {sh}"] = f"{row[f'rq1_{sh}_ratio']:.2f}"
        d1.append(r1)
        for g, gl in GROUPS:
            r2 = {"Group": gl, **lab}
            for m, ml, nd in (("ndcg@10", "NDCG", 4), ("niche_recall@10", "Niche-R", 5), ("new_recall@10", "New-R", 5)):
                e, s_ = get(C.A3, g, m), get(C.A0, g, m)
                for tag, v in (("EASE", e), ("full", s_)):
                    row[f"{g}_{m}_{tag}_mean"], row[f"{g}_{m}_{tag}_std"] = v.mean(), v.std(ddof=1)
                r2[f"{ml} EASE"], r2[f"{ml} full"] = ms(e, nd), ms(s_, nd)
                up = int((s_ > e).sum())
                row[f"{g}_{m}_seeds_full_higher"] = up
                if m == "ndcg@10":
                    row[f"{g}_ndcg_ratio"] = s_.mean() / e.mean()
                    r2["NDCG full / EASE"] = f"{row[f'{g}_ndcg_ratio']:.3f}"
                else:
                    ans = "equal" if (s_ == e).all() else ("yes" if s_.mean() > e.mean() else "no")
                    row[f"{g}_{m}_raised"] = ans
                    r2[f"{ml} raised"] = ans if ans == "equal" else f"{ans} ({up}/{len(seeds)} seeds)"
            d2.append(r2)
        rows.append(row)
    df, d2 = pd.DataFrame(rows), pd.DataFrame(d2)
    df.to_csv(out / "table_sensitivity.csv", index=False)
    q = pd.DataFrame([{"Threshold": r.threshold, "Value": r.value, "Eligible": f"{r.eligible:,}", "Players per group and seed": f"{r.per_seed_per_group:,}",
                       "Niche games": f"{r.niche_games:,}", "Entropy cut-off": f"{r.q_H:.4f}", "NR_u cut-off": f"{r.q_NR:.4f}",
                       "Explorers with F = 0": f"{r.explorers_with_F0:,}", "Training positives": f"{r.train_positives:,}",
                       "Test positives": f"{r.target_positives:,}"} for r in df.itertuples()])
    (out / "table_sensitivity.md").write_text(
        "# Sensitivity to the thresholds (test phase, K = 10)\n\nOne threshold changes at a time; the others keep their main value. Mean ± std "
        "over the seeds. Full = S-Hybrid-P + RR-P "
        f"(ρmax = {sel['rho_max']}, λmax = {sel['lambda_max']}), EASE reg. = {sel['EASE_reg']}; the settings were not tuned again. For h the "
        "training matrix, EASE, the tag profiles and the test positives change too; for the other thresholds the models are the same.\n\n"
        "## Groups and RQ1 shares (share of niche / new games among a player's test positives)\n\n" + md_table(pd.DataFrame(d1))
        + "\n## EASE and the full system, explorers\n\n" + md_table(d2[d2.Group == "Explorers"].drop(columns="Group"))
        + "\n## EASE and the full system, mainstream\n\n" + md_table(d2[d2.Group == "Mainstream"].drop(columns="Group"))
        + "\n\"raised\": the mean of the full system is higher than that of EASE (in brackets: seeds in which it is higher); equal: same value in "
        "every seed (mainstream players have F = 0 and get the EASE list).\n\n## Derived quantities\n\n" + md_table(q), encoding="utf-8")
    return df


# ----------------------------------------------------------------------------------------------
# the tables of the report, in its layout and rounding
# ----------------------------------------------------------------------------------------------
def cell(metric, v, nd=None):
    return f"{100 * v:.{2 if nd is None else nd}f}" if metric in PERCENT else f"{v:.3f}"


def report_tables(cfg, trials, tuned, agg, abl, sig, out):
    """{table: {row: [cells as strings]}}; also written as report_table_<IV..VII>.csv/.md."""
    from src.significance import PAPER, stars
    T, cols = {}, {}
    e = trials["EASE"][tuned["EASE"]]
    T["IV"], cols["IV"] = {}, ["Sel.", "Obj. ×100", "E / M (%)"]
    for m in ORDER:
        if tuned[m] is None:
            T["IV"][SHOW[m]] = ["-"] * 3
            continue
        x = trials[m][tuned[m]]
        T["IV"][SHOW[m]] = [f"{tuned[m]:g}", f"{100 * x['obj'].mean():.2f}±{100 * x['obj'].std(ddof=1):.2f}",
                            f"{100 * (x['exp'] / e['exp']).mean():.0f} / {100 * (x['main'] / e['main']).mean():.0f}"]
    mean = agg.assign(row=agg.model.map(C.ROW_OF)).dropna(subset="row").set_index(["row", "group", "metric"])["mean"]
    cols["V"] = [f"{gl[:4]}. {ml}" for _, gl in GROUPS for _, ml in REPORT_METRICS]
    T["V"] = {lab: [cell(mk, mean[(row, g, f"{mk}@10")]) for g, _ in GROUPS for mk, _ in REPORT_METRICS] for lab, row in REPORT_ROWS_V}
    am = abl.set_index(["model", "group", "metric"])["mean"]
    cols["VI"] = [f"Expl. {ml}" for _, ml in REPORT_METRICS] + ["Main. NDCG"]
    T["VI"] = {}
    for code, nm, _ in C.ABLATION:
        r = [cell(mk, am[(nm, "explorer", f"{mk}@10")]) for mk, _ in REPORT_METRICS] + [cell("ndcg", am[(nm, "mainstream", "ndcg@10")])]
        if code == "A5":  # the report prints this very small value with three decimals
            r[3] = cell("coldstrict_recall", am[(nm, "explorer", "coldstrict_recall@10")], 3)
        T["VI"][code] = r
    s = sig.assign(code=sig.code.fillna("")).set_index(["model", "group", "metric"])
    cols["VII"] = ["Expl. NDCG", "Expl. Niche-R", "Expl. New-R", "Expl. CS-R", "Main. NDCG"]
    T["VII"] = {}
    for code, nm in [(c, n) for c, n, _ in C.ABLATION[1:]] + list(C.BASELINES):
        r = []
        for g, m in [("explorer", x) for x in PAPER] + [("mainstream", "ndcg")]:
            q = s.loc[(nm, g, f"{m}@10")]
            r.append("0" if q.nonzero_pairs == 0 else f"{100 * q.mean_diff:+.2f}{stars(q.p_holm)} r {q.rank_biserial_r:+.2f}")
        T["VII"][code] = r
    titles = {"IV": "Table IV. Hyperparameter search on the validation set", "V": "Table V. Test results for K = 10 (mean over five seeds)",
              "VI": "Table VI. Ablation of the proposed system (test, K = 10)", "VII": "Table VII. Paired tests of the proposed system (A0), K = 10"}
    for k, rows in T.items():
        df = pd.DataFrame([[lab, *r] for lab, r in rows.items()], columns=["Model" if k != "VII" else "A0 vs", *cols[k]])
        df.to_csv(out / f"report_table_{k}.csv", index=False, encoding="utf-8")
        write_md(out / f"report_table_{k}.md", titles[k], "Layout and rounding of the report; NDCG, recalls and differences ×100.", df)
    return T, cols
