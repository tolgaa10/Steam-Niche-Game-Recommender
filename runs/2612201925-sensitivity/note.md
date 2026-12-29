# 2612201925-sensitivity

- Original run folder: `sensitivity_20261220-192544`
- Purpose: change one threshold of Table III at a time (12 settings and the main values); EASE and the proposed system, no retuning.
- Command: `python sensitivity.py` (v1.0); same step in this package: `python scripts/run_sensitivity.py`
- Date: 20 Dec 2026, 19:25
- Duration and peak memory: 35 min (2,077 s); 3.9 GB
- Input runs: `2612201833-tune-5seeds` (selected values), `2612201900-test-all` (check of the main setting)
- Checks: 83 run, 0 failed (checks.json; one file per setting)
- Feeds: sensitivity results of Section V-D (`table_sensitivity`)
- Files: `agg_seeds_<setting>.csv` (values per seed) and `info_<setting>.json` (counts and cut-offs). Left out: `parts/` and the per-player files of every setting.

The configuration, log and check files are those of the original run and use its folder and script names (v1.0).
