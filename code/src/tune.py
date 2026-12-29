"""Validation phase (tuning) with five seeds: 50 trials (ten settings, five values each) x five seeds (Table IV).

Seed layout (the same as the test phase): for seed s, with rng = default_rng(s), the explorer set is a bootstrap sample
(with replacement) of n = #val explorers and the mainstream set is drawn without replacement (same size) from the val
mainstream group; the Random baseline uses seed s. Deterministic models are scored once per player and the seed values
are weighted means of the per-user metrics. Objective of seed s = mean of the two groups' NDCG@10 in that seed.

Each stage is built on the value selected in the stage before it:
    RecentPop W, ItemKNN k, EASE lambda, W-Hybrid alpha    -> highest 5-seed mean objective
    W-Hybrid + Global RR lambda, W-Hybrid + Per-player RR lambda_max,
    S-Hybrid Global rho, S-Hybrid Per-player rho_max,
    S-Hybrid Global + Global RR lambda, S-Hybrid Per-player + Per-player RR lambda_max
                                                            -> group rule on 5-seed means: the explorer and the
       mainstream NDCG@10 means are each >= keep x the selected EASE's mean in the same group; largest admissible.
For information only: for every setting, the objective difference between the selected value and the nearest rival (the
other value with the closest mean objective), paired over seeds, divided by its std (ddof = 1).

The rows with seed = "ref" of trials_seeds.csv are a sixth player set (all val explorers once + one mainstream sample,
the set of the first single-seed tuning); they are kept for the record and not used in any selection.

Outputs: trials_seeds.csv (trial x seed), trials_summary.csv, selected_seeds.json, phase_val_meta.json,
per_user/<trial>.parquet (restart files), samples.npz, checks.json.
"""
import json
import re

import numpy as np
import pandas as pd

from src import data, models, switch
from src.common import grid
from src.metrics import metric_names, weighted_group_mean

MAXOBJ = ["RecentPop", "ItemKNN", "EASE", "Hybrid"]
GROUP = ["GlobalReRank", "PerPlayerReRank", "SHybridGlobal", "SHybridPerPlayer", "SHybridGlobalReRank",
         "SHybridPerPlayerReRank"]
ORDER = MAXOBJ + GROUP
PARAM = {"RecentPop": "W", "ItemKNN": "k", "EASE": "lambda", "Hybrid": "alpha", "GlobalReRank": "lambda",
         "PerPlayerReRank": "lambda_max", "SHybridGlobal": "rho", "SHybridPerPlayer": "rho_max",
         "SHybridGlobalReRank": "lambda", "SHybridPerPlayerReRank": "lambda_max"}
SHOW = {"RecentPop": "RecentPop", "ItemKNN": "ItemKNN", "EASE": "EASE", "Hybrid": "W-Hybrid",
        "GlobalReRank": "W-Hybrid + RR-G", "PerPlayerReRank": "W-Hybrid + RR-P", "SHybridGlobal": "S-Hybrid-G",
        "SHybridPerPlayer": "S-Hybrid-P", "SHybridGlobalReRank": "S-Hybrid-G + RR-G",
        "SHybridPerPlayerReRank": "S-Hybrid-P + RR-P"}


def g(v):
    return f"{float(v):g}"


def num(x):
    x = float(x)
    return int(x) if x.is_integer() else x


