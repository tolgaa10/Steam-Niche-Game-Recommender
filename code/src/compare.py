"""Comparison of the reproduced numbers with the references; writes comparison.csv and comparison.md.

Parts: (1) result tables, cell by cell, against the v1.0 tables in runs/*-report-tables; (2) Tables IV-VII as printed in
the report (configs/report_values.yaml, with the listed errata of report v1.0 corrected); (3) numbers of the text and of
Tables II and III; (4) per-seed values computed again against those stored by the runs; (5) Fig. 2, pixel by pixel.
"""
import json

import numpy as np
import pandas as pd

from src import saved as C
from src.common import md_table, read_yaml, source_dir
from src.tables import read_csv

RTOL, ATOL = 1e-9, 1e-12  # floating-point noise only
CSV_KEYS = {"table_tuning_seeds.csv": ["Setting"], "table_main_K10.csv": ["model"], "table_main_K20.csv": ["model"],
            "table_paper_K10.csv": ["model"], "table_ablation_K10.csv": ["code", "group", "metric"],
            "table_ablation_K20.csv": ["code", "group", "metric"], "significance_K10.csv": ["model", "group", "metric"],
            "significance_K20.csv": ["model", "group", "metric"], "significance_coverage.csv": ["K", "model", "group"],
            "table_sensitivity.csv": ["threshold", "value"]}
MD_TABLES = ["table_users_K10.md", "table_users_K20.md", "table_rq1.md", "table_significance_paper.md"]


class Report:
    def __init__(self):
        self.rows = []

    def add(self, part, item, reference, computed, ok):
        self.rows.append({"part": part, "item": item, "reference": reference, "computed": computed, "status": "PASS" if ok else "FAIL"})


def compare_csv(rep, name, ref_dir, out):
    """Every cell of the reference table; numbers with RTOL/ATOL, texts exactly."""
    part, keys = "1 result tables", CSV_KEYS[name]
    a, b = read_csv(ref_dir / name), read_csv(out / name)
    ka, kb = [list(map(tuple, d[keys].astype(str).values)) for d in (a, b)]
    if sorted(ka) != sorted(kb):
        return rep.add(part, name, f"{len(a)} rows", f"{len(b)} rows, other keys", False)
    b = b.iloc[[kb.index(k) for k in ka]].reset_index(drop=True)
    skipped = [c for c in a.columns if c.startswith("Old pool") or c == "Same"]  # comparison with the rule used before v1.0
    n, bad, worst = 0, [], 0.0
    for c in a.columns:
        if c in skipped:
            continue
        if c not in b.columns:
            bad.append(f"column {c} missing")
            continue
        n += len(a)
        if pd.api.types.is_numeric_dtype(a[c]) and pd.api.types.is_numeric_dtype(b[c]):
            x, y = a[c].values.astype(float), b[c].values.astype(float)
            ok = np.isclose(y, x, rtol=RTOL, atol=ATOL, equal_nan=True)
            worst = max(worst, float(np.nanmax(np.abs(x - y), initial=0)))
        else:
            ok = a[c].fillna("").astype(str).values == b[c].fillna("").astype(str).values
        bad += [f"{'/'.join(ka[i])} {c}" for i in np.flatnonzero(~ok)]
    rep.add(part, name, f"{n} cells", f"{n - len(bad)} equal (largest difference {worst:.1e})" + (f"; different: {bad[:5]}" if bad else ""), not bad)


def md_cells(p):
    return [[c.strip() for c in l.strip().strip("|").split("|")] for l in p.read_text(encoding="utf-8").splitlines()
            if l.startswith("|") and not l.startswith("|---")]


def compare_md(rep, name, ref_dir, out):
    a, b = md_cells(ref_dir / name), md_cells(out / name)
    n = sum(map(len, a))
    bad = [(x[0], u, v) for x, y in zip(a, b) for u, v in zip(x, y) if u != v]
    ok = [len(x) for x in a] == [len(y) for y in b] and not bad
    rep.add("1 result tables", name, f"{n} cells", f"{n - len(bad)} equal" + (f"; different: {bad[:5]}" if bad else ""), ok)


