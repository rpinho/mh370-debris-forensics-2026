# Lead 39: search effort and MH370 debris find dates

Frozen design: FREEZE.md (sha256 in FREEZE.sha256). Changes: FREEZE_AMENDMENTS.md (A1 and A2 before any outcome; A3 records how the rules met the real files and lists post-outcome checks). Numbers come from results/main.json, results/posthoc.json, results/control2_gdp_und.json and results/control2b_gdp_pooled.json. Figures: figures/profile_likelihood.png, effort_and_finds.png, arrival_timing_vs_latitude.png.

**Method.** A GDP undrogued 5-day, 1° seasonal Markov chain, with 20% of floating mass beaching per step in coastal cells, released along the 7th arc on 2014-03-08. Three conditional-Poisson models over (coast, 5-day step): N (find date = arrival date), C (beach stock with 180-day residence, constant effort) and B (stock × effort). Effort = awareness (low before 2015-07-29) + media spikes + trip effort. 21 finds: MOZ 7, MDG 6, ZAF 3, MUS 2, REU 1, ROD 1, TZA 1.

**Controls.**
- (i) Planted starts with real effort, n=21: B median error 2°, coverage 0.96 (pass); N biased 6.7° south. This is a self-consistency check: the finds are simulated from B with the same effort used in the fit. The null-world control of A5 is the test that matters for D.
- (ii) 89 held-out GDP drifters, frozen statistic: mean rank 0.470, fail (threshold < 0.4). Amended A2 version (conditioned on drifters arriving before their track ended): 0.245, median error 3°, band-level skill only.
- (1) B beats C by 7.97 log-likelihood, null p95 −1.2. Dates shuffled across coasts: p < 0.002. This gain comes from covariates partly derived from the finds and is not an independent test of effort (A5: with only find-independent covariates B − C = −4.8).
- (4) Effort shifted ±6 months costs 11.4 and 8.9 log-likelihood. Close to automatic: the frozen step sits on the first find's date, and the find-dated spikes and trips move with it.
- A wrong residence time (60 or 365 d vs 180 d) costs about ±3°.

**Result.** N 36.5S (33.5–39.5S); C 29.5S (27.5–33.5S); B 20.5S at the grid edge, flat from 20.5 to about 30.5S, falling steeply south of 32S. Shift B−N: point estimate +16° (the +12° quoted earlier, 90% CI +9 to +18, is the median of the cluster bootstrap over finds); time-only likelihood +8° (+4 to +13). Superseded by the Claim paragraph below: under +1% extra windage the shift is about +2° (0 to +7 depending on the awareness date), with N censored at the 39.5S edge. The absolute latitude is not validated, because control (ii) failed in its frozen form and drift speed (windage, drogue) moves every model across 20–40S.

**Claim (rewritten 2026-12-14 after referee R1, amendment A5).** Treating find dates as arrival dates puts the start further south than a model with beach residence. In the primary drift model the shift D = B − N = +16° splits into +7° from beach residence alone (C − N, no effort covariates) and +9° from the effort term. The effort part depends on covariates whose dates are set by the finds: with only find-independent covariates, B fits worse than constant effort (B − C = −4.8; frozen threshold +3) and D = +7°, all of it residence. D = +16 is above every null world without find-dependent effort (median +5 to +9; P(D ≥ 16) ≤ 0.014 in the main chain, up to 0.054 with drifter-resample chains), and the 7.97 gain is above the circular null under constant effort (95th percentile +4.7) but less clearly under the awareness-2016 circular null (95th percentile +7.4, P = 0.032). These nulls draw find dates independently, without the same-trip, same-beach clumping of the real finds (16 clusters in 21 finds), so they overstate how unusual the real bunching is, and they reuse the same chain, so they don't test drift-model error. Beach residence itself is a hand-set 180 days: C − N is +2° at 60 days and +9° at 365 days, and the residence time is not estimated from the finds. but an awareness step moved to 2016-02-01, with no media or trips, gains the same +7.96. So the fit supports "few finds were made before about early 2016", not the pre-registered effort mechanism. Under +1% windage, which fits better, D = +2° and the residence part is 0 (N and C both at the 39.5S edge).

