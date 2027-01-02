#!/usr/bin/env python3
"""Parametric SolidCraft CAD builder — RaceBox DIY Phase 5.6 Enclosure v2.4.

Industrial design: MyChron 5S/6 clean full-width silhouette ($250+ motorsport polish)
  - Full-width straight rounded rectangle (142.0 x 91.0 mm, Y_max = 87.6 mm, R_corner = 11.0 mm)
  - ZERO narrow protruding center brow ("jenong" eliminated, -11.2 mm vs v2.3 brow!)
  - Compound fillets (R = 3.0 mm front bezel, R = 3.5 mm rear wing, R = 2.2 mm pod rear)
  - Smoothly 3-section lofted 21700 battery pod (tangent flare, no abrupt rectangular block)
  - Internal QUESCAN QU1712B (25.0 x 25.0 x 6.3 mm) direct-coax soldered to DNP J2 pads
    (112.5, 65.2) with RTV silicone strain relief + molded coax U-clip (R_min = 10.50 mm)
  - Primary low-profile J6_HEIGHT = 5.5 mm (-3.0 mm thinner); J6_HEIGHT = 8.5 mm pre-exported
  - High-contrast GEGAZ 2-color flush insert emblem on upper-left bezel (0.60 mm pocket)
  - All 5 mandatory v2.3 Product Designer Audit fixes folded in:
      1. Isolated I/O bays (J1, J3, J4) strictly inside FrontShell (Z_SPLIT = -1.80 mm),
         solid internal bulkheads separating ports from SW1-SW4 cavities, captive TPU flap seats
      2. LED baffles closed down to 0.25 mm above PCB (Z = 1.85 mm) + flat 0.80 mm diffuser;
         SW1-SW4 axial pre-travel 0.35 mm + Ø9.2 mm glove-friendly chamfered tactile caps
      3. BatteryDoor >= 2.0 mm M3 flange (2.20 mm solid) + 1.00 mm Poron vibration-pad recess;
         Br1220Door unobstructed; sculpted X-frame M8Saddle with R >= 3.0 mm leg-root gussets
      4. Compliant U2/U6 silicone gap-pad pockets (1.5-2.0 mm, no rigid clamp!) + optional
         flush rear aluminum heat-slug pocket (1.20 mm deep, watertight, far from U1 keepout)
      5. IP54+ weatherproofing: 360° tongue-and-groove + 1.55 mm O-ring groove + 0.40 mm shadow groove
  - Zero PCB edits; read-only from hardware/output/pcb1-phase5.6-perimeter-20270102/
  - Sketches, construction geometry, and origin hidden in every .sc (zero stray wireframes)
"""
from __future__ import annotations

import csv
import json
import math
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any

SOLIDCRAFT_CLI = "/data/home/apps/solidcraft/solidcraft-cli-0.80.0-linux-x86_64/solidcraft-cli"
ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
BUNDLE = REPO / "hardware" / "output" / "pcb1-phase5.6-perimeter-20270102"
CONTRACT_PATH = REPO / "hardware" / "interface-contract.json"

SC_DIR = ROOT / "sc"
SCRIPTS_DIR = ROOT / "scripts"
STEP_DIR = ROOT / "exports" / "step"
STL_DIR = ROOT / "exports" / "stl"
REPORTS_DIR = ROOT / "reports"

# ============================================================================
# GERBER / CPL READ-ONLY LOADER
# ============================================================================


def parse_mm(val: str) -> float:
    return float(val.strip().lower().replace("mm", ""))


def load_pcb_inputs() -> tuple[dict[str, float], dict[str, dict[str, Any]], dict[str, Any]]:
    zip_path = BUNDLE / "Gerber_PCB1.zip"
    with zipfile.ZipFile(zip_path) as zf:
        gko = zf.read("Gerber_BoardOutlineLayer.GKO").decode("utf-8", errors="ignore")
    xs, ys = [], []
    for m in re.finditer(r"G0[123]X(-?\d+)Y(-?\d+)", gko):
        xs.append(int(m.group(1)) / 1e5)
        ys.append(int(m.group(2)) / 1e5)
    assert xs and ys, "Failed to parse GKO outline"
    gko_bounds = {
        "min_x": min(xs),
        "max_x": max(xs),
        "min_y": min(ys),
        "max_y": max(ys),
        "width": max(xs) - min(xs),
        "height": max(ys) - min(ys),
        "vertex_count": len(xs),
    }
    assert abs(gko_bounds["width"] - 132.0) < 0.05, f"Unexpected PCB width: {gko_bounds['width']}"
    assert abs(gko_bounds["height"] - 68.0) < 0.05, f"Unexpected PCB height: {gko_bounds['height']}"

    notch_ys = [y for x, y in zip(xs, ys) if 24.4 <= x <= 44.6 and 60.0 <= y <= 67.5]
    assert notch_ys and abs(min(notch_ys) - 62.3) < 0.05, f"Unexpected antenna notch Y: {notch_ys}"
    gko_bounds["ant_notch_min_y"] = min(notch_ys)

    cpl: dict[str, dict[str, Any]] = {}
    with open(BUNDLE / "cpl.csv", newline="") as f:
        for row in csv.DictReader(f):
            des = row["Designator"].strip()
            cpl[des] = {
                "x": parse_mm(row["Mid X"]),
                "y": parse_mm(row["Mid Y"]),
                "side": row["Layer"].strip(),
                "rot": float(row["Rotation"].strip()),
                "device": row["Device"].strip(),
                "footprint": row["Footprint"].strip(),
            }

    contract = json.loads(CONTRACT_PATH.read_text())
    return gko_bounds, cpl, contract


# ============================================================================
# MASTER PARAMETERS (v2.4 — MyChron 5S/6 Clean Silhouette, J6=5.5 primary)
# ============================================================================

OUTER_X0, OUTER_X1 = -5.0, 137.0   # 142.0 mm wide
OUTER_Y0, OUTER_Y1 = -3.4, 87.6    # 91.0 mm tall (Y_max = 87.6 mm, no brow!)
R_CORNER = 11.0                     # Smooth rounded outer corners (10-12 mm)
Z_SPLIT_NUM = -1.80                 # Below PCB bottom so J1/J3/J4 stay 100% in FrontShell

BASE_PARAMS: list[tuple[str, str, str]] = [
    ("PCB_W", "132.0 mm", "Phase 5.6 PCB width (GKO verified)"),
    ("PCB_H", "68.0 mm", "Phase 5.6 PCB height (GKO verified)"),
    ("PCB_T", "1.6 mm", "4-layer PCB thickness (JLC04161H-3313)"),
    ("PCB_R", "8.0 mm", "PCB corner radius"),
    ("OUTER_X0", "-5.0 mm", "Enclosure outer min X (142.0 mm width)"),
    ("OUTER_X1", "137.0 mm", "Enclosure outer max X (142.0 mm width)"),
    ("OUTER_Y0", "-3.4 mm", "Enclosure outer min Y (91.0 mm height)"),
    ("OUTER_Y1", "87.6 mm", "Enclosure outer max Y (full-width clean bezel, no brow bulge)"),
    ("R_CORNER", "11.0 mm", "Enclosure outer plan corner radius"),
    ("Z_SPLIT", "-1.8 mm", "IP54+ O-ring parting plane below PCB bottom (all I/O in FrontShell)"),
    ("WALL_INSET", "2.6 mm", "FrontShell inner wall inset from outer perimeter (clears PCB & tongue)"),
    ("SHADOW_D", "0.4 mm", "External shadow groove depth along parting line"),
    ("PATCH_W", "25.0 mm", "QUESCAN QU1712B active GNSS patch width/length"),
    ("PATCH_H", "6.3 mm", "QUESCAN QU1712B total height (4.0mm ceramic + 2.3mm LNA base)"),
    ("PATCH_WALL", "1.3 mm", "Plain non-CF GNSS radome thickness (zero ribs)"),
    ("PATCH_FOAM_T", "1.5 mm", "Compressed EPDM foam cushion thickness on RearShell retention posts"),
    ("FRONT_WALL", "2.0 mm", "Front bezel thickness (supports 0.60mm logo pocket & R3.0 fillet)"),
    ("REAR_WALL", "2.0 mm", "Rear wing outer floor thickness"),
    ("REAR_POD_WALL", "3.0 mm", "Rear 21700 pod floor & BatteryDoor total thickness (2.2mm flange + 1.0mm Poron)"),
    ("CELL_BAY_DEPTH", "22.3 mm", "Central 21700 pod inner depth below PCB bottom"),
    ("REAR_WING_DEPTH", "5.0 mm", "Rear wing inner depth below PCB bottom"),
    ("J6_HEIGHT", "5.5 mm", "J6 header height: 5.5 mm PRIMARY low-profile / 8.5 mm variant"),
    ("MSP_HDR_PLASTIC", "2.54 mm", "MSP3520 male header plastic height"),
    ("MSP_PCB_T", "1.6 mm", "MSP3520 PCB thickness"),
    ("MSP_TOP_T", "5.8 mm", "MSP3520 stack height above its PCB bottom (incl. RTP glass)"),
    ("DISPLAY_GAP", "0.20 mm", "Air gap above MSP3520 RTP glass"),
    ("THERMAL_PAD_T", "1.8 mm", "Compliant silicone gap-pad thickness U2/U6 (1.5-2.0 mm)"),
    ("SW_HEIGHT", "1.5 mm", "TS-1187A-S16 actuator height above PCB top"),
    ("BTN_PRETRAVEL", "0.35 mm", "Axial pre-travel gap between plunger tip and SW1-SW4"),
    ("BTN_CAP_DIA", "9.2 mm", "Glove-friendly button cap OD (9.0-9.5 mm)"),
    ("BTN_HOLE_DIA", "9.75 mm", "FrontShell button cap bore (0.275mm radial clearance)"),
    ("BTN_SHAFT_DIA", "3.8 mm", "Button plunger guided shaft OD"),
    ("BTN_GUIDE_CLEAR", "0.275 mm", "Button guide sleeve radial clearance"),
    ("BTN_GUIDE_DEPTH", "6.8 mm", "Button guide sleeve depth inside FrontShell (clears J1/J3 bulkhead ceiling)"),
    ("BTN_GUIDE_OD", "11.2 mm", "Button guide sleeve OD (0.725mm solid flange past Ø9.75 bore, 2.90mm clear of MSP3520)"),
    ("BTN_PROTRUDE", "1.6 mm", "Proud button rim protrusion above front bezel for thick karting gloves"),
    ("LOGO_DEPTH", "0.60 mm", "GEGAZ 2-color flush insert pocket depth (1.40mm solid wall remaining)"),
    ("LED_SLOT_W", "34.0 mm", "LED diffuser slot width over LED1-LED5"),
    ("LED_SLOT_H", "4.6 mm", "LED diffuser slot height"),
    ("LED_ROW_X", "76.0 mm", "LED1-LED5 row center X"),
    ("LED_ROW_Y", "63.27 mm", "LED1-LED5 row center Y"),
    ("LED_PITCH", "7.0 mm", "LED1-LED5 pitch"),
    ("DIFF_CLEAR", "0.2 mm", "Per-side fit clearance for flat LED diffuser plate"),
    ("DIFF_PLATE_T", "0.80 mm", "Flat clear diffuser plate thickness"),
    ("RT1_CH_W", "3.0 mm", "RT1 103AT-2 wire channel width"),
    ("M3_CLEAR_DIA", "3.4 mm", "M3 clearance hole diameter"),
    ("M3_CB_DIA", "6.2 mm", "M3 socket-head counterbore diameter"),
    ("M3_INSERT_DIA", "4.2 mm", "M3 heat-set brass insert bore diameter"),
    ("M3_BOSS_OD", "6.5 mm", "M3 standoff/boss outer diameter"),
    ("M3_FOOT_OD", "8.4 mm", "Reinforced M3 standoff foot OD on rear deck"),
    ("M8_SADDLE_X", "66.0 mm", "Primary bolt-on M8Saddle CoG X center"),
    ("M8_SADDLE_Y", "27.5 mm", "Primary bolt-on M8Saddle CoG Y center"),
    ("M8_BOSS_OD", "24.0 mm", "M8 hub OD (4.38mm radial wall past DIN 934 hex nut corners)"),
    ("M8_HOLE_DIA", "8.4 mm", "M8 clearance bore diameter"),
    ("SADDLE_GAP", "1.6 mm", "Air gap behind flush BatteryDoor under bolt-on M8Saddle"),
    ("SADDLE_ARCH_T", "5.0 mm", "Flat-printable M8Saddle arch thickness"),
    ("DOOR_CLEAR", "0.25 mm", "Per-side fit clearance for BatteryDoor & Br1220Door"),
    ("DOOR_RABBET_D", "2.8 mm", "BatteryDoor flange rabbet depth (2.20mm solid under 0.60mm M3 recess)"),
    ("BR_RABBET_D", "1.0 mm", "Br1220Door flush rabbet depth"),
    ("PORON_RECESS_D", "1.0 mm", "21700 Poron/silicone vibration-pad recess depth inside BatteryDoor"),
    ("JIG_T", "2.0 mm", "Test-fit jig plate thickness"),
]

