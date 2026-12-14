"""Amendment A5 (post-outcome, 2026-12-14), referee R1 findings 1, 2 and 10.

1. results/covariate_classification.csv: every row of shared/media_events.csv and shared/gibson_trips.csv labelled
   find-derived or independent (rule in covariates.py, repeated in the CSV's `rule` column).
2. Covariate ablation with the shipped likelihood: B best, LR95, max logL B - C (with the frozen parametric-null p95),
   N, C, D = B - N, and the decomposition D = (C - N) [beach residence, constant effort] + (B - C) [effort],
   for the primary chain and the undrogued + 1% windage chain.
3. Finding 10: primary rerun with D04's earliest_known_onshore_date (2015-12-23) in place of its find date.
4. Decomposition across the 100 drifter-bootstrap seeds of A4 (read from results/seeds/, no recomputation).
Output: results/ablation.json, printed tables (run_all.sh writes them to results/ablation.log).
"""
import glob, hashlib, json, os
import numpy as np
from common import *
import base, effort, covariates as CV, finds, fit, likelihood as L

RULE = ("find-derived = date set by a debris find (the find, its report, examination, confirmation or ruling-out, a hand-over "
        "of found items, or a search/trip launched in response to finds or bracketing them); independent = date set by "
        "anything else (disappearance, search phases, anniversaries, official reports, drift-study releases)")
ALT_ONSET = "2016-02-01"  # referee R1's alternative awareness date


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def summarise(A, E, ci, ki, null=True, seed=39 + 50):
    p = fit.profile(fit.models(A, E), ci, ki)
    r = {m: p[m]["best_lat"] for m in ("N", "C", "B")}
    r.update(B_lr95=p["B"]["lr95_lat"], dll_BC=round(p["B"]["max_ll"] - p["C"]["max_ll"], 2),
             D=r["B"] - r["N"], D_residence_C_minus_N=r["C"] - r["N"], D_effort_B_minus_C=r["B"] - r["C"],
             maxll_B=round(p["B"]["max_ll"], 2), maxll_C=round(p["C"]["max_ll"], 2), maxll_N=round(p["N"]["max_ll"], 2))
    if null:  # frozen control 1: 500 datasets from C at its best bin, refit B and C
        bestC = int(np.argmax(p["C"]["ll"]))
        nd = fit.parametric_null_BC(A, E, len(ci), bestC, nsim=500, seed=seed)
        r.update(null_p95_dll_BC=round(float(np.percentile(nd, 95)), 2),
                 effort_term_passes_frozen_rule=bool(r["dll_BC"] >= 3 and r["dll_BC"] > np.percentile(nd, 95)))
    return r


def effort_variants():
    cl = CV.classification()
    med, trp = cl[cl.table == "media_events.csv"], cl[cl.table == "gibson_trips.csv"]
    m_all, t_all = set(med.row), set(trp.row)
    m_nf = set(med.row[~med.find_derived]); t_nf = set(trp.row[~trp.find_derived])
    m_nf_strict = set(med.row[~med.find_derived & ~med.borderline]); t_nf_strict = set(trp.row[~trp.find_derived & ~trp.borderline])
    M, T = CV.media_subset, CV.trips_subset
    V = {
        "full (shipped)": dict(media=M(m_all), trips=T(t_all)),
        "all media, no trips": dict(media=M(m_all), trips=[]),
        "trips only, no media": dict(media=[], trips=T(t_all)),
        "non-find media only, no trips": dict(media=M(m_nf), trips=[]),
        "non-find media + non-find trips": dict(media=M(m_nf), trips=T(t_nf)),
        "non-find media + non-find trips, borderline rows dropped": dict(media=M(m_nf_strict), trips=T(t_nf_strict)),
        "awareness step only (2015-07-29)": dict(media=[], trips=[]),
        f"awareness step only, moved to {ALT_ONSET}": dict(media=[], trips=[], onset=ALT_ONSET),
        f"full covariates, awareness step moved to {ALT_ONSET}": dict(media=M(m_all), trips=T(t_all), onset=ALT_ONSET),
        "find-derived media + find-derived trips only": dict(media=M(m_all - m_nf), trips=T(t_all - t_nf)),
    }
    E = {k: effort.to_steps(effort.effort_daily(v["media"], v["trips"], onset=v.get("onset", FLAPERON))) for k, v in V.items()}
    counts = dict(media_rows=len(m_all), media_find_derived=len(m_all - m_nf), media_independent=len(m_nf),
                  media_borderline=int(med.borderline.sum()), trip_rows=len(t_all), trips_find_derived=len(t_all - t_nf),
                  trips_independent=len(t_nf), trips_independent_on_frozen_coasts=int(sum(1 for i in t_nf if T({i}))))
    return cl, E, counts


