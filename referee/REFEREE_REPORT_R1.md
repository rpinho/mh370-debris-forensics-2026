# Referee report R1: "MH370 debris forensics: search effort, absence and drift class"

## Verdict: REVISE

The bookkeeping is good. The FREEZE hashes verify, the top-level numbers match the result files, the post-outcome amendments are labelled, and lead 39's main results reproduced from the shipped code. Its limits and failed controls are disclosed more honestly than usual.

What fails is the evidential status of the one result the report calls "robust". The effort model's gain in fit comes from covariates built from the finds. When I removed that part, the effort model fit worse than constant effort. The headline direction (north) survives that ablation, but the statements that the effort term is "real" and "validated" do not. Leads 38 and 41 are mostly fine, apart from one overreaching sentence in lead 38 and an unverifiable comparison section.

What I did:
- Read the top-level REPORT.md, the FREEZE, amendments, REPORT and NOTES of each lead, the shared tables and data/PROVENANCE.md.
- Read the key sources in lead 39 and spot-read lead 38's model.py.
- Verified all three FREEZE.sha256 files and data/SHA256SUMS.
- Rebuilt lead 39 from the shipped data in a scratch venv. The shipped venv pins could not be installed, because Python 3.9 was the only interpreter and the pins need 3.12. I used unpinned numpy 2.0.2 and pandas 2.3.3. `src/tests.py` passed, and `analyse.py` reproduced the first 12 lines of `results/main.log` exactly.
- I did not rerun the 100-seed bootstrap or the lead 38 and lead 41 pipelines. For those I checked numbers against the shipped JSON only. I also did not read every figure, `PRIOR_ART.md`, `METHODS_RULES.md` or `RELEASE_PREP.md` in depth.

## Checks asked for

**1. Numbers in REPORT.md versus result files.** I found no mismatch. I checked these against `lead39_effort/results/main.log`, `seeds/summary.json`, `control2_gdp_und.json`, `lead38_fads/results/controls_N18.json`, `seed_spread.json` and `lead41_absence/results/analysis.json`, `controls_*.json`:
- N 36.5°S, C 29.5°S, B 20.5°S with LR95 [30.5, 20.5], and B vs C +7.97.
- D = +16 (seed range +8 to +18; positive 100/100), and 87/100 for the southern-exclusion claim.
- The 42% of seeds with B at the grid edge, the +1% windage rows, and the control (ii) ranks 0.470 and 0.245.
- Lead 38's coverage 0.746 and the 0.43–0.79 range.
- Lead 41's 0.27, 0.13, 0.056 and 0.096 ratios, the 1:4 to 1:8 range, and the χ² p = 0.14 holdout.

One imprecision: the "1:4 to 1:8" ratio corresponds to the 38–40°S bin only. The text says "far south (38–40°S)", which is correct.

**2. Pre-registration.**
- All three FREEZE.sha256 files verify, and `data/SHA256SUMS` verifies.
- The hashes only show the file is unchanged. Nothing external (a signed commit or a timestamp service) dates the freeze. The claim "frozen before the finds table existed" rests on the authors' word, and the report should say so (finding 9).
- Post-outcome changes are labelled: A2–A5 in lead 38, A3–A4 and the seed spread in lead 39, A5 in lead 41, and the wind repair.
- Lead 39 followed its own fallback rule when control (ii) failed.
- The controls table header says "all run before scoring the real finds, except where marked". Lead 38's C1 was rerun after the horizon bug was found, and lead 39's A2 control and the planted control at n = 21 ran after scoring. The "except where marked" wording is only partly honoured (finding 8).

**3. Headline robustness.** See findings 1–3. The direction (B north of N) is real within the primary chain, and it does not come from the grid edge. The size, and the claim that effort is an independently supported mechanism, are not supported.

**4. Overclaims.** See findings 2, 4, 5 and 6.

**5. Code bugs that change a reported number.** I found none in lead 39. The windage defect was fixed and disclosed. One construction issue in lead 38 is under finding 5.

**6. Privacy.** I found no private personal details. Finder names (Bègue, [name removed: a minor when found], Gibson, Kruger, Viljoen) are limited to people named in official reports or widely in the press. The CSV notes refer to others as "hotel guests" and "relatives of a local lodge owner" without names. Minor points are under finding 12.

## Findings

### 1. FATAL: the "effort term is real" claim rests on covariates built from the finds

