#!/bin/bash
# Reproduce lead 39 from raw data. Usage: bash run_all.sh  (cache/ is rebuilt if absent; SKIP_SEEDS=1 keeps shipped results/seeds)
set -euo pipefail
cd "$(dirname "$0")"
PY=${PY:-../.venv/bin/python}; [ -x "$PY" ] || command -v "$PY" >/dev/null || PY=python3   # release: repo-root .venv, else python3
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-2}  # shared machine: one process, few threads
$PY src/arc.py
$PY src/grid.py > /dev/null
$PY src/transitions.py
$PY src/tests.py
$PY src/build_sens.py
$PY src/gdp_testset.py > /dev/null
$PY src/control_gdp.py und > results/control2_gdp_und.log
$PY src/control_gdp_pooled.py > results/control2b_gdp_pooled.log
$PY src/prelim_planted.py
$PY src/prelim_misspec.py
$PY src/fig_arrival.py
if [ -f ../shared/debris_finds.csv ]; then
  $PY src/analyse.py > results/main.log
fi
if [ -f ../shared/debris_finds.csv ]; then
  $PY src/posthoc.py > results/posthoc.log
  $PY src/fig_main.py
  # 2026-12-14 (A4): drifter-bootstrap seed spread, 100 seeds, primary + 1% windage (repaired wind) + control (ii)
  if [ "${SKIP_SEEDS:-0}" != 1 ]; then
    $PY src/seeds.py 100 1 > results/seeds.log
    $PY src/fig_seeds.py
  else
    echo "SKIP_SEEDS=1: 100-seed bootstrap not rerun (shipped results/seeds kept)"
  fi
  # 2026-12-14 (A5, referee R1): covariate classification + ablation + D04 onshore date + decomposition (reads results/seeds),
  # null-world control (500 sets per true bin, 5 drifter-resample chains), held-out-drifter world (finding 7)
  $PY src/ablation.py > results/ablation.log
  $PY src/null_world.py 5 > results/null_world.log
  $PY src/drifter_world.py > results/drifter_world.log
fi
