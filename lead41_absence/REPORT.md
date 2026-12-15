# Lead 41 report: what does the absence of MH370 debris on eastern/northern coasts rule out?

2026-12-13. Pre-registered in FREEZE.md (sha256 in FREEZE.sha256, frozen before the finds table existed);
amendments A1-A4 pre-outcome, A5 post-outcome (interpretation only, no headline change), A6 post-outcome
(2026-12-14, referee R1 response: power, pooled holdout, prior variants; adds analyses, changes no frozen rule).
The freeze time is self-reported: the hash shows FREEZE.md is unchanged, not when it was written.

## Answer

**One line (revised after referee R1):** the absence is nearly uninformative. Under the hand-set detection prior it
carries at most 1:4 against 38-40°S (1:8 with p_detect = 1) and excludes no 2° bin between 20°S and 40°S. At the
real n = 21, a set of finds that lies entirely on western coasts cannot exclude any bin whatever the true start;
the test could only have excluded a wrong bin if finds had turned up on an absent coast (chance of excluding
38-40°S when the truth is 20-26°S: 4-9%). The 1:4 itself depends on WA detection being about 0.4 of Réunion's:
with WA detection equal to Réunion's, 38-40°S drops to 1:24 and is excluded at the 1/20 threshold.

Original statement (kept): with a climatological, drifter-based transport model, the absence of finds on WA, west
Sumatra, south Java, Sri Lanka, the Maldives and Somalia rules out no 2° start bin between 20°S and 40°S at the
pre-set 1/20 threshold, with or without the detection model. The strongest signal is against the southernmost bin:
38-40°S has likelihood 0.27 of the best bin (24-26°S) with detection marginalised, and 0.13 with p_detect = 1.
This is a null result for exclusion, and "no bin excluded" does not mean "all bins equally likely".

## What the numbers are

Finds used: the 21 items graded likely or better with find dates up to 2017-12: Mozambique 7 (incl. Kosi Bay
on the border), Madagascar 6, South Africa 3, Mauritius/Rodrigues 3, Réunion 1, Tanzania 1. None on an
absent coast.

Arrival fractions (undrogued GDP chain, released 2014-03-08, beached by 2017-12-31; figures/arrival_fractions.png):
- Western find coasts: 38-53% of particles for every bin, rising slowly northward.
- WA: 3.7% (38-40°S), 1.6% (34-36°S), 0.9% (30-32°S), 0.3% (20-26°S). The only absent coast with a strong
  latitude gradient. About 40% of WA arrivals happen before Dec 2014.
- Sumatra, Java, Sri Lanka, Maldives: 0.04-0.35% for every bin: their silence is expected whatever the start.
- Somalia: 4.5-7.4%, nearly flat in latitude.

Expected number of absent-coast finds, given 21 western finds (detection prior medians; p=1 in brackets):
WA 1.9 [2.1] for 38-40°S, 0.4 [0.4] for 30-32°S, 0.15 [0.12] for 24-26°S; Sumatra, Java, Sri Lanka and the
Maldives each ≤ 0.2 for every bin; Somalia ~0.1 [2.0-3.0], flat.

Likelihood relative to the best bin (results/analysis.json, figures/likelihood_ratio_by_bin.png):

| variant | 38-40 | 36-38 | 34-36 | 30-32 | 24-26 | excluded at 1/20 |
|---|---|---|---|---|---|---|
| no detection model (p=1) | 0.13 | 0.25 | 0.42 | 0.53 | 1 | none |
| detection prior medians | 0.20 | 0.36 | 0.58 | 0.78 | 1 | none |
| **detection marginalised (headline)** | **0.27** | 0.42 | 0.61 | 0.79 | 1 | **none** |
| full multinomial (western split too), p=1 | 0.056 | | | | 1 | none |
| + secondary coasts (Kenya, Seychelles, Chagos, Cocos/Christmas, India, Oman/Yemen), p=1 | 0.096 | | | | 1 | none |
| land-fraction beaching hazard, marginal | 0.34 | | | | 1 | none |
| 2014-2017 drifters only, marginal | best 30-32°S, min 0.61 | | | | | none |
| all 33 non-ruled-out items, marginal | 0.17 | | | | 1 | none |

