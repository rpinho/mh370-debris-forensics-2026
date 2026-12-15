# Lead 38: drifting FADs as an MH370 debris analogue, and what GDP drift chains say about start latitude

Status 2026-12-14. Frozen design `FREEZE.md` (sha256 unchanged); amendments A1–A5 in `FREEZE_AMENDMENTS.md` (A2–A5 post-outcome). Rerun: `./run_all.sh` (~25 min, one process). Main numbers: `results/seed_spread.json`, `results/s1_timetable.json`, `results/s2_latitude.json`; figure `figures/seed_spread.png`.

**Verdict.** Inconclusive for start latitude under the frozen rule, in every class and in all 10 drifter resamples. Control C1 fails at N=18: class U coverage is 0.746 against the 0.80 pass, and 0.43–0.79 across resamples. No class's R beats its own mixture-null p95 in the base run. What is stable is a class effect: the best-fit latitude is set by the assumed windage, not by the data's power to discriminate. A chain built only from 5-day pairs drogued at both ends (so it never loses its drogue) does not reach the western Indian Ocean (WIO) on the debris timetable from any arc latitude. Real drifters that started drogued near the arc did reach it (37 of 59 tracked ≥508 d, from 293 d), but 36 of those 37 lost the drogue first. So the class-D result is about objects that keep their tail; whether dFADs keep theirs at 20–40°S is unknown, and it says nothing about the crash latitude. Our search found no public dFAD tracks; that is a statement about our search (no access requests were sent), not proof none exist.

## 1. Data actually found
- **dFAD tracks: none public.** IOTC buoy positions are confidential (Res. 12/02, 19/02, 24/02). The IRD-Ob7/ORTHONGEL and AZTI/OPAGAC sets (15k–97k Indian Ocean trajectories, 2008–2018) are available on request or under agreement only. Zenodo, Dryad and SEANOE gave simulation code, one restricted record and aggregate numbers, no tracks. No requests were sent (lane rule).
- **Coverage south of 15°S:** Indian Ocean dFADs live mostly between ~20°N and ~20°S. The 7th-arc band (20–40°S, 84–105°E) is outside the purse-seine footprint; no arrival-time tables south of 20°S exist in the open literature read.
- **What can be used:** a published calibration. Indian Ocean dFADs move like drogued GDP drifters (speed slope 1.00–1.03, r 0.78–0.85; Imzilen 2019), and 1–3% windage adds no skill (Imzilen 2023). So "dFAD class" = class D. This holds in the tropics only.
- **Drift data:** GDP Indian Ocean 2005–2024, 1.1M daily fixes (389k drogued and 690k undrogued 5-day pairs). ASCAT 2014–16 monthly wind, gap-filled (A3). Natural Earth 50 m land. 7th arc from public values (2659–2663 nmi; an independent fit gives ~2662).
- **Target finds:** strict set 18 finds (confirmed / almost certain / highly likely, west of 70°E), 508–1056 d after 8 Mar 2014. Sensitivity set 34 finds, up to 1621 d.

## 2. Frozen design (short)
- 1° Markov chains, 5-day step. Classes D, U, U+1%, U+2% (extra windage from the ASCAT calendar-month climatology), plus D/U mixtures. 21 start points on the arc, 20–40°S.
- S1: P(first reach Réunion/Mauritius ≤508 d) and P(first reach Mozambique/Tanzania ≤730 d). S1-direct: real drifters crossing the arc band.
- S2: composite log-likelihood of the finds. Window statistic = first arrival in the 180 d before each find; cumulative = arrival by the find date. Support = max − 2; R = max − min.
- Claim rule: C1 must pass for class U at the real N (median |error| ≤3° and coverage ≥0.80) **and** R > the C2 null p95. Pre-declared debris class: U.

## 3. Controls (N=18, base run)
| Control | Result | Pass? |
|---|---|---|
| C1 U→U | median \|err\| 2.0°, coverage 0.746 | fails |
| C1 at N=10/20/30 | coverage 0.85 / 0.72 / 0.63 | coverage falls as N grows (model-error floor) |
| C1 D→D | median \|err\| 7.5°, coverage 0.05; half-B D reaches the WIO coast from ≤0.4% of starts | cannot recover |
| C3 cross-class | median \|err\| 10° (U gen, D inf) / 8° (D gen, U inf) | wrong class gives large bias |
| C2 null p95 | U 64.0, D 66.1 | real U R = 20.4 is below it |
| C4 | 11 unit tests | pass |

## 4. Results with resampling spread (A5)
Ten drifter-id bootstrap resamples; each rebuilds all matrices and reruns S1, S2 and C1/C2 at N=18. Seeds: median [min, max].

| Class | Best lat °S (window), base / seeds | Support | R vs own null p95 (seeds) | Best lat °S (cumulative), base / seeds | C1 coverage (seeds) | R > p95 | Latitude claim |
|---|---|---|---|---|---|---|---|
| D | 20 / 20 [20,20] | 20 | 76.7 [53,93] vs 78.2 [33,105] | 20 / 20 | 0.08 [0.05,0.47] | 4/10 | 0/10 |
| U | 31 / 31 [30,32] | 28–34 | 22.6 [17,31] vs 64.8 [51,73] | 23 / 23 [23,25] | 0.64 [0.43,0.79] | 0/10 | 0/10 |
| U+1% | 37 / 37 [37,37] | 35–38 | 67.5 [61,81] vs 75.7 [65,80] | 29 / 31 [29,32] | 0.68 [0.61,0.77] | 2/10 | 0/10 |
| U+2% | 37 / 37 [37,37] | 36–37 | 77.9 [70,92] vs 85.8 [79,94] | 33 / 33 [33,34] | 0.54 [0.46,0.62] | 2/10 | 0/10 |

