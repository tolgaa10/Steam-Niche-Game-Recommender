"""Models (Section III-F): Random, MostPop, RecentPop, ItemKNN, EASE, Tag-CBF, Hybrid (Eq. 1), ReRank (Eq. 2).

All models score every candidate game of a player (full ranking); games the player reviewed in the
history get -inf. Ties are broken by app_id (lower first): the item axis is sorted by app_id and
`topk_det` orders equal scores by column index.

Memory notes
- ItemKNN and the EASE Gram matrix come from one blocked pass over the item co-occurrence matrix
  X^T X (`cf_precompute`): each block of `cooc_block` items is a sparse x sparse product turned into a
  dense float32 block; the full sparse Gram matrix is never built. The EASE Gram (EASE games only)
  is written block by block into a .npy memmap in the cache and loaded once per lambda.
- EASE is inverted in place with LAPACK Cholesky (spotrf/spotri, overwrite) and B = -P/diag(P) is
  formed in place, so one m x m float32 matrix is in memory (m = 23,491 in the test phase).
"""
import gc

import numpy as np
import scipy.sparse as sp
from scipy.linalg import lapack

NEG = np.float32(-np.inf)


# ----------------------------------------------------------------------------------------------
# deterministic top-K
# ----------------------------------------------------------------------------------------------
def topk_det(S, K, min_value=None, row_chunk=128):
    """Row-wise indices of the K largest entries of S, in descending order, ties broken by the lower
    column index. Entries equal to -inf (or <= min_value) are never selected; missing slots are -1."""
    B, n = S.shape
    out = np.full((B, K), -1, np.int32)
    kk = min(K, n)
    for r0 in range(0, B, row_chunk):
        s = S[r0:r0 + row_chunk]
        b = s.shape[0]
        v = np.partition(s, n - kk, axis=1)[:, n - kk]
        mask = s >= v[:, None]
        mask &= (s > min_value) if min_value is not None else (s > -np.inf)
        rows, cols = np.nonzero(mask)
        if len(rows) == 0:
            continue
        vals = s[rows, cols]
        order = np.lexsort((cols, -vals, rows))
        rows, cols = rows[order], cols[order]
        starts = np.searchsorted(rows, np.arange(b))
        rank = np.arange(len(rows)) - starts[rows]
        k = rank < K
        out[r0 + rows[k], rank[k]] = cols[k]
    return out


def global_rank_score(*keys_desc, app_ids):
    """Score = position in the order given by descending keys (first key first), then app_id."""
    order = np.lexsort((app_ids,) + tuple(-np.asarray(k, np.float64) for k in reversed(keys_desc)))
    s = np.empty(len(app_ids), np.float32)
    s[order] = np.arange(len(app_ids), 0, -1, dtype=np.float32)
    return s


def random_scores(seed, user_ids, app_ids):
    """Seed-dependent uniform scores from a splitmix64 hash of (seed, user, game): reproducible and
    independent of batching."""
    with np.errstate(over="ignore"):
        x = (np.uint64(seed + 1) * np.uint64(0x9E3779B97F4A7C15)) \
            ^ (user_ids.astype(np.uint64)[:, None] * np.uint64(0xC2B2AE3D27D4EB4F)) \
            ^ (app_ids.astype(np.uint64)[None, :] * np.uint64(0x165667B19E3779F9))
        x ^= x >> np.uint64(30)
        x *= np.uint64(0xBF58476D1CE4E5B9)
        x ^= x >> np.uint64(27)
        x *= np.uint64(0x94D049BB133111EB)
        x ^= x >> np.uint64(31)
    return (x >> np.uint64(11)).astype(np.float64) * (2.0 ** -53)


# ----------------------------------------------------------------------------------------------
# collaborative filtering precomputation
# ----------------------------------------------------------------------------------------------
def cf_paths(ph):
    pre = ph.prefix()
    return pre.parent / (pre.name + "_knn.npz"), pre.parent / (pre.name + "_gram.npy")


