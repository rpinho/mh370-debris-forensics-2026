#!/bin/bash
# Lead 38 full rerun. Needs: the Python env (requirements.txt), the GDP npz and ascat_wind_2014_2016_filled.nc in $MH370_DATA
# (default ../data; the wind file is A3, built by ../shared/src/fill_ascat.py), data_raw/ne (Natural Earth 50 m land), and ../shared/debris_finds.csv.
# Builds every matrix from scratch if results/cache is absent. SEEDS (env) = which resamples to run (default base 0..9).
set -euo pipefail
cd "$(dirname "$0")"
PY=${PY:-../.venv/bin/python}; [ -x "$PY" ] || command -v "$PY" >/dev/null || PY=python3   # release: repo-root .venv, else python3
sha_check() { if command -v shasum >/dev/null; then shasum -a 256 "$@"; else sha256sum "$@"; fi; }
DATA=${MH370_DATA:-../data}
SEEDS=${SEEDS:-"base 0 1 2 3 4 5 6 7 8 9"}
mkdir -p results figures
(cd data_raw && sha_check -c SHA256SUMS)
sha_check "$DATA/ascat_wind_2014_2016_filled.nc" ../shared/debris_finds.csv
$PY -I src/arc7.py results/arc7_points.json
$PY -I src/test_model.py
$PY -I src/controls.py 10 20 30
$PY -I src/timetable.py
N=$($PY -I -c "import sys; sys.path.insert(0,'src'); import score; print(len(score.load_finds(True)[0]))")
$PY -I src/controls.py "$N"
$PY -I src/score.py
if [ "${SKIP_SEEDS:-0}" != 1 ]; then
  $PY -I src/seeds.py $SEEDS
  $PY -I src/seeds.py --summary
else
  echo "SKIP_SEEDS=1: seed resamples not rerun (shipped results/seeds kept)"
fi
$PY -I src/figures.py