def seeds_decomposition():
    fs = sorted(glob.glob(os.path.join(RES, "seeds", "seed_*.json")))
    if not fs:
        return None
    out = {}
    for var in ("primary", "wind1pct"):
        R = [json.load(open(f))[var] for f in fs]
        cn = np.array([r["C"] - r["N"] for r in R]); bc = np.array([r["B"] - r["C"] for r in R]); d = np.array([r["D_BN"] for r in R])
        q = lambda v: dict(median=float(np.median(v)), min=float(v.min()), max=float(v.max()),
                           q05=float(np.percentile(v, 5)), q95=float(np.percentile(v, 95)))
        out[var] = dict(n_seeds=len(fs), D=q(d), residence_C_minus_N=q(cn), effort_B_minus_C=q(bc),
                        frac_residence_share_ge_half=float(np.mean(cn >= 0.5 * d)))
    return out


def main():
    out = dict(rule=RULE, shared_sha256={f: sha(os.path.join(SHARED, f)) for f in ("media_events.csv", "gibson_trips.csv", "debris_finds.csv")})
    cl, E, counts = effort_variants()
    cl.insert(len(cl.columns), "rule", RULE)
    cl.to_csv(os.path.join(RES, "covariate_classification.csv"), index=False)
    out["classification_counts"] = counts
    _, ci, ki, _ = finds.load("primary")
    _, ci4, ki4, _ = finds.load("primary", onshore=True)
    chains = {"primary": base.arrivals(), "wind1pct": base.arrivals(windage=0.01)}
    out["ablation"] = {ch: {k: summarise(A, Ek, ci, ki) for k, Ek in E.items()} for ch, A in chains.items()}
    # finding 10: D04 earliest onshore date
    Efull = E["full (shipped)"]
    out["D04_onshore"] = {}
    for ch, A in chains.items():
        P = fit.models(A, Efull)
        out["D04_onshore"][ch] = dict(find_date=summarise(A, Efull, ci, ki, null=False), onshore=summarise(A, Efull, ci4, ki4, null=False),
                                      bootstrap_find_date=fit.bootstrap(P, ci, ki)["D_B_minus_N"],
                                      bootstrap_onshore=fit.bootstrap(P, ci4, ki4)["D_B_minus_N"])
    out["D04_onshore"]["primary_non_find_media_trips"] = dict(
        find_date=summarise(chains["primary"], E["non-find media + non-find trips"], ci, ki, null=False),
        onshore=summarise(chains["primary"], E["non-find media + non-find trips"], ci4, ki4, null=False))
    out["seeds_decomposition"] = seeds_decomposition()
    json.dump(out, open(os.path.join(RES, "ablation.json"), "w"), indent=1, default=float)

    print("classification:", counts)
    for ch in chains:
        print(f"\n## ablation, chain = {ch} (21 finds, tau 180 d)")
        print("| effort covariates | B best | LR95 B | max logL B - C (null p95) | N best | C best | D = B - N | C - N (residence) | B - C (effort) |")
        print("|---|---|---|---|---|---|---|---|---|")
        for k, r in out["ablation"][ch].items():
            print(f"| {k} | {-r['B']:.1f}S | {-r['B_lr95'][0]:.1f}-{-r['B_lr95'][1]:.1f}S | {r['dll_BC']:+.2f} ({r['null_p95_dll_BC']:+.2f})"
                  f"{' pass' if r['effort_term_passes_frozen_rule'] else ' fail'} | {-r['N']:.1f}S | {-r['C']:.1f}S | {r['D']:+.0f} | "
                  f"{r['D_residence_C_minus_N']:+.0f} | {r['D_effort_B_minus_C']:+.0f} |")
    print("\n## D04 onshore date (2015-12-23) vs find date (2016-03-22)")
    for ch, v in out["D04_onshore"].items():
        a, b = v["find_date"], v["onshore"]
        print(ch, "find_date N C B", a["N"], a["C"], a["B"], "D", a["D"], "dBC", a["dll_BC"], "| onshore N C B", b["N"], b["C"], b["B"],
              "D", b["D"], "dBC", b["dll_BC"], "LR95 B", b["B_lr95"], "| boot D", v.get("bootstrap_find_date"), "->", v.get("bootstrap_onshore"))
    if out["seeds_decomposition"]:
        print("\n## decomposition over drifter-bootstrap seeds")
        print(json.dumps(out["seeds_decomposition"], indent=1))


if __name__ == "__main__":
    main()
