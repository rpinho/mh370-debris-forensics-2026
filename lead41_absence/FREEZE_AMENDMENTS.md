# FREEZE amendments

## A1 (pre-outcome, 2026-12-13T18:25Z; debris_finds.csv not yet read)
Beaching hazard: the frozen shrinkage estimate (G_c+2)/(S_c+2/b_all) is a RATE per 5-day step and exceeds 1 for
Somalia (G=125 groundings over S=107 step-equivalents). Instead of clipping at 1 it is converted to a per-step
probability b_c = 1 - exp(-rate). S_c is counted as (undrogued drifter-days in c's coastal cells)/5, since
transitions start every day (overlapping). Same estimator otherwise.

## A2 (pre-outcome, implementation detail)
Planted-start and null controls simulate full find sets that can include finds on "absent" coasts; the frozen
rule (absence-only binomial-zero likelihood if no absent-coast finds, else full multinomial) is applied as written.
The absence-only likelihood is computed in its binomial form P(n_abs | n, q=A/(W+A)), which equals the frozen
(W/(W+A))^n when n_abs = 0.

## A3 (pre-outcome)
NE-50m land omits most Maldives/Chagos/Seychelles/Cocos atolls (MDV had 2 coastal cells). Land = NE-50m land
UNION NE-10m minor islands, for coastal-cell flags and the 25-km grounding distance.
Update to A3 (pre-outcome): NE-10m minor islands contains none of the Maldives atolls and the NE-10m land file
download was truncated, so a small documented gazetteer of island centres (src/coasts.py GAZETTEER: Maldives,
Rodrigues, Cocos, Christmas, Chagos, Seychelles group, Tromelin, St Brandon, Agalega) is added as 0.05° discs.

## A4 (pre-outcome)
Drogued sensitivity: only 13 drogued drifters grounded (drogues are usually lost long before beaching), so a
drogued-only hazard is unidentifiable and gave zero arrival on all western coasts. The drogued sensitivity now
uses drogued transitions with the undrogued beaching hazards.

## A5 (POST-outcome: written after reading shared/debris_finds.csv and README; changes no headline)
- "All rows" sensitivity interpreted as: every row except `not_from_mh370` and the four non-beach rows the
  shared README flags (X03, X05, X14, X15); i.e. adds the `unknown` items (n = 33). Including ruled-out items
  would be meaningless. No unknown item lies on an absent coast, so the absence-only rule still applies.
- Finds are mapped to coast regions by the same boxes as the grid cells. D20 (Kosi Bay, 26.9°S, on the
  Mozambique/South Africa border) therefore counts as MOZ, not ZAF. Both are find coasts; it does not affect A.
- The shared table also lists ruled-out items on WA (Augusta 2014) and the Maldives (2015): they support the
  frozen detection priors for those coasts but were not used to change them.

## A6 (POST-outcome, 2026-12-14: response to blind referee R1, finding 6 and finding 8 as it applies here)
Written after the finds were read and after the referee report. Adds analyses; changes no frozen rule, threshold
or prior. FREEZE.md and results/detection_evidence.md are unchanged (FREEZE.sha256 still verifies).
- Power control (src/amend_a6.py `power`): planted worlds at n = 21, 31, 49, 100 finds and absent-coast detection
  scale 1 and 3 (applied in both generation and inference, so the world is correctly specified: a best case).
  Truth from drifter half A, inference on half B, detection marginalised over the frozen prior, 2000 sims per true
  bin, seeds fixed. Reports P(bin j excluded at 1/20 | true bin L), the expected number of wrong bins excluded,
  and the same conditional on zero absent-coast finds (the pattern actually observed).
- Transport holdout re-tested (src/amend_a6.py `holdout`) from the shipped holdout table: cells with expected < 5
  pooled into the rest-of-ocean cell (4 cells), and an exact-by-simulation (200,000 multinomial draws) goodness of
  fit on the original 7 cells (χ² and G statistics). The Sumatra+Java cell is reported on its own (Poisson tail).
- Detection prior (src/amend_a6.py `prior`): evidence rows dated by year in results/detection_dates_A6.md; a
  pre-2018-only prior (coasts whose basis is only 2018+ evidence get a vague 0.2 [0.02-1]); shape variants (WA
  high / = 1 / low, Somalia high, northern absent coasts high, western find coasts low, combinations); and a WA
  point-value scan with the other coasts at the frozen prior. These are sensitivity analyses, not a new headline.
- likelihood.draw_p / median_p take an optional `prior` argument (default = frozen PRIOR; outputs unchanged).

## Release note (2026-12-14, not a method change)
For the public release, FREEZE.md is shipped byte-identical, so its sha256 in FREEZE.sha256 verifies. Its one data path
(`agy_swarm_1213/mh370_drift_bayesian/data/gdp_tracks_io_2005_2024.npz`) names the folder on the analysis machine
where the shared raw GDP file sat. In this release that same file (same sha256 `a1448fd6...`) is
`data/gdp_tracks_io_2005_2024.npz`; the code reads it from there.
