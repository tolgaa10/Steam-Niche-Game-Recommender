"""S-Hybrid: switching hybrid with per-player slot shares.

For a player, the candidates are split into
    C_E = candidates in the EASE set (pop_i >= 20), ranked by EASE, and
    C_O = the other candidates (pop_i < 20, cold-new games without history included), ranked by Tag-CBF.
With slot share rho_u, position p (1..20) of the final list is a CBF slot iff
    floor(rho_u * p) > floor(rho_u * (p - 1)),
so the top-K holds exactly floor(rho_u * K) CBF slots, spread evenly. CBF slots take the C_O games in order,
the other slots the C_E games in order; when one side runs out, the other fills the remaining slots.

Re-ranking (Eq. 2) acts on the C_E part only: s' = s - lambda_u * p_hat with s = EASE min-max normalized over
the player's C_E candidates (the scale of Hybrid(alpha = 1) + ReRank). The normalization is done in float64,
which keeps the EASE order (rho = 0 and lambda = 0 give exactly the EASE list). The C_O part always keeps
the Tag-CBF order, and the slot positions depend on rho_u only.

Variants (F = strict percentile rank of NR_u, as in the per-player ReRank):
    ('SGlobal', rho)                    rho_u = rho,            lambda_u = 0
    ('SPerPlayer', rho_max)             rho_u = rho_max * F,    lambda_u = 0
    ('SGlobalRR', rho, lam)             rho_u = rho,            lambda_u = lam
    ('SPerPlayerRR', rho_max, lam_max)  rho_u = rho_max * F,    lambda_u = lam_max * F

Per-user metric added for every model: cbf_share@K = share of the top-K games that are in C_O
(outside the EASE set).
"""
import time

import numpy as np
import pandas as pd

from src import models
from src.metrics import evaluate_lists
from src.models import topk_det

SWITCH_KINDS = ("SGlobal", "SPerPlayer", "SGlobalRR", "SPerPlayerRR")


def spec_name(spec):
    k = spec[0]
    if k == "SGlobal":
        return f"SHybG_r{spec[1]}"
    if k == "SPerPlayer":
        return f"SHybP_r{spec[1]}"
    if k == "SGlobalRR":
        return f"SHybG_r{spec[1]}_l{spec[2]}"
    if k == "SPerPlayerRR":
        return f"SHybP_r{spec[1]}_l{spec[2]}"
    return models.spec_name(spec)


def cbf_slots(rho_u, L):
    """B x L boolean: position p (1-based) is a CBF slot iff floor(rho*p) > floor(rho*(p-1))."""
    p = np.arange(1, L + 1, dtype=np.float64)
    r = np.asarray(rho_u, np.float64)[:, None]
    return np.floor(r * p) > np.floor(r * (p - 1))


def rho_lambda(spec, F):
    k = spec[0]
    B = len(F)
    F = F.astype(np.float64)
    if k == "SGlobal":
        return np.full(B, float(spec[1])), np.zeros(B)
    if k == "SPerPlayer":
        return float(spec[1]) * F, np.zeros(B)
    if k == "SGlobalRR":
        return np.full(B, float(spec[1])), np.full(B, float(spec[2]))
    if k == "SPerPlayerRR":
        return float(spec[1]) * F, float(spec[2]) * F
    raise ValueError(spec)


def merge(LE, LO, slots):
    """Fills each position from LO (CBF slot) or LE (other slot), with fall-back when a side runs out."""
    B, L = slots.shape
    out = np.full((B, L), -1, np.int32)
    pe = np.zeros(B, np.int64)
    po = np.zeros(B, np.int64)
    r = np.arange(B)
    for p in range(L):
        ce = LE[r, np.minimum(pe, L - 1)]
        co = LO[r, np.minimum(po, L - 1)]
        a_e = (pe < L) & (ce >= 0)
        a_o = (po < L) & (co >= 0)
        use_o = (slots[:, p] & a_o) | (~a_e & a_o)
        use_e = ~use_o & a_e
        out[use_o, p] = co[use_o]
        out[use_e, p] = ce[use_e]
        po += use_o
        pe += use_e
    return out


class SwitchEngine(models.Engine):
    """models.Engine plus the four S-Hybrid variants; all other specs go to models.Engine.lists."""

    def switch_parts(self, b):
        if "sw" not in b.cache:
            ph, L = self.ph, self.L
            cand = ~b.seen
            candE = cand[:, ph.ease_idx]
            E = self.comp_ease(b).astype(np.float64)
            lo = np.where(candE, E, np.inf).min(1)
            hi = np.where(candE, E, -np.inf).max(1)
            rng = hi - lo
            ok = np.isfinite(rng) & (rng > 0)
            Eh = (E - np.where(ok, lo, 0)[:, None]) / np.where(ok, rng, 1)[:, None]
            Eh[~ok] = 0.0
            Eh[~candE] = -np.inf
            C = self.comp_cbf(b).astype(np.float64)
            C[b.seen] = -np.inf
            C[:, ph.ease_idx] = -np.inf  # C_O only
            LO = topk_det(C, L)
            del C
            b.cache["sw"] = (Eh, LO)
        return b.cache["sw"]

    def lists(self, b, spec):
        if spec[0] not in SWITCH_KINDS:
            return super().lists(b, spec)
        ph, L = self.ph, self.L
        Eh, LO = self.switch_parts(b)
        rho_u, lam_u = rho_lambda(spec, b.F)
        key = ("swE", float(spec[2]) if len(spec) > 2 else 0.0, spec[0].startswith("SPerPlayer"))
        if key not in b.cache:
            if np.any(lam_u != 0):
                S = Eh - lam_u[:, None] * ph.p_hat[ph.ease_idx].astype(np.float64)[None, :]
            else:
                S = Eh
            loc = topk_det(S, L)
            b.cache[key] = np.where(loc >= 0, ph.ease_idx[np.maximum(loc, 0)], -1).astype(np.int32)
        LE = b.cache[key]
        return merge(LE, LO, cbf_slots(rho_u, L))