**Where.**
- `REPORT.md:42` (controls table: "+7.97 log-likelihood; p < 0.002; −11.4 and −8.9 | effort term is real").
- `REPORT.md:11` (headline item 1).
- `REPORT.md:83` (the circularity caveat covers only the trips).
- `lead39_effort/REPORT.md` control (1) and (4).

**Evidence.**
- `shared/media_events.csv` is mostly the finds' own news reports. Examples: 2016-03-02 "Gibson's 'NO STEP' Mozambique find reported"; 2016-03-11 "Teenager's Dec-2015 Mozambique find reported"; 2016-03-23 "Rolls-Royce cowling found at Mossel Bay"; 2016-06-09 "Gibson Madagascar finds reported"; 2016-06-24 "Pemba flap find"; 2016-08-27 "Linga Linga find reported"; 2016-12-29 and 2017-01-30 (Mossel Bay and Mpame).
- `effort.py` turns each of these into a spike that starts the day after the report. Finds therefore predict the effort covariate. This is reverse causation, not exogenous effort.
- `shared/gibson_trips.csv` rows are dated by the finds. Examples: Mozambique 2016-02-20 to 03-05 (D03), Madagascar 2016-06-05 to 06-30 (D11–D18), and the Madagascar collector-network years (D28–D32). The report mentions this only for trips.
- The report's check "with those removed, the effort term still gains 5.2" (`posthoc.json`, `no_gibson_items_no_trips`) removes the trips and the Gibson-found items but keeps all media spikes.
- I rebuilt B with different covariate subsets, using the shipped code, 21 finds and tau = 180 d:

| effort covariates | B best | LR95 B | max logL B − C | D = B − N |
|---|---|---|---|---|
| full (shipped) | 20.5°S | 30.5–20.5°S | +7.97 | +16 |
| all media, no trips | 27.5°S | 33.5–20.5°S | +5.27 | +9 |
| trips only, no media | 21.5°S | 27.5–20.5°S | +0.31 | +15 |
| media limited to the non-find events I identified, no trips | 28.5°S | 32.5–20.5°S | −2.97 | +8 |
| non-find media and non-find trips | 29.5°S | 35.5–27.5°S | −5.38 | +7 |
| awareness step only (0.02 before 2015-07-29, no media, no trips) | 29.5°S | 35.5–25.5°S | **−2.21** | +7 |

- Without the find-derived covariates, B fits worse than constant effort. The frozen threshold for "the effort term improves the fit" is B − C ≥ 3, and it is not met.
- My own scripts are not shipped, so the numbers above cannot be rerun from the bundle. The code to rerun them is in `effort.py` and `covariates.py`. The non-find event list I used is `2014-03-08, 03-24, 04-28; 2015-01-29, 03-08; 2016-03-08, 07-22, 07-28, 11-02, 12-20; 2017-01-17, 03-08, 04-21, 08-16, 10-03, 10-17; 2018-01-10, 01-22, 05-29, 07-30`.
- The ±6-month control (4) is also close to automatic. The frozen step sits exactly on the date of the first find. Moving the effort series by six months in either direction puts that find, and the early trips and spikes, into the wrong effort regime.
- Moving only the awareness step to 2016-02-01, with nothing else, gives B − C = +7.96 and D = +15. That is as good a "gain" as the full hand-built effort. The data therefore prefer "nobody looked before about Feb 2016" to the hypothesised flaperon date. The fit gain is not evidence for the specific pre-registered mechanism.

**Fix.**
- Delete "effort term is real" and the p < 0.002 claim, or label them "fit improvement from covariates partly derived from the finds; not an independent test".
- Report the ablation table above with the shipped code, including B − C when find-derived media and trips are excluded.
- Add a control that simulates the effort covariates independently of the finds.
- In `REPORT.md:83`, extend the caveat from "trip table" to "trips and media spikes".

### 2. MAJOR: headline 1 calls the direction of the shift "the one robust result". The size and the better-fitting model contradict that.

**Where.** `REPORT.md:11`, `REPORT.md:12` and `lead39_effort/REPORT.md` "Bottom line".

