"""Test phase: every model scored once on the test window with the selected settings (Table V, Fig. 2, RQ1).

Two passes over the players: (1) the non-switching models with the full lambda grids of the two W-Hybrid re-rankings,
(2) the S-Hybrid models with the full rho grids. Deterministic models are scored once per player; the seed values are
weighted means over the seed's sample.

Outputs: per_user_<model>.parquet (per-player metrics), lists_<model>.npz (top-20 app ids), samples.npz, agg_seeds.csv,
agg.csv, rq1_seeds.csv, rq1_full_groups.csv, counts_check.json, checks.json, and two small tables with which every
reported number can be computed from this folder without the dataset: test_items.parquet (labels of the candidate games)
and test_players.parquet (group, F and test-positive counts of the scored players).
"""
import gc
import json
import sys

import numpy as np
import pandas as pd

from src import data, models, saved as C, switch
from src.common import finish_checks, grid, log_memory, source_dir
from src.metrics import summarize_seeds

SEL_KEYS = {"RecentPop": "RecentPop_W", "ItemKNN": "ItemKNN_k", "EASE": "EASE_reg", "Hybrid": "alpha",
            "GlobalReRank": "WG_lambda", "PerPlayerReRank": "WP_lambda_max", "SHybridGlobal": "SG_rho",
            "SHybridPerPlayer": "rho_max", "SHybridGlobalReRank": "SG_lambda", "SHybridPerPlayerReRank": "lambda_max"}


def specs_of(cfg):
    """The model variants of the two passes."""
    sel, seeds, al = cfg["selected"], cfg["eval"]["seeds"], cfg["selected"]["alpha"]
    pass1 = [("Random", s) for s in seeds] + [("MostPop",), ("RecentPop", sel["RecentPop_W"]), ("ItemKNN", sel["ItemKNN_k"]),
                                              ("EASE",), ("TagCBF",), ("Hybrid", al)]
    pass1 += [("Global", al, v) for v in grid(cfg, "GlobalReRank", False)]
    pass1 += [("PerPlayer", al, v) for v in grid(cfg, "PerPlayerReRank", False)]
    pass2 = [("SGlobal", v) for v in grid(cfg, "SHybridGlobal", False)]
    pass2 += [("SPerPlayer", v) for v in grid(cfg, "SHybridPerPlayer", False)]
    pass2 += [("SGlobalRR", sel["SG_rho"], sel["SG_lambda"]), ("SPerPlayerRR", sel["rho_max"], sel["lambda_max"])]
    return pass1, pass2


