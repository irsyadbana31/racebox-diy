#!/usr/bin/env bash
# Current fidelity path only: full actual GND graph, no synthetic stitching.
set -euo pipefail
S=$(cd "$(dirname "$0")" && pwd); : "${SIM2_DEV_ROOT:?Set the user-space build root}"
D=$SIM2_DEV_ROOT; export PATH="$D/prefix/bin:$D/venv/bin:$PATH" LD_LIBRARY_PATH="$D/prefix/lib:$D/debroot/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR="$D/mpl-cache" XDG_CACHE_HOME="$D/cache"
mkdir -p "$S/evidence" "$XDG_CACHE_HOME"
run(){ local name=$1 port=$2; shift 2; local path="$S/runs/$name/p$port" log="$S/evidence/$name-p$port.log";
 if [[ -f "$path/validated.json" ]]; then echo "Already validated $name p$port"; return; fi
 if [[ -e "$path/port_ut_1" || -e "$path/waves.npz" ]]; then echo "Existing unvalidated/ setup-only run preserved, inspect before retry: $path"; return; fi
 echo "START $name p$port $(date -u +%FT%TZ)";
 if "$D/venv/bin/python" "$S/full_model.py" "$@" --port "$port" --threads 8 > "$log" 2>&1 && "$D/venv/bin/python" "$S/validate_run.py" "$path" "$log"; then echo "VALIDATED $name p$port"; else echo "NOT VALIDATED $name p$port"; fi
}
for p in 1 2; do run fullboard_rf_medium_mask_er3.8 "$p" rf; done
for p in 1 2; do run fullboard_rf_fine_mask_er3.8 "$p" rf --fine; done
for p in 1 2; do run fullboard_rf_medium_air_er3.8 "$p" rf --air; done
for p in 1 2 3 4; do run fullboard_usb_medium_mask_er3.8 "$p" usb; done
for p in 1 2 3 4; do run fullboard_usb_medium_air_er3.8 "$p" usb --air; done
"$D/venv/bin/python" "$S/postprocess.py"
