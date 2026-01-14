#!/usr/bin/env bash
#!/usr/bin/env bash
# Filename: run_all.sh
# Author: Zach Swanson
# Date: 2026-01-13
#
# Description:
#   Entry-point script for the Docker container. Executes all analysis
#   scripts sequentially and writes logs and outputs to a mounted directory.
#
# Notes:
#   - Intended to be run inside a Docker container.
#   - Assumes Python environment is already configured.

set -euo pipefail

# Make matplotlib work headless
export MPLBACKEND=Agg

# Where to store outputs
OUTDIR="${OUTDIR:-/out}"
mkdir -p "$OUTDIR"

echo "== Running walk_off_enumeration.py =="
python /app/walk_off_enumeration.py | tee "$OUTDIR/walk_off_enumeration.log"
echo

echo "== Running playoff_enumeration.py =="
python /app/playoff_enumeration.py | tee "$OUTDIR/playoff_enumeration.log"
echo

echo "== Running contracts.py =="
python /app/contracts.py | tee "$OUTDIR/contracts.log"
echo

# If contracts.py saved the PNG in the working dir, copy it out
if [ -f "/app/projected_guaranteed_salary_2032_2033.png" ]; then
  cp -f /app/projected_guaranteed_salary_2032_2033.png "$OUTDIR/"
fi

echo "== Done. Outputs in: $OUTDIR =="
ls -la "$OUTDIR"
