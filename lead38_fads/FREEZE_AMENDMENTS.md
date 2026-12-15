# FREEZE amendments (lead 38)

## A1 (pre-outcome, 2026-12-13T18:08:05Z): column mapping and find sets
Made after reading shared/README.md and the CSV header only (no rows read yet).
- lat/lon = `lat`,`lon`; status = `classification`; date = `earliest_known_onshore_date` when set, else `find_date`
  (README guidance for arrival-time work; replaces my frozen "first-reported date" rule for uncertain dates, which the
  README's onshore column supersedes; month-precision dates stay at the 15th as given).
- Strict set = classification in {confirmed, almost_certain, highly_likely} (official 3+7+8 = 18 items), lon < 70°E.
- Sensitivity set: the frozen text said "all listed finds", which would include items ruled not_from_mh370 and non-beach
  rows. Changed to: classification in {confirmed, almost_certain, highly_likely, likely, unknown}, excluding X03, X05, X14,
  X15 (README: not aircraft beach finds) and excluding not_from_mh370; lon < 70°E.
- C1/C2 rerun at the real strict N before scoring (run_all.sh does this).

## A2 (post-outcome, 2026-12-13T18:13:59Z): CDF horizon bug
After the first S2 run I listed the strict finds and saw three find dates past the frozen 900-day horizon (D22 902 d,
D26 1021 d, D27 1056 d). The window/cumulative lookups silently clipped them to day 900, which under-counts their
arrival probability (the window collapsed to ~25 days). The same clipping hit synthetic finds in C1/C2 (arrival ≤ 900 d
+ up to 180 d residence). Fix: CDF horizon 1150 d (230 steps) for inference in controls and scoring; the generator
horizon stays at the frozen 900 d; lookups past the horizon now raise. This changes the statistic's implementation,
not its definition. Both the pre-fix (results/pre_A2/) and post-fix results are kept; the verdict uses the post-fix run.
A2 addendum: the first fixed run raised on a 1164-d find (D31, approx date 2017-05-15) in the "all" set; horizon raised
to 1300 d (260 steps). Strict-set results at 1150 d and 1300 d horizons are reported; they should agree because all
strict finds are ≤ 1056 d.

## A3 (post-outcome, data repair, 2026-12-14): ASCAT wind file for the extra-windage classes
Found after the S2 outcome was known (so labelled post-outcome), by a lane-level check of the input data, not by looking at
any fit. The frozen wind input (`data/ascat_wind_2014_2016.nc`, the original download, 34 monthly fields
Mar 2014 - Dec 2016) has **no valid cells in 2014-05** and **corrupt cells in 2014-04**: valid April 2014 cells correlate
with NCEP/NCAR R1 10 m winds at r = 0.66 (u) / 0.28 (v), against r = 0.90-0.99 in the other 2014 months.
`wind_clim()` takes NaN-skipping calendar-month means and then `nan_to_num`, so the May climatology silently used only
2015-2016 and the April climatology mixed in the corrupt 2014 values (climatology change after repair over the model
domain: April rms du 1.59 / dv 1.40 m/s, max |Δ| 6.9 m/s; May rms du 0.63 / dv 0.38 m/s; all other months unchanged).
Only classes U+1% and U+2% (and anything built from them) read the wind; D and U are unaffected.
Fix: `src/model.py` now reads `../shared/ascat_wind_2014_2016_filled.nc` (built by `../shared/src/fill_ascat.py`; report
`../shared/ascat_fill_report.json`): May 2014 filled on all 87,561 ocean cells and all of April 2014 replaced (rule fixed
before any drift rerun: replace a 2014 month whose valid cells correlate with NCEP at r < 0.8), from NCEP R1 10 m winds
(labels +6 h) calibrated per component on the 2014 overlap (u: a = -0.209, b = 1.077, r = 0.986, rms 0.98 m/s;
v: a = 0.293, b = 0.968, r = 0.942, rms 0.95 m/s; n = 700,488). Windage matrices are cached under a new key
(`..._windfilled.npz`) so stale matrices cannot be reused. Tests: `test_wind_filled` (every calendar month uses all its
years on every ocean cell; 2014-05 finite on every ocean cell; the model points at the filled file) and
`test_wind_raw_was_broken`. The statistic, thresholds and decision rules are unchanged. Old vs new numbers: REPORT.md §6.

## A4 (post-outcome, 2026-12-14): bug 6, score horizon for the sensitivity ("all") set
The interrupted A2 rerun crashed in `score.py` on D30 (2018-08-15, 1621 d after 8 Mar 2014) in the "all" set, past the
1300-d CDF horizon (the A2 guard raised as designed). Fix: `score.py` uses its own horizon of 1650 d (330 steps); the
controls keep 1300 d (synthetic finds are ≤ 1080 d). Strict-set values are unchanged by construction (all ≤ 1056 d;
CDF values at earlier steps do not depend on the horizon). Test `test_score_horizon`.

## A5 (post-outcome, reporting addition, 2026-12-14): resampling spread
Added `src/seeds.py`: 10 drifter-id bootstrap resamples (seeds 0-9) plus a no-resample "base", each rebuilding the 5-day
matrices of D, U, U+1%, U+2% and rescoring S1, S2 (strict) and C1/C2 at the real N with the class's own half-A/half-B
matrices (controls rng 1000 + seed). The frozen decision rule is applied per seed; the U+1%/U+2% C2 nulls use the same
construction as the frozen U/D nulls (extension, not frozen). This adds a spread to report next to each effect; it does
not change the verdict rule.

## Release note (2026-12-14, not a method change)
For the public release, FREEZE.md is shipped byte-identical, so its sha256 in FREEZE.sha256 verifies. Its one data path
(`agy_swarm_1213/mh370_drift_bayesian/data/gdp_tracks_io_2005_2024.npz`) names the folder on the analysis machine
where the shared raw GDP file sat. In this release that same file (same sha256 `a1448fd6...`) is
`data/gdp_tracks_io_2005_2024.npz`; the code reads it from there.

## A7 (2026-12-14, post-outcome, after release 1.0): Metop-A wind sensitivity

A prior-art check found that the All-Metop ASCAT gap runs from 3 April to 14 June 2014 in the daily product (15 June partial), so June 2014 is a composite of 15–30 June, and that the Metop-A-only monthly product is complete for April–June 2014. The rerun uses that product for April, May and June 2014 (`shared/src/fill_ascat_metopa.py`), with all code unchanged, as a sensitivity. The shipped NCEP fill (April and May only; June keeps the half-month All-Metop composite) stays the reported wind for continuity with release 1.0. That is the only reason: Metop-A is the better fill on data quality, and some +1% windage numbers below depend on the choice. The A3/A4 fill rule was itself a post-outcome repair, so no frozen rule decides it. Outputs: `results_a7_metopa/`.

- Classes D and U, all mixtures and all controls: identical.
- U+1% and U+2%: every best latitude (window and cumulative, strict and all-finds sets) unchanged. R changes by at most 1.3 log-likelihood (strict U+1% 61.14 → 61.10; U+2% 68.94 → 69.59). U+2% strict support 36–37S → 35–37S; all-finds cumulative support 31–35S → 31–34S.
- Réunion ≤508 d peak probability: U+1% 0.090 → 0.090 (0.0903 → 0.0896, 31S); U+2% 0.111 unchanged (33S). No verdict changes. Seeds were not rerun for lead 38. The run log is `results_a7_metopa/a7_run.log`.
- How to reproduce A7: `shared/README.md`, section "Reproducing amendment A7".
