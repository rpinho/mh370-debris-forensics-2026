# FREEZE: lead 38, dFAD-class drift from the 7th arc vs the MH370 debris timetable

Frozen 2026-12-13 (UTC), before reading `shared/debris_finds.csv` (it does not exist yet) and before computing any
7th-arc -> western-Indian-Ocean arrival outcome from GDP data. The only GDP look so far: fix counts near the arc
(28,705 daily fixes within 2° longitude of the arc at 19-41°S, 379 drifters, 72% undrogued) and the data's extent.

Prior knowledge I declare (not data I looked at here): the flaperon was found on Réunion on 29 Jul 2015 (~508 days
after 8 Mar 2014); several items were found in Mozambique roughly 21-25 months after; Miron et al. 2019 put the start
near 25°S with undrogued GDP Markov chains; CSIRO (Griffin et al.) favoured ~35°S.

## Step-1 result that forces the pivot
No public dFAD tracks exist for the Indian Ocean 2014-2016 (PRIOR_ART.md §1). So the dFAD question is answered through
the published, quantitative dFAD-to-drifter calibration (IO dFAD ≈ **drogued** GDP drifter: slope 1.00-1.03, windage
adds no skill; PRIOR_ART.md §2), applied to the GDP archive. This is "pivot (a)+(b)" in the brief, with (a) taken from
literature because the dFAD tracks themselves are not available.

## Hypotheses
H1 (dFAD analogue): a dFAD-class object (drogued-drifter behaviour) leaving the 7th arc (20-40°S) in March reaches
Réunion/Mauritius within ~16.7 months and Mozambique/Tanzania within ~2 years with non-negligible probability, from a
specific range of start latitudes.
H2 (latitude constraint): the debris find set (locations + dates) discriminates start latitude along 20-40°S, and the
answer depends on drift class (D = drogued/dFAD class; U = undrogued; U+1%, U+2% = undrogued plus extra windage).

## Data
- GDP daily fixes 2005-2024, `agy_swarm_1213/mh370_drift_bayesian/data/gdp_tracks_io_2005_2024.npz` (read in place).
- ASCAT monthly wind 2014-2016 (same folder), reduced to a calendar-month climatology, used only for the extra-windage classes.
- Natural Earth 50 m land polygons (land mask / coastal cells).
- 7th arc: `results/arc7_points.json` (PRIOR_ART.md §4).
- Target: `shared/debris_finds.csv` (read only after this freeze and after the controls pass).

## Model (fixed)
- Grid 1°×1°, domain 15-120°E, 50°S-5°N. Ocean cells: land fraction < 0.5 (NE 50 m). Coastal cell: ocean cell that
  contains any land or touches (8-neighbour) a land cell.
- Markov transition matrix, step Δt = 5 days, from all pairs of fixes of the same drifter exactly 5 days apart.
  Class D uses pairs with drogue on at both ends; class U uses pairs undrogued at both ends. Rows with < 5 transitions
  are set to "lost" (absorbing). Pairs ending outside the domain go to "lost"; pairs ending in a land cell are kept and
  remapped to the nearest coastal ocean cell.
- Extra windage classes U+α (α = 1%, 2%): each U pair's end point is shifted by α × (10 m ASCAT climatological wind of
  the start month at the start point) × 5 days before binning.
- Class mixtures for windage sensitivity: P_w = (1-w) P_D + w P_U, w ∈ {0, 0.25, 0.5, 0.75, 1}.
- Main = time-homogeneous (annual) matrix. Sensitivity = two seasonal matrices (Nov-Apr, May-Oct) applied cyclically from 8 Mar.
- Starts: the cell containing the arc point at each latitude 20, 21, ..., 40°S (21 starts). Horizon 900 days (180 steps).
- Arrival at a target set = first passage into it (absorbing for that target).

