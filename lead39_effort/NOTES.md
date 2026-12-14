# NOTES, lead 39

## Assumptions and how each was checked

| # | Assumption | Check | Result |
|---|---|---|---|
| 1 | 7th arc = small circle through 35.6S 92.8E around (1.57N, 64.47E) | src/tests.py test_arc; lon at 25/30/38S printed by src/arc.py | anchor reproduced to <0.02 deg; altitude/BTO details ignored (<~0.3 deg) |
| 2 | 5-day, 1-deg Markov chain from GDP drifters is a usable debris drift model | control 2 (held-out drifters) | partial: see REPORT (frozen form fails, survival-corrected form passes; northernmost band misplaced) |
| 3 | Chain conserves mass (arrived + floating + lost <= 1) | test_chain_mass | PASS |
| 4 | Windage shift operator conserves mass | test_windage_mass | PASS |
| 5 | Stock recursion = brute-force exponential sum | test_stock | PASS |
| 6 | Shifted effort really moves the flaperon onset | test_effort_shift | PASS |
| 7 | Beach residence tau = 180 d | planted misspecification (tau truth 60 / 365) | NOT robust: tau and latitude trade off, about +3 / -3 deg bias |
| 8 | Awareness curve form | planted misspecification (faster decay, higher floor) | ~2 deg southward bias |
| 9 | Drifter test set is unbiased in time | no: drifters die, so arrivals are selected for short travel | fixed in control only by truncating the window at the last fix (amendment A2) |
| 10 | Coast totals depend on start latitude | src/test_chain.py output | weakly: after 5.8 yr the 1-deg chain spreads mass to every coast in nearly the same proportions; latitude information is almost all in the timing |
| 11 | GDP domain edges | pairs with an out-of-domain end are only 6e-6 of pairs because the npz is clipped to the domain; mass at the edges is not lost as it would be in reality (Agulhas leakage into the Atlantic, eastward exit past 120E) | small for the western-IO coasts; noted as a limit |

