"""Amendment A5 (post-outcome, 2026-12-14), referee R1 finding 3: null-world control for D = B - N and for B - C.

Find sets are simulated at the real n = 21 with the real per-coast totals (MOZ 7, MDG 6, ZAF 3, MUS 2, REU 1, ROD 1,
TZA 1): for each coast, its count of find steps is drawn from the truth model's date density on that coast, for a given
true start bin. Then N, C and B are fitted exactly as in the primary analysis and D = B - N and max logL B - C recorded.

Truth worlds (none has effort that depends on the finds):
  C          : beach stock, constant effort (frozen model C).
  aw2016     : stock x awareness-only effort with the step on 2016-02-01 (referee's alternative date).
  aw2015     : stock x awareness-only effort with the step on 2015-01-29 (an independent date: accident declaration).
Fit effort for B:
  shipped    : the real shipped covariates (fixed; independent of the simulated finds).
  circular   : effort rebuilt from each simulated find set by the same recipe that produced the real covariates:
               awareness step on the first simulated find; each find-derived media row placed at a random simulated
               find + its real lag to the latest real find before it (coast-specific rows go to that find's coast);
               each find-derived trip row placed on a random simulated find's coast with its real start offset to the
               nearest real find on its coasts and its real duration; the independent media and trip rows unchanged.
               This is the null that mimics reverse causation (finds -> covariates).
Seeds: numpy default_rng(39 + 60 + world offset); 500 simulated find sets per true bin, 20 bins.
Drifter-resample check: drifter-bootstrap chains of A4 seeds 0..NDR-1 (same resampling as src/seeds.py), truth C and
circular fit at true bin 29.5S (C's best bin on the real finds), 500 sets each.
Usage: python src/null_world.py [NDR=5]   (NDR=0 skips the drifter-resample check)
"""
import json, os, sys
import numpy as np, pandas as pd
from common import *
import base, effort, covariates as CV, finds, fit, likelihood as L

NSIM = 500
NDR = int(sys.argv[1]) if len(sys.argv) > 1 else 5
NBIN = len(BIN_CENTRES)
TRUTH_BIN_C = int(np.where(BIN_CENTRES == -29.5)[0][0])


def sample_coast_conditioned(lam_b, counts, rng):
    """lam_b [NCF, K] truth intensity for one bin; counts per coast -> (ci, ki)."""
    ci, ki = [], []
    for c, n in enumerate(counts):
        if n == 0:
            continue
        p = lam_b[c] / lam_b[c].sum()
        ki.append(rng.choice(len(p), n, p=p)); ci.append(np.full(n, c))
    return np.concatenate(ci), np.concatenate(ki)


def step_date(k):
    return T0 + np.timedelta64(int(k) * STEP_DAYS + 2, "D")


class Circular:
    """Recipe that turns a find set into find-derived covariates (see module docstring)."""

    def __init__(self, real_dates, real_coasts):
        cl = CV.classification()
        med, trp = cl[cl.table == "media_events.csv"], cl[cl.table == "gibson_trips.csv"]
        self.ind_media = CV.media_subset(set(med.row[~med.find_derived]))
        self.ind_trips = CV.trips_subset(set(trp.row[~trp.find_derived]))
        rd = np.array(real_dates, dtype="datetime64[D]"); rc = np.array(real_coasts)
        self.media = []  # (lag days, coast_specific)
        for _, r in med[med.find_derived].iterrows():
            t = np.datetime64(r["date_start"], "D")
            prev = rd[rd <= t]
            lag = int((t - prev.max()).astype(int)) if len(prev) else 0
            self.media.append((lag, r["frozen_coasts"] != "global"))
        self.trips = []  # (offset days from anchor find, duration days)
        for _, r in trp[trp.find_derived].iterrows():
            cs = [c for c in r["frozen_coasts"].split("|") if c in COASTS]
            if not cs:
                continue
            s = np.datetime64(r["date_start"], "D")
            e = np.datetime64(r["date_end"], "D") if r["date_end"] else s + np.timedelta64(13, "D")
            pool = rd[np.isin(rc, cs)] if np.isin(rc, cs).any() else rd
            anchor = pool[np.argmin(np.abs((pool - s).astype(int)))]
            self.trips.append((int((s - anchor).astype(int)), int((e - s).astype(int))))

    def effort(self, ci, ki, rng):
        dates = [step_date(k) for k in ki]
        media = list(self.ind_media); trips = list(self.ind_trips)
        for lag, specific in self.media:
            j = rng.integers(len(ci))
            media.append((str(dates[j] + np.timedelta64(lag, "D")), COASTS[ci[j]] if specific else None))
        for off, dur in self.trips:
            j = rng.integers(len(ci))
            s = dates[j] + np.timedelta64(off, "D")
            trips.append((COASTS[ci[j]], str(s), str(s + np.timedelta64(dur, "D"))))
        return effort.to_steps(effort.effort_daily(media, trips, onset=min(dates)))