## Statistics (fixed)
S1 (H1, timetable): for each class and start latitude: P(first arrival at Réunion∪Mauritius target ≤ 508 d);
P(first arrival at Mozambique∪Tanzania target ≤ 730 d); median first-arrival time at each (conditional on arrival ≤ 900 d).
Réunion∪Mauritius target = coastal cells with centres within 200 km of (21.1°S, 55.5°E) or (20.2°S, 57.5°E);
Mozambique∪Tanzania = coastal cells with centre longitude < 41.5°E and latitude between 27°S and 4.5°S (African mainland side).
S1-direct (no Markov): real GDP drifter segments that pass within ±1° longitude of the arc at 20-40°S (first such fix
per drifter per 60-day window), followed forward until first entry into any WIO coastal cell (west of 60°E, south of 0°):
transit time vs start latitude, split by drogue status at the start; also restricted to Mar-Apr starts. Counts reported
even if tiny.
S2 (H2, latitude): composite log-likelihood over finds i: logL(lat) = Σ_i log( max(ε, F_i(t_i) − F_i(t_i − W)) ),
F_i = first-arrival CDF into find i's target set (coastal cells with centre within 200 km of the find; if none, the nearest
coastal cell), t_i = find date − 8 Mar 2014 in days, W = 180 days, ε = 1e-6. Secondary (robust to long beach residence):
logL_cum(lat) = Σ_i log(max(ε, F_i(t_i))).
Support interval: {lat : logL(lat) ≥ max logL − 2}.

## Find selection (fixed)
Use finds whose status in `shared/debris_finds.csv` is confirmed / almost certain / highly likely (or the README's
equivalent top two confidence tiers) with a find date and a location in the western Indian Ocean (west of 70°E).
Sensitivity: all listed finds with date and location. Column-name mapping is recorded in FREEZE_AMENDMENTS.md (pre-outcome)
once the README exists. Where the find date is uncertain, use the first-reported date.

## Controls (must pass before the real target is scored)
C1 planted-start recovery, held-out: split drifters into two halves by drifter id parity; build matrices from half A
(inference) and half B (generator). For each planted latitude (21 values) draw 1000 synthetic find sets of N finds
(N = the number of real selected finds; until known, N = 20 and N = 10), each find = (arrival cell's find-target,
arrival time + uniform(0, 180) d residence) sampled from the half-B chain, restricted to arrivals in WIO coastal cells
(west of 60°E) within 900 d. Infer with half-A matrices. Report median |error|, bias, and support-interval coverage.
Pass criterion for "the method can discriminate": median |error| ≤ 3° and coverage ≥ 80% for class U at the real N.
C2 null (shuffled start latitudes): 1000 synthetic sets where each find's start latitude is drawn uniformly from 20-40°S
(mixture). Statistic: R = max logL − min logL across latitudes. The real R must exceed the null 95th percentile to claim
the real data favour any latitude at all. Also report the fraction of null sets whose best latitude falls at each lat
(edge-pile-up check).
C3 class cross-test: generate with class U (half B), infer with class D (half A) and vice versa: quantify the latitude
bias caused by using the wrong drift class.
C4 unit tests: transition rows sum to 1 (incl. lost); first-passage CDF monotone and ≤ 1; arc points reproduce
2659-2663 nmi; a planted single-cell chain gives the analytic first-passage time.

## Decision rules
- H1: "dFAD-class objects reach X on the debris timetable from lat L" if S1 probability ≥ 5% for that start; "rarely"
  if 0.5-5%; "not on the timetable" if < 0.5%. Report per latitude, class D and U side by side.
- H2: a latitude claim is made only if C1 passes at the real N AND the real R exceeds the C2 95th percentile. Then report
  the support interval per class, and say whether D and U intervals overlap. If C1 fails or R ≤ null p95: "inconclusive
  for start latitude at this resolution", and report what latitude separation the method can resolve (from C1).
- Results are reported for all classes; the pre-declared debris class is U (debris = surface floaters); class D answers
  the dFAD-analogue question. No class is chosen after seeing the fit.