def compare_report_tables(rep, T, cols, ref):
    """The printed cells; the errata are compared with the corrected value and listed separately."""
    fix = {(e["table"], e["row"], e["column"]): e for e in ref["errata"]}
    used = []
    for k, rows in T.items():
        want = ref[f"table_{k}"]
        if list(want) != list(rows):
            rep.add("2 report tables", f"Table {k}", list(want), list(rows), False)
            continue
        for lab, cells in rows.items():
            for col, got, printed in zip(cols[k], cells, want[lab], strict=True):
                e = fix.get((k, lab, col))
                if e:
                    assert e["printed_v1_0"] == printed, "errata and table disagree"
                    used.append({"place": f"Table {k}", "item": f"{lab}, {col}", **e, "computed": got})
                    printed = e["correct"]
                rep.add("2 report tables", f"Table {k} | {lab} | {col}" + (" (corrected)" if e else ""), printed, got, got == printed)
    assert len(used) == len(fix)
    return used


def text_values(cfg, trials, tuned, agg, abl, sig, sens, rq, st):
    """{id: computed value as text}, for the ids of report_values.yaml."""
    D = json.loads((source_dir(cfg, "dataset_stats") / "dataset_stats.json").read_text())
    V = json.loads((source_dir(cfg, "tune") / "phase_val_meta.json").read_text())
    a = pd.concat([agg, abl[~abl.model.isin(agg.model)]]).set_index(["model", "group", "metric"])
    E, M = "explorer", "mainstream"
    m = lambda model, g, c: float(a.loc[(model, g, f"{c}@10"), "mean"])
    pm = lambda model, g, c: f"{100 * m(model, g, c):.2f} ± {100 * float(a.loc[(model, g, f'{c}@10'), 'std']):.2f}"
    n = lambda g: " / ".join(f"{a.loc[(C.A0, g, f'{c}@10'), 'n_users_mean']:,.0f}" for c in ("ndcg", "niche_recall", "new_recall", "coldstrict_recall"))
    s = sig.set_index(["model", "group", "metric"])
    q = lambda model, c, col: s.loc[(model, E, f"{c}@10"), col]
    ci = lambda model: f"{100 * q(model, 'ndcg', 'ci95_low'):.2f} to {100 * q(model, 'ndcg', 'ci95_high'):.2f}"
    rqs = rq.groupby(["group", "metric"]).value.agg(["mean", "std"])
    share = lambda g, x: f"{rqs.loc[(g, x), 'mean']:.3f} ± {rqs.loc[(g, x), 'std']:.3f}"
    ratio = lambda x: rqs.loc[(E, x), "mean"] / rqs.loc[(M, x), "mean"]
    v = read_csv(source_dir(cfg, "tune") / "trials_seeds.csv")
    v = v[v.seed.astype(str) != "ref"]
    val_tag, val_ease = v[v.model == "TagCBF"].objective.mean(), trials["EASE"][tuned["EASE"]]["obj"].mean()
    t = sens[sens.value != "main"]
    raised = (t[[f"explorer_{x}_recall@10_seeds_full_higher" for x in ("niche", "new")]] == len(cfg["eval"]["seeds"])).all(axis=1)
    info = lambda name: json.loads((source_dir(cfg, "sensitivity") / f"info_{name.replace('=', '_')}.json").read_text())
    zero_cut = {x[0]: info(x[0])["q_NR"] == 0 for x in cfg["sensitivity"]["settings"]}
    hits = ("niche_recall", "new_recall", "coldstrict_recall")
    mio = lambda x: f"{x / 1e6:.2f} M"
    pop = st.items["pop"].values
    no_cold = ["MostPop", C.RECENT, C.KNN, C.A3, C.W_HYB, C.W_RRG, C.A1]
    zero = max(m(x, g, "coldstrict_recall") for x in no_cold for g in (E, M))
    a5 = {int(q(C.A5, c, "nonzero_pairs")) for c in hits[1:]}
    return {
        "reviews_players_games": f"{mio(D['raw_reviews'])} / {mio(D['players'])} / {D['games_reviewed']:,}",
        "review_period": f"{D['first_review']} - {D['last_review_T']}",
        "split_reviews": " / ".join(mio(D[f"{x}_reviews"]) for x in ("train", "val", "test")),
        "positive_share_h0_h2_h5": " / ".join(f"{D[f'share_positive_h{h}']:.1%}" for h in (0, 2, 5)),
        "eligible_explorers_mainstream": f"{D['eligible']:,} / {D['explorers']:,} / {D['mainstream']:,}",
        "head_games": f"{D['head_games']:,}; {D['head_share_of_history_reviews']:.1%}",
        "niche_games_m3_m5_m10": " / ".join(f"{D[f'niche_games_m{k}']:,}" for k in (3, 5, 10)),
        "new_games_cold_warm": f"{D['cold_new']:,} / {D['warm_new']:,}",
        "ease_games": f"{int(st.items.in_ease.sum()):,}",
        "test_positives_all_niche_new": f"{mio(D['test_positives'])} / {D['test_positives_on_niche']:,} / {D['test_positives_on_new']:,}",
        "cutoffs_entropy_nr_nichepop": f"{D['q_H']:.3f} / {D['q_NR']:.3f} / {pop[st.items.is_niche.values].max():.0f}",
        "zero_hours_share": f"{D['hours_zero_share']:.1%}",
        "validation_eligible_explorers_mainstream": f"{V['eligible']:,} / {V['explorers']:,} / {V['mainstream']:,}",
        "validation_ease_games": f"{V['ease_games']:,}",
        "positives_outside_candidates": f"{D['eligible_test_positives_outside_candidates']:,}",
        "cold_strict_games": f"{int(st.items.is_coldstrict.sum()):,}",
        "players_per_mean_explorers": n(E), "players_per_mean_mainstream": n(M),
        "rq1_niche_share_explorers": share(E, "niche_share"), "rq1_niche_share_mainstream": share(M, "niche_share"),
        "rq1_new_share_explorers": share(E, "new_share"), "rq1_new_share_mainstream": share(M, "new_share"),
        "rq1_ratio_niche_new": f"{ratio('niche_share'):.0f} / {ratio('new_share'):.0f}",
        "ndcg_ease": f"{pm(C.A3, E, 'ndcg')} / {pm(C.A3, M, 'ndcg')}",
        "niche_r_itemknn_ease_tagcbf": " / ".join(pm(x, E, "niche_recall") for x in (C.KNN, C.A3, "TagCBF")),
        "new_r_recentpop": f"{pm(C.RECENT, E, 'new_recall')} / {pm(C.RECENT, M, 'new_recall')}",
        "cs_r_tagcbf": pm("TagCBF", E, "coldstrict_recall"),
        "cs_r_switching": " / ".join(sorted({pm(x, E, "coldstrict_recall") for x in (C.S_G, C.A2, C.S_RRG, C.A0)})),
        "cs_r_of_cf_and_popularity_models": f"{zero:g}",
        "niche_r_rr_global_perplayer": f"{pm(C.W_RRG, E, 'niche_recall')} / {pm(C.A1, E, 'niche_recall')}",
        "ndcg_mainstream_global_lambda_0.5": pm(f"Global_a{cfg['selected']['alpha']}_l0.5", M, "ndcg"),
        "system_ndcg_niche_new_cs": " / ".join(pm(C.A0, E, c) for c in ("ndcg", *hits)),
        "system_ndcg_share_of_ease": f"{m(C.A0, E, 'ndcg') / m(C.A3, E, 'ndcg'):.0%}",
        "sg_rrg_mainstream_ndcg": pm(C.S_RRG, M, "ndcg"),
        "sg_rrg_mainstream_share_of_ease": f"{m(C.S_RRG, M, 'ndcg') / m(C.A3, M, 'ndcg'):.0%}",
        "a4_mainstream_loss": f"{1 - m(C.A4, M, 'ndcg') / m(C.A0, M, 'ndcg'):.0%}",
        "a6_loss_explorers_mainstream": " / ".join(f"{1 - m(C.A6, g, 'ndcg') / m(C.A0, g, 'ndcg'):.0%}" for g in (E, M)),
        "a5_coverage_factor": f"{m(C.A5, E, 'coverage') / m(C.A0, E, 'coverage'):.0f}",
        "tests_in_holm_family": str(len(sig)),
        "vs_ease_ndcg_ci": ci(C.A3), "vs_ease_ndcg_relative": f"{q(C.A3, 'ndcg', 'relative_change_pct'):+.1f}%",
        "vs_ease_ndcg_r": f"{q(C.A3, 'ndcg', 'rank_biserial_r'):+.2f}",
        "vs_ease_niche_r_relative": f"{q(C.A3, 'niche_recall', 'relative_change_pct'):+.0f}%",
        "vs_ease_players_with_other_hit_niche_new_cs": " / ".join(str(q(C.A3, c, "nonzero_pairs")) for c in hits),
        "vs_ease_all_in_favour_of_system": "yes" if all(q(C.A3, c, "pairs_A0_lower") == 0 for c in hits) else "no",
        "a1_ndcg_relative": f"{q(C.A1, 'ndcg', 'relative_change_pct'):+.1f}%",
        "a5_players_with_other_hit": " / ".join(map(str, sorted(a5))),
        "vs_sg_rrg_ndcg_ci": ci(C.S_RRG),
        "miscal_reduction": f"{1 - m(C.A0, E, 'miscal') / m(C.A3, E, 'miscal'):.0%}",
        "new_r_more_than_five_fold": "yes" if m(C.A0, E, "new_recall") > 5 * m(C.A3, E, "new_recall") else "no",
        "coverage_factor_to_ease": f"{m(C.A0, E, 'coverage') / m(C.A3, E, 'coverage'):.0f}",
        "target_share_of_explorer_ease_lists": f"{m(C.A3, E, 'target_share'):.1%}",
        "tagcbf_less_accurate_on_validation": f"{val_ease / val_tag:.0f}",
        "warm_recall_recentpop_system": f"{100 * m(C.RECENT, E, 'warm_recall'):.2f} / {100 * m(C.A0, E, 'warm_recall'):.2f}",
        "sensitivity_settings_raised_in_all_seeds": f"{int(raised.sum())} / {len(t)}",
        "sensitivity_ndcg_kept": f"{t.explorer_ndcg_ratio.min():.0%} to {t.explorer_ndcg_ratio.max():.0%}",
        "sensitivity_niche_share_ratio": f"{t.rq1_niche_ratio.min():.1f} to {t.rq1_niche_ratio.max():.1f}",
        "sensitivity_new_share_ratio": f"{t.rq1_new_ratio.min():.1f} to {t.rq1_new_ratio.max():.1f}",
        "catalog_games": f"{D['catalog_games']:,}", "duplicate_pairs": str(D["duplicate_pairs_removed"]),
        "test_positives_on_unseen_games": f"{D['test_positives_unseen_share']:.1%}",
        "eligible_without_niche_positive": f"{D['eligible_share_nr_zero']:.1%}; median {D['nr_median']:g}",
        "fewest_reviews_of_a_head_game": f"{pop[st.items.is_head.values].min():.0f}",
        "cold_new_dropped_for_tags": str(D["cold_new_dropped_fewer_than_3_tags"]), "zero_hours_reviews": f"{D['hours_zero']:,}",
        "a4_tagcbf_games_per_top10": f"{10 * m(C.A4, E, 'cbf_share'):g}",
        "system_recall_niche_new": f"{m(C.A0, E, 'niche_recall'):.1%} / {m(C.A0, E, 'new_recall'):.1%}",
        "settings_with_niche_share_cutoff_zero": ", ".join(s_[0] for s_ in cfg["sensitivity"]["settings"]
                                                           if zero_cut[s_[0]])}


