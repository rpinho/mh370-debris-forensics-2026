"""Seed spread (2026-12-14, amendment A4 rerun). The chain is deterministic, so a "seed" is a drifter-level bootstrap:
seed s resamples GDP drifters with replacement (by drifter id, numpy default_rng(39000 + s)), every 5-day pair of a
drifter drawn k times counts k times, the transition matrices are rebuilt, and N, C, B are refit for
  primary  = undrogued seasonal matrices (frozen primary),
  wind1pct = undrogued + 1% extra windage (repaired ASCAT wind, A4).
Per seed: best latitude of N/C/B, shift D = B - N (joint and time-only), southern edge of B's LR95 set (the profile is
below max - 1.92 south of it), B-vs-C log-likelihood gain, and control (ii) (held-out GDP drifters, frozen form and the
A2 truncated form) with leave-one-drifter-out matrices built from the same resample.
Usage: python src/seeds.py [NSEED=100] [control2: 1|0]
"""
import json, os, sys, time
import numpy as np
from common import *
import transitions, chain, effort, covariates, finds, fit, likelihood as L, windage
import control_gdp, gdp_testset

NSEED = int(sys.argv[1]) if len(sys.argv) > 1 else 100
DO_C2 = (sys.argv[2] != "0") if len(sys.argv) > 2 else True
OUT = os.path.join(RES, "seeds"); os.makedirs(OUT, exist_ok=True)
SOUTH_CLAIM_LAT = -32.5  # "south of ~32S disfavoured" holds if no bin at or south of 32.5S is in B's LR95 set


def fit_summary(A, E, ci, ki):
    pj = fit.profile(fit.models(A, E), ci, ki)
    pt = fit.profile(fit.models(A, E, joint=False), ci, ki)
    llB = np.array(pj["B"]["ll"]); lr = L.lr_set(llB)
    r = {m: pj[m]["best_lat"] for m in ("N", "C", "B")}
    r.update(D_BN=r["B"] - r["N"], D_BN_time_only=pt["B"]["best_lat"] - pt["N"]["best_lat"],
             time_only={m: pt[m]["best_lat"] for m in ("N", "C", "B")},
             B_south_edge=float(BIN_CENTRES[lr.max()]), B_north_edge=float(BIN_CENTRES[lr.min()]),
             B_lr95_contiguous=pj["B"]["lr95_contiguous"],
             south_claim_holds=bool(BIN_CENTRES[lr.max()] > SOUTH_CLAIM_LAT),
             dll_B_minus_C=pj["B"]["max_ll"] - pj["C"]["max_ll"], ll_B=pj["B"]["ll"], ll_N=pj["N"]["ll"], ll_C=pj["C"]["ll"])
    return r


