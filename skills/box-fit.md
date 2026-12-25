# Skill: Enclosure & Mechanical Fit (`box-fit`) [Stub]

Load before modeling or updating FreeCAD / SolidCraft enclosure CAD.

## Contract-First Rules
1. Run `make check-enclosure` first. Do **not** generate final enclosure CAD while `enclosure_envelope` contains `TBD` or `PARKED` fields without owner sign-off.
2. Read all PCB dimensions, `M3_1..M3_4` boss coordinates, `ESP32_ANT_KEEPOUT`, `J1` USB-C, `J2` SMA, `J3` microSD, `J5` Bottom 21700 bay, and `SW1–SW4` button positions strictly from `hardware/interface-contract.json`.
3. Keep antenna notch (`X=[13.4, 32.6], Y=[76.4, 82.0] mm`) metal-free in the enclosure.
4. Mounting style is currently **PARKED** — confirm with owner before finalizing chassis/steering-wheel brackets.
