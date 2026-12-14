"""Amendment A6 (POST-outcome, 2026-12-14): referee R1 finding 6.
(1) power matrix in planted worlds, (2) pooled / Monte Carlo transport holdout, (3) detection-prior variants
(pre-2018 evidence only; shape variants). Writes results/amend_a6.json. Reads the finds only in part (3).
Usage: python amend_a6.py [power|holdout|prior|all] [nsim]
"""
import os, sys, json, time
import numpy as np
from scipy.stats import chi2 as CHI2, poisson
import model, coasts as C, likelihood as LK, arrivals

ROOT = model.ROOT
OUT = os.path.join(ROOT, "results/amend_a6.json")
NDRAW = 2000
NS = [21, 31, 49, 100]
SCALES = [1.0, 3.0]


# ---------------------------------------------------------------- (1) power
def power(gen, inf, n, scale, nsim, seed, codes):
    """Planted worlds: truth L drawn from half A transport, inference on half B; detection drawn from the prior with
    absent-coast detection x scale in BOTH generation and inference (a correctly specified, best-case world).
    Returns P(bin j excluded at 1/20 | truth L), overall and conditional on zero absent-coast finds."""
    Eg = LK.effective_arrivals(gen, codes, 0.5)
    Ei = LK.effective_arrivals(inf, codes, 0.5)
    Pd = LK.draw_p(codes, NDRAW, np.random.default_rng(7), scale_absent=scale)
    isabs = np.array([c not in C.FIND for c in codes])
    rng = np.random.default_rng(seed)
    K = Eg.shape[0]
    X = np.zeros((K, K)); X0 = np.zeros((K, K)); nz = np.zeros(K); cover = np.zeros(K)
    for L in range(K):
        Ps = LK.draw_p(codes, nsim, rng, scale_absent=scale)
        pi = Eg[L][None] * Ps; pi /= pi.sum(1, keepdims=True)
        for s in range(nsim):
            cnt = rng.multinomial(n, pi[s])
            ex = LK.excluded(LK.marginal(LK.loglik(Ei, Pd, cnt, codes)))
            X[L] += ex; cover[L] += not ex[L]
            if cnt[isabs].sum() == 0:
                nz[L] += 1; X0[L] += ex
    P = X / nsim
    P0 = np.where(nz[:, None] > 0, X0 / np.maximum(nz[:, None], 1), np.nan)
    wrong = (P.sum(1) - np.diag(P))
    wrong0 = np.nansum(P0, 1) - np.nan_to_num(np.diag(P0))
    return dict(n=n, scale_absent=scale, nsim_per_bin=nsim,
                p_excluded=P.round(4).tolist(), coverage_true_bin=(cover / nsim).round(4).tolist(),
                expected_wrong_bins_excluded=wrong.round(3).tolist(),
                p_zero_absent_finds=(nz / nsim).round(4).tolist(),
                p_excluded_given_zero_absent=np.round(P0, 4).tolist(),
                expected_wrong_bins_excluded_given_zero_absent=np.round(wrong0, 3).tolist())


def run_power(nsim):
    R = arrivals.load(); codes = LK.coast_list(False)
    out = {}
    for si, s in enumerate(SCALES):
        for ni, n in enumerate(NS):
            t0 = time.time()
            out["n%d_s%g" % (n, s)] = power(R["halfA"], R["halfB"], n, s, nsim, 6000 + 10 * si + ni, codes)
            print("power n=%d s=%g %.0fs" % (n, s, time.time() - t0), flush=True)
    out["bin_labels"] = model.BIN_LABELS
    out["note"] = ("rows = true bin, columns = bin tested; matched generation/inference (best case); "
                   "absent-coast detection x scale in both; marginalised over the frozen prior; threshold 1/20")
    return out


# ---------------------------------------------------------------- (2) holdout
def run_holdout(nmc=200000, seed=77):
    """Re-test the shipped transport holdout (results/controls_n30.json) with pooled cells and Monte Carlo GoF."""
    H = json.load(open(os.path.join(ROOT, "results/controls_n30.json")))["holdout_transport"]
    G = H["groups"]; names = list(G)
    o = np.array([G[g]["obs"] for g in names], float)
    e = np.array([G[g]["pred_count"] for g in names], float)
    N = int(o.sum()); p = e / e.sum()
    def chi(oo, ee): return (((oo - ee) ** 2) / ee).sum(-1)
    def gstat(oo, ee):
        with np.errstate(divide="ignore", invalid="ignore"):
            t = np.where(oo > 0, oo * np.log(oo / ee), 0.0)
        return 2 * t.sum(-1)
    rng = np.random.default_rng(seed)
    sims = rng.multinomial(N, p, size=nmc).astype(float)
    ee = N * p
    mc = dict(chi2_obs=float(chi(o, ee)), p_mc_chi2=float((chi(sims, ee) >= chi(o, ee) - 1e-9).mean()),
              G_obs=float(gstat(o, ee)), p_mc_G=float((gstat(sims, ee) >= gstat(o, ee) - 1e-9).mean()), nmc=nmc,
              cells=names)
    # pooled: merge every cell with expected < 5 into the rest-of-ocean cell until all expected >= 5
    pool = {"WA": ["WA"], "west_find": ["west_find"], "SOM+KEN+OMY": ["SOM+KEN+OMY"],
            "OTH+rare(SUM,JAV,SRL,MDV,IND,islands)": ["OTH", "SUM+JAV", "SRL+MDV+IND", "islands"]}
    po = np.array([sum(G[g]["obs"] for g in v) for v in pool.values()], float)
    pe = np.array([sum(G[g]["pred_count"] for g in v) for v in pool.values()], float)
    pe = pe * po.sum() / pe.sum()
    cp = float(chi(po, pe)); dof = len(po) - 1
    pooled = dict(cells={k: dict(obs=int(a), exp=round(float(b), 2)) for k, a, b in zip(pool, po, pe)},
                  chi2=cp, dof=dof, p=float(CHI2.sf(cp, dof)), min_expected=float(pe.min()))
    sj = G["SUM+JAV"]
    lam = sj["pred_count"]
    rare = dict(obs=sj["obs"], pred=lam, ratio=sj["obs"] / lam, p_poisson_ge_obs=float(poisson.sf(sj["obs"] - 1, lam)),
                p_mc_cell_ge_obs=float((sims[:, names.index("SUM+JAV")] >= sj["obs"]).mean()),
                sum_jav_srl_mdv_ind=dict(obs=sj["obs"] + G["SRL+MDV+IND"]["obs"],
                                         pred=lam + G["SRL+MDV+IND"]["pred_count"]))
    rare["p_poisson_northern_ge_obs"] = float(poisson.sf(rare["sum_jav_srl_mdv_ind"]["obs"] - 1,
                                                         rare["sum_jav_srl_mdv_ind"]["pred"]))
    return dict(shipped=dict(chi2=H["chi2"], p=H["chi2_p"], dof=H["dof"],
                             cells_expected_lt5=[g for g in names if G[g]["pred_count"] < 5]),
                monte_carlo_7cells=mc, pooled_4cells=pooled, sumatra_java=rare, n_grounded=N)