DERIVED_PARAMS: list[tuple[str, str, str]] = [
    ("Z_MSP_BOT", "PCB_T + J6_HEIGHT + MSP_HDR_PLASTIC", "MSP3520 PCB bottom face Z"),
    ("Z_MSP_PCB_TOP", "Z_MSP_BOT + MSP_PCB_T", "MSP3520 PCB top face Z"),
    ("Z_FRONT_INNER", "Z_MSP_BOT + MSP_TOP_T + DISPLAY_GAP", "Front shell inner ceiling Z"),
    ("Z_FRONT_OUTER", "Z_FRONT_INNER + FRONT_WALL", "Front shell outer face Z"),
    ("Z_WING_INNER", "-REAR_WING_DEPTH", "Rear wing inner floor Z"),
    ("Z_WING_OUTER", "-(REAR_WING_DEPTH + REAR_WALL)", "Rear wing outer face Z"),
    ("Z_REAR_INNER", "-CELL_BAY_DEPTH", "Central 21700 pod inner floor Z"),
    ("Z_REAR_OUTER", "-(CELL_BAY_DEPTH + REAR_POD_WALL)", "Central 21700 pod outer face Z"),
    ("Z_PATCH_CEIL", "Z_FRONT_OUTER - PATCH_WALL", "QU1712B radome ceiling Z (1.30mm plain plastic)"),
    ("Z_PATCH_BOT", "Z_PATCH_CEIL - PATCH_H - 0.05 mm", "QU1712B bottom seat Z"),
    ("BTN_GUIDE_BORE_DIA", "BTN_SHAFT_DIA + 2 * BTN_GUIDE_CLEAR", "Button guide sleeve bore ID"),
]

# Fixed PCB / hardware coordinates (verified against interface-contract.json & cpl.csv)
M3_HOLES = [
    ("M3_1_BL", 20.0, 5.62),
    ("M3_2_BR", 112.0, 5.62),
    ("M3_3_TL", 20.0, 55.12),
    ("M3_4_TR", 112.0, 55.12),
]
J5_PEGS = [(36.0, 34.87), (104.0, 17.87)]
LEDS_X = [62.0, 69.0, 76.0, 83.0, 90.0]
LED_Y = 63.27
BZ1_SLOTS_X = [109.6, 112.0, 114.4]
BUTTONS = [
    ("SW1", 8.5, 47.0),
    ("SW2", 8.5, 21.0),
    ("SW3", 123.5, 47.0),
    ("SW4", 123.5, 21.0),
]
BATTERY_DOOR_M3 = [
    ("BD_BL", 26.5, 21.8),
    ("BD_TL", 26.5, 35.8),
    ("BD_BR", 109.5, 21.8),
    ("BD_TR", 109.5, 35.8),
]
# Sculpted X-frame M8Saddle leg coordinates (100% clear of U1 shield/keepout, Br1220Door, M3 CBs, HeatSlug)
SADDLE_MOUNTS = [
    ("SL_BL", 34.0, 4.5),
    ("SL_BR", 98.0, 4.5),
    ("SL_UL", 49.5, 52.0),
    ("SL_UR", 95.0, 52.0),
]

# L-notched BatteryDoor rabbet (clears BZ1 slots X=[109..115], Y=[12.6..16.4])
RABBET_POLY = [
    [22.8, 12.8],
    [107.2, 12.8],
    [107.2, 17.3],
    [113.2, 17.3],
    [113.2, 39.8],
    [22.8, 39.8],
]
DOOR_PLATE_POLY_EXPR = [
    ["22.8 mm + DOOR_CLEAR", "12.8 mm + DOOR_CLEAR"],
    ["107.2 mm - DOOR_CLEAR", "12.8 mm + DOOR_CLEAR"],
    ["107.2 mm - DOOR_CLEAR", "17.3 mm + DOOR_CLEAR"],
    ["113.2 mm - DOOR_CLEAR", "17.3 mm + DOOR_CLEAR"],
    ["113.2 mm - DOOR_CLEAR", "39.8 mm - DOOR_CLEAR"],
    ["22.8 mm + DOOR_CLEAR", "39.8 mm - DOOR_CLEAR"],
]

# QU1712B internal direct-coax patch position
QU_X0, QU_X1 = 95.0, 120.0   # 25.0 mm (right of LED5 X<=91.75 & shroud X<=93.7; 36.5mm from U1 keepout!)
QU_Y0, QU_Y1 = 59.4, 84.4    # 25.0 mm (north of MSP3520 Y<=58.54; under flat R3.0 top face Y<=84.6!)

# ============================================================================
# SOLIDCRAFT COMMAND HELPERS
# ============================================================================


def cmd(name: str, params: dict[str, Any]) -> dict[str, Any]:
    return {"command": name, "params": params}


def add_params(cmds: list[dict[str, Any]]) -> None:
    for n, expr, comment in BASE_PARAMS + DERIVED_PARAMS:
        cmds.append(cmd("parameters.add", {"name": n, "expression": expr, "comment": comment}))


def hide_construction(cmds: list[dict[str, Any]]) -> None:
    """Hide sketches, construction geometry, and origin axes so zero stray wireframes render."""
    for folder in ("sketches", "construction", "origin"):
        cmds.append(cmd("browser.visibility", {"folder": folder, "visible": False}))


def sketch_poly(cmds: list[dict[str, Any]], sk_name: str, points: list[list[Any]], z_offset: Any) -> None:
    cmds.append(cmd("sketch.create", {"plane": "XY", "offset": z_offset, "name": sk_name}))
    cmds.append(cmd("sketch.line", {"points": points, "closed": True, "sketch": sk_name}))
    cmds.append(cmd("sketch.finish", {}))


def extrude_poly(
    cmds: list[dict[str, Any]],
    prefix: str,
    points: list[list[Any]],
    z_offset: Any,
    height: Any,
    operation: str,
    body_name: str | None = None,
    targets: list[str] | None = None,
) -> None:
    sk = f"{prefix}_Sk"
    sketch_poly(cmds, sk, points, z_offset)
    p: dict[str, Any] = {
        "sketch": sk,
        "distance": height,
        "operation": operation,
        "name": f"{prefix}_Ex",
    }
    if body_name:
        p["body_name"] = body_name
    if targets:
        p["targets"] = targets
    cmds.append(cmd("solid.extrude", p))


def extrude_rounded_rect(
    cmds: list[dict[str, Any]],
    prefix: str,
    p0: list[Any],
    p1: list[Any],
    radius: Any,
    z_offset: Any,
    height: Any,
    operation: str,
    body_name: str | None = None,
    targets: list[str] | None = None,
) -> None:
    sk = f"{prefix}_Sk"
    cmds.append(cmd("sketch.create", {"plane": "XY", "offset": z_offset, "name": sk}))
    cmds.append(cmd("sketch.rectangle.rounded", {"p0": p0, "p1": p1, "radius": radius, "sketch": sk}))
    cmds.append(cmd("sketch.finish", {}))
    p: dict[str, Any] = {"sketch": sk, "distance": height, "operation": operation, "name": f"{prefix}_Ex"}
    if body_name:
        p["body_name"] = body_name
    if targets:
        p["targets"] = targets
    cmds.append(cmd("solid.extrude", p))


def extrude_rounded_ring(
    cmds: list[dict[str, Any]],
    prefix: str,
    outer_inset: float,
    inner_inset: float,
    z_offset: Any,
    height: Any,
    operation: str,
    targets: list[str] | None = None,
    body_name: str | None = None,
) -> None:
    """Extrude a closed rounded-rectangle annulus inset from OUTER_X0..X1 / Y0..Y1."""
    sk = f"{prefix}_Sk"
    cmds.append(cmd("sketch.create", {"plane": "XY", "offset": z_offset, "name": sk}))
    cmds.append(
        cmd(
            "sketch.rectangle.rounded",
            {
                "p0": [OUTER_X0 + outer_inset, OUTER_Y0 + outer_inset],
                "p1": [OUTER_X1 - outer_inset, OUTER_Y1 - outer_inset],
                "radius": max(1.0, R_CORNER - outer_inset),
                "sketch": sk,
            },
        )
    )
    cmds.append(
        cmd(
            "sketch.rectangle.rounded",
            {
                "p0": [OUTER_X0 + inner_inset, OUTER_Y0 + inner_inset],
                "p1": [OUTER_X1 - inner_inset, OUTER_Y1 - inner_inset],
                "radius": max(1.0, R_CORNER - inner_inset),
                "sketch": sk,
            },
        )
    )
    cmds.append(cmd("sketch.finish", {}))
    # Select the outer annulus profile by midpoint along the south wall
    mid_y = OUTER_Y0 + 0.5 * (outer_inset + inner_inset)
    p: dict[str, Any] = {
        "sketch": sk,
        "profiles": [{"point": [66.0, mid_y]}],
        "distance": height,
        "operation": operation,
        "name": f"{prefix}_Ex",
    }
    if targets:
        p["targets"] = targets
    if body_name:
        p["body_name"] = body_name
    cmds.append(cmd("solid.extrude", p))


def loft_rounded_rects(
    cmds: list[dict[str, Any]],
    prefix: str,
    rects: list[tuple[list[float], list[float], float, Any]],
    operation: str,
    targets: list[str] | None = None,
    body_name: str | None = None,
) -> None:
    sections = []
    for idx, (p0, p1, r, z) in enumerate(rects):
        sk = f"{prefix}_Sk{idx}"
        cmds.append(cmd("sketch.create", {"plane": "XY", "offset": z, "name": sk}))
        cmds.append(cmd("sketch.rectangle.rounded", {"p0": p0, "p1": p1, "radius": r, "sketch": sk}))
        cmds.append(cmd("sketch.finish", {}))
        sections.append({"sketch": sk})
    p: dict[str, Any] = {"sections": sections, "operation": operation, "name": f"{prefix}_Loft"}
    if targets:
        p["targets"] = targets
    if body_name:
        p["body_name"] = body_name
    cmds.append(cmd("solid.loft", p))


def extrude_rect(
    cmds: list[dict[str, Any]],
    prefix: str,
    p0: list[Any],
    p1: list[Any],
    z_offset: Any,
    height: Any,
    operation: str,
    targets: list[str] | None = None,
    body_name: str | None = None,
) -> None:
    sk = f"{prefix}_Sk"
    cmds.append(cmd("sketch.create", {"plane": "XY", "offset": z_offset, "name": sk}))
    cmds.append(cmd("sketch.rectangle.two_point", {"p0": p0, "p1": p1, "sketch": sk}))
    cmds.append(cmd("sketch.finish", {}))
    p: dict[str, Any] = {"sketch": sk, "distance": height, "operation": operation, "name": f"{prefix}_Ex"}
    if body_name:
        p["body_name"] = body_name
    if targets:
        p["targets"] = targets
    cmds.append(cmd("solid.extrude", p))


def box(
    cmds: list[dict[str, Any]],
    name: str,
    corner: list[Any],
    length: Any,
    width: Any,
    height: Any,
    operation: str,
    targets: list[str] | None = None,
    body_name: str | None = None,
) -> None:
    p: dict[str, Any] = {
        "corner": corner,
        "length": length,
        "width": width,
        "height": height,
        "operation": operation,
        "name": name,
    }
    if targets:
        p["targets"] = targets
    if body_name:
        p["body_name"] = body_name
    cmds.append(cmd("solid.box", p))


def cyl(
    cmds: list[dict[str, Any]],
    name: str,
    base: list[Any],
    diameter: Any,
    height: Any,
    operation: str,
    targets: list[str] | None = None,
    body_name: str | None = None,
    axis: list[Any] | None = None,
) -> None:
    p: dict[str, Any] = {
        "base": base,
        "diameter": diameter,
        "height": height,
        "operation": operation,
        "name": name,
    }
    if axis is not None:
        p["axis"] = axis
    if targets:
        p["targets"] = targets
    if body_name:
        p["body_name"] = body_name
    cmds.append(cmd("solid.cylinder", p))


def loft_circles(
    cmds: list[dict[str, Any]],
    prefix: str,
    center: list[float],
    d_a: Any,
    z_a: Any,
    d_b: Any,
    z_b: Any,
    operation: str,
    targets: list[str] | None = None,
    body_name: str | None = None,
) -> None:
    sk_a = f"{prefix}_SkA"
    sk_b = f"{prefix}_SkB"
    cmds.append(cmd("sketch.create", {"plane": "XY", "offset": z_a, "name": sk_a}))
    cmds.append(cmd("sketch.circle.center", {"center": center, "radius": f"({d_a}) / 2", "sketch": sk_a}))
    cmds.append(cmd("sketch.finish", {}))
    cmds.append(cmd("sketch.create", {"plane": "XY", "offset": z_b, "name": sk_b}))
    cmds.append(cmd("sketch.circle.center", {"center": center, "radius": f"({d_b}) / 2", "sketch": sk_b}))
    cmds.append(cmd("sketch.finish", {}))
    p: dict[str, Any] = {
        "sections": [{"sketch": sk_a}, {"sketch": sk_b}],
        "operation": operation,
        "name": f"{prefix}_Loft",
    }
    if targets:
        p["targets"] = targets
    if body_name:
        p["body_name"] = body_name
    cmds.append(cmd("solid.loft", p))


