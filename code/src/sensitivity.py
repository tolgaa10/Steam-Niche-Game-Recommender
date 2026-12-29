"""Sensitivity of the main findings to the thresholds of Table III (test phase; one threshold changes at a time).

Settings: configs/sensitivity.yaml. For every setting the test phase is rebuilt from the test history with the changed
threshold (data.build_phase); players are sampled with the seed layout of the test phase; EASE and the full system
S-Hybrid-P + RR-P (selected values of default.yaml) are scored. Only for h (positive play time) do the training matrix,
the test positives and the models change: Gram matrix and EASE (reg. = 50) are computed again. For the other thresholds
the training matrix, history and test positives are checked to be unchanged and the main EASE model is reused.
Check: the rebuilt main phase equals the phase cache, and its results equal the saved test results exactly.

Outputs per setting: agg_seeds_<setting>.csv, info_<setting>.json, checks_<setting>.json, per_user_<setting>_<model>.parquet
(restart files; not in the submitted package). The table is made by tables.sensitivity_tables from agg_seeds and info.
"""
import copy
import gc
import json

import numpy as np
import pandas as pd
import scipy.sparse as sp

from src import data, models, saved as C, switch
from src.common import finish_checks, log_memory, phase_cache_dir, rule_cache_dir, source_dir

KEEP = [f"{m}@{K}" for K in (10, 20) for m in ("ndcg", "recall", "niche_recall", "new_recall", "coldstrict_recall", "arp", "miscal")]
MATRICES = ("_X.npz", "_seen.npz", "_gt.npz")


def same_npz(a, b):
    a, b = sp.load_npz(a).tocsr(), sp.load_npz(b).tocsr()
    return a.shape == b.shape and (a != b).nnz == 0


def build(cfg, vcfg, name, changes_h, smoke, sdir, games, R, log):
    """Builds the phase of one setting; returns {check: bool}. Unchanged matrices are compared and deleted."""
    base = phase_cache_dir(cfg, smoke)
    ck = {}
    meta_p = sdir / "phase_test_meta.json"
    if not (sdir / "done.json").exists():
        data.build_phase(vcfg, "test", smoke, log, R=R, games=games, out_dir=sdir)
        if name == "main":
            for f in ("_items.parquet", "_users.parquet"):
                ck[f"main: rebuilt phase_test{f} equals the phase cache"] = bool(
                    pd.read_parquet(base / f"phase_test{f}").equals(pd.read_parquet(sdir / f"phase_test{f}")))
        if not changes_h:
            for f in MATRICES:
                ck[f"{name}: {f[1:-4]} matrix unchanged"] = same_npz(base / f"phase_test{f}", sdir / f"phase_test{f}")
                (sdir / f"phase_test{f}").unlink()
        a, b = pd.read_parquet(base / "phase_test_items.parquet"), pd.read_parquet(sdir / "phase_test_items.parquet")
        ck[f"{name}: same candidate games and EASE set"] = bool(a.app_id.equals(b.app_id) and a.in_ease.equals(b.in_ease))
        (sdir / "done.json").write_text(json.dumps(ck, indent=2))
    ck = json.loads((sdir / "done.json").read_text())
    m = json.loads(meta_p.read_text())
    log(f"[{name}] eligible {m['eligible']:,}, explorers {m['explorers']:,}, mainstream {m['mainstream']:,}, niche games "
        f"{m['niche_games']:,}, q_H {m['q_H']:.4f}, q_NR {m['q_NR']:.4f}, NR median {m['nr_median']}; checks {all(ck.values())}")
    return ck, m


def load_phase(cfg, smoke, sdir, changes_h, main_ph, log):
    if changes_h:
        return data.Phase(cfg, "test", smoke, log, cdir=sdir)
    ph = copy.copy(main_ph)  # same matrices, new labels and groups
    ph.items, ph.users = pd.read_parquet(sdir / "phase_test_items.parquet"), pd.read_parquet(sdir / "phase_test_users.parquet")
    assert (ph.users.user_id.values == main_ph.users.user_id.values).all()
    for c in ("niche", "new", "cold", "coldstrict", "warm", "target"):
        setattr(ph, f"is_{c}", ph.items[f"is_{c}"].values)
    ph.meta = json.loads((sdir / "phase_test_meta.json").read_text())
    return ph