**Evidence.**
- D = +16 is a point estimate. The B profile is flat from 20.5°S to 30.5°S, B sits at the 20.5°S grid edge, and the edge is hit in 42% of seeds.
- With no trips, D = +9 (`results/main.log`, `POSTHOC_no_trips`: B at 27.5°S). With the awareness step alone it is +7. The range +7 to +16 is therefore not supported as "+8 to +18", which covers only drifter resampling.
- Under +1% windage, which the report says fits better (−139.3 versus −142.6), D = +2 (65% of seeds positive, 57% ≥ 2°). The time-only D is 0 in 100 of 100 seeds. N is pinned at the 39.5°S edge in every seed, so D is censored.
- In the better-fitting drift model, the headline effect is therefore absent or unmeasurable. "Robust within one drift model" is true, but the chosen model fits worse. "Holds within one drift model" in the headline sentence does not tell a reader that the other model gives about zero.
- Control (ii) tests N, not B. No held-out test exists for B or for D.

**Fix.**
- State in headline item 1 that the shift is +7 to +16° in the primary chain, depends on find-derived covariates for its fit gain, and is +0 to +5° (N censored) in the model that fits better.
- Replace "the one robust result here" with "the only effect that keeps its sign across drifter resamples in the primary chain".
- Report D for no-trips, awareness-only and 1% windage next to the +16.

### 3. MAJOR: the planted-start control validates only a self-consistent world

**Where.** `REPORT.md:35` (planted start, "passes"), `lead39_effort/src/control_planted.py`.

**Evidence.**
- Planted finds are drawn from B with the same effort used in the fit, so B recovering its own start (error 2°, coverage 0.96) is expected. The prelim misspecification runs (`results/control3_planted_prelim_misspecified.json`) show 3–3.3° bias for a wrong residence time (60 or 365 d) and 0.82 coverage for a wrong awareness curve.
- There is no run in which the truth has constant effort or a different effort, and B or D is then fitted, to show whether the method creates a north shift where none exists. The parametric null covers only the log-likelihood gain, not D.

**Fix.**
- Add a null-world control: simulate from C (or from an effort series independent of the finds, with a different awareness date), fit N and B, and report the distribution of D. A claimed shift needs to exceed it.
- In the controls table, label the planted row as self-consistency.

### 4. MAJOR: the Antigravity comparison cannot be checked from the bundle and contains unhedged claims

**Where.** `REPORT.md:64–76`.

**Evidence.**
- The bundle contains none of the other analysis's numbers or code. The MAP 36.5°S, mean 35.0°S, 90% CI 29.0–40.0°S, "0.4–0.75°" shift, 4-model overlap 31.9–34.5°S, 5–7° structural spread and the Model A zero-wind interpolator behaviour are all unverifiable.
- "Two independent chains on the same drifters agree to the bin" is overstated:
  - They share the GDP file. `data/PROVENANCE.md` says the npz "was built by the independent Antigravity analysis… We did not record the exact query that built it", and the FREEZEs read it in place from that analysis's folder.
  - The other analysis's ASCAT download appears to be the one with the bad months.
  - Agreement to one 1° bin between a 5-day and a possibly different chain is described as a result, but one bin of agreement on a profile with an LR95 of 33.5–39.5°S is weak evidence.
- "Ours is the one that models the mechanism" is a claim that the mechanism is right. Finding 1 shows the mechanism's fit gain depends on find-derived covariates. Stating that the other analysis's static weights cannot represent unnoticed early arrivals is a hypothesis, not a result.
- The ASCAT-defect sentence is hedged ("likely bias… not a measured one") but sits next to "a data defect we found… that probably affects their Model A" in the agreement score. The first hedge is adequate. The second should be reworded.
- "Results read only after ours were frozen" cannot be checked, and `LANE_LOG.md:2` records that the lane located and used the other analysis's data folder before the freeze (raw files only).

**Fix.**
- Ship the other analysis's numbers as a quoted table with their source, or label the whole section "as reported to us, unverified".
- Replace "agree to the bin" with "both place the best bin at 36.5°S; both profiles are about 6° wide".
- Remove "ours is the one that models the mechanism".
- State that the GDP file is shared.

### 5. MAJOR: lead 38's dFAD statement is partly a product of how class D is built

**Where.** `REPORT.md:14` and `lead38_fads/REPORT.md` verdict. Chain definition: `lead38_fads/src/model.py:99–116`. Direct check: `results/s1_direct_summary.json`.

