#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 tests/audit_netlist.py | tee evidence/netlist_audit.log
python3 tests/audit_firmware_mapping.py | tee evidence/firmware_mapping.log
BIN=$(mktemp)
trap 'rm -f "$BIN"' EXIT
cc -std=c11 -Wall -Wextra -Werror -I main main/policy.c tests/test_policy.c -o "$BIN"
"$BIN" | tee evidence/host_policy.log
node tests/test_wasm.mjs | tee evidence/host_wasm.log
