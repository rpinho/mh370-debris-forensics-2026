"""Control 2: recover known start bins of GDP drifters that reached a frozen western-IO coast (no effort bias).
Leave-one-drifter-out matrices; model N (arrival) likelihood, joint and time-only."""
import os, json, sys
import numpy as np
from common import *
import transitions, chain, likelihood as L
import gdp_testset

NBIN = len(BIN_CENTRES)


def true_bin(lat):
    return int(np.clip(np.floor(-lat) - 20, 0, NBIN - 1))


def main(mode="und"):
    ts = json.load(open(gdp_testset.OUT)) if os.path.exists(gdp_testset.OUT) else gdp_testset.build()
    pairs = transitions.build_pairs()
    V = chain.start_vectors()
    rows = []
    for r in ts:
        Ms = transitions.matrices(pairs, mode=mode, exclude_drifter=r["drifter"])
        sd = np.datetime64(r["start_t"], "s").astype("datetime64[D]")
        A = chain.run(Ms, V, start_date=sd)
        lam = L.intensity(A, "N")
        ci = np.array([COASTS.index(r["coast"])]); ki = np.array([min(r["travel_days"] // STEP_DAYS, NSTEP - 1)])
        llj = L.loglik(L.normalise(lam, True), ci, ki)
        llt = L.loglik(L.normalise(lam, False), ci, ki)
        # amendment A2: condition on arrival before the drifter's last fix (survival selection)
        kd = min(int((r["last_t"] - r["start_t"]) // 86400 // STEP_DAYS) + 1, NSTEP)
        lam_t = L.intensity(A, "N", kmax=kd)
        lljt = L.loglik(L.normalise(lam_t, True), ci, ki)
        lltt = L.loglik(L.normalise(lam_t, False), ci, ki)
        tb = true_bin(r["start_lat"])
        rows.append(dict(drifter=r["drifter"], true_bin=tb, und_at_start=r["und_at_start"], coast=r["coast"],
                         travel_days=r["travel_days"], ll_joint=llj.tolist(), ll_time=llt.tolist(),
                         ll_joint_trunc=lljt.tolist(), ll_time_trunc=lltt.tolist()))
    return rows


def summarise(rows, key, rng):
    LL = np.array([r[key] for r in rows]); tb = np.array([r["true_bin"] for r in rows])
    n, B = LL.shape
    def pct_rank(LL, tb):
        # fraction of bins with strictly higher ll than the true bin (+ half ties) / (B-1)
        tv = LL[np.arange(len(tb)), tb][:, None]
        return (((LL > tv).sum(1) + 0.5 * ((LL == tv).sum(1) - 1)) / (B - 1))
    pr = pct_rank(LL, tb).mean()
    null = np.array([pct_rank(LL, rng.permutation(tb)).mean() for _ in range(1000)])
    err = np.abs(LL.argmax(1) - tb)
    # combined: sum of ll over drifters relative to true bins -> pooled "posterior" check skipped (different truths)
    # error baseline: always predict the median true bin
    base = np.abs(np.median(tb) - tb)
    return dict(n=int(n), mean_pct_rank=float(pr), perm_p=float((null <= pr).mean()), null_mean=float(null.mean()),
                median_abs_err_deg=float(np.median(err)), mean_abs_err_deg=float(err.mean()),
                baseline_median_bin_mean_abs_err=float(base.mean()),
                corr_argmax_true=float(np.corrcoef(LL.argmax(1), tb)[0, 1]))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "und"
    rows = main(mode)
    rng = np.random.default_rng(39 + 2)
    res = dict(mode=mode, joint=summarise(rows, "ll_joint", rng), time_only=summarise(rows, "ll_time", rng))
    und_rows = [r for r in rows if r["und_at_start"]]
    res["joint_trunc"] = summarise(rows, "ll_joint_trunc", rng)
    res["time_only_trunc"] = summarise(rows, "ll_time_trunc", rng)
    res["joint_undrogued_only"] = summarise(und_rows, "ll_joint", rng)
    res["time_only_undrogued_only"] = summarise(und_rows, "ll_time", rng)
    json.dump(dict(summary=res, rows=rows), open(os.path.join(RES, f"control2_gdp_{mode}.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))