def appearance(cmds: list[dict[str, Any]], bodies: list[str], color: str, opacity: float = 1.0) -> None:
    cmds.append(cmd("appearance.assign", {"bodies": bodies, "color": color, "opacity": opacity}))


# ============================================================================
# PART 01: FRONT SHELL (MyChron 5S/6 full-width rounded silhouette, R3.0 fillet)
# ============================================================================


def build_front_shell(cmds: list[dict[str, Any]], pfx: str = "FS", body: str = "FrontShell") -> None:
    # 1. Clean full-width outer rounded rectangle (142.0 x 91.0 mm, R_CORNER = 11.0 mm)
    extrude_rounded_rect(
        cmds,
        f"{pfx}_Outer",
        [OUTER_X0, OUTER_Y0],
        [OUTER_X1, OUTER_Y1],
        "R_CORNER",
        "Z_SPLIT",
        "Z_FRONT_OUTER - Z_SPLIT",
        "new",
        body_name=body,
    )
    # 2. Compound R=3.0 mm top edge fillet BEFORE hollowing (zero flat 45° chamfer!)
    #    Numeric face pick snaps to the top face and follows Z_FRONT_OUTER on parameter changes.
    cmds.append(cmd("solid.fillet", {"faces": [[66.0, 42.0, 17.64]], "radius": 3.0, "name": f"{pfx}_TopFillet"}))

    # 3. IP54+ external shadow groove (0.40 mm deep, Z=[-1.80..-1.50]) + compression tongue (d=[1.30..2.55], Z=[-2.40..-1.80])
    extrude_rounded_ring(cmds, f"{pfx}_Shadow", -0.1, 0.40, "Z_SPLIT - 0.1 mm", 0.40, "cut", targets=[body])
    extrude_rounded_ring(cmds, f"{pfx}_Tongue", 1.30, 2.55, "Z_SPLIT - 0.6 mm", 0.65, "join", targets=[body])

    # 4. Hollow interior cavity (WALL_INSET = 2.60 mm everywhere; ceiling at Z_FRONT_INNER)
    extrude_rounded_rect(
        cmds,
        f"{pfx}_Cav",
        ["OUTER_X0 + WALL_INSET", "OUTER_Y0 + WALL_INSET"],
        ["OUTER_X1 - WALL_INSET", "OUTER_Y1 - WALL_INSET"],
        "R_CORNER - WALL_INSET",
        "Z_SPLIT - 0.02 mm",
        "Z_FRONT_INNER - (Z_SPLIT - 0.02 mm)",
        "cut",
        targets=[body],
    )
    # Note: the cavity cut starts at Z_SPLIT-0.02 so it trims only interior; re-join tongue cleanly?
    # Better: cut cavity from Z_SPLIT + 0.00 (no overlap with tongue below Z_SPLIT)!
    # Already safe: tongue ends at Z_SPLIT + 0.05 and cavity cuts d >= 2.60, strictly inside tongue (d <= 2.55)!

    # 5. 4x M3 internal standoff bosses (stop at Z_MSP_PCB_TOP, heat-set brass insert bores)
    for hid, hx, hy in M3_HOLES:
        cyl(
            cmds,
            f"{pfx}_Boss_{hid}",
            [hx, hy, "Z_MSP_PCB_TOP"],
            "M3_BOSS_OD",
            "Z_FRONT_INNER - Z_MSP_PCB_TOP + 0.15 mm",
            "join",
            targets=[body],
        )
        cyl(
            cmds,
            f"{pfx}_Ins_{hid}",
            [hx, hy, "Z_MSP_PCB_TOP - 0.1 mm"],
            "M3_INSERT_DIA",
            "Z_FRONT_OUTER - 1.4 mm - Z_MSP_PCB_TOP + 0.1 mm",
            "cut",
            targets=[body],
        )

    # 6. Smooth rounded-rectangle display window with sculpted chamfered bezel lip
    extrude_rounded_rect(
        cmds,
        f"{pfx}_LCD",
        [30.11, 4.39],
        [106.55, 56.35],
        2.5,
        "Z_FRONT_INNER - 0.6 mm",
        "FRONT_WALL + 1.2 mm",
        "cut",
        targets=[body],
    )
    loft_rounded_rects(
        cmds,
        f"{pfx}_LCD_Bevel",
        [
            ([30.11, 4.39], [106.55, 56.35], 2.5, "Z_FRONT_OUTER - 0.9 mm"),
            ([28.71, 2.99], [107.95, 57.75], 3.2, "Z_FRONT_OUTER + 0.25 mm"),
        ],
        "cut",
        targets=[body],
    )

    # 7. Audit #2 (Fix): 5 FULLY CLOSED opaque LED chambers dropping down to Z = PCB_T + 0.25 mm (1.85 mm!)
    #    South face sits at Y = 60.45 near PCB (clears C33-C37 at Y=60.05, Z<=2.15), steps to 60.00 above Z=2.50.
    box(
        cmds,
        f"{pfx}_LED_ShroudLo",
        [58.3, 60.45, "PCB_T + 0.25 mm"],
        35.4,
        6.07,
        "Z_FRONT_INNER - (PCB_T + 0.25 mm) + 0.2 mm",
        "join",
        targets=[body],
    )
    box(
        cmds,
        f"{pfx}_LED_ShroudHi",
        [58.3, 60.00, 2.50],
        35.4,
        0.55,
        "Z_FRONT_INNER - 2.50 mm + 0.2 mm",
        "join",
        targets=[body],
    )
    # 5 isolated chimneys (4.6 x 4.1 mm -> 2.40 mm inter-LED walls, 1.40 mm end walls)
    for idx, lx in enumerate(LEDS_X, 1):
        box(
            cmds,
            f"{pfx}_LED_Ch_{idx}",
            [lx - 2.3, "LED_ROW_Y - 2.05 mm", "PCB_T + 0.10 mm"],
            4.6,
            4.1,
            "Z_FRONT_OUTER - DIFF_PLATE_T - (PCB_T + 0.10 mm)",
            "cut",
            targets=[body],
        )
    # Recessed flat diffuser seat (34.0 x 4.6 x 0.85 mm)
    extrude_rect(
        cmds,
        f"{pfx}_LED_Pocket",
        ["LED_ROW_X - LED_SLOT_W / 2", "LED_ROW_Y - LED_SLOT_H / 2"],
        ["LED_ROW_X + LED_SLOT_W / 2", "LED_ROW_Y + LED_SLOT_H / 2"],
        "Z_FRONT_OUTER - DIFF_PLATE_T - 0.05 mm",
        1.5,
        "cut",
        targets=[body],
    )
    # Sculpted rounded bezel surround around LED bar
    loft_rounded_rects(
        cmds,
        f"{pfx}_LED_Bevel",
        [
            ([59.0, 60.97], [93.0, 65.57], 0.9, "Z_FRONT_OUTER - 0.45 mm"),
            ([58.4, 60.37], [93.6, 66.17], 1.2, "Z_FRONT_OUTER + 0.25 mm"),
        ],
        "cut",
        targets=[body],
    )

    # 8. High-contrast GEGAZ branding pocket (0.60 mm deep on upper-left bezel, 1.40 mm solid plastic left)
    extrude_rounded_rect(
        cmds,
        f"{pfx}_Logo_Pocket",
        [19.0, 60.27],
        [55.0, 66.27],
        1.6,
        "Z_FRONT_OUTER - LOGO_DEPTH",
        "LOGO_DEPTH + 0.3 mm",
        "cut",
        targets=[body],
    )

    # 9. Internal QUESCAN QU1712B (25.0 x 25.0 x 6.3 mm) retention cradle at X=[95..120], Y=[59.4..84.4]
    #    ZERO ribs on the 1.30 mm plain non-CF radome ceiling!
    #    West wall (X=[94.0..94.7]) clears LED shroud X<=93.7 and stays below ceiling
    box(cmds, f"{pfx}_QU_W", [94.0, 59.4, "Z_PATCH_BOT - 0.2 mm"], 0.7, 25.0, "Z_PATCH_CEIL - (Z_PATCH_BOT - 0.2 mm) + 0.2 mm", "join", targets=[body])
    #    East wall (X=[120.3..121.8])
    box(cmds, f"{pfx}_QU_E", [120.3, 59.4, "Z_PATCH_BOT - 0.2 mm"], 1.5, 25.0, "Z_PATCH_CEIL - (Z_PATCH_BOT - 0.2 mm) + 0.2 mm", "join", targets=[body])
    #    North wall (Y=[84.6..85.2], anchored right into FrontShell inner north wall Y=85.0!)
    box(cmds, f"{pfx}_QU_N", [94.0, 84.6, "Z_PATCH_BOT - 0.2 mm"], 27.8, 0.8, "Z_PATCH_CEIL - (Z_PATCH_BOT - 0.2 mm) + 0.2 mm", "join", targets=[body])
    #    South-East corner stop (east of MSP3520 X=115.0)
    box(cmds, f"{pfx}_QU_SE", [115.6, 58.6, "Z_PATCH_BOT - 0.2 mm"], 6.2, 0.55, "Z_PATCH_CEIL - (Z_PATCH_BOT - 0.2 mm) + 0.2 mm", "join", targets=[body])
    #    Cut exact 1.30 mm plain radome pocket above QU1712B (clears top ceiling smoothly)
    box(
        cmds,
        f"{pfx}_QU_RadomePocket",
        [QU_X0 - 0.3, QU_Y0 - 0.3, "Z_PATCH_BOT - 0.5 mm"],
        (QU_X1 - QU_X0) + 0.6,
        (QU_Y1 - QU_Y0) + 0.6,
        "Z_PATCH_CEIL - (Z_PATCH_BOT - 0.5 mm)",
        "cut",
        targets=[body],
    )

    # 10. Button guide sleeves & glove-friendly Ø9.2 mm cap bores (SW1-SW4)
    for sid, sx, sy in BUTTONS:
        cyl(
            cmds,
            f"{pfx}_BtnGuide_{sid}",
            [sx, sy, "Z_FRONT_INNER - BTN_GUIDE_DEPTH"],
            "BTN_GUIDE_OD",
            "BTN_GUIDE_DEPTH + 0.2 mm",
            "join",
            targets=[body],
        )
        cyl(
            cmds,
            f"{pfx}_BtnBore_{sid}",
            [sx, sy, "Z_FRONT_INNER - BTN_GUIDE_DEPTH - 0.5 mm"],
            "BTN_GUIDE_BORE_DIA",
            "BTN_GUIDE_DEPTH + FRONT_WALL + 1.0 mm",
            "cut",
            targets=[body],
        )
        cyl(
            cmds,
            f"{pfx}_Btn_{sid}",
            [sx, sy, "Z_FRONT_INNER"],
            "BTN_HOLE_DIA",
            "FRONT_WALL + 0.5 mm",
            "cut",
            targets=[body],
        )
        loft_circles(
            cmds,
            f"{pfx}_BtnBv_{sid}",
            [sx, sy],
            "BTN_HOLE_DIA",
            "Z_FRONT_OUTER - 0.5 mm",
            "BTN_HOLE_DIA + 1.2 mm",
            "Z_FRONT_OUTER + 0.25 mm",
            "cut",
            targets=[body],
        )

    # 11. Audit #1: Isolated Side I/O Bays (J1, J3, J4) — 100% INSIDE FrontShell (Z > Z_SPLIT = -1.80 mm!)
    # --- J1 USB-C Bay (left flank X=-5.0, Y=34.0) ---
    # 5-sided internal bulkhead completely isolating J1 from SW1/SW2 plungers!
    box(cmds, f"{pfx}_J1_WallS", [-3.0, 25.6, 1.90], 12.4, 1.3, 6.7, "join", targets=[body])
    box(cmds, f"{pfx}_J1_WallN", [-3.0, 41.1, 1.90], 12.4, 1.3, 6.7, "join", targets=[body])
    box(cmds, f"{pfx}_J1_WallBack", [8.4, 25.6, 1.90], 1.0, 16.8, 6.7, "join", targets=[body])
    box(cmds, f"{pfx}_J1_Roof", [-3.0, 25.6, 7.30], 12.4, 16.8, 1.3, "join", targets=[body])
    # Relief opening >= 13.5 x 8.0 mm (14.2 x 8.2 mm, Z=[-0.90..+7.30], 0.90mm rim above Z_SPLIT!)
    box(cmds, f"{pfx}_Cut_J1_Relief", [-6.5, 26.9, -0.90], 4.8, 14.2, 8.2, "cut", targets=[body])
    # Inner USB-C tongue pass-through into PCB J1 (X=0.2..8.2, Y=29.53..38.47, Z=1.6..4.8)
    box(cmds, f"{pfx}_Cut_J1_Pass", [-2.2, 29.0, 1.2], 3.0, 10.0, 4.0, "cut", targets=[body])
    # Captive TPU flap recess seat (1.2 mm deep, 16.6 x 9.6 mm) + Ø2.2 mm tether pin hole
    box(cmds, f"{pfx}_Seat_J1_Flap", [-5.4, 25.7, -1.10], 1.6, 16.6, 9.6, "cut", targets=[body])
    cyl(cmds, f"{pfx}_Tether_J1", [-4.0, 24.4, 3.4], 2.2, 2.2, "cut", targets=[body], axis=[1, 0, 0])

    # --- J3 microSD Bay (right flank X=137.0, Y=34.0) ---
    # Complete internal bulkhead isolating J3 from SW3/SW4 plungers!
    box(cmds, f"{pfx}_J3_WallS", [118.4, 25.5, 1.90], 16.4, 1.3, 5.9, "join", targets=[body])
    box(cmds, f"{pfx}_J3_WallN", [118.4, 41.2, 1.90], 16.4, 1.3, 5.9, "join", targets=[body])
    box(cmds, f"{pfx}_J3_Roof", [118.4, 25.5, 6.60], 16.4, 17.0, 1.2, "join", targets=[body])
    box(cmds, f"{pfx}_J3_WallBack", [118.4, 25.5, 3.70], 1.0, 17.0, 4.1, "join", targets=[body])
    # microSD slot opening (Z=[1.1..4.3], strictly inside FrontShell)
    box(cmds, f"{pfx}_Cut_J3_Slot", [131.5, 26.8, 1.1], 7.0, 14.4, 3.2, "cut", targets=[body])
    # Ergonomic finger scoop (Ø15.0 mm, Z=[-0.70..+6.60], 1.10 mm solid rim above Z_SPLIT!)
    cyl(cmds, f"{pfx}_Cut_J3_Scoop", [140.5, 34.0, -0.70], 15.0, 7.3, "cut", targets=[body])
    # Captive TPU flap recess seat (1.2 mm deep) + Ø2.2 mm tether pin hole
    box(cmds, f"{pfx}_Seat_J3_Flap", [135.8, 25.6, -1.00], 1.8, 16.8, 8.6, "cut", targets=[body])
    cyl(cmds, f"{pfx}_Tether_J3", [135.2, 24.3, 3.2], 2.2, 2.2, "cut", targets=[body], axis=[1, 0, 0])

    # --- J4 SH1.0 4P Bay for external RPM Pod v2.0 (north flank Y=87.6, X=101.5) ---
    # Tunnel walls X=[95.8..97.0] and [106.0..107.2], Y=[63.5..85.5], Z=[1.90..9.50] (0.49mm below QU1712B!)
    box(cmds, f"{pfx}_J4_WallW", [95.8, 63.5, 1.90], 1.2, 22.0, 7.6, "join", targets=[body])
    box(cmds, f"{pfx}_J4_WallE", [106.0, 63.5, 1.90], 1.2, 22.0, 7.6, "join", targets=[body])
    box(cmds, f"{pfx}_J4_Roof", [95.8, 63.5, 8.50], 11.4, 22.0, 1.0, "join", targets=[body])
    # Port opening (100% inside FrontShell, 3.2 mm above Z_SPLIT!) + captive TPU plug seat
    box(cmds, f"{pfx}_Cut_J4_Open", [97.5, 83.5, 1.4], 8.0, 5.5, 4.8, "cut", targets=[body])
    box(cmds, f"{pfx}_Seat_J4_Plug", [96.3, 86.4, 0.5], 10.4, 1.8, 6.6, "cut", targets=[body])

    appearance(cmds, [body], "#20252c")
    hide_construction(cmds)


