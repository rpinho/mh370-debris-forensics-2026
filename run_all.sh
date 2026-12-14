#!/bin/bash
# Rerun all three leads in sequence from the shipped data.
#   bash run_all.sh            full rerun, including the seed resamples (about 30 min on an Apple-silicon Mac with 2 threads)
#   SEEDS=0 bash run_all.sh    skip the long seed resamples (lead 38's 10 seeds, lead 39's 100 seeds);
#                              the shipped results/seeds outputs are kept as they are
# Notes:
#   - lead 38 reuses any seed file already in lead38_fads/results/seeds/; move those files away to recompute them.
#   - Run from a clean tree. lead 38 caches its control simulations in lead38_fads/results/cache/, and its
#     random stream depends on whether that cache exists, so a second run in the same tree changes the
#     multi-N control table (results/controls_N10_20_30.json) slightly. The shipped results are the clean-tree run.
# Environment:
#   PY          Python to use (default: <repo>/.venv/bin/python if it exists, else python3)
#   MH370_DATA  data directory (default: <repo>/data); see data/PROVENANCE.md
set -euo pipefail
cd "$(dirname "$0")"
REPO=$PWD
if [ -z "${PY:-}" ]; then
  if [ -x "$REPO/.venv/bin/python" ]; then PY=$REPO/.venv/bin/python; else PY=$(command -v python3); fi
fi
export PY
export MH370_DATA=${MH370_DATA:-$REPO/data}
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-2}
if [ "${SEEDS:-1}" = 0 ]; then export SKIP_SEEDS=1; else export SKIP_SEEDS=0; fi

(cd "$MH370_DATA" && if command -v shasum >/dev/null; then shasum -a 256 -c SHA256SUMS; else sha256sum -c SHA256SUMS; fi)

for lead in lead39_effort lead41_absence lead38_fads; do
  echo "=== $lead  $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  # lead 38 reads SEEDS as its own list of resamples, so the top-level switch is passed as SKIP_SEEDS only
  env -u SEEDS bash "$lead/run_all.sh"
done
echo "=== done  $(date -u +%Y-%m-%dT%H:%M:%SZ)"