# ---------------------------------------------------------------- (3) prior variants
VAGUE = (0.2, 0.02, 1.0)
# coasts whose frozen prior rests only on evidence dated 2018 or later (results/detection_dates_A6.md)
POST2017_ONLY = ["TZA", "ZAF", "SUM", "JAV", "SRL", "SOM"]


def variants():
    F = dict(LK.PRIOR)
    def v(**kw):
        d = dict(F); d.update(kw); return d
    pre = dict(F); pre.update({c: VAGUE for c in POST2017_ONLY})
    return {
        "frozen": F,
        "pre2018_only (post-2017-only coasts -> vague 0.2 [0.02-1])": pre,
        "WA high (0.8 [0.5-1])": v(WA=(0.8, 0.5, 1.0)),
        "WA = 1 (as Reunion)": v(WA=None),
        "WA low (0.15 [0.05-0.4])": v(WA=(0.15, 0.05, 0.4)),
        "Somalia high (0.3 [0.1-0.8])": v(SOM=(0.3, 0.1, 0.8)),
        "WA high + Somalia high": v(WA=(0.8, 0.5, 1.0), SOM=(0.3, 0.1, 0.8)),
        "northern absent high (SUM,JAV,SRL,MDV 0.8 [0.4-1])": v(**{c: (0.8, 0.4, 1.0) for c in ["SUM", "JAV", "SRL", "MDV"]}),
        "west find coasts low (MDG,MOZ,TZA,ZAF 0.15 [0.05-0.4])": v(**{c: (0.15, 0.05, 0.4) for c in ["MDG", "MOZ", "TZA", "ZAF"]}),
        "most informative (WA=1, MDG,MOZ,TZA,ZAF low, SOM 0.02)": v(WA=None, **{c: (0.15, 0.05, 0.4) for c in ["MDG", "MOZ", "TZA", "ZAF"]}),
        "pre2018_only + WA=1": dict(pre, WA=None),
    }


def run_prior():
    import analysis as A          # reads shared/debris_finds.csv (target data)
    R = arrivals.load(); codes = LK.coast_list(False)
    d = A.load_finds("primary"); cnt, _ = A.counts_for(d, codes)
    E = LK.effective_arrivals(R["main"], codes, 0.5)
    out = {}
    for name, pr in variants().items():
        row = {}
        for det in ["median", "marginal"]:
            P = LK.median_p(codes, prior=pr)[None] if det == "median" else \
                LK.draw_p(codes, NDRAW, np.random.default_rng(7), prior=pr)
            s = A.summarize(LK.marginal(LK.loglik(E, P, cnt, codes)))
            row[det] = dict(ratio_38_40=round(s["ratio_to_best"][0], 4), ratio_36_38=round(s["ratio_to_best"][1], 4),
                            ratio_34_36=round(s["ratio_to_best"][2], 4), best=s["best_bin"],
                            excluded_1_20=s["excluded_1_20"])
        out[name] = row
    # WA detection as a point value (others frozen): where does 38-40S cross 1/20?
    scan = {}
    for wv in [0.2, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]:
        pr = dict(LK.PRIOR); pr["WA"] = None if wv >= 1 else (wv, wv, wv)
        P = LK.draw_p(codes, NDRAW, np.random.default_rng(7), prior=pr)
        r = LK.ratios(LK.marginal(LK.loglik(E, P, cnt, codes)))
        scan[str(wv)] = dict(ratio_38_40=round(float(r[0]), 4), ratio_36_38=round(float(r[1]), 4))
    return dict(wa_point_scan_marginal_others=scan, n_finds=int(cnt.sum()), post2017_only_coasts=POST2017_ONLY, vague_prior=VAGUE, variants=out)


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    nsim = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
    res = json.load(open(OUT)) if os.path.exists(OUT) else {}
    if what in ("power", "all"):
        res["power"] = run_power(nsim)
    if what in ("holdout", "all"):
        res["holdout_pooled"] = run_holdout()
    if what in ("prior", "all"):
        res["prior_variants"] = run_prior()
    json.dump(res, open(OUT, "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "power"}, indent=1))


if __name__ == "__main__":
    main()