def fit_one(PN, PC, A, E, ci, ki, PB=None):
    if PB is None:
        PB = L.normalise(L.intensity(A, "B", E))
    lN, lC, lB = L.loglik(PN, ci, ki), L.loglik(PC, ci, ki), L.loglik(PB, ci, ki)
    return float(BIN_CENTRES[lB.argmax()] - BIN_CENTRES[lN.argmax()]), float(lB.max() - lC.max()), \
        float(BIN_CENTRES[lC.argmax()] - BIN_CENTRES[lN.argmax()])


def q(v):
    v = np.asarray(v, float)
    return dict(mean=float(v.mean()), median=float(np.median(v)), q05=float(np.percentile(v, 5)), q95=float(np.percentile(v, 95)),
                q99=float(np.percentile(v, 99)), max=float(v.max()), min=float(v.min()))


def run_world(A, truth_lam, counts, fitE, circ, bins, nsim, seed):
    """fitE: fixed effort array, or None for circular."""
    rng = np.random.default_rng(seed)
    PN = L.normalise(L.intensity(A, "N")); PC = L.normalise(L.intensity(A, "C"))
    PB = None if fitE is None else L.normalise(L.intensity(A, "B", fitE))
    S = L.intensity(A, "C")  # stock, used for circular B
    res = {}
    for b in bins:
        D, BC, CN = [], [], []
        for _ in range(nsim):
            ci, ki = sample_coast_conditioned(truth_lam[b], counts, rng)
            if fitE is None:
                E = circ.effort(ci, ki, rng)
                d, bc, cn = fit_one(PN, PC, A, E, ci, ki, PB=L.normalise(S * E[None]))
            else:
                d, bc, cn = fit_one(PN, PC, A, fitE, ci, ki, PB=PB)
            D.append(d); BC.append(bc); CN.append(cn)
        res[float(BIN_CENTRES[b])] = dict(D=np.array(D), BC=np.array(BC), CN=np.array(CN))
    return res


def summarise(res, D_obs, BC_obs):
    per = {}
    for lat, r in res.items():
        per[lat] = dict(D=q(r["D"]), dll_BC=q(r["BC"]), residence_C_minus_N=q(r["CN"]),
                        frac_D_ge_obs=float((r["D"] >= D_obs).mean()), frac_BC_ge_obs=float((r["BC"] >= BC_obs).mean()),
                        frac_BC_ge3=float((r["BC"] >= 3).mean()))
    allD = np.concatenate([r["D"] for r in res.values()]); allBC = np.concatenate([r["BC"] for r in res.values()])
    pooled = dict(D=q(allD), dll_BC=q(allBC), frac_D_ge_obs=float((allD >= D_obs).mean()),
                  frac_BC_ge_obs=float((allBC >= BC_obs).mean()), frac_BC_ge3=float((allBC >= 3).mean()))
    return dict(per_true_bin=per, pooled_over_true_bins=pooled)