- Drifter bootstrap (50): no bin excluded in any resample with detection; with p=1, 38-40°S is excluded in 12%.
- Detection sweep (absent-coast detection × s): nothing excluded for s = 0.01-1. Only at s = 3 (WA detection
  ≈ Réunion's, Maldives = 1) do prior medians exclude 38-40°S; the marginal still does not.
- How many finds would make the absence decisive: excluding 38-40°S at 1/20 needs about 31 western finds of
  this quality with p=1, about 49 with the detection prior; 36-38°S needs 45 / 72.
- Drogued-drifter transport is rejected as a debris analogue: it predicts 40-400 times more WA than western
  arrivals by 2017, contradicted by 21:0 at every bin (its formal "exclusion" of 9 bins is meaningless).
- Direct-trajectory check (no Markov assumption): of ~150 groundings by undrogued drifters first seen within
  1.5° of the arc, 3 were in WA (2 from 36-40°S), 2 on south Java, none on Sumatra/Sri Lanka/Maldives.

## Controls

| # | control | run before or after reading the finds | result |
|---|---|---|---|
| 1 | planted start, n = 30 (type-I check) | before (A2-A4 era, 2026-12-13T19:05Z) | true bin kept in 96.2-99.6% |
| 1 | planted start, n = 21, and shuffled-transport null | after (n = 21 is the observed count; same code, seeds fixed) | true bin kept 97.0-99.8%; shuffled null 0 exclusions in 20,000 datasets |
| 2 | detection sweep (absent-coast scale 0.01-3) | after (needs the finds) | no exclusion for scale ≤ 1 |
| 3a | transport holdout, odd-year drifter groundings | before | shipped χ² p = 0.14 (unreliable: 3 cells expected < 5); A6 pooled p = 0.76 |
| 3b | western split inside predictive interval at the best bin | after | inside on all 6 find coasts |
| 4 | randomised-coast permutation null | after | real data least informative pattern (p = 1.0) |
| A6 | power matrix (n = 21-100, scale 1 and 3) | after (2026-12-14, post-outcome) | see "Referee R1 response" |
| A6 | pooled / Monte Carlo holdout | after | pooled χ² p = 0.76; Monte Carlo p = 0.19 (χ²), 0.55 (G) |
| A6 | prior variants (pre-2018 evidence only, shape) | after | see "Referee R1 response" |

Details:
1. Planted start (matrix built on one half of the drifters, inference on the other, detection drawn from the
   prior, 1000 sims per bin, seeded): true bin kept in 97.0-99.8% of sims at n = 21 (96.2-99.6% at n = 30);
   mean bins excluded 2.4 when the truth is 38-40°S, 0.2-0.7 otherwise. Shuffled-transport null: 0 exclusions
   in 20,000 simulated datasets. These are type-I checks (the test does not exclude the truth); power is in A6.
2. Detection sweep: above. The "no exclusion" conclusion holds for every global detection scale tried up to 1.
   The prior's shape matters more than its scale (A6).
3. Positive controls: (a) transport holdout on real drifter groundings, WA 11 observed vs 10.3 predicted,
   western coasts 48 vs 52.9 (shipped χ² p = 0.14 is not reliable at these counts; see A6); (b) at the best bin
   the western split is inside the 95% predictive interval on all six find coasts (e.g. Madagascar 6 obs vs 8.8
   predicted [2, 16]; Mozambique 7 vs 4.8 [0, 11]).
4. Randomised-coast null (1000 permutations of the per-coast counts): permuted data exclude 6.5 bins on average;
   the real data exclude 0 (p = 1.0). The real "all finds on high-arrival coasts" pattern is the least
   informative one possible, which is what the model expects for any start in 20-40°S.

## Referee R1 response (amendment A6, post-outcome, 2026-12-14)

All numbers from results/amend_a6.json (src/amend_a6.py; seeds fixed; reproduced by a fresh-copy run_all.sh).

**Power (finding 6, first point).** Planted worlds, truth from drifter half A, inference on half B, detection
drawn from the frozen prior with absent-coast detection × s in both generation and inference (a correctly
specified, best-case world), 2000 sims per true bin. P(bin excluded at 1/20 | true bin):

| n, s | mean wrong bins excluded (over truths) | wrong bins excluded if truth 38-40°S | P(exclude 38-40°S \| truth 24-26 / 22-24 / 20-22°S) | P(exclude 22-24 / 20-22°S \| truth 38-40°S) | true bin kept | all-western pattern excludes |
|---|---|---|---|---|---|---|
| 21, 1 | 0.65 | 2.31 | 0.04 / 0.07 / 0.09 | 0.53 / 0.55 | 0.976-0.998 | nothing |
| 31, 1 | 0.96 | 3.19 | 0.11 / 0.16 / 0.19 | 0.67 / 0.71 | 0.970-0.994 | nothing |
| 49, 1 | 1.40 | 3.81 | 0.24 / 0.28 / 0.35 | 0.76 / 0.80 | 0.952-0.993 | nothing |
| 100, 1 | 2.35 | 5.03 | 0.61 / 0.61 / 0.70 | 0.91 / 0.94 | 0.908-0.986 | 38-40 |
| 21, 3 | 1.33 | 4.07 | 0.21 / 0.28 / 0.33 | 0.80 / 0.83 | 0.956-0.994 | nothing |
| 31, 3 | 1.93 | 4.99 | 0.61 / 0.57 / 0.63 | 0.89 / 0.92 | 0.933-0.991 | 38-40 |
| 49, 3 | 2.65 | 5.93 | 0.71 / 0.69 / 0.75 | 0.96 / 0.97 | 0.900-0.993 | 38-40, 36-38 |
| 100, 3 | 3.86 | 7.08 | 0.91 / 0.91 / 0.94 | 0.99 / 0.99 | 0.842-0.988 | 38-40, 36-38, 34-36 |

Full 10 × 10 matrices are in the JSON (`power.n*_s*.p_excluded`, rows = truth). What this shows:
- The test can exclude wrong bins when the data are informative, but almost all of that power comes from finds on
  an absent coast (mostly WA), i.e. from presence, not absence. With zero absent-coast finds the likelihood depends
  only on n (tests/test_lead41.py), so the outcome is the same for every truth: at n = 21 it excludes nothing at
  s = 1 or s = 3; at s = 1 it first excludes 38-40°S somewhere between n = 49 and n = 100.
- At the real n = 21 and s = 1: if the truth were in the far south, finds on WA would likely have appeared
  (P(no absent-coast find) = 0.14 for 38-40°S vs 0.47-0.59 for 20-32°S), and then northern bins would be excluded
  with probability ~0.5. If the truth is in the north, the test has 4-9% power to exclude 38-40°S and almost none
  to exclude anything else. It cannot separate bins within 20-36°S at all.
- The true bin is kept less often as n and s grow (down to 0.84 at n = 100, s = 3): the half-A vs half-B
  transport difference starts to matter, so at large n the 1/20 threshold is somewhat anti-conservative.

**Transport holdout (finding 6, third point).** The shipped 7-cell χ² had three cells with expected < 5
(Sumatra+Java 0.10, Sri Lanka+Maldives+India 0.11, islands 2.2). Pooling them into the rest-of-ocean cell
(4 cells, all expected ≥ 10.3): χ² = 1.17, dof 3, p = 0.76. Monte Carlo goodness of fit on the original 7 cells
(200,000 multinomial draws): p = 0.19 for χ², p = 0.55 for G. Neither rejects the transport model. But the
Sumatra+Java cell is a real miss in relative terms: 1 grounding observed vs 0.097 predicted (10×); the chance of
≥ 1 at that rate is 0.093 (Poisson). For all four northern rare coasts together, 1 vs 0.21 (p = 0.19). One event
cannot say whether the model under-predicts the northern coasts by 10×, but it might. If it does, the northern
absence (already uninformative) would carry somewhat more weight; the WA cell (11 vs 10.3), which drives the
result, is well predicted. "Passes" is replaced by "not rejected; the northern rare cell is under-predicted on
one event".

**Detection prior (finding 6, second point).** results/detection_dates_A6.md dates each piece of evidence. Six
coasts rest only on 2018+ evidence: Tanzania, South Africa, Sumatra, Java, Sri Lanka, Somalia. WA (Augusta
2014), the Maldives (Aug 2015), Réunion (2015), Mauritius (2016), Madagascar and Mozambique (2016-17 searches)
have 2014-2017 evidence. Headline (marginal) ratio for 38-40 / 36-38 / 34-36°S, and bins excluded at 1/20:

| prior variant | 38-40 | 36-38 | 34-36 | excluded (marginal) | excluded (medians) |
|---|---|---|---|---|---|
| frozen | 0.27 | 0.42 | 0.61 | none | none |
| pre-2018 evidence only (the six coasts → vague 0.2 [0.02-1]) | 0.27 | 0.41 | 0.59 | none | none |
| WA high (0.8 [0.5-1]) | 0.086 | 0.20 | 0.39 | none | 38-40 |
| WA = 1 (as Réunion) | 0.041 | 0.12 | 0.30 | 38-40 | 38-40 |
| WA low (0.15 [0.05-0.4]) | 0.55 | 0.68 | 0.82 | none | none |
| Somalia high (0.3 [0.1-0.8]) | 0.26 | 0.40 | 0.57 | none | none |
| WA high + Somalia high | 0.090 | 0.20 | 0.38 | none | 38-40 |
| northern absent coasts high (0.8) | 0.29 | 0.44 | 0.64 | none | none |
| western find coasts low (MDG, MOZ, TZA, ZAF 0.15) | 0.14 | 0.25 | 0.45 | none | 38-40 |
| most informative (WA = 1, western find coasts low) | 0.006 | 0.031 | 0.13 | 38-40, 36-38 | 38-40, 36-38 |
| pre-2018 only + WA = 1 | 0.042 | 0.12 | 0.30 | 38-40 | 38-40 |

WA detection as a point value (others frozen), marginal ratio for 38-40°S: 0.47 (WA 0.2), 0.24 (0.4), 0.13
(0.6), 0.071 (0.8), 0.054 (0.9), 0.041 (1.0). So: restricting to pre-2018 evidence changes nothing (the coasts it
touches carry little arrival, or flat-in-latitude arrival). Somalia high changes nothing. What matters is the
ratio of WA detection to western find-coast detection. The headline "no exclusion" needs WA detection below about
0.9 of Réunion's with the western coasts as frozen; if WA was searched as well as Réunion, or the western coasts
were searched much less than the prior says, 38-40°S (and in the extreme case 36-38°S) is excluded. The prior's
WA value (0.4, 0.15-0.8) is a judgement; lead idea 2 in NOTES.md (measure WA coverage) is the way to settle it.

## How this relates to CSIRO (Griffin et al. 2016)

CSIRO argued qualitatively that the absence of WA finds disfavours 33-35°S, 36-37°S and 39-42°S, assuming
detection on WA is "presumably high", and attributed the latitude dependence to the March-2014 eddy field.
This lead adds a formal count model, an explicit detection prior, five more coasts and controls. It finds that,
**without that 2014-specific flow, and with WA detection at the frozen 0.4 of Réunion's, the WA absence carries
at most a 1:4 to 1:8 likelihood ratio against the far south (38-40°S)**, and the northern coasts carry essentially none. So CSIRO's WA conclusions depend on the
weather-specific transport and on WA detection close to Réunion's; a climatological drifter model can confirm
neither. This does not refute CSIRO. It bounds how much of their argument the absence alone can carry.

## What the test could and could not see

- Could: latitude dependence of climatological arrival on 18 coast regions, with sampling uncertainty
  (bootstrap), transport not rejected on real drifter groundings, and detection uncertainty marginalised.
- Could not (A6 power): at n = 21, tell apart any two bins from an all-western find set; with that pattern the
  outcome is the same whatever the truth, and the 1:4 against 38-40°S is set by the WA detection prior.
- Could not: the 2014 eddy field, flaperon-like windage, item clustering (6 Madagascar finds come from 2
  beaches), finds reported to authorities but never published, or starts north of 20°S. The 7th arc was fitted
  to two published corner points (~0.5° lon uncertainty; src/arc.py), not to Inmarsat ephemerides.

Files: FREEZE.md, FREEZE_AMENDMENTS.md, PRIOR_ART.md, NOTES.md (assumptions, bugs, new leads),
results/{analysis,controls_n21,controls_n30,direct_trajectories,arrivals_meta,amend_a6}.json,
results/detection_evidence.md, results/detection_dates_A6.md, figures/*.png, src/, tests/, run_all.sh.
