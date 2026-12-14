"""Fit models to a set of finds (coast index ci, step index ki) and run the frozen statistics."""
import numpy as np
from common import *
import likelihood as L

NBIN = len(BIN_CENTRES)


def models(A, E, tau=L.TAU, joint=True, extra=None, kmax=None):
    P = {"N": L.normalise(L.intensity(A, "N", kmax=kmax), joint),
         "C": L.normalise(L.intensity(A, "C", None, tau, kmax), joint),
         "B": L.normalise(L.intensity(A, "B", E, tau, kmax), joint)}
    for k, Ek in (extra or {}).items():
        P[k] = L.normalise(L.intensity(A, "B", Ek, tau, kmax), joint)
    return P


def profile(P, ci, ki):
    out = {}
    for m, p in P.items():
        ll = L.loglik(p, ci, ki)
        lr = L.lr_set(ll)
        out[m] = dict(ll=ll.round(3).tolist(), best_lat=float(BIN_CENTRES[ll.argmax()]), max_ll=float(ll.max()),
                      lr95_lat=[float(BIN_CENTRES[lr.max()]), float(BIN_CENTRES[lr.min()])], lr95_contiguous=bool(np.all(np.diff(lr) == 1)))
    return out


def bootstrap(P, ci, ki, nboot=1000, seed=39):
    rng = np.random.default_rng(seed)
    cid = L.clusters(ci, ki)
    W = L.bootstrap_weights(cid, nboot, rng)
    est = {}
    for m, p in P.items():
        v = np.log(p[:, ci, ki])  # [B, n]
        # A5: einsum instead of W @ v.T. numpy 2.0.x with macOS Accelerate raises spurious divide/overflow/invalid
        # RuntimeWarnings in that matmul although inputs and result are finite (same values to 1e-13, same argmax).
        llb = np.einsum("bn,mn->bm", W, v)  # [nboot, B]
        assert np.isfinite(llb).all()
        est[m] = BIN_CENTRES[llb.argmax(1)]
    res = {m: dict(ci95=[float(np.percentile(e, 2.5)), float(np.percentile(e, 97.5))], median=float(np.median(e)))
           for m, e in est.items()}
    D = est["B"] - est["N"]
    res["D_B_minus_N"] = dict(median=float(np.median(D)), ci90=[float(np.percentile(D, 5)), float(np.percentile(D, 95))],
                             ci95=[float(np.percentile(D, 2.5)), float(np.percentile(D, 97.5))])
    res["n_clusters"] = int(len(np.unique(cid)))
    return res


def parametric_null_BC(A, E, n, best_C_bin, nsim=500, seed=39 + 1, tau=L.TAU):
    """Data simulated from C at its best bin; distribution of max ll_B - max ll_C."""
    rng = np.random.default_rng(seed)
    P = models(A, E, tau)
    truth = L.normalise(L.intensity(A, "C", None, tau), True, eps=0.0)
    d = []
    for _ in range(nsim):
        ci, ki = L.sample_finds(truth, best_C_bin, n, rng)
        d.append(L.loglik(P["B"], ci, ki).max() - L.loglik(P["C"], ci, ki).max())
    return np.array(d)


def shuffle_across_coasts(P, ci, ki, nperm=500, seed=39 + 4):
    rng = np.random.default_rng(seed)
    real = L.loglik(P["B"], ci, ki).max() - L.loglik(P["C"], ci, ki).max()
    d = []
    for _ in range(nperm):
        kp = rng.permutation(ki)
        d.append(L.loglik(P["B"], ci, kp).max() - L.loglik(P["C"], ci, kp).max())
    d = np.array(d)
    return dict(real_dll_BC=float(real), perm_mean=float(d.mean()), perm_p95=float(np.percentile(d, 95)),
                p=float((d >= real).mean()))
