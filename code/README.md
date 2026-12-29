# Code

## Install

Python 3.14 (developed and checked with 3.14.0 on Windows 11).

```
cd code
python -m venv .venv
.venv\Scripts\activate          # Linux / macOS: source .venv/bin/activate
pip install -r requirements.txt
```

## One command

```
python scripts/run_all.py
```

computes Tables II–VII, Fig. 1–2, the sensitivity table, the RQ1 shares and the numbers of the text again from the files in `../runs/`, compares them with the references and
writes PASS or FAIL. **No dataset is needed**; it takes under a minute. Output: `../runs/<YYMMDDHHMM>-reproduce/` with `comparison.md`, `comparison.csv`, `tables/`, `figures/`, `note.md`. The exit
code is 0 only when every comparison passes.

| Command | What it does |
|---|---|
| `python scripts/run_all.py` | the same as `--from-runs` (default) |
| `python scripts/run_all.py --full` | everything from the dataset: cleaning, phases, tuning, test, ablation, tests, sensitivity, demo, tables, figures, comparison. About 1.5 hours; about 4 GB of free memory and 7 GB of disk for the cache |
| `python scripts/run_all.py --full --smoke` | the same steps on about 2% of the players; tests the code, compares no numbers |
| `python scripts/run_all.py --full --resume ../runs/<folder>` | continues an interrupted `--full` run |
| `python -m pytest tests -v` | tests with hand-computed values |

In the default mode the per-player metrics are taken from the saved test run and everything after them is computed again. Table II and the counts of Section III are read from
`runs/2612281537-dataset-stats`, the coverage of Random for seeds 1–4 from `agg_seeds.csv` and the RQ1 whole-group means from `rq1_full_groups.csv` of the test run.

## Data

See `../data/README.md` and `python ../data/get_data.py`. Default places, at the top of the repository: `dataset/` for the Kaggle files and `cache/` for the intermediate files (can be deleted at any time). Other places: `--data FOLDER`,
`--cache FOLDER`, or `paths` in `configs/default.yaml`.

## Where every table and figure comes from

`R/` = `../runs/<...>-reproduce/`; the reference tables are in `../runs/2612202000-report-tables/`.

| Report | File | Computed by | From run |
|---|---|---|---|
| Table I | – (literature) | – | – |
| Table II | `runs/2612281537-dataset-stats/dataset_stats.json`; `R/text_numbers.json` | `scripts/run_dataset_stats.py` | dataset |
| Table III | `configs/default.yaml` (values), `configs/sensitivity.yaml` ("also tested") | – | – |
| Table IV | `R/tables/report_table_IV.csv`; details `table_tuning_seeds.*` | `scripts/run_tuning.py`, `src/tables.py` | `2612201833-tune-5seeds` |
| Table V | `R/tables/report_table_V.csv`; with std and K = 20 `table_main_K10.*`, `table_main_K20.*` | `scripts/run_test.py`, `src/tables.py` | `2612201900-test-all` |
| Table VI | `R/tables/report_table_VI.csv`; details `table_ablation_K10.*`, `table_ablation_K20.*` | `scripts/run_ablation.py`, `src/tables.py` | `2612201915-ablation` |
| Table VII | `R/tables/report_table_VII.csv`; CI, p values, all metrics `significance_K10.*`, `significance_K20.*` | `scripts/run_significance.py` | test and ablation runs |
| Fig. 1 | `R/figures/fig_flowchart.*` | `src/figures.py` (drawing, no data) | – |
| Fig. 2 | `R/figures/fig_rerank_lambda.*` | `src/figures.py` | `2612201900-test-all` |
| RQ1 shares (IV-C) | `R/tables/table_rq1.*` | `src/tables.py` | `2612201900-test-all` |
| Players per mean (IV-B) | `R/tables/table_users_K10.md` | `src/tables.py` | `2612201900-test-all` |
| Sensitivity (V-D) | `R/tables/table_sensitivity.*` | `scripts/run_sensitivity.py`, `src/tables.py` | `2612201925-sensitivity` |
| Numbers of the text | `R/text_numbers.json`, last part of `R/comparison.md` | `src/compare.py` | all |
| Demo | `../demo/` | `scripts/run_demo_export.py` | `2612201925-demo-export` |

## Folders

- `configs/`: `default.yaml` (all thresholds, grids, seeds, paths, source runs), `sensitivity.yaml`, `report_values.yaml` (printed numbers of the report, only for the comparison)
- `src/`: `data` (cleaning, phases, labels), `models` (baselines, ItemKNN, EASE, Tag-CBF, W-Hybrid), `switch` (S-Hybrid), `metrics`, `tune`, `test_run`, `ablation`, `significance`, `sensitivity`, `demo_export`, `dataset_stats`, `saved` (reads saved runs), `tables`, `figures`, `compare`, `common`
- `scripts/`: `run_all.py` and one script per stage (`--help` shows the options; each writes a new run folder)
- `tests/`: hand-computed tests

`candidate_rule: all_released` in `default.yaml` is an earlier rule; no reported number uses it.
