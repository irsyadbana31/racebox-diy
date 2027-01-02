#!/usr/bin/env python3
"""Parametric SolidCraft CAD builder — RaceBox DIY Phase 5.6 Enclosure v2.3 (Slim).

Industrial design: slim faceted AIM MyChron 6 motorsport dash (NOT a plain box)
  - Tapered 10-vertex plan-view polygon, tightened +Y GNSS brow (Y_max = 98.8 mm, -9.0 mm vs v2.2)
  - Aerodynamic ramped brow underside (+3.70 mm nose lift at Y=98.8)
  - Sloped perimeter canopy facets around front face & sculpted sloped rear deck
  - Slimmed 21700 battery pod (CELL_BAY_DEPTH = 22.4 mm, no redundant door ribs)
  - All 5 mandatory v2.2 audit fixes folded in:
      1. LED baffles: 5 fully closed opaque chambers (incl. left+right end walls) integral to
         FrontShell; LedDiffuser is a thin flat 0.80 mm plate only (zero transparent baffle walls)
      2. M8 mount: primary flat-printable bolt-on M8Saddle placing CoG M8 stud at (66, 32),
         wall >= 3.38 mm; optional fixed flush offset_boss at (94.5, 55.5) clear of pod chamfer
         and M3_4_TR counterbore (wall >= 3.38 mm)
      3. Battery door: 4x M3 screws (2 left + 2 right) into RearShell brass inserts,
         L-notched flush rabbet clearing BZ1 slots, zero plastic tuck-in tabs
      4. GNSS internal: 90 deg right-angle SMA plug (16.0 mm past Y=68), RG174 coax min R=10.50 mm,
         25x25 ceramic-up under 1.30 mm pure-plastic radome (zero ribs), north of PCB/display/cell
      5. Button guide sleeves: Ø8.6 mm OD / Ø4.35 mm ID / 8.0 mm deep, 4.20 mm clear of MSP3520 edges
  - Exact 3D PCB built read-only from Gerber_PCB1.zip (GKO outline + U1 cutout) and cpl.csv

Outputs in /data/home/cad/racebox-enclosure-v2/:
  - sc/*.sc             SolidCraft parametric sources (10 printable parts + gnss_antenna + pcb_3d + 7 assemblies)
  - exports/step/*.step Exact B-rep STEP (10 printable parts + gnss_antenna + pcb_3d)
  - exports/stl/*.stl   Fine-tessellation STL (10 printable parts)
  - reports/pcb_3d_provenance.json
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
REPO = Path("/data/home/repos/racebox-diy")
BUNDLE = REPO / "hardware" / "output" / "pcb1-phase5.6-hasl-20270102"
CONTRACT_PATH = REPO / "hardware" / "interface-contract.json"

ROOT = Path("/data/home/cad/racebox-enclosure-v2")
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
# MASTER PARAMETERS (v2.3 slimming pass — all SolidCraft user parameters)
# ============================================================================

BASE_PARAMS: list[tuple[str, str, str]] = [
    ("PCB_W", "132.0 mm", "Phase 5.6 PCB width (GKO verified)"),
    ("PCB_H", "68.0 mm", "Phase 5.6 PCB height (GKO verified)"),
    ("PCB_T", "1.6 mm", "4-layer PCB thickness (JLC04161H-3313)"),
    ("PCB_R", "8.0 mm", "PCB corner radius"),
    ("PCB_CLEAR", "0.4 mm", "Per-side XY clearance around PCB"),
    ("ANT_OVERHANG", "1.6 mm", "+Y inner clearance beyond PCB edge (clears U1 overhang 68.885 & J2 flange 69.50 mm)"),
    ("BROW_EXT", "29.0 mm", "+Y inner extension past PCB Y=68.0 for slim internal GNSS patch + 90deg SMA brow"),
    ("THERM_CHIN", "2.0 mm", "-Y inner extension past PCB_CLEAR for continuous ThermalBridge vertical spine"),
    ("WALL_T", "1.8 mm", "Master perimeter/structural wall thickness (slimmed 2.2->1.8 mm, within 1.6-2.0)"),
    ("ANT_WALL", "1.8 mm", "Thin plastic wall over +Y antenna zone X=[10..58.5], Y>=62.2"),
    ("PATCH_BASE_W", "28.0 mm", "GNSS active patch shielded base width/length"),
    ("PATCH_CERAMIC_W", "25.0 mm", "GNSS active patch ceramic width/length"),
    ("PATCH_H", "7.5 mm", "GNSS active patch total height (4.0mm ceramic + 3.5mm shielded base; caliper-verify)"),
    ("PATCH_CLEAR", "0.4 mm", "Per-side XY pocket clearance around GNSS patch base"),
    ("PATCH_WALL", "1.3 mm", "Thin top plastic radome wall over GNSS ceramic (1.2-1.4mm, no ribs)"),
    ("PATCH_FOAM_T", "1.5 mm", "Compressed EPDM foam cushion thickness on RearShell retention posts (2.0mm @25%)"),
    ("FRONT_WALL", "1.8 mm", "Front bezel wall thickness (slimmed 2.0->1.8 mm)"),
    ("REAR_WALL", "1.8 mm", "Rear deck/pod floor & flush doors thickness (slimmed 2.0->1.8 mm)"),
    ("CELL_BAY_DEPTH", "22.4 mm", "Central 21700 bay inner depth below PCB bottom (0.30mm clear under cell -22.1)"),
    ("REAR_WING_DEPTH", "5.0 mm", "Slim sculpted rear wing inner depth below PCB bottom (slimmed 7.0->5.0 mm)"),
    ("J6_HEIGHT", "8.5 mm", "J6 header height: 8.5 std / 5.5 low-profile (owner caliper-verify)"),
    ("MSP_HDR_PLASTIC", "2.54 mm", "MSP3520 male header plastic height"),
    ("MSP_PCB_T", "1.6 mm", "MSP3520 PCB thickness"),
    ("MSP_TOP_T", "5.8 mm", "MSP3520 stack height above its PCB bottom (incl. RTP glass)"),
    ("DISPLAY_GAP", "0.20 mm", "Air gap above MSP3520 RTP glass (slimmed 0.25->0.20 mm)"),
    ("THERMAL_PAD_T", "1.6 mm", "Compressed silicone thermal pad thickness U2/U6 (2.0mm nominal @20%; 1.5-2.0mm)"),
    ("SW_HEIGHT", "1.5 mm", "TS-1187A-S16 actuator height above PCB top (owner caliper-verify)"),
    ("BTN_HOLE_DIA", "8.15 mm", "Front shell button cap counterbore (0.275mm radial clearance around 7.60mm cap)"),
    ("BTN_CAP_DIA", "7.6 mm", "Button cap finger head OD (rigid ASA/PETG/PA6-CF, not TPU)"),
    ("BTN_SHAFT_DIA", "3.8 mm", "Button plunger guided shaft OD (3.5-4.0mm, rigid material)"),
    ("BTN_GUIDE_CLEAR", "0.275 mm", "Button guide sleeve radial clearance (0.25-0.30mm)"),
    ("BTN_GUIDE_DEPTH", "8.0 mm", "Button guide sleeve descending depth inside FrontShell (8-10mm)"),
    ("BTN_GUIDE_OD", "8.6 mm", "Button guide sleeve OD (4.20mm clear of MSP3520 TFT edge)"),
    ("BTN_PROTRUDE", "1.0 mm", "Button cap protrusion above front bezel (slimmed 1.2->1.0 mm)"),
    ("LOGO_DEPTH", "0.40 mm", "Debossed GEGAZ pure-plastic logo depth (leaves 1.40mm solid wall)"),
    ("LED_SLOT_W", "34.0 mm", "LED diffuser slot width over LED1-LED5"),
    ("LED_SLOT_H", "4.6 mm", "LED diffuser slot height"),
    ("LED_ROW_X", "76.0 mm", "LED1-LED5 row center X"),
    ("LED_ROW_Y", "63.27 mm", "LED1-LED5 row center Y"),
    ("LED_PITCH", "7.0 mm", "LED1-LED5 pitch"),
    ("DIFF_CLEAR", "0.2 mm", "Per-side fit clearance for flat LED diffuser plate"),
    ("DIFF_PLATE_T", "0.80 mm", "Flat clear diffuser plate thickness (zero transparent baffle walls)"),
    ("RT1_CH_W", "3.0 mm", "RT1 103AT-2 leaded NTC wire channel width (zero-pinch)"),
    ("M3_CLEAR_DIA", "3.4 mm", "M3 clearance hole diameter"),
    ("M3_CB_DIA", "6.2 mm", "M3 socket-head counterbore diameter"),
    ("M3_INSERT_DIA", "4.2 mm", "M3 heat-set brass insert bore diameter"),
    ("M3_BOSS_OD", "6.5 mm", "M3 standoff/boss outer diameter"),
    ("M3_FOOT_OD", "8.4 mm", "Reinforced M3 standoff foot OD on rear deck"),
    ("M8_OFFSET_X", "94.5 mm", "Optional offset_boss X center (clear of pod chamfer, M3 CB, BT1, U1)"),
    ("M8_OFFSET_Y", "55.5 mm", "Optional offset_boss Y center"),
    ("M8_SADDLE_X", "66.0 mm", "Primary bolt-on M8Saddle CoG X center"),
    ("M8_SADDLE_Y", "32.0 mm", "Primary bolt-on M8Saddle CoG Y center"),
    ("M8_BOSS_OD", "22.0 mm", "M8 mounting boss OD (>=3.38mm radial wall past 13.2mm AF hex nut corners)"),
    ("M8_HOLE_DIA", "8.4 mm", "M8 clearance bore diameter"),
    ("SADDLE_GAP", "1.0 mm", "Air gap behind flush battery door under bolt-on M8Saddle arch"),
    ("SADDLE_ARCH_T", "5.0 mm", "Thickness of flat-printable bolt-on M8Saddle arch plate"),
    ("DOOR_CLEAR", "0.25 mm", "Per-side fit clearance for battery & BR1220 doors"),
    ("DOOR_RABBET_D", "1.0 mm", "Flush rabbet depth for battery & BR1220 doors"),
    ("JIG_T", "2.0 mm", "Test-fit jig plate thickness"),
]

DERIVED_PARAMS: list[tuple[str, str, str]] = [
    ("Z_SPLIT", "PCB_T", "Parting plane Z (= PCB top surface)"),
    ("Z_MSP_BOT", "PCB_T + J6_HEIGHT + MSP_HDR_PLASTIC", "MSP3520 PCB bottom face Z"),
    ("Z_MSP_PCB_TOP", "Z_MSP_BOT + MSP_PCB_T", "MSP3520 PCB top face Z"),
    ("Z_FRONT_INNER", "Z_MSP_BOT + MSP_TOP_T + DISPLAY_GAP", "Front shell inner ceiling Z"),
    ("Z_FRONT_OUTER", "Z_FRONT_INNER + FRONT_WALL", "Front shell outer face Z"),
    ("Z_WING_INNER", "-REAR_WING_DEPTH", "Slim sculpted rear wing inner floor Z"),
    ("Z_WING_OUTER", "-(REAR_WING_DEPTH + REAR_WALL)", "Slim sculpted rear wing outer face Z"),
    ("Z_REAR_INNER", "-CELL_BAY_DEPTH", "Central 21700 pod inner floor Z"),
    ("Z_REAR_OUTER", "-(CELL_BAY_DEPTH + REAR_WALL)", "Central 21700 pod outer face Z"),
    ("Z_PATCH_CEIL", "Z_FRONT_OUTER - PATCH_WALL", "GNSS patch bay ceiling Z (thin 1.30mm radome wall, no ribs)"),
    ("Z_PATCH_BOT", "Z_PATCH_CEIL - PATCH_H - 0.1 mm", "GNSS patch cradle floor / foam interface Z"),
    ("BTN_GUIDE_BORE_DIA", "BTN_SHAFT_DIA + 2 * BTN_GUIDE_CLEAR", "Precision button guide sleeve bore ID"),
]

# Fixed coordinates verified from contract & CPL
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

# Audit #3: 4x M3 brass-insert battery door screws (2 left + 2 right)
BATTERY_DOOR_M3 = [
    ("BD_BL", 26.5, 21.8),
    ("BD_TL", 26.5, 35.8),
    ("BD_BR", 109.5, 21.8),
    ("BD_TR", 109.5, 35.8),
]

# Audit #2: 4x M3 brass-insert mounting points for flat-printable bolt-on M8Saddle
SADDLE_MOUNTS = [
    ("SL_BL", 34.0, 4.5),
    ("SL_BR", 98.0, 4.5),
    ("SL_UL", 49.5, 50.0),
    ("SL_UR", 88.5, 50.0),
]

# ============================================================================
# EXACT 2D POLYGON HELPERS (CCW)
# ============================================================================


def poly_offset_inward(pts: list[tuple[float, float]], dists: list[float]) -> list[tuple[float, float]]:
    n = len(pts)
    lines = []
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        d = dists[i]
        lines.append((x1 + nx * d, y1 + ny * d, dx / L, dy / L))
    out = []
    for i in range(n):
        p1x, p1y, d1x, d1y = lines[(i - 1) % n]
        p2x, p2y, d2x, d2y = lines[i]
        det = d1x * (-d2y) - d1y * (-d2x)
        rhsx, rhsy = p2x - p1x, p2y - p1y
        t = (rhsx * (-d2y) - rhsy * (-d2x)) / det
        out.append((p1x + t * d1x, p1y + t * d1y))
    return out


def clip_poly_y_le(pts: list[tuple[float, float]], ymax: float) -> list[tuple[float, float]]:
    out: list[tuple[float, float]] = []
    n = len(pts)
    for i in range(n):
        a = pts[i]
        b = pts[(i + 1) % n]
        ain = a[1] <= ymax
        bin_ = b[1] <= ymax
        if ain and bin_:
            out.append(b)
        elif ain and not bin_:
            t = (ymax - a[1]) / (b[1] - a[1])
            out.append((a[0] + t * (b[0] - a[0]), ymax))
        elif not ain and bin_:
            t = (ymax - a[1]) / (b[1] - a[1])
            out.append((a[0] + t * (b[0] - a[0]), ymax))
            out.append(b)
    return out


def octagon_pts(x0: float, x1: float, y0: float, y1: float, ch: float) -> list[list[float]]:
    return [
        [round(x0 + ch, 4), round(y0, 4)],
        [round(x1 - ch, 4), round(y0, 4)],
        [round(x1, 4), round(y0 + ch, 4)],
        [round(x1, 4), round(y1 - ch, 4)],
        [round(x1 - ch, 4), round(y1, 4)],
        [round(x0 + ch, 4), round(y1, 4)],
        [round(x0, 4), round(y1 - ch, 4)],
        [round(x0, 4), round(y0 + ch, 4)],
    ]


# Parametric 10-vertex outer profile (symmetric at X=66, slim MyChron 6 silhouette + tight brow + chin)
def outer_poly_expr() -> list[list[str]]:
    return [
        ["5.7 mm - WALL_T", "-PCB_CLEAR - THERM_CHIN - WALL_T"],
        ["PCB_W - 5.7 mm + WALL_T", "-PCB_CLEAR - THERM_CHIN - WALL_T"],
        ["PCB_W + PCB_CLEAR + WALL_T", "5.7 mm - WALL_T"],
        ["PCB_W + PCB_CLEAR + WALL_T + 2.8 mm", "44.0 mm"],
        ["PCB_W + PCB_CLEAR + WALL_T + 2.8 mm", "60.5 mm"],
        ["PCB_W - 22.0 mm", "PCB_H + BROW_EXT + ANT_WALL"],
        ["22.0 mm", "PCB_H + BROW_EXT + ANT_WALL"],
        ["-PCB_CLEAR - WALL_T - 2.8 mm", "60.5 mm"],
        ["-PCB_CLEAR - WALL_T - 2.8 mm", "44.0 mm"],
        ["-PCB_CLEAR - WALL_T", "5.7 mm - WALL_T"],
    ]


def outer_poly_num(wall_t: float = 1.8, ant_wall: float = 1.8) -> list[tuple[float, float]]:
    W, H, C, BE, TC = 132.0, 68.0, 0.4, 29.0, 2.0
    return [
        (5.7 - wall_t, -C - TC - wall_t),
        (W - 5.7 + wall_t, -C - TC - wall_t),
        (W + C + wall_t, 5.7 - wall_t),
        (W + C + wall_t + 2.8, 44.0),
        (W + C + wall_t + 2.8, 60.5),
        (W - 22.0, H + BE + ant_wall),
        (22.0, H + BE + ant_wall),
        (-C - wall_t - 2.8, 60.5),
        (-C - wall_t - 2.8, 44.0),
        (-C - wall_t, 5.7 - wall_t),
    ]


def poly_expr_from_inset(
    base_num: list[tuple[float, float]],
    dists_default: list[float],
    follow_wall: bool = False,
) -> list[list[Any]]:
    pts = poly_offset_inward(base_num, dists_default)
    out: list[list[Any]] = []
    if not follow_wall:
        for x, y in pts:
            out.append([round(x, 4), round(y, 4)])
        return out
    pts_plus = poly_offset_inward(outer_poly_num(wall_t=2.0, ant_wall=1.8), dists_default)
    pts_base = poly_offset_inward(outer_poly_num(wall_t=1.8, ant_wall=1.8), dists_default)
    for (xb, yb), (xp, yp) in zip(pts_base, pts_plus):
        sx = (xp - xb) / 0.2
        sy = (yp - yb) / 0.2
        ex = f"{xb:.4f} mm" if abs(sx) < 1e-4 else f"{xb:.4f} mm + ({sx:.4f}) * (WALL_T - 1.8 mm)"
        ey = f"{yb:.4f} mm" if abs(sy) < 1e-4 else f"{yb:.4f} mm + ({sy:.4f}) * (WALL_T - 1.8 mm)"
        out.append([ex, ey])
    return out


# Precomputed baseline polygons (default WALL_T=1.8, ANT_WALL=1.8)
OUTER_NUM = outer_poly_num(1.8, 1.8)
INNER_NUM = poly_offset_inward(OUTER_NUM, [1.8] * 10)
INNER_CLIP_845 = clip_poly_y_le(INNER_NUM, 84.5)

CANOPY_INSETS = [1.6, 2.0, 2.0, 2.0, 1.8, 1.6, 1.8, 2.0, 2.0, 2.0]
CANOPY_NUM = poly_offset_inward(OUTER_NUM, CANOPY_INSETS)
CANOPY_INNER_NUM = poly_offset_inward(CANOPY_NUM, [1.8] * 10)

REAR_BEVEL_INSETS = [1.5, 2.0, 2.0, 2.0, 1.6, 1.5, 1.6, 2.0, 2.0, 2.0]
REAR_BEVEL_NUM = poly_offset_inward(OUTER_NUM, REAR_BEVEL_INSETS)
REAR_BEVEL_INNER_NUM = poly_offset_inward(REAR_BEVEL_NUM, [1.8] * 10)
REAR_BEVEL_INNER_CLIP_845 = clip_poly_y_le(REAR_BEVEL_INNER_NUM, 84.5)

# L-notched battery door rabbet (CCW, notches SE corner around BZ1 slots X=[109..115], Y=[12.3..16.7])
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

# ============================================================================
# SOLIDCRAFT COMMAND HELPERS
# ============================================================================


def cmd(name: str, params: dict[str, Any]) -> dict[str, Any]:
    return {"command": name, "params": params}


def add_params(cmds: list[dict[str, Any]]) -> None:
    for n, expr, comment in BASE_PARAMS + DERIVED_PARAMS:
        cmds.append(cmd("parameters.add", {"name": n, "expression": expr, "comment": comment}))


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


def loft_polys(
    cmds: list[dict[str, Any]],
    prefix: str,
    pts_a: list[list[Any]],
    z_a: Any,
    pts_b: list[list[Any]],
    z_b: Any,
    operation: str,
    body_name: str | None = None,
    targets: list[str] | None = None,
) -> None:
    sk_a = f"{prefix}_SkA"
    sk_b = f"{prefix}_SkB"
    sketch_poly(cmds, sk_a, pts_a, z_a)
    sketch_poly(cmds, sk_b, pts_b, z_b)
    p: dict[str, Any] = {
        "sections": [{"sketch": sk_a}, {"sketch": sk_b}],
        "operation": operation,
        "name": f"{prefix}_Loft",
    }
    if body_name:
        p["body_name"] = body_name
    if targets:
        p["targets"] = targets
    cmds.append(cmd("solid.loft", p))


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
# PART 01: FRONT SHELL (slimmed canopy, 5 closed opaque LED chambers, 1.3mm radome)
# ============================================================================


def build_front_shell(cmds: list[dict[str, Any]], pfx: str = "FS", body: str = "FrontShell") -> None:
    outer_pts = outer_poly_expr()
    canopy_pts = poly_expr_from_inset(OUTER_NUM, CANOPY_INSETS, follow_wall=True)
    inner_pts = [[round(x, 4), round(y, 4)] for x, y in INNER_NUM]
    canopy_inner_pts = [[round(x, 4), round(y, 4)] for x, y in CANOPY_INNER_NUM]

    # 1. Lower faceted skirt (Z_SPLIT .. Z_FRONT_OUTER - 4.5 mm)
    extrude_poly(
        cmds,
        f"{pfx}_Skirt",
        outer_pts,
        "Z_SPLIT",
        "Z_FRONT_OUTER - 4.5 mm - Z_SPLIT",
        "new",
        body_name=body,
    )

    # 2. Sloped faceted motorsport canopy (top 4.5 mm)
    loft_polys(
        cmds,
        f"{pfx}_Canopy",
        outer_pts,
        "Z_FRONT_OUTER - 4.55 mm",
        canopy_pts,
        "Z_FRONT_OUTER",
        "join",
        targets=[body],
    )

    # 3. Hollow interior cavity (skirt + matching sloped ceiling up to Z_FRONT_INNER)
    extrude_poly(
        cmds,
        f"{pfx}_CavLo",
        inner_pts,
        "Z_SPLIT - 0.5 mm",
        "Z_FRONT_OUTER - 4.45 mm - (Z_SPLIT - 0.5 mm)",
        "cut",
        targets=[body],
    )
    loft_polys(
        cmds,
        f"{pfx}_CavHi",
        inner_pts,
        "Z_FRONT_OUTER - 4.55 mm",
        canopy_inner_pts,
        "Z_FRONT_INNER",
        "cut",
        targets=[body],
    )

    # 4. 4x M3 internal standoff bosses (stop at Z_MSP_PCB_TOP, heat-set insert bore)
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

    # 4b. Local J1 (-X) and J3 (+X) port collars (flush inside sloped outer flanks)
    box(cmds, f"{pfx}_Collar_J1", [-3.4, 26.0, "Z_SPLIT"], 3.2, 16.0, 7.6, "join", targets=[body])
    box(cmds, f"{pfx}_Collar_J3", [132.2, 26.0, "Z_SPLIT"], 3.2, 16.0, 7.6, "join", targets=[body])

    # 4c. ThermalBridge hold-down clamp tabs (0.05 mm gap above spine top Z=5.90)
    box(cmds, f"{pfx}_TBClamp_U2", [44.5, -2.20, 5.95], 4.0, 1.8, "Z_FRONT_INNER - 5.95 mm + 0.15 mm", "join", targets=[body])
    box(cmds, f"{pfx}_TBClamp_U6", [64.5, -2.20, 5.95], 4.0, 1.8, "Z_FRONT_INNER - 5.95 mm + 0.15 mm", "join", targets=[body])

    # 5. Sloped chamfered octagon display bezel window (open RTP resistive touch)
    lcd_in = octagon_pts(30.11, 106.55, 4.39, 56.35, 2.0)
    lcd_out = octagon_pts(28.51, 108.15, 2.79, 57.95, 2.5)
    loft_polys(
        cmds,
        f"{pfx}_LCD",
        lcd_in,
        "Z_FRONT_INNER - 0.6 mm",
        lcd_out,
        "Z_FRONT_OUTER + 0.4 mm",
        "cut",
        targets=[body],
    )

    # 6. Audit #1: 5 FULLY CLOSED opaque LED chambers integral to FrontShell (incl. left+right end walls)
    #    Shroud runs Z = PCB_T + 1.35 (2.95 mm, 0.25 mm clear above SK6812mini-012 LEDs at 2.70 mm)
    #    all the way up to the flat diffuser seat Z_FRONT_OUTER - 0.85 mm. Zero transparent baffle walls!
    box(
        cmds,
        f"{pfx}_LED_Shroud",
        [57.8, 59.97, "PCB_T + 1.35 mm"],
        36.4,
        6.6,
        "Z_FRONT_INNER - (PCB_T + 1.35 mm) + 0.2 mm",
        "join",
        targets=[body],
    )
    # Cut 5 isolated rectangular chimneys (5.2 x 4.2 mm -> 1.80 mm inter-LED walls, 1.60 mm end walls)
    for idx, lx in enumerate(LEDS_X, 1):
        box(
            cmds,
            f"{pfx}_LED_Ch_{idx}",
            [lx - 2.6, "LED_ROW_Y - 2.1 mm", "PCB_T + 1.0 mm"],
            5.2,
            4.2,
            "Z_FRONT_OUTER - DIFF_PLATE_T - (PCB_T + 1.0 mm)",
            "cut",
            targets=[body],
        )
    # Recessed flat diffuser seat (34.0 x 4.6 mm x 0.85 mm deep) — opaque chamber walls stop right underneath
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
    # Chamfered outer visor surround (0.50 mm deep)
    led_bv_in = octagon_pts(59.0, 93.0, 60.97, 65.57, 0.5)
    led_bv_out = octagon_pts(58.2, 93.8, 60.17, 66.37, 0.7)
    loft_polys(
        cmds,
        f"{pfx}_LED_Bevel",
        led_bv_in,
        "Z_FRONT_OUTER - 0.5 mm",
        led_bv_out,
        "Z_FRONT_OUTER + 0.25 mm",
        "cut",
        targets=[body],
    )

    # 6b. Debossed "GEGAZ" logo (pure plastic, zero metal, 0.40 mm deep -> 1.40 mm solid wall remaining)
    sk_logo = f"{pfx}_Logo_Sk"
    cmds.append(cmd("sketch.create", {"plane": "XY", "offset": "Z_FRONT_OUTER - LOGO_DEPTH", "name": sk_logo}))
    cmds.append(
        cmd(
            "sketch.text",
            {
                "text": "GEGAZ",
                "at": [41.5, "LED_ROW_Y"],
                "height": "4.6 mm",
                "bold": True,
                "align": "center",
                "vertical_align": "middle",
                "letter_spacing": "0.45 mm",
                "sketch": sk_logo,
            },
        )
    )
    cmds.append(cmd("sketch.finish", {}))
    cmds.append(
        cmd(
            "solid.extrude",
            {
                "sketch": sk_logo,
                "distance": "LOGO_DEPTH + 0.4 mm",
                "operation": "cut",
                "targets": [body],
                "name": f"{pfx}_Logo_Cut",
            },
        )
    )

    # 6c. GNSS Active Patch Antenna Bay (ceramic-up at (83.0, 82.0) under 1.30 mm radome, ZERO ribs)
    box(
        cmds,
        f"{pfx}_Patch_Cradle",
        [67.2, 66.5, "Z_PATCH_BOT"],
        31.6,
        30.5,
        "Z_FRONT_INNER - Z_PATCH_BOT + 0.15 mm",
        "join",
        targets=[body],
    )
    box(
        cmds,
        f"{pfx}_Patch_Pocket",
        [68.6, 67.6, "Z_PATCH_BOT - 0.5 mm"],
        "PATCH_BASE_W + 2 * PATCH_CLEAR",
        "PATCH_BASE_W + 2 * PATCH_CLEAR",
        "Z_PATCH_CEIL - (Z_PATCH_BOT - 0.5 mm)",
        "cut",
        targets=[body],
    )

    # 7. Audit #5: Button guide sleeves (SW1-SW4: Ø8.6 OD, Ø4.35 ID, 8.0 mm deep -> 4.20 mm clear of MSP3520)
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
            "Z_FRONT_OUTER - 0.55 mm",
            "BTN_HOLE_DIA + 1.3 mm",
            "Z_FRONT_OUTER + 0.25 mm",
            "cut",
            targets=[body],
        )

    # 8. Perimeter port cutouts (J2 & J4 internalized inside sealed GNSS brow)
    box(
        cmds,
        f"{pfx}_Cut_J1_Relief",
        [-10.0, 26.8, -1.1],
        8.4,
        14.4,
        8.6,
        "cut",
        targets=[body],
    )
    box(
        cmds,
        f"{pfx}_Cut_J1_Pass",
        [-2.8, 27.2, -0.8],
        2.9,
        13.6,
        8.0,
        "cut",
        targets=[body],
    )
    box(
        cmds,
        f"{pfx}_Cut_J3",
        [131.5, 26.8, 1.0],
        10.5,
        14.4,
        3.2,
        "cut",
        targets=[body],
    )
    cyl(
        cmds,
        f"{pfx}_Cut_J3_Scoop",
        [141.0, 34.0, -2.0],
        16.0,
        9.5,
        "cut",
        targets=[body],
    )

    appearance(cmds, [body], "#232830")


# ============================================================================
# PART 02: REAR SHELL (slim wing deck, ramped brow, 4x M3 door, saddle/offset M8)
# ============================================================================


def build_rear_shell(
    cmds: list[dict[str, Any]],
    variant: str = "saddle_mount",
    pfx: str = "RS",
    body: str = "RearShell",
) -> None:
    outer_pts = outer_poly_expr()
    bevel_pts = poly_expr_from_inset(OUTER_NUM, REAR_BEVEL_INSETS, follow_wall=True)
    inner_pts = [[round(x, 4), round(y, 4)] for x, y in INNER_NUM]
    inner_clip_pts = [[round(x, 4), round(y, 4)] for x, y in INNER_CLIP_845]
    bevel_inner_clip_pts = [[round(x, 4), round(y, 4)] for x, y in REAR_BEVEL_INNER_CLIP_845]

    # Slimmed central 21700 pod (Z_REAR_INNER = -22.40, Z_REAR_OUTER = -24.20)
    pod_out_base = octagon_pts(17.0, 122.0, 9.2, 42.4, 3.0)
    pod_out_rear = octagon_pts(19.6, 119.6, 9.8, 42.0, 2.2)
    pod_in_base = octagon_pts(19.6, 119.4, 11.4, 40.4, 2.2)
    pod_in_rear = octagon_pts(22.0, 117.4, 12.0, 39.9, 1.8)

    # 1. Tier 1 — Slim sculpted rear wing deck (Z_WING_OUTER .. Z_SPLIT)
    extrude_poly(
        cmds,
        f"{pfx}_DeckUpper",
        outer_pts,
        "Z_WING_OUTER + 3.5 mm",
        "Z_SPLIT - (Z_WING_OUTER + 3.5 mm)",
        "new",
        body_name=body,
    )
    loft_polys(
        cmds,
        f"{pfx}_DeckBevel",
        bevel_pts,
        "Z_WING_OUTER",
        outer_pts,
        "Z_WING_OUTER + 3.55 mm",
        "join",
        targets=[body],
    )

    # 1b. Aerodynamic ramped GNSS brow underside (Y > 84.5 mm rises +3.70 mm at Y=98.8)
    cmds.append(
        cmd(
            "sketch.create",
            {
                "plane": {"origin": [-10.0, 0.0, 0.0], "x_dir": [0.0, 1.0, 0.0], "y_dir": [0.0, 0.0, 1.0]},
                "name": f"{pfx}_BrowRamp_Sk",
            },
        )
    )
    cmds.append(
        cmd(
            "sketch.line",
            {
                "points": [
                    [84.5, "Z_WING_OUTER - 0.2 mm"],
                    [101.0, "Z_WING_OUTER - 0.2 mm"],
                    [101.0, "Z_WING_OUTER + 4.3 mm"],
                ],
                "closed": True,
                "sketch": f"{pfx}_BrowRamp_Sk",
            },
        )
    )
    cmds.append(cmd("sketch.finish", {}))
    cmds.append(
        cmd(
            "solid.extrude",
            {
                "sketch": f"{pfx}_BrowRamp_Sk",
                "distance": 160.0,
                "operation": "cut",
                "targets": [body],
                "name": f"{pfx}_BrowRamp_Cut",
            },
        )
    )

    # 2. Tier 2 — Faceted central 21700 battery pod (Z_REAR_OUTER .. Z_WING_INNER + 0.5 mm)
    loft_polys(
        cmds,
        f"{pfx}_PodOuter",
        pod_out_rear,
        "Z_REAR_OUTER",
        pod_out_base,
        "Z_WING_INNER + 0.5 mm",
        "join",
        targets=[body],
    )
    # Local exterior reinforcement boss behind deeper RT1 zero-pinch channel
    box(
        cmds,
        f"{pfx}_RT1_ExtBoss",
        [50.5, 8.2, -13.0],
        7.0,
        4.3,
        "Z_WING_INNER + 0.5 mm - (-13.0 mm)",
        "join",
        targets=[body],
    )

    # 3. Hollow Tier 1 interior cavity:
    #    - Everywhere down to Z=-1.20 mm (clears brow ramp floor >= 2.19 mm inside cavity!)
    #    - South of Y=84.5 mm down to Z_WING_INNER = -5.00 mm (clears BT1, U1, 90deg SMA nut)
    extrude_poly(
        cmds,
        f"{pfx}_CavDeckHi",
        inner_pts,
        -1.2,
        "Z_SPLIT + 0.5 mm - (-1.2 mm)",
        "cut",
        targets=[body],
    )
    extrude_poly(
        cmds,
        f"{pfx}_CavDeckLo",
        inner_clip_pts,
        "Z_WING_OUTER + 3.5 mm",
        "-1.1 mm - (Z_WING_OUTER + 3.5 mm)",
        "cut",
        targets=[body],
    )
    loft_polys(
        cmds,
        f"{pfx}_CavBevelLo",
        bevel_inner_clip_pts,
        "Z_WING_INNER",
        inner_clip_pts,
        "Z_WING_OUTER + 3.55 mm",
        "cut",
        targets=[body],
    )

    # 4. Hollow Tier 2 battery pod cavity (Z_REAR_INNER .. Z_WING_INNER + 1.0 mm)
    loft_polys(
        cmds,
        f"{pfx}_CavPod",
        pod_in_rear,
        "Z_REAR_INNER",
        pod_in_base,
        "Z_WING_INNER + 1.0 mm",
        "cut",
        targets=[body],
    )

    # 5. 4x M3 standoffs on slim Tier 1 deck
    for hid, hx, hy in M3_HOLES:
        cyl(
            cmds,
            f"{pfx}_Foot_{hid}",
            [hx, hy, "Z_WING_INNER - 0.1 mm"],
            "M3_FOOT_OD",
            2.2,
            "join",
            targets=[body],
        )
        cyl(
            cmds,
            f"{pfx}_Standoff_{hid}",
            [hx, hy, "Z_WING_INNER - 0.1 mm"],
            "M3_BOSS_OD",
            "REAR_WING_DEPTH + 0.1 mm",
            "join",
            targets=[body],
        )

    # 6. Corner PCB ledge supports (clear of U1 keepout X=[10..58.5], Y>=62.2 & J2 bay)
    ledges = [
        ("BL", 2.5, -0.3, 7.0, 2.8),
        ("BR", 122.5, -0.3, 7.0, 2.8),
        ("TL", 2.5, 65.5, 6.5, 3.0),
        ("TR", 126.2, 62.0, 5.3, 4.5),
    ]
    for lid, lx, ly, lw, lh in ledges:
        box(
            cmds,
            f"{pfx}_Ledge_{lid}",
            [lx, ly, "Z_WING_INNER - 0.1 mm"],
            lw,
            lh,
            "REAR_WING_DEPTH + 0.1 mm",
            "join",
            targets=[body],
        )

    # 6b. Local J1 (-X) and J3 (+X) port collars (flush inside sloped outer flanks)
    box(cmds, f"{pfx}_Collar_J1", [-3.4, 26.0, -3.0], 3.2, 16.0, "Z_SPLIT - (-3.0 mm)", "join", targets=[body])
    box(cmds, f"{pfx}_Collar_J3", [132.2, 26.0, -3.0], 3.2, 16.0, "Z_SPLIT - (-3.0 mm)", "join", targets=[body])

    # 7. U2 & U6 bottom thermal pad pedestals (up to exact Z = -THERMAL_PAD_T)
    box(
        cmds,
        f"{pfx}_Tpad_U2",
        [42.0, 6.0, "Z_WING_INNER - 0.1 mm"],
        9.0,
        7.0,
        "REAR_WING_DEPTH - THERMAL_PAD_T + 0.1 mm",
        "join",
        targets=[body],
    )
    box(
        cmds,
        f"{pfx}_Tpad_U6",
        [62.0, 7.0, "Z_WING_INNER - 0.1 mm"],
        9.0,
        6.0,
        "REAR_WING_DEPTH - THERMAL_PAD_T + 0.1 mm",
        "join",
        targets=[body],
    )

    # 8. RT1 103AT-2 NTC wire channel (3.0 mm wide zero-pinch trough into 21700 bay)
    box(
        cmds,
        f"{pfx}_RT1_Ch",
        ["54.0 mm - RT1_CH_W / 2", 9.8, -11.0],
        "RT1_CH_W",
        5.2,
        11.4,
        "cut",
        targets=[body],
    )

    # 8b. 2x GNSS Patch retention posts (compressed 2.0 mm EPDM foam -> 1.50 mm against patch underside)
    #     Span Y=[77.0, 87.0] across ramped brow step, anchored cleanly into -5.00 & -1.20 floor
    box(
        cmds,
        f"{pfx}_PatchPost_L",
        [74.0, 77.0, "Z_WING_INNER - 0.1 mm"],
        3.5,
        10.0,
        "Z_PATCH_BOT - PATCH_FOAM_T - (Z_WING_INNER - 0.1 mm)",
        "join",
        targets=[body],
    )
    box(
        cmds,
        f"{pfx}_PatchPost_R",
        [88.5, 77.0, "Z_WING_INNER - 0.1 mm"],
        3.5,
        10.0,
        "Z_PATCH_BOT - PATCH_FOAM_T - (Z_WING_INNER - 0.1 mm)",
        "join",
        targets=[body],
    )

    # 8c. 2x molded coax routing U-clip saddles (north + left apex, clear of U1 keepout & J2 bay)
    box(cmds, f"{pfx}_CoaxSad_T", [79.5, 88.8, -1.3], 5.0, 5.3, "2.0 mm - (-1.3 mm)", "join", targets=[body])
    box(cmds, f"{pfx}_CoaxSlot_T", [79.0, 89.7, -0.8], 6.0, 3.5, 3.2, "cut", targets=[body])
    box(cmds, f"{pfx}_CoaxSad_L", [65.8, 78.5, "Z_WING_INNER - 0.1 mm"], 5.4, 5.0, "2.0 mm - (Z_WING_INNER - 0.1 mm)", "join", targets=[body])
    box(cmds, f"{pfx}_CoaxSlot_L", [66.7, 78.0, -0.8], 3.6, 6.0, 3.2, "cut", targets=[body])

    # 9. Audit #3: 4x BatteryDoor M3 brass-insert bosses (2 left + 2 right, clear of J5 -15.6 by 1.2 mm)
    for bid, bx, by in BATTERY_DOOR_M3:
        cyl(
            cmds,
            f"{pfx}_DoorBoss_{bid}",
            [bx, by, "Z_REAR_INNER - 0.1 mm"],
            6.4,
            5.7,
            "join",
            targets=[body],
        )

    # 9b. BR1220 coin-cell door latch boss at (58.2, 52.0), clears BT1 & U1 keepout
    cyl(
        cmds,
        f"{pfx}_Br1220Boss",
        [58.2, 52.0, "Z_WING_INNER - 0.1 mm"],
        6.2,
        4.6,
        "join",
        targets=[body],
    )

    # 10. Audit #2: M8 mount variants
    if variant == "saddle_mount":
        # Primary flat-printable RearShell: 4x internal M3 brass-insert bosses for bolt-on M8Saddle
        for sid, sx, sy in SADDLE_MOUNTS:
            cyl(
                cmds,
                f"{pfx}_SadBoss_{sid}",
                [sx, sy, "Z_WING_INNER - 0.1 mm"],
                7.2,
                4.7,
                "join",
                targets=[body],
            )
            cyl(
                cmds,
                f"{pfx}_SadIns_{sid}",
                [sx, sy, "Z_WING_OUTER - 0.1 mm"],
                "M3_INSERT_DIA",
                4.5,
                "cut",
                targets=[body],
            )
    elif variant == "offset_boss":
        # Optional fixed flush-nested boss at (94.5, 55.5), Ø22.0 mm (wall 3.38 mm past hex corners!)
        # +2.1 mm clear of pod chamfer (Y=42.4), +3.4 mm clear of M3_4_TR CB (112, 55.12)
        cyl(
            cmds,
            f"{pfx}_M8_Boss",
            ["M8_OFFSET_X", "M8_OFFSET_Y", "Z_REAR_OUTER"],
            "M8_BOSS_OD",
            "Z_WING_INNER - Z_REAR_OUTER + 0.1 mm",
            "join",
            targets=[body],
        )
        cyl(
            cmds,
            f"{pfx}_M8_Bore",
            ["M8_OFFSET_X", "M8_OFFSET_Y", "Z_REAR_OUTER - 0.5 mm"],
            "M8_HOLE_DIA",
            "Z_WING_OUTER - Z_REAR_OUTER + 0.5 mm",
            "cut",
            targets=[body],
        )
        hex_r = 13.2 / math.sqrt(3.0)
        hex_pts = [
            [round(94.5 + hex_r * math.cos(math.radians(60 * k)), 4),
             round(55.5 + hex_r * math.sin(math.radians(60 * k)), 4)]
            for k in range(6)
        ]
        extrude_poly(
            cmds,
            f"{pfx}_M8_Hex",
            hex_pts,
            "Z_REAR_OUTER - 0.5 mm",
            7.0,
            "cut",
            targets=[body],
        )
    else:
        raise ValueError(f"Unknown M8 variant: {variant}")

    # 11. M3 through-holes + rear counterbores (3.2 mm deep -> 3.6 mm solid bearing!)
    for hid, hx, hy in M3_HOLES:
        cyl(
            cmds,
            f"{pfx}_M3Clr_{hid}",
            [hx, hy, "Z_WING_OUTER - 0.6 mm"],
            "M3_CLEAR_DIA",
            "REAR_WALL + REAR_WING_DEPTH + 1.2 mm",
            "cut",
            targets=[body],
        )
        cyl(
            cmds,
            f"{pfx}_M3CB_{hid}",
            [hx, hy, "Z_WING_OUTER - 0.4 mm"],
            "M3_CB_DIA",
            "3.2 mm",
            "cut",
            targets=[body],
        )

    # 12. Audit #3: Battery door opening, L-notched flush rabbet, and 4x M3 brass insert bores
    extrude_rect(
        cmds,
        f"{pfx}_DoorOpen",
        [31.5, 14.4],
        [105.6, 38.4],
        "Z_REAR_OUTER - 0.6 mm",
        "REAR_WALL + 1.2 mm",
        "cut",
        targets=[body],
    )
    extrude_poly(
        cmds,
        f"{pfx}_DoorRabbet",
        RABBET_POLY,
        "Z_REAR_OUTER - 0.4 mm",
        "DOOR_RABBET_D + 0.4 mm",
        "cut",
        targets=[body],
    )
    for bid, bx, by in BATTERY_DOOR_M3:
        cyl(
            cmds,
            f"{pfx}_DoorIns_{bid}",
            [bx, by, "Z_REAR_OUTER + DOOR_RABBET_D - 0.1 mm"],
            "M3_INSERT_DIA",
            4.5,
            "cut",
            targets=[body],
        )

    # 12b. BR1220 coin-cell door opening, flush outer rabbet & M3 insert bore over BT1 (70.0, 52.0)
    extrude_rect(
        cmds,
        f"{pfx}_Br1220Open",
        [61.0, 44.5],
        [79.0, 59.5],
        "Z_WING_OUTER - 0.6 mm",
        "REAR_WALL + 1.2 mm",
        "cut",
        targets=[body],
    )
    extrude_rect(
        cmds,
        f"{pfx}_Br1220Rabbet",
        [56.2, 43.3],
        [80.5, 60.7],
        "Z_WING_OUTER - 0.4 mm",
        "DOOR_RABBET_D + 0.4 mm",
        "cut",
        targets=[body],
    )
    cyl(
        cmds,
        f"{pfx}_Br1220Ins",
        [58.2, 52.0, "Z_WING_OUTER + DOOR_RABBET_D - 0.1 mm"],
        "M3_INSERT_DIA",
        4.3,
        "cut",
        targets=[body],
    )

    # 13. 3x BZ1 buzzer acoustic vent slots centered at exact (112.0, 14.5)
    for idx, bx in enumerate(BZ1_SLOTS_X, 1):
        box(
            cmds,
            f"{pfx}_BZSlot_{idx}",
            [bx - 0.6, 12.3, "Z_REAR_OUTER - 0.6 mm"],
            1.2,
            4.4,
            "REAR_WALL + 1.2 mm",
            "cut",
            targets=[body],
        )

    # 14. Lower port cutouts matching FrontShell
    box(
        cmds,
        f"{pfx}_Cut_J1_Relief",
        [-10.0, 26.8, -1.1],
        8.4,
        14.4,
        "Z_SPLIT - (-1.1 mm) + 0.5 mm",
        "cut",
        targets=[body],
    )
    box(
        cmds,
        f"{pfx}_Cut_J1_Pass",
        [-2.8, 27.2, -0.8],
        2.9,
        13.6,
        "Z_SPLIT - (-0.8 mm) + 0.5 mm",
        "cut",
        targets=[body],
    )
    box(
        cmds,
        f"{pfx}_Cut_J3",
        [131.5, 26.8, 1.0],
        10.5,
        14.4,
        "Z_SPLIT - 1.0 mm + 0.5 mm",
        "cut",
        targets=[body],
    )
    cyl(
        cmds,
        f"{pfx}_Cut_J3_Scoop",
        [141.0, 34.0, -2.0],
        16.0,
        4.5,
        "cut",
        targets=[body],
    )

    appearance(cmds, [body], "#2f3640" if variant == "saddle_mount" else "#2d3b42")


# ============================================================================
# PART 02B: BOLT-ON M8 SADDLE (Audit #2 — flat-printable, CoG stud at 66, 32)
# ============================================================================


def build_m8_saddle(cmds: list[dict[str, Any]], pfx: str = "MS", body: str = "M8Saddle") -> None:
    z_bot = "Z_REAR_OUTER - SADDLE_GAP - SADDLE_ARCH_T"
    # 1. Flat arch plate: lower bar, upper bar, central CoG beam (prints bottom-face down, ZERO supports!)
    box(
        cmds,
        f"{pfx}_BarLo",
        [29.5, 0.3, z_bot],
        73.0,
        8.4,
        "SADDLE_ARCH_T",
        "new",
        body_name=body,
    )
    box(
        cmds,
        f"{pfx}_BarHi",
        [45.0, 45.8, z_bot],
        48.0,
        8.4,
        "SADDLE_ARCH_T",
        "join",
        targets=[body],
    )
    box(
        cmds,
        f"{pfx}_Spine",
        ["M8_SADDLE_X - 7.0 mm", 0.3, z_bot],
        14.0,
        53.9,
        "SADDLE_ARCH_T",
        "join",
        targets=[body],
    )
    # 2. Central CoG M8 boss (Ø22.0 mm -> 3.38 mm radial wall around 13.2 mm AF hex corners!)
    cyl(
        cmds,
        f"{pfx}_M8Boss",
        ["M8_SADDLE_X", "M8_SADDLE_Y", z_bot],
        "M8_BOSS_OD",
        "SADDLE_ARCH_T",
        "join",
        targets=[body],
    )
    # 3. 4x vertical mounting legs rising to RearShell Tier 1 wing face (Z_WING_OUTER - 0.05 mm)
    for sid, sx, sy in SADDLE_MOUNTS:
        box(
            cmds,
            f"{pfx}_Leg_{sid}",
            [sx - 4.5, sy - 4.2, z_bot],
            9.0,
            8.4,
            "Z_WING_OUTER - 0.05 mm - (Z_REAR_OUTER - SADDLE_GAP - SADDLE_ARCH_T)",
            "join",
            targets=[body],
        )
        # M3 through-clearance hole + deep socket-head counterbore (uses standard M3x10 screws)
        cyl(
            cmds,
            f"{pfx}_M3Clr_{sid}",
            [sx, sy, "Z_REAR_OUTER - SADDLE_GAP - SADDLE_ARCH_T - 0.5 mm"],
            "M3_CLEAR_DIA",
            "Z_WING_OUTER - (Z_REAR_OUTER - SADDLE_GAP - SADDLE_ARCH_T) + 1.0 mm",
            "cut",
            targets=[body],
        )
        cyl(
            cmds,
            f"{pfx}_M3CB_{sid}",
            [sx, sy, "Z_REAR_OUTER - SADDLE_GAP - SADDLE_ARCH_T - 0.4 mm"],
            "M3_CB_DIA",
            17.6,
            "cut",
            targets=[body],
        )
    # 4. M8 clearance through-bore + captive DIN 934 hex nut pocket on door-facing side (3.5 mm deep)
    cyl(
        cmds,
        f"{pfx}_M8Bore",
        ["M8_SADDLE_X", "M8_SADDLE_Y", "Z_REAR_OUTER - SADDLE_GAP - SADDLE_ARCH_T - 0.5 mm"],
        "M8_HOLE_DIA",
        "SADDLE_ARCH_T + 1.0 mm",
        "cut",
        targets=[body],
    )
    hex_r = 13.2 / math.sqrt(3.0)
    hex_pts = [
        [round(66.0 + hex_r * math.cos(math.radians(60 * k)), 4),
         round(32.0 + hex_r * math.sin(math.radians(60 * k)), 4)]
        for k in range(6)
    ]
    extrude_poly(
        cmds,
        f"{pfx}_M8Hex",
        hex_pts,
        "Z_REAR_OUTER - SADDLE_GAP - 3.5 mm",
        4.0,
        "cut",
        targets=[body],
    )
    appearance(cmds, [body], "#3b4652")


# ============================================================================
# PART 03: BATTERY DOOR (Audit #3: 4x M3 screws into brass inserts, no tabs/ribs)
# ============================================================================


def build_battery_door(cmds: list[dict[str, Any]], pfx: str = "BD", body: str = "BatteryDoor") -> None:
    # L-notched flush outer plate inside rabbet (0.25 mm per-side clearance)
    extrude_poly(
        cmds,
        f"{pfx}_Plate",
        DOOR_PLATE_POLY_EXPR,
        "Z_REAR_OUTER",
        "DOOR_RABBET_D",
        "new",
        body_name=body,
    )
    # Inner plug fitting inside door opening (flush at Z_REAR_INNER -> exact REAR_WALL = 1.8 mm total!)
    box(
        cmds,
        f"{pfx}_Plug",
        ["31.5 mm + DOOR_CLEAR", "14.4 mm + DOOR_CLEAR", "Z_REAR_OUTER + DOOR_RABBET_D"],
        "74.1 mm - 2 * DOOR_CLEAR",
        "24.0 mm - 2 * DOOR_CLEAR",
        "REAR_WALL - DOOR_RABBET_D",
        "join",
        targets=[body],
    )
    # 4x M3 clearance holes + shallow counterbores (2 left + 2 right, zero plastic tabs, zero ribs)
    for bid, bx, by in BATTERY_DOOR_M3:
        cyl(
            cmds,
            f"{pfx}_M3Clr_{bid}",
            [bx, by, "Z_REAR_OUTER - 0.4 mm"],
            "M3_CLEAR_DIA",
            "DOOR_RABBET_D + 0.8 mm",
            "cut",
            targets=[body],
        )
        cyl(
            cmds,
            f"{pfx}_M3CB_{bid}",
            [bx, by, "Z_REAR_OUTER - 0.15 mm"],
            6.0,
            0.65,
            "cut",
            targets=[body],
        )
    appearance(cmds, [body], "#d95b26")


# ============================================================================
# PART 03B: BR1220 COIN-CELL DOOR (flush access over BT1 70.0, 52.0)
# ============================================================================


def build_br1220_door(cmds: list[dict[str, Any]], pfx: str = "BR", body: str = "Br1220Door") -> None:
    extrude_rect(
        cmds,
        f"{pfx}_Plate",
        ["56.2 mm + DOOR_CLEAR", "43.3 mm + DOOR_CLEAR"],
        ["80.5 mm - DOOR_CLEAR", "60.7 mm - DOOR_CLEAR"],
        "Z_WING_OUTER",
        "DOOR_RABBET_D",
        "new",
        body_name=body,
    )
    box(
        cmds,
        f"{pfx}_Plug",
        ["61.0 mm + DOOR_CLEAR", "44.5 mm + DOOR_CLEAR", "Z_WING_OUTER + DOOR_RABBET_D"],
        "18.0 mm - 2 * DOOR_CLEAR",
        "15.0 mm - 2 * DOOR_CLEAR",
        "REAR_WALL - DOOR_RABBET_D",
        "join",
        targets=[body],
    )
    for idx, (ty0, ty1) in enumerate([(46.5, 50.0), (54.0, 57.5)], 1):
        box(cmds, f"{pfx}_TabRiser_{idx}", [78.5, ty0, "Z_WING_INNER - 0.2 mm"], 0.5, ty1 - ty0, 1.4, "join", targets=[body])
        box(cmds, f"{pfx}_Tab_{idx}", [78.75, ty0, "Z_WING_INNER"], 2.45, ty1 - ty0, 1.2, "join", targets=[body])
    cyl(cmds, f"{pfx}_M3Clr", [58.2, 52.0, "Z_WING_OUTER - 0.4 mm"], "M3_CLEAR_DIA", "DOOR_RABBET_D + 0.8 mm", "cut", targets=[body])
    cyl(cmds, f"{pfx}_M3CB", [58.2, 52.0, "Z_WING_OUTER - 0.15 mm"], 6.0, 0.65, "cut", targets=[body])
    appearance(cmds, [body], "#d95b26")


# ============================================================================
# PART 03C: CONTINUOUS U2/U6 THERMAL BRIDGE (clamps IC tops to slim rear wall)
# ============================================================================


def build_thermal_bridge(cmds: list[dict[str, Any]], pfx: str = "TB", body: str = "ThermalBridge") -> None:
    box(
        cmds,
        f"{pfx}_Spine",
        [43.8, -2.20, -3.15],
        25.2,
        1.85,
        "5.90 mm - (-3.15 mm)",
        "new",
        body_name=body,
    )
    box(
        cmds,
        f"{pfx}_Foot",
        [43.8, -0.75, "Z_WING_INNER + 0.05 mm"],
        25.2,
        2.20,
        "-3.05 mm - (Z_WING_INNER + 0.05 mm)",
        "join",
        targets=[body],
    )
    box(
        cmds,
        f"{pfx}_Arm_U2",
        [43.8, -0.45, "PCB_T + 0.75 mm + THERMAL_PAD_T"],
        5.4,
        13.45,
        "5.90 mm - (PCB_T + 0.75 mm + THERMAL_PAD_T)",
        "join",
        targets=[body],
    )
    box(
        cmds,
        f"{pfx}_Arm_U6",
        [63.8, -0.45, "PCB_T + 0.90 mm + THERMAL_PAD_T"],
        5.2,
        13.95,
        "5.90 mm - (PCB_T + 0.90 mm + THERMAL_PAD_T)",
        "join",
        targets=[body],
    )
    appearance(cmds, [body], "#8fa4b8")


# ============================================================================
# PART 04: LED DIFFUSER (Audit #1 — thin flat plate ONLY, zero baffle walls!)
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
    appearance(cmds, [body], "#d8eef8")


# ============================================================================
# PART 05: BUTTON CAPS x4 (SW1-SW4 — RIGID ASA/PETG/PA6-CF, NOT TPU!)
# ============================================================================


def build_button_caps(cmds: list[dict[str, Any]], pfx: str = "BC") -> list[str]:
    names: list[str] = []
    for sid, sx, sy in BUTTONS:
        body = f"ButtonCap_{sid}"
        names.append(body)
        cyl(
            cmds,
            f"{pfx}_Cap_{sid}",
            [sx, sy, "Z_FRONT_INNER + 0.4 mm"],
            "BTN_CAP_DIA",
            "FRONT_WALL + BTN_PROTRUDE - 0.4 mm",
            "new",
            body_name=body,
        )
        loft_circles(
            cmds,
            f"{pfx}_CapTop_{sid}",
            [sx, sy],
            "BTN_CAP_DIA",
            "Z_FRONT_OUTER + BTN_PROTRUDE - 0.45 mm",
            "BTN_CAP_DIA - 1.0 mm",
            "Z_FRONT_OUTER + BTN_PROTRUDE + 0.2 mm",
            "join",
            targets=[body],
        )
        cyl(
            cmds,
            f"{pfx}_Shaft_{sid}",
            [sx, sy, "Z_FRONT_INNER - BTN_GUIDE_DEPTH - 0.5 mm"],
            "BTN_SHAFT_DIA",
            "BTN_GUIDE_DEPTH + 1.0 mm",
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
        cyl(
            cmds,
            f"{pfx}_Stem_{sid}",
            [sx, sy, "PCB_T + SW_HEIGHT + 0.25 mm"],
            "BTN_SHAFT_DIA",
            "Z_FRONT_INNER - BTN_GUIDE_DEPTH - 1.55 mm - (PCB_T + SW_HEIGHT + 0.25 mm)",
            "join",
            targets=[body],
        )
    appearance(cmds, names, "#d93829")
    return names


# ============================================================================
# PART 06: TEST-FIT JIG (exact v2.3 slimmed outline, 2.0 mm fast check print)
# ============================================================================


def build_test_fit_jig(cmds: list[dict[str, Any]], pfx: str = "TJ", body: str = "TestFitJig") -> None:
    extrude_poly(cmds, f"{pfx}_Plate", outer_poly_expr(), 0.0, "JIG_T", "new", body_name=body)
    for hid, hx, hy in M3_HOLES:
        cyl(cmds, f"{pfx}_M3_{hid}", [hx, hy, -0.5], "M3_CLEAR_DIA", "JIG_T + 1.0 mm", "cut", targets=[body])
    for idx, (px, py) in enumerate(J5_PEGS, 1):
        cyl(cmds, f"{pfx}_Peg_{idx}", [px, py, -0.5], 4.2, "JIG_T + 1.0 mm", "cut", targets=[body])
    for sid, sx, sy in BUTTONS:
        cyl(cmds, f"{pfx}_Btn_{sid}", [sx, sy, -0.5], "BTN_HOLE_DIA", "JIG_T + 1.0 mm", "cut", targets=[body])
    extrude_rect(
        cmds,
        f"{pfx}_LED",
        ["LED_ROW_X - LED_SLOT_W / 2", "LED_ROW_Y - LED_SLOT_H / 2"],
        ["LED_ROW_X + LED_SLOT_W / 2", "LED_ROW_Y + LED_SLOT_H / 2"],
        -0.5,
        "JIG_T + 1.0 mm",
        "cut",
        targets=[body],
    )
    extrude_rounded_rect(cmds, f"{pfx}_AntNotch", [24.5, 62.3], [44.5, 69.5], 1.35, -0.5, "JIG_T + 1.0 mm", "cut", targets=[body])
    extrude_rect(cmds, f"{pfx}_J6", [17.0, 11.87], [21.0, 48.87], -0.5, "JIG_T + 1.0 mm", "cut", targets=[body])
    extrude_rect(cmds, f"{pfx}_PatchBay", [68.6, 67.6], [97.4, 96.4], -0.5, "JIG_T + 1.0 mm", "cut", targets=[body])
    extrude_rect(cmds, f"{pfx}_BT1", [61.0, 44.5], [79.0, 59.5], -0.5, "JIG_T + 1.0 mm", "cut", targets=[body])
    cyl(cmds, f"{pfx}_BZ1", [112.0, 14.5, -0.5], 5.5, "JIG_T + 1.0 mm", "cut", targets=[body])
    cyl(cmds, f"{pfx}_RT1", [54.0, 11.12, -0.5], 2.6, "JIG_T + 1.0 mm", "cut", targets=[body])
    box(cmds, f"{pfx}_J1", [-10.0, 27.2, -0.5], 12.5, 13.6, "JIG_T + 1.0 mm", "cut", targets=[body])
    box(cmds, f"{pfx}_J3", [131.5, 26.8, -0.5], 10.5, 14.4, "JIG_T + 1.0 mm", "cut", targets=[body])
    box(cmds, f"{pfx}_J2", [108.3, "PCB_H - 1.5 mm", -0.5], 8.4, 11.5, "JIG_T + 1.0 mm", "cut", targets=[body])
    box(cmds, f"{pfx}_J4", [97.4, "PCB_H - 1.5 mm", -0.5], 8.2, 7.0, "JIG_T + 1.0 mm", "cut", targets=[body])
    appearance(cmds, [body], "#3b82b6")


# ============================================================================
# INTERNAL GNSS PATCH, 90 DEG SMA PLUG, RG174 COAX (R>=10.5), FOAM & PADS
# ============================================================================


def build_gnss_and_thermal_hardware(cmds: list[dict[str, Any]], include_pads: bool = True) -> list[str]:
    names: list[str] = []

    # 1. GNSS active patch ceramic (25 x 25 x 4.0 mm, ceramic-up under 1.30 mm radome, Y=[69.5..94.5])
    box(
        cmds,
        "GNSS_Cer_B",
        [70.5, 69.5, "Z_PATCH_CEIL - 4.05 mm"],
        "PATCH_CERAMIC_W",
        "PATCH_CERAMIC_W",
        4.0,
        "new",
        body_name="GNSS_Patch_Ceramic",
    )
    appearance(cmds, ["GNSS_Patch_Ceramic"], "#e5dcc8")
    names.append("GNSS_Patch_Ceramic")

    # 2. Shielded patch base (28 x 28 x 3.45 mm, Y=[68.0..96.0])
    box(
        cmds,
        "GNSS_Base_B",
        [69.0, 68.0, "Z_PATCH_CEIL - 7.50 mm"],
        "PATCH_BASE_W",
        "PATCH_BASE_W",
        3.45,
        "new",
        body_name="GNSS_Patch_Base",
    )
    appearance(cmds, ["GNSS_Patch_Base"], "#7d8792")
    names.append("GNSS_Patch_Base")

    # 3. 2x compressed EPDM retention foam pads (2.0 mm nominal @25% -> 1.50 mm bay, 1.40 mm CAD solid)
    box(
        cmds,
        "GNSS_Foam_LB",
        [74.0, 77.0, "Z_PATCH_BOT - PATCH_FOAM_T + 0.05 mm"],
        3.5,
        10.0,
        "PATCH_FOAM_T - 0.1 mm",
        "new",
        body_name="GNSS_Foam_L",
    )
    box(
        cmds,
        "GNSS_Foam_RB",
        [88.5, 77.0, "Z_PATCH_BOT - PATCH_FOAM_T + 0.05 mm"],
        3.5,
        10.0,
        "PATCH_FOAM_T - 0.1 mm",
        "new",
        body_name="GNSS_Foam_R",
    )
    appearance(cmds, ["GNSS_Foam_L", "GNSS_Foam_R"], "#2e3440")
    names.extend(["GNSS_Foam_L", "GNSS_Foam_R"])

    # 4. Audit #4: 90 deg right-angle SMA male plug on J2 (112.5, 69.6..84.0, Z=0.80 -> 16.0 mm past Y=68)
    hex_r = 8.0 / math.sqrt(3.0)
    hex_pts = [
        [round(hex_r * math.cos(math.radians(60 * k)), 4),
         round(hex_r * math.sin(math.radians(60 * k)), 4)]
        for k in range(6)
    ]
    cmds.append(
        cmd(
            "sketch.create",
            {
                "plane": {"origin": [112.5, 69.6, 0.80], "x_dir": [0, 0, 1], "y_dir": [1, 0, 0]},
                "name": "SMA_Hex_Sk",
            },
        )
    )
    cmds.append(cmd("sketch.line", {"points": hex_pts, "closed": True, "sketch": "SMA_Hex_Sk"}))
    cmds.append(cmd("sketch.finish", {}))
    cmds.append(
        cmd(
            "solid.extrude",
            {
                "sketch": "SMA_Hex_Sk",
                "distance": 8.0,
                "operation": "new",
                "body_name": "GNSS_SMA_Plug",
                "name": "SMA_Hex_Ex",
            },
        )
    )
    # Hollow thread bore clearing J2 barrel (Ø6.35, Y=69.5..77.5) by 0.05 mm radial & 0.02 mm axial
    cyl(cmds, "SMA_Bore", [112.5, 69.5, 0.80], 6.45, 8.02, "cut", targets=["GNSS_SMA_Plug"], axis=[0, 1, 0])
    # Right-angle elbow block (joins solidly to hex nut back Y=77.60, extends to Y=84.00)
    box(cmds, "SMA_Elbow", [109.25, 77.55, -2.45], 6.5, 6.45, 6.5, "join", targets=["GNSS_SMA_Plug"])
    # Side crimp ferrule pointing -X
    cyl(cmds, "SMA_Ferrule", [109.25, 80.65, 0.80], 4.2, 5.0, "join", targets=["GNSS_SMA_Plug"], axis=[-1, 0, 0])
    appearance(cmds, ["GNSS_SMA_Plug"], "#d4a83b")
    names.append("GNSS_SMA_Plug")

    # 5. Compact ~79.5 mm RG174 Ø2.8 mm coax (exact C1-tangent arcs, min R = 10.50 mm >= 10.0 mm!)
    c2x = 104.25 - 21.6 * math.cos(math.radians(30.0))
    p1x = 104.25 - 10.8 * math.cos(math.radians(30.0))
    p1y = 91.45 - 10.8 * math.sin(math.radians(30.0))

    cmds.append(cmd("sketch.create", {"plane": "XY", "offset": 0.80, "name": "CoaxSk1"}))
    # a1: center (104.25, 91.45), 60 deg CW from (104.25, 80.65) to p1
    cmds.append(cmd("sketch.arc.center_point", {"center": [104.25, 91.45], "start": [p1x, p1y], "end": [104.25, 80.65], "sketch": "CoaxSk1"}))
    # a2: center (c2x, 80.65), 60 deg CCW from p1 to (c2x, 91.45)
    cmds.append(cmd("sketch.arc.center_point", {"center": [c2x, 80.65], "start": [p1x, p1y], "end": [c2x, 91.45], "sketch": "CoaxSk1"}))
    # l1: top straight to left apex
    cmds.append(cmd("sketch.line", {"points": [[c2x, 91.45], [79.0, 91.45]], "sketch": "CoaxSk1"}))
    # a3: center (79.0, 80.95), 180 deg CCW from (79.0, 91.45) to (79.0, 70.45)
    cmds.append(cmd("sketch.arc.center_point", {"center": [79.0, 80.95], "start": [79.0, 91.45], "end": [79.0, 70.45], "sketch": "CoaxSk1"}))
    # l2: bottom straight into vertical bend start (83.0, 70.45)
    cmds.append(cmd("sketch.line", {"points": [[79.0, 70.45], [83.0, 70.45]], "sketch": "CoaxSk1"}))
    cmds.append(cmd("sketch.finish", {}))
    cmds.append(
        cmd(
            "solid.pipe",
            {
                "path_sketch": "CoaxSk1",
                "path": ["a1", "a2", "l1", "a3", "l2"],
                "diameter": 2.8,
                "operation": "new",
                "body_name": "GNSS_Coax",
                "name": "CoaxPipe1",
            },
        )
    )
    # Sk2 (XZ plane at Y=70.45): R=10.5 mm upward arc 67.3 deg CCW from (83.0, 70.45, 0.80) to (92.69, 70.45, 7.25)
    ang4 = math.radians(67.3)
    ex4 = round(10.5 * math.sin(ang4), 4)
    ey4 = round(-10.5 * math.cos(ang4), 4)
    cmds.append(
        cmd(
            "sketch.create",
            {
                "plane": {"origin": [83.0, 70.45, 11.30], "x_dir": [1.0, 0.0, 0.0], "y_dir": [0.0, 0.0, 1.0]},
                "name": "CoaxSk2",
            },
        )
    )
    cmds.append(
        cmd(
            "sketch.arc.center_point",
            {"center": [0.0, 0.0], "start": [0.0, -10.5], "end": [ex4, ey4], "sketch": "CoaxSk2"},
        )
    )
    cmds.append(cmd("sketch.finish", {}))
    cmds.append(
        cmd(
            "solid.pipe",
            {
                "path_sketch": "CoaxSk2",
                "path": ["a1"],
                "diameter": 2.8,
                "operation": "join",
                "targets": ["GNSS_Coax"],
                "name": "CoaxPipe2",
            },
        )
    )
    # Short strain-relief boot pointing +Z (stops below Z_PATCH_BOT = 8.54 @ J6=5.5 -> zero interference at both J6=5.5 & 8.5)
    cyl(
        cmds,
        "CoaxBoot",
        [round(83.0 + ex4, 3), 70.45, round(11.30 + ey4, 3)],
        3.4,
        1.0,
        "join",
        targets=["GNSS_Coax"],
        axis=[0, 0, 1],
    )
    appearance(cmds, ["GNSS_Coax"], "#181c22")
    names.append("GNSS_Coax")

    # 6. 4x electrically insulating silicone thermal pads (2.0 mm nominal @20% -> 1.60 mm)
    if include_pads:
        pads = [
            ("ThermalPad_U2_Top", [44.0, 8.0, "PCB_T + 0.77 mm"], 5.0, 5.0, "THERMAL_PAD_T - 0.04 mm"),
            ("ThermalPad_U6_Top", [64.0, 9.5, "PCB_T + 0.92 mm"], 5.0, 4.0, "THERMAL_PAD_T - 0.04 mm"),
            ("ThermalPad_U2_Bot", [42.5, 6.25, "-THERMAL_PAD_T + 0.02 mm"], 8.0, 6.5, "THERMAL_PAD_T - 0.04 mm"),
            ("ThermalPad_U6_Bot", [62.5, 7.0, "-THERMAL_PAD_T + 0.02 mm"], 8.0, 6.0, "THERMAL_PAD_T - 0.04 mm"),
        ]
        for bname, corner, l, w, h in pads:
            box(cmds, f"{bname}_B", corner, l, w, h, "new", body_name=bname)
            names.append(bname)
        appearance(cmds, ["ThermalPad_U2_Top", "ThermalPad_U6_Top", "ThermalPad_U2_Bot", "ThermalPad_U6_Bot"], "#4fb3bf")

    return names


# ============================================================================
# 3D PCB MODEL (read-only from actual Gerber GKO outline + cpl.csv)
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
        "size_xyz_mm": [98.0, 56.34, 5.8], "z_min_mm": 12.64,
        "height_basis": "measured (build_msp3520_step.py / MSP3520_Size.pdf)",
    })

    j6 = cpl["J6"]
    box(cmds, "J6_Hdr", [j6["x"] - 1.27, j6["y"] - 17.78, "PCB_T"], 2.54, 35.56, "J6_HEIGHT", "new", body_name="PCB_J6")
    appearance(cmds, ["PCB_J6"], "#1f2328")
    rec("J6", "T", (2.54, 35.56, 8.5), 1.6, "blueprint parametric (8.5 std / 5.5 low-profile; caliper-verify)")

    u2 = cpl["U2"]
    box(cmds, "U2_Body", [u2["x"] - 2.0, u2["y"] - 2.0, "PCB_T"], 4.0, 4.0, 0.75, "new", body_name="PCB_U2")
    appearance(cmds, ["PCB_U2"], "#252930")
    rec("U2", "T", (4.0, 4.0, 0.75), 1.6, "datasheet (C468236 WQFN-24: 4.0x4.0x0.75)")

    u6 = cpl["U6"]
    box(cmds, "U6_Body", [u6["x"] - 2.0, u6["y"] - 1.5, "PCB_T"], 4.0, 3.0, 0.90, "new", body_name="PCB_U6")
    appearance(cmds, ["PCB_U6"], "#252930")
    rec("U6", "T", (4.0, 3.0, 0.90), 1.6, "datasheet (C15483 VSON-14: 4.0x3.0x0.90)")

    u4 = cpl["U4"]
    box(cmds, "U4_Body", [u4["x"] - 8.0, u4["y"] - 6.1, "PCB_T"], 16.0, 12.2, 2.40, "new", body_name="PCB_U4")
    appearance(cmds, ["PCB_U4"], "#b0b8c0")
    rec("U4", "T", (16.0, 12.2, 2.40), 1.6, "datasheet (C49652916 NEO-M9N: 16.0x12.2x2.40)")

    u5 = cpl["U5"]
    box(cmds, "U5_Body", [u5["x"] - 1.5, u5["y"] - 1.25, "PCB_T"], 3.0, 2.5, 0.83, "new", body_name="PCB_U5")
    appearance(cmds, ["PCB_U5"], "#2b3038")
    rec("U5", "T", (3.0, 2.5, 0.83), 1.6, "datasheet (C22461202 LSM6DSV32X: 3.0x2.5x0.83)")

    bz = cpl["BZ1"]
    box(cmds, "BZ1_Body", [bz["x"] - 2.5, bz["y"] - 2.75, "PCB_T"], 5.0, 5.5, 2.00, "new", body_name="PCB_BZ1")
    appearance(cmds, ["PCB_BZ1"], "#1e2228")
    rec("BZ1", "T", (5.0, 5.5, 2.00), 1.6, "datasheet/blueprint (C94598 MLT-5020: 5.0x5.5x2.0)")

    for i in range(1, 6):
        ref = f"LED{i}"
        led = cpl[ref]
        col = "#22d45e" if i <= 2 else ("#f2c518" if i == 3 else "#f03528")
        box(cmds, f"{ref}_Body", [led["x"] - 1.75, led["y"] - 1.85, "PCB_T"], 3.5, 3.7, 1.10, "new", body_name=f"PCB_{ref}")
        appearance(cmds, [f"PCB_{ref}"], col)
        rec(ref, "T", (3.5, 3.7, 1.10), 1.6, "datasheet (C2886570 SK6812mini-012: 3.7x3.5x1.1)")

    j5 = cpl["J5"]
    box(cmds, "J5_Body", [j5["x"] - 41.25, j5["y"] - 12.5, -15.6], 82.5, 25.0, 15.6, "new", body_name="PCB_J5_Holder")
    box(cmds, "J5_Tabs", [j5["x"] - 46.3, j5["y"] - 4.25, -1.2], 92.6, 8.5, 1.2, "join", targets=["PCB_J5_Holder"])
    cyl(cmds, "J5_CellCavity", [j5["x"] - 35.5, j5["y"], -11.5], 21.5, 71.0, "cut", targets=["PCB_J5_Holder"], axis=[1, 0, 0])
    appearance(cmds, ["PCB_J5_Holder"], "#1c2026")
    rec("J5", "B", (92.6, 25.0, 15.6), -15.6, "datasheet (C20606791 BH-21700-B1BJ001: 82.5x25.0x15.6, 92.6 w/ tabs)")

    cyl(cmds, "Cell_21700", [j5["x"] - 35.1, j5["y"], -11.5], 21.2, 70.2, "new", body_name="PCB_Cell_21700", axis=[1, 0, 0])
    appearance(cmds, ["PCB_Cell_21700"], "#2566b0")
    prov.append({
        "ref": "CELL_21700", "x_mm": j5["x"], "y_mm": j5["y"], "side": "B", "rot_deg": 0,
        "size_xyz_mm": [70.2, 21.2, 21.2], "z_min_mm": -22.1,
        "height_basis": "assumed (standard unprotected flat-top 21700; owner caliper-verify)",
    })

    bt = cpl["BT1"]
    box(cmds, "BT1_Body", [bt["x"] - 8.0, bt["y"] - 6.75, -4.5], 16.0, 13.5, 4.5, "new", body_name="PCB_BT1")
    appearance(cmds, ["PCB_BT1"], "#78808c")
    rec("BT1", "B", (16.0, 13.5, 4.5), -4.5, "assumed (BAT-SMD_CR1220-2; owner caliper-verify)")

    for sid, _, _ in BUTTONS:
        sw = cpl[sid]
        box(cmds, f"{sid}_Body", [sw["x"] - 2.6, sw["y"] - 2.6, "PCB_T"], 5.2, 5.2, "SW_HEIGHT", "new", body_name=f"PCB_{sid}")
        appearance(cmds, [f"PCB_{sid}"], "#c9a838")
        rec(sid, "T", (5.2, 5.2, 1.5), 1.6, "XY footprint 5.2x5.2, height assumed 1.5 (caliper-verify)")

    j1 = cpl["J1"]
    box(cmds, "J1_Body", [0.2, j1["y"] - 4.47, "PCB_T"], 8.0, 8.94, 3.20, "new", body_name="PCB_J1_USBC")
    appearance(cmds, ["PCB_J1_USBC"], "#b8c0c8")
    rec("J1", "T", (8.0, 8.94, 3.20), 1.6, "assumed/typical USB-C 16P 3.20 mm height (C2765186)")

    j2 = cpl["J2"]
    box(cmds, "J2_BodyU", [j2["x"] - 3.25, 62.5, "PCB_T"], 6.5, 5.5, 2.45, "new", body_name="PCB_J2_SMA")
    box(cmds, "J2_BodyL", [j2["x"] - 3.25, 62.5, -2.45], 6.5, 5.5, 2.45, "join", targets=["PCB_J2_SMA"])
    box(cmds, "J2_Flange", [j2["x"] - 3.25, 68.0, -2.45], 6.5, 1.5, 6.5, "join", targets=["PCB_J2_SMA"])
    cyl(cmds, "J2_Barrel", [j2["x"], 69.5, "PCB_T / 2"], 6.35, 8.0, "join", targets=["PCB_J2_SMA"], axis=[0, 1, 0])
    appearance(cmds, ["PCB_J2_SMA"], "#d4a83b")
    rec("J2", "Edge", (6.5, 15.0, 6.5), -2.45, "datasheet (C530661 KH-SMA-KE8-G: 6.5x6.5x13.5 edge-straddle)")

    j3 = cpl["J3"]
    box(cmds, "J3_Body", [117.5, j3["y"] - 7.0, "PCB_T"], 14.5, 14.0, 1.85, "new", body_name="PCB_J3_MicroSD")
    appearance(cmds, ["PCB_J3_MicroSD"], "#b0b8c2")
    rec("J3", "T", (14.5, 14.0, 1.85), 1.6, "assumed TF-01A typical height 1.85 mm (C91145)")

    j4 = cpl["J4"]
    box(cmds, "J4_Body", [j4["x"] - 3.0, j4["y"] - 2.125, "PCB_T"], 6.0, 4.25, 2.95, "new", body_name="PCB_J4_SH10")
    appearance(cmds, ["PCB_J4_SH10"], "#e8e6e0")
    rec("J4", "T", (6.0, 4.25, 2.95), 1.6, "datasheet (C160404 SM04B-SRSS-TB: 6.0x4.25x2.95)")

    for lref in ("L1", "L2", "L3"):
        lv = cpl[lref]
        box(cmds, f"{lref}_Body", [lv["x"] - 2.0, lv["y"] - 2.0, "PCB_T"], 4.0, 4.0, 2.0, "new", body_name=f"PCB_{lref}")
        appearance(cmds, [f"PCB_{lref}"], "#4a4e54")
        rec(lref, "T", (4.0, 4.0, 2.0), 1.6, "datasheet (C135262/C354573: 4.0x4.0x2.0)")

    rt = cpl["RT1"]
    box(cmds, "RT1_Body", [rt["x"] - 1.2, rt["y"] - 1.2, "PCB_T"], 2.4, 2.4, 1.8, "new", body_name="PCB_RT1")
    appearance(cmds, ["PCB_RT1"], "#3a8c5c")
    rec("RT1", "T", (2.4, 2.4, 1.8), 1.6, "assumed 103AT-2 lead header (manual wire to 21700 cell)")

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
    variant: str = "saddle_mount",
    include_saddle: bool = True,
    include_pcb: bool = False,
    exploded: bool = False,
    cutaway: bool = False,
) -> None:
    print(f"Building assembly {name} ...")
    cmds: list[dict[str, Any]] = []
    add_params(cmds)
    build_front_shell(cmds)
    build_rear_shell(cmds, variant=variant)
    if include_saddle and variant == "saddle_mount":
        build_m8_saddle(cmds)
    build_battery_door(cmds)
    build_br1220_door(cmds)
    build_thermal_bridge(cmds)
    build_led_diffuser(cmds)
    btn_names = build_button_caps(cmds)
    hw_names: list[str] = []
    if include_pcb:
        build_pcb_3d(cmds, cpl, gko)
        hw_names = build_gnss_and_thermal_hardware(cmds, include_pads=True)
    if cutaway:
        box(cmds, "Cut_Brow", [67.0, 67.0, 11.0], 72.0, 34.0, 12.0, "cut", targets=["FrontShell"])
        box(cmds, "Cut_FrontQuad", [-10.0, -10.0, 2.0], 54.0, 56.0, 24.0, "cut", targets=["FrontShell"])
        box(cmds, "Cut_RearQuad", [-10.0, -10.0, -28.0], 46.0, 36.0, 28.0, "cut", targets=["RearShell"])
    if exploded:
        gnss_names = [n for n in hw_names if n.startswith("GNSS_")]
        cmds.append(cmd("solid.move", {"bodies": btn_names, "translate": [0, 0, 44], "name": "Exp_Btns"}))
        cmds.append(cmd("solid.move", {"bodies": ["LedDiffuser"], "translate": [0, 0, 33], "name": "Exp_Diff"}))
        cmds.append(cmd("solid.move", {"bodies": ["FrontShell"], "translate": [0, 0, 21], "name": "Exp_Front"}))
        if gnss_names:
            cmds.append(cmd("solid.move", {"bodies": gnss_names, "translate": [0, 0, 10], "name": "Exp_GNSS"}))
        cmds.append(cmd("solid.move", {"bodies": ["ThermalBridge"], "translate": [0, 0, 5], "name": "Exp_TB"}))
        cmds.append(cmd("solid.move", {"bodies": ["RearShell"], "translate": [0, 0, -16], "name": "Exp_Rear"}))
        cmds.append(cmd("solid.move", {"bodies": ["Br1220Door"], "translate": [0, 0, -28], "name": "Exp_BRDoor"}))
        cmds.append(cmd("solid.move", {"bodies": ["BatteryDoor"], "translate": [0, 0, -35], "name": "Exp_Door"}))
        if include_saddle and variant == "saddle_mount":
            cmds.append(cmd("solid.move", {"bodies": ["M8Saddle"], "translate": [0, 0, -49], "name": "Exp_Saddle"}))
    script_path = write_script(name, cmds)
    sc_path = SC_DIR / f"{name}.sc"
    run_cli(["run", str(script_path), "--save", str(sc_path), "--quiet"])


def main() -> None:
    for d in (SC_DIR, SCRIPTS_DIR, STEP_DIR, STL_DIR, REPORTS_DIR):
        d.mkdir(parents=True, exist_ok=True)

    gko, cpl, _ = load_pcb_inputs()
    print(f"Loaded Gerber GKO: {gko['width']:.3f} x {gko['height']:.3f} mm, ant notch Y={gko['ant_notch_min_y']:.3f} mm, {len(cpl)} CPL parts")

    # 10 standalone printable parts (.sc + .step + fine .stl)
    build_part("front_shell", build_front_shell)
    build_part("rear_shell", lambda c: build_rear_shell(c, variant="saddle_mount"))
    build_part("m8_saddle", build_m8_saddle)
    build_part("rear_shell_offset_boss", lambda c: build_rear_shell(c, variant="offset_boss"))
    build_part("battery_door", build_battery_door)
    build_part("br1220_door", build_br1220_door)
    build_part("thermal_bridge", build_thermal_bridge)
    build_part("led_diffuser", build_led_diffuser)
    build_part("button_caps", build_button_caps)
    build_part("test_fit_jig", build_test_fit_jig)

    # GNSS patch + 90 deg SMA + RG174 coax + foam reference model (.sc + .step)
    build_part("gnss_antenna", lambda c: build_gnss_and_thermal_hardware(c, include_pads=False), export_step=True, export_stl=False)

    # 3D PCB model (.sc + .step) + provenance JSON
    prov_box: list[dict[str, Any]] = []

    def _build_pcb(c: list[dict[str, Any]]) -> None:
        prov_box.extend(build_pcb_3d(c, cpl, gko))

    build_part("pcb_3d", _build_pcb, export_step=True, export_stl=False)
    (REPORTS_DIR / "pcb_3d_provenance.json").write_text(json.dumps({"gko": gko, "components": prov_box}, indent=2) + "\n")

    # Low-profile J6=5.5 exports for owner optional slim build
    for part in ("front_shell", "led_diffuser", "button_caps", "gnss_antenna"):
        args = [
            "run", "--in", str(SC_DIR / f"{part}.sc"),
            "--param", "J6_HEIGHT=5.5",
            "--out", str(STEP_DIR / f"{part}_j6_5p5.step"),
            "--quiet",
        ]
        if part != "gnss_antenna":
            args += ["--out", str(STL_DIR / f"{part}_j6_5p5.stl"), "--quality", "fine"]
        print(f"Exporting {part} @ J6_HEIGHT=5.5 ...")
        run_cli(args)

    # 7 Assemblies
    build_assembly("assembly", cpl, gko, variant="saddle_mount", include_saddle=True, include_pcb=False)
    build_assembly("assembly_no_saddle", cpl, gko, variant="saddle_mount", include_saddle=False, include_pcb=False)
    build_assembly("assembly_offset_boss", cpl, gko, variant="offset_boss", include_saddle=False, include_pcb=False)
    build_assembly("assembly_with_pcb", cpl, gko, variant="saddle_mount", include_saddle=True, include_pcb=True)
    build_assembly("assembly_offset_boss_with_pcb", cpl, gko, variant="offset_boss", include_saddle=False, include_pcb=True)
    build_assembly("assembly_exploded", cpl, gko, variant="saddle_mount", include_saddle=True, include_pcb=True, exploded=True)
    build_assembly("assembly_cutaway", cpl, gko, variant="saddle_mount", include_saddle=False, include_pcb=True, cutaway=True)

    print("All v2.3 slim parts, M8Saddle, GNSS hardware, 3D PCB, and assemblies built successfully.")


if __name__ == "__main__":
    main()
