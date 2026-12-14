"""Detection prior, detection-weighted arrivals and the frozen likelihoods."""
import numpy as np
from scipy.special import gammaln
import coasts as C
import model

# frozen prior (results/detection_evidence.md): code -> (median, lo90, hi90); None = fixed 1
PRIOR = {"REU": None, "MUS": (0.7, 0.4, 1.0), "MDG": (0.4, 0.15, 1.0), "MOZ": (0.4, 0.15, 1.0),
         "TZA": (0.3, 0.1, 0.8), "ZAF": (0.6, 0.3, 1.0),
         "WA": (0.4, 0.15, 0.8), "SUM": (0.1, 0.02, 0.4), "JAV": (0.15, 0.03, 0.4), "SRL": (0.3, 0.1, 0.6),
         "MDV": (0.4, 0.15, 0.8), "SOM": (0.02, 0.003, 0.1),
         "KEN": (0.25, 0.08, 0.6), "SYC": (0.4, 0.1, 0.8), "CHG": (0.08, 0.02, 0.3), "CCX": (0.25, 0.05, 0.6),
         "IND": (0.25, 0.08, 0.6), "OMY": (0.08, 0.01, 0.3)}
Z90 = 1.6448536


def coast_list(secondary=False):
    return C.FIND + C.ABS_PRIMARY + (C.ABS_SECONDARY if secondary else [])


def draw_p(codes, ndraw, rng, scale_absent=1.0, prior=None):
    """Lognormal draws (sigma from the wider half of the 90% interval, log scale), clipped to [0.001, 1]."""
    prior = PRIOR if prior is None else prior
    P = np.ones((ndraw, len(codes)))
    for k, c in enumerate(codes):
        if prior[c] is None:
            continue
        m, lo, hi = prior[c]
        sig = max(np.log(m / lo), np.log(hi / m) if hi > m else 0) / Z90
        sig = max(sig, 1e-6)
        x = m * np.exp(sig * rng.standard_normal(ndraw))
        if c not in C.FIND:
            x = x * scale_absent
        P[:, k] = np.clip(x, 0.001, 1.0)
    return P


def median_p(codes, scale_absent=1.0, ones=False, prior=None):
    if ones:
        return np.ones(len(codes))
    prior = PRIOR if prior is None else prior
    out = []
    for c in codes:
        v = 1.0 if prior[c] is None else prior[c][0]
        if c not in C.FIND:
            v *= scale_absent
        out.append(min(max(v, 0.001), 1.0))
    return np.array(out)


def kappa_weights(codes, kappa=0.5):
    """(nsteps, ncoast) time factor: kappa before the flaperon find for all coasts except WA."""
    early = model.STEP_DAYS < model.FLAPERON_DAY
    K = np.ones((model.NSTEPS, len(codes)))
    for k, c in enumerate(codes):
        if c != "WA":
            K[early, k] = kappa
    return K


def effective_arrivals(a, codes, kappa=0.5):
    """a: (K, nsteps, R) -> E (K, ncoast) = sum_t a * kappa(t)."""
    idx = [C.REGIONS.index(c) for c in codes]
    return np.einsum("ktc,tc->kc", a[:, :, idx], kappa_weights(codes, kappa))


def loglik(E, P, counts, codes):
    """E (K, nc); P (D, nc) detection draws; counts (nc,). Returns log-lik (D, K) under the frozen rule."""
    counts = np.asarray(counts, float)
    isabs = np.array([c not in C.FIND for c in codes])
    D = E[None, :, :] * P[:, None, :]              # (D, K, nc)
    D = np.maximum(D, 1e-300)
    n = counts.sum()
    n_abs = counts[isabs].sum()
    if n_abs == 0:
        W = D[:, :, ~isabs].sum(-1); A = D[:, :, isabs].sum(-1)
        return n * (np.log(W) - np.log(W + A))
    tot = D.sum(-1, keepdims=True)
    return (counts * (np.log(D) - np.log(tot))).sum(-1) + gammaln(n + 1) - gammaln(counts + 1).sum()


def loglik_full(E, P, counts):
    counts = np.asarray(counts, float)
    D = np.maximum(E[None] * P[:, None], 1e-300)
    tot = D.sum(-1, keepdims=True)
    n = counts.sum()
    return (counts * (np.log(D) - np.log(tot))).sum(-1) + gammaln(n + 1) - gammaln(counts + 1).sum()


def marginal(ll):
    """log mean exp over draws axis 0 -> (K,)"""
    m = ll.max(0)
    return m + np.log(np.exp(ll - m).mean(0))


def ratios(logL):
    return np.exp(logL - logL.max())


def excluded(logL, thr=1 / 20):
    return ratios(logL) < thr
