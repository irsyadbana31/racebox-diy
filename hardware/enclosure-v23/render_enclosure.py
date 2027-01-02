#!/usr/bin/env python3
"""Render suite for RaceBox DIY Phase 5.6 Enclosure v2.3 (Slim).

Generates 15 high-resolution (1600x1000) SolidCraft snapshots covering:
  - Hero front 3/4, side profiles (proof of slimness!), rear 3/4 variants, top brow
  - Cutaway (GNSS patch + 90 deg SMA + coax + PCB + button sleeves) & exploded
  - Cross sections (LED closed opaque chambers, lower-left SW2 vs MSP3520, cell bay, thermal)
  - Overhead J2 90 deg SMA wrench bay & test-fit jig
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

SOLIDCRAFT_CLI = "/data/home/apps/solidcraft/solidcraft-cli-0.80.0-linux-x86_64/solidcraft-cli"
ROOT = Path("/data/home/cad/racebox-enclosure-v2")
SC_DIR = ROOT / "sc"
RENDERS_DIR = ROOT / "renders"

W, H = 1600, 1000


def snap(
    sc_name: str,
    out_name: str,
    camera: dict | None = None,
    view: str | None = None,
    section: str | None = None,
    bodies: list[str] | None = None,
    params: list[str] | None = None,
) -> None:
    out_path = RENDERS_DIR / out_name
    args = [
        SOLIDCRAFT_CLI, "snapshot",
        "--in", str(SC_DIR / f"{sc_name}.sc"),
        "--out", str(out_path),
        "--width", str(W),
        "--height", str(H),
        "--no-grid", "--no-axes",
        "--quality", "fine",
    ]
    if camera is not None:
        args += ["--camera", json.dumps(camera)]
    elif view is not None:
        args += ["--view", view]
    if section:
        args += ["--section", section]
    if bodies:
        for b in bodies:
            args += ["--body", b]
    if params:
        for p in params:
            args += ["--param", p]
    print(f"Rendering {out_name} ...")
    proc = subprocess.run(args, capture_output=True, text=True)
    if proc.returncode != 0:
        print(f"FAILED render {out_name}: {proc.stderr}", file=sys.stderr)
        raise SystemExit(proc.returncode)


def main() -> None:
    RENDERS_DIR.mkdir(parents=True, exist_ok=True)
    deg = math.radians

    # 1. Hero front 3/4 (shows slim MyChron polygon, GEGAZ deboss, flat LED diffuser, buttons)
    snap(
        "assembly_with_pcb", "front_34_hero.png",
        camera={"target": [66.0, 44.0, 4.0], "yaw": deg(-24), "pitch": deg(36), "distance": 215, "fov": deg(34)},
    )

    # 2. Pure side profile (NO saddle) — PROOF OF SLIMNESS (27.24mm wings, 23.54mm ramped brow nose, 44.64mm pod)
    snap(
        "assembly_no_saddle", "side_profile.png",
        camera={"target": [66.0, 47.0, -2.0], "yaw": deg(90), "pitch": deg(0), "distance": 325, "fov": deg(18)},
    )

    # 3. Pure side profile WITH bolt-on CoG M8Saddle (50.64mm total, flat print geometry)
    snap(
        "assembly", "side_profile_with_saddle.png",
        camera={"target": [66.0, 47.0, -5.0], "yaw": deg(90), "pitch": deg(0), "distance": 330, "fov": deg(18)},
    )

    # 4. Rear 3/4 (no saddle) — shows 4x M3 BatteryDoor, Br1220Door, BZ1 slots, 4 saddle inserts, ramped brow
    snap(
        "assembly_no_saddle", "rear_34.png",
        camera={"target": [66.0, 40.0, -10.0], "yaw": deg(-38), "pitch": deg(-44), "distance": 230, "fov": deg(34)},
    )

    # 5. Rear 3/4 WITH bolt-on CoG M8Saddle
    snap(
        "assembly", "rear_34_m8_saddle.png",
        camera={"target": [66.0, 40.0, -12.0], "yaw": deg(-38), "pitch": deg(-42), "distance": 235, "fov": deg(34)},
    )

    # 6. Rear 3/4 optional offset_boss (Ø22 mm boss clear of chamfer & M3_4_TR CB)
    snap(
        "assembly_offset_boss", "rear_34_offset_boss.png",
        camera={"target": [72.0, 42.0, -10.0], "yaw": deg(35), "pitch": deg(-46), "distance": 230, "fov": deg(34)},
    )

    # 7. Top/brow 3/4 view (shows tightened Y=98.8 brow & low-profile silhouette)
    snap(
        "assembly_with_pcb", "top_edge.png",
        camera={"target": [66.0, 56.0, 6.0], "yaw": deg(152), "pitch": deg(26), "distance": 215, "fov": deg(34)},
    )

    # 8. Cutaway (GNSS patch, 90 deg SMA, coax, 3D PCB, SW1/SW2 guide sleeves)
    snap(
        "assembly_cutaway", "cutaway_antenna_coax_pcb.png",
        camera={"target": [68.0, 48.0, 6.0], "yaw": deg(138), "pitch": deg(34), "distance": 210, "fov": deg(34)},
    )

    # 9. Exploded assembly (includes M8Saddle below 4-screw BatteryDoor)
    snap(
        "assembly_exploded", "exploded.png",
        camera={"target": [66.0, 42.0, 2.0], "yaw": deg(-30), "pitch": deg(26), "distance": 285, "fov": deg(36)},
    )

    # 10. Cross section LEDs (Y=63.27): proves 5 fully closed opaque chambers + thin flat diffuser
    snap(
        "assembly_with_pcb", "cross_section_leds.png",
        section="y=63.27,flip",
        camera={"target": [74.0, 63.27, 8.0], "yaw": deg(0), "pitch": deg(4), "distance": 135, "fov": deg(30)},
    )

    # 11. Cross section Buttons (Y=21.0): proves lower-left SW2 & SW4 guide sleeves clear MSP3520 corner
    snap(
        "assembly_with_pcb", "cross_section_buttons.png",
        section="y=21.0,flip",
        camera={"target": [66.0, 21.0, 6.0], "yaw": deg(0), "pitch": deg(3), "distance": 195, "fov": deg(28)},
    )

    # 12. Cross section Cell Bay (Y=26.37): proves 22.4 mm cell bay, flat 1.8 mm door, no ribs
    snap(
        "assembly_with_pcb", "cross_section_cell_bay.png",
        section="y=26.37,flip",
        camera={"target": [66.0, 26.37, -5.0], "yaw": deg(0), "pitch": deg(3), "distance": 200, "fov": deg(28)},
    )

    # 13. Cross section Thermal U2 (X=46.5): proves ThermalBridge + top/bottom silicone pads
    snap(
        "assembly_with_pcb", "cross_section_u2_u6_thermal.png",
        section="x=46.5",
        camera={"target": [46.5, 11.0, 1.0], "yaw": deg(-90), "pitch": deg(4), "distance": 95, "fov": deg(30)},
    )

    # 14. J2 90 deg SMA wrench bay (section Z=9.0 slices off FrontShell canopy & patch bay to expose 90 deg SMA + coax + wrench bay)
    snap(
        "assembly_with_pcb", "j2_sma_wrench_bay.png",
        section="z=9.0",
        camera={"target": [88.0, 77.0, 2.0], "yaw": deg(-12), "pitch": deg(72), "distance": 125, "fov": deg(32)},
    )

    # 15. Test-fit jig
    snap(
        "test_fit_jig", "test_fit_jig.png",
        camera={"target": [66.0, 47.0, 1.0], "yaw": deg(-12), "pitch": deg(68), "distance": 215, "fov": deg(34)},
    )

    print(f"All renders saved to {RENDERS_DIR}")


if __name__ == "__main__":
    main()
