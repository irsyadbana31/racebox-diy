#!/usr/bin/env python3
"""Render suite for RaceBox DIY Phase 5.6 Enclosure v2.4 (MyChron 5S/6 Clean Silhouette).

Generates 16 high-resolution (1600x1000) SolidCraft snapshots covering:
  - Hero front 3/4 & orthographic front (full-width clean bezel, GEGAZ 2-color insert, LED bar, Ø9.2mm caps)
  - Side profiles (slim J6=5.5 silhouette, no brow bulge)
  - Rear 3/4 & rear 3/4 with sculpted X-frame M8Saddle (smooth lofted pod, HeatSlug_Al, clear Br1220Door)
  - Top edge & side port views (J1/J3/J4 TPU flaps & unbroken O-ring seam)
  - Dedicated cutaway_j2_coax_qu1712b.png showing J2 direct-coax solder exit -> RTV -> clip -> R=10.5 bend -> QU1712B -> U1 separation
  - Full cutaway, exploded view, 4 technical cross sections, test-fit jig
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

SOLIDCRAFT_CLI = "/data/home/apps/solidcraft/solidcraft-cli-0.80.0-linux-x86_64/solidcraft-cli"
ROOT = Path(__file__).resolve().parent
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

    # 1. Hero front 3/4 (clean full-width MyChron 5S/6 silhouette, GEGAZ 2-color insert, LED bar, Ø9.2mm caps)
    snap(
        "assembly_with_pcb", "front_34_hero.png",
        camera={"target": [66.0, 42.0, 2.0], "yaw": deg(-24), "pitch": deg(36), "distance": 212, "fov": deg(34)},
    )

    # 2. Front orthographic view (shows full-width straight upper bezel, balanced GEGAZ + LED bar)
    snap(
        "assembly_with_pcb", "front_orthographic.png",
        camera={"target": [66.0, 42.1, 4.0], "yaw": deg(0), "pitch": deg(89.5), "distance": 270, "fov": deg(24)},
    )

    # 3. Pure side profile (NO saddle) — proof of low-profile J6=5.5 & smooth lofted pod
    snap(
        "assembly_no_saddle", "side_profile.png",
        camera={"target": [66.0, 42.1, -3.5], "yaw": deg(90), "pitch": deg(0), "distance": 325, "fov": deg(18)},
    )

    # 4. Side profile WITH sculpted X-frame M8Saddle
    snap(
        "assembly", "side_profile_with_saddle.png",
        camera={"target": [66.0, 42.1, -7.0], "yaw": deg(90), "pitch": deg(0), "distance": 340, "fov": deg(18)},
    )

    # 5. Rear 3/4 (no saddle) — shows lofted pod, HeatSlug_Al, 4x M3 BatteryDoor, Br1220Door, BZ1 slots
    snap(
        "assembly_no_saddle", "rear_34.png",
        camera={"target": [66.0, 38.0, -10.0], "yaw": deg(-36), "pitch": deg(-46), "distance": 230, "fov": deg(34)},
    )

    # 6. Rear 3/4 WITH sculpted X-frame M8Saddle (unobstructed Br1220Door + R3.2 root gussets!)
    snap(
        "assembly", "rear_34_m8_saddle.png",
        camera={"target": [66.0, 38.0, -12.0], "yaw": deg(-32), "pitch": deg(-44), "distance": 235, "fov": deg(34)},
    )

    # 7. Top edge view (full-width straight bezel, J4 SH1.0 TPU plug, IP54+ shadow groove)
    snap(
        "assembly_with_pcb", "top_edge.png",
        camera={"target": [66.0, 56.0, 4.0], "yaw": deg(162), "pitch": deg(22), "distance": 215, "fov": deg(34)},
    )

    # 8. Side ports close-up (J1 USB-C + TPU flap + unbroken shadow groove on -X face)
    snap(
        "assembly_with_pcb", "side_ports_j1_j3.png",
        camera={"target": [0.0, 38.0, -1.0], "yaw": deg(90), "pitch": deg(-2), "distance": 210, "fov": deg(22)},
    )

    # 9. DEDICATED CUTAWAY: J2 direct-coax solder exit -> RTV -> clip -> R=10.5 bend -> QU1712B ceramic patch!
    snap(
        "assembly_with_pcb", "cutaway_j2_coax_qu1712b.png",
        section="x=112.5",
        camera={"target": [112.5, 71.5, 6.5], "yaw": deg(-90), "pitch": deg(6), "distance": 66, "fov": deg(34)},
    )

    # 9b. Wide coax + U1 antenna separation view (shows >= 36.5 mm separation on one frame)
    snap(
        "assembly_cutaway_coax", "cutaway_coax_u1_separation.png",
        camera={"target": [74.0, 68.0, 5.0], "yaw": deg(165), "pitch": deg(38), "distance": 165, "fov": deg(34)},
    )

    # 10. Full cutaway assembly
    snap(
        "assembly_cutaway", "cutaway_full_assembly.png",
        camera={"target": [68.0, 44.0, 4.0], "yaw": deg(138), "pitch": deg(34), "distance": 210, "fov": deg(34)},
    )

    # 11. Exploded assembly (includes GEGAZ insert, TPU seals, O-ring, HeatSlug_Al, Poron pad, M8Saddle)
    snap(
        "assembly_exploded", "exploded.png",
        camera={"target": [66.0, 40.0, 0.0], "yaw": deg(-30), "pitch": deg(26), "distance": 295, "fov": deg(36)},
    )

    # 12. Cross section LEDs (Y=63.27): closed baffles down to 0.25mm above PCB + GEGAZ flush pocket
    snap(
        "assembly_with_pcb", "cross_section_leds.png",
        section="y=63.27,flip",
        camera={"target": [66.0, 63.27, 8.5], "yaw": deg(0), "pitch": deg(3), "distance": 155, "fov": deg(28)},
    )

    # 13. Cross section Buttons + I/O bulkheads (Y=47.0): Ø9.2mm caps, 0.35mm pre-travel, sleeves
    snap(
        "assembly_with_pcb", "cross_section_buttons_io.png",
        section="y=47.0,flip",
        camera={"target": [66.0, 47.0, 6.0], "yaw": deg(0), "pitch": deg(3), "distance": 205, "fov": deg(28)},
    )

    # 14. Cross section Cell Bay + IP54+ O-ring seam (Y=26.37): 2.2mm M3 flange, 1.0mm Poron pad, O-ring!
    snap(
        "assembly_with_pcb", "cross_section_cell_bay_seam.png",
        section="y=26.37,flip",
        camera={"target": [66.0, 26.37, -6.0], "yaw": deg(0), "pitch": deg(3), "distance": 205, "fov": deg(28)},
    )

    # 15. Cross section Thermal U2 (X=46.5): compliant silicone gap-pad pocket + flush HeatSlug_Al
    snap(
        "assembly_with_pcb", "cross_section_u2_u6_thermal.png",
        section="x=46.5",
        camera={"target": [46.5, 9.5, -1.0], "yaw": deg(-90), "pitch": deg(4), "distance": 82, "fov": deg(30)},
    )

    # 16. Test-fit jig
    snap(
        "test_fit_jig", "test_fit_jig.png",
        camera={"target": [66.0, 42.1, 1.0], "yaw": deg(-12), "pitch": deg(68), "distance": 215, "fov": deg(34)},
    )

    print(f"All 16 v2.4 renders saved to {RENDERS_DIR}")


if __name__ == "__main__":
    main()
