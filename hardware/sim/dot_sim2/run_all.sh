#!/usr/bin/env bash
# Source-built solver only; no GUI, no board changes, no commit/push.
set -euo pipefail
S=$(cd "$(dirname "$0")" && pwd)
: "${SIM2_DEV_ROOT:?Set SIM2_DEV_ROOT to the user-space build directory}"
D=$SIM2_DEV_ROOT
export PATH="$D/prefix/bin:$D/venv/bin:$PATH" LD_LIBRARY_PATH="$D/prefix/lib:$D/debroot/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR="$D/mpl-cache" XDG_CACHE_HOME="$D/cache" OPENEMS_ENGINE=cpu
mkdir -p "$S/evidence" "$XDG_CACHE_HOME"
run_one(){
 local name=$1 port=$2; shift 2
 local run="$S/runs/$name/p$port" log="$S/evidence/$name-p$port.log"
 if [[ -f "$run/validated.json" ]]; then echo "SKIP validated $name p$port"; return; fi
 if [[ -f "$run/waves.npz" || -f "$run/port_ut_1" ]]; then echo "Existing unvalidated raw run preserved: $run; do not overwrite"; return; fi
 echo "START $name p$port $(date -u +%FT%TZ)"
 if "$D/venv/bin/python" "$S/model.py" "$@" --port "$port" --threads 8 > "$log" 2>&1; then
  if "$D/venv/bin/python" "$S/validate_run.py" "$run" "$log"; then echo "VALIDATED $name p$port"; else echo "FAILED convergence/gates $name p$port"; fi
 else echo "FAILED solver $name p$port"; fi
}
for p in 1 2; do run_one rf_compact_mask_er3.8_stitch "$p" rf --compact --stitch; done
for p in 1 2; do run_one rf_medium_mask_er3.8_stitch "$p" rf --stitch; done
# USB: full four independent excitations; no LCD_CS ground seed. Crop-only stitches documented.
for p in 1 2 3 4; do run_one usb_fine_mask_er3.8_stitch "$p" usb --fine --stitch; done
for p in 1 2 3 4; do run_one usb_fine_air_er3.8_stitch "$p" usb --fine --stitch --air; done
for p in 1 2; do run_one rf_compact_air_er3.8_stitch "$p" rf --compact --stitch --air; done
for p in 1 2; do run_one cpwg_fine_air_er3.8 "$p" cpwg --fine --air; done
"$D/venv/bin/python" "$S/postprocess.py"
