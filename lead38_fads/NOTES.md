# Lead 38 notes: assumptions, checks, bugs, new leads

## Implicit assumptions and how each was tested
| # | Assumption | Test / status |
|---|---|---|
| A1 | dFAD buoy tracks are not publicly downloadable | Checked IOTC site/resolutions, Maufroy 2015 and Imzilen 2019/2021/2023 data statements, Zenodo/Dryad/SEANOE APIs, web search. None public. No request sent (lane rule). |
| A2 | IO dFAD ≈ drogued GDP drifter (the "dFAD class") | Literature only: Imzilen 2019 Table 4 (slope 1.00-1.03, r 0.78-0.85, n 10-26k pairs) and Imzilen 2023 (windage adds no skill). Established in the tropics; **untested at 20-40°S** where winds are stronger and Ekman shear larger. Cannot be tested here without dFAD tracks. |
| A3 | Undrogued GDP ≈ surface debris | Standard proxy (Trinanes 2016, Miron 2019); real debris windage varies by item (CSIRO flaperon replica tests). Bracketed with U+1%, U+2% extra windage classes. |
| A4 | GDP drogue flag is right | Taken as given from the GDP archive (drogue-loss detection has known errors of days to weeks; Lumpkin et al. 2013). Mixtures w=0.25-0.75 bracket mislabelling. |
| A5 | A time-homogeneous 5-day Markov chain on 1° cells represents 2-year drift | Seasonal 2-matrix sensitivity run; Markov memory loss inflates dispersion (known for chains; Miron 2019 used 3 seasonal chains). Held-out planted recovery measures what the chain can recover of its own kind, not chain-vs-reality error. |
| A6 | First passage into a 200-km coastal target set = arrival at the find site | Fixed in FREEZE; debris finds also need beaching + discovery, which this lead does not model (lead 39's topic). The windowed W=180 d statistic assumes discovery within ~6 months of first arrival; the cumulative statistic drops that assumption. |
| A7 | 7th arc from public values | Cross-checked against an independent fit (arXiv:1811.09315): 2659-2663 vs ~2662 nmi. Test `test_arc`. |
| A8 | Drifters 2005-2024 sample the 2014-2016 circulation | Climatological; interannual variability (e.g. 2015-16 El Niño/IOD) not resolved. |

## Bugs found (each became a test)
1. `test_fp_analytic` first compared the simulator's mean hitting time to the untruncated geometric mean (4.0); the right
   reference is the 20-step truncated mean (3.77). Test fixed; simulator was right.
2. `test_cell_roundtrip` expected the cell centre of 21.1°S at 20.5°S; floor binning puts it in the 22-21°S cell (centre 21.5°S). Test fixed.
3. Early draft of `pairs()` had dead placeholder lines (unused keys); removed before any run.
4. `controls.py` crashed when a planted latitude had zero half-B arrivals at the WIO coast (`draw` returned None; class D at
   most latitudes). Fixed by skipping such planted sets and reporting the arrival fraction per latitude; the zero-arrival
   case is itself a result (class D almost never arrives).

5. **CDF horizon clipping** (found post-outcome, FREEZE_AMENDMENTS A2): three strict finds (D22, D26, D27) are dated
   902-1056 d after 8 Mar 2014, past the frozen 900-d horizon, and the lookups silently clipped them; synthetic finds in
   C1/C2 were clipped the same way. Fixed (1150-d inference horizon, lookups past it raise); test `test_horizon_guard`.

6. **Score horizon for the "all" set** (A4, post-outcome): D30 (2018-08-15, 1621 d) raised past the 1300-d CDF horizon in
   `score.py`, which killed the interrupted A2 rerun. Score now uses a 1650-d horizon; strict values unchanged. Test
   `test_score_horizon`.
7. **Wind input** (A3, post-outcome data repair): the raw ASCAT file has 0 valid cells in 2014-05 and corrupt 2014-04
   (r vs NCEP 0.66 u / 0.28 v). `wind_clim()`'s NaN-skipping mean + `nan_to_num` hid it. Now reads
   `../shared/ascat_wind_2014_2016_filled.nc`; windage matrices cached under a new key. Tests `test_wind_filled`,
   `test_wind_raw_was_broken`. Effect: U+1% R 61.64 -> 61.14, U+2% R 70.89 -> 68.94, no best latitude or verdict changed.

## Resampling spread (A5, 10 drifter-id bootstraps; results/seed_spread.json)
- Point estimates are stable: U window best 30-32°S, U cum 23-25°S, U+1%/U+2% window 37°S in 10/10, U+2% cum 33-34°S.
- Everything the verdict hinges on is not: U C1 coverage 0.43-0.79; null p95 range ~20 (U) to ~70 (D) logL units;
  U+1%/U+2% R beats own null in 2/10; U's Réunion <=508 d P drops below 5% everywhere in >=1 seed.
- Frozen verdict "inconclusive" in 11/11 runs (base + 10) for every class; the C1 U gate passes in 0/11.
- D's 20°S "best" counts eps-floor finds (0 at 20°S, 4-7 south of 32°S), not information.
- Not tested: current product / grid / wind product dependence (one of each here).

## Notes on shared/debris_finds.csv (no edits made)
- D11/D15 (Riake, 2016-06-06) and D16/D18 (Antsiraka, 2016-06-12) share place and date; they enter as separate finds,
  which double-weights those two events in a composite likelihood. Not an error in the table; a modelling caveat.
- D04 uses `earliest_known_onshore_date` 2015-12-23 (README guidance) instead of the official 2016-03-22 find.

## Checks run after the freeze (model diagnostics, not target data)
- D chain mass: from 30°S on the arc the mean position barely moves in 2 years (28.0°S 99.8°E at 180 d; 28.7°S 100.4°E at
  720 d), 98% stays east of 60°E, only 2-6% is lost to thin rows. Not a leakage artefact.
- Daily-velocity check near the arc (80-110°E): drogued drifters mean u = -1.5, +1.0, 0.0, +2.3 cm/s in 20-25, 25-30,
  30-35, 35-40°S (n = 10.7k-20.9k daily pairs, 119-184 drifters); undrogued u = -9.2, -2.4, +0.7, +8.3 cm/s and
  v = +3.0 to +3.6 cm/s (northward, Ekman/windage). The westward-and-northward debris route is carried by the wind-driven
  surface layer; at 15 m the eastern gyre is nearly stagnant (consistent with the eastward South Indian Countercurrent
  band at ~22-26°S partly cancelling the gyre flow).
- Real drifters (S1-direct): of 37 drogued-at-start arc crossings that later reached a WIO coast (17 drifters), 36 had
  lost the drogue before arrival. So the archive itself says: a persistently drogued object does not make that trip
  in the observed record; arrivals are by objects that became surface floaters.

## New leads
- L38a: the method's latitude answer is set by the windage class: U favours 22-26°S for a Réunion arrival by 508 d,
  U+1% favours 28-32°S, U+2% 31-34°S (S1). This one knob reproduces the split between Miron et al. 2019 (undrogued GDP,
  ~25°S) and CSIRO (replica-flaperon windage, ~35°S). A study that weights item-specific windage per find (flaperon,
  flap, panels, cabin parts) in the same Markov framework could test which items carry the latitude information.
- L38b: the mixture null's best-fit latitude piles up at 27-28°S (C2: 75-90% of null sets best at 26-30°S). Any
  Markov-likelihood start-latitude estimate near 25-29°S needs to beat this attractor, not just a flat prior.
- L38c: south of ~33°S planted starts are recovered 2.5-4° too far north with poor interval coverage (C1). The chain
  cannot separate 34°S from 40°S with arrival times alone.
- L38e: window vs cumulative statistic differ by ~8° in class U in every resample (31 vs 23°S): beach-residence time is a
  knob as strong as windage (lead 39 territory).
- L38f: C1 coverage falls with N (0.85/0.74/0.72/0.63 at N=10/18/20/30): the chain's model-error floor, not the number of
  finds, limits resolution.
- L38d: request route (not done, lane rule): IOTC / IRD-Ob7 dFAD trajectories with tail-loss information would give a
  real "partially drogued raft" class; dFADs deployed south of 8°S that beach in Madagascar/Mozambique are the closest
  real analogue.