def main(cfg, run):
    log, smoke, seeds, sel = run.log, run.smoke, cfg["eval"]["seeds"], cfg["selected"]
    log_memory(log, 4.0)
    settings = [["main", None, None, None]] + cfg["sensitivity"]["settings"]
    root = rule_cache_dir(cfg) / "sensitivity" / ("smoke" if smoke else "full")
    sdirs, vcfgs, checks, metas = {}, {}, {}, {}
    for name, sec, key, val in settings:
        v = copy.deepcopy(cfg)
        if sec:
            v[sec][key] = val
        vcfgs[name], sdirs[name] = v, root / name.replace("=", "_")
        sdirs[name].mkdir(parents=True, exist_ok=True)

    # ---------- 1. phases ----------
    games = data.load_games(cfg, log)
    with run.step("build_phases"):
        todo = [s for s in settings if not (sdirs[s[0]] / "done.json").exists()]
        R = data.load_reviews(cfg, smoke, log) if todo else None
        for name, sec, key, val in settings:
            ck, metas[name] = build(cfg, vcfgs[name], name, sec == "labels", smoke, sdirs[name], games, R, log)
            checks.update(ck)
        del R
        gc.collect()
    if smoke:
        with run.step("leak_checks"):
            base = phase_cache_dir(cfg, True)
            for name, cd in (("main", base), ("h=0", sdirs["h=0"]), ("h=5", sdirs["h=5"])):
                checks[f"{name}: leak check"] = data.leak_check(vcfgs[name], "test", True, log, cdir=cd)
    if not smoke:
        checks["main: counts equal the exploratory data analysis"] = data.check_counts(metas["main"], cfg["expected_test_counts"])[0]
        for name, n in cfg["sensitivity"]["expected_explorers"].items():
            checks[f"{name}: explorer count equals the exploratory data analysis ({n:,})"] = metas[name]["explorers"] == n
    bad = [k for k, v in checks.items() if v is False]
    if bad:
        finish_checks(run, checks)

    # ---------- 2. scoring, setting by setting ----------
    main_ph = data.Phase(cfg, "test", smoke, log)
    specs = [("EASE",), ("SPerPlayerRR", sel["rho_max"], sel["lambda_max"])]
    names = [switch.spec_name(s) for s in specs]
    assert names == [C.A3, C.A0]
    B_main = None
    # settings that share the main EASE model first, then the two that refit it
    order = [s for s in settings if s[1] != "labels"] + [s for s in settings if s[1] == "labels"]
    for name, sec, key, val in order:
        fin = run.dir / f"agg_seeds_{name.replace('=', '_')}.csv"
        if fin.exists():
            log(f"[{name}] already scored")
            continue
        refit = sec == "labels"
        ph = load_phase(vcfgs[name], smoke, sdirs[name], refit, main_ph, log)
        u = ph.users
        W_exp, W_main, union = C.draw_samples(u, seeds, cfg["eval"]["max_per_group"])
        n_exp = int(W_exp[seeds[0]].sum())
        log(f"[{name}] players scored {len(union):,}; per seed {n_exp:,} + {int(W_main[seeds[0]].sum()):,}")
        if name == "main":
            Se, Sm = C.load_samples(cfg, ph.users)
            checks["main: samples equal samples.npz"] = all((Se[s] == W_exp[s]).all() and (Sm[s] == W_main[s]).all() for s in seeds)
        with run.step(f"{name}: model"):
            eng = switch.SwitchEngine(ph, cfg, games, log)
            if refit:
                B_main = None
                gc.collect()
                models.cf_precompute(ph, cfg, log)
                eng.set_ease(sel["EASE_reg"])
            else:
                if B_main is None:
                    models.cf_precompute(main_ph, cfg, log)  # no-op when the matrices are in the phase cache
                    eng.set_ease(sel["EASE_reg"])
                    B_main = eng.Bm
                eng.Bm, eng.ease_lam = B_main, sel["EASE_reg"]
        parts = run.dir / "parts" / name.replace("=", "_")
        parts.mkdir(parents=True, exist_ok=True)
        with run.step(f"{name}: scoring"):
            res, lists, _ = switch.evaluate(eng, union, specs, cfg, log, parts_dir=parts, keep_lists=True)
        eng.Bm = None
        del eng
        gc.collect()
        uids = lists[C.A0][0]
        ck = {f"{name}: slot rule of the full system": switch.check_switch_lists(ph, specs[1], uids, lists[C.A0][1], [10, 20], log)}
        mm = u.set_index("user_id").loc[uids, "mainstream"].values
        fmax = float(u.F[u.mainstream].max())
        ck[f"{name}: mainstream F = 0 and lists equal EASE"] = bool(
            fmax == 0 and (lists[C.A0][1][mm] == lists[C.A3][1][mm]).all())
        if name == "main":
            for nm in names:
                old, Lo = C.load_saved(source_dir(cfg, "test"), nm, switch.ease_app_mask(ph), [10, 20])
                ck[f"main: {nm} per-player metrics and lists equal the saved test result"] = bool(
                    len(old) == len(res[nm]) and (Lo == lists[nm][1]).all() and
                    all(np.array_equal(old[c].values, res[nm][c].values.astype(old[c].dtype), equal_nan=True) for c in old))
        saved = {nm: (res[nm], lists[nm][1]) for nm in names}
        agg = C.aggregate(saved, ph, W_exp, W_main, seeds, [10, 20], cols=KEEP, with_coverage=False)
        agg = pd.concat([agg, C.rq1_seeds(u, W_exp, W_main, seeds, shares=("niche", "new"))], ignore_index=True)
        if name == "main":
            o1 = pd.read_csv(source_dir(cfg, "test") / "agg_seeds.csv")
            o2 = pd.read_csv(source_dir(cfg, "test") / "rq1_seeds.csv")
            old = pd.concat([o1, o2]).set_index(["model", "group", "metric", "seed"]).value
            mine = agg.set_index(["model", "group", "metric", "seed"]).value
            d = float(np.nanmax(np.abs(mine.values - old.reindex(mine.index).values)))
            ck[f"main: all seed values equal the test run (max abs diff {d:.1e})"] = bool(d < 1e-12)
        checks.update(ck)
        (run.dir / f"checks_{name.replace('=', '_')}.json").write_text(json.dumps(ck, indent=2, ensure_ascii=False), encoding="utf-8")
        if not all(ck.values()):
            finish_checks(run, checks)
        for nm in names:
            res[nm][["user_id"] + KEEP].to_parquet(run.dir / f"per_user_{name.replace('=', '_')}_{nm}.parquet")
        agg.insert(0, "setting", name)
        info = {"setting": name, "eligible": len(u), "explorers": int(u.explorer.sum()), "mainstream": int(u.mainstream.sum()),
                "per_seed_per_group": n_exp, "niche_games": metas[name]["niche_games"], "q_H": metas[name]["q_H"], "q_NR": metas[name]["q_NR"],
                "explorers_with_F0": int(((u.F == 0) & u.explorer).sum()), "train_positives": metas[name]["train_positives"],
                "target_positives": metas[name]["target_positives_eligible"]}
        (run.dir / f"info_{name.replace('=', '_')}.json").write_text(json.dumps(info, indent=2))
        agg.to_csv(fin, index=False)
        if refit:  # the Gram matrix and the neighbours of this setting are no longer needed (about 2.4 GB)
            for p in models.cf_paths(ph):
                p.unlink(missing_ok=True)
        del res, lists, saved, ph
        gc.collect()

    for p in sorted(run.dir.glob("checks_*.json")):  # also those of an earlier, interrupted pass
        checks.update(json.loads(p.read_text(encoding="utf-8")))
    finish_checks(run, checks)
