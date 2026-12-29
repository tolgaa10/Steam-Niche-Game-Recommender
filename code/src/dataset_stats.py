"""Dataset statistics of Table II and the numbers of Sections III-A to III-H that describe the data (from the dataset).

Output: dataset_stats.json. The values equal those of the exploratory data analysis.
"""
import json

import numpy as np

from src import data
from src.common import finish_checks


def main(cfg, run):
    log, smoke = run.log, run.smoke
    with run.step("reviews"):
        R = data.load_reviews(cfg, smoke, log)
        info = json.loads((data.cache_dir(cfg, False) / "reviews_info.json").read_text())
    games = data.load_games(cfg, log)
    T, val_start, test_start = data.bounds(cfg, R["day"].max())
    vs, ts = data.to_day(val_start), data.to_day(test_start)
    day, n = R["day"], len(R["day"])
    pos = {h: R["rec"] & (R["hours"] >= h) for h in (0, 2, 5)}
    with run.step("test_phase"):
        ph = data.Phase(cfg, "test", smoke, log)
    m, it = ph.meta, ph.items
    n_app = int(max(R["app"].max(), games.app_id.max())) + 1
    lab = {c: np.isin(np.arange(n_app), it.app_id.values[it[f"is_{c}"].values]) for c in ("niche", "new", "target")}
    seen = np.bincount(R["app"][day < ts], minlength=n_app) > 0
    tp = R["app"][(day >= ts) & pos[2]]
    niche_ok = (~it.is_head) & (it.pos_ratio >= cfg["games"]["niche_min_pos_ratio"])
    rd, nt = games.release_day.values, games.n_tags.values
    out = {
        "raw_reviews": info["raw_reviews"], "bad_dates": info["bad_dates"], "hours_missing": info["hours_missing"],
        "duplicate_pairs_removed": info["duplicate_pairs_removed"], "clean_reviews": n,
        "players": int(np.count_nonzero(np.bincount(R["user"]))), "games_reviewed": int(np.count_nonzero(np.bincount(R["app"]))),
        "catalog_games": len(games), "release_date_missing": int((rd == data.NO_DATE).sum()), "games_without_tags": int((nt == 0).sum()),
        "first_review": str(data.from_day(day.min())), "last_review_T": str(T.date()), "val_start": str(val_start.date()),
        "test_start": str(test_start.date()), "train_reviews": int((day < vs).sum()),
        "val_reviews": int(((day >= vs) & (day < ts)).sum()), "test_reviews": int((day >= ts).sum()),
        "hours_zero": int((R["hours"] == 0).sum()), "hours_zero_share": float((R["hours"] == 0).mean()),
        "share_recommended": float(R["rec"].mean()), **{f"share_positive_h{h}": float(p.mean()) for h, p in pos.items()},
        "eligible": m["eligible"], "explorers": m["explorers"], "mainstream": m["mainstream"],
        "head_games": m["head_games"], "head_share_of_history_reviews": m["head_share_of_history_reviews"],
        "pop_of_head_cutoff_game": m["pop_of_head_cutoff_game"],
        **{f"niche_games_m{k}": int((niche_ok & (it["pop"] >= k)).sum()) for k in (3, 5, 10)},
        "ease_games": m["ease_games"], "cold_new": m["cold_new"], "warm_new": m["warm_new"], "cold_new_strict": m["cold_new_strict"],
        "cold_new_dropped_fewer_than_3_tags": int(((rd >= ts) & (rd <= data.to_day(T)) & (nt < cfg["games"]["min_tags_new"])).sum()),
        "candidate_games": m["universe_games"], "q_H": m["q_H"], "q_NR": m["q_NR"], "nr_median": m["nr_median"],
        "eligible_share_nr_zero": float((ph.users.nr == 0).mean()),
        "test_positives": len(tp), **{f"test_positives_on_{c}": int(lab[c][tp].sum()) for c in lab},
        "test_positives_on_games_unseen_before_test": int((~seen[tp]).sum()),
        "test_positives_unseen_share": float((~seen[tp]).mean()),
        "eligible_test_positives_outside_candidates": m["target_positives_not_in_candidates"]}
    (run.dir / "dataset_stats.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    log(json.dumps(out, indent=1))
    checks = {"splits add up to the clean reviews": out["train_reviews"] + out["val_reviews"] + out["test_reviews"] == n,
              "niche games for m = 5 equal the phase table": out["niche_games_m5"] == m["niche_games"]}
    if not smoke:
        checks["test-phase counts equal the exploratory data analysis"] = data.check_counts(m, cfg["expected_test_counts"])[0]
    finish_checks(run, checks)
