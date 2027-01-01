#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# Official WASI SDK compiler and Wokwi API header; set paths locally.
: "${WASI_CLANG:?set WASI_CLANG to WASI SDK clang}"
: "${WOKWI_API_DIR:?set WOKWI_API_DIR to dir containing official wokwi-api.h}"
for f in chips/*.chip.c; do
 "$WASI_CLANG" --target=wasm32-unknown-wasi -I "$WOKWI_API_DIR" -nostartfiles -Wl,--import-memory -Wl,--export-table -Wl,--no-entry -Werror -o "${f%.c}.wasm" "$f"
done
sha256sum chips/*.wasm > evidence/wasm_sha256.txt
