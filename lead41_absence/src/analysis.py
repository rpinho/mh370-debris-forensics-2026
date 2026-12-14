"""Real-target analysis (reads shared/debris_finds.csv): likelihood over start bins, sensitivities, controls 2-4."""
import os, json
import numpy as np
import pandas as pd
import model, coasts as C, likelihood as LK, arrivals, controls

ROOT = model.ROOT
FINDS = os.environ.get("LEAD41_FINDS", os.path.join(os.path.dirname(ROOT), "shared/debris_finds.csv"))
TOP = {"confirmed", "almost_certain", "highly_likely", "likely"}
NOT_BEACH = {"X03", "X05", "X14", "X15"}      # per shared/README analysis guidance
NDRAW = 2000


def coast_of(lat, lon):
    # assign by the region boxes using the find coordinate itself (first match), else nearest coastal cell's region
    for code, f in C.BOXES:
        if f(lat, lon):
            return code
    return "OTH"


def load_finds(mode="primary"):
    d = pd.read_csv(FINDS)
    d = d[~d.item_id.isin(NOT_BEACH) & (d.classification != "not_from_mh370")]
    if mode in ("primary", "all_dates"):
        d = d[d.classification.isin(TOP)]
    if mode in ("primary", "all_rows"):
        d = d[pd.to_datetime(d.find_date) <= "2017-12-31"]
    d = d.copy()
    d["coast"] = [coast_of(a, o) for a, o in zip(d.lat, d.lon)]
    return d


def counts_for(d, codes):
    vc = d.coast.value_counts()
    return np.array([int(vc.get(c, 0)) for c in codes]), {k: int(v) for k, v in vc.items()}


def evaluate(a, cnt, codes, det="marginal", kappa=0.5, scale_absent=1.0, full=False, seed=7):
    E = LK.effective_arrivals(a, codes, kappa if det != "none" else 1.0)
    if det == "none":
        P = np.ones((1, len(codes)))
    elif det == "median":
        P = LK.median_p(codes, scale_absent)[None]
    else:
        P = LK.draw_p(codes, NDRAW, np.random.default_rng(seed), scale_absent)
    ll = LK.loglik_full(E, P, cnt) if full else LK.loglik(E, P, cnt, codes)
    return LK.marginal(ll)


def summarize(logL):
    r = LK.ratios(logL)
    return dict(ratio_to_best=[float(x) for x in r], best_bin=model.BIN_LABELS[int(np.argmax(r))],
                excluded_1_20=[model.BIN_LABELS[k] for k in np.where(r < 1 / 20)[0]],
                excluded_1_100=[model.BIN_LABELS[k] for k in np.where(r < 1 / 100)[0]])


def predictive_check(a, cnt, codes, Lbest, nsim=20000, seed=3):
    """Control 3b: western split at the best bin vs multinomial predictive (detection drawn from prior)."""
    rng = np.random.default_rng(seed)
    fi = [k for k, c in enumerate(codes) if c in C.FIND]
    E = LK.effective_arrivals(a, codes, 0.5)[Lbest, fi]
    P = LK.draw_p([codes[k] for k in fi], nsim, rng)
    pi = E[None] * P; pi /= pi.sum(1, keepdims=True)
    n = int(cnt[fi].sum())
    sims = np.array([rng.multinomial(n, p) for p in pi])
    out = {}
    for j, k in enumerate(fi):
        lo, hi = np.percentile(sims[:, j], [2.5, 97.5])
        out[codes[k]] = dict(obs=int(cnt[k]), pred_mean=float(sims[:, j].mean()), pi95=[float(lo), float(hi)],
                             inside=bool(lo <= cnt[k] <= hi))
    return out


def permutation_null(a, cnt, codes, nperm=1000, seed=11):
    rng = np.random.default_rng(seed)
    E = LK.effective_arrivals(a, codes, 0.5)
    P = LK.draw_p(codes, NDRAW, np.random.default_rng(7))
    def stat(c):
        ll = LK.marginal(LK.loglik(E, P, c, codes)); r = LK.ratios(ll)
        return int((r < 1 / 20).sum()), float(-np.log10(r.min()))
    real = stat(cnt)
    nex, span = [], []
    for _ in range(nperm):
        s = stat(rng.permutation(cnt)); nex.append(s[0]); span.append(s[1])
    nex, span = np.array(nex), np.array(span)
    return dict(real_n_excluded=real[0], real_log10_maxmin=real[1],
                p_n_excluded_ge=float((nex >= real[0]).mean()), p_span_ge=float((span >= real[1]).mean()),
                null_mean_n_excluded=float(nex.mean()), null_frac_all_on_find_coasts=None)


