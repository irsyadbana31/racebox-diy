#!/usr/bin/env bash
# Continuation worker: wait for the actual running medium RF P1 to finish; not a keepalive.
set -euo pipefail
: "${SIM2_DEV_ROOT:?Set SIM2_DEV_ROOT}"
D=$SIM2_DEV_ROOT; S=$(cd "$(dirname "$0")" && pwd); P="$S/runs/fullboard_rf_medium_mask_er3.8/p1"; L="$D/logs/fullboard-rf-medium-valid-p1.log"
echo "Waiting for running medium RF P1 $(date -u +%FT%TZ)"
# Real dependency wait, bounded at 90 min. No network, no heartbeat or fake work.
limit=$(( $(date +%s)+5400 )); while [[ ! -f "$P/waves.npz" ]]; do if (( $(date +%s)>limit )); then echo "DEPENDENCY TIMEOUT - inspect existing solver/log, do not overwrite"; exit 1; fi; sleep 30; done
cp "$L" "$S/evidence/fullboard_rf_medium_mask_er3.8-p1.log"
if "$D/venv/bin/python" "$S/validate_run.py" "$P" "$L"; then echo VALIDATED_MEDIUM_P1; else echo NONCONVERGED_MEDIUM_P1; fi
# Continue RF first, even if a run fails convergence. Report honestly from each run.
exec bash "$S/run_full.sh"
