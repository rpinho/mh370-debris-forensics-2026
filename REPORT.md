# What the MH370 debris finds can and cannot say about the start latitude: three blind tests

Lane report, 2026-12-14. Three independent analyses (leads 38, 39 and 41), each with its own pre-registered FREEZE.md, controls, and post-outcome changes listed as amendments. Four blind referee rounds are in `referee/`, each with our response: rounds 1 (REVISE, one FATAL finding) and 2 (ACCEPT_WITH_EDITS) for version 1.0, rounds 3 (REVISE, minor) and 4 (ACCEPT_WITH_EDITS) for the 1.1 correction. Per-lead detail is in `lead38_fads/REPORT.md`, `lead39_effort/REPORT.md` and `lead41_absence/REPORT.md`. The shared debris table and how it was built are in `shared/README.md`.

This is unrefereed candidate work by AI agents, not a search recommendation. Nothing here names a location for the aircraft.

## The short answer

The ~20 debris finds graded "likely" or better cannot pin the start latitude on the 7th arc with the drift models used here. What survives the controls and the resampling is narrower:

1. **Reading find dates as arrival dates biases the latitude south; how much is partly unresolved (lead 39).** If you treat each find date as the date the item washed up, the best-fit start comes out far south (36.5°S). Letting beached debris wait to be found, with constant search effort, moves the best fit north: +7° at the assumed residence time of 180 days (+5 to +11 across 100 drifter-resample seeds), but +2° at 60 days and +9° at 365 days. The residence time is set by hand, not estimated from the finds, and the naive model is its zero limit, so the direction is close to built in; the size is not measured. Adding search effort that changes over time moves it a further ~9° (total +16°). But that effort series is built largely from the finds' own news reports and from beach trips dated by the finds. With only find-independent effort covariates, effort fits *worse* than constant effort, and the shift falls back to the +7° from residence. The data can't separate "effort came in bursts" from "few finds were made before early 2016". In null worlds where effort doesn't depend on the finds, a shift as large as +16° appears in at most 1.4% of simulations in the main chain (up to 5.4% with drifter-resampled chains), so the real find dates are more bunched than independently drawn dates. Those null dates have none of the same-trip, same-beach clumping of the real finds, so this overstates the case. In the 1% windage model, which fits better (a comparison made with the find-derived covariates), the shift is 0 to +7° depending on the awareness date, and the naive model is censored at the 39.5°S grid edge.
2. **Absolute latitude depends on the drift-speed assumption more than on the data (leads 38, 39).** Adding 1% wind drag (windage) moves every model south, by 3° (lead 39's naive model, which then sits at the 39.5°S grid edge) to 17° (lead 39's effort model). In lead 38 the best latitude ranges from 23°S to 37°S across drift classes and statistics, while resampling moves it about 2°. In lead 39, "starts south of ~32°S are disfavoured" holds in 87 of 100 seeds under the primary model, and in 0 of 100 under 1% extra windage, which fits the finds better and instead disfavours starts north of ~31°S.
3. **The lack of finds elsewhere rules out no latitude between 20°S and 40°S (lead 41).** No debris was confirmed on Western Australia, Sumatra, Java, Sri Lanka, the Maldives or Somalia. With a climatological drifter model and an explicit chance that each coast would detect and report debris, no 2° start bin is excluded at the pre-set 1/20 likelihood ratio. Western Australia is the only absent coast whose expected arrivals depend on latitude. Its silence carries 1:4 against the far south (38–40°S) under the frozen hand-set detection prior, or 1:8 if every coast reports everything; other detection priors in the shipped variants range from about 1:3.4 to 1:24, and one extreme combination gives 1:160. That ratio rests on Western Australia's detection being set at about 0.4 of Réunion's; at Réunion's level, 38–40°S would be excluded (1:24). A power check shows that at 21 finds, a find set lying entirely on western coasts can't exclude any bin whatever the true start, so the absence alone is nearly uninformative. The transport model may under-predict arrivals on the northern absent coasts: in a drifter holdout, Sumatra and Java had 1 grounding against 0.097 predicted.
4. **No public tuna-raft (dFAD) tracks could be used (lead 38).** We found no publicly downloadable dFAD buoy tracks: IOTC positions are confidential, and the IRD/Ob7 and AZTI sets are available on request only (we sent no requests). The published tropical calibration says dFADs drift like drogued GDP drifters. A chain built from drifters that kept their drogue throughout (it never loses the drogue) does not reach the western Indian Ocean on the debris timetable from any arc latitude (P ≤ 0.001 of reaching Réunion/Mauritius in 508 days). Real drifters that started drogued near the arc did reach it (37 of 59 tracked at least 508 days), but 36 of those 37 had lost the drogue first. So this says whether a raft keeps its tail; it says nothing about the crash latitude, and whether dFADs lose their tails at 20–40°S is unknown.