def main(cfg, run):
    log, smoke = run.log, run.smoke
    Ks = cfg["eval"]["Ks"]
    keep = cfg["switch"]["keep"]
    seeds = cfg["eval"]["seeds"]
    MET = metric_names(Ks) + [f"cbf_share@{K}" for K in Ks]

    with run.step("data_val_phase"):
        ph = data.Phase(cfg, "val", smoke, log)
        (run.dir / "phase_val_meta.json").write_text(json.dumps(ph.meta, indent=2), encoding="utf-8")
        if smoke:
            assert data.leak_check(cfg, "val", smoke, log), "leak check failed"
    checks = {}

    # ---------- samples (same layout as the test phase) ----------
    u = ph.users
    nU = len(u)
    exp_rows = np.flatnonzero(u.explorer.values)
    main_all = np.flatnonzero(u.mainstream.values)
    n = min(len(exp_rows), cfg["eval"]["max_per_group"])
    W = {}
    for s in seeds:
        rng = np.random.default_rng(s)
        e = rng.choice(exp_rows, size=n, replace=True)
        mm = rng.choice(main_all, size=min(n, len(main_all)), replace=False)
        W[s] = (np.bincount(e, minlength=nU).astype(np.float64), np.bincount(mm, minlength=nU).astype(np.float64))
        ok = (len(e) == ph.meta["explorers"] == W[s][0].sum()) and (len(mm) == ph.meta["explorers"] == W[s][1].sum())
        checks[f"sizes_seed{s}"] = bool(ok)
        log(f"seed {s}: explorer bootstrap {len(e):,} draws ({len(np.unique(e)):,} distinct), "
            f"mainstream {len(mm):,} without replacement; sizes = #val explorers ({ph.meta['explorers']:,}): {ok}")
    # "ref": every explorer once and one mainstream sample (see the module text)
    rng = np.random.default_rng(cfg["eval"]["tune_seed"])
    ref_main = rng.choice(main_all, size=min(len(exp_rows), len(main_all)), replace=False)
    W["ref"] = (np.bincount(exp_rows, minlength=nU).astype(np.float64),
                np.bincount(ref_main, minlength=nU).astype(np.float64))
    union = np.flatnonzero(np.any([W[s][0] + W[s][1] > 0 for s in W], axis=0))
    union = np.union1d(union, exp_rows)
    np.savez(run.dir / "samples.npz", user_id=u.user_id.values,
             **{f"exp_s{s}": W[s][0] for s in W}, **{f"main_s{s}": W[s][1] for s in W})
    log(f"players scored once: {len(union):,} (all {len(exp_rows):,} explorers + mainstream samples of 5 seeds "
        f"+ the set ref)")
    uid_sorted = u.user_id.values

    games = data.load_games(cfg, log)
    with run.step("cf_precompute_val"):
        models.cf_precompute(ph, cfg, log)
    eng = switch.SwitchEngine(ph, cfg, games, log)
    pu_dir = run.dir / "per_user"
    pu_dir.mkdir(exist_ok=True)
    spath, mpath = run.dir / "trials_seeds.csv", run.dir / "trials_summary.csv"
    rows_seed, rows_sum = [], []

    def fname(key):
        return re.sub(r"[^A-Za-z0-9_.=-]+", "_", key)

    def aggregate(df, key, model, value, tuned, seconds):
        ridx = np.searchsorted(uid_sorted, df.user_id.values)
        s_use = [int(value)] if model == "Random" else seeds
        out = {}
        for s in list(s_use) + ["ref"]:
            if model == "Random" and s == "ref" and int(value) != cfg["eval"]["tune_seed"]:
                continue
            r = {"key": key, "model": model, "param": PARAM.get(model, "-"), "value": value, "tuned": tuned,
                 "seed": s}
            for gname, Wg in (("exp", W[s][0]), ("main", W[s][1])):
                w = Wg[ridx]
                for c in MET:
                    if c not in df.columns:
                        continue
                    mv, nu = weighted_group_mean(df[c].values.astype(np.float64), w)
                    r[f"{gname}_{c}"] = mv
                r[f"n_{gname}"] = float(w.sum())
            r["objective"] = 0.5 * (r["exp_ndcg@10"] + r["main_ndcg@10"])
            rows_seed.append(r)
            out[s] = r
        sd = [out[s] for s in s_use]
        objs = np.array([x["objective"] for x in sd])
        summ = {"key": key, "model": model, "param": PARAM.get(model, "-"), "value": value, "tuned": tuned,
                "seconds": round(seconds, 1), "n_seeds": len(sd)}
        for c in ["objective"] + [f"{gn}_{m}" for gn in ("exp", "main") for m in MET]:
            vals = np.array([x.get(c, np.nan) for x in sd], dtype=float)
            summ[c + "_mean"] = float(vals.mean())
            summ[c + "_std"] = float(vals.std(ddof=1)) if len(vals) > 1 else 0.0
        if "ref" in out:
            summ["objective_ref"] = out["ref"]["objective"]
        summ["_seed_obj"] = objs
        summ["_seed_exp"] = np.array([x["exp_ndcg@10"] for x in sd])
        summ["_seed_main"] = np.array([x["main_ndcg@10"] for x in sd])
        rows_sum.append(summ)
        log(f"trial {key}: objective {summ['objective_mean']:.5f} ± {summ['objective_std']:.5f} "
            f"(exp {summ['exp_ndcg@10_mean']:.5f} ± {summ['exp_ndcg@10_std']:.5f}, "
            f"main {summ['main_ndcg@10_mean']:.5f} ± {summ['main_ndcg@10_std']:.5f})")
        return summ

    def save_tables():
        pd.DataFrame(rows_seed).to_csv(spath, index=False)
        pd.DataFrame([{k: v for k, v in r.items() if not k.startswith("_")} for r in rows_sum]).to_csv(mpath, index=False)

    def run_stage(step, items, tuned=True):
        """items: list of (key, model, value, spec). Scores the trials without a saved per-user file in one pass."""
        todo = [x for x in items if not (pu_dir / f"{fname(x[0])}.parquet").exists()]
        times = {}
        res = {}
        if todo:
            with run.step(step):
                r_, times = switch.evaluate(eng, union, [x[3] for x in todo], cfg, log)
            for key, model, value, spec in todo:
                df = r_[switch.spec_name(spec)]
                df.to_parquet(pu_dir / f"{fname(key)}.parquet")
                res[key] = df
        out = {}
        for key, model, value, spec in items:
            df = res.get(key)
            if df is None:
                df = pd.read_parquet(pu_dir / f"{fname(key)}.parquet")
                log(f"  {key}: per-user metrics loaded from an earlier (resumed) pass")
            out[key] = aggregate(df, key, model, value, tuned, times.get(switch.spec_name(spec), 0.0))
        save_tables()
        return out

    G = {m: grid(cfg, m, smoke) for m in ["RecentPop", "ItemKNN", "EASE", "Hybrid", "GlobalReRank",
                                                 "PerPlayerReRank"]}
    G.update({m: grid(cfg, m, smoke) for m in ["SHybridGlobal", "SHybridPerPlayer", "SHybridGlobalReRank",
                                                      "SHybridPerPlayerReRank"]})
    stages = {}

    def best(model):
        t = stages[model]
        vals = sorted(t, key=lambda k: float(t[k]["value"]))
        return max(vals, key=lambda k: t[k]["objective_mean"])  # ties -> smallest value

    def admissible(summ, ease):
        return (summ["exp_ndcg@10_mean"] >= keep * ease["exp_ndcg@10_mean"]
                and summ["main_ndcg@10_mean"] >= keep * ease["main_ndcg@10_mean"])

    def pick_group(model, ease):
        t = stages[model]
        ok = [k for k in t if admissible(t[k], ease)]
        return max(ok, key=lambda k: float(t[k]["value"])) if ok else None

    # untuned baselines (reference)
    run_stage("val_baselines", [(f"Random|s={s}", "Random", s, ("Random", s)) for s in seeds]
              + [("MostPop", "MostPop", "-", ("MostPop",)), ("TagCBF", "TagCBF", "-", ("TagCBF",))], tuned=False)

    stages["RecentPop"] = run_stage("val_recentpop", [(f"RecentPop|W={g(w)}", "RecentPop", w, ("RecentPop", w))
                                                      for w in G["RecentPop"]])
    stages["ItemKNN"] = {}
    for k in G["ItemKNN"]:
        key = f"ItemKNN|k={g(k)}"
        if not (pu_dir / f"{fname(key)}.parquet").exists():
            eng.set_knn(k)
        stages["ItemKNN"].update(run_stage(f"val_itemknn_k{k}", [(key, "ItemKNN", k, ("ItemKNN", k))]))
    eng.W = None
    eng.knn_k = None

    stages["EASE"] = {}
    cur = None
    for lam in G["EASE"]:
        key = f"EASE|lambda={g(lam)}"
        if not (pu_dir / f"{fname(key)}.parquet").exists():
            with run.step(f"val_ease_inverse_l{lam}"):
                eng.set_ease(lam)
            cur = lam
        stages["EASE"].update(run_stage(f"val_ease_l{lam}", [(key, "EASE", lam, ("EASE",))]))
    k_e = best("EASE")
    lam_e = num(stages["EASE"][k_e]["value"])
    ease = stages["EASE"][k_e]
    if cur != lam_e:
        with run.step("val_ease_set_selected"):
            eng.set_ease(lam_e)
    log(f"selected EASE lambda = {lam_e}: reference explorer NDCG@10 {ease['exp_ndcg@10_mean']:.5f}, "
        f"mainstream {ease['main_ndcg@10_mean']:.5f} (thresholds x{keep})")

    stages["Hybrid"] = run_stage("val_hybrid", [(f"Hybrid|lambda={g(lam_e)}|alpha={g(al)}", "Hybrid", al, ("Hybrid", al))
                                                for al in G["Hybrid"]])
    alpha = num(stages["Hybrid"][best("Hybrid")]["value"])
    rr = run_stage("val_rerank", [(f"GlobalReRank|lambda={g(lam_e)}|alpha={g(alpha)}|lambda={g(l)}", "GlobalReRank",
                                   l, ("Global", alpha, l)) for l in G["GlobalReRank"]]
                   + [(f"PerPlayerReRank|lambda={g(lam_e)}|alpha={g(alpha)}|lambda_max={g(l)}", "PerPlayerReRank",
                       l, ("PerPlayer", alpha, l)) for l in G["PerPlayerReRank"]])
    stages["GlobalReRank"] = {k: v for k, v in rr.items() if v["model"] == "GlobalReRank"}
    stages["PerPlayerReRank"] = {k: v for k, v in rr.items() if v["model"] == "PerPlayerReRank"}

    stages["SHybridGlobal"] = run_stage("val_shybrid_global", [
        (f"SHybridGlobal|lambda={g(lam_e)}|rho={g(r)}", "SHybridGlobal", r, ("SGlobal", r)) for r in G["SHybridGlobal"]])
    stages["SHybridPerPlayer"] = run_stage("val_shybrid_perplayer", [
        (f"SHybridPerPlayer|lambda={g(lam_e)}|rho_max={g(r)}", "SHybridPerPlayer", r, ("SPerPlayer", r))
        for r in G["SHybridPerPlayer"]])
    k_g, k_p = pick_group("SHybridGlobal", ease), pick_group("SHybridPerPlayer", ease)
    rho_g = num(stages["SHybridGlobal"][k_g]["value"])
    rho_p = num(stages["SHybridPerPlayer"][k_p]["value"])
    log(f"selected rho = {rho_g}, rho_max = {rho_p}")
    srr = run_stage("val_shybrid_rerank", [
        (f"SHybridGlobalReRank|lambda={g(lam_e)}|rho={g(rho_g)}|lambda={g(l)}", "SHybridGlobalReRank", l,
         ("SGlobalRR", rho_g, l)) for l in G["SHybridGlobalReRank"]] + [
        (f"SHybridPerPlayerReRank|lambda={g(lam_e)}|rho_max={g(rho_p)}|lambda_max={g(l)}", "SHybridPerPlayerReRank",
         l, ("SPerPlayerRR", rho_p, l)) for l in G["SHybridPerPlayerReRank"]])
    stages["SHybridGlobalReRank"] = {k: v for k, v in srr.items() if v["model"] == "SHybridGlobalReRank"}
    stages["SHybridPerPlayerReRank"] = {k: v for k, v in srr.items() if v["model"] == "SHybridPerPlayerReRank"}

    # ---------- selections, gaps, ratios ----------
    sel_key = {m: best(m) for m in MAXOBJ}
    for m in GROUP:
        sel_key[m] = pick_group(m, ease)
    e_exp, e_main = ease["_seed_exp"], ease["_seed_main"]
    for m in ORDER:
        for k, t in stages[m].items():
            t["exp_ratio_seed_mean"] = float(np.mean(t["_seed_exp"] / e_exp))
            t["exp_ratio_seed_std"] = float(np.std(t["_seed_exp"] / e_exp, ddof=1))
            t["main_ratio_seed_mean"] = float(np.mean(t["_seed_main"] / e_main))
            t["main_ratio_seed_std"] = float(np.std(t["_seed_main"] / e_main, ddof=1))
            t["exp_ratio_of_means"] = t["exp_ndcg@10_mean"] / ease["exp_ndcg@10_mean"]
            t["main_ratio_of_means"] = t["main_ndcg@10_mean"] / ease["main_ndcg@10_mean"]
            t["admissible_group_rule"] = bool(admissible(t, ease)) if m in GROUP else ""
            t["selected"] = k == sel_key[m]
            t["stage"] = m
    selected, gaps = {}, {}
    for m in ORDER:
        k = sel_key[m]
        if k is None:
            selected[m] = None
            log(f"WARNING: no admissible value for {m}")
            continue
        t = stages[m]
        sv = t[k]
        selected[m] = num(sv["value"])
        others = [x for x in t if x != k]
        riv = min(others, key=lambda x: abs(t[x]["objective_mean"] - sv["objective_mean"]))
        d = sv["_seed_obj"] - t[riv]["_seed_obj"]
        sd = float(np.std(d, ddof=1))
        gaps[m] = {"rival": num(t[riv]["value"]), "diff_mean": float(d.mean()), "diff_std": sd,
                   "diff_over_std": float(d.mean() / sd) if sd > 0 else float("inf"),
                   "diff_over_larger_trial_std": float(d.mean() / max(sv["objective_std"], t[riv]["objective_std"]))}
        log(f"{m}: selected {selected[m]} (objective {sv['objective_mean']:.5f} ± {sv['objective_std']:.5f}); "
            f"nearest rival {gaps[m]['rival']}: paired diff {d.mean():+.5f} ± {sd:.5f} -> diff/std "
            f"{gaps[m]['diff_over_std']:.2f}")
    for m in ORDER:
        for k, t in stages[m].items():
            for r in rows_sum:
                if r["key"] == k:
                    r.update({c: t[c] for c in ("exp_ratio_seed_mean", "exp_ratio_seed_std", "main_ratio_seed_mean",
                                                "main_ratio_seed_std", "exp_ratio_of_means", "main_ratio_of_means",
                                                "admissible_group_rule", "selected", "stage")})
    save_tables()

    # ---------- checks ----------
    # deterministic model: the same player's metrics do not depend on the seed (scored separately per seed sample)
    if smoke:
        with run.step("smoke_seed_independence"):
            rows0 = np.flatnonzero(W[seeds[0]][0] + W[seeds[0]][1] > 0)
            rows1 = np.flatnonzero(W[seeds[1]][0] + W[seeds[1]][1] > 0)
            specs = [("EASE",), ("SPerPlayer", rho_p), ("Global", alpha, selected["GlobalReRank"] or 0)]
            r0, _ = switch.evaluate(eng, rows0, specs, cfg, log)
            r1, _ = switch.evaluate(eng, rows1, specs, cfg, log)
            ok_all = True
            for sp in specs:
                nm = switch.spec_name(sp)
                a0 = r0[nm].set_index("user_id")
                a1 = r1[nm].set_index("user_id")
                common = a0.index.intersection(a1.index)
                cols = [c for c in MET if c in a0.columns]
                same = bool(np.array_equal(a0.loc[common, cols].to_numpy(), a1.loc[common, cols].to_numpy(),
                                           equal_nan=True)) and len(common) > 0
                ok_all &= same
                log(f"  check {nm}: {len(common)} players in both seed {seeds[0]} and seed {seeds[1]} samples, "
                    f"identical per-user metrics: {same}")
            checks["deterministic_per_user_metrics_seed_independent"] = bool(ok_all)
    mcols = [c for c in pd.DataFrame(rows_seed).columns if c.startswith(("exp_", "main_"))]
    vals = pd.DataFrame(rows_seed)[mcols].to_numpy(dtype=float)
    vals = vals[~np.isnan(vals)]
    checks["metrics_in_0_1"] = bool(np.all((vals >= 0) & (vals <= 1)))
    (run.dir / "checks.json").write_text(json.dumps(checks, indent=2), encoding="utf-8")

    out = {"selected": selected,
           "reference_ease": {"lambda": lam_e, "exp_ndcg@10_mean": ease["exp_ndcg@10_mean"],
                              "exp_ndcg@10_std": ease["exp_ndcg@10_std"],
                              "main_ndcg@10_mean": ease["main_ndcg@10_mean"],
                              "main_ndcg@10_std": ease["main_ndcg@10_std"],
                              "objective_mean": ease["objective_mean"], "objective_std": ease["objective_std"],
                              "keep": keep},
           "selected_trials": {m: {c: stages[m][sel_key[m]][c] for c in
                                   ("objective_mean", "objective_std", "exp_ndcg@10_mean", "exp_ndcg@10_std",
                                    "main_ndcg@10_mean", "main_ndcg@10_std", "exp_ratio_seed_mean",
                                    "exp_ratio_seed_std", "main_ratio_seed_mean", "main_ratio_seed_std",
                                    "exp_ratio_of_means", "main_ratio_of_means")} if sel_key[m] else None
                               for m in ORDER},
           "gap_to_nearest_rival": gaps,
           "rules": {m: ("highest 5-seed mean objective" if m in MAXOBJ else
                         "group rule on 5-seed means (explorer and mainstream NDCG@10 each >= keep x EASE's)")
                     for m in ORDER},
           "seeds": seeds, "n_per_group": int(n), "players_scored": int(len(union)),
           "n_trials_tuned": int(sum(len(stages[m]) for m in ORDER)),
           "trials_per_model": {m: len(stages[m]) for m in ORDER},
           "candidate_rule": cfg["candidate_rule"],
           "checks": checks, "smoke": smoke}
    (run.dir / "selected_seeds.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    log(f"selections (5 seeds): {json.dumps(selected)}")
    log(f"CHECKS: {json.dumps(checks)}")
    assert all(checks.values())