def cf_precompute(ph, cfg, log):
    """One blocked pass over X^T X: top-kmax cosine neighbours of every game (ItemKNN) and the dense
    float32 Gram matrix of the EASE games (written to a .npy memmap)."""
    knn_path, gram_path = cf_paths(ph)
    if knn_path.exists() and gram_path.exists():
        log(f"CF cache found: {knn_path.name}, {gram_path.name}")
        return
    C = cfg["compute"]
    kmax, bs = C["knn_kmax"], C["cooc_block"]
    X = ph.X.astype(np.float32).tocsr()
    Xt = X.T.tocsr()
    n = X.shape[1]
    cnt = np.diff(Xt.indptr).astype(np.float64)
    inv = np.where(cnt > 0, 1.0 / np.sqrt(np.maximum(cnt, 1)), 0.0).astype(np.float32)
    flops = float(np.square(np.diff(X.indptr).astype(np.float64)).sum())
    log(f"co-occurrence pass: {n:,} games, {X.shape[0]:,} players, sum n_u^2 = {flops:.3g}")
    ease = ph.ease_idx
    m = len(ease)
    pos_in_ease = np.full(n, -1, np.int64)
    pos_in_ease[ease] = np.arange(m)
    tmp_gram = gram_path.with_suffix(".tmp.npy")
    G = np.lib.format.open_memmap(tmp_gram, mode="w+", dtype=np.float32, shape=(m, m))
    nbr = np.full((n, kmax), -1, np.int32)
    sim = np.zeros((n, kmax), np.float32)
    active = np.flatnonzero(cnt > 0)
    for bi, b0 in enumerate(range(0, len(active), bs)):
        blk = active[b0:b0 + bs]
        D = (Xt[blk] @ X).toarray()  # |blk| x n co-occurrence counts (float32, exact)
        e = pos_in_ease[blk]
        ke = e >= 0
        if ke.any():
            G[e[ke]] = D[ke][:, ease]
        D *= inv[None, :]
        D *= inv[blk][:, None]
        D[np.arange(len(blk)), blk] = 0.0  # no self-similarity
        top = topk_det(D, kmax, min_value=0.0)
        nbr[blk] = top
        sim[blk] = np.where(top >= 0, D[np.arange(len(blk))[:, None], np.maximum(top, 0)], 0.0)
        del D
        if bi % 5 == 0:
            log(f"  block {bi + 1}/{(len(active) + bs - 1) // bs}")
    G.flush()
    del G
    gc.collect()
    tmp_gram.replace(gram_path)
    tmp_knn = knn_path.with_name(knn_path.stem + ".tmp.npz")
    np.savez(tmp_knn, nbr=nbr, sim=sim)
    tmp_knn.replace(knn_path)
    log(f"CF cache written: Gram {m:,} x {m:,} float32 ({m * m * 4 / 2**30:.2f} GB), kNN {n:,} x {kmax}")


def knn_matrix(ph, k):
    knn_path, _ = cf_paths(ph)
    z = np.load(knn_path)
    nbr, sim = z["nbr"][:, :k], z["sim"][:, :k]
    n = nbr.shape[0]
    cols = np.repeat(np.arange(n, dtype=np.int32), k)
    rows = nbr.ravel()
    ok = rows >= 0
    # W[i, j] = sim(i, j) for the k most similar games i of target game j
    return sp.csr_matrix((sim.ravel()[ok], (rows[ok], cols[ok])), shape=(n, n))


def ease_weights(ph, lam, log):
    """B = I - P diagMat(1/diag(P)), P = (G + lam I)^-1, computed in place in float32 (Steck 2019)."""
    _, gram_path = cf_paths(ph)
    G = np.load(gram_path)
    m = G.shape[0]
    d = np.arange(m)
    G[d, d] += np.float32(lam)
    A = G.T  # Fortran-contiguous view of the symmetric matrix: LAPACK works in place
    c, info = lapack.spotrf(A, lower=0, clean=0, overwrite_a=1)
    if info != 0:
        raise RuntimeError(f"spotrf failed (info={info}) for lambda={lam}")
    if not np.shares_memory(c, G):
        log("WARNING: spotrf made a copy")
    P, info = lapack.spotri(c, lower=0, overwrite_c=1)
    if info != 0:
        raise RuntimeError(f"spotri failed (info={info})")
    if not np.shares_memory(P, G):
        log("WARNING: spotri made a copy")
        G = np.ascontiguousarray(P.T)
        del P, c
    else:
        del P, c
    # the upper triangle of the Fortran view = lower triangle of G is valid: mirror it
    bs = 2048
    for i0 in range(0, m, bs):
        i1 = min(i0 + bs, m)
        Dg = G[i0:i1, i0:i1]
        Dg[:] = np.tril(Dg) + np.tril(Dg, -1).T
        if i1 < m:
            G[i0:i1, i1:] = G[i1:, i0:i1].T
    dg = G[d, d].copy()
    for j0 in range(0, m, bs):
        j1 = min(j0 + bs, m)
        G[:, j0:j1] *= (-1.0 / dg[j0:j1])[None, :]
    G[d, d] = 0.0
    return G