## Data

- **Debris finds** (`shared/debris_finds.csv`): 47 rows, each sourced. D01–D32 are the Malaysian official list (2018 Safety Investigation Report items 1–27; Ministry of Transport summary of 30 Dec 2018 for items 28–32). X01–X15 are ruled-out or unofficial items, kept and flagged. The build script checks that items 1–27 reproduce the report's own grade counts (3 confirmed, 7 almost certain, 8 highly likely, 2 likely, 7 not identifiable). Each lead's FREEZE defines its own subset: lead 38 uses 18 finds (confirmed to highly likely, west of 70°E); leads 39 and 41 use 21 (likely or better).
- **Effort covariates** (`shared/gibson_trips.csv`, `shared/media_events.csv`): dates of organised beach searches and of MH370 news spikes, from public reporting.
- **Drift:** NOAA Global Drifter Program, 1.1 million daily fixes of 3,463 drifters in the Indian Ocean, 2005–2024, with the drogue-lost flag. This file was built by the independent Antigravity analysis from NOAA ERDDAP and shared as raw data; its exact build query was not recorded, so it is shipped as is with its sha256 (`data/PROVENANCE.md`). Undrogued drifters stand in for debris; drogued ones for rafts and as a sensitivity case. Lead 41 adds its own GDP download north of 5°N.
- **Wind** (windage variants only): ASCAT monthly 10 m wind 2014–2016. The file had no valid cells for May 2014, and its April 2014 cells disagree with reanalysis (correlation 0.66 for the east wind, 0.28 for the north wind, against 0.90–0.99 in every other 2014 month). April disagrees because it is a 2-day composite (see the correction below). Both months were replaced with NCEP/NCAR Reanalysis 1 winds calibrated to ASCAT (`shared/src/fill_ascat.py`, amendment A3 in lead 38, A4 in lead 39). The primary models use no wind and are unchanged to the last digit; the windage variants moved by at most 2°. **Correction (version 1.1):** the underlying gap in the All-Metop daily data runs from 3 April to 14 June 2014 (15 June partial), so April is a 2-day composite (1 April and a partial 2 April), May is empty and June is a composite of 15–30 June. Version 1.0 did not disclose June, and the reported wind still uses that half-month June. The Metop-A-only product is complete for those months, so a fill from the same instrument on one satellite existed, and on data quality it is the better fill. Rerunning every windage variant with Metop-A for April–June 2014, wherever it has data (amendment A7): the primary models, every windage-grid best bin and the seed-median latitudes are unchanged. Under +1% windage, the share of seeds with D > 0 rises from 65% to 75% and with D ≥ 2° from 57% to 72%; two ablation rows move their best latitude (non-find media only 39.5 → 37.5°S, D 0 → +2; D04 onshore date 37.5 → 36.5°S, D +2 → +3); four LR95 bounds move by 1°. The full list is in each lead's FREEZE_AMENDMENTS.md (A7). We keep the NCEP fill as the reported wind for continuity with version 1.0, not because it is better; the +1% windage seed shares and those ablation rows depend on the fill. `results_a7_metopa/` in leads 38 and 39 has the rerun.
- **7th arc:** each lead derived it independently from public values (ATSB 2017; Ashton et al. 2015): lead 38 from the published arc distance (2659–2663 nmi), lead 39 as a small circle around the satellite sub-point through the CSIRO point 35.6°S 92.8°E, lead 41 from two published corner points (~0.5° longitude uncertainty).

## Methods in one paragraph each

**Lead 38.** 1° Markov chains with a 5-day step, built from drifter pairs of one class: drogued (D, the dFAD analogue), undrogued (U), and U plus 1% or 2% extra windage. 21 start points from 20°S to 40°S. Statistics: the probability of first reaching Réunion/Mauritius within 508 days and Mozambique/Tanzania within 730 days, and a composite log-likelihood of the find dates. A latitude is claimed only if the planted-start control passes for class U at the real number of finds and the likelihood range beats a mixture null.

