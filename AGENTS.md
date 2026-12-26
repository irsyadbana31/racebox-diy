# AGENTS.md — RaceBox DIY Compact v3

Standalone 25 Hz GPS lap timer & telemetry logger (`100.00 x 100.00 mm`, 4-layer JLCPCB `JLC04161H-3313`, 1-sided Top SMT).
Active baseline: **Phase 4.3 (100x100 mm, zero non-EP SMT via-in-pad/overlap, 5x U2 thermal vias)** in `hardware/output/pcb1-phase4.3-20261226/`.

## Locked Architecture (do not substitute without owner go)
- **MCU:** `ESP32-S3-WROOM-1-N16R8` (`C2913202`, Bottom DNP hand-solder castellated)
- **GNSS + RF:** `u-blox NEO-M9N-00B-00` (`C49652916`), `QUESCAN QU1712B` SMA-J (mates `J2` `KH-SMA-KE8-G` DNP), `D7` `PESD5V0R1BSFYL` (`C461221`), 50 ohm CPWG (`0.145 mm`)
- **IMU / Fuel:** `ST LSM6DSV32XTR` (`C22461202`, 4-wire SPI), `MAX17048G+T10` (`C2682616`)
- **Power:** `BQ25601` (`PSEL=HIGH`, FW sets `REG00`), `Q2/Q3` `AO3401A` (`C15127`), `TPS63020` (`3.450 V`, `PS/SYNC=VSYS`), `TPS7A2033`, `TPS61023` (`4.950 V`), `TPS2553`, `C1/C2` `T520B107M010ATE070` (`C600583`), `J5` 21700 Bottom DNP
- **Display / UI:** `MSP3520` 3.5" SPI TFT (`92.00 x 49.50 mm` M3 NPTH), `TF-01A` microSD, `5x SK6812mini-012` (`C2886570`), buzzer

## Hard Operating Rules
1. **Single-writer EasyEDA:** Only ONE writer at a time (Muse / agy / Gemini). On `LOCKED_BY`, stop and report — never retry-loop. Read-only tools are always safe.
2. **No assumptions:** Verify values, pins, and coordinates against datasheets or `hardware/interface-contract.json`. Label every number `measured`, `from owner`, or `estimate`. Never invent LCSC codes, stock, or prices.
3. **Persistence & journaling:** Journal before and after every EasyEDA write. `applied:true` is not saved — GUI `Ctrl+S` + cold reopen is mandatory. Never `pkill` EasyEDA.
4. **No external side effects:** Never place orders, spend money, or `git push` without explicit owner approval. Preserve manual edits; revised exports get a new folder/filename.
5. **Definition of Done:** `make check` exits `0` + canvas screenshot verified by owner (ERC/DRC 0 alone is not proof).

## Phase Skills (load ONLY the skill matching your active ticket)
| Phase | Skill file | Use when |
|---|---|---|
| 0. Spec | `skills/spec-grill.md` | New feature, revision scope, or ticket breakdown |
| 1. Parts | `skills/part-scout.md` | LCSC / datasheet candidate screening (cheap-first) |
| 2. Review | `skills/pcb-review.md` | Schematic readability, ERC/DRC, pours, keepouts |
| 3. Box | `skills/box-fit.md` | Enclosure / mounting CAD against `interface-contract.json` |
| 4. Release | `skills/release-pack.md` | Cold reopen, Gerber/BOM/CPL export, SHA-256 gate |

## Source of Truth
- Mechanical/electrical interface: `hardware/interface-contract.json`
- Latest gate report: `docs/PHASE43_HANDOFF.md`
- Full EasyEDA playbook (reference only, do not preload): `/data/home/pcb-playbook/PLAYBOOK.md`
