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
