#!/bin/bash
# Lead 41 end-to-end rerun. Needs the Python env (requirements.txt) and the GDP npz in $MH370_DATA (default ../data).
set -euo pipefail
cd "$(dirname "$0")"
PY=${PY:-$PWD/../.venv/bin/python}; [ -x "$PY" ] || command -v "$PY" >/dev/null || PY=python3   # release: repo-root .venv, else python3
sha_check() { if command -v shasum >/dev/null; then shasum -a 256 "$@"; else sha256sum "$@"; fi; }
mkdir -p results figures data_raw/naturalearth data_raw/gdp6h
# 1. raw data (skipped if present; AOML ERDDAP asks for one request at a time)
NE=https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson
for f in ne_50m_land ne_10m_minor_islands; do [ -s data_raw/naturalearth/$f.geojson ] || curl -sSL -o data_raw/naturalearth/$f.geojson $NE/$f.geojson; done
[ -s data_raw/gdp6h/gdp6h_2014.csv ] || data_raw/gdp6h/fetch.sh 2014
data_raw/gdp6h/fetch2.sh
(cd data_raw && sha_check -c SHA256SUMS)
# 2. pipeline
cd src
$PY coasts.py
$PY data.py
$PY arrivals.py
$PY controls.py          # planted/null n=30 + transport holdout
$PY controls.py 21       # planted/null at the observed n
$PY analysis.py > /dev/null
$PY direct.py
$PY amend_a6.py all 2000 > /dev/null   # A6 (post-outcome): power matrix, pooled holdout, prior variants
$PY fig_arrivals.py; $PY fig_likelihood.py
cd ..; $PY tests/test_lead41.py