## Bugs found (each became a test or a fix)
- Frozen coast order made MDG swallow Comoros/Mayotte (COM had 0 cells). Fixed pre-outcome (amendment A1); grid printout shows COM 4 cells.
- First coastal mask counted all-land interior cells as coastal (1383 cells, 972 fully land). Fixed (A1): 411 coastal cells.
- zsh glob "no matches found" broke the first wait loops on shared/*.csv (no effect on results).

## Not done / dropped
- Tourism-season multiplier: no clean public monthly arrivals table found quickly for Réunion/Mauritius/Madagascar
  (one search; results inconsistent). Dropped; it was a sensitivity only.
- Google Trends: not fetched (no official API without sign-in; avoided unofficial scraping).

## Post-outcome notes (2026-12-13)
- Finds table: D20 (Kosi Bay, South Africa) lies 3 km south of the MOZ/ZAF border and inside the frozen MOZ box; kept
  as MOZ per rule; as ZAF nothing changes. No other mapping problems; X14 (Australia) is outside every frozen coast
  (only in the with_unknown set, dropped).
- gibson_trips.csv mixes single trips, organised government searches and year-long collector networks, and one row
  (Gibson early trips 2015-05-01..2015-12-31, Mauritius/Réunion among others) has imprecise dates that put heavy effort
  on Réunion/Mauritius BEFORE the flaperon find. Under the literal frozen rule this pulls the effort model to the north
  grid edge; with trips <= 60 d the effort-corrected best bin is 27.5S. Suggest the table builder add a column for
  "on-beach search days" separate from "network active".
- The B profile is flat 20.5-30.5S; the best bin is not a point estimate.
- Drift speed (windage/drogue) and beach residence time are nearly degenerate with start latitude in this model.

## New leads
1. Fit windage and latitude jointly with item-type-specific windage (flaperon vs. panels) and a per-item residence
   time, using the barnacle/fouling notes in the finds table as a residence-time covariate.
2. Replace the climatological chain with 2014-2017 time-specific drift (e.g. GDP-calibrated altimetry + Ekman), and
   rerun control 2 on drifters that were afloat in 2014-2016 only.
3. Build an "on-beach search days" table per coast (beach clean-up logs, reward campaigns, Gibson itineraries) with a
   reported find-rate per search day; this would turn the effort amplitudes from hand-set into estimated.
4. Joint likelihood with lead 41's absences (WA, Indonesia), where effort is documented (Tangaroa Blue clean-ups), so
   the absence term is also effort-weighted.

## 2026-12-14 (amendment A4)
- BUG (data): the original ascat_wind_2014_2016.nc has 0 valid cells in May 2014 and corrupt April 2014 (r vs NCEP 0.66 u / 0.28 v).
  windage.py nan_to_num'd it, so May 2014 had zero windage, and 9% of ocean cells in April 2014 had zero wind on top of
  the corrupt values. Now test_wind_coverage_every_month (fails on the old file: 2014-04 0.91, 2014-05 0.0 ocean coverage)
  plus a hard guard in shift_operator_factory (< 95% coverage raises). Lesson: nan_to_num on a forcing field hides missing months;
  check per-month coverage of every forcing before use.
- BUG (cache): windage cache keys did not include the wind source, so a repaired file would have silently reused stale arrays.
  The key now carries WIND_TAG, and the stale w>0 caches were moved to the Trash.
- Effect of the repair: the primary model is unchanged (it uses no wind). The windage variants moved by <= 2 deg (1%: B 39.5S -> 37.5S).
- Seed spread (drifter bootstrap, 100 seeds): the shift sign is robust (100/100), the southern edge is not (87/100, 25.5-33.5S),
  and the drift-speed assumption dominates. Under 1% windage, N is pinned at 39.5S in every seed, the southern claim fails in
  100/100, and that variant has the higher likelihood (B -139.3 vs -142.6).
- Assumption 12 (new): "the transition matrices are a fixed, known operator". Checked by the drifter bootstrap: best-B
  latitude moves 20.5-28.5S across resamples, so sampling noise in the GDP matrices alone is several degrees.
- New lead: fit windage jointly as a free parameter with latitude, profiled, and report the latitude marginalised over windage.
  Because of the speed-latitude degeneracy, a single-windage latitude is not a result.

## 2026-12-14 (amendment A5, referee R1)
- Assumption 13 (new): "the effort covariates are exogenous to the finds". FALSE as built: 29/49 media rows and 9/15 trip
  rows are dated by finds, and the frozen awareness step is dated by the first find. results/covariate_classification.csv.
  With only find-independent rows, B - C = -4.8 (frozen threshold +3) and D = +7, all residence (src/ablation.py).
- Assumption 14 (new): "D measures effort". Only partly: D = (C - N) + (B - C) = +7 residence + 9 effort in the primary
  chain. A null world with no effort still gives D median +5 to +9 (src/null_world.py).
- Circular null: rebuilding covariates from simulated finds gives B - C 95th pct about +4.7, below the real 7.97. The
  real finds are more bunched around their own report/trip dates than independent draws. Bursty real effort and clumped
  arrivals both explain this; the likelihood treats finds as independent, which a same-trip batch (D11-D18) violates.
- An awareness step on 2016-02-01 alone fits as well as the hand-built effort (+7.96). The data prefer a late onset;
  they do not pick the flaperon date.
- Control (ii)'s northward chain bias moves N and B similarly in 20-36S and adds about +1.4 deg to D on average
  (src/drifter_world.py); up to +8 deg where the truth is at the south edge and N is censored.
- D04 onshore date (2015-12-23) changes no latitude by more than 1 deg; B - C 7.97 -> 6.86.
- BUG? (no): fit.bootstrap matmul RuntimeWarning is a numpy 2.0.x + Accelerate artefact; reproduced in a scratch venv,
  values identical. Now einsum + finiteness assert + test_bootstrap_matches_brute_force.
- Bug fixed in this round's own code: none found; the classification subsets are tested to rebuild the frozen covariates exactly
  (test_covariate_classification_complete).
- New lead: model finds as clustered (one search event, several finds) with a per-trip random effect, so a batch counts
  once; and estimate the awareness onset as a free parameter instead of fixing it to the first find.
