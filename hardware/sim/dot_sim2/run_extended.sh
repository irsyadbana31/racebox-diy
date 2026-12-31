#!/usr/bin/env bash
# Explicit long-duration RF run; preserves standard 300k diagnostic attempts.
set -euo pipefail
S=$(cd "$(dirname "$0")" && pwd); : "${SIM2_DEV_ROOT:?Set SIM2_DEV_ROOT}"
D=$SIM2_DEV_ROOT
export PATH="$D/prefix/bin:$D/venv/bin:$PATH" LD_LIBRARY_PATH="$D/prefix/lib:$D/debroot/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR="$D/mpl-cache" XDG_CACHE_HOME="$D/cache"
kind=${1:-medium}; port=${2:-1}; steps=${3:-1500000}
[[ "$kind" == medium || "$kind" == fine ]] && [[ "$port" == 1 || "$port" == 2 ]] && [[ "$steps" =~ ^[0-9]+$ ]] && ((steps>300000))
tag="long${steps}"; name="fullboard_rf_${kind}_mask_er3.8_${tag}"
p="$S/runs/$name/p$port"; log="$S/evidence/$name-p$port.log"
# Do not overwrite partial or completed attempts. Ensure no concurrent solver is running before invocation.
if [[ -e "$p" || -e "$log" ]]; then echo "Existing run/log; inspect first: $p"; exit 1; fi
extra=(); [[ "$kind" == fine ]] && extra+=(--fine)
echo "START $name p$port $(date -u +%FT%TZ)"
"$D/venv/bin/python" "$S/full_model.py" rf "${extra[@]}" --max-steps "$steps" --run-tag "$tag" --port "$port" --threads 8 > "$log" 2>&1
"$D/venv/bin/python" "$S/validate_run.py" "$p" "$log"
