# Lead 41 notes

## Assumptions checked (with numbers)
1. **Grounding criterion captures beaching.** Last fix ≤ 25 km from land, ended before 2024-12, not at a data-box
   edge. Against GDP `typedeath` for 964 drifters with recoverable GDP IDs: 219 of 306 "ran aground" are flagged
   (recall 72%); 62 of 658 other deaths are flagged (9%; mostly "stopped transmitting" near coasts, plausibly
   beached too). Not tuned.
2. **Transport model predicts real groundings.** Even-year chain vs odd-year undrogued drifters starting in
   20-40°S, 85-110°E (448 starts, 89 grounded within 2 yr): WA 11 observed vs 10.3 predicted; western find
   coasts 48 vs 52.9; Somalia/Kenya/Oman 15 vs 13.0; chi² = 9.6, 6 dof, p = 0.14. One observed grounding on
   Sumatra/Java vs 0.10 predicted: the chain may under-predict the northern coasts (single event).
3. **Detection prior.** Set before reading the finds; generous to western coasts on purpose, which makes absence
   less constraining (guards against overstated exclusions). The sweep shows conclusions do not depend on it for scale 0.01-1.
4. **Climatology represents 2014-2017.** NOT tested well: the 2014-2017-only chain gives a flatter likelihood
   (min ratio 0.54, best 30-32°S) because it is sparse. CSIRO's key physics (March-2014 westward bands near 35°S
   and 30°S) is by construction absent from a climatological matrix. This is the main limit.
5. **Debris moves like undrogued drifters.** Drogued drifters fail as an analogue: they predict 40-400x more WA
   than western-coast arrival in the window (W = 0.0005-0.005 vs A = 0.1-0.2), contradicted by 21:0 at every
   start bin. Flaperon-type windage (faster westward) is not represented.
6. **Finds independent.** Six Madagascar finds come from two beaches, mostly one searcher; clustering would
   reduce effective n and weaken absence further.
7. **Time window.** Finds to 2017-12; arrivals to 2017-12. Items arriving later are ignored on both sides.
8. **Markov smoothing.** A 1° / 5-day chain diffuses; a direct-trajectory check (no Markov assumption) agrees:
   of ~150 groundings by undrogued drifters first seen within 1.5° of the arc, 3 were in WA (2 from 36-40°S),
   2 on south Java (from 34-38°S), 0 on Sumatra/Sri Lanka/Maldives (results/direct_trajectories.json).

## Bugs found (each is now a test in tests/test_lead41.py)
1. pandas inferred second-resolution datetimes, so `astype(int64)//1e9` produced day numbers of ~12: north-of-5°N
   data were silently collapsed (897 rows instead of ~94k). Fixed with a resolution-agnostic `days()`.
2. NE-50m land lacks the Maldives atolls and Rodrigues (MDV had 2 coastal cells): gazetteer added (A3).
3. Shrinkage hazard rate > 1 for Somalia (125 groundings / 107 step-equivalents): converted to probability (A1).
4. Drogued-only hazard unidentifiable (13 groundings): drogued sensitivity uses undrogued hazards (A4).
5. AOML ERDDAP rejects parallel requests (HTTP 408); downloads made sequential.

## Errors / remarks on shared/debris_finds.csv
- No errors found that matter here. D20 (Kosi Bay) sits on the MOZ/ZAF border; country "South Africa" is right,
  my grid assigns its cell to MOZ (A5).

