# FREEZE amendments (lead 39)

## A1 (pre-outcome, 2026-12-13, before any target or covariate file existed)
- Coastal cells = 1-deg cells with 0 < land fraction < 0.999 (all-land interior cells are not "coastal"; they receive no
  drifter mass anyway, so this changes nothing numerically except bookkeeping).
- The frozen list order put MDG before COM and the MDG box overlaps the Comoros/Mayotte cells, which left COM with zero
  cells. Fix: cells whose centre lies in the COM box are COM. Reason: Comoros/Mayotte are not Madagascar.

## A2 (pre-outcome, 2026-12-13; target and covariate files still absent)
Control 2 as frozen (one find per drifter, untruncated arrival density) gave mean percentile rank 0.470 (frozen threshold
< 0.4: FAIL), permutation p = 0.004, median |error| 5 deg (baseline "always predict the median bin" 6.0 deg mean error vs
model 6.3). A supplementary pooled look (drifters grouped in 4-deg true-start bands) showed the model systematically
placing real drifters 4-8 deg too far north. A likely cause specific to the drifter test set: drifters die (track ends),
so the drifters that "arrive" are selected for short travel times; debris has no such cutoff. Added, without changing the
frozen rule or its verdict:
- control 2 variant with the arrival likelihood conditioned on arrival before the drifter's last fix (truncated window);
- control 2b, pooled by 4-deg band (src/control_gdp_pooled.py).
The frozen verdict for control (ii) stays whatever the frozen statistic says (FAIL for the untruncated version). The
truncated variant is reported next to it and is labelled as an amendment.

## A3 (post-outcome, 2026-12-13): how the frozen rules met the actual covariate files
Applied literally, not changed:
- gibson_trips.csv also holds organised searches (France, Mauritius govt, AMSA, Australian clean-ups) and two year-long
  "collector network" rows (Madagascar 2017, 2018) plus one imprecise row "Gibson early trips 2015-05-01..2015-12-31"
  covering Mauritius and Réunion. The frozen rule (+5 on every day of a trip on a frozen coast) was applied to all rows
  that name a frozen coast. Effect: very high effort on REU/MUS from May 2015 (before the flaperon) and on MDG for most
  of 2017-2018 (figure effort_and_finds.png). Australian rows map to no frozen coast and are ignored.
- media_events.csv scope strings were mapped to coasts by name (esp. South Africa -> ZAF, esp. Mauritius -> MUS,
  esp. East Africa -> TZA, Mascarenes -> REU+MUS+ROD, Madagascar -> MDG); others treated as global (0.5).
- Finds tiers: PRIMARY = confirmed + almost_certain + highly_likely + likely (n = 21); "unknown" (15) and
  "not_from_mh370" (11) excluded; top tier = confirmed (n = 3). D20 (Kosi Bay, South Africa, 26.895S) falls inside the
  frozen MOZ box, and MOZ is listed first, so it is MOZ; reassigning it to ZAF changes nothing (posthoc.json).
Post-outcome checks added (all labelled POSTHOC, in results/posthoc.json): trips restricted to <= 60 days; Gibson-only
short trips; no trips; Gibson-found items removed with no trip effort; leave-one-find-out; windage grid 0-1%;
tau grid 30-730 d; D20 as ZAF.

## A4 (post-outcome, 2026-12-14): wind data repair (not a method change) and seed spread
Data repair. The monthly ASCAT file used for the extra-windage variants (the original download, ascat_wind_2014_2016.nc) has no valid
cells for May 2014, and its valid April 2014 cells are corrupt: against NCEP/NCAR R1 they correlate at r = 0.66 (u) and
0.28 (v), while other 2014 months give r = 0.90-0.99. src/windage.py passed the 1-deg means through nan_to_num, so the
windage variants had zero wind in May 2014 and wrong wind in April 2014, the first two months after the 2014-03-08
release. On the 1-deg grid, the share of ocean cells with non-zero wind was 0.0 in May 2014 and 0.91 in April 2014
(0.976-0.977 in every other month). Fix: src/common.py ASCAT_NC now points at shared/ascat_wind_2014_2016_filled.nc (built by
shared/src/fill_ascat.py; report shared/ascat_fill_report.json). In that file April and May 2014 come from NCEP/NCAR R1 10 m winds,
calibrated to ASCAT per component on the other 2014 months (u: offset -0.21, slope 1.077, r 0.986; v: offset 0.29,
slope 0.968, r 0.942). The windage operator, coefficients and every frozen rule are unchanged. Guards: shift_operator_factory
refuses any month with < 95% ocean coverage, and test_wind_coverage_every_month in src/tests.py fails on the old file
(2014-04 0.91, 2014-05 0.0) and passes on the repaired one (minimum 0.976). Windage cache files now carry a wind-source tag.
The primary model (no extra windage) does not use wind and is unaffected. Pre-fix outputs are kept in
results_pre_windfix_20261214/.

Seed spread (requested by the lane orchestrator, post-outcome, reporting only). The chain is deterministic, so a "seed" is
a drifter-level bootstrap. For seed s, numpy default_rng(39000 + s) resamples GDP drifters with replacement by drifter id,
and the transition matrices are rebuilt with each drifter's pairs counted as often as the drifter was drawn. N, C and B are
then refit for the primary matrices and for undrogued + 1% windage. Control (ii) is rerun with leave-one-drifter-out
matrices from the same resample. 100 seeds (src/seeds.py, results/seeds/). Decision thresholds are unchanged. The spread is
reported next to each effect and does not replace the frozen single-run verdicts.
"Southern exclusion edge" = southernmost bin of B's LR95 set (profile >= max - 1.92). The "south of ~32S disfavoured" claim
holds for a seed if no bin at or south of 32.5S is in that set.