def main():
    media, trips = CV.media(), CV.trips()
    E_ship = effort.to_steps(effort.effort_daily(media, trips))
    A = base.arrivals()
    df, ci, ki, _ = finds.load("primary")
    counts = np.bincount(ci, minlength=len(COASTS))
    p = fit.profile(fit.models(A, E_ship), ci, ki)
    D_obs = p["B"]["best_lat"] - p["N"]["best_lat"]; BC_obs = p["B"]["max_ll"] - p["C"]["max_ll"]
    circ = Circular(df["date"].values, df["coast"].values)
    S = L.intensity(A, "C")
    aw = lambda d: effort.to_steps(effort.effort_daily([], [], onset=d))
    truths = {"C": S, "aw2016": S * aw("2016-02-01")[None], "aw2015": S * aw("2015-01-29")[None]}
    out = dict(observed=dict(D=D_obs, dll_BC=BC_obs, n=int(len(ci)), coast_counts=dict(zip(COASTS, counts.tolist()))),
               nsim_per_bin=NSIM, definition=__doc__)
    # calibration of the circular recipe on the REAL finds (should give a gain similar to the real covariates')
    rng = np.random.default_rng(39 + 69)
    cal = [fit_one(L.normalise(L.intensity(A, "N")), L.normalise(L.intensity(A, "C")), A, None, ci, ki,
                   PB=L.normalise(S * circ.effort(ci, ki, rng)[None])) for _ in range(200)]
    out["circular_recipe_on_real_finds"] = dict(D=q([c[0] for c in cal]), dll_BC=q([c[1] for c in cal]))
    worlds = {}
    off = 0
    for tname, lam in truths.items():
        for fname, fE in (("shipped", E_ship), ("circular", None)):
            off += 1
            key = f"truth_{tname}__fit_{fname}"
            res = run_world(A, lam, counts, fE, circ, range(NBIN), NSIM, 39 + 60 + off)
            worlds[key] = summarise(res, D_obs, BC_obs)
            s = worlds[key]; t = s["per_true_bin"][-29.5]; pl = s["pooled_over_true_bins"]
            print(f"{key:32s} true 29.5S: D med {t['D']['median']:+.0f} [5-95% {t['D']['q05']:+.0f},{t['D']['q95']:+.0f}] P(D>={D_obs:.0f}) {t['frac_D_ge_obs']:.3f}"
                  f" | B-C med {t['dll_BC']['median']:+.2f} q95 {t['dll_BC']['q95']:+.2f} P(>={BC_obs:.2f}) {t['frac_BC_ge_obs']:.3f} P(>=3) {t['frac_BC_ge3']:.3f}"
                  f" || pooled 20 bins: D med {pl['D']['median']:+.0f} q95 {pl['D']['q95']:+.0f} P(D>=obs) {pl['frac_D_ge_obs']:.3f}"
                  f" B-C q95 {pl['dll_BC']['q95']:+.2f} P(>=obs) {pl['frac_BC_ge_obs']:.3f}", flush=True)
    out["worlds"] = worlds
    # drifter-resample seeds (same resampling as src/seeds.py)
    if NDR:
        import transitions, chain
        pairs = transitions.build_pairs(); ndr = int(pairs["drifter"].max()) + 1; V = chain.start_vectors()
        dr = []
        for s in range(NDR):
            cnt = np.bincount(np.random.default_rng(39000 + s).integers(0, ndr, ndr), minlength=ndr)
            As = chain.run(transitions.matrices(pairs, weights=cnt[pairs["drifter"]].astype(float)), V)
            ps = fit.profile(fit.models(As, E_ship), ci, ki)
            d_obs = ps["B"]["best_lat"] - ps["N"]["best_lat"]; bc_obs = ps["B"]["max_ll"] - ps["C"]["max_ll"]
            Ss = L.intensity(As, "C"); rec = dict(seed=s, observed_D=d_obs, observed_dll_BC=bc_obs)
            for fname, fE in (("shipped", E_ship), ("circular", None)):
                r = run_world(As, Ss, counts, fE, circ, [TRUTH_BIN_C], NSIM, 39 + 80 + s)[-29.5]
                rec[f"truth_C__fit_{fname}"] = dict(D=q(r["D"]), dll_BC=q(r["BC"]), frac_D_ge_obs=float((r["D"] >= d_obs).mean()),
                                                     frac_BC_ge_obs=float((r["BC"] >= bc_obs).mean()))
            dr.append(rec)
            print(f"drifter seed {s}: observed D {d_obs:+.0f} B-C {bc_obs:+.2f} | null C/shipped D med {rec['truth_C__fit_shipped']['D']['median']:+.0f}"
                  f" q95 {rec['truth_C__fit_shipped']['D']['q95']:+.0f} P(D>=obs) {rec['truth_C__fit_shipped']['frac_D_ge_obs']:.3f}"
                  f" | null C/circular D med {rec['truth_C__fit_circular']['D']['median']:+.0f} q95 {rec['truth_C__fit_circular']['D']['q95']:+.0f}"
                  f" P(D>=obs) {rec['truth_C__fit_circular']['frac_D_ge_obs']:.3f} B-C q95 {rec['truth_C__fit_circular']['dll_BC']['q95']:+.2f}"
                  f" P(B-C>=obs) {rec['truth_C__fit_circular']['frac_BC_ge_obs']:.3f}", flush=True)
        out["drifter_resample_seeds"] = dr
    print("circular recipe on real finds:", json.dumps(out["circular_recipe_on_real_finds"]))
    json.dump(out, open(os.path.join(RES, "null_world.json"), "w"), indent=1, default=float)
    print("\nper true bin, truth C, fit shipped / fit circular: median D, P(D>=obs), q95 B-C, P(B-C>=obs)")
    for lat in worlds["truth_C__fit_shipped"]["per_true_bin"]:
        a = worlds["truth_C__fit_shipped"]["per_true_bin"][lat]; b = worlds["truth_C__fit_circular"]["per_true_bin"][lat]
        print(f"{-lat:.1f}S  shipped D {a['D']['median']:+.0f} P {a['frac_D_ge_obs']:.3f} BCq95 {a['dll_BC']['q95']:+.2f} P {a['frac_BC_ge_obs']:.3f}"
              f" | circular D {b['D']['median']:+.0f} P {b['frac_D_ge_obs']:.3f} BCq95 {b['dll_BC']['q95']:+.2f} P {b['frac_BC_ge_obs']:.3f}")


if __name__ == "__main__":
    main()
