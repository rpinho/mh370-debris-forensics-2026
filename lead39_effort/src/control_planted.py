"""Control 3 (+4 on planted data): planted-start recovery with finds simulated from model B (effort-thinned)."""
import numpy as np
from common import *
import likelihood as L

NBIN = len(BIN_CENTRES)


def fit_all(P, ci, ki):
    return {m: L.loglik(P[m], ci, ki) for m in P}


def planted(A, E, n, nseed=200, seed=39 + 3, tau=L.TAU, joint=True, E_shift=None, kmax=None, E_truth=None, tau_truth=None):
    """E: effort used in the fit; E_truth: effort used to simulate (default E)."""
    rng = np.random.default_rng(seed)
    lamB = L.intensity(A, "B", E, tau, kmax)
    truthP = L.normalise(L.intensity(A, "B", E if E_truth is None else E_truth, tau if tau_truth is None else tau_truth, kmax), True, eps=0.0)
    P = {"B": L.normalise(lamB, joint), "C": L.normalise(L.intensity(A, "C", None, tau, kmax), joint),
         "N": L.normalise(L.intensity(A, "N", None, tau, kmax), joint)}
    if E_shift is not None:
        for k, Es in E_shift.items():
            P[k] = L.normalise(L.intensity(A, "B", Es, tau, kmax), joint)
    out = {m: dict(err=[], cover=[], est=[]) for m in P}
    dll_BC = []; dll_shift = {k: [] for k in (E_shift or {})}
    for tb in range(NBIN):
        for s in range(nseed):
            ci, ki = L.sample_finds(truthP, tb, n, rng)
            ll = fit_all(P, ci, ki)
            for m in P:
                est = int(ll[m].argmax())
                out[m]["est"].append(est); out[m]["err"].append(est - tb)
                out[m]["cover"].append(tb in L.lr_set(ll[m]))
            dll_BC.append(ll["B"].max() - ll["C"].max())
            for k in dll_shift:
                dll_shift[k].append(ll["B"].max() - ll[k].max())
    summ = {}
    for m in P:
        e = np.array(out[m]["err"]).reshape(NBIN, nseed)
        cv = np.array(out[m]["cover"]).reshape(NBIN, nseed)
        summ[m] = dict(median_abs_err=float(np.median(np.abs(e))), mean_abs_err=float(np.abs(e).mean()),
                       mean_bias_deg_northward=float(-e.mean()),  # bin index increases southward
                       coverage_LR95=float(cv.mean()),
                       per_bin_mean_err_northward=(-e.mean(1)).round(2).tolist(),
                       per_bin_coverage=cv.mean(1).round(3).tolist())
    summ["dll_B_minus_C"] = dict(median=float(np.median(dll_BC)), frac_ge3=float((np.array(dll_BC) >= 3).mean()))
    for k in dll_shift:
        v = np.array(dll_shift[k]); summ[f"dll_B_minus_{k}"] = dict(median=float(np.median(v)), frac_ge2=float((v >= 2).mean()))
    return summ