**Evidence.**
- Class D uses only 5-day pairs drogued at both ends (`keep = (~und[s]) & (~und[e])`). Pairs where the drogue is lost mid-step are dropped, so the chain never loses the drogue. This is survivor-conditioned.
- Real drogued-at-start drifters from the arc band do reach the western Indian Ocean. In `s1_direct_summary.json`, 37 of 59 tracked ≥ 508 d reached a WIO coast, with times from 293 d. The report notes that 36 of the 37 had lost the drogue first.
- So "P ≤ 0.001 of reaching Réunion/Mauritius in 508 days from any latitude" is a statement about a chain with a permanent drogue. A dFAD with a tail or drogue that does not fall off is such an object, but that is an assumption. The report notes that no dFAD tracks exist south of ~20°S and that the calibration was in the tropics. It then still says in the headline that the arc-latitude result holds.
- Also, "The 7th-arc band is outside the purse-seine footprint" and "no tracks are public" are claims of absence from a search the report itself says was limited ("No requests were sent").

**Fix.**
- Reword the headline: "A chain built from drogued-at-both-ends drifters, which never loses its drogue, does not reach the WIO (P ≤ 0.001 in 508 d). Real drifters that started drogued did reach it (37 of 59) after losing the drogue. Whether a dFAD loses its tail at 20–40°S is unknown."
- Move the sentence "cannot be used as a public debris analogue" to say what is shown: no public tracks, not a drift conclusion.

### 6. MAJOR: lead 41's "rules out no latitude" is a statement about low power, and its controls cannot show power

**Where.** `REPORT.md:13`, `lead41_absence/REPORT.md`, `results/controls_n21.json`.

**Evidence.**
- Planted "true bin kept in 97.0–99.8%" and "shuffled null: 0 exclusions" are type-I-error checks. Mean bins excluded in planted worlds are 0.17–0.7 for most truths and 2.4 for the 38–40°S truth. Nothing shows the test can exclude a wrong bin when the data are informative, other than the one far-south case.
- The report says the result is a null and discloses the "least informative pattern" (permutation null). That is honest. The headline text "rules out no latitude between 20°S and 40°S" can be read as "all latitudes remain equally likely". The numbers say 38–40°S carries 0.13–0.27 relative likelihood (1:4 to 1:8).
- The detection prior is hand-set and shared across coasts (MDG/MOZ 0.4, WA 0.4, SUM 0.1). Several entries are justified by sources dated 2023–2026 (`results/detection_evidence.md`), which post-date the loss by years and refer to later objects. The sweep shows insensitivity for scale s ≤ 1, which helps, but the prior's shape is not explored.
- Transport holdout: Sumatra + Java observed 1 against 0.097 predicted (10×), and several cells have expected counts < 5, so the χ² p = 0.14 is not reliable. "Passes" is a stretch. The same rare-coast cell is the one that matters for the absence argument.
- The shipped `y2014_2017|marginal` run puts the best bin at 30–32°S and the 38–40°S ratio at 0.61. The headline table lists it as "none excluded", which is true, but it shows how weakly the absence constrains anything.

**Fix.**
- Add a sentence in the headline: "the absence is nearly uninformative; it carries at most 1:4–1:8 against 38–40°S, under a hand-set detection prior."
- Add a power control (planted worlds with high-signal data) or drop the word "passes" for the planted control.
- Report holdout χ² with pooled cells, or state that it is unreliable at these counts.

### 7. MAJOR: the control-(ii) failure points in the direction of the headline and the effort model is not tested against it

**Where.** `lead39_effort/FREEZE_AMENDMENTS.md` A2; `results/control2b_gdp_pooled.log`; `REPORT.md:39–40`.

**Evidence.**
- A2 states that the model places real held-out drifters "4–8° too far north" and that this is attributed to drifter death (selection for short travel times). The truncated variant that passes was added after the frozen version failed, and the pooled control still shows band errors of 6–9° in the 20–24°S, 32–36°S and 36–40°S bands (`control2b_gdp_pooled.log`: est 29.5 for true 21.5; 37.5 for 33.5).
- The report labels this "band-level skill only", which is fair. But it also states that the chain is biased north on held-out drifters while the headline effect is a northward shift from the same chain. The report does not discuss how a chain with a northward bias interacts with the north shift. The within-chain comparison B − N may cancel it, but that is not shown.

**Fix.**
- Add one paragraph to the lead 39 REPORT on how the northward bias in control (ii) and the northward shift in the headline relate, or an experiment (apply the control-(ii) bias correction and recompute D).

### 8. MINOR: the "run before scoring" wording does not match what was done

**Where.** `REPORT.md:32` heading, and the controls table.

