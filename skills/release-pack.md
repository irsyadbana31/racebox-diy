# Skill: Release Pack (`release-pack`)

Load when finalizing a PCB revision for JLCPCB fabrication / assembly handoff.

## 1. Mandatory Cold Reopen Gate
1. Save via EasyEDA GUI `Ctrl+S` (never treat batch `applied:true` or API save as durable persistence).
2. Close project gracefully (`refuse_if_dirty`) — **never `pkill` EasyEDA**.
3. Reopen project and activate PCB tab.
4. Re-verify: `4/4` pours persisted (`copperLinkStatus: "present"`), keepout regions intact, `0` ratlines, native `ERC 0/0` and `DRC 0/0`.

## 2. Export to a New Versioned Directory
- Never overwrite a prior release directory. Create `hardware/output/pcb1-<phase>-<YYYYMMDD>/`.
- Export: `gerbers.zip`, `bom.csv`, `bom_jlc.csv`, `cpl.csv`, native PADS `.asc` netlist, schematic PDF, and `manifest.json` (SHA-256).

## 3. Deterministic Gate (`make check`)
- Run: `make check EXPORT_DIR=hardware/output/pcb1-<phase>-<YYYYMMDD>`
- Must exit `0`:
  - `export_verify.py`: Gerber zip >=10 files, GKO outline exact `100.00 x 100.00 mm`, non-empty BOM/CPL, 0 OOB centroids.
  - `check_contract.py`: all `fixed_components` match within `0.15 mm`, all non-DNP parts on Top (`T`), valid `C\d+` LCSC codes, `manifest.json` SHA-256 verified.
  - `drc_check.py --probe-only`: bridge status recorded.

## 4. Sidecar & Live Stock Audit
- Run `sidecar_audit_snapshot(checkLiveStock=true, strictLiveStock=true, enrichFromLiveBridge=true)` with PCB tab active.
- Require `BOM_OUT_OF_STOCK = 0` and `BOM_VALUE_MPN_MISMATCH = 0` for fitted parts.
- Stop at owner checkout gate — never place orders or `git push` without explicit approval.