**Lead 39.** The same kind of chain (undrogued, four seasonal matrices, 20% of floating mass beaching per step in coastal cells), released on 8 Mar 2014. Three Poisson models of finds per coast and 5-day step: N (find date = arrival date), C (debris accumulates on the beach and stays ~180 days, constant search effort) and B (beach stock × time-varying effort). Effort is low before the flaperon find, then follows media spikes and beach trips. After the referee, every effort covariate was labelled find-derived (dated by a find, its report or a search launched because of it) or independent (`lead39_effort/results/covariate_classification.csv`: 29 of 49 media rows and 9 trips are find-derived), and the fit was rerun on subsets. Latitude profiles, a paired bootstrap of the B−N shift, 100 drifter-resample seeds, and null worlds with find-independent effort.

**Lead 41.** An undrogued chain run to the end of 2017, with beaching on 18 coast regions estimated from drifters that ended near land. Given the number of western finds, the probability that none landed on an absent coast is (W/(W+A))^n, where W and A are detection-weighted arrivals on find coasts and absent coasts. This removes the unknown number of floating items. Detection probability per coast is a prior built from the reporting history of other foreign flotsam (rocket parts, drifters, earlier MH370 suspects), and the headline averages over that prior.

## Controls

The FREEZE files are hashed (`FREEZE.sha256`), which shows they haven't changed since hashing. Nothing external dates them, so "frozen before the finds were read" rests on our own logs (`LANE_LOG.md`, each lead's STATUS.md). The "when" column says whether each control was run before or after the real finds were scored.

| Lead | Control | When | Result | Verdict |
|---|---|---|---|---|
| 38 | Planted start, class U, N = 10/20/30 | before | coverage 0.85 / 0.72 / 0.63 | coverage falls with N |
| 38 | Planted start, class U, at the real N = 18 | after (rerun after a bug fix) | median error 2.0°, coverage 0.746 (0.43–0.79 over 10 seeds); pass needs ≥ 0.80 | **fails** |
| 38 | Drogued class recovers its own start | before | coverage 0.05 | cannot (chain construction; see headline item 4) |
| 39 | Planted start with the real effort (self-consistency: same model generates and fits) | n = 30 before; n = 21 after | B median error 2°, coverage 0.96; N biased 6.7° south | passes, but only shows self-consistency |
| 39 | 89 held-out GDP drifters, frozen statistic | before | mean rank 0.470 (pass < 0.4), fails in 100 of 100 seeds | **fails** |
| 39 | Same, amendment A2 (drifters that arrived before their track ended) | after | mean rank 0.245, passes in 100 of 100 seeds | band-level skill only |
| 39 | Effort vs constant effort, full covariates | after | B−C +7.97 | fit gain depends on find-derived covariates |
| 39 | Same, find-independent covariates only | after (referee) | B−C −4.84 (awareness step only: −2.21) | **effort term not supported** |
| 39 | Null worlds, effort independent of the finds, 500 sets per bin | after (referee) | D median +5 to +9, 95th percentile +9 to +13; P(D ≥ 16) ≤ 0.014 | observed shift exceeds the null |
| 39 | Held-out drifters as pseudo-finds with residence and effort | after (referee) | chain bias adds ~+1.4° to D on average; no band gives D near +16 | bias doesn't explain the shift |
| 41 | Planted start, n = 30 | before | true bin kept in 96.2–99.6% | passes (type-I check only) |
| 41 | Planted start and shuffled-transport null, n = 21 | after | true bin kept 97.0–99.8%; 0 exclusions in 20,000 null sets | passes (type-I check only) |
| 41 | Power: can an all-western find set exclude a wrong bin? | after (referee) | at n = 21, no; it can't exclude any bin whatever the true start | **no power from absence alone** |
| 41 | Transport holdout on real drifter groundings | before | WA 11 vs 10.3 predicted; pooled χ² p = 0.76; Sumatra+Java 1 vs 0.097 | not rejected |

Two of the frozen latitude controls fail (lead 38's coverage and lead 39's held-out drifter rank). That is why no absolute latitude is claimed.

## Results side by side