def control2(pairs, w, ts, V, rng_seed=39 + 2):
    rows = []
    for r in ts:
        Ms = transitions.matrices(pairs, mode="und", exclude_drifter=r["drifter"], weights=w)
        sd = np.datetime64(r["start_t"], "s").astype("datetime64[D]")
        A = chain.run(Ms, V, start_date=sd)
        ci = np.array([COASTS.index(r["coast"])]); ki = np.array([min(r["travel_days"] // STEP_DAYS, NSTEP - 1)])
        kd = min(int((r["last_t"] - r["start_t"]) // 86400 // STEP_DAYS) + 1, NSTEP)
        rows.append(dict(true_bin=control_gdp.true_bin(r["start_lat"]),
                         ll_joint=L.loglik(L.normalise(L.intensity(A, "N"), True), ci, ki).tolist(),
                         ll_joint_trunc=L.loglik(L.normalise(L.intensity(A, "N", kmax=kd), True), ci, ki).tolist()))
    rng = np.random.default_rng(rng_seed)
    return {k: control_gdp.summarise(rows, k, rng) for k in ("ll_joint", "ll_joint_trunc")}


def main():
    pairs = transitions.build_pairs()
    ndr = int(pairs["drifter"].max()) + 1
    V = chain.start_vectors()
    E = effort.to_steps(effort.effort_daily(covariates.media(), covariates.trips()))
    _, ci, ki, _ = finds.load("primary")
    shift = windage.shift_operator_factory(0.01)
    ts = json.load(open(gdp_testset.OUT)) if os.path.exists(gdp_testset.OUT) else gdp_testset.build()
    runs = {}
    for s in [-1] + list(range(NSEED)):  # -1 = no resampling (reproduces the single-run numbers)
        t0 = time.time()
        if s < 0:
            w = None
        else:
            cnt = np.bincount(np.random.default_rng(39000 + s).integers(0, ndr, ndr), minlength=ndr)
            w = cnt[pairs["drifter"]].astype(float)
        Ms = transitions.matrices(pairs, weights=w)
        rec = dict(seed=s, n_distinct_drifters=int(ndr if w is None else (cnt > 0).sum()),
                   primary=fit_summary(chain.run(Ms, V), E, ci, ki),
                   wind1pct=fit_summary(chain.run(Ms, V, shift_ops=shift), E, ci, ki))
        if DO_C2:
            rec["control2"] = control2(pairs, w, ts, V)
        tag = "single_run" if s < 0 else f"seed_{s:03d}"
        json.dump(rec, open(os.path.join(OUT, f"{tag}.json"), "w"), indent=1, default=float)
        runs[s] = rec
        p, q = rec["primary"], rec["wind1pct"]
        c2 = rec.get("control2", {})
        print(tag, "prim N C B", p["N"], p["C"], p["B"], "D", p["D_BN"], "edge", p["B_south_edge"], "dBC", round(p["dll_B_minus_C"], 2),
              "| w1 N C B", q["N"], q["C"], q["B"], "D", q["D_BN"], "edge", q["B_south_edge"], "dBC", round(q["dll_B_minus_C"], 2),
              "| c2", {k: round(v["mean_pct_rank"], 3) for k, v in c2.items()}, f"{time.time() - t0:.1f}s", flush=True)
    summarise(runs)


def spread(v):
    v = np.asarray(v, float)
    return dict(median=float(np.median(v)), min=float(v.min()), max=float(v.max()), q05=float(np.percentile(v, 5)),
                q95=float(np.percentile(v, 95)))


def summarise(runs):
    single = runs[-1]; seeds = [runs[s] for s in sorted(runs) if s >= 0]
    out = dict(n_seeds=len(seeds), definition=__doc__, south_claim_lat=SOUTH_CLAIM_LAT)
    for var in ("primary", "wind1pct"):
        S = [r[var] for r in seeds]; o = {}
        for k in ("N", "C", "B", "D_BN", "D_BN_time_only", "B_south_edge", "dll_B_minus_C"):
            o[k] = dict(single_run=single[var][k], **spread([r[k] for r in S]))
        o["frac_D_BN_positive"] = float(np.mean([r["D_BN"] > 0 for r in S]))
        o["frac_D_BN_ge2"] = float(np.mean([r["D_BN"] >= 2 for r in S]))
        o["frac_D_BN_time_only_positive"] = float(np.mean([r["D_BN_time_only"] > 0 for r in S]))
        o["frac_south_claim_holds"] = float(np.mean([r["south_claim_holds"] for r in S]))
        o["frac_dll_BC_ge3"] = float(np.mean([r["dll_B_minus_C"] >= 3 for r in S]))
        o["frac_B_at_north_edge"] = float(np.mean([r["B"] == BIN_CENTRES[0] for r in S]))
        o["frac_N_at_south_edge"] = float(np.mean([r["N"] == BIN_CENTRES[-1] for r in S]))
        o["frac_B_lr95_noncontiguous"] = float(np.mean([not r["B_lr95_contiguous"] for r in S]))
        out[var] = o
    if "control2" in single:
        c = {}
        for k in ("ll_joint", "ll_joint_trunc"):
            c[k] = dict(mean_pct_rank=dict(single_run=single["control2"][k]["mean_pct_rank"],
                                           **spread([r["control2"][k]["mean_pct_rank"] for r in seeds])),
                        perm_p=dict(single_run=single["control2"][k]["perm_p"], **spread([r["control2"][k]["perm_p"] for r in seeds])),
                        median_abs_err_deg=dict(single_run=single["control2"][k]["median_abs_err_deg"],
                                                **spread([r["control2"][k]["median_abs_err_deg"] for r in seeds])),
                        frac_pass_frozen_rule=float(np.mean([r["control2"][k]["mean_pct_rank"] < 0.4 and r["control2"][k]["perm_p"] < 0.05
                                                             for r in seeds])))
        out["control2"] = c
    json.dump(out, open(os.path.join(OUT, "summary.json"), "w"), indent=1, default=float)
    print(json.dumps({k: v for k, v in out.items() if k != "definition"}, indent=1, default=float))


if __name__ == "__main__":
    main()
