"""Data of the demo page: demo_data_v2.json, top-20 lists of 50 players with explanations.

Players: 25 random explorers, 15 random mainstream players of the seed-0 sample and 10 further explorers with a correct niche
or new game in the full system's top-10 (numpy default_rng, seed 0). Lists: the saved top-20 lists of EASE, Tag-CBF and
the full system, not recomputed. For the explanations only, the scores of the 50 players are split into their parts:
Tag-CBF score = sum over tags of (TF-IDF weight of the game x weight of the profile); EASE score = sum over the history
positives j of B[j, i]. The lists that follow from these scores are compared with the saved lists (check).
The file holds pseudonyms (P01-P50) only; user ids are not written to the file or to the log.
"""
import json

import numpy as np
import pandas as pd

from src import data, models, saved as C, switch
from src.common import finish_checks, log_memory, resolve, source_dir

SYSTEMS = [("ease", "EASE", C.A3), ("tag_cbf", "Tag-CBF", "TagCBF"), ("full_system", "S-Hybrid-P + RR-P (full system)", C.A0)]


def main(cfg, run):
    log = run.log
    D, K, N = cfg["demo"], cfg["demo"]["top_k"], cfg["demo"]["list_len"]
    nt, ng = D["explain_tags"], D["explain_games"]
    log_memory(log, 3.0)
    ph = data.Phase(cfg, "test", run.smoke, log)
    u, it = ph.users, ph.items
    uid = u.user_id.values
    g = pd.read_csv(resolve(cfg, "data") / "games.csv", usecols=["app_id", "title", "date_release"]).set_index("app_id")
    year = pd.to_datetime(g.date_release, errors="coerce").dt.year
    games = data.load_games(cfg, log)
    tags = games.set_index("app_id")["tags"]
    ease_app = switch.ease_app_mask(ph)
    L, lu = {}, None
    for key, _, nm in SYSTEMS:
        z = np.load(source_dir(cfg, "test") / f"lists_{nm}.npz")
        L[key] = z["lists"][:, :N]
        lu = z["user_id"] if lu is None else lu
        assert (z["user_id"] == lu).all()
    lrow = np.full(len(uid), -1, np.int64)
    lrow[np.searchsorted(uid, lu)] = np.arange(len(lu))

    # ---------- selection (the examples are defined on the top-10) ----------
    _, W_main = C.load_samples(cfg, ph.users)
    rng = np.random.default_rng(D["seed"])
    exp_all = np.flatnonzero(u.explorer.values)
    main_s0 = np.flatnonzero(W_main[0] > 0)
    sel_e = rng.choice(exp_all, D["explorers"], replace=False)
    sel_m = rng.choice(main_s0, D["mainstream"], replace=False)
    A = np.searchsorted(ph.app_ids, L["full_system"][lrow[exp_all]][:, :K])
    liked = np.asarray(ph.gt[np.repeat(exp_all, K), A.ravel()]).reshape(A.shape) > 0
    hit = (liked & ph.is_target[A]).any(1)
    pool = np.setdiff1d(exp_all[hit], sel_e)
    if not run.smoke:
        assert len(pool) >= D["examples"]
    sel_x = rng.choice(pool, min(D["examples"], len(pool)), replace=False)  # the smoke sample can hold fewer
    log(f"explorers with a correct niche or new game in the full system's top-{K}: {int(hit.sum()):,} of {len(exp_all):,}")
    chosen = np.concatenate([sel_e, sel_m, sel_x])

    # ---------- scores of the 50 players, split into parts ----------
    eng = switch.SwitchEngine(ph, cfg, games, log)
    tag_names = sorted({t for ts in tags.loc[ph.app_ids] for t in ts})
    assert len(tag_names) == eng.V.shape[1]
    with run.step("ease_inverse"):
        eng.set_ease(cfg["selected"]["EASE_reg"])
    b = models.Batch(ph, chosen)
    again = {}
    for key, spec in (("ease", ("EASE",)), ("tag_cbf", ("TagCBF",)),
                      ("full_system", ("SPerPlayerRR", cfg["selected"]["rho_max"], cfg["selected"]["lambda_max"]))):
        again[key] = bool((ph.app_ids[eng.lists(b, spec)][:, :N] == L[key][lrow[chosen]]).all())
    prof = (b.Xu @ eng.V).toarray().astype(np.float64)
    nrm = np.linalg.norm(prof, axis=1)
    prof /= np.where(nrm > 0, nrm, 1)[:, None]
    pos_in_ease = np.full(ph.n_items, -1, np.int64)
    pos_in_ease[ph.ease_idx] = np.arange(len(ph.ease_idx))
    parts = []  # per player: (history positives in the EASE set, their rows of B)
    for n in range(len(chosen)):
        j = np.sort(b.Xu[n].indices)
        j = j[pos_in_ease[j] >= 0]
        parts.append((j, np.array(eng.Bm[pos_in_ease[j]], dtype=np.float64)))
    S_ease, S_cbf = eng.comp_ease(b), eng.comp_cbf(b)
    eng.Bm = None

    # ---------- history of the selected players ----------
    R = data.load_reviews(cfg, run.smoke, log)
    m = np.isin(R["user"], uid[chosen]) & (R["day"] < ph.meta["hist_end_day"]) & R["rec"] & (R["hours"] >= cfg["labels"]["pos_hours"])
    H = pd.DataFrame({k: R[k][m] for k in ("user", "app", "hours")})
    del R, m
    yr = lambda app: None if pd.isna(year.get(app, np.nan)) else int(year[app])
    title = lambda app: str(g.title[app]) if app in g.index else None
    info = it.set_index("app_id")
    err = {"ease": 0.0, "cbf": 0.0}
    tag_ok = True

    def explain_tags(n, i):
        nonlocal tag_ok
        r = eng.V[i]
        c = r.data.astype(np.float64) * prof[n, r.indices]
        score = float(c.sum())
        err["cbf"] = max(err["cbf"], abs(score - float(S_cbf[n, i])))
        tag_ok &= {tag_names[t] for t in r.indices} == set(tags[ph.app_ids[i]])
        o = np.lexsort((r.indices, -c))[:nt]
        o = o[c[o] > 0]
        if score <= 0 or len(o) == 0:
            return None
        return {"tags": [{"tag": tag_names[r.indices[x]], "share": round(float(c[x] / score), 4)} for x in o],
                "share_of_score": round(float(c[o].sum() / score), 4)}

    def explain_ease(n, i):
        j, Bj = parts[n]
        c = Bj[:, pos_in_ease[i]]
        score = float(c.sum())
        err["ease"] = max(err["ease"], abs(score - float(S_ease[n, pos_in_ease[i]])))
        o = np.lexsort((j, -c))[:ng]
        o = o[c[o] > 0]
        if score <= 0 or len(o) == 0:
            return None
        ap = ph.app_ids[j[o]]
        return {"because_of": [{"name": title(x), "year": yr(x), "share": round(float(c[k] / score), 4)} for x, k in zip(ap, o)],
                "share_of_score": round(float(c[o].sum() / score), 4)}

    def entries(n, row, key):
        apps = L[key][lrow[row]]
        ease_rank = {int(x): r + 1 for r, x in enumerate(L["ease"][lrow[row]])}
        out, part_rank = [], 0
        for p, app in enumerate(apps, 1):
            app = int(app)
            idx = int(np.searchsorted(ph.app_ids, app))
            i = info.loc[app]
            labels = [lab for lab, c in (("niche", "is_niche"), ("new", "is_new"), ("cold-strict", "is_coldstrict"), ("head", "is_head")) if i[c]]
            e = {"rank": p, "app_id": app, "name": title(app), "year": yr(app), "pop": int(i["pop"]), "labels": labels,
                 "liked_in_test": bool(ph.gt[row, idx] > 0)}
            slot = key == "tag_cbf" or (key == "full_system" and not ease_app[app])
            if key == "full_system":
                e["from_cbf_slot"] = bool(slot)
            if slot:
                e["game_tags"] = [str(t) for t in tags[app][:5]]
                e["explain_tags"] = explain_tags(n, idx)
            else:
                e["explain_ease"] = explain_ease(n, idx)
                if key == "full_system":
                    part_rank += 1
                    er = ease_rank.get(app)
                    e["rank_in_ease"] = er
                    e["rank_in_ease_part"] = part_rank
                    e["rerank_shift"] = None if er is None else er - part_rank
            out.append(e)
        return out

    players, slot_ok = [], True
    groups = [("explorer", False)] * len(sel_e) + [("mainstream", False)] * len(sel_m) + [("explorer", True)] * len(sel_x)
    for n, (row, (grp, ex)) in enumerate(zip(chosen, groups)):
        h = H[H.user == uid[row]].sort_values(["hours", "app"], ascending=[False, True])
        assert len(h) == int(u.n_hist_pos.values[row])
        cnt = pd.Series([t for app in h.app for t in set(tags.get(app, []))], dtype=object).value_counts()
        top = sorted(cnt.items(), key=lambda x: (-x[1], x[0]))[: D["top_tags"]]
        sl = switch.cbf_slots([cfg["selected"]["rho_max"] * np.float64(np.float32(u.F.values[row]))], cfg["eval"]["list_len"])[0][:N]
        lists = {key: entries(n, row, key) for key, _, _ in SYSTEMS}
        slot_ok &= [e["from_cbf_slot"] for e in lists["full_system"]] == sl.tolist()
        players.append({"id": f"P{n + 1:02d}", "group": grp, "example": ex, "note": "örnek" if ex else None,
                        "niche_share_NRu": round(float(u.nr.values[row]), 4), "F": round(float(u.F.values[row]), 4),
                        "n_history_positives": int(u.n_hist_pos.values[row]),
                        "top_tags": [{"tag": t, "games": int(c)} for t, c in top],
                        "most_played_liked_games": [{"name": title(app), "year": yr(app)} for app in h.app.head(D["top_games"])],
                        "lists": lists})
    S = cfg["selected"]
    doc = {"meta": {
        "version": 2,
        "source": f"Test phase (history before 2022-09-30, test window 2022-09-30 to 2022-12-31); saved top-{N} lists of the test run {source_dir(cfg, 'test').name}, not recomputed",
        "candidate_rule": "reviewed_or_new: games with at least one review before the test period, and new games (released in the 90 days before or during the test period, at least three tags); games the player reviewed before are left out",
        "systems": {key: lab for key, lab, _ in SYSTEMS},
        "settings": {"EASE_reg": S["EASE_reg"], "rho_max": S["rho_max"], "lambda_max": S["lambda_max"]},
        "selection_rule": {
            "random_explorers": f"P01–P{D['explorers']:02d}: {D['explorers']} players drawn uniformly without replacement from the {len(exp_all):,} test explorers (numpy default_rng, seed {D['seed']})",
            "random_mainstream": f"P{D['explorers'] + 1:02d}–P{D['explorers'] + D['mainstream']:02d}: {D['mainstream']} players drawn uniformly without replacement from the {len(main_s0):,} mainstream players of the seed-0 test sample (same generator); lists are saved for sampled mainstream players only",
            "examples": f"P{D['explorers'] + D['mainstream'] + 1:02d}–P{len(chosen):02d}, note = 'örnek': {D['examples']} further explorers drawn with the same generator from the {len(pool):,} explorers, not drawn before, for whom the full system's top-{K} has at least one niche or new game that the player liked in the test period. These players are not representative.",
            "explorers_meeting_the_example_condition": int(hit.sum()), "explorers_total": int(len(exp_all))},
        "fields": {
            "niche_share_NRu": "share of niche games among the player's history positives", "F": "share of eligible players with a lower NR_u",
            "top_tags": "most frequent tags of the history positives (each tag once per game; ties alphabetical)",
            "most_played_liked_games": "history positives with the most hours at review time", "pop": "number of reviews before the test period",
            "labels": "niche / new / cold-strict (cold-new without a history review; always also new) / head", "year": "release year in games.csv",
            "liked_in_test": "recommended and played at least 2 hours in the test period",
            "from_cbf_slot": "full system only: the game fills a Tag-CBF slot (game outside the EASE set, pop < 20)",
            "game_tags": "first five tags of the game in games_metadata.json (games ranked by Tag-CBF)",
            "explain_tags": f"games ranked by Tag-CBF (Tag-CBF list, and Tag-CBF slots of the full system): up to {nt} tags with the largest TF-IDF weight of the game × weight of the player's profile; share = part of the game's score (cosine similarity) that comes from the tag; share_of_score = sum over the listed tags",
            "explain_ease": f"games ranked by EASE (EASE list, and the EASE part of the full system): the {ng} history positives j with the largest weight B[j, i] on the game i; share = B[j, i] / score, where the score is the sum over all history positives in the EASE set. Weights can be negative, so a share can be above 1. For the full system the share refers to the EASE score before the re-ranking",
            "rank_in_ease": f"full system, EASE part: rank of the game in the player's EASE list; null when it is not in the EASE top-{N}",
            "rank_in_ease_part": "full system, EASE part: rank among the games of the list that come from EASE (Tag-CBF slots not counted)",
            "rerank_shift": "rank_in_ease − rank_in_ease_part: places the re-ranking moved the game up (positive) or down (negative); null when rank_in_ease is null"},
        "player_ids": "pseudonyms; no user ids are stored"}, "players": players}
    txt = json.dumps(doc, ensure_ascii=False, indent=1)
    (run.dir / "demo_data_v2.json").write_text(txt, encoding="utf-8")

    # ---------- facts and checks ----------
    facts = {}
    for k in (K, N):
        e = [x for p in players if p["group"] == "explorer" for x in p["lists"]["full_system"][:k] if x["from_cbf_slot"]]
        lab = [set(x["labels"]) for x in e]
        facts[f"top-{k}"] = {"slot_games": len(e), "niche": sum("niche" in s for s in lab), "new": sum("new" in s for s in lab),
                             "niche_or_new": sum(bool({"niche", "new"} & s) for s in lab), "cold_strict": sum("cold-strict" in s for s in lab),
                             "liked_in_test": sum(x["liked_in_test"] for x in e), "distinct_games": len({x["app_id"] for x in e})}
        t = [set(x["labels"]) for p in players for x in p["lists"]["tag_cbf"][:k]]
        facts[f"top-{k}"]["tag_cbf_list_games"] = len(t)
        facts[f"top-{k}"]["tag_cbf_list_niche_or_new"] = sum(bool({"niche", "new"} & s) for s in t)
    facts["explorers_meeting_the_example_condition"] = int(hit.sum())
    # the same counts over all explorers (slot games of the saved full-system lists)
    X = L["full_system"][lrow[exp_all]]
    ii = np.searchsorted(ph.app_ids, X)
    off = ~ease_app[X]
    for k in (K, N):
        o = off[:, :k]
        facts[f"all explorers, top-{k}"] = {"slot_games": int(o.sum()), "niche_or_new": int((o & ph.is_target[ii[:, :k]]).sum()),
                                            "new": int((o & ph.is_new[ii[:, :k]]).sum()), "niche": int((o & ph.is_niche[ii[:, :k]]).sum())}
    (run.dir / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
    log(f"facts: {json.dumps(facts)}")
    ids = {i for i in uid[chosen].tolist() if i > 100000}
    nums = set()

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                assert "user" not in k.lower()
                if k not in ("app_id", "pop", "year", "rank"):
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
        elif isinstance(o, int) and not isinstance(o, bool):
            nums.add(o)
    walk(players)
    every = [(key, e) for p in players for key, s in p["lists"].items() for e in s]
    checks = {
        f"{len(chosen)} different players ({len(sel_e)} + {len(sel_m)} + {len(sel_x)})": len(players) == len(set(chosen.tolist())) == len(chosen),
        "no user id in the file (keys and integer fields other than game fields)": not (nums & ids),
        f"every list has {N} games": all(len(s) == N for p in players for s in p["lists"].values()),
        "every listed game has a name": all(e["name"] for _, e in every),
        "every listed game has a history review or is new": all(e["pop"] > 0 or "new" in e["labels"] for _, e in every),
        f"every example has a liked niche or new game in the full system's top-{K}": all(
            any(e["liked_in_test"] and {"niche", "new"} & set(e["labels"]) for e in p["lists"]["full_system"][:K]) for p in players if p["example"]),
        "CBF games sit at the slot positions of the rule": bool(slot_ok),
        "mainstream: full system list = EASE list, no shift": all(
            [e["app_id"] for e in p["lists"]["full_system"]] == [e["app_id"] for e in p["lists"]["ease"]]
            and all(e["rerank_shift"] == 0 for e in p["lists"]["full_system"]) for p in players if p["group"] == "mainstream"),
        **{f"{k}: lists that follow from the explained scores equal the saved lists": v for k, v in again.items()},
        "EASE parts add up to the model score (max abs diff below 1e-5)": err["ease"] < 1e-5,
        "Tag-CBF parts add up to the model score (max abs diff below 1e-5)": err["cbf"] < 1e-5,
        "tag names equal the catalog tags of the game": bool(tag_ok),
        "every listed game has an explanation": all((e.get("explain_tags") or e.get("explain_ease")) is not None for _, e in every),
        "info: max abs diff EASE / Tag-CBF": f"{err['ease']:.1e} / {err['cbf']:.1e}",
        "info: listed games without a release year": sum(e["year"] is None for _, e in every),
        "info: EASE explanations with share_of_score above 1": sum(1 for _, e in every if e.get("explain_ease") and e["explain_ease"]["share_of_score"] > 1)}
    finish_checks(run, checks)
