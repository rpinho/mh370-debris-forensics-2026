# Lead 38 (dFADs as an MH370 debris drift analogue): prior art and data availability

Written 2026-12-13, before FREEZE.md. Search done with web search, Zenodo/Dryad/SEANOE APIs, GitHub search, and
full-text reads of the open papers saved in `data_raw/papers/`. Several primary sources (ATSB PDFs, Springer/OAPEN,
Cambridge) refused automated download (HTTP 403 / bot challenge / connection reset), so some items below are cited from
abstracts, press releases or secondary transcriptions and are marked as such. "I did not find" is not evidence of absence.

## 1. Is dFAD buoy track data public? (the Step-1 question)

| Source | What exists | Public without sign-in? |
|---|---|---|
| IOTC (Res. 19/02, 24/02; e-DFAD register) | Daily positions of active buoys per purse-seine vessel are a mandatory report to the IOTC Secretariat; covered by the IOTC confidentiality policy (Res. 12/02). The e-DFAD register redacts owner/flag/vessel even for other CPCs. | **No.** Access is via CPC focal points / confidentiality rules. Not requested (lane rule). |
| French fleet / ORTHONGEL + IRD Ob7 (used in Maufroy et al. 2015 PLoS ONE; Imzilen et al. 2019, 2021, 2023) | ~15,000 FADs 2008-2014 (Imzilen 2019); ~40,000 IO trajectories 2008-2017 (Imzilen 2021); 79,927 IO trajectories / 45,513 buoys 2010-2018 (Imzilen 2023) | **No.** Maufroy 2015 data statement: "available upon request" from ORTHONGEL and IRD. Imzilen 2023: "available through a collaborative agreement". Only the simulation **code** is on Zenodo (10.5281/zenodo.7799307). |
| Spanish fleet (AZTI / ANABAC / OPAGAC) | Used in IOTC working papers (e.g. IOTC-2022-WGFAD03-INF01: 97,353 IO trajectories, 43,047 buoys, 2012-2018) | **No public release found.** |
| Zenodo search ("fish aggregating device trajectories", "dFAD buoy", "drifting FAD Indian Ocean", "FAD beaching", "echosounder buoy tuna") | Pacific simulation outputs (Escalle et al. 2024, zenodo 10976656), a restricted SEARCULAR BIOFAD Lagrangian record (23536228, access "restricted", no files), IOTC resolutions | No observed IO dFAD tracks. |
| Dryad | "The global footprint of drifting Fish Aggregating Devices" (doi:10.5061/dryad.dr7sqvb7t, 2025): literature/RFMO-aggregated numbers, not tracks | Public, but not tracks. |
| SEANOE | Only the DBCP GDAC drifting-buoy portal; no dFAD dataset found | No. |

**Conclusion:** no public dFAD trajectory data for the Indian Ocean 2014-2016 was found, and certainly none south of ~15°S.
Coverage note from the papers themselves: IO dFADs live mostly between ~20°N and ~20°S; Imzilen 2019 notes FADs "mostly
occurring in the North" of the Indian South Subtropical Gyre province, whereas GDP drifters span it. The 7th-arc band
(20-40°S, 84-105°E) is outside the purse-seine footprint. So the task pivots as the brief allows.

## 2. What the dFAD literature says that we *can* use: the empirical drift class

- **Imzilen et al. 2019, Prog. Oceanogr. 171:108-127** (open author copy, read in full): FAD-drifter pairs within 1/6° and
  0.5-2.5 days in the **Indian Ocean**: speed regression slope 1.01 (n=10,015, r=0.85) to 1.03 (n=25,967, r=0.78); u slope
  1.00-1.01, v slope 1.02-1.08. Atlantic FADs are 10-21% slower (deeper ~80 m tails). IO tails reach 50-60 m. The drifters
  compared were **drogued** GDP drifters (15 m holey sock). Pairs are tropical (north of the ISSG).
- **Imzilen et al. 2023 (Archimer 00832/94395; simulation paper)**: adding 1% or 3% windage to current-driven simulations
  did **not** improve dFAD trajectory skill in the IO; consistent with "dFADs drift like drogued drifters", and drogued
  drifters being little affected by windage (Putman et al. 2020).
- **Imzilen et al. 2021, Biol. Conserv. 254:108939** (bioRxiv author copy read): 7,187 IO beaching events 2008-2017;
  hotspots Somalia, Kenya, Tanzania, Seychelles, Maldives; also Mozambique Channel, eastern and northern Madagascar;
  sporadic in Indonesia and South Africa. The Northeast Madagascar Current drives dFADs to Mozambique and Tanzania all year;
  dFADs deployed south of 8°S are a high beaching-risk group. No arrival-time vs start-latitude tables south of 20°S.