# ============================================================================
# PART 02: REAR SHELL (R3.5 wing fillet, 3-section lofted pod, IP54+ O-ring,
#          compliant U2/U6 gap-pad pockets, optional flush aluminum heat-slug)
# ============================================================================


def build_rear_shell(cmds: list[dict[str, Any]], pfx: str = "RS", body: str = "RearShell") -> None:
    # 1. Outer rear wing (Z_WING_OUTER .. Z_SPLIT = -7.00 .. -1.80) + compound R=3.5 mm bottom fillet
    extrude_rounded_rect(
        cmds,
        f"{pfx}_Wing",
        [OUTER_X0, OUTER_Y0],
        [OUTER_X1, OUTER_Y1],
        "R_CORNER",
        "Z_WING_OUTER",
        "Z_SPLIT - Z_WING_OUTER",
        "new",
        body_name=body,
    )
    cmds.append(cmd("solid.fillet", {"faces": [[66.0, 42.0, -7.0]], "radius": 3.5, "name": f"{pfx}_WingFillet"}))

    # 2. Smoothly 3-section lofted 21700 battery pod (tangent flare, NO abrupt rectangular block!)
    loft_rounded_rects(
        cmds,
        f"{pfx}_PodOuter",
        [
            ([14.0, 9.4], [124.0, 42.8], 7.5, "Z_WING_OUTER + 0.2 mm"),
            ([16.4, 9.9], [121.6, 42.4], 6.5, -12.0),
            ([18.0, 10.4], [119.5, 42.0], 5.5, "Z_REAR_OUTER"),
        ],
        "join",
        targets=[body],
    )
    cmds.append(cmd("solid.fillet", {"faces": [[68.0, 26.0, -25.3]], "radius": 2.2, "name": f"{pfx}_PodEndFillet"}))

    # 3. IP54+ perimeter shadow groove (0.40 mm deep, Z=[-2.10..-1.80]) + 1.55 mm O-ring groove (Z=[-3.60..-1.80])
    extrude_rounded_ring(cmds, f"{pfx}_Shadow", -0.1, 0.40, "Z_SPLIT - 0.30 mm", 0.40, "cut", targets=[body])
    extrude_rounded_ring(cmds, f"{pfx}_ORingGroove", 1.15, 2.70, "Z_SPLIT - 1.80 mm", 1.90, "cut", targets=[body])

    # 4. Hollow interior wing cavity (above -3.60 leaves inner lip d=3.60 below PCB; below -3.60 uses d=3.50 for >=2mm fillet wall!)
    extrude_rounded_rect(
        cmds,
        f"{pfx}_CavWingHi",
        [OUTER_X0 + 3.60, OUTER_Y0 + 3.60],
        [OUTER_X1 - 3.60, OUTER_Y1 - 3.60],
        R_CORNER - 3.60,
        "Z_WING_INNER",
        "Z_SPLIT - Z_WING_INNER + 0.5 mm",
        "cut",
        targets=[body],
    )

    # 5. Hollow 3-section lofted battery pod interior (Z_REAR_INNER .. Z_WING_INNER + 1.0)
    loft_rounded_rects(
        cmds,
        f"{pfx}_CavPod",
        [
            ([17.0, 11.6], [121.0, 40.6], 5.5, "Z_WING_INNER + 1.0 mm"),
            ([19.4, 11.8], [118.8, 40.2], 5.0, -12.0),
            ([21.4, 12.4], [117.0, 39.6], 4.5, "Z_REAR_INNER"),
        ],
        "cut",
        targets=[body],
    )

    # 6. 4x M3 standoffs on rear wing deck
    for hid, hx, hy in M3_HOLES:
        cyl(cmds, f"{pfx}_Foot_{hid}", [hx, hy, "Z_WING_INNER - 0.1 mm"], "M3_FOOT_OD", 2.2, "join", targets=[body])
        cyl(cmds, f"{pfx}_Standoff_{hid}", [hx, hy, "Z_WING_INNER - 0.1 mm"], "M3_BOSS_OD", "REAR_WING_DEPTH + 0.1 mm", "join", targets=[body])

    # 7. Corner PCB ledge supports (clear of U1 keepout X=[10..58.5], Y>=62.2 & J2 bay)
    for lid, lx, ly, lw, lh in [
        ("BL", 2.5, 0.2, 7.0, 2.3),
        ("BR", 122.5, 0.2, 7.0, 2.3),
        ("TL", 2.5, 65.5, 6.5, 2.5),
        ("TR", 126.2, 62.0, 5.3, 4.5),
    ]:
        box(cmds, f"{pfx}_Ledge_{lid}", [lx, ly, "Z_WING_INNER - 0.1 mm"], lw, lh, "REAR_WING_DEPTH + 0.1 mm", "join", targets=[body])

    # 8. Audit #4: Compliant U2 & U6 silicone gap-pad pockets (1.5-2.0 mm, NO rigid top clamp!)
    #    Centered at (46.5, 8.2) & (66.5, 8.2), >= 4.7 mm from PCB south edge, >= 2.0 mm from RT1 channel
    for tname, tx in [("U2", 46.5), ("U6", 66.5)]:
        box(
            cmds,
            f"{pfx}_TpadPed_{tname}",
            [tx - 4.4, 4.7, "Z_WING_INNER - 0.1 mm"],
            8.8,
            7.0,
            "REAR_WING_DEPTH - THERMAL_PAD_T + 0.1 mm",
            "join",
            targets=[body],
        )
        # 0.50 mm tall x 0.60 mm wide retaining lip forming a pocket around the 7.6 x 5.8 gap pad
        box(cmds, f"{pfx}_TpadLipS_{tname}", [tx - 4.4, 4.7, "-THERMAL_PAD_T"], 8.8, 0.5, 0.5, "join", targets=[body])
        box(cmds, f"{pfx}_TpadLipN_{tname}", [tx - 4.4, 11.2, "-THERMAL_PAD_T"], 8.8, 0.5, 0.5, "join", targets=[body])
        box(cmds, f"{pfx}_TpadLipW_{tname}", [tx - 4.4, 4.7, "-THERMAL_PAD_T"], 0.6, 7.0, 0.5, "join", targets=[body])
        box(cmds, f"{pfx}_TpadLipE_{tname}", [tx + 3.8, 4.7, "-THERMAL_PAD_T"], 0.6, 7.0, 0.5, "join", targets=[body])

    # 8b. Optional flush rear aluminum heat-slug pocket (1.20 mm deep, watertight, 54.6 mm from U1 keepout!)
    extrude_rounded_rect(
        cmds,
        f"{pfx}_HeatSlugPocket",
        [41.5, 2.0],
        [71.5, 7.6],
        1.8,
        "Z_WING_OUTER - 0.2 mm",
        1.4,
        "cut",
        targets=[body],
    )

    # 9. RT1 103AT-2 wire channel (3.0 mm zero-pinch trough leading into 21700 pod)
    box(cmds, f"{pfx}_RT1_Boss", [51.0, 9.0, -9.0], 6.0, 3.0, "Z_WING_INNER + 0.5 mm - (-9.0 mm)", "join", targets=[body])
    box(cmds, f"{pfx}_RT1_Ch", ["54.0 mm - RT1_CH_W / 2", 9.6, -7.5], "RT1_CH_W", 4.5, 8.0, "cut", targets=[body])

    # 10. QU1712B retention posts (push 1.50 mm EPDM foam against QU1712B underside; clear of PCB, J4, coax!)
    box(cmds, f"{pfx}_QUPost_L", [107.8, 73.0, "Z_WING_INNER - 0.1 mm"], 2.2, 9.5, "Z_PATCH_BOT - PATCH_FOAM_T - (Z_WING_INNER - 0.1 mm)", "join", targets=[body])
    box(cmds, f"{pfx}_QUPost_R", [115.5, 70.5, "Z_WING_INNER - 0.1 mm"], 4.0, 12.0, "Z_PATCH_BOT - PATCH_FOAM_T - (Z_WING_INNER - 0.1 mm)", "join", targets=[body])

    # 11. Molded direct-coax U-clip saddle (north of PCB Y=68.0, cradles Ø2.6mm coax at X=112.5, Z=3.05)
    box(cmds, f"{pfx}_CoaxClip", [110.0, 68.8, "Z_WING_INNER - 0.1 mm"], 5.0, 2.4, "4.2 mm - (Z_WING_INNER - 0.1 mm)", "join", targets=[body])
    box(cmds, f"{pfx}_CoaxSlot", [111.1, 68.4, 1.65], 2.8, 3.2, 3.0, "cut", targets=[body])

    # 12. BatteryDoor 4x M3 brass-insert bosses (anchored to pod walls, clear of J5 -15.6 by 1.2 mm)
    for bid, bx, by in BATTERY_DOOR_M3:
        cyl(cmds, f"{pfx}_DoorBoss_{bid}", [bx, by, "Z_REAR_INNER - 0.1 mm"], 6.4, 5.7, "join", targets=[body])
        if bx < 66.0:
            box(cmds, f"{pfx}_DoorWeb_{bid}", [20.5, by - 2.6, "Z_REAR_INNER - 0.1 mm"], 6.0, 5.2, 5.7, "join", targets=[body])
        else:
            box(cmds, f"{pfx}_DoorWeb_{bid}", [109.5, by - 2.6, "Z_REAR_INNER - 0.1 mm"], 8.5, 5.2, 5.7, "join", targets=[body])

    # 13. BR1220 coin-cell door latch boss at (58.2, 52.0)
    cyl(cmds, f"{pfx}_Br1220Boss", [58.2, 52.0, "Z_WING_INNER - 0.1 mm"], 6.2, 4.6, "join", targets=[body])

    # 14. 4x M3 brass-insert bosses for sculpted bolt-on M8Saddle (unobstructed Br1220Door!)
    for sid, sx, sy in SADDLE_MOUNTS:
        cyl(cmds, f"{pfx}_SadBoss_{sid}", [sx, sy, "Z_WING_INNER - 0.1 mm"], 7.4, 4.7, "join", targets=[body])
        cyl(cmds, f"{pfx}_SadIns_{sid}", [sx, sy, "Z_WING_OUTER - 0.1 mm"], "M3_INSERT_DIA", 4.5, "cut", targets=[body])

    # 15. M3 through-holes + rear counterbores
    for hid, hx, hy in M3_HOLES:
        cyl(cmds, f"{pfx}_M3Clr_{hid}", [hx, hy, "Z_WING_OUTER - 0.6 mm"], "M3_CLEAR_DIA", "REAR_WALL + REAR_WING_DEPTH + 1.2 mm", "cut", targets=[body])
        cyl(cmds, f"{pfx}_M3CB_{hid}", [hx, hy, "Z_WING_OUTER - 0.4 mm"], "M3_CB_DIA", 3.2, "cut", targets=[body])

    # 16. BatteryDoor opening, L-notched 2.80 mm rabbet, and 4x M3 brass insert bores
    extrude_rect(cmds, f"{pfx}_DoorOpen", [31.5, 14.4], [105.6, 38.4], "Z_REAR_OUTER - 0.6 mm", "REAR_POD_WALL + 1.2 mm", "cut", targets=[body])
    extrude_poly(cmds, f"{pfx}_DoorRabbet", RABBET_POLY, "Z_REAR_OUTER - 0.4 mm", "DOOR_RABBET_D + 0.4 mm", "cut", targets=[body])
    for bid, bx, by in BATTERY_DOOR_M3:
        cyl(cmds, f"{pfx}_DoorIns_{bid}", [bx, by, "Z_REAR_OUTER + DOOR_RABBET_D - 0.1 mm"], "M3_INSERT_DIA", 4.5, "cut", targets=[body])

    # 17. BR1220 coin-cell door opening, flush 1.0 mm rabbet & M3 insert bore (100% clear of pod!)
    extrude_rect(cmds, f"{pfx}_Br1220Open", [61.0, 45.0], [79.0, 59.5], "Z_WING_OUTER - 0.6 mm", "REAR_WALL + 1.2 mm", "cut", targets=[body])
    extrude_rect(cmds, f"{pfx}_Br1220Rabbet", [56.2, 43.8], [80.5, 60.7], "Z_WING_OUTER - 0.4 mm", "BR_RABBET_D + 0.4 mm", "cut", targets=[body])
    cyl(cmds, f"{pfx}_Br1220Ins", [58.2, 52.0, "Z_WING_OUTER + BR_RABBET_D - 0.1 mm"], "M3_INSERT_DIA", 4.3, "cut", targets=[body])

    # 18. 3x BZ1 buzzer acoustic vent slots centered at exact (112.0, 14.5)
    for idx, bx in enumerate(BZ1_SLOTS_X, 1):
        box(cmds, f"{pfx}_BZSlot_{idx}", [bx - 0.6, 12.6, "Z_REAR_OUTER - 0.6 mm"], 1.2, 3.8, "REAR_POD_WALL + 1.2 mm", "cut", targets=[body])

    appearance(cmds, [body], "#293039")
    hide_construction(cmds)


