# 2612202000-report-tables

- Origin: folder `results/` of v1.0 (files of the final candidate rule), copied unchanged
- Purpose: the result tables behind the report v1.0; reference of the comparison in `scripts/run_all.py`
- Command: `python report_v1.py` (v1.0; it called the table scripts one after the other); same step in this package: `python scripts/run_all.py`
- Date: 20 Dec 2026, 19:15-20:00 (`fig_flowchart`: 14 Dec 2026)
- Duration and peak memory: below 10 s for the tables; not logged
- Input runs: `2612201833-tune-5seeds`, `2612201900-test-all`, `2612201915-ablation`, `2612201924-significance`, `2612201925-sensitivity`
- Checks: reproduced cell by cell by `scripts/run_all.py` (`comparison.md` in the `*-reproduce` runs)
- Feeds: Table IV (`table_tuning_seeds`), Table V (`table_main_K10`, `table_paper_K10`), Table VI (`table_ablation_K10`), Table VII (`table_significance_paper`, `significance_K10`), Section V-D (`table_sensitivity`), RQ1 (`table_rq1`), Fig. 1 (`fig_flowchart`), Fig. 2 (`fig_rerank_lambda`)
- Files: `env.json` (computer, package versions, step times) names the original run folders and also some files that are only in the v1.0 material. Left out: tables and figures of the earlier candidate rule and of the single-seed tuning.

Known errors of the report v1.0: five cells of its Table V differ from these files. The files are correct.
