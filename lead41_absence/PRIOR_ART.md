# Lead 41 prior art: absence of MH370 debris on eastern / northern Indian Ocean coasts

Written 2026-12-13, before the FREEZE and before reading shared/debris_finds.csv.

## What exists

**Griffin, Oke & Jones (CSIRO, EP167888, 8 Dec 2016), "The search for MH370 and ocean surface drift"**
(read in full from the ATSB-hosted PDF via a web.archive.org copy; `data_raw/prior_art/mh370_ocean_driftv29.pdf`).
- Model: BRAN reanalysis surface currents + measured windage of replica flaperons and other items; forward
  trajectories from the 7th arc (42-26°S in the main analysis, 48 bands of 1/3° latitude), monthly probability of
  being in three destination areas: African shores, La Réunion, and the WA coast.
- Use of absence: qualitative. "The observer density is low compared to most shores in the west Indian Ocean but
  awareness ... and likelihood of reporting ... is presumably high." Absence of WA finds argues against the bands
  33-35°S, 36-37°S and 39-42°S; it is consistent with sites north of 32°S and bands near 35-36°S and 37-39°S.
  South of 39°S: "debris from those regions would more likely have turned up on Australian coastlines".
- Key physics claim: the March-2014 eddy field set the initial direction of drift; westward bands near 35°S and
  30°S carried items away from WA. This is a weather-specific (2014) effect.
- No explicit detection probability, no count model, no calibration of the number of items, only the WA coast
  among the "absent" coasts. Absence of finds in Africa before Dec 2015 (a timing argument) and the 2014 surface
  search are used as separate lines of evidence.
- Part III (Jun 2017) and Part IV (Oct 2017) are follow-ups on satellite imagery and surface search; I could not
  download them (ATSB server hangs; HTTP/2 errors) and rely on search snippets: their conclusions still favour
  ~35°S. Not read in full.

**Miron, Beron-Vera, Olascoaga & Koltai (2019), Chaos 29, 041105, "Markov-chain-inspired search for MH370"**
(read in full, arXiv:1903.06165).
- Undrogued GDP drifters, 0.25° boxes, T = 5 d, three seasonal (non-autonomous) matrices. Beaching = land
  fraction of coastal "sticky" boxes. Only the 8 debris-find boxes are targets; all other coasts are a single
  cemetery state. Bayesian inversion with find site + find time: ML at ~31°S, bimodal (36°S and 25°S groups);
  they favour ~25°S.
- They do not use absence on any coast and do not model detection probability.

**Durgadoo et al. (GEOMAR; J. Operational Oceanography, 2019/2021)** and the 2016 GEOMAR report: backward
trajectories from the flaperon with Stokes drift; earlier GEOMAR backtracking put origins equatorward of 30°S.
Nesterov (2018, Ocean Science 14:387) critiques GEOMAR for omitting wind; I could not download Nesterov in full
(two truncated downloads) so I have not checked whether it uses coastal absence. Trinanes et al. (2016, NOAA/AOML)
used GDP drifters to show westward travel times consistent with the finds (abstract only).
Pattiaratchi & Wijeratne (UWA, 2016) screened 25 arc locations (secondary sources only).

**ATSB 2014 drift statements**: an early model suggested a Sumatra landfall by July 2014, later attributed to a
model error; CSIRO's later runs found an Indonesian landfall "highly unlikely" (news reports).

**Detection / flotsam-reporting literature (non-MH370)**: Imzilen et al. 2021 (Biol. Conserv. 254:108939;
38,845 Indian Ocean dFAD buoys 2008-2017, 7,187 beachings; hotspots S Somalia, Kenya, Tanzania, Seychelles,
Maldives; about half of beachings end on land near fishing villages, i.e. physically recovered but not publicly
reported); MacMillan et al. 2022 (Seychelles, 3,842 beaching events 2008-2020); Ryan 2020 (Kenya foreign bottles,
mostly Indonesian); Ryan et al. 2021 (South Africa bottles); Tangaroa Blue / AMDI (WA); Lavers et al. 2019
(Cocos); Sri Lankan island-wide beach surveys. Details per coast are in `results/detection_evidence.md`.

## What lead 41 adds

1. A formal count model: conditional on the number of confirmed western finds n, the probability that none
   landed on the absent coasts is (W/(W+A))^n, with W and A the detection-weighted arrival fractions. No free
   number-of-items parameter; the same model predicts the split of the western finds (checked as a control).
2. An explicit, evidence-based detection prior per coast (relative to Réunion = 1), with time dependence
   (low awareness on western coasts before the July 2015 flaperon find; WA aware from March 2014),
   marginalised over its uncertainty, and a sweep showing which conclusions need high detection.
3. More coasts: WA, west Sumatra, south Java/Lesser Sunda, Sri Lanka, Maldives, Somalia (primary), plus Kenya,
   Seychelles, Chagos, Cocos/Christmas, India, Oman/Yemen (secondary).
4. A purely empirical transport model (GDP undrogued drifters; beaching hazard from GDP drifters the DAC
   classifies as "ran aground"), independent of CSIRO's BRAN model; the cost is that a climatological
   transition matrix cannot represent the March-2014 eddy field that CSIRO identified as decisive.
5. Controls CSIRO did not report: planted-start recovery, randomised-coast null, detection sweep, and a
   transport-model holdout check against real drifter groundings.

## Search limits

- English-language web search plus some French/Indonesian (by the detection-evidence helper). No Somali,
  Sinhala, Tamil, Malagasy, Portuguese or Arabic sources.
- CSIRO Parts II-IV and Nesterov 2018 not read in full (download failures). Durgadoo et al. read from abstracts
  and press only. "I did not find" a formal absence-of-finds detection model in the MH370 literature; that is not
  evidence that none exists (e.g. in the Independent Group's blog literature, which I did not search).


**Note added 2026-12-14 (release 1.1):** after release 1.0 a prior-art check read Durgadoo et al. in full text (OceanRep PDF) and Iannello 2017. Both made the discovery-delay point before us, in words; see the top-level REPORT.md, "Prior work, and where we disagree with it". The entries above are as written before that check.
