# Skill: PCB & Schematic Review (`pcb-review`)

Load when auditing or modifying EasyEDA Pro schematics or PCB layout.

## 1. Preflight (read-only)
- Verify no other writer is active (Muse / agy / Gemini). On `LOCKED_BY`, stop immediately.
- Read live positions/nets before moving anything; never trust stale coordinates.
- Record baseline: project/PCB UUIDs, outline (`100.00 x 100.00 mm`), component count (`137`), pour count (`4`), and baseline DRC/ERC.

## 2. Schematic Readability Gate (equal weight to ERC 0/0)
- Zero `TBD`/placeholder values and zero symbol-vs-MPN/footprint mismatches.
- Labeled functional zones with left-to-right signal flow; zero legacy annotation text.
- Explicit No-Connect (`NC`) on every unused pin; never disable pin checks to pass ERC.
- Functional net names on all inter-block nets (no slashes/special chars).
- Fiducials, mounting holes, test points, and debug headers live in schematic + BOM.
- Capture canvas screenshot (`easyeda_pro__easyeda_canvas_capture`) for owner sign-off.

## 3. PCB Edit & DRC Order
1. Journal `before` and `after` every write in the run's `journal.jsonl`.
2. Start with one small batch (1–4 ops), read back, then scale up.
3. Order matters: **teardrops → rebuild pours (`easyeda_pcb_rebuild_copper`) → DRC**.
4. Keepouts: pour/fill-only is `ruleTypes [6,7]`; inner/bottom antenna keepouts use `[6,5,7]`. Always recreate modified regions with R-polygon (L-form edits do not persist across reopen).
5. Target `DRC 0/0` in max 4 rounds; if still non-zero after 4 rounds, stop and report counts.
6. Never break invariants in `hardware/interface-contract.json` (outline, M3 holes, `ESP32_ANT_KEEPOUT`, 1-sided Top SMT, RF CPWG `0.145 mm`).
