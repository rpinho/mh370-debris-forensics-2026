"""Conditional-Poisson likelihood over start bins (FREEZE)."""
import numpy as np
from common import *

EPS = 1e-3
TAU = 180.0
NCF = len(COASTS)


def stock(A, tau=TAU):
    """S[k] = sum_{j<=k} a[j] exp(-(k-j) dt/tau). A: [..., K]."""
    if tau is None or np.isinf(tau):
        return np.cumsum(A, -1)
    r = np.exp(-STEP_DAYS / tau)
    S = np.empty_like(A)
    acc = np.zeros(A.shape[:-1])
    for k in range(A.shape[-1]):
        acc = acc * r + A[..., k]
        S[..., k] = acc
    return S


def intensity(A, model, E=None, tau=TAU, kmax=None):
    """Return lam[B, NCF, K] for model in {'N','C','B'}; E: [NCF, K] effort."""
    a = A[:, :NCF, :]
    if model == "N":
        lam = a.copy()
    else:
        lam = stock(a, tau)
        if model == "B":
            lam = lam * E[None]
    if kmax is not None:
        lam = lam[..., :kmax]
    return lam


def normalise(lam, joint=True, eps=EPS):
    B, C, K = lam.shape
    if joint:
        tot = lam.reshape(B, -1).sum(1)[:, None, None]
        return (1 - eps) * lam / np.maximum(tot, 1e-300) + eps / (C * K)
    tot = lam.sum(2, keepdims=True)
    return (1 - eps) * lam / np.maximum(tot, 1e-300) + eps / K


def loglik(p, ci, ki, w=None):
    """p normalised [B,C,K]; ci, ki finds' coast and step indices; w optional weights (bootstrap counts)."""
    v = np.log(p[:, ci, ki])
    if w is None:
        return v.sum(1)
    return (v * w[None]).sum(1)


def lr_set(ll, thr=1.92):
    return np.where(ll >= ll.max() - thr)[0]


def clusters(ci, ki, days=14):
    """Cluster ids: finds on the same coast within `days` (single linkage in time)."""
    cid = np.full(len(ci), -1); nxt = 0
    for c in np.unique(ci):
        idx = np.where(ci == c)[0]
        o = idx[np.argsort(ki[idx])]
        prev = None
        for i in o:
            if prev is None or (ki[i] - ki[prev]) * STEP_DAYS > days:
                cur = nxt; nxt += 1
            cid[i] = cur; prev = i
    return cid


def bootstrap_weights(cid, nboot, rng):
    """Cluster-bootstrap weights: [nboot, n]."""
    u = np.unique(cid); W = np.zeros((nboot, len(cid)))
    for b in range(nboot):
        pick = rng.choice(u, len(u), replace=True)
        cnt = np.bincount(np.searchsorted(u, pick), minlength=len(u))
        W[b] = cnt[np.searchsorted(u, cid)]
    return W


def sample_finds(p, b, n, rng):
    """Draw n finds (coast, step) from normalised joint p[b]."""
    flat = p[b].ravel(); flat = flat / flat.sum()
    idx = rng.choice(flat.size, n, p=flat)
    return idx // p.shape[2], idx % p.shape[2]