# ============================================================================
# PART 02B: SCULPTED X-FRAME M8 SADDLE (R >= 3.0 mm root gussets, lightened legs)
# ============================================================================


def build_m8_saddle(cmds: list[dict[str, Any]], pfx: str = "MS", body: str = "M8Saddle") -> None:
    z_bot = "Z_REAR_OUTER - SADDLE_GAP - SADDLE_ARCH_T"
    hub_x, hub_y = 66.0, 27.5

    # 1. Central CoG M8 hub (Ø24.0 mm -> 4.38 mm radial wall around 13.2 mm AF hex corners!)
    cyl(cmds, f"{pfx}_Hub", [hub_x, hub_y, z_bot], "M8_BOSS_OD", "SADDLE_ARCH_T", "new", body_name=body)

    # 2. 4x sculpted radial arms connecting central hub cleanly to the 4 corner pads (unobstructed Br1220Door!)
    for sid, sx, sy in SADDLE_MOUNTS:
        dx, dy = sx - hub_x, sy - hub_y
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        w_hub, w_leg = 5.0, 4.6
        pts = [
            [round(hub_x + nx * w_hub, 4), round(hub_y + ny * w_hub, 4)],
            [round(hub_x - nx * w_hub, 4), round(hub_y - ny * w_hub, 4)],
            [round(sx - nx * w_leg, 4), round(sy - ny * w_leg, 4)],
            [round(sx + nx * w_leg, 4), round(sy + ny * w_leg, 4)],
        ]
        extrude_poly(cmds, f"{pfx}_Arm_{sid}", pts, z_bot, "SADDLE_ARCH_T", "join", targets=[body])

        # Lightening pocket cut on the broad flat face of each radial arm (saves mass, motorsport truss look!)
        p1x, p1y = hub_x + ux * 14.5, hub_y + uy * 14.5
        p2x, p2y = hub_x + ux * (L - 8.5), hub_y + uy * (L - 8.5)
        lpts = [
            [round(p1x + nx * 1.9, 4), round(p1y + ny * 1.9, 4)],
            [round(p1x - nx * 1.9, 4), round(p1y - ny * 1.9, 4)],
            [round(p2x - nx * 1.2, 4), round(p2y - ny * 1.2, 4)],
            [round(p2x + nx * 1.2, 4), round(p2y + ny * 1.2, 4)],
        ]
        extrude_poly(cmds, f"{pfx}_Pocket_{sid}", lpts, f"{z_bot} + 2.2 mm", 3.2, "cut", targets=[body])

        # Concentric Ø11.0 mm base boss on arch deck + Ø9.2 mm vertical mounting leg
        cyl(cmds, f"{pfx}_LegPad_{sid}", [sx, sy, z_bot], 11.0, "SADDLE_ARCH_T", "join", targets=[body])
        cyl(
            cmds,
            f"{pfx}_Leg_{sid}",
            [sx, sy, z_bot],
            9.2,
            f"Z_WING_OUTER - 0.05 mm - ({z_bot})",
            "join",
            targets=[body],
        )

        # Arm-aligned concave R = 3.5 mm (>= 3.0 mm) structural gusset rib (4.6 mm thick, zero overhang!)
        # Parametric Z sits in the sketch plane origin so local arc endpoints stay exact and rebuild with CELL_BAY_DEPTH.
        gsk = f"{pfx}_Gus_{sid}_Sk"
        cmds.append(
            cmd(
                "sketch.create",
                {
                    "plane": {
                        "origin": [round(sx - nx * 2.3, 6), round(sy - ny * 2.3, 6), "Z_REAR_OUTER - SADDLE_GAP"],
                        "x_dir": [round(-ux, 8), round(-uy, 8), 0.0],
                        "y_dir": [0.0, 0.0, 1.0],
                    },
                    "name": gsk,
                },
            )
        )
        cmds.append(cmd("sketch.line", {"points": [[3.8, -0.3], [8.0, -0.3], [8.0, 0.0]], "sketch": gsk}))
        cmds.append(
            cmd(
                "sketch.arc.center_point",
                {"center": [8.0, 3.5], "start": [4.5, 3.5], "end": [8.0, 0.0], "sketch": gsk},
            )
        )
        cmds.append(cmd("sketch.line", {"points": [[4.5, 3.5], [3.8, 3.5], [3.8, -0.3]], "sketch": gsk}))
        cmds.append(cmd("sketch.finish", {}))
        cmds.append(
            cmd(
                "solid.extrude",
                {
                    "sketch": gsk,
                    "distance": 4.6,
                    "operation": "join",
                    "targets": [body],
                    "name": f"{pfx}_RootGusset_{sid}",
                },
            )
        )

        # M3 through-clearance hole + socket-head counterbore
        cyl(cmds, f"{pfx}_M3Clr_{sid}", [sx, sy, f"{z_bot} - 0.5 mm"], "M3_CLEAR_DIA", f"Z_WING_OUTER - ({z_bot}) + 1.0 mm", "cut", targets=[body])
        cyl(cmds, f"{pfx}_M3CB_{sid}", [sx, sy, f"{z_bot} - 0.4 mm"], "M3_CB_DIA", 19.6, "cut", targets=[body])

    # 3. M8 clearance bore + captive DIN 934 hex nut pocket on door-facing side
    cyl(cmds, f"{pfx}_M8Bore", [hub_x, hub_y, f"{z_bot} - 0.5 mm"], "M8_HOLE_DIA", "SADDLE_ARCH_T + 1.0 mm", "cut", targets=[body])
    hex_r = 13.2 / math.sqrt(3.0)
    hex_pts = [
        [round(hub_x + hex_r * math.cos(math.radians(60 * k)), 4),
         round(hub_y + hex_r * math.sin(math.radians(60 * k)), 4)]
        for k in range(6)
    ]
    extrude_poly(cmds, f"{pfx}_M8Hex", hex_pts, "Z_REAR_OUTER - SADDLE_GAP - 3.5 mm", 4.0, "cut", targets=[body])

    appearance(cmds, [body], "#3a4450")
    hide_construction(cmds)


# ============================================================================
# PART 03: BATTERY DOOR (2.20 mm solid M3 flange + 1.00 mm Poron pad recess)
# ============================================================================


def build_battery_door(cmds: list[dict[str, Any]], pfx: str = "BD", body: str = "BatteryDoor") -> None:
    # L-notched flush flange plate (DOOR_RABBET_D = 2.80 mm -> 2.20 mm solid after 0.60 mm M3 recess!)
    extrude_poly(cmds, f"{pfx}_Plate", DOOR_PLATE_POLY_EXPR, "Z_REAR_OUTER", "DOOR_RABBET_D", "new", body_name=body)
    # Inner plug rising to Z_REAR_INNER = -22.30 mm (total central wall = 3.00 mm)
    box(
        cmds,
        f"{pfx}_Plug",
        ["31.5 mm + DOOR_CLEAR", "14.4 mm + DOOR_CLEAR", "Z_REAR_OUTER + DOOR_RABBET_D"],
        "74.1 mm - 2 * DOOR_CLEAR",
        "24.0 mm - 2 * DOOR_CLEAR",
        "REAR_POD_WALL - DOOR_RABBET_D",
        "join",
        targets=[body],
    )
    # 1.00 mm deep Poron/silicone vibration-pad recess centered under 21700 cell (2.00 mm solid wall remaining!)
    box(
        cmds,
        f"{pfx}_PoronRecess",
        [36.0, 16.9, "Z_REAR_INNER - PORON_RECESS_D"],
        68.0,
        19.0,
        "PORON_RECESS_D + 0.3 mm",
        "cut",
        targets=[body],
    )
    # 4x M3 clearance holes + shallow 0.60 mm head recess (2.20 mm solid flange >= 2.0 mm!)
    for bid, bx, by in BATTERY_DOOR_M3:
        cyl(cmds, f"{pfx}_M3Clr_{bid}", [bx, by, "Z_REAR_OUTER - 0.4 mm"], "M3_CLEAR_DIA", "DOOR_RABBET_D + 0.8 mm", "cut", targets=[body])
        cyl(cmds, f"{pfx}_M3CB_{bid}", [bx, by, "Z_REAR_OUTER - 0.05 mm"], 6.0, 0.65, "cut", targets=[body])
    appearance(cmds, [body], "#d95b26")
    hide_construction(cmds)


# ============================================================================
# PART 03B: BR1220 COIN-CELL DOOR (clear unobstructed access over BT1 70, 52)
# ============================================================================


def build_br1220_door(cmds: list[dict[str, Any]], pfx: str = "BR", body: str = "Br1220Door") -> None:
    extrude_rect(
        cmds,
        f"{pfx}_Plate",
        ["56.2 mm + DOOR_CLEAR", "43.8 mm + DOOR_CLEAR"],
        ["80.5 mm - DOOR_CLEAR", "60.7 mm - DOOR_CLEAR"],
        "Z_WING_OUTER",
        "BR_RABBET_D",
        "new",
        body_name=body,
    )
    box(
        cmds,
        f"{pfx}_Plug",
        ["61.0 mm + DOOR_CLEAR", "45.0 mm + DOOR_CLEAR", "Z_WING_OUTER + BR_RABBET_D"],
        "18.0 mm - 2 * DOOR_CLEAR",
        "14.5 mm - 2 * DOOR_CLEAR",
        "REAR_WALL - BR_RABBET_D",
        "join",
        targets=[body],
    )
    for idx, (ty0, ty1) in enumerate([(47.0, 50.2), (54.2, 57.4)], 1):
        box(cmds, f"{pfx}_TabRiser_{idx}", [78.5, ty0, "Z_WING_INNER - 0.2 mm"], 0.5, ty1 - ty0, 1.4, "join", targets=[body])
        box(cmds, f"{pfx}_Tab_{idx}", [78.75, ty0, "Z_WING_INNER"], 2.45, ty1 - ty0, 1.2, "join", targets=[body])
    cyl(cmds, f"{pfx}_M3Clr", [58.2, 52.0, "Z_WING_OUTER - 0.4 mm"], "M3_CLEAR_DIA", "BR_RABBET_D + 0.8 mm", "cut", targets=[body])
    cyl(cmds, f"{pfx}_M3CB", [58.2, 52.0, "Z_WING_OUTER - 0.05 mm"], 6.0, 0.65, "cut", targets=[body])
    appearance(cmds, [body], "#d95b26")
    hide_construction(cmds)