| Model | Best start | Range given | Holds across resamples? |
|---|---|---|---|
| Lead 39 N (find date = arrival) | 36.5°S | LR95 33.5–39.5°S | 34.5–39.5°S over 100 seeds |
| Lead 39 C (beach residence, constant effort) | 29.5°S | 27.5–33.5°S | 27.5–32.5°S |
| Lead 39 B (residence × effort), primary | 20.5°S (grid edge) | 20.5–30.5°S | edge in 42% of seeds; southern edge 25.5–33.5°S |
| Lead 39 B, find-independent effort covariates only | 29.5°S | 27.5–35.5°S | fits worse than C (−4.84) |
| Lead 39 B with 1% extra windage | 37.5°S | 31.5–39.5°S | 34.5–39.5°S; fits better than the primary |
| Lead 38 U, window statistic | 31°S | 28–34°S | 30–32°S; verdict inconclusive in 10 of 10 |
| Lead 38 U, cumulative statistic | 23°S | n/a | 23–25°S |
| Lead 38 U+2% | 37°S (window), 33°S (cumulative) | 36–37°S | 37°S in 10 of 10 |
| Lead 41 absence only | 24–26°S | nothing excluded at 1/20; 38–40°S at 0.27 | no bin excluded in 50 of 50 bootstraps |