- **Maufroy et al. 2015, PLoS ONE 10:e0128023**: spatio-temporal dFAD patterns, IO and Atlantic; data on request.
- **Empirical class mapping used here:** IO dFAD ≈ drogued GDP drifter (slope ≈ 1.00-1.03, windage ≈ 0). Undrogued GDP
  drifters are the standard proxy for surface debris (Trinanes et al. 2016; Miron et al. 2019). The mapping is only
  established in the tropics; applying it in the westerly-wind band 30-40°S is an assumption (tested only indirectly).

## 3. MH370 drift prior art (exact angle check)

- **Griffin, Oke, Jones (CSIRO) 2016, 2017** "The search for MH370 and ocean surface drift" Parts I-III (ATSB-hosted): ocean
  model + measured windage of a real flaperon replica and other items; finds favour ~35°S on the arc; time-of-arrival
  argument for the Réunion flaperon (July 2015). Not re-read here (ATSB server blocked automated fetch).
- **ATSB 2017 "The Operational Search for MH370"** (final report): summary of drift work and the 7th arc; blocked for
  automated download.
- **Trinanes et al. 2016 (NOAA/AOML)**: 368 undrogued GDP drifters in a box around the search area; pathways consistent
  with finds in Mozambique, South Africa, Mauritius, Tanzania; supported the official search area (AOML summary page).
- **Miron, Beron-Vera, Olascoaga, Koltai 2019, Chaos 29:041105** ("Markov-chain-inspired search for MH370"): Markov
  transition matrices from **undrogued** GDP drifters, three seasonal models, using debris beaching locations and times;
  crash site near **25°S**. Closest methodological prior art to step (b) of this lead.
- **Nesterov 2018 (Ocean Science 14:387)**: debris drift model; reverse-drift discussion.
- **Durgadoo et al. 2021, Pattiaratchi & Wijeratne, Jansen et al., Godfrey**: other drift studies named in the lane brief;
  not re-read in this session.
- **FAD-as-MH370-analogue:** I did not find any paper or report using dFAD tracks, beachings or the FAD-drifter calibration
  for MH370. The specific angle (dFAD-class objects from the 7th arc vs the debris timetable, with planted-start recovery
  and a drift-class sensitivity ladder D -> U -> U+extra windage) appears new; Miron et al. 2019 covers the undrogued-only
  Markov version.

## 4. 7th-arc coordinates (derived here, from public values)

`src/arc7.py`, output `results/arc7_points.json`. Inputs:
- Satellite Inmarsat-3F1 ECEF at 00:10 and 00:20 UTC from Ashton et al. 2015 (J. Navigation 68:1-22, Table 3), as
  transcribed in github.com/kr-pr/mh370_sat_tools (`data_raw/papers/ashton2015_table3_ecef_krpr.txt`), interpolated to
  00:19:29 -> sub-satellite point 0.535°N, 64.464°E.
- BTO at 00:19:29: raw 23000 µs in the Inmarsat SU log released May 2014 (transcription github.com/cfinch/MH370_data,
  `data_raw/papers/inmarsat_log_p41_cfinch.txt`), minus the log-on-request offset 4600 µs -> 18400 µs; BTO bias -495679 µs;
  Perth GES 31.8023°S 115.8892°E. The offset and bias values are as used by ATSB (2014) and Ashton et al. (2015); I could
  not re-download those PDFs in this session, so they are from the standard published values, cross-checked below.
- Cross-check: my arc points sit 2659-2663 nmi (spherical great-circle) from the sub-satellite point; the independent
  fit in arXiv:1811.09315 Table 3 gives R ≈ 2662 nmi at 00:19:29 (2664.5 minus its +2.5 nmi deviation). Agreement ~0.1%.
- Points (sea level): 20°S 104.48°E; 24°S 102.44°E; 28°S 99.77°E; 32°S 96.24°E; 36°S 91.39°E; 40°S 84.07°E.
  Aircraft-altitude (10 km) choice moves the arc by a few km; irrelevant at the 1° drift grid.


**Note added 2026-12-14 (release 1.1):** after release 1.0 a prior-art check read Durgadoo et al. in full text (OceanRep PDF) and Iannello 2017. Both made the discovery-delay point before us, in words; see the top-level REPORT.md, "Prior work, and where we disagree with it". The entries above are as written before that check.