# ----------------------------------------------------------------------------------------------
# tag-based CBF
# ----------------------------------------------------------------------------------------------
def tfidf_items(ph, games):
    from sklearn.feature_extraction.text import TfidfVectorizer

    tags = games.set_index("app_id").loc[ph.app_ids, "tags"]
    docs = [sorted(set(t)) for t in tags]  # each tag counted once
    vec = TfidfVectorizer(analyzer=lambda d: d, lowercase=False, binary=True, norm="l2", dtype=np.float32)
    V = vec.fit_transform(docs).tocsr()
    return V, len(vec.vocabulary_)


# ----------------------------------------------------------------------------------------------
# batches and the engine
# ----------------------------------------------------------------------------------------------
class Batch:
    def __init__(self, ph, rows):
        u = ph.users
        self.rows = rows
        self.B = len(rows)
        self.uids = u.user_id.values[rows]
        self.Xu = ph.X[u.train_row.values[rows]]
        self.seen = ph.seen[rows].toarray().astype(bool)
        self.gt_dense = ph.gt[rows].toarray().astype(bool)
        self.n_rel = u.n_rel.values[rows]
        self.n_niche = u.n_rel_niche.values[rows]
        self.n_new = u.n_rel_new.values[rows]
        self.n_cold = u.n_rel_cold.values[rows]
        self.n_coldstrict = u.n_rel_coldstrict.values[rows]
        self.n_warm = u.n_rel_warm.values[rows]
        self.F = u.F.values[rows].astype(np.float32)
        onehot = sp.csr_matrix((np.ones(ph.n_items), (np.arange(ph.n_items), ph.cal_class)), shape=(ph.n_items, 3))
        self.hist_cal = np.asarray((self.Xu @ onehot).todense(), dtype=np.float64)
        self.cache = {}