Read the spread in this table as the result: depending on reasonable choices of drift class, windage, beach residence and statistic, the same finds favour anywhere from about 21°S to 37°S, with some models pinned at the 39.5°S grid edge. (Lead 38's drogued class, best at 20°S, is left out: it is a floor artifact of a chain that never reaches the finds.)

## Comparison with the independent Antigravity analysis

Antigravity (another AI-agent harness) ran a separate blind analysis, `mh370_drift_bayesian`, on the same GDP drifter file, plus SODA currents and the same ASCAT winds. We read its results only after ours were computed. Its numbers and code are **not in this bundle**: the figures below are as reported in that analysis's own result files on 2026-12-13, and a reader cannot check them from here. It uses three drift models (a Lagrangian particle model with leeway, an empirical GDP Markov model and a gyre-streamline model), 10 finds, and a lognormal delay between beaching and discovery.

- **Where the numbers agree.**
  - Its empirical undrogued GDP Markov model has its best bin at 36.5°S (mean 35.0°S, 90% interval 29.0–40.0°S). Our lead 39 naive model N, also an undrogued GDP chain with find dates close to arrival dates, has its best bin at 36.5°S (LR95 33.5–39.5°S). Both profiles are several degrees wide, and both chains were built from the same drifter file, so this is a consistency check rather than independent confirmation.
  - Both analyses conclude that debris drift alone can't pin the latitude: to no better than ~8–12° (theirs), or anywhere in ~21–37°S depending on model choices (ours).
  - Both find that windage and model choice move the answer by several degrees.
- **Where they differ.**
  - **Search effort.** Its non-uniform detection test uses fixed per-coast weights and moves the posterior mean north by 0.4–0.75°. Our lead 39 lets effort change over time and lets beached debris wait to be found, and moves the best fit north by more (see the headline for how much of that survives). Our hypothesis for the gap is that fixed coast weights can't represent debris that arrived in 2014 and early 2015 going unnoticed. We have not tested that against their code.
  - **Their reported 4-model overlap at 31.9–34.5°S.** Our models don't share an overlap that narrow.
  - **The ASCAT months.** Their particle model (Model A) reads the same ASCAT file, and its interpolator sets missing cells to zero wind. If so, Model A particles feel no wind in May 2014, and only a 2-day April field and a 15-day June field in those months. Their empirical Markov model doesn't use wind. We have not rerun their code, so this is a possible bias to check, not a measured one.

## Prior work, and where we disagree with it

Added 2026-12-14 after the release (version 1.1), from a prior-art check. Version 1.0 did not cite them.

- **The discovery-delay bias is not new.** Durgadoo et al. (*J. Operational Oceanography*, online 2019, vol. 14, 2021, pp. 1–12, doi:10.1080/1755876X.2019.1602102) allowed a 30-day margin (also 10 and 50 days) between arrival and discovery, and speculated that long delays between beaching and discovery would put inferred starts spuriously far "back around the gyre". Iannello (2017, blog post "Important Questions About 'Most Likely' MH370 Crash Site", mh370.radiantphysics.com) made the same point in a post critical of CSIRO's analysis: "the arrival must always precede the discovery". What lead 39 adds is a quantitative version: an explicit beach stock with residence time and time-varying effort, and the size of the shift (+2° to +9° from residence, depending on its assumed length).
- **The claim this bears on.** CSIRO's drift reports (Griffin, Oke and Jones 2016; Griffin and Oke 2017, published by the ATSB) interpreted the timing of the finds against modelled arrival times, together with the lack of finds in Western Australia, and concluded that a start near 35°S fits best. Lead 39 says that reading find dates as arrival dates pushes the fit south (we have not checked how CSIRO allowed for the lag between arrival and discovery); lead 41 says the Western Australian silence alone is weak evidence under any detection rate below Réunion's. Neither result says CSIRO's latitude is wrong; they say these two arguments carry less weight than they were given. (The ATSB-hosted copies refused automated download, so we cite the reports' conclusion rather than a page.)
- **Our main result disagrees with published answers.** "The finds can't pin the latitude" is in direct tension with Miron et al. (2019, *Chaos* 29, 041105; arXiv:1903.06165), who use the same method family as leads 38 and 39 (a Markov chain built from GDP drifters) and put the crash site "near 25°S" on the arc, with Godfrey (2021, "MH370 Debris Drift Analysis (Updated)", https://www.mh370search.com/2021/01/21/mh370-debris-drift-analysis/, and the paper (PDF) linked there; a self-published analysis, not peer-reviewed), 34.13°S ± 1.06°, and with Durgadoo et al., whose most-probable region near the arc is 30–35°S, 80–95°E (a region, not a point). Each used one ocean or drifter model. Durgadoo et al. varied Stokes drift (0–150%) and the arrival-to-discovery margin (10–50 days). In our models, reasonable variations of drift class, windage, beach residence and statistic move the best fit across 21–37°S. We have not rerun their models, so we can't say which of their choices drives each answer.

## What this could not see

- The drift models use average currents (climatology), not the real 2014–2016 circulation. The March-2014 eddy field that CSIRO highlights is missing.
- There is one wind product and one current source. An independent finding is that drift rankings between start points ~120 km apart flip with the current grid (0.4° vs 0.1°), the wind product and the random seed. We varied only the seed (drifter resampling) and the windage, not the grid or the current product.
- Each item has its own windage (a flaperon is not a cabin panel), but each model gets a single windage value.
- The search-effort amplitudes are set by hand from public reporting, and most effort covariates (media spikes and trips) are dated by the finds themselves. With those removed, the effort term does not improve the fit.
- 18–21 finds in about 16 place-and-date clusters. The six Madagascar finds come from two beaches.
- The arc is approximated three ways from published values, not computed from Inmarsat ephemerides.

## Credit

Debris data: the Malaysian ICAO Annex 13 Safety Investigation Team (2018 report), the Malaysian Ministry of Transport, and the Australian Transport Safety Bureau. Many of the items were found by members of the public and by organised searches; Blaine Gibson's searches are credited by name in the official reports. Drift data: NOAA AOML Global Drifter Program. Winds: NOAA CoastWatch ASCAT (All-Metop and Metop-A) and NOAA PSL NCEP/NCAR Reanalysis 1. Prior work this builds on, by name: Griffin, Oke and Jones (CSIRO, 2016–2017); Miron et al. 2019; Trinanes et al. 2016; Nesterov 2018; Durgadoo et al. 2021; Iannello 2017; Godfrey 2021; Imzilen et al. 2019–2023 and Maufroy et al. 2015 for dFAD drift. Each lead's PRIOR_ART.md lists what it read and the limits of its search.

## Files

- `REPORT.md`: this report.
- `shared/`: debris table, effort covariates, wind fill and their build scripts.
- `lead38_fads/`, `lead39_effort/`, `lead41_absence/`: FREEZE.md and its sha256, FREEZE_AMENDMENTS.md, PRIOR_ART.md, NOTES.md, REPORT.md, src/, results/, figures/ and run_all.sh for each lead.
- `LANE_LOG.md`: lane log.
- `data/`: the GDP drifter file and the gap-filled ASCAT wind file, with `PROVENANCE.md`. `SOURCES.md` lists the third-party documents used but not redistributed. `METHODS_RULES.md` gives the working rules every lead followed.