**Limits.** Climatological currents, one windage class, sample of 21 (16 clusters), hand-set effort amplitudes, covariates partly built from the finds: trips and media spikes (A5 ablation; the earlier 'with Gibson's finds and trip effort removed, B still beats C by 5.2' kept every find-derived media spike), absences not included.

## 2026-12-14 rerun: wind repair and seed spread (amendment A4, post-outcome)

**Wind repair.** The ASCAT file behind the extra-windage variants had no wind in May 2014 and anomalous wind in April 2014 (r = 0.66/0.28 against reanalysis), the first two months after release (see A7 below: the gap runs to mid-June, so June is also a half-month). On the 1° grid, ocean coverage was 0.0 in May and 0.91 in April; every other month had 0.976. src/common.py now reads shared/ascat_wind_2014_2016_filled.nc, in which April and May 2014 come from calibrated NCEP/NCAR R1. A new test (test_wind_coverage_every_month) fails on the old file and passes on the new one. The primary model uses no wind, and its numbers are unchanged to the last digit: main.log and posthoc.json differ from results_pre_windfix_20261214/ only in the windage lines. The windage variants moved by at most 2°:

| windage variant (B, joint) | pre-fix best / LR95 / max logL | repaired best / LR95 / max logL |
|---|---|---|
| +0.25% | 28.5S / 20.5–33.5S / −141.54 | 28.5S / 20.5–34.5S / −141.53 |
| +0.5% | 32.5S / 26.5–38.5S / −140.57 | 33.5S / 27.5–39.5S / −140.51 |
| +1% | 39.5S / 31.5–39.5S / −138.68 | 37.5S / 31.5–39.5S / −139.34 |
| +1%, N | 39.5S (edge) / −153.89 | 39.5S (edge) / −155.68 |

**Seed spread.** The chain is deterministic, so a seed is a drifter-level bootstrap. Each of 100 seeds resamples GDP drifters with replacement by id, rebuilds the matrices and refits; src/seeds.py, results/seeds/, figures/seed_spread_profiles.png. "Single" is the unresampled run. Ranges are min–max over the 100 seeds, with the 5–95% range in brackets.

| effect | single | median | min–max [5–95%] | holds in |
|---|---|---|---|---|
| Primary: best N | 36.5S | 37.5S | 34.5–39.5S | N at the 39.5S edge in 4% |
| Primary: best C | 29.5S | 29.5S | 27.5–32.5S | |
| Primary: best B | 20.5S (edge) | 21.5S | 20.5–28.5S [20.5–27.5] | B at the 20.5S edge in 42% |
| Primary: D = B−N (joint, point estimate) | +16° | +15° | +8 to +18 [+10, +18] | D > 0 in 100%, D ≥ 2° in 100% |
| Primary: D, time-only | +10° | +10° | +4 to +18 [+7, +17] | D > 0 in 100% |
| Primary: southern edge of B's LR95 set | 30.5S | 30.5S | 25.5–33.5S [27.5–32.5] | "south of ~32S disfavoured" in 87% |
| Primary: max logL B − C | 7.97 | 8.24 | 7.11–9.77 | ≥ 3 in 100% |
| +1% wind: best N | 39.5S (edge) | 39.5S | 39.5S | at the edge in 100% |
| +1% wind: best B | 37.5S | 37.5S | 34.5–39.5S | |
| +1% wind: D = B−N | +2° | +2° | 0 to +5 [0, +4] | D > 0 in 65%, ≥ 2° in 57% (Metop-A wind, A7: 75%, 72%); time-only D = 0 in 100% |
| +1% wind: southern edge of B | 39.5S | 39.5S | 39.5S | "south of ~32S disfavoured" in 0% |
| +1% wind: max logL B − C | 8.13 | 8.38 | 7.75–9.37 | ≥ 3 in 100% |
| Control (ii), frozen form: mean rank (< 0.4 passes) | 0.470 | 0.466 | 0.444–0.499 | passes in 0% |
| Control (ii), A2 truncated: mean rank | 0.245 | 0.254 | 0.234–0.268 (perm p < 0.001 in all) | passes in 100% |

The original REPORT's "+12°" is the median of the cluster bootstrap over finds. The point estimate is +16°, which is the number in the "single" column.

**What survives.**
- For the primary drift model, the direction of the shift survives every drifter resample: the effort model sits north of the naive model in 100/100 seeds, by +8° to +18°. The effort term (B over C, ≥ 3 log-likelihood) also passes in 100/100 seeds, but only with the shipped covariates, which are partly dated by the finds; with find-independent covariates it fails (A5).
- The "south of ~32S disfavoured" claim does not survive cleanly. It holds in 87/100 seeds, and the edge moves between 25.5S and 33.5S. Read it as "south of about 31–34S".
- The absolute B latitude is not a point estimate. It sits at the 20.5S grid edge in 42% of seeds and ranges from 20.5S to 28.5S.
- Control (ii) gives the same verdict in every seed: the frozen form fails 100/100 and the A2 form passes 100/100.

**What does not survive.** The drift model matters more than the seed. With 1% extra windage on the repaired wind, every seed puts the naive model at the 39.5S grid edge. The shift is then only 0–5°, since N is censored at the edge and the true shift cannot be measured. The southern-exclusion claim fails in 100/100 seeds; instead, this variant disfavours starts north of about 31S. That variant fits the finds better than the primary: B max logL −139.3 vs −142.6, and C −147.5 vs −150.6. Under the joint likelihood the data therefore lean toward the faster drift, in which the southern claim reverses.

Bottom line (A4 wording, qualified by A5 below): the shift is the only effect that keeps its sign across drifter resamples in the primary chain. Any absolute latitude statement, including "south of ~32S disfavoured", depends on the drift-speed assumption and should not be quoted without it. This matches an independent group's finding that drift rankings between nearby origins flip with current grid, wind and seed.

## Referee R1 response (amendment A5, post-outcome, 2026-12-14)

A blind referee (R1) found that the effort term's fit gain comes from covariates built from the finds. The runs below answer findings 1, 2, 3, 7, 10 and the bootstrap warning in 12. Code: src/ablation.py, src/null_world.py, src/drifter_world.py. Numbers: results/ablation.json, null_world.json, drifter_world.json and the matching .log files.

**Which covariates are find-derived.** results/covariate_classification.csv labels all 64 rows. Rule: a row is find-derived if its date is set by a debris find (the find, its report, examination, confirmation or ruling-out, a hand-over, or a search launched in response to finds). Media: 29 find-derived, 20 independent (the referee's 20 dates exactly; 4 marked borderline). Trips: 9 find-derived; the only independent trip on a frozen coast is the imprecise "Gibson early trips 2015" row (borderline). The frozen awareness step is itself dated by the first find (D01).

**Ablation (finding 1).** Shipped likelihood, 21 finds, tau 180 d. "null p95" is the frozen control-1 parametric null for B − C (500 sets from C at its best bin); "pass" means B − C ≥ 3 and above that p95.

| effort covariates | B best | LR95 B | B − C (null p95) | N | C | D = B − N | C − N (residence) | B − C (effort) |
|---|---|---|---|---|---|---|---|---|
| full (shipped) | 20.5S | 20.5–30.5S | +7.97 (−1.45) pass | 36.5S | 29.5S | +16 | +7 | +9 |
| all media, no trips | 27.5S | 20.5–33.5S | +5.27 (+0.45) pass | 36.5S | 29.5S | +9 | +7 | +2 |
| trips only, no media | 21.5S | 20.5–27.5S | +0.31 (−7.93) fail | 36.5S | 29.5S | +15 | +7 | +8 |
| non-find media only, no trips | 28.5S | 20.5–32.5S | −2.97 (+1.12) fail | 36.5S | 29.5S | +8 | +7 | +1 |
| non-find media + non-find trips | 29.5S | 27.5–35.5S | −4.84 (−0.23) fail | 36.5S | 29.5S | +7 | +7 | 0 |
| same, borderline rows dropped | 28.5S | 25.5–33.5S | −2.59 (+0.91) fail | 36.5S | 29.5S | +8 | +7 | +1 |
| awareness step only (2015-07-29) | 29.5S | 25.5–35.5S | −2.21 (+1.63) fail | 36.5S | 29.5S | +7 | +7 | 0 |
| awareness step only, moved to 2016-02-01 | 21.5S | 20.5–27.5S | +7.96 (−2.71) pass | 36.5S | 29.5S | +15 | +7 | +8 |
| full covariates, step moved to 2016-02-01 | 20.5S | 20.5–29.5S | +9.39 (−1.79) pass | 36.5S | 29.5S | +16 | +7 | +9 |
| find-derived media + trips only | 22.5S | 20.5–28.5S | +8.37 (−2.29) pass | 36.5S | 29.5S | +14 | +7 | +7 |

The referee's rows reproduce with the shipped code, except "non-find media + non-find trips": −4.84 here against the referee's −5.38 (same B, LR95 and D). The referee's list of non-find trips was not given; ours keeps one imprecise 2015 row. Under +1% windage the same table gives N = C = 39.5S in every row, so C − N = 0, and D = +2 (full), 0 with only find-independent covariates, +7 with the step at 2016-02-01 (results/ablation.log).

**Decomposition (finding 2).** D = (C − N) + (B − C): the first term is beach residence with constant effort, the second is the effort term.
- Primary, single run: +16 = +7 residence + 9 effort. Over the 100 A4 drifter seeds: D median +15 (+8 to +18); residence median +8 (+5 to +11); effort median +7 (+1 to +12). Residence is at least half of D in 77/100 seeds.
- +1% windage, single run: +2 = 0 residence + 2 effort. Over the seeds: D median +2 (0 to +5); residence median 0 (0 to +3); effort median +2 (0 to +5). N is at the 39.5S edge, so both terms are censored.
- With only find-independent covariates, D = +7 in the primary chain and all of it is residence.

**Null world (finding 3).** Find sets simulated at n = 21 with the real per-coast totals (MOZ 7, MDG 6, ZAF 3, MUS 2, REU 1, ROD 1, TZA 1), 500 sets per true bin, all 20 bins; N, C, B refit as in the primary. Truths have no find-dependent effort: C (constant effort) and awareness-only steps on 2016-02-01 or 2015-01-29. B is fitted with the shipped covariates, or with "circular" covariates rebuilt from each simulated set by the recipe that built the real ones (awareness step on the first simulated find, each find-derived media row at its real lag after a simulated find, each find-derived trip at its real offset and length around a simulated find; independent rows unchanged). The recipe applied to the real finds gives B − C median +9.4 and D median +15, close to the shipped +7.97 and +16, so it is a fair stand-in.

| truth / fit | D at true 29.5S: median [5–95%], max | P(D ≥ 16) at 29.5S / pooled | B − C at 29.5S: 95th pct | P(B − C ≥ 7.97) at 29.5S / pooled |
|---|---|---|---|---|
| C / shipped | +9 [+7, +11], +13 | 0 / 0.0002 | −3.1 | 0 / 0 |
| C / circular | +6 [+2, +10], +14 | 0 / 0.0001 | +4.7 | 0.002 / 0.002 |
| awareness 2016-02-01 / shipped | +9 [+5, +11], +18 | 0.008 / 0.008 | −4.3 | 0 / 0 |
| awareness 2016-02-01 / circular | +8 [+4, +13], +19 | 0.014 / 0.013 | +7.4 | 0.032 / 0.030 |
| awareness 2015-01-29 / shipped | +8 [+6, +10], +12 | 0 / 0 | −2.6 | 0 / 0 |
| awareness 2015-01-29 / circular | +6 [+1, +9], +14 | 0 / 0 | +4.6 | 0.004 / 0.003 |

Drifter-resample chains (A4 seeds 0–4, truth C at 29.5S, 500 sets each): observed D +14 to +18 against null medians +8 to +9 (shipped fit) and +5 to +7 (circular fit); P(D ≥ observed) ≤ 0.054 (shipped) and ≤ 0.016 (circular); circular B − C 95th percentiles +3.9 to +5.5, P(B − C ≥ observed) ≤ 0.008.

What this shows. The method does produce a northward D with no effort at all: +5 to +9 (median), which is the residence term. The observed +16 sits above all six null worlds. Circularity alone (finds → covariates, finds independent of each other) gives B − C up to about +4.7 at the 95th percentile, below the observed 7.97. The real finds are therefore more bunched in time, around the dates of their own reports and trips, than independent draws from C. That can come from real bursty effort (one trip, several finds: D11–D18) or from debris arriving in clumps, which the smooth chain does not model. The test cannot tell these apart, and the same gain is reached by moving the awareness step to 2016-02-01 with nothing else.

**Held-out drifters (finding 7).** The 89 control-(ii) drifters were turned into pseudo-finds with known starts: each real arrival was delayed by beach residence and thinned by an effort (find step drawn ∝ exp(−Δt/180 d) × E), the generative model B assumes, then fitted with its own leave-one-out chain and pooled by 4° band (200 draws). Reference: the same drifters with pseudo-finds drawn from the chain's own B (chain correct by construction). With the shipped effort, D is +7 to +8 in every band on real drifters, against +0 to +10 in the chain world. The mean over bands is +7.6 on drifters and +6.2 in the chain world, so the chain's mismatch with real drifters adds about +1.4° to D on average. Most of it is in the 36–40S band (37 drifters): D = +8 on drifters, 0 in the chain world, where N is censored at 39.5S. Both N and B place real drifters north of their true band there (N 36.5S, B 28.5S for a true 38.8S mean). With awareness-only effort: +5.6 against +4.8. So the chain's northward bias moves N and B by similar amounts in the 20–36S bands and largely cancels in D; it adds up to about +8° only where the truth is at the south edge. In no band does a real-drifter world with effort-thinned finds give D near +16 (largest 95th percentile +12).

**D04 onshore date (finding 10).** Using D04's earliest known onshore date (2015-12-23) instead of its find date (2016-03-22): primary N 36.5S, C 29.5S → 28.5S, B 20.5S, D +16 unchanged (bootstrap D median +12, 90% +9 to +18, unchanged), B − C 7.97 → 6.86. With only find-independent covariates D +7 → +8, B − C −4.84 → −5.41. +1% windage: D +2 unchanged, B − C 8.13 → 6.79 (with Metop-A wind, A7: B 37.5S → 36.5S, D +3, B − C 6.84). The discovery date was used because the FREEZE says "Date = discovery date"; the onshore date changes no latitude by more than 1°.

**Bootstrap warning (finding 12).** The "invalid value encountered in matmul" warnings come from numpy 2.0.x with macOS Accelerate. Reproduced with numpy 2.0.2 in a scratch venv on the same inputs: the matmul raises divide/overflow/invalid warnings, but inputs and result are finite and agree with an explicit sum to 1e-13, with identical argmax in all 1000 resamples. Not a bug in any number. fit.bootstrap now uses an einsum and asserts finiteness; test_bootstrap_matches_brute_force added. No reported number changed (fresh-copy rerun below).

**What survives.**
- The direction of the shift in the primary chain (B north of N, 100/100 drifter seeds), and that it exceeds every null world (D = +16 against null medians +5 to +9).
- About half of D (+7 of +16; median +8 of +15 over seeds) is beach residence and needs no effort covariate.
- The effort term's fit gain does not survive without find-derived covariates (B − C −4.8, fails the frozen +3 threshold). It is above a circular null, but it equally supports a late awareness onset (2016-02-01, +7.96). Not evidence for the pre-registered mechanism.
- Under +1% windage, which fits better, D is about +2 and the residence part is 0, with N censored at the grid edge.

One sentence: in the primary drift model, modelling beach residence moves the inferred start about 7° north of the naive find-date reading, and find-derived effort covariates add another ~9° that the data cannot separate from "few finds before early 2016"; in the better-fitting +1% windage model the shift is about 2° and censored.

## Metop-A wind check (amendment A7, 2026-12-14, after release 1.0)

The All-Metop ASCAT gap runs from 3 April to 14 June 2014 (15 June partial), so June 2014 is a half-month composite (not disclosed in 1.0; the reported wind keeps it). Rerunning with Metop-A winds for April–June 2014: primary model identical; every windage-grid best bin unchanged; seed-median latitudes unchanged. Under +1% windage D stays +2 in the single run, but D > 0 in 75/100 seeds (was 65/100) and D ≥ 2 in 72/100 (was 57/100); two ablation rows move their best latitude (non-find media only 39.5 → 37.5S, D 0 → +2; D04 onshore date 37.5 → 36.5S, D +2 → +3), and four LR95 bounds move by 1°. Details in FREEZE_AMENDMENTS.md (A7) and `results_a7_metopa/`.