def ease_app_mask(ph):
    """Boolean over app ids: True for games in the EASE set (C_E side)."""
    m = np.zeros(int(ph.app_ids.max()) + 1, bool)
    m[ph.app_ids[ph.ease_idx]] = True
    return m


def cbf_share(apps, ease_app, Ks):
    """apps: n x L app ids (-1 = empty). Returns {cbf_share@K}: share of listed games outside the EASE set."""
    v = apps >= 0
    a = np.where(v, apps, 0)
    in_e = np.zeros(apps.shape, bool)
    ok = a < len(ease_app)
    in_e[ok] = ease_app[a[ok]]
    out = {}
    for K in Ks:
        vk = v[:, :K]
        out[f"cbf_share@{K}"] = ((~in_e[:, :K] & vk).sum(1) / np.maximum(vk.sum(1), 1)).astype(np.float32)
    return out


def evaluate(engine, rows, specs, cfg, log, parts_dir=None, keep_lists=False, name_fn=None):
    """Scores the players `rows` (indices into ph.users) in batches and evaluates every spec in the same pass
    (components are computed once per batch). With parts_dir, every batch is saved and batches already on disk are skipped
    (restartable). Returns {name: DataFrame of per-user metrics}, with keep_lists also {name: (user_ids, lists of app_ids)},
    and the seconds per spec. Asserts that no list holds a game seen in the history or the same game twice."""
    ph = engine.ph
    bsz = cfg["compute"]["batch_users"]
    Ks = cfg["eval"]["Ks"]
    ease_app = ease_app_mask(ph)
    names = [(name_fn or spec_name)(s) for s in specs]  # name_fn: ablation variants
    res = {nm: [] for nm in names}
    lists = {nm: [] for nm in names}
    times = {nm: 0.0 for nm in names}
    nb = (len(rows) + bsz - 1) // bsz
    for bi in range(nb):
        r = rows[bi * bsz:(bi + 1) * bsz]
        part = parts_dir / f"batch_{bi:04d}.npz" if parts_dir is not None else None
        if part is not None and part.exists():
            z = np.load(part)
            for nm in names:
                res[nm].append(pd.DataFrame({c.split("|", 1)[1]: z[c] for c in z.files
                                             if c.startswith(nm + "|") and not c.endswith("|lists")}))
                if keep_lists:
                    lists[nm].append((z["uids"], z[nm + "|lists"]))
            continue
        b = models.Batch(ph, r)
        save = {"uids": b.uids}
        for spec, nm in zip(specs, names):
            t0 = time.time()
            Lst = engine.lists(b, spec)
            v = Lst >= 0
            assert not b.seen[np.arange(b.B)[:, None], np.maximum(Lst, 0)][v].any(), "seen game in a list"
            srt = np.sort(np.where(v, Lst, -1 - np.arange(Lst.shape[1])[None, :]), axis=1)
            assert not (srt[:, 1:] == srt[:, :-1]).any(), "a game appears twice in a list"
            m = evaluate_lists(ph, b, Lst, Ks)
            apps = np.where(v, ph.app_ids[np.maximum(Lst, 0)], -1).astype(np.int32)
            m.update(cbf_share(apps, ease_app, Ks))
            m["user_id"] = b.uids
            res[nm].append(pd.DataFrame(m))
            times[nm] += time.time() - t0
            if keep_lists:
                lists[nm].append((b.uids, apps))
            if part is not None:
                for k2, v2 in m.items():
                    save[f"{nm}|{k2}"] = v2
                save[f"{nm}|lists"] = apps
        if part is not None:
            tmp = part.with_name(part.stem + ".tmp")  # an interrupted run must not leave a damaged part
            with open(tmp, "wb") as f:
                np.savez(f, **save)
            tmp.replace(part)
        del b
        if bi % 5 == 0 or bi == nb - 1:
            log(f"  batch {bi + 1}/{nb}")
    out = {nm: pd.concat(v, ignore_index=True) for nm, v in res.items()}
    if keep_lists:
        lst = {nm: (np.concatenate([a for a, _ in v]), np.concatenate([c for _, c in v])) for nm, v in lists.items()}
        return out, lst, times
    return out, times


# ----------------------------------------------------------------------------------------------
# checks
# ----------------------------------------------------------------------------------------------
def check_switch_lists(ph, spec, uids, apps, Ks, log):
    """Slot counts and slot contents of one S-Hybrid variant. Returns True when all hold."""
    u = ph.users.set_index("user_id")
    F = u.loc[uids, "F"].values.astype(np.float32)
    rho_u, _ = rho_lambda(spec, F)
    ease_app = ease_app_mask(ph)
    v = apps >= 0
    a = np.where(v, apps, 0)
    in_o = ~ease_app[a] & v
    slots = cbf_slots(rho_u, apps.shape[1])
    ok_pos = bool((in_o == slots).all())  # C_O has far more than 20 games for every player
    ok_cnt = all(bool((in_o[:, :K].sum(1) == np.floor(rho_u * K)).all()) for K in Ks)
    ok_full = bool(v.all())
    log(f"  check {spec_name(spec)}: CBF slots at the rule's positions {ok_pos}; "
        f"#CBF in top-K = floor(rho_u*K) {ok_cnt}; lists full {ok_full}")
    return ok_pos and ok_cnt and ok_full