def main():
    R = arrivals.load()
    out = {}
    d = load_finds("primary")
    codes = LK.coast_list(False); codes2 = LK.coast_list(True)
    cnt, byc = counts_for(d, codes); cnt2, _ = counts_for(d, codes2)
    out["finds_primary"] = dict(n=int(len(d)), by_coast=byc, items=d.item_id.tolist())
    assert cnt.sum() == len(d), "a primary find fell outside the modelled coasts"
    res = {}
    for det in ["none", "median", "marginal"]:
        res["main|%s" % det] = summarize(evaluate(R["main"], cnt, codes, det))
    for k in ["landfrac", "drogued", "y2014_2017"]:
        for det in ["none", "marginal"]:
            res["%s|%s" % (k, det)] = summarize(evaluate(R[k], cnt, codes, det))
    for kap in [0.1, 1.0]:
        res["main|marginal|kappa%.1f" % kap] = summarize(evaluate(R["main"], cnt, codes, "marginal", kappa=kap))
    res["main|marginal|absent_halved"] = summarize(evaluate(R["main"], cnt, codes, "marginal", scale_absent=0.5))
    res["main|marginal|+secondary"] = summarize(evaluate(R["main"], cnt2, codes2, "marginal"))
    res["main|none|+secondary"] = summarize(evaluate(R["main"], cnt2, codes2, "none"))
    res["main|marginal|full_multinomial"] = summarize(evaluate(R["main"], cnt, codes, "marginal", full=True))
    res["main|none|full_multinomial"] = summarize(evaluate(R["main"], cnt, codes, "none", full=True))
    for mode in ["all_rows", "all_dates"]:
        dm = load_finds(mode); cm, bm = counts_for(dm, codes)
        res["main|marginal|finds_%s" % mode] = dict(summarize(evaluate(R["main"], cm, codes, "marginal")), n=int(cm.sum()), by_coast=bm)
    out["likelihood"] = res
    # detection sweep (control 2)
    sweep = {}
    for s in [0.01, 0.03, 0.1, 0.3, 1, 3]:
        sweep[str(s)] = {det: summarize(evaluate(R["main"], cnt, codes, det, scale_absent=s))["excluded_1_20"]
                         for det in ["median", "marginal"]}
    out["detection_sweep_absent_scale"] = sweep
    # bootstrap robustness
    bex = np.zeros(len(model.BINS)); bex0 = np.zeros(len(model.BINS))
    for b in R["boot"]:
        bex += LK.ratios(evaluate(b, cnt, codes, "marginal")) < 1 / 20
        bex0 += LK.ratios(evaluate(b, cnt, codes, "none")) < 1 / 20
    out["bootstrap_frac_excluded"] = dict(marginal=dict(zip(model.BIN_LABELS, (bex / len(R["boot"])).tolist())),
                                          none=dict(zip(model.BIN_LABELS, (bex0 / len(R["boot"])).tolist())))
    # expected absent-coast finds per bin given n (A/W * n), median detection and none
    E = LK.effective_arrivals(R["main"], codes, 0.5)
    isabs = np.array([c not in C.FIND for c in codes])
    for det, P in [("median", LK.median_p(codes)), ("none", np.ones(len(codes)))]:
        Ee = LK.effective_arrivals(R["main"], codes, 0.5 if det == "median" else 1.0) * P
        W = Ee[:, ~isabs].sum(1)
        out["expected_absent_finds_given_n_%s" % det] = {
            l: {c: float(cnt.sum() * Ee[k, j] / W[k]) for j, c in enumerate(codes) if isabs[j]}
            for k, l in enumerate(model.BIN_LABELS)}
    # controls 3b and 4
    Lbest = int(np.argmax(evaluate(R["main"], cnt, codes, "marginal")))
    out["control3b_predictive_west_split_at_best_bin"] = dict(bin=model.BIN_LABELS[Lbest],
                                                              coasts=predictive_check(R["main"], cnt, codes, Lbest))
    out["control4_permutation_null"] = permutation_null(R["main"], cnt, codes)
    json.dump(out, open(os.path.join(ROOT, "results/analysis.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    o = main()
    print(json.dumps(o, indent=1)[:6000])