**Evidence.**
- Lead 38 reran C1/C2 after the A2 horizon fix and the A5 seeds, which were post-outcome.
- Lead 39's n = 21 planted control, the A2 truncated control (ii) and control 2b were run after the finds were read.
- The table does mark the A2 row, but not the planted control at n = 21 or the lead 38 reruns.

**Fix.** Add a "run before/after scoring" column.

### 9. MINOR: the FREEZE hashes verify but do not date the freeze

**Where.** `*/FREEZE.sha256`, `lead*/FREEZE_AMENDMENTS.md` "Release note".

**Evidence.**
- Lead 38 and lead 41 FREEZE.md files are shipped byte-identical, but they name a data path (`agy_swarm_1213/...`) that does not exist in the release. This is explained in the release note and is acceptable.
- Nothing ties the hashes to a time. No tag, signed commit or third-party timestamp is shipped.

**Fix.** Say in the REPORT that the freeze dates are self-reported, or publish the hash values in an external timestamped record (a release tag or the Zenodo record) before claiming pre-registration.

### 10. MINOR: lead 39 uses the find date, but D04 has an earlier on-beach date

**Where.** `shared/debris_finds.csv` D04 (`earliest_known_onshore_date` 2015-12-23); `lead39_effort/src/finds.py` uses `find_date`; lead 38 uses the onshore date (A1).

**Evidence.** The shared README tells analysts to use the onshore column "for arrival-time work". Lead 39's N model is exactly an arrival-time model. The inconsistency shifts one find by three months.

**Fix.** Run lead 39 with the onshore date, report the change, or state in the lead 39 REPORT why the discovery date was used.

### 11. MINOR: "corrupt" ASCAT April 2014

**Where.** `REPORT.md:19`, `lead39_effort/FREEZE_AMENDMENTS.md` A4, `shared/ascat_fill_report.json`.

**Evidence.** April 2014 has 86% valid cells and correlations of r = 0.66 (u) and 0.28 (v) with NCEP R1, against 0.90–0.99 in other months. That shows the month is anomalous. It does not show the cause. A partial-month composite or a retrieval change in the near-real-time product would produce the same numbers. The replacement threshold (r < 0.8) is a reasonable rule, but "corrupt" is an inference. The calibrated NCEP replacement carries its own RMS error (about 1 m/s).

**Fix.** Say "anomalous (r = 0.66/0.28 against reanalysis)" and keep the repair. The effect on reported numbers is small (at most 2°) and disclosed.

### 12. MINOR: small items

- `shared/debris_finds.csv` D27 notes "relatives of a local lodge owner" and D22 gives "a South African tour operator living/working locally" next to a named finder. Both are public, but together they identify more than needed. Consider trimming the D27 phrase.
- `lead39_effort/results/main.log` shows RuntimeWarnings ("invalid value encountered in matmul") in `fit.bootstrap` on my run. The results matched, so it does not change a number, but the warning should be traced (`fit.py:35`).
- `data/PROVENANCE.md`: the GDP file's build query was not recorded, so the raw input is not reproducible from public sources. The sha256 matches the other analysis's record. Say so in the top-level REPORT, which currently says "NOAA Global Drifter Program… 1.1 million fixes".
- `requirements.txt` pins Python 3.12-only versions (numpy 2.5.5, pandas 3.1.2). I could not install them on the Python 3.9 available here and used unpinned versions; the lead 39 results still reproduced.
- Lead 39's NOTES file lists the Madagascar "two beaches" point; the top-level REPORT says "six Madagascar finds come from two beaches". Fine, but the effect on the 16-cluster bootstrap deserves a line (D11/D12/D15 share a date, as do D13/D14).

## What is solid

- Numbers in REPORT.md match the shipped result files.
- Lead 39 reproduces from the shipped data. The windage defect was found, disclosed and fixed with a test, and the primary model is unchanged.
- The failed controls are reported as failures: lead 38's coverage (0.746 against 0.80) and lead 39's frozen control (ii) (0.470 against 0.4).
- The closing claim that no absolute latitude is supported is justified by lead 38's spread (23 to 37°S) and by lead 39's windage reversal.
- Lead 41's own text is careful ("this is a null result for exclusion").

## Required before release

1. Rewrite headline item 1 and the controls-table row (findings 1 and 2).
2. Add the covariate ablation and the null-world control (findings 1 and 3).
3. Fix or hedge the Antigravity section (finding 4).
4. Reword the dFAD and lead 41 headlines (findings 5 and 6).
5. Make the remaining edits (findings 7–12).
