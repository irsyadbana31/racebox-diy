#!/usr/bin/env bash
# Record genuine start/exit evidence for a solver attempt. No keepalive and
# no retries; this cannot protect against whole-session/platform teardown.
set -euo pipefail
S=$(cd "$(dirname "$0")" && pwd); : "${SIM2_DEV_ROOT:?Set SIM2_DEV_ROOT}"
: "${1:?Pass a unique supervisor log path}"
status_file=$1; shift
[[ ! -e "$status_file" ]] || { echo "Refusing to overwrite supervisor log: $status_file"; exit 1; }
mkdir -p "$(dirname "$status_file")"
record(){ printf '%s %s\n' "$(date -u +%FT%TZ)" "$*" >> "$status_file"; }
record "START wrapper_pid=$$ boot_uptime_s=$(cut -d' ' -f1 /proc/uptime) host_threads=$(nproc) command=run_extended.sh $*"
trap 'r=$?; record "EXIT status=$r"; exit "$r"' EXIT
trap 'record "SIGNAL TERM"; exit 143' TERM
trap 'record "SIGNAL HUP"; exit 129' HUP
trap 'record "SIGNAL INT"; exit 130' INT
bash "$S/run_extended.sh" "$@"