# ============================================================================
# PART 03C: OPTIONAL FLUSH REAR ALUMINUM HEAT SLUG (far outside U1 keepout!)
# ============================================================================


def build_heat_slug(cmds: list[dict[str, Any]], pfx: str = "HS", body: str = "HeatSlug_Al") -> None:
    extrude_rounded_rect(
        cmds,
        f"{pfx}_Body",
        [41.7, 2.2],
        [71.3, 7.4],
        1.6,
        "Z_WING_OUTER + 0.02 mm",
        1.16,
        "new",
        body_name=body,
    )
    appearance(cmds, [body], "#b8c2cc")
    hide_construction(cmds)


# ============================================================================
# PART 04: LED DIFFUSER (flat 0.80 mm clear plate only, zero baffle walls!)
# ============================================================================


def build_led_diffuser(cmds: list[dict[str, Any]], pfx: str = "LD", body: str = "LedDiffuser") -> None:
    extrude_rect(
        cmds,
        f"{pfx}_Plate",
        ["LED_ROW_X - LED_SLOT_W / 2 + DIFF_CLEAR", "LED_ROW_Y - LED_SLOT_H / 2 + DIFF_CLEAR"],
        ["LED_ROW_X + LED_SLOT_W / 2 - DIFF_CLEAR", "LED_ROW_Y + LED_SLOT_H / 2 - DIFF_CLEAR"],
        "Z_FRONT_OUTER - DIFF_PLATE_T",
        "DIFF_PLATE_T",
        "new",
        body_name=body,
    )
    appearance(cmds, [body], "#e4f4fc")
    hide_construction(cmds)


# ============================================================================
# PART 04B: HIGH-CONTRAST GEGAZ 2-COLOR FLUSH INSERT EMBLEM
# ============================================================================


def build_gegaz_logo(cmds: list[dict[str, Any]], pfx: str = "GL") -> list[str]:
    # Dark satin carrier plate (0.28 mm thick, 0.20 mm radial clearance inside FrontShell 0.60 mm pocket)
    extrude_rounded_rect(
        cmds,
        f"{pfx}_Carrier",
        [19.2, 60.47],
        [54.8, 66.07],
        1.4,
        "Z_FRONT_OUTER - LOGO_DEPTH + 0.02 mm",
        0.28,
        "new",
        body_name="GegazLogo_Base",
    )
    appearance(cmds, ["GegazLogo_Base"], "#11151b")

    # Crisp motorsport white bold GEGAZ letters flush with bezel top (exact zero overlap on top of Base)
    sk = f"{pfx}_Text_Sk"
    cmds.append(cmd("sketch.create", {"plane": "XY", "offset": "Z_FRONT_OUTER - LOGO_DEPTH + 0.30 mm", "name": sk}))
    cmds.append(
        cmd(
            "sketch.text",
            {
                "text": "GEGAZ",
                "at": [37.0, 63.27],
                "height": "4.2 mm",
                "bold": True,
                "align": "center",
                "vertical_align": "middle",
                "letter_spacing": "0.9 mm",
                "sketch": sk,
            },
        )
    )
    cmds.append(cmd("sketch.finish", {}))
    cmds.append(
        cmd(
            "solid.extrude",
            {
                "sketch": sk,
                "distance": "LOGO_DEPTH - 0.30 mm",
                "operation": "new",
                "body_name": "GegazLogo_Text",
                "name": f"{pfx}_Text_Ex",
            },
        )
    )
    appearance(cmds, ["GegazLogo_Text"], "#f4f6f9")
    hide_construction(cmds)
    # Return all 6 bodies (1 carrier + 5 extruded letter solids) so exploded view moves GEGAZ together
    return [
        "GegazLogo_Base",
        "GegazLogo_Text",
        "GegazLogo_Text (2)",
        "GegazLogo_Text (3)",
        "GegazLogo_Text (4)",
        "GegazLogo_Text (5)",
    ]


# ============================================================================
# PART 05: GLOVE-FRIENDLY BUTTON CAPS x4 (Ø9.2 mm proud chamfered rim + 0.35 mm pre-travel)
# ============================================================================


def build_button_caps(cmds: list[dict[str, Any]], pfx: str = "BC") -> list[str]:
    names: list[str] = []
    for sid, sx, sy in BUTTONS:
        body = f"ButtonCap_{sid}"
        names.append(body)
        # Main Ø9.2 mm head (starts at Z_FRONT_INNER + 0.70 mm for positive over-travel shoulder!)
        cyl(
            cmds,
            f"{pfx}_Cap_{sid}",
            [sx, sy, "Z_FRONT_INNER + 0.70 mm"],
            "BTN_CAP_DIA",
            "FRONT_WALL + BTN_PROTRUDE - 1.30 mm",
            "new",
            body_name=body,
        )
        # Proud 0.60 mm chamfered tactile rim for thick karting gloves (Ø9.2 -> Ø8.0)
        loft_circles(
            cmds,
            f"{pfx}_CapRim_{sid}",
            [sx, sy],
            "BTN_CAP_DIA",
            "Z_FRONT_OUTER + BTN_PROTRUDE - 0.60 mm",
            "BTN_CAP_DIA - 1.2 mm",
            "Z_FRONT_OUTER + BTN_PROTRUDE",
            "join",
            targets=[body],
        )
        # Subtle recessed tactile center dish (0.35 mm deep, Ø6.2 mm)
        cyl(
            cmds,
            f"{pfx}_CapDish_{sid}",
            [sx, sy, "Z_FRONT_OUTER + BTN_PROTRUDE - 0.35 mm"],
            6.2,
            0.5,
            "cut",
            targets=[body],
        )
        # Guided Ø3.80 mm shaft inside 8.0 mm sleeve
        cyl(
            cmds,
            f"{pfx}_Shaft_{sid}",
            [sx, sy, "Z_FRONT_INNER - BTN_GUIDE_DEPTH - 0.5 mm"],
            "BTN_SHAFT_DIA",
            "BTN_GUIDE_DEPTH + 1.3 mm",
            "join",
            targets=[body],
        )
        cyl(
            cmds,
            f"{pfx}_Neck_{sid}",
            [sx, sy, "Z_FRONT_INNER - BTN_GUIDE_DEPTH - 1.6 mm"],
            3.0,
            1.15,
            "join",
            targets=[body],
        )
        # Plunger stem stopping EXACTLY 0.35 mm above SW1-SW4 tact switches (axial pre-travel!)
        cyl(
            cmds,
            f"{pfx}_Stem_{sid}",
            [sx, sy, "PCB_T + SW_HEIGHT + BTN_PRETRAVEL"],
            "BTN_SHAFT_DIA",
            "Z_FRONT_INNER - BTN_GUIDE_DEPTH - 1.55 mm - (PCB_T + SW_HEIGHT + BTN_PRETRAVEL)",
            "join",
            targets=[body],
        )
    appearance(cmds, names, "#d93829")
    hide_construction(cmds)
    return names


# ============================================================================
# PART 05B: CAPTIVE TPU SEALS & 1.5 mm PERIMETER O-RING
# ============================================================================


def build_tpu_seals(cmds: list[dict[str, Any]], pfx: str = "TP") -> list[str]:
    names: list[str] = []
    # Captive TPU flap for J1 USB-C (seats flush in -5.0..-3.8 mm recess with 0.2 mm gap)
    box(cmds, f"{pfx}_Flap_J1", [-4.95, 25.95, -0.85], 1.1, 16.1, 9.1, "new", body_name="TpuFlap_J1")
    appearance(cmds, ["TpuFlap_J1"], "#e06d1f")
    names.append("TpuFlap_J1")

    # Captive TPU flap for J3 microSD
    box(cmds, f"{pfx}_Flap_J3", [135.85, 25.85, -0.75], 1.1, 16.3, 8.1, "new", body_name="TpuFlap_J3")
    appearance(cmds, ["TpuFlap_J3"], "#e06d1f")
    names.append("TpuFlap_J3")

    # Captive TPU plug for J4 SH1.0 4P (external RPM Pod v2.0 port)
    box(cmds, f"{pfx}_Plug_J4", [96.55, 86.45, 0.75], 9.9, 1.1, 6.1, "new", body_name="TpuPlug_J4")
    appearance(cmds, ["TpuPlug_J4"], "#e06d1f")
    names.append("TpuPlug_J4")

    # 360° Ø1.5 mm compressed TPU O-ring cord inside RearShell groove (d=[1.20..2.65], Z=[-3.56..-2.44])
    extrude_rounded_ring(cmds, f"{pfx}_ORing", 1.20, 2.65, "Z_SPLIT - 1.76 mm", 1.12, "new", body_name="O_Ring_TPU")
    appearance(cmds, ["O_Ring_TPU"], "#15b5a8")
    names.append("O_Ring_TPU")

    hide_construction(cmds)
    return names


# ============================================================================
# PART 06: TEST-FIT JIG (2.0 mm fast check print for v2.4 silhouette)
# ============================================================================


def build_test_fit_jig(cmds: list[dict[str, Any]], pfx: str = "TJ", body: str = "TestFitJig") -> None:
    extrude_rounded_rect(cmds, f"{pfx}_Plate", [OUTER_X0, OUTER_Y0], [OUTER_X1, OUTER_Y1], "R_CORNER", 0.0, "JIG_T", "new", body_name=body)
    for hid, hx, hy in M3_HOLES:
        cyl(cmds, f"{pfx}_M3_{hid}", [hx, hy, -0.5], "M3_CLEAR_DIA", "JIG_T + 1.0 mm", "cut", targets=[body])
    for idx, (px, py) in enumerate(J5_PEGS, 1):
        cyl(cmds, f"{pfx}_Peg_{idx}", [px, py, -0.5], 4.2, "JIG_T + 1.0 mm", "cut", targets=[body])
    for sid, sx, sy in BUTTONS:
        cyl(cmds, f"{pfx}_Btn_{sid}", [sx, sy, -0.5], "BTN_HOLE_DIA", "JIG_T + 1.0 mm", "cut", targets=[body])
    extrude_rect(cmds, f"{pfx}_LED", ["LED_ROW_X - LED_SLOT_W / 2", "LED_ROW_Y - LED_SLOT_H / 2"], ["LED_ROW_X + LED_SLOT_W / 2", "LED_ROW_Y + LED_SLOT_H / 2"], -0.5, "JIG_T + 1.0 mm", "cut", targets=[body])
    extrude_rounded_rect(cmds, f"{pfx}_Logo", [19.0, 60.27], [55.0, 66.27], 1.6, -0.5, "JIG_T + 1.0 mm", "cut", targets=[body])
    extrude_rounded_rect(cmds, f"{pfx}_AntNotch", [24.5, 62.3], [44.5, 69.5], 1.35, -0.5, "JIG_T + 1.0 mm", "cut", targets=[body])
    extrude_rect(cmds, f"{pfx}_QU1712B", [QU_X0, QU_Y0], [QU_X1, QU_Y1], -0.5, "JIG_T + 1.0 mm", "cut", targets=[body])
    extrude_rect(cmds, f"{pfx}_BT1", [61.0, 45.0], [79.0, 59.5], -0.5, "JIG_T + 1.0 mm", "cut", targets=[body])
    cyl(cmds, f"{pfx}_BZ1", [112.0, 14.5, -0.5], 5.5, "JIG_T + 1.0 mm", "cut", targets=[body])
    box(cmds, f"{pfx}_J1", [-6.0, 26.9, -0.5], 7.0, 14.2, "JIG_T + 1.0 mm", "cut", targets=[body])
    box(cmds, f"{pfx}_J3", [131.5, 26.8, -0.5], 7.0, 14.4, "JIG_T + 1.0 mm", "cut", targets=[body])
    box(cmds, f"{pfx}_J2", [109.5, 63.0, -0.5], 6.0, 5.5, "JIG_T + 1.0 mm", "cut", targets=[body])
    box(cmds, f"{pfx}_J4", [97.5, 61.5, -0.5], 8.0, 6.0, "JIG_T + 1.0 mm", "cut", targets=[body])
    appearance(cmds, [body], "#3b82b6")
    hide_construction(cmds)


# ============================================================================
# INTERNAL QUESCAN QU1712B DIRECT-COAX, RTV RELIEF, FOAM, PORON & GAP PADS
# ============================================================================


