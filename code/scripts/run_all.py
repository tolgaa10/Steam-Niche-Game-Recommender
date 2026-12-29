"""Reproduces the tables, figures and main numbers of the report and compares them with the references.

    python scripts/run_all.py                  from the run files in runs/ (per-player metrics, lists, per-seed values);
                                               no dataset needed, a few minutes
    python scripts/run_all.py --full           from the dataset: cleaning, phases, tuning, test, ablation, tests,
                                               sensitivity, demo, tables, figures, comparison (about 1.5 to 2 hours)
    python scripts/run_all.py --full --smoke   the same steps on about 2% of the players; tests the code, no comparison
    python scripts/run_all.py --full --resume ../runs/<folder>     continues an interrupted --full run

Output: runs/<YYMMDDHHMM>-reproduce/ with tables/, figures/, comparison.md (PASS/FAIL), comparison.csv, log.txt, note.md;
with --full also stages/<stage>/. Exit code 0 only if every comparison passes.
"""
import argparse
import importlib
import json
import sys
import time

from _cli import add_paths, config

from src import compare, figures, saved as C, significance, tables
from src.common import Run, environment, new_run_dir, resolve
from src.metrics import summarize_seeds

STAGES = [("dataset_stats", "dataset_stats"), ("tune", "tune"), ("test", "test_run"), ("ablation", "ablation"),
          ("sensitivity", "sensitivity"), ("demo", "demo_export")]


def full_stages(cfg, run):
    """Runs the stages one after the other into stages/<stage>/; finished ones (file `done`) are skipped."""
    for key, module in STAGES:
        d = run.dir / "stages" / key
        cfg["sources"][key] = str(d)
        if (d / "done").exists():
            run.log(f"stage {key}: finished earlier, skipped")
            continue
        with run.step(f"stage_{key}"):
            sub = Run(cfg, d, run.smoke)
            try:
                importlib.import_module(f"src.{module}").main(cfg, sub)
            finally:
                sub.close()
            (d / "done").write_text(time.strftime("%Y-%m-%d %H:%M:%S"))


def tables_and_figures(cfg, run, tdir, fdir):
    res = {}
    with run.step("table_IV_tuning"):
        trials, tuned = tables.tuning_table(cfg, tdir)
    with run.step("table_V_main_results"):
        st = C.SavedTest(cfg)
        res["agg_s"], saved = tables.test_aggregate(cfg, st)
        agg = summarize_seeds(res["agg_s"])
        tables.main_tables(cfg, agg, tdir)
        res["rq"] = tables.rq1_table(cfg, st, tdir)
    with run.step("table_VI_ablation"):
        res["abl_s"], asaved = tables.ablation_aggregate(cfg, st, saved)
        abl = summarize_seeds(res["abl_s"])
        tables.ablation_tables(cfg, st, res["abl_s"], asaved, tdir)
    with run.step("table_VII_significance"):
        significance.main(cfg, run, out=tdir, st=st)
        sig = tables.read_csv(tdir / "significance_K10.csv")
    with run.step("sensitivity"):
        sens = tables.sensitivity_tables(cfg, tdir)
    with run.step("figures"):
        figures.flowchart(fdir)
        figures.rerank_lambda(cfg, agg, fdir)
    res["st"] = st
    res["T"], res["cols"] = tables.report_tables(cfg, trials, tuned, agg, abl, sig, tdir)
    res["text"] = compare.text_values(cfg, trials, tuned, agg, abl, sig, sens, res["rq"], st)
    (run.dir / "text_numbers.json").write_text(json.dumps(res["text"], indent=2, ensure_ascii=False), encoding="utf-8")
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--from-runs", action="store_true", help="default")
    mode.add_argument("--full", action="store_true")
    ap.add_argument("--smoke", action="store_true", help="with --full only")
    ap.add_argument("--resume", metavar="FOLDER", help="with --full only")
    add_paths(ap)
    a = ap.parse_args()
    if (a.smoke or a.resume) and not a.full:
        ap.error("--smoke and --resume need --full")
    cfg = config(a)
    if a.full and not (resolve(cfg, "data") / "recommendations.csv").exists():
        sys.exit(f"dataset not found in {resolve(cfg, 'data')}: see data/README.md (python ../data/get_data.py)")
    run = Run(cfg, a.resume or new_run_dir(cfg, "smoke-reproduce" if a.smoke else "reproduce"), a.smoke)
    t0 = time.time()
    if a.full:
        full_stages(cfg, run)
    tdir, fdir = run.dir / "tables", run.dir / "figures"
    tdir.mkdir(exist_ok=True)
    fdir.mkdir(exist_ok=True)
    res = tables_and_figures(cfg, run, tdir, fdir)
    (run.dir / "env.json").write_text(json.dumps(environment(), indent=2), encoding="utf-8")
    kind = "--full" + (" --smoke" if a.smoke else "") if a.full else "--from-runs"
    if a.smoke:
        result, bad = "smoke run finished; the numbers are not compared (about 2% of the players)", 0
    else:
        with run.step("comparison"):
            bad, n = compare.compare_all(cfg, tdir, fdir, run.dir, res, f"Mode: `{kind}`; run folder `{run.dir.name}`.")
        result = f"{'PASS' if not bad else 'FAIL'}: {n - bad} of {n} comparisons pass (comparison.md)"
    peak = max(s["peak_rss_gb"] for s in run.steps)
    src = "\n".join(f"- {k}: `{v if not a.full or k == 'reference' else 'stages/' + k}`" for k, v in cfg["sources"].items()
                    if not (a.smoke and k == "reference"))
    (run.dir / "note.md").write_text(
        f"# {run.dir.name}\n\n- Purpose: reproduce the tables, figures and main numbers of the report.\n- Command: `python scripts/run_all.py {kind}`\n"
        f"- Date: {time.strftime('%Y-%m-%d %H:%M')}\n- Duration: {(time.time() - t0) / 60:.1f} min; peak memory {peak:.1f} GB\n- Result: {result}\n"
        f"- Output: tables/, figures/, text_numbers.json" + ("" if a.smoke else ", comparison.md, comparison.csv") + f"\n\nInput runs:\n\n{src}\n",
        encoding="utf-8")
    run.log(result)
    run.close()
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