## Data provenance
GDP cache (read in place, never edited); own ERDDAP downloads in data_raw/gdp6h (SHA256SUMS); Natural Earth
50 m land + 10 m minor islands; CSIRO EP167888 and Miron et al. 2019 PDFs in data_raw/prior_art.
Detection evidence helper report (per-coast sources with URLs) is condensed in results/detection_evidence.md;
URLs: Imzilen et al. 2021 https://iotc.org/sites/default/files/documents/2021/09/IOTC-2021-WGFAD02-07.pdf ;
MacMillan et al. 2022 https://hal.umontpellier.fr/hal-04164857v1 ; Maldives 2015
https://maldivesindependent.com/society/most-of-debris-from-maldives-not-from-mh370-says-malaysia-116416 ;
Augusta 2014 https://www.npr.org/sections/thetwo-way/2014/04/24/306410948/no-breakthrough-object-of-interest-isnt-from-missing-jet ;
Green Head 2023 https://www.aljazeera.com/news/2023/7/31/mystery-device-on-australian-beach-identified-as-debris-from-indian-rocket ;
Tangaroa Blue WA https://tangaroablue.org/wp-content/uploads/2025/03/2024-Beach-Clean-up-Report-V1.pdf ;
Kenya (Ryan 2020) https://pubmed.ncbi.nlm.nih.gov/32784121/ ; Sri Lanka survey
https://science.sjp.ac.lk/zoo/2018/02/06/composition-and-abundance-of-marine-debris-stranded-on-the-beaches-of-sri-lanka-results-from-the-first-island-wide-survey/ ;
Somalia https://hiiraan.com/news4/2024/Aug/197352/puntland_police_warn_of_toxic_waste_barrel_on_ilfohshe_beach.aspx ;
Trenggalek 2018 https://www.viva.co.id/berita/nasional/1018675-bukan-ufo-benda-misterius-ini-terdampar-di-trenggalek .

## New leads
1. **Weather-specific transport.** Re-run the same detection-weighted absence test on 2014-2016 eddy-resolving
   currents + windage (CMEMS GLORYS12 or BRAN2020 + ERA5/ASCAT leeway). This is where CSIRO's WA signal lives;
   our detection model and controls are drop-in.
2. **WA detection from effort data.** shared/au_beach_surveys.csv (32 ATSB-surveyed beaches, 2015-2016) plus the
   Tangaroa Blue AMDI database could turn the WA prior (0.4, 0.15-0.8) into a measured coverage fraction.
3. **More finds.** Absence of WA finds excludes 38-40°S at 1/20 only with ~31 (p=1) to ~49 (marginal) western
   finds of the same quality. The unofficial post-2018 items (36 pieces reported handed over) would be decisive
   input if graded.
4. **dFAD beachings as a detection calibrator.** Imzilen et al. 2021 supplementary per-cell beachings vs
   publicly reported dFAD finds per country = an empirical reporting rate per coast.
5. **Northern arc.** The Sumatra/Java/Sri Lanka/Maldives absence is silent for all 20-40°S starts (expected
   ≤ 0.2 finds each); it could only bite for starts north of 20°S, outside this lane.

## Amendment A6 (post-outcome, 2026-12-14): referee R1 finding 6 (and 8)
Assumptions checked / things learned:
- With zero absent-coast finds the absence-only likelihood is a function of n alone (test added). So the shipped
  "planted control passes" only showed type-I control; A6 adds a power matrix (results/amend_a6.json). Nearly
  all power comes from absent-coast finds appearing (mostly WA), not from absence. At n = 21 an all-western pattern
  excludes nothing at detection scale 1 or 3.
- Type-I rate rises with n (true bin kept 0.84-0.99 at n = 100, s = 3): drifter half A vs half B transport noise.
  At large n the 1/20 threshold is anti-conservative; a future version should add transport uncertainty
  (e.g. marginalise over bootstrap matrices) before trusting exclusions at n ≥ 50.
- Transport holdout: shipped χ² had 3 cells with expected < 5. Pooled 4-cell χ² p = 0.76; Monte Carlo 7-cell
  p = 0.19 (χ²) / 0.55 (G). Sumatra+Java 1 observed vs 0.097 predicted (Poisson P(≥1) = 0.093): possible 10×
  under-prediction of the northern rare coasts, untestable on one event.
- Detection prior: six coasts' priors rest only on 2018+ evidence (TZA, ZAF, SUM, JAV, SRL, SOM; dated table in
  results/detection_dates_A6.md). Replacing them by a vague prior changes nothing (0.27 → 0.27). Shape matters:
  WA detection = Réunion's gives 0.041 (38-40°S excluded); WA 0.9 gives 0.054. The headline is controlled by
  the WA / western-coast detection ratio. New-lead 2 (measure WA coverage) is therefore the most valuable next step.
- Referee finding 8: REPORT.md controls table now has a before/after column. Only controls 1 (n = 30) and 3a ran
  before the finds were read; the n = 21 planted/null run, 2, 3b, 4 and all A6 items ran after.
- No code bug found. likelihood.draw_p/median_p gained an optional `prior` argument (default unchanged, tested).