## A5 (post-outcome, 2026-12-14): referee R1 response (findings 1, 2, 3, 7, 10, 12)
All of this was added after the outcome was known. No frozen rule, threshold or primary number changes; the new runs are
reported next to the frozen verdicts.
- Covariate classification (src/covariates.py, results/covariate_classification.csv). Every row of shared/media_events.csv
  (49) and shared/gibson_trips.csv (15) is labelled. Rule, written before any ablation number was computed:
  find-derived = the row's date is set by a debris find (the find, its report, examination, confirmation or ruling-out,
  a hand-over of found items, or a search/trip launched in response to finds or bracketing them); independent = anything
  else (disappearance, search phases, anniversaries, official reports, drift-study releases). Finds later ruled not MH370
  count as find-derived. Result: media 29 find-derived, 20 independent (4 of them marked borderline); trips 9
  find-derived, 6 independent, of which only one (Gibson early trips 2015, REU/MUS, imprecise dates, borderline) touches
  a frozen coast. The 20 independent media dates are exactly the referee's list. The shared files are not edited.
- The frozen awareness step is dated by the first find (D01). It is not a row of either file, but it is find-dated too.
- src/ablation.py: covariate ablation (primary and +1% windage chains), the decomposition D = (C - N) + (B - C), the
  D04 onshore-date rerun (referee finding 10) and the decomposition over the 100 A4 drifter seeds.
- src/null_world.py: null-world control for D and for B - C (referee finding 3). Truths with no find-dependent effort
  (C; awareness-only steps on 2016-02-01 and on 2015-01-29), n = 21 with the real per-coast totals, 500 sets per true bin,
  20 bins; fit with the shipped covariates and with "circular" covariates rebuilt from each simulated find set by the
  recipe that built the real ones. Plus 5 drifter-resample chains (A4 seeds 0-4) at true bin 29.5S.
- src/drifter_world.py: held-out GDP drifters of control (ii) turned into pseudo-finds by residence + effort thinning,
  fitted with their own leave-one-out chains, pooled by 4-degree band; compared with a chain-world reference (finding 7).
- src/effort.py: awareness onset is now a parameter (default 2015-07-29, unchanged). src/finds.py: optional
  onshore=True uses earliest_known_onshore_date where present (only D04).
- src/fit.py bootstrap: W @ v.T replaced by an einsum. numpy 2.0.2 with macOS Accelerate (the referee's setup, reproduced
  here in a scratch venv) emits divide/overflow/invalid RuntimeWarnings in that matmul although inputs and result are
  finite; values agree to 1e-13 and every argmax is the same. Not a bug in any number. Test added.

## A7 (2026-12-14, post-outcome, after release 1.0): Metop-A wind sensitivity

A prior-art check found that the All-Metop ASCAT gap runs from 3 April to 14 June 2014 in the daily product (15 June partial), so June 2014 is a composite of 15–30 June, and that the Metop-A-only monthly product is complete for April–June 2014. The rerun uses that product for April, May and June 2014 (`shared/src/fill_ascat_metopa.py`), with all code unchanged, as a sensitivity. The shipped NCEP fill (April and May only; June keeps the half-month All-Metop composite) stays the reported wind for continuity with release 1.0. That is the only reason: Metop-A is the better fill on data quality, and some +1% windage numbers below depend on the choice. The A3/A4 fill rule was itself a post-outcome repair, so no frozen rule decides it. Outputs: `results_a7_metopa/`.

- Primary model and every model without windage: identical (main.log identical apart from the windage line, which is also identical).
- Windage grid (B, C, N at 0.25%, 0.5%, 1%): every best bin unchanged; max log-likelihoods move by at most 0.54; one LR95 bound moves 1° (B at 0.5%: 39.5–27.5S → 38.5–27.5S).
- Seed medians: every best latitude and D unchanged; median B − C 8.38 → 8.36 (+1% windage).
- +1% windage, 100 drifter seeds: D = B − N is +2 (unchanged); D > 0 in 75/100 seeds (was 65/100), D ≥ 2 in 72/100 (was 57/100); south-of-32S claim holds in 0/100 (unchanged); B − C ≥ 3 in 100/100 (unchanged); N at the 39.5S edge in 100/100 (unchanged).
- Ablation, +1% windage chain (`results_a7_metopa/ablation.log` vs `results/ablation.log`), every change:
  - non-find media only, no trips: B best 39.5S → 37.5S, LR95 39.5–34.5S → 39.5–33.5S, D 0 → +2;
  - trips only, no media: LR95 39.5–32.5S → 39.5–31.5S, B − C +1.29 → +1.32 (null p95 −4.80 → −5.39);
  - awareness step only, moved to 2016-02-01: LR95 38.5–28.5S → 37.5–28.5S;
  - D04 onshore date: B 37.5S → 36.5S, D +2 → +3, B − C 6.79 → 6.84, bootstrap D 95% interval 0 to +7 → 0 to +8;
  - decomposition over seeds: effort part B − C (latitude) 95th percentile +3.05 → +4; share of seeds where residence is at least half of D 0.43 → 0.41;
  - the find-independent rows (non-find media + non-find trips) stay D = 0 and fail; the range of D across covariate choices stays 0 to +7; B − C values otherwise move by ≤ 0.2;
  - the null-p95 column moves by up to 1.0 (awareness step moved to 2016-02-01: −3.05 → −2.08), with no pass/fail flip.
- Not rerun with Metop-A: `null_world.py` and `drifter_world.py`. Per-seed files and `seeds.log` are in `results_a7_metopa/`.
- How to reproduce A7: `shared/README.md`, section "Reproducing amendment A7".
