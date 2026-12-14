# Data provenance

Checksums for the files in this folder are in `SHA256SUMS`. All code reads this folder through the environment variable `MH370_DATA`, which defaults to `<repo>/data`.

## Shipped here

### `gdp_tracks_io_2005_2024.npz` (8.3 MB)

NOAA Global Drifter Program (GDP) positions in the Indian Ocean, subsampled to one fix per day.

- Source: NOAA AOML GDP 6-hourly quality-controlled product, ERDDAP dataset `drifter_6hour_qc` at https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/drifter_6hour_qc.html
- Extent: 50°S to 5°N, 15°E to 120°E, 2005-01-01 to 2024-12-31. 1,112,359 daily fixes from 3,463 drifters.
- Keys: `drifter_id` (uint64), `time_sec` (int64, seconds since 1970-01-01 UTC), `lat`, `lon` (float32), `undrogued` (bool, from the GDP drogue-lost date).
- This file was built by the independent Antigravity analysis (`mh370_drift_bayesian`) on 2026-12-13 and used here unchanged as raw input. We did not record the exact query that built it. Its checksum matches the one that analysis recorded (sha256 `a1448fd6...`).
- Licence: NOAA data, public domain in the United States (no restrictions on use or redistribution).

### `ascat_wind_2014_2016_filled.nc` (34 MB)

Monthly 10 m wind, March 2014 to December 2016, 0.25° grid, 52°S to 10°N, 10°E to 125°E, with April and May 2014 repaired.

- Original: NOAA CoastWatch (NMFS SWFSC ERD) "Wind, All Metop ASCAT, 0.25°, Global, Near Real Time, 2013-present (Monthly)", ERDDAP dataset `erdQMwindmday`. Query used (2026-12-13):
  `https://coastwatch.pfeg.noaa.gov/erddap/griddap/erdQMwindmday.nc?x_wind[(2014-03-16T00:00:00Z):1:(2016-12-16T00:00:00Z)][(10.0):1:(10.0)][(-52.0):1:(10.0)][(10.0):1:(125.0)],y_wind[(2014-03-16T00:00:00Z):1:(2016-12-16T00:00:00Z)][(10.0):1:(10.0)][(-52.0):1:(10.0)][(10.0):1:(125.0)]`
  (the brackets need URL-encoding for some clients, e.g. `curl -g`).
- Repair (2026-12-14): the original file has no valid cells in May 2014, and its April 2014 cells correlate poorly with reanalysis (r = 0.66 for u, 0.28 for v). `shared/src/fill_ascat.py` fills May and replaces all of April from NCEP/NCAR Reanalysis 1 10 m winds, calibrated per component on the 2014 overlap. The variable `fill_flag` marks the filled cells; `shared/ascat_fill_report.json` has the numbers.
- Only the extra-windage sensitivity variants of leads 38 and 39 read this file. Lead 41 does not use wind.
- Licence: NOAA data, public domain in the United States. The dataset's own licence text says it "may be used and redistributed for free" without warranty.

### `lead41_absence/data_raw/gdp6h/` (20 MB, shipped inside lead 41)

Lead 41's own GDP download, kept where its code expects it, with checksums in `lead41_absence/data_raw/SHA256SUMS`. Same ERDDAP dataset `drifter_6hour_qc`, fetched one request at a time on 2026-12-13 by `fetch.sh` and `fetch2.sh` in that folder:
- `gdp6h_2014.csv`: 6-hourly positions for 2014, 50°S to 30°N, 15°E to 130°E (used to check the grounding rule).
- `gdp_north_YYYY_YYYY.csv`: daily positions (`orderByClosest` 1 day) from 4.5°N to 30°N, 38°E to 100°E, 2005 to 2024, with the drogue-lost date.
- `gdp_typedeath.csv`: the distinct per-drifter `typedeath` codes.

Lead 41's `run_all.sh` downloads these again only if they are missing.

### Natural Earth coastlines (shipped inside each lead)

`lead38_fads/data_raw/ne/` (1:50m land), `lead39_effort/data_raw/` (1:10m land and minor islands), `lead41_absence/data_raw/naturalearth/` (1:50m land and countries, 1:10m minor islands, GeoJSON from https://github.com/nvkelso/natural-earth-vector). Natural Earth (https://www.naturalearthdata.com), downloaded 2026-12-13. Public domain.

## Not shipped (optional)

### Original ASCAT file `ascat_wind_2014_2016.nc` (31 MB)

The unrepaired download from the `erdQMwindmday` query above (sha256 `6963209cd09517f2b83088d3fb49222a13f5de5f014dd7a3f4997e60da887c0f`). Put it in `data/` to rerun the wind repair or the lead 38 test `test_wind_raw_was_broken`; without it that test prints SKIP and passes, and nothing else needs it.

### NCEP/NCAR Reanalysis 1 10 m winds, 2014 (100 MB)

Needed only to rerun `shared/src/fill_ascat.py`; the filled output is shipped. From NOAA PSL:
- https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis/surface_gauss/uwnd.10m.gauss.2014.nc
- https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis/surface_gauss/vwnd.10m.gauss.2014.nc

Save both in `shared/data_raw/ncep/` and check them with `SHA256SUMS` there (the files we used were downloaded on 2026-12-14). NOAA PSL data are public domain. Then, with the original ASCAT file in `data/`:

    python shared/src/fill_ascat.py

This overwrites `data/ascat_wind_2014_2016_filled.nc` and `shared/ascat_fill_report.json`.
