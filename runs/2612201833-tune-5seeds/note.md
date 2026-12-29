# 2612201833-tune-5seeds

- Original run folder: `val_seeds_20261220-183305`
- Purpose: tune ten settings on the validation window: 5 values each, 5 seeds each (250 runs).
- Command: `python tune_seeds.py` (v1.0); same step in this package: `python scripts/run_tuning.py`
- Date: 20 Dec 2026, 18:33
- Duration and peak memory: 27 min (1,636 s in the steps); 3.5 GB
- Input runs: none (dataset cache)
- Checks: sample sizes of the five seeds, metrics in [0, 1] (checks.json)
- Feeds: Table IV; the selected values in `code/configs/default.yaml`; validation counts of Section IV-A
- Files: `trials_seeds.csv` holds every trial and seed. Added from the v1.0 cache: `phase_val_meta.json` (counts of the validation phase). Left out: `per_user/` (per-player metrics of every trial).

The configuration, log and check files are those of the original run and use its folder and script names (v1.0).
