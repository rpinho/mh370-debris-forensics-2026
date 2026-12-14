# Lead 41 FREEZE: what does the ABSENCE of MH370 debris on eastern/northern coasts rule out?

Frozen 2026-12-13, before reading shared/debris_finds.csv (which did not yet exist) and before computing any
arrival fraction from the 7th arc. Changes after this go to FREEZE_AMENDMENTS.md, labelled pre-/post-outcome.

## Hypothesis

H: for each 2° start-latitude bin L on the 7th arc (20-40°S; bins 20-22, ..., 38-40°S), the observed pattern
"n confirmed/likely finds, all on western-IO coasts, none on WA/W Sumatra/S Java/Sri Lanka/Maldives/Somalia"
has likelihood Lik(L). Bins with Lik(L)/max Lik < 1/20 are "excluded by absence".
A null or inconclusive answer (no bin excluded once detection is accounted for) is a result.

## Data

- Transport: NOAA GDP 6-h QC product subsampled daily. (a) shared cache
  agy_swarm_1213/mh370_drift_bayesian/data/gdp_tracks_io_2005_2024.npz (50°S-5°N, 15-120°E, 2005-2024, with
  `undrogued` flag), (b) my own ERDDAP download north of 4.5°N (4.5-30°N, 38-100°E, daily orderByClosest, with
  drogue_lost_date), linked to (a) by exact (time, lat, lon) matches in the 4.5-5°N overlap.
  (c) GDP 2014 6-h file and per-drifter `typedeath` (ERDDAP) to validate the grounding criterion.
- Land: Natural Earth 50 m land polygons.
- 7th arc: small circle around a geostationary point at 64.5°E with latitude and range fitted so the arc
  passes through the two published 7th-arc corner points 38.3°S 88.0°E and 33.5°S 95.0°E (ATSB 2014 search
  area, quoted in the Wikipedia satellite-communications article; aircraft altitude 10 km). Check: the result
  must pass within ~0.6° longitude of CSIRO's 35.6°S 92.8°E. Sat-lat fit ≈1.21°N (published ±1.6° band), see
  src/arc.py. Arc uncertainty ~0.5° lon is far below the 1° grid and 2° bins.
