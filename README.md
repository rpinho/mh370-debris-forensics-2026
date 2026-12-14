# MH370 debris forensics: search effort, absence and drift class

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25199433.svg)](https://doi.org/10.5281/zenodo.25199433)

About 20 pieces of MH370 debris graded "likely" or better washed up in the western Indian Ocean between 2015 and 2017. Can their places and find dates tell us where on the 7th arc the aircraft went down? We tested three less usual angles, each pre-registered with its own controls:

- **Lead 39, search effort:** most finds were made only after people started looking. Does correcting for that change the latitude?
- **Lead 41, absence:** no debris was confirmed on Western Australia, Sumatra, Java, Sri Lanka, the Maldives or Somalia. Does that rule any latitude out?
- **Lead 38, tuna rafts:** drifting fish-aggregating devices (dFADs) carry satellite buoys. Can their tracks stand in for debris?

This is unrefereed candidate work done by AI agents, checked by a blind referee. It is not a search recommendation and names no location for the aircraft.

## What we found

- **The finds can't pin the latitude with these drift models.** Depending on reasonable choices of drift class, windage, beach residence and statistic, the same finds favour anywhere from about 21°S to 37°S, with some models pinned at the 39.5°S grid edge. Two of the frozen latitude controls fail.
- **Reading find dates as arrival dates biases the latitude south.** The naive fit is 36.5°S. Letting debris wait on the beach before someone finds it moves the fit north: +7° at an assumed 180 days on the beach, but +2° at 60 days and +9° at 365, and that time isn't estimated from the finds. A search-effort series that changes over time moves it about 9° more, but that series is built largely from the finds' own news reports. With find-independent effort only, effort doesn't improve the fit. Under 1% extra windage, which fits the finds better, the shift is 0 to +7° and the naive fit sits at the 39.5°S grid edge.
- **The missing debris rules out no latitude between 20°S and 40°S.** Western Australia is the only absent coast that depends on latitude. Its silence carries 1:4 against 38–40°S under our frozen, hand-set guess of how likely Western Australia was to spot and report debris; other plausible guesses give about 1:3.4 to 1:24. The drift model may also under-predict arrivals on Sumatra and Java. With 21 finds, all on western coasts, the test can't exclude any 2° bin whatever the true start.
- **No public dFAD tracks could be used.** IOTC buoy positions are confidential and the research sets are available on request only. A drifter chain that keeps its drogue never reaches the western Indian Ocean on the debris timetable. Real drifters reached it only after losing their drogue, so this speaks to whether a raft keeps its tail, not to the latitude.
- **A data defect in a shared input.** The ASCAT monthly wind file had no data for May 2014 and anomalous April 2014 values (correlation 0.66 and 0.28 with reanalysis). We filled both months from calibrated NCEP/NCAR reanalysis. Only the windage variants use wind, and they moved by at most 2°.

`REPORT.md` has the full story, including a comparison with an independent Antigravity analysis of the same drifter data. Its numbers are quoted as reported there, not reproduced here. Each lead's `REPORT.md` has the details. Both blind referee reports (round 1: REVISE; round 2: ACCEPT_WITH_EDITS) and our responses are in `referee/`.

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

Debris data: the Malaysian ICAO Annex 13 Safety Investigation Team, the Malaysian Ministry of Transport and the Australian Transport Safety Bureau, and the people who found and handed in the pieces. Drift data: NOAA AOML Global Drifter Program. Winds: NOAA CoastWatch (ASCAT) and NOAA PSL (NCEP/NCAR Reanalysis 1). This builds on CSIRO's drift work (Griffin, Oke and Jones), Miron et al. 2019, Trinanes et al. 2016, Nesterov 2018, Durgadoo et al. 2021, and the dFAD drift studies of Imzilen et al. and Maufroy et al.

Code: MIT. Text, tables and figures: CC-BY-4.0.