def compare_text(rep, values, ref):
    used = []
    for k in sorted(set(ref["text"]) ^ set(values)):
        rep.add("3 text, Tables II-III", k, "-", "id without a counterpart", False)
    for k, (place, printed) in ref["text"].items():
        if k in values:
            e = ref["errata_text"].get(k)
            if e:
                used.append({"place": place, "item": k, "printed_v1_0": printed, **e, "computed": values[k]})
                printed = e["correct"]
            rep.add("3 text, Tables II-III", f"{k} ({place})" + (" (corrected)" if e else ""), printed, values[k], values[k] == printed)
    assert len(used) == len(ref["errata_text"])
    return used


def compare_seeds(rep, item, new, stored):
    key = ["model", "group", "metric", "seed"]
    x = new.set_index(key)[["value", "n_users"]].astype(float)
    y = stored.set_index(key)[["value", "n_users"]].astype(float).reindex(x.index)
    ok = np.isclose(x.values, y.values, rtol=RTOL, atol=ATOL, equal_nan=True)
    rep.add("4 per-seed values", item, f"{len(x)} values", f"{int(ok.all(1).sum())} equal", bool(ok.all()))


def compare_figure(rep, name, ref_dir, out):
    import matplotlib.image as mpi
    a, b = mpi.imread(ref_dir / name), mpi.imread(out / name)
    same = a.shape == b.shape
    d = float((np.abs(a - b).max(-1) > 1 / 255).mean()) if same else 1.0
    rep.add("5 figure", name, f"{a.shape[1]} x {a.shape[0]} pixels", f"{d:.3%} of the pixels differ", same and d < 0.01)