def build_gnss_and_thermal_hardware(cmds: list[dict[str, Any]], include_pads: bool = True) -> list[str]:
    names: list[str] = []

    # 1. QUESCAN QU1712B ceramic patch (25.0 x 25.0 x 4.0 mm, facing +Z under 1.30 mm radome!)
    box(cmds, "QU_Cer_B", [QU_X0, QU_Y0, "Z_PATCH_CEIL - 4.05 mm"], "PATCH_W", "PATCH_W", 4.0, "new", body_name="GNSS_QU1712B_Ceramic")
    appearance(cmds, ["GNSS_QU1712B_Ceramic"], "#e8dfc8")
    names.append("GNSS_QU1712B_Ceramic")

    # 2. QU1712B shielded LNA base (25.0 x 25.0 x 2.25 mm)
    box(cmds, "QU_Base_B", [QU_X0, QU_Y0, "Z_PATCH_CEIL - 6.32 mm"], "PATCH_W", "PATCH_W", 2.25, "new", body_name="GNSS_QU1712B_Base")
    appearance(cmds, ["GNSS_QU1712B_Base"], "#7d8792")
    names.append("GNSS_QU1712B_Base")

    # 3. 2x compressed EPDM retention foam pads on RearShell posts
    box(cmds, "QU_Foam_LB", [107.8, 73.0, "Z_PATCH_BOT - PATCH_FOAM_T + 0.05 mm"], 2.2, 9.5, "PATCH_FOAM_T - 0.1 mm", "new", body_name="GNSS_Foam_L")
    box(cmds, "QU_Foam_RB", [115.5, 70.5, "Z_PATCH_BOT - PATCH_FOAM_T + 0.05 mm"], 4.0, 12.0, "PATCH_FOAM_T - 0.1 mm", "new", body_name="GNSS_Foam_R")
    appearance(cmds, ["GNSS_Foam_L", "GNSS_Foam_R"], "#2e3440")
    names.extend(["GNSS_Foam_L", "GNSS_Foam_R"])

    # 4. RTV silicone strain-relief bead at J2 DNP pads (112.5, 65.2), bored around Ø2.6mm coax
    box(cmds, "RTV_Bead", [110.3, 65.0, 1.68], 4.4, 2.9, 2.8, "new", body_name="GNSS_RTV_Relief")
    cyl(cmds, "RTV_Bore", [112.5, 64.5, 3.05], 2.75, 4.0, "cut", targets=["GNSS_RTV_Relief"], axis=[0, 1, 0])
    appearance(cmds, ["GNSS_RTV_Relief"], "#6a737d")
    names.append("GNSS_RTV_Relief")

    # 5. Direct-coax RG174/RG316 (Ø2.6 mm) in YZ plane at X=112.5, R_min = 10.50 mm (>= 10.0 mm!)
    #    Single continuous C1-tangent pipe (straight +Y -> 62° R=10.5 arc -> parametric tail clearing QU1712B_Base)
    R = 10.5
    ang = math.radians(62.0)
    sin_a, cos_a = math.sin(ang), math.cos(ang)
    y_arc_end = R * sin_a        # unrounded so arc & line endpoints match exactly
    z_arc_end = -R * cos_a
    z_arc_abs = 13.55 + z_arc_end
    cmds.append(
        cmd(
            "sketch.create",
            {
                "plane": {"origin": [112.5, 69.5, 13.55], "x_dir": [0.0, 1.0, 0.0], "y_dir": [0.0, 0.0, 1.0]},
                "name": "CoaxPath_Sk",
            },
        )
    )
    cmds.append(cmd("sketch.line", {"points": [[-4.0, -R], [0.0, -R]], "sketch": "CoaxPath_Sk"}))
    cmds.append(cmd("sketch.arc.center_point", {"center": [0.0, 0.0], "start": [0.0, -R], "end": [y_arc_end, z_arc_end], "sketch": "CoaxPath_Sk"}))
    # Subtract 0.70 mm so the top outer edge of the Ø2.6 mm coax clears Z_PATCH_BOT cleanly at both J6=5.5 & J6=8.5
    tail_len = f"(Z_PATCH_BOT - 0.70 mm - {z_arc_abs:.6f} mm) / {sin_a:.8f}"
    cmds.append(
        cmd(
            "sketch.line",
            {
                "points": [
                    [y_arc_end, z_arc_end],
                    [f"{y_arc_end} mm + ({tail_len}) * {cos_a:.8f}", f"{z_arc_end} mm + ({tail_len}) * {sin_a:.8f}"],
                ],
                "sketch": "CoaxPath_Sk",
            },
        )
    )
    cmds.append(cmd("sketch.finish", {}))
    cmds.append(
        cmd(
            "solid.pipe",
            {
                "path_sketch": "CoaxPath_Sk",
                "path": ["l1", "a1", "l2"],
                "diameter": 2.6,
                "operation": "new",
                "body_name": "GNSS_Coax",
                "name": "CoaxPipe_Arc",
            },
        )
    )
    appearance(cmds, ["GNSS_Coax"], "#161a20")
    names.append("GNSS_Coax")

    # 6. Compliant silicone gap-pads under U2/U6 (1.5-2.0 mm) + 1.0 mm Poron 21700 cushion pad
    if include_pads:
        for bname, tx in [("ThermalPad_U2", 46.5), ("ThermalPad_U6", 66.5)]:
            box(
                cmds,
                f"{bname}_B",
                [tx - 3.6, 5.4, "-THERMAL_PAD_T + 0.02 mm"],
                7.2,
                5.6,
                "THERMAL_PAD_T - 0.04 mm",
                "new",
                body_name=bname,
            )
            names.append(bname)
        appearance(cmds, ["ThermalPad_U2", "ThermalPad_U6"], "#40b8c4")

        box(cmds, "PoronPad_B", [36.3, 17.2, "Z_REAR_INNER - PORON_RECESS_D + 0.03 mm"], 67.4, 18.4, "PORON_RECESS_D - 0.06 mm", "new", body_name="Battery_Poron_Pad")
        appearance(cmds, ["Battery_Poron_Pad"], "#343b45")
        names.append("Battery_Poron_Pad")

    hide_construction(cmds)
    return names


# ============================================================================
# 3D PCB MODEL (read-only Gerber GKO outline + cpl.csv; J2 is DNP flush pads!)
# ============================================================================


def build_pcb_3d(
    cmds: list[dict[str, Any]],
    cpl: dict[str, dict[str, Any]],
    gko: dict[str, float],
) -> list[dict[str, Any]]:
    prov: list[dict[str, Any]] = []

    def rec(ref: str, side: str, size_xyz: tuple[float, float, float], z0: float, source: str) -> None:
        r = cpl.get(ref, {})
        prov.append({
            "ref": ref,
            "x_mm": r.get("x"),
            "y_mm": r.get("y"),
            "side": side,
            "rot_deg": r.get("rot"),
            "size_xyz_mm": [round(v, 3) for v in size_xyz],
            "z_min_mm": round(z0, 3),
            "height_basis": source,
        })

    extrude_rounded_rect(cmds, "PCB_Base", [0.0, 0.0], ["PCB_W", "PCB_H"], "PCB_R", 0.0, "PCB_T", "new", body_name="PCB_Board")
    extrude_rounded_rect(cmds, "PCB_AntCut", [24.5, gko["ant_notch_min_y"]], [44.5, 70.5], 1.35, -0.5, "PCB_T + 1.0 mm", "cut", targets=["PCB_Board"])
    for hid, hx, hy in M3_HOLES:
        cyl(cmds, f"PCB_M3_{hid}", [hx, hy, -0.5], 3.2, "PCB_T + 1.0 mm", "cut", targets=["PCB_Board"])
    for idx, (px, py) in enumerate(J5_PEGS, 1):
        cyl(cmds, f"PCB_Peg_{idx}", [px, py, -0.5], 4.0, "PCB_T + 1.0 mm", "cut", targets=["PCB_Board"])
    appearance(cmds, ["PCB_Board"], "#145a3a")

    u1 = cpl["U1"]
    box(cmds, "U1_Shield", [u1["x"] - 9.0, u1["y"] - 9.1, -3.2], 18.0, 18.9, 3.2, "new", body_name="PCB_U1_ESP32")
    box(cmds, "U1_AntPCB", [u1["x"] - 9.0, 62.25, -0.8], 18.0, 6.635, 0.8, "join", targets=["PCB_U1_ESP32"])
    appearance(cmds, ["PCB_U1_ESP32"], "#9aa3ad")
    rec("U1", "B", (18.0, 25.485, 3.2), -3.2, "datasheet (C2913202: 18.0x25.5x3.2)")

    box(cmds, "MSP_PCB", [17.0, 2.2, "Z_MSP_BOT"], 98.0, 56.34, "MSP_PCB_T", "new", body_name="PCB_MSP3520_PCB")
    for hid, hx, hy in M3_HOLES:
        cyl(cmds, f"MSP_M3_{hid}", [hx, hy, "Z_MSP_BOT - 0.5 mm"], 3.2, "MSP_PCB_T + 1.0 mm", "cut", targets=["PCB_MSP3520_PCB"])
    appearance(cmds, ["PCB_MSP3520_PCB"], "#9e2424")
    box(cmds, "MSP_LCD", [24.0, 2.87, "Z_MSP_PCB_TOP"], 84.36, 55.0, "MSP_TOP_T - MSP_PCB_T", "new", body_name="PCB_MSP3520_Display")
    appearance(cmds, ["PCB_MSP3520_Display"], "#101824")
    box(cmds, "MSP_SD", [68.17, 37.94, "Z_MSP_BOT - 3.0 mm"], 29.36, 19.08, 3.0, "new", body_name="PCB_MSP3520_SD")
    appearance(cmds, ["PCB_MSP3520_SD"], "#a8b2bd")
    box(cmds, "MSP_Hdr", [17.73, 12.59, "Z_MSP_BOT - MSP_HDR_PLASTIC"], 2.54, 35.56, "MSP_HDR_PLASTIC", "new", body_name="PCB_MSP3520_Hdr")
    appearance(cmds, ["PCB_MSP3520_Hdr"], "#1f2328")
    prov.append({
        "ref": "MSP3520", "x_mm": 66.0, "y_mm": 30.37, "side": "T", "rot_deg": 90,
        "size_xyz_mm": [98.0, 56.34, 5.8], "z_min_mm": 9.64,
        "height_basis": "measured (build_msp3520_step.py / MSP3520_Size.pdf)",
    })

    j6 = cpl["J6"]
    box(cmds, "J6_Hdr", [j6["x"] - 1.27, j6["y"] - 17.78, "PCB_T"], 2.54, 35.56, "J6_HEIGHT", "new", body_name="PCB_J6")
    appearance(cmds, ["PCB_J6"], "#1f2328")
    rec("J6", "T", (2.54, 35.56, 5.5), 1.6, "parametric (5.5 mm primary / 8.5 mm variant)")

    for ref, sx, sy, sh, col, src in [
        ("U2", 4.0, 4.0, 0.75, "#252930", "datasheet (C468236 WQFN-24)"),
        ("U6", 4.0, 3.0, 0.90, "#252930", "datasheet (C15483 VSON-14)"),
        ("U4", 16.0, 12.2, 2.40, "#b0b8c0", "datasheet (C49652916 NEO-M9N)"),
        ("U5", 3.0, 2.5, 0.83, "#2b3038", "datasheet (C22461202 LSM6DSV32X)"),
        ("BZ1", 5.0, 5.5, 2.00, "#1e2228", "datasheet (C94598 MLT-5020)"),
    ]:
        c = cpl[ref]
        box(cmds, f"{ref}_Body", [c["x"] - sx / 2, c["y"] - sy / 2, "PCB_T"], sx, sy, sh, "new", body_name=f"PCB_{ref}")
        appearance(cmds, [f"PCB_{ref}"], col)
        rec(ref, "T", (sx, sy, sh), 1.6, src)

    for i in range(1, 6):
        ref = f"LED{i}"
        led = cpl[ref]
        col = "#22d45e" if i <= 2 else ("#f2c518" if i == 3 else "#f03528")
        box(cmds, f"{ref}_Body", [led["x"] - 1.75, led["y"] - 1.85, "PCB_T"], 3.5, 3.7, 1.10, "new", body_name=f"PCB_{ref}")
        appearance(cmds, [f"PCB_{ref}"], col)
        rec(ref, "T", (3.5, 3.7, 1.10), 1.6, "datasheet (C2886570 SK6812mini-012)")

    j5 = cpl["J5"]
    box(cmds, "J5_Body", [j5["x"] - 41.25, j5["y"] - 12.5, -15.6], 82.5, 25.0, 15.6, "new", body_name="PCB_J5_Holder")
    box(cmds, "J5_Tabs", [j5["x"] - 46.3, j5["y"] - 4.25, -1.2], 92.6, 8.5, 1.2, "join", targets=["PCB_J5_Holder"])
    cyl(cmds, "J5_CellCavity", [j5["x"] - 35.5, j5["y"], -11.5], 21.5, 71.0, "cut", targets=["PCB_J5_Holder"], axis=[1, 0, 0])
    appearance(cmds, ["PCB_J5_Holder"], "#1c2026")
    rec("J5", "B", (92.6, 25.0, 15.6), -15.6, "datasheet (C20606791 BH-21700-B1BJ001)")

    cyl(cmds, "Cell_21700", [j5["x"] - 35.1, j5["y"], -11.5], 21.2, 70.2, "new", body_name="PCB_Cell_21700", axis=[1, 0, 0])
    appearance(cmds, ["PCB_Cell_21700"], "#2566b0")
    prov.append({
        "ref": "CELL_21700", "x_mm": j5["x"], "y_mm": j5["y"], "side": "B", "rot_deg": 0,
        "size_xyz_mm": [70.2, 21.2, 21.2], "z_min_mm": -22.1,
        "height_basis": "standard unprotected flat-top 21700",
    })

    bt = cpl["BT1"]
    box(cmds, "BT1_Body", [bt["x"] - 8.0, bt["y"] - 6.75, -4.5], 16.0, 13.5, 4.5, "new", body_name="PCB_BT1")
    appearance(cmds, ["PCB_BT1"], "#78808c")
    rec("BT1", "B", (16.0, 13.5, 4.5), -4.5, "BAT-SMD_CR1220-2")

    for sid, _, _ in BUTTONS:
        sw = cpl[sid]
        box(cmds, f"{sid}_Body", [sw["x"] - 2.6, sw["y"] - 2.6, "PCB_T"], 5.2, 5.2, "SW_HEIGHT", "new", body_name=f"PCB_{sid}")
        appearance(cmds, [f"PCB_{sid}"], "#c9a838")
        rec(sid, "T", (5.2, 5.2, 1.5), 1.6, "TS-1187A-S16")

    j1 = cpl["J1"]
    box(cmds, "J1_Body", [0.2, j1["y"] - 4.47, "PCB_T"], 8.0, 8.94, 3.20, "new", body_name="PCB_J1_USBC")
    appearance(cmds, ["PCB_J1_USBC"], "#b8c0c8")
    rec("J1", "T", (8.0, 8.94, 3.20), 1.6, "USB-C 16P (C2765186)")

    # J2 is DNP! Model ONLY flush gold SMD solder pads for direct-coax soldering (NO SMA jack!)
    j2 = cpl["J2"]
    box(cmds, "J2_Pad", [j2["x"] - 2.6, j2["y"] - 2.2, "PCB_T"], 5.2, 4.4, 0.08, "new", body_name="PCB_J2_DNP_Pads")
    appearance(cmds, ["PCB_J2_DNP_Pads"], "#d4a83b")
    rec("J2", "T", (5.2, 4.4, 0.08), 1.6, "DNP flush gold SMD pads for QU1712B direct-coax solder")

    j3 = cpl["J3"]
    box(cmds, "J3_Body", [117.5, j3["y"] - 7.0, "PCB_T"], 14.5, 14.0, 1.85, "new", body_name="PCB_J3_MicroSD")
    appearance(cmds, ["PCB_J3_MicroSD"], "#b0b8c2")
    rec("J3", "T", (14.5, 14.0, 1.85), 1.6, "TF-01A (C91145)")

    j4 = cpl["J4"]
    box(cmds, "J4_Body", [j4["x"] - 3.0, j4["y"] - 2.125, "PCB_T"], 6.0, 4.25, 2.95, "new", body_name="PCB_J4_SH10")
    appearance(cmds, ["PCB_J4_SH10"], "#e8e6e0")
    rec("J4", "T", (6.0, 4.25, 2.95), 1.6, "SM04B-SRSS-TB (C160404)")

    for lref in ("L1", "L2", "L3"):
        lv = cpl[lref]
        box(cmds, f"{lref}_Body", [lv["x"] - 2.0, lv["y"] - 2.0, "PCB_T"], 4.0, 4.0, 2.0, "new", body_name=f"PCB_{lref}")
        appearance(cmds, [f"PCB_{lref}"], "#4a4e54")
        rec(lref, "T", (4.0, 4.0, 2.0), 1.6, "inductor")

    rt = cpl["RT1"]
    box(cmds, "RT1_Body", [rt["x"] - 1.2, rt["y"] - 1.2, "PCB_T"], 2.4, 2.4, 1.8, "new", body_name="PCB_RT1")
    appearance(cmds, ["PCB_RT1"], "#3a8c5c")
    rec("RT1", "T", (2.4, 2.4, 1.8), 1.6, "103AT-2")

    hide_construction(cmds)
    return prov