class Engine:
    """Holds the fitted models of one phase and turns a batch of players into top-20 lists."""

    def __init__(self, ph, cfg, games, log):
        self.ph, self.cfg, self.log = ph, cfg, log
        self.L = cfg["eval"]["list_len"]
        it = ph.items
        self.pop_score = global_rank_score(it.mostpop.values, app_ids=ph.app_ids)
        self.recent_score = {}
        self.V, n_tags = tfidf_items(ph, games)
        log(f"Tag-CBF: TF-IDF over {n_tags} tags, {self.V.nnz:,} nonzeros")
        # cold-new games without history reviews cannot have a CF score. Some cold-new games (release
        # date after the history end) were reviewed before release (e.g. early access); they keep
        # their history and can be in the EASE set (decision of the team, logged in the phase meta).
        no_hist = ph.items["pop"].values == 0
        assert not (ph.is_cold & no_hist)[ph.ease_idx].any(), "a cold-new game without history is in EASE"
        log(f"cold-new games: {int(ph.is_cold.sum()):,}; with history reviews {int((ph.is_cold & ~no_hist).sum()):,}; "
            f"in the EASE set {int(ph.is_cold[ph.ease_idx].sum()):,}")
        self.knn_k, self.W = None, None
        self.ease_lam, self.Bm = None, None

    # ----- model state -----
    def set_knn(self, k):
        if self.knn_k != k:
            self.W = knn_matrix(self.ph, k)
            self.knn_k = k

    def set_ease(self, lam):
        if self.ease_lam == lam:
            return
        self.Bm = None
        gc.collect()
        self.Bm = ease_weights(self.ph, lam, self.log)
        self.ease_lam = lam

    def recent(self, W):
        if W not in self.recent_score:
            it = self.ph.items
            self.recent_score[W] = global_rank_score(it[f"recent_{W}"].values, it.mostpop.values,
                                                     app_ids=self.ph.app_ids)
        return self.recent_score[W]

    # ----- component scores of a batch (computed once per batch) -----
    def _masked(self, b, S):
        S[b.seen] = NEG
        return S

    def comp_cbf(self, b):
        if "cbf" not in b.cache:
            prof = (b.Xu @ self.V).toarray()
            nrm = np.linalg.norm(prof, axis=1)
            prof /= np.where(nrm > 0, nrm, 1)[:, None]
            b.cache["cbf"] = np.ascontiguousarray((self.V @ prof.T).T, dtype=np.float32)
        return b.cache["cbf"]

    def comp_ease(self, b):
        if "ease" not in b.cache:
            Xe = b.Xu[:, self.ph.ease_idx]
            b.cache["ease"] = np.asarray(Xe @ self.Bm, dtype=np.float32)
        return b.cache["ease"]

    def comp_hybrid_parts(self, b):
        if "hparts" not in b.cache:
            cand = ~b.seen
            Ch = minmax_rows(self.comp_cbf(b), cand)
            Eh = minmax_rows(self.comp_ease(b), cand[:, self.ph.ease_idx])
            b.cache["hparts"] = (Eh, Ch)
        return b.cache["hparts"]

    def hybrid_scores(self, b, alpha):
        Eh, Ch = self.comp_hybrid_parts(b)
        S = (np.float32(1 - alpha) * Ch).astype(np.float32)
        S[:, self.ph.ease_idx] += np.float32(alpha) * Eh
        return self._masked(b, S)

    # ----- lists -----
    def lists(self, b, spec):
        """spec: ('Random', seed) | ('MostPop',) | ('RecentPop', W) | ('ItemKNN', k) | ('EASE',) |
        ('TagCBF',) | ('Hybrid', alpha) | ('Global', alpha, lam) | ('PerPlayer', alpha, lam_max)"""
        ph, L = self.ph, self.L
        kind = spec[0]
        if kind == "Random":
            out = np.empty((b.B, L), np.int32)
            for r0 in range(0, b.B, 128):
                S = random_scores(spec[1], b.uids[r0:r0 + 128], ph.app_ids)
                S[b.seen[r0:r0 + 128]] = -np.inf
                out[r0:r0 + 128] = topk_det(S, L)
            return out
        if kind == "MostPop":
            S = np.broadcast_to(self.pop_score, (b.B, ph.n_items)).copy()
        elif kind == "RecentPop":
            S = np.broadcast_to(self.recent(spec[1]), (b.B, ph.n_items)).copy()
        elif kind == "ItemKNN":
            self.set_knn(spec[1])
            S = (b.Xu @ self.W).toarray().astype(np.float32)
        elif kind == "EASE":
            S = np.full((b.B, ph.n_items), NEG, np.float32)  # games outside the EASE set have no CF score
            S[:, ph.ease_idx] = self.comp_ease(b)
        elif kind == "TagCBF":
            S = self.comp_cbf(b).copy()
        elif kind == "Hybrid":
            return topk_det(self.hybrid_scores(b, spec[1]), L)
        elif kind in ("Global", "PerPlayer"):
            key = ("hyb", spec[1])
            if key not in b.cache:
                b.cache[key] = self.hybrid_scores(b, spec[1])
            lam_u = np.full(b.B, spec[2], np.float32) if kind == "Global" else np.float32(spec[2]) * b.F
            S = b.cache[key] - lam_u[:, None] * ph.p_hat[None, :]
            return topk_det(S, L)
        else:
            raise ValueError(spec)
        return topk_det(self._masked(b, S), L)


def minmax_rows(S, valid):
    """Min-max normalization of each row over its valid entries; invalid entries and constant rows -> 0."""
    lo = np.where(valid, S, np.inf).min(1)
    hi = np.where(valid, S, -np.inf).max(1)
    rng = hi - lo
    ok = np.isfinite(rng) & (rng > 0)
    scale = np.where(ok, 1.0 / np.where(ok, rng, 1), 0.0).astype(np.float32)
    lo = np.where(ok, lo, 0).astype(np.float32)
    out = (S - lo[:, None]) * scale[:, None]
    out[~valid] = 0.0
    return out.astype(np.float32, copy=False)


def spec_name(spec):
    k = spec[0]
    if k == "Random":
        return f"Random_s{spec[1]}"
    if k in ("MostPop", "EASE", "TagCBF"):
        return k
    if k == "RecentPop":
        return f"RecentPop_W{spec[1]}"
    if k == "ItemKNN":
        return f"ItemKNN_k{spec[1]}"
    if k == "Hybrid":
        return f"Hybrid_a{spec[1]}"
    if k == "Global":
        return f"Global_a{spec[1]}_l{spec[2]}"
    if k == "PerPlayer":
        return f"PerPlayer_a{spec[1]}_l{spec[2]}"
    raise ValueError(spec)