def head_ties(items, phase):
    """How the games with as many reviews as the last head game are divided (niche games are never head games)."""
    r = items[items["pop"] > 0]
    n, cut = int(r.is_head.sum()), int(r[r.is_head]["pop"].min())
    t = r[r["pop"] == cut]
    return {"phase": phase, "games with a review": f"{len(r):,}", "head games (20%)": f"{n:,}", "reviews of the last head game": cut,
            "games with more reviews": f"{int((r['pop'] > cut).sum()):,}", "games with exactly that many": len(t), "of these head": int(t.is_head.sum()),
            "niche": int(t.is_niche.sum()), "neither": int((~t.is_head & ~t.is_niche).sum()), "most reviews of a niche game": int(r[r.is_niche]["pop"].max())}


def write(rep, errata, ties, out, header):
    df = pd.DataFrame(rep.rows)
    df.to_csv(out / "comparison.csv", index=False, encoding="utf-8")
    n_bad = int((df.status == "FAIL").sum())
    L = ["# Comparison with the references", "", header, "", f"**Overall: {'PASS' if not n_bad else 'FAIL'}** ({len(df) - n_bad} of {len(df)} "
         "comparisons pass; one line of part 1 stands for a whole table). All lines: comparison.csv.", "",
         "| Part | Comparisons | PASS | FAIL |", "|---|---|---|---|"]
    for p, d in df.groupby("part"):
        L.append(f"| {p} | {len(d)} | {(d.status == 'PASS').sum()} | {(d.status == 'FAIL').sum()} |")
    L += ["", "## Known errors of report v1.0", "",
          f"The report v1.0 prints {len(errata)} numbers wrongly. The result files of v1.0 were already correct; the numbers will be corrected in the "
          "report v1.1, and the comparison uses the correct values. No result, selection or conclusion depends on them.", "",
          "| Place | Item | Printed in v1.0 | Correct value | Computed here | Reason |", "|---|---|---|---|---|---|"]
    L += [f"| {e['place']} | {e['item']} | {e['printed_v1_0']} | {e['correct']} | {e['computed']} | {e['reason']} |" for e in errata]
    L += ["", "### Note on ties at the head cut-off (Table III and Section III-E, \"pop_i ≤ 268\")", "",
          "The value belongs to the test phase: its definitions are computed from all reviews before 30 September 2022 (training and validation "
          "data; `hist` in the exploratory analysis `eda.py` of v0.2, caption of Table II). The analysis reported 269 reviews for the last head game, and the "
          "report took one less, 268, as the maximum of a niche game. That holds only without ties, and it is wrong in this phase:", "",
          md_table(pd.DataFrame([ties])),
          "Rule for the ties: the head games are the first ceil(0.20 x number of games with a review) rows after sorting the catalog by the number of reviews "
          "(descending). There is no second sort key: the order of games with the same number of reviews is the one left by the pandas default sort "
          "(quicksort, not stable), so it follows neither the game id nor the positive ratio. It is the same in `eda.py` (v0.2) and in `src/data.py`, and with the "
          "pinned package versions it is repeated exactly. The tied games that are not head are niche when at least 70% of their reviews are "
          "positive. In the validation phase the last head game also has 269 reviews (15 games are tied: 7 head, 4 niche, 4 neither), so 268 is not the "
          "maximum there either."]
    if n_bad:
        L += ["", "## FAIL", "", "| Part | Item | Reference | Computed |", "|---|---|---|---|"]
        L += [f"| {r.part} | {r.item} | {r.reference} | {r.computed} |".replace(" | |", " |") for r in df[df.status == "FAIL"].itertuples()]
    L += ["", "## Result tables, per-seed values and figures", "", "| Item | Reference | Computed | Status |", "|---|---|---|---|"]
    L += [f"| {r.item} | {r.reference} | {r.computed} | {r.status} |" for r in df[~df.part.str[0].isin(["2", "3"])].itertuples()]
    L += ["", "## Numbers of the text and of Tables II and III", "", "| Item | Report | Computed | Status |", "|---|---|---|---|"]
    L += [f"| {r.item} | {r.reference} | {r.computed} | {r.status} |" for r in df[df.part.str[0] == "3"].itertuples()]
    L += ["", "Not compared: running times and memory (they depend on the computer; see steps.json of the runs) and two facts about earlier "
          "experiments that the final runs do not contain: the 9.5% NDCG@10 loss under the first selection rule and the single-seed ItemKNN "
          "choice k = 100 (Section IV-A). Table I and Fig. 1 hold no computed numbers (Fig. 1 is drawn again; the fonts "
          "of the computer can change its look).", ""]
    (out / "comparison.md").write_text("\n".join(L), encoding="utf-8")
    return n_bad


def compare_all(cfg, tdir, fdir, out, res, header):
    """res: the dict returned by run_all.tables_and_figures. Returns (number of FAIL, number of comparisons)."""
    rep, ref, ref_dir = Report(), read_yaml("report_values.yaml"), source_dir(cfg, "reference")
    for name in CSV_KEYS:
        compare_csv(rep, name, ref_dir, tdir)
    for name in MD_TABLES:
        compare_md(rep, name, ref_dir, tdir)
    errata = compare_report_tables(rep, res["T"], res["cols"], ref) + compare_text(rep, res["text"], ref)
    compare_seeds(rep, "test run, agg_seeds.csv", res["agg_s"], read_csv(res["st"].dir / "agg_seeds.csv"))
    compare_seeds(rep, "ablation, agg_seeds.csv", res["abl_s"], read_csv(source_dir(cfg, "ablation") / "agg_seeds.csv"))
    compare_seeds(rep, "RQ1 shares, rq1_seeds.csv", res["rq"], read_csv(res["st"].dir / "rq1_seeds.csv"))
    compare_figure(rep, "fig_rerank_lambda.png", ref_dir, fdir)
    return write(rep, errata, head_ties(res["st"].items, "test"), out, header), len(rep.rows)