The latitude gate (C1 for class U at N=18) passed in 0 of 11 runs.

S1 timetable, base [seed median; min–max]:
- **D:** P ≤0.001 at every start, so not on the timetable. Mozambique/Tanzania ≤0.004.
- **U:** Réunion/Mauritius peaks at 25°S, 0.072 [0.068; 0.046–0.079]. P ≥5% at 21–28°S. Mozambique/Tanzania max 0.52.
- **U+1%:** peak at 31°S, 0.090 [0.086; 0.063–0.094]. P ≥5% at 26–36°S. Mozambique/Tanzania max 0.56.
- **U+2%:** peak at 33°S, 0.111 [0.104; 0.077–0.125]. P ≥5% at 28–38°S. Mozambique/Tanzania max 0.57.

S1-direct: 36 of 37 drogued arc crossings that reached a WIO coast had lost the drogue first.

**Fragility, plainly.**
- Point estimates barely move between seeds (U 30–32°S; U+1% and U+2% at 37°S in 10/10).
- The verdict's inputs are fragile: U's C1 coverage 0.43–0.79; null p95 ranges by ~20–70 logL units; U+1%/U+2% beat their nulls in 2 of 10 seeds; U's Réunion ≤508 d probability drops below 5% everywhere in at least one seed.
- The class/statistic choice moves the answer by 14° (23 to 37°S); seeds move it by about 2°.
- Current-grid and wind-product dependence was not testable here (one of each).
- D's 20°S "best" is a probability-floor artifact (0 finds at the floor at 20°S vs 4–7 south of 32°S), not information.

Sensitivity set (34 finds, descriptive only; no null at N=34): U window 34°S (31–36), cumulative 23°S; U+1%/U+2% 37°S; D 20°S.

## 5. Meaning
The method cannot pick a latitude at N=18. It shows that the answer is set by windage and by the choice of statistic. Undrogued drift points to the low 20s (cumulative) or ~31°S (window); extra windage moves both south (U+2%: 33°S cumulative, 37°S window). This reproduces the split between Miron et al. 2019 (~25°S) and CSIRO (~35°S) inside one framework.

## 6. Wind fix (A3), old → new
Only U+1%/U+2% read the wind; D, U and all controls are identical. No verdict and no best latitude changed.
- The climatology moved only in April (rms Δu 1.59 / Δv 1.40 m/s) and May (0.63 / 0.38 m/s).
- U+1% R 61.64 → 61.14; U+2% R 70.89 → 68.94.
- U+1% top Réunion ≤508 d probability 0.0909 → 0.0903 (still at 31°S); U+2% 0.1139 → 0.1109 (still at 33°S).
- U+2%'s ≥5% Réunion band lost 27°S, which sat on the threshold.
- Pre-fix S2 numbers come from `results_pre_windfix_20261214/run_all.log` (that folder's `s2_latitude.json` predates the A2 fix).

## 7. Limits
- No real dFAD tracks are public, so class D is a literature proxy calibrated only in the tropics.
- One current source, 1° grid, 5-day time-homogeneous chain, 2014–16 wind climatology.
- Beaching and discovery are not modelled. D11/D15 and D16/D18 share place and date, so they double-weight two events.
- The seed spread covers drifter sampling only, not grid, current, wind or per-item windage.
- C1 measures recovery by a chain of its own kind, so the real uncertainty is larger.
- C1 coverage falls as N grows, so the model's own error, not the number of finds, limits resolution.

## 8. New leads
- **L38a:** per-item windage (flaperon, flap, panels, cabin parts) in this framework, to test which items carry the latitude signal.
- **L38b:** the mixture null piles up at 26–30°S; any GDP-Markov estimate near 25–29°S has to beat that attractor.
- **L38c:** south of 33°S, planted starts come back 2.5–4° too far north; the chain cannot separate 34°S from 40°S on arrival times alone.
- **L38d:** a real "partly drogued raft" class from IOTC / IRD-Ob7 dFAD tracks with tail-loss data (access by request only; not done, lane rule).
- **L38e:** window and cumulative statistics differ by ~8° in class U in every seed, so beach-residence time is a knob as strong as windage (lead 39's territory).
- **L38f:** a chain with memory or a finer grid is needed, not more finds.

## Referee R1 response (2026-12-14)
Finding 5 (class D is survivor-conditioned): agreed. The verdict now says the D chain never loses its drogue, reports the direct-trajectory counts (37 of 59 drogued starters reached a WIO coast, 36 of them after drogue loss), and states that the dFAD conclusion is about tail retention, not latitude. No number changed.

## Metop-A wind check (amendment A7, 2026-12-14, after release 1.0)

The All-Metop ASCAT gap runs from 3 April to 14 June 2014 (15 June partial), so June 2014 is a half-month composite (not disclosed in 1.0; the reported wind keeps it). Rerunning U+1% and U+2% with Metop-A winds for April–June 2014 changes no best latitude and no verdict; R moves by at most 1.3 log-likelihood. Details in FREEZE_AMENDMENTS.md (A7) and `results_a7_metopa/`.