def main(cfg, run):
    log, Ks, seeds, sel = run.log, cfg["eval"]["Ks"], cfg["eval"]["seeds"], cfg["selected"]
    log(f"candidate rule {cfg['candidate_rule']}; settings {json.dumps(sel)}")
    log_memory(log, 4.0)
    checks = {}
    if not run.smoke:  # the smoke grids do not hold the selected values
        vs = source_dir(cfg, "tune")
        tuned = json.loads((vs / "selected_seeds.json").read_text())["selected"]
        checks[f"settings equal the five-seed selections of {vs.name}"] = all(
            tuned[m] is not None and float(tuned[m]) == float(sel[k]) for m, k in SEL_KEYS.items())
        if not all(checks.values()):
            finish_checks(run, checks)
    with run.step("data_test_phase"):
        ph = data.Phase(cfg, "test", run.smoke, log)
    if not run.smoke:
        ok, rows_chk = data.check_counts(ph.meta, cfg["expected_test_counts"])
    else:
        ok, rows_chk = True, []
        checks["leak check of the test phase"] = data.leak_check(cfg, "test", True, log)
    (run.dir / "counts_check.json").write_text(json.dumps(
        {"match": bool(ok), "rows": [{"what": r[0], "expected": r[1], "got": r[2], "ok": bool(r[3])} for r in rows_chk],
         "meta": ph.meta}, indent=2))
    if not ok:
        sys.exit("test-phase counts do not match expected_test_counts: stopping")
    checks["counts equal the exploratory data analysis (full run only)"] = "not checked (smoke)" if run.smoke else True

    u = ph.users
    uid = u.user_id.values
    W_exp, W_main, rows = C.draw_samples(u, seeds, cfg["eval"]["max_per_group"])
    np.savez(run.dir / "samples.npz", user_id=uid, **{f"exp_s{s}": W_exp[s] for s in seeds},
             **{f"main_s{s}": W_main[s] for s in seeds})
    ph.items[C.ITEM_COLS].to_parquet(run.dir / "test_items.parquet")
    u.iloc[rows][C.USER_COLS].reset_index(drop=True).to_parquet(run.dir / "test_players.parquet")
    log(f"players scored: {len(rows):,} (explorers {int(u.explorer.values[rows].sum()):,})")

    games = data.load_games(cfg, log)
    with run.step("cf_precompute_test"):
        models.cf_precompute(ph, cfg, log)
    eng = switch.SwitchEngine(ph, cfg, games, log)
    with run.step("ease_inverse"):
        eng.set_ease(sel["EASE_reg"])
    res, lists, times = {}, {}, {}
    passes = specs_of(cfg)
    for i, specs in enumerate(passes, 1):
        parts = run.dir / "parts" / f"pass{i}"
        parts.mkdir(parents=True, exist_ok=True)
        if i == 1:
            eng.set_knn(sel["ItemKNN_k"])
        with run.step(f"scoring_pass{i}"):
            r_, l_, t_ = switch.evaluate(eng, rows, specs, cfg, log, parts_dir=parts, keep_lists=True)
        res.update(r_), lists.update(l_), times.update(t_)
        eng.W, eng.knn_k = None, None
        gc.collect()
    eng.Bm = None
    for nm, df in res.items():
        df.to_parquet(run.dir / f"per_user_{nm}.parquet")
        np.savez_compressed(run.dir / f"lists_{nm}.npz", user_id=lists[nm][0], lists=lists[nm][1])
    pd.Series(times).to_csv(run.dir / "spec_seconds.csv", header=["seconds"])

    # ---------- checks on the lists ----------
    LE = lists["EASE"][1]
    mm = u.set_index("user_id").loc[lists["EASE"][0], "mainstream"].values
    for spec in passes[1]:
        nm = switch.spec_name(spec)
        checks[f"{nm}: slot rule"] = switch.check_switch_lists(ph, spec, *lists[nm], Ks, log)
        if float(spec[1]) == 0 and len(spec) == 2:
            checks[f"{nm}: identical to EASE"] = bool((lists[nm][1] == LE).all())
        if spec[0].startswith("SPerPlayer"):
            checks[f"{nm}: mainstream identical to EASE"] = bool((lists[nm][1][mm] == LE[mm]).all())

    # ---------- aggregation ----------
    with run.step("aggregate"):
        agg_s = C.aggregate({nm: (df, lists[nm][1]) for nm, df in res.items()}, ph, W_exp, W_main, seeds, Ks)
        agg_s.to_csv(run.dir / "agg_seeds.csv", index=False)
        agg = summarize_seeds(agg_s)
        agg.to_csv(run.dir / "agg.csv", index=False)
        C.rq1_seeds(u, W_exp, W_main, seeds).to_csv(run.dir / "rq1_seeds.csv", index=False)
        pd.DataFrame([{"group": g, "metric": f"{x}_share", "value": float(np.mean((u[f"n_rel_{x}"] / u.n_rel).values[u[g].values]))}
                      for g in ("explorer", "mainstream") for x in ("niche", "new", "target")]
                     ).to_csv(run.dir / "rq1_full_groups.csv", index=False)
    v = agg_s.value.dropna().values
    checks["metrics in [0, 1]"] = bool(((v >= 0) & (v <= 1)).all())
    a10 = agg[agg.metric == "ndcg@10"].set_index(["model", "group"])["mean"].unstack()
    checks["Random NDCG@10 below MostPop"] = bool((a10.loc["Random"] < a10.loc["MostPop"]).all())
    log("NDCG@10 (mean over seeds):\n" + a10.to_string())
    finish_checks(run, checks)
