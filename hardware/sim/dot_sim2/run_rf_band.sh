#!/usr/bin/env bash
# Future tagged RF-only launch; NOT the active medium P2 runner.
set -euo pipefail
S=$(cd "$(dirname "$0")" && pwd); : "${SIM2_DEV_ROOT:?Set SIM2_DEV_ROOT}"
D=$SIM2_DEV_ROOT
export PATH="$D/prefix/bin:$D/venv/bin:$PATH" LD_LIBRARY_PATH="$D/prefix/lib:$D/debroot/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR="$D/mpl-cache" XDG_CACHE_HOME="$D/cache"
mesh=${1:?medium|fine}; port=${2:?1|2}; steps=${3:?Measured timestep-derived step cap}; condition=${4:?mask|air}
[[ "$mesh" == medium || "$mesh" == fine ]] && [[ "$port" == 1 || "$port" == 2 ]] && [[ "$steps" =~ ^[0-9]+$ ]] && [[ "$condition" == mask || "$condition" == air ]] && ((steps>0))
tag="long${steps}_fc0p90"; name="fullboard_rf_${mesh}_${condition}_er3.8_${tag}"
p="$S/runs/$name/p$port"; log="$S/evidence/$name-p$port.log"
[[ ! -e "$p" && ! -e "$log" ]] || { echo "Existing output; inspect first: $p"; exit 1; }
extra=(); [[ "$mesh" == fine ]] && extra+=(--fine); [[ "$condition" == air ]] && extra+=(--air)
status_log="$S/evidence/$name-p$port-supervisor.log"
record(){ printf '%s %s\n' "$(date -u +%FT%TZ)" "$*" >> "$status_log"; }
record "START fc=0.90 GHz steps=$steps"
trap 'r=$?; record "EXIT status=$r"; exit "$r"' EXIT
trap 'record "SIGNAL TERM"; exit 143' TERM
trap 'record "SIGNAL HUP"; exit 129' HUP
trap 'record "SIGNAL INT"; exit 130' INT
"$D/venv/bin/python" "$S/full_model.py" rf "${extra[@]}" --rf-fc-ghz 0.90 --max-steps "$steps" --run-tag "$tag" --port "$port" --threads 8 > "$log" 2>&1
"$D/venv/bin/python" "$S/validate_run.py" "$p" "$log"
