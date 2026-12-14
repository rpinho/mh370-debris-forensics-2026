"""Controls that need no target data: (1) planted start recovery + shuffled-transport null, (3a) transport holdout."""
import os, json, sys
import numpy as np
import pandas as pd
import model, markov as M, coasts as C, likelihood as LK, arrivals, data

ROOT = model.ROOT
NSIM, NDRAW = 1000, 2000


def planted(gen, inf, n, rng, codes, ndraw=NDRAW, infer_ones=False, kappa=0.5):
    Eg = LK.effective_arrivals(gen, codes, kappa)
    Ei = LK.effective_arrivals(inf, codes, kappa)
    Pd = LK.draw_p(codes, ndraw, np.random.default_rng(7)) if not infer_ones else np.ones((1, len(codes)))
    K = Eg.shape[0]
    cover = np.zeros(K); nexc = np.zeros(K); strong_true = np.zeros(K)
    for L in range(K):
        Ps = LK.draw_p(codes, NSIM, rng)
        D = Eg[L][None] * Ps
        pi = D / D.sum(1, keepdims=True)
        for s in range(NSIM):
            cnt = rng.multinomial(n, pi[s])
            ll = LK.marginal(LK.loglik(Ei, Pd, cnt, codes))
            ex = LK.excluded(ll)
            cover[L] += (not ex[L]); nexc[L] += ex.sum()
            strong_true[L] += LK.ratios(ll)[L] < 1 / 100
    return dict(coverage=(cover / NSIM).tolist(), mean_bins_excluded=(nexc / NSIM).tolist(),
                true_bin_strongly_excluded=(strong_true / NSIM).tolist())


def holdout(pr, horizon=730):
    """Even-year chain predicts where odd-year undrogued drifters starting in 20-40S, 85-110E ground."""
    fx, dr = data.build()
    fx = fx.sort_values(["did", "t"])
    yr = pd.to_datetime(fx.t.values, unit="D").year
    m = (yr % 2 == 1) & (fx.und.values == 1) & (fx.lat.values >= -40) & (fx.lat.values <= -20) & \
        (fx.lon.values >= 85) & (fx.lon.values <= 110)
    first = fx[m].groupby("did").head(1)
    drm = dr.set_index("did")
    last = fx.groupby("did").tail(1).set_index("did")
    # observed: grounded within horizon -> region of end cell (nearest coastal in 3x3, as in markov.prepare)
    rc = pr["rcode"]
    obs = np.zeros(len(C.REGIONS)); nstart = len(first); n_censored = 0
    for _, r in first.iterrows():
        e = last.loc[r.did]
        if drm.loc[r.did, "grounded"] and e.t - r.t <= horizon:
            c = C.cell_of(e.lat, e.lon); j0, i0 = divmod(int(c), C.NX)
            cand = [(j0 + dj) * C.NX + (i0 + di) for dj in (0, -1, 1) for di in (0, -1, 1)
                    if 0 <= j0 + dj < C.NY and 0 <= i0 + di < C.NX and rc[(j0 + dj) * C.NX + (i0 + di)] >= 0]
            if cand:
                obs[rc[cand[0]]] += 1
    # model: same starts, even-year matrices
    Ps, b, _ = M.matrices(pr, year_ok=lambda y: y % 2 == 0)
    ch = M.Chain(Ps, b, rc)
    pred = np.zeros(len(C.REGIONS))
    nst = horizon // M.T
    for _, r in first.iterrows():
        x0 = np.zeros((M.NC, 1)); x0[C.cell_of(r.lat, r.lon), 0] = 1
        out = ch.run(x0, int(r.t), nst)
        pred += out[:, 0, :].sum(0)
    frac_obs = obs / max(obs.sum(), 1); frac_pred = pred / pred.sum()
    groups = {"WA": ["WA"], "west_find": C.FIND, "SUM+JAV": ["SUM", "JAV"], "SRL+MDV+IND": ["SRL", "MDV", "IND"],
              "SOM+KEN+OMY": ["SOM", "KEN", "OMY"], "islands": ["SYC", "CHG", "CCX"], "OTH": ["OTH"]}
    gi = lambda g: [C.REGIONS.index(x) for x in g]
    tab = {g: dict(obs=int(obs[gi(v)].sum()), obs_share=float(frac_obs[gi(v)].sum()),
                   pred_share=float(frac_pred[gi(v)].sum()), pred_count=float(frac_pred[gi(v)].sum() * obs.sum()))
           for g, v in groups.items()}
    from scipy.stats import chisquare
    o = np.array([tab[g]["obs"] for g in groups]); e = np.array([tab[g]["pred_count"] for g in groups])
    keep = e > 0
    chi = chisquare(o[keep], e[keep] * o[keep].sum() / e[keep].sum())
    return dict(n_starts=int(nstart), n_grounded_within_horizon=int(obs.sum()), horizon_days=horizon,
                model_grounded_fraction=float(pred.sum() / nstart), groups=tab,
                chi2=float(chi.statistic), chi2_p=float(chi.pvalue), dof=int(keep.sum() - 1))


def main():
    R = arrivals.load()
    codes = LK.coast_list(False)
    out = {}
    rng = np.random.default_rng(12345)
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    out["planted_n%d" % n] = planted(R["halfA"], R["halfB"], n, rng, codes)
    out["planted_n%d_infer_p1" % n] = planted(R["halfA"], R["halfB"], n, np.random.default_rng(54321), codes,
                                              infer_ones=True)
    out["null_shuffled_n%d" % n] = planted(R["shufA"], R["shufB"], n, np.random.default_rng(999), codes)
    if len(sys.argv) <= 1:
        g, pr = model.setup(1)
        out["holdout_transport"] = holdout(pr)
    fn = os.path.join(ROOT, "results/controls_n%d.json" % n)
    json.dump(out, open(fn, "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