# ============================================================================
# BUILD PIPELINE
# ============================================================================


def write_script(name: str, cmds: list[dict[str, Any]]) -> Path:
    path = SCRIPTS_DIR / f"{name}.json"
    path.write_text(json.dumps({"commands": cmds}, indent=2) + "\n")
    return path


def run_cli(args: list[str]) -> None:
    proc = subprocess.run([SOLIDCRAFT_CLI] + args, capture_output=True, text=True)
    if proc.returncode != 0:
        print(f"FAILED: {' '.join(args)}", file=sys.stderr)
        print("STDOUT:", proc.stdout, file=sys.stderr)
        print("STDERR:", proc.stderr, file=sys.stderr)
        raise SystemExit(proc.returncode)


def build_part(name: str, builder, export_step: bool = True, export_stl: bool = True) -> None:
    print(f"Building {name} ...")
    cmds: list[dict[str, Any]] = []
    add_params(cmds)
    builder(cmds)
    script_path = write_script(name, cmds)
    sc_path = SC_DIR / f"{name}.sc"
    run_args = ["run", str(script_path), "--save", str(sc_path), "--quiet"]
    if export_step:
        run_args += ["--out", str(STEP_DIR / f"{name}.step")]
    if export_stl:
        run_args += ["--out", str(STL_DIR / f"{name}.stl"), "--quality", "fine"]
    run_cli(run_args)


def build_assembly(
    name: str,
    cpl: dict[str, dict[str, Any]],
    gko: dict[str, float],
    include_saddle: bool = True,
    include_pcb: bool = False,
    exploded: bool = False,
    cutaway: bool = False,
    cutaway_coax: bool = False,
) -> None:
    print(f"Building assembly {name} ...")
    cmds: list[dict[str, Any]] = []
    add_params(cmds)
    build_front_shell(cmds)
    build_rear_shell(cmds)
    if include_saddle:
        build_m8_saddle(cmds)
    build_battery_door(cmds)
    build_br1220_door(cmds)
    build_heat_slug(cmds)
    build_led_diffuser(cmds)
    logo_names = build_gegaz_logo(cmds)
    btn_names = build_button_caps(cmds)
    tpu_names = build_tpu_seals(cmds)
    hw_names: list[str] = []
    if include_pcb:
        build_pcb_3d(cmds, cpl, gko)
        hw_names = build_gnss_and_thermal_hardware(cmds, include_pads=True)
    if cutaway:
        # Expose QU1712B, direct coax, LED chambers, J1/SW2 bulkheads
        box(cmds, "Cut_UR", [93.5, 58.5, 4.0], 46.0, 32.0, 18.0, "cut", targets=["FrontShell"])
        box(cmds, "Cut_FL", [-10.0, -10.0, -2.5], 50.0, 52.0, 24.0, "cut", targets=["FrontShell"])
        box(cmds, "Cut_RL", [-10.0, -10.0, -28.0], 44.0, 36.0, 28.0, "cut", targets=["RearShell"])
    if cutaway_coax:
        # Dedicated J2 direct-coax -> RTV -> clip -> R=10.5 bend -> QU1712B -> U1 antenna separation cutaway!
        box(cmds, "CutCoax_FS", [112.5, 56.0, -2.5], 30.0, 34.0, 26.0, "cut", targets=["FrontShell"])
        box(cmds, "CutCoax_RS", [112.5, 56.0, -9.0], 30.0, 34.0, 8.0, "cut", targets=["RearShell"])
        box(cmds, "CutCoax_QU_C", [112.5, 58.0, 11.0], 10.0, 28.0, 8.0, "cut", targets=["GNSS_QU1712B_Ceramic"])
        box(cmds, "CutCoax_QU_B", [112.5, 58.0, 9.0], 10.0, 28.0, 4.5, "cut", targets=["GNSS_QU1712B_Base"])
        box(cmds, "CutCoax_RTV", [112.5, 64.5, 1.0], 4.0, 4.5, 4.5, "cut", targets=["GNSS_RTV_Relief"])
        # Open the front shell north strip over U1 antenna keepout (X=[12..56], Y>=60) to reveal U1 separation!
        box(cmds, "CutCoax_U1", [12.0, 60.0, -2.0], 44.0, 30.0, 24.0, "cut", targets=["FrontShell"])
    if exploded:
        gnss_names = [n for n in hw_names if n.startswith("GNSS_")]
        cmds.append(cmd("solid.move", {"bodies": btn_names, "translate": [0, 0, 44], "name": "Exp_Btns"}))
        cmds.append(cmd("solid.move", {"bodies": logo_names + ["LedDiffuser"], "translate": [0, 0, 34], "name": "Exp_LogoDiff"}))
        cmds.append(cmd("solid.move", {"bodies": ["FrontShell", "TpuFlap_J1", "TpuFlap_J3", "TpuPlug_J4"], "translate": [0, 0, 22], "name": "Exp_Front"}))
        if gnss_names:
            cmds.append(cmd("solid.move", {"bodies": gnss_names, "translate": [0, 0, 11], "name": "Exp_GNSS"}))
        cmds.append(cmd("solid.move", {"bodies": ["O_Ring_TPU"], "translate": [0, 0, -6], "name": "Exp_ORing"}))
        cmds.append(cmd("solid.move", {"bodies": ["RearShell"], "translate": [0, 0, -18], "name": "Exp_Rear"}))
        cmds.append(cmd("solid.move", {"bodies": ["HeatSlug_Al"], "translate": [0, 0, -28], "name": "Exp_Slug"}))
        cmds.append(cmd("solid.move", {"bodies": ["Br1220Door"], "translate": [0, 0, -30], "name": "Exp_BRDoor"}))
        if "Battery_Poron_Pad" in hw_names:
            cmds.append(cmd("solid.move", {"bodies": ["Battery_Poron_Pad"], "translate": [0, 0, -32], "name": "Exp_Poron"}))
        cmds.append(cmd("solid.move", {"bodies": ["BatteryDoor"], "translate": [0, 0, -38], "name": "Exp_Door"}))
        if include_saddle:
            cmds.append(cmd("solid.move", {"bodies": ["M8Saddle"], "translate": [0, 0, -52], "name": "Exp_Saddle"}))
    hide_construction(cmds)
    script_path = write_script(name, cmds)
    sc_path = SC_DIR / f"{name}.sc"
    run_cli(["run", str(script_path), "--save", str(sc_path), "--quiet"])


def main() -> None:
    for d in (SC_DIR, SCRIPTS_DIR, STEP_DIR, STL_DIR, REPORTS_DIR):
        d.mkdir(parents=True, exist_ok=True)

    gko, cpl, _ = load_pcb_inputs()
    print(f"Loaded Gerber GKO: {gko['width']:.3f} x {gko['height']:.3f} mm, ant notch Y={gko['ant_notch_min_y']:.3f} mm, {len(cpl)} CPL parts")

    # Primary J6_HEIGHT=5.5 mm standalone parts (.sc + .step + fine .stl)
    build_part("front_shell", build_front_shell)
    build_part("rear_shell", build_rear_shell)
    build_part("m8_saddle", build_m8_saddle)
    build_part("battery_door", build_battery_door)
    build_part("br1220_door", build_br1220_door)
    build_part("heat_slug", build_heat_slug)
    build_part("led_diffuser", build_led_diffuser)
    build_part("gegaz_logo", build_gegaz_logo)
    build_part("button_caps", build_button_caps)
    build_part("tpu_seals", build_tpu_seals)
    build_part("test_fit_jig", build_test_fit_jig)

    # QU1712B + direct-coax + RTV relief + foam reference model (.sc + .step)
    build_part("gnss_antenna", lambda c: build_gnss_and_thermal_hardware(c, include_pads=False), export_step=True, export_stl=False)

    # Read-only 3D PCB model (.sc + .step) + provenance JSON
    prov_box: list[dict[str, Any]] = []

    def _build_pcb(c: list[dict[str, Any]]) -> None:
        prov_box.extend(build_pcb_3d(c, cpl, gko))

    build_part("pcb_3d", _build_pcb, export_step=True, export_stl=False)
    (REPORTS_DIR / "pcb_3d_provenance.json").write_text(json.dumps({"gko": gko, "components": prov_box}, indent=2) + "\n")

    # Pre-exported J6_HEIGHT=8.5 mm variant parts
    for part in ("front_shell", "led_diffuser", "gegaz_logo", "button_caps", "gnss_antenna"):
        args = [
            "run", "--in", str(SC_DIR / f"{part}.sc"),
            "--param", "J6_HEIGHT=8.5",
            "--out", str(STEP_DIR / f"{part}_j6_8p5.step"),
            "--quiet",
        ]
        if part != "gnss_antenna":
            args += ["--out", str(STL_DIR / f"{part}_j6_8p5.stl"), "--quality", "fine"]
        print(f"Exporting {part} @ J6_HEIGHT=8.5 ...")
        run_cli(args)

    # Assemblies
    build_assembly("assembly", cpl, gko, include_saddle=True, include_pcb=False)
    build_assembly("assembly_no_saddle", cpl, gko, include_saddle=False, include_pcb=False)
    build_assembly("assembly_with_pcb", cpl, gko, include_saddle=True, include_pcb=True)
    build_assembly("assembly_exploded", cpl, gko, include_saddle=True, include_pcb=True, exploded=True)
    build_assembly("assembly_cutaway", cpl, gko, include_saddle=False, include_pcb=True, cutaway=True)
    build_assembly("assembly_cutaway_coax", cpl, gko, include_saddle=False, include_pcb=True, cutaway_coax=True)

    print("All v2.4 parts, J6=8.5 variants, and assemblies built successfully.")


if __name__ == "__main__":
    main()