- Finds (TARGET, read only after this freeze): shared/debris_finds.csv. Rows counted = the table's top
  confidence tiers (confirmed + almost certain/highly likely/likely, or the table's equivalent wording) with
  find date <= 2017-12-31. Sensitivity: all rows; all dates. Each row mapped to one of my coast codes by its
  country/coordinates. Duplicated items (same object reported twice) count once.

## Transport model (empirical Markov chain, documented in src/markov.py)

- Grid 1°x1°, domain = union of the two data boxes; leaving it = absorbing "exit".
- Step T = 5 days; transitions from every daily fix to the fix 5 days later on the same drifter (no gaps > 1 d).
- Undrogued segments only (primary); drogued segments (sensitivity). Four seasonal matrices by month of the
  transition start (DJF, MAM, JJA, SON); rows with < 10 seasonal transitions fall back to the all-season row;
  rows with < 3 all-season transitions are treated as "exit" (no information).
- Beaching: a drifter is "grounded" if its last fix is within 25 km of NE-50m land, it ends before
  2024-12-01, and its end is not explained by leaving the data boxes. Validated against GDP typedeath==1
  ("ran aground") on drifters whose GDP ID can be recovered; reported as a confusion table, not tuned.
  Coastal cell = cell with 0 < land fraction < 0.95 (0.1° sampling) or containing an island polygon.
  Per-step beaching hazard per coast region c: b_c = (G_c + 2) / (S_c + 2/b_all), G_c = groundings in c's
  cells, S_c = drifter-steps starting in c's cells, b_all = pooled over all coastal cells (shrinkage).
  Beaching transitions: P'(i→j) = (1-b_c(i)) P(i→j), P'(i→beach_c) = b_c(i). Sensitivity: Miron-style
  b_i = land fraction of cell i.
- Coast regions (boxes, assigned in priority order, details in src/coasts.py): find coasts REU, MUS (incl.
  Rodrigues), MDG, MOZ, TZA, ZAF; primary absent coasts WA (21.5-35.5°S), SUM (west Sumatra incl. Nias,
  Mentawai), JAV (south Java + Lesser Sunda), SRL, MDV, SOM; secondary absent KEN, SYC, CHG, CCX, IND, OMY;
  everything else OTH (not used in the likelihood: unknown detection).
- Start: uniform along the arc within each 2° bin (0.05° latitude spacing), mapped to cells, released
  2014-03-08; propagated with the season-appropriate matrix to 2017-12-31 (≈ 278 steps).
  Output: a_c(L, t) = fraction beached on coast c in each 5-day step; arrival fraction = sum over the window.
- Uncertainty in the matrix: 50 bootstrap resamples of drifters (seeded).

## Detection model

Per-coast lognormal prior p_c (median, 90% interval) frozen in results/detection_evidence.md (Réunion = 1).
Time factor kappa = 0.5 before 2015-07-29 for all coasts except WA (kappa = 1). Sensitivity kappa ∈ {0.1, 1}.

## Statistic

Expected finds on coast c: lambda_c = N * D_c(L), D_c = sum_t a_c(L,t) * p_c * kappa_c(t).
Conditional on the total number of finds n (removes N exactly; Poisson → multinomial):
- PRIMARY (absence only): Lik_A(L) = (W/(W+A))^n, W = sum over find coasts D_c, A = sum over the six primary
  absent coasts D_c. If the table shows a find on an "absent" coast, that coast moves to the find side with
  its count and the full multinomial below is the primary instead (decided by the data, rule fixed now).
- SECONDARY (full pattern): Lik_M(L) = prod_c (D_c / sum_k D_k)^{n_c} over all find + primary absent coasts.
- Reported with: (i) no detection model (p_c = 1, kappa = 1); (ii) prior medians; (iii) marginal over the
  prior: Lik(L) = mean over 2000 seeded prior draws of Lik(L | p); (iv) + secondary absent coasts.
- Decision: bin L excluded if Lik(L)/max_L' Lik(L') < 1/20 (strong if < 1/100). The headline is (iii).
  An exclusion is called "robust" only if it also holds in >= 80% of matrix bootstraps and with all absent-coast
  detection medians halved. Bins where arrival on all absent coasts is ~0 cannot be excluded by absence.

## Controls (run and reported before the real-target numbers are read)

1. Planted start: for each true bin L*, simulate 1000 find sets (n = 30 as default, then n = observed) from a
   transition matrix built on a random half of the drifters (by drifter, seeded) with detection drawn from the
   prior; infer with the other half and the marginal-prior likelihood. Report coverage (L* not excluded,
   target >= 90%) and power (bins excluded). Nulls: with a matrix that has no real transport (row-shuffled
   destinations), the procedure must not exclude bins more often than ~5% when L* is uniform.
2. Detection sweep: multiply all absent-coast detection medians by s ∈ {0.01, 0.03, 0.1, 0.3, 1, 3}
   (clipped at 1); report exclusions vs s and the smallest s at which each excluded bin stays excluded. A result
   that holds only for p_detect = 1 is reported as such.
3. Positive control: (a) transport holdout: the model built on even-year drifters predicts, for odd-year
   undrogued drifters passing within 1° of the arc, the share grounded on each coast region within 1 year;
   compare with observed groundings (no detection: GDP knows where its drifters die). (b) Western finds:
   at the best bin, each find coast's observed count must lie inside the model's 95% predictive interval
   (multinomial with prior-marginal detection); failures are reported.
4. Null: randomise which coasts got the finds (permute the observed per-coast counts across all find +
   absent coasts, 1000 seeded permutations); report how often the real data's number of excluded bins and
   max-to-min likelihood ratio is reached.

## Implicit assumptions to test (in NOTES.md)

Debris items move like undrogued drifters; climatological transport represents 2014-2017; grounding criterion
captures beaching; detection constant within a coast after awareness; finds independent; no finds hidden in
unreported official channels; time window adequate (late-arriving items after 2017 ignored).
