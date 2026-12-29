# 2612281537-dataset-stats

- Purpose: compute the numbers of Table II and the data counts of Section III from the raw dataset. In v1.0 they came from the exploratory analysis of v0.2 (`eda.py`).
- Command: `python scripts/run_dataset_stats.py` (with `--cache` set to an empty folder, so the raw file was read and cleaned again)
- Date: 28 Dec 2026, 15:37
- Duration and peak memory: 2 min (126 s); 3.3 GB
- Input runs: none (dataset)
- Checks: 3 run, 0 failed (checks.json); the test-phase counts equal those of the exploratory analysis
- Feeds: Table II; the numbers in brackets of Table III; counts in Sections III-A, III-D, III-E, III-H and IV-B
- Files: `dataset_stats.json`
