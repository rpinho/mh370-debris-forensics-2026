# MH370 debris forensics: search effort, absence and drift class

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25250325.svg)](https://doi.org/10.5281/zenodo.25250325) (version 1.2; version 1.1: [10.5281/zenodo.25238858](https://doi.org/10.5281/zenodo.25238858); version 1.0: [10.5281/zenodo.25199433](https://doi.org/10.5281/zenodo.25199433); all versions: [10.5281/zenodo.25199432](https://doi.org/10.5281/zenodo.25199432))

> **Correction, version 1.2 (2026-12-15).** Wording fixes from an independent second-opinion referee, who reran the analysis and got byte-identical results apart from a timing field. Version 1.1 said this work puts a size on the find-date bias; it doesn't, the size is not measured. The extra ~9° from search effort now says that fit sits at the 20.5°S grid edge. No number or result changed. See `CHANGELOG.md`.

> **Correction, version 1.1 (2026-12-14).** Version 1.0 described the ASCAT wind gap as May 2014 only plus an anomalous April; the gap in the daily data actually runs from 3 April to 14 June 2014 (15 June partial), and the half-month June was not disclosed. A check with Metop-A alone (the same instrument on one satellite) for April–June (amendment A7) leaves the primary models, the windage grid and the seed-median latitudes unchanged; in the +1% windage ablation two rows move by 1–2°, and the share of seeds with a positive shift rises from 65% to 75%. Version 1.0 also did not credit prior work on the discovery-delay bias (Durgadoo et al. 2021; Iannello 2017), did not say that our main result disagrees with published latitudes (Miron et al. 2019, near 25°S; Godfrey 2021, 34.13°S ± 1.06°), and mislabelled the ATSB search and debris examination update of 2 Nov 2016 (amended Aug 2017) as an Aug 2017 report. All are fixed here; `REPORT.md` has a new "Prior work" section.

About 20 pieces of MH370 debris graded "likely" or better washed up in the western Indian Ocean between 2015 and 2017. Can their places and find dates tell us where on the 7th arc the aircraft went down? We tested three less usual angles, each pre-registered with its own controls:

- **Lead 39, search effort:** most finds were made only after people started looking. Does correcting for that change the latitude?
- **Lead 41, absence:** no debris was confirmed on Western Australia, Sumatra, Java, Sri Lanka, the Maldives or Somalia. Does that rule any latitude out?
- **Lead 38, tuna rafts:** drifting fish-aggregating devices (dFADs) carry satellite buoys. Can their tracks stand in for debris?

This is unrefereed candidate work done by AI agents, checked by a blind referee. It is not a search recommendation and names no location for the aircraft.

## What we found

- **The finds can't pin the latitude with these drift models.** That disagrees with published answers (Miron et al. 2019, near 25°S, with the same GDP Markov-chain method family as ours; Godfrey 2021, 34.13°S ± 1.06°, a blog post with a linked paper, not peer-reviewed; Durgadoo et al. 2021, a most-probable region of 30–35°S). We haven't rerun their models, so we can't say which of their choices drives each answer. Depending on reasonable choices of drift class, windage, beach residence and statistic, the same finds favour anywhere from about 21°S to 37°S, with some models pinned at the 39.5°S grid edge. Two of the frozen latitude controls fail.
- **Reading find dates as arrival dates biases the latitude south.** Others made this point before in words (Durgadoo et al. 2021; Iannello 2017). In one drift model, the direction is close to built in; the size is not measured. The naive fit is 36.5°S. Letting debris wait on the beach before someone finds it moves the fit north: +7° at an assumed 180 days on the beach, but +2° at 60 days and +9° at 365, and that time isn't estimated from the finds. A search-effort series that changes over time moves it about 9° more, but that fit sits at the 20.5°S grid edge, and that series is built largely from the finds' own news reports. With find-independent effort only, effort doesn't improve the fit. Under 1% extra windage, which fits the finds better, the shift is 0 to +7° and the naive fit sits at the 39.5°S grid edge.
- **The missing debris rules out no latitude between 20°S and 40°S.** Western Australia is the only absent coast that depends on latitude. Its silence carries 1:4 against 38–40°S under our frozen, hand-set guess of how likely Western Australia was to spot and report debris; other plausible guesses give about 1:3.4 to 1:24. The drift model may also under-predict arrivals on Sumatra and Java. With 21 finds, all on western coasts, the test can't exclude any 2° bin whatever the true start.
- **No public dFAD tracks could be used.** IOTC buoy positions are confidential and the research sets are available on request only. A drifter chain that keeps its drogue never reaches the western Indian Ocean on the debris timetable. Real drifters reached it only after losing their drogue, so this speaks to whether a raft keeps its tail, not to the latitude.
- **A data defect in a shared input.** The All-Metop ASCAT wind data have a gap from 3 April to 14 June 2014, so the monthly file has a 2-day April, an empty May and a half-month June. We filled April and May from calibrated NCEP/NCAR reanalysis and kept the half-month June. A fill from Metop-A alone for all three months (wherever it has data), run as a check, moves no primary or windage-grid best latitude; two +1% windage ablation rows move by 1–2°. Only the windage variants use wind.

`REPORT.md` has the full story, including a comparison with an independent Antigravity analysis of the same drifter data. Its numbers are quoted as reported there, not reproduced here. Each lead's `REPORT.md` has the details. All blind referee reports and our responses are in `referee/`: rounds 1 (REVISE) and 2 (ACCEPT_WITH_EDITS) for version 1.0, rounds 3 (REVISE, minor) and 4 (ACCEPT_WITH_EDITS) for the 1.1 correction.

## Reproduce

Python 3.12 (the pins in `requirements.txt` need it).

```bash
uv venv .venv --python 3.12 && uv pip install --python .venv/bin/python -r requirements.txt
```

```bash
./run_all.sh
```

A full run takes about 30–40 minutes on a laptop; `SEEDS=0 ./run_all.sh` skips the resampling runs. The drift and wind inputs are in `data/` with checksums and provenance. Third-party reports are not redistributed; `SOURCES.md` lists their URLs and checksums.

## Credit

Debris data: the Malaysian ICAO Annex 13 Safety Investigation Team, the Malaysian Ministry of Transport and the Australian Transport Safety Bureau, and the people who found and handed in the pieces. Drift data: NOAA AOML Global Drifter Program. Winds: NOAA CoastWatch (ASCAT All-Metop and Metop-A) and NOAA PSL (NCEP/NCAR Reanalysis 1). This builds on CSIRO's drift work (Griffin, Oke and Jones), Miron et al. 2019, Trinanes et al. 2016, Nesterov 2018, Durgadoo et al. 2021, Iannello 2017, Godfrey 2021, and the dFAD drift studies of Imzilen et al. and Maufroy et al.

Code: MIT. Text, tables and figures: CC-BY-4.0.
