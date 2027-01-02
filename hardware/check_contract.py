#!/usr/bin/env python3
"""Deterministic gate: verify exported RaceBox artifacts against hardware/interface-contract.json."""
import argparse
import csv
import hashlib
import json
import math
import os
import re
import sys
import zipfile
from pathlib import Path
from collections import defaultdict
from decimal import Decimal


def pads(path):
    body = path.read_text(errors="replace").split("*NET*")[1].split("*END*")[0]
    pins = {}
    for group in body.split("*SIGNAL*")[1:]:
        net, *refs = group.split()
        for ref in refs:
            if ref in pins:
                raise ValueError(f"duplicate pin {ref} in {path}")
            pins[ref] = net
    return pins


def parse_mm(val: str) -> float:
    return float(val.strip().lower().replace("mm", ""))


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def find_tbd(obj, prefix=""):
    hits = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            hits.extend(find_tbd(v, f"{prefix}.{k}" if prefix else k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            hits.extend(find_tbd(v, f"{prefix}[{i}]"))
    elif isinstance(obj, str) and obj.strip().upper() == "TBD":
        hits.append(prefix)
    return hits


def seg_hits_box(x1, y1, x2, y2, bx1, by1, bx2, by2):
    if max(x1, x2) < bx1 or min(x1, x2) > bx2 or max(y1, y2) < by1 or min(y1, y2) > by2:
        return False
    dx, dy = x2 - x1, y2 - y1
    t0, t1 = 0.0, 1.0
    for p, q in [(-dx, x1 - bx1), (dx, bx2 - x1), (-dy, y1 - by1), (dy, by2 - y1)]:
        if p == 0:
            if q < 0:
                return False
        else:
            r = q / p
            if p < 0:
                if r > t1:
                    return False
                if r > t0:
                    t0 = r
            else:
                if r < t0:
                    return False
                if r < t1:
                    t1 = r
    return True


def parse_excellon_mm(txt: str):
    tools = {}
    holes = []
    cur_d = 0.0
    for line in txt.splitlines():
        s = line.strip()
        m = re.match(r"^(T\d+)C([0-9.]+)", s)
        if m:
            tools[m.group(1)] = float(m.group(2))
        elif re.match(r"^T\d+$", s):
            cur_d = tools.get(s, 0.0)
        elif s.startswith("X"):
            mx = re.search(r"X([-0-9.]+)", s)
            my = re.search(r"Y([-0-9.]+)", s)
            if mx and my:
                xv, yv = mx.group(1), my.group(1)
                x = float(xv) if "." in xv else int(xv) / 100000.0
                y = float(yv) if "." in yv else int(yv) / 100000.0
                holes.append((cur_d, x, y))
    return holes


def check_stitching(root, spec, drills, archive, layer_map, errors, perimeter=None):
    """Match the plan to native GND vias, Excellon holes and EasyEDA 4.5 flashes."""
    def xy(row):
        return float(row["x_mm"]), float(row["y_mm"])

    with (root / "grid.csv").open(newline="") as stream:
        grid = list(csv.DictReader(stream))
    x0, y0 = spec["origin_mm"]
    pitch = spec["pitch_mm"]
    lattice = {(round(x0 + i*pitch, 5), round(y0 + j*pitch, 5))
               for i in range(spec["columns"]) for j in range(spec["rows"])}
    placed = {xy(r) for r in grid if r["result"] == "placed"}
    if ({xy(r) for r in grid} != lattice or len(grid) != len(lattice)
            or len(placed) != spec["placed"] or len(grid)-len(placed) != spec["skipped"]):
        errors.append("STITCH_GRID_MISMATCH")
    gaps = ("edge_mm", "mechanical/region", "antenna", "GNSS", "F1", "USB",
            "track", "solid fill", "existing via", "pad")
    if any(r["conflicts"] or r["no_pour"]
           or any(not float(r[k]) >= spec["clearance_mm"] for k in gaps)
           for r in grid if xy(r) in placed):
        errors.append("STITCH_CLEARANCE")
    native = json.loads((root / "Via.json").read_text())
    ground = [v for v in native if v["Net"] == spec["net"]]
    through = {(round(v["X"] * .0254, 5), round(v["Y"] * .0254, 5))
               for v in ground if v["ViaType"] == 0}
    if (len(native) != spec["total_vias"] or len(ground) != spec["gnd_vias"]
            or not placed <= through):
        errors.append("STITCH_NATIVE_MISMATCH")
    if (len(drills) != spec["total_vias"]
            or not placed <= {(x, y) for d, x, y in drills if d == spec["drill_mm"]}):
        errors.append("STITCH_DRILL_MISMATCH")
    with (root / "contacts.csv").open(newline="") as stream:
        contacts = list(csv.DictReader(stream))
    if (len(contacts) != len(placed) or {xy(r) for r in contacts} != placed
            or set(spec["contact_layers"]) != set(layer_map)
            or any(not float(r[layer + "_mm2"]) > 0 for r in contacts for layer in layer_map)):
        errors.append("STITCH_POUR_CONTACT")
    thermal = set()
    if perimeter:
        with (root / "perimeter.csv").open(newline="") as stream:
            inventory = list(csv.DictReader(stream))
        thermal = {xy(r) for r in inventory}
        counts = perimeter["count"]
        if (len(thermal) != sum(counts.values()) or len(inventory) != len(thermal)
                or any(sum(r["land"] == pin for r in inventory) != counts[ref]
                       for ref, pin in (("U2", "U2.25"), ("U6", "U6.15")))
                or thermal & placed or not thermal <= through
                or not thermal <= {(x, y) for d, x, y in drills if d == perimeter["drill_mm"]}):
            errors.append("PERIMETER_VIA_MISMATCH")
        gaps = ("ep_copper_gap_mm", "pad_gap_mm", "mask_gap_mm", "courtyard_gap_mm")
        if any(not float(r[k]) > 0 for r in inventory for k in gaps):
            errors.append("PERIMETER_CLEARANCE")
        with (root / "perimeter-contacts.csv").open(newline="") as stream:
            contacts = list(csv.DictReader(stream))
        if (len(contacts) != len(thermal) or {xy(r) for r in contacts} != thermal
                or any(not float(r[layer + "_mm2"]) > 0 for r in contacts for layer in layer_map)):
            errors.append("PERIMETER_POUR_CONTACT")
        print(f"[perimeter] vias={len(thermal)} contacts={len(contacts)*len(layer_map)}")
    for layer, member in layer_map.items():
        data = archive.read(member).decode()
        circles = dict(re.findall(r"%ADD(\d+)C,([0-9.]+)\*%", data))
        flashes, perimeter_flashes = set(), set()
        aperture = None
        section = data.partition("G04 Via Start*")[2].partition("G04 Via End*")[0]
        for line in section.splitlines():
            select = re.fullmatch(r"(?:G54)?D(\d+)\*", line)
            if select:
                aperture = float(circles.get(select[1], 0))
            hit = re.search(r"X(\d+)Y(\d+)D03\*", line)
            if hit and aperture == spec["copper_mm"]:
                flashes.add((int(hit[1])/100000, int(hit[2])/100000))
            if hit and perimeter and aperture == perimeter["copper_mm"]:
                perimeter_flashes.add((int(hit[1])/100000, int(hit[2])/100000))
        if not thermal <= perimeter_flashes:
            errors.append(f"PERIMETER_COPPER_MISMATCH {layer}")
        if not placed <= flashes:
            errors.append(f"STITCH_COPPER_MISMATCH {layer}")
    print(f"[stitching] grid={len(grid)} placed={len(placed)} drills={len(drills)}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--contract", default="hardware/interface-contract.json")
    ap.add_argument("--export-dir", help="Defaults to the selected contract source")
    ap.add_argument("--tol-mm", type=float, default=0.15)
    ap.add_argument("--strict-enclosure", action="store_true",
                    help="Also fail if enclosure_envelope contains TBD/PARKED fields.")
    args = ap.parse_args()

    errors = []
    with open(args.contract, encoding="utf-8") as f:
        contract = json.load(f)

    board = contract["board"]
    dnp = set(board["dnp_refs"])
    args.export_dir = args.export_dir or contract["source"]
    root = Path(args.export_dir)
    if "sense_nets" in contract:
        pins52 = pads(root / "pcb.asc")
        if pins52 != pads(root / "schematic.asc"):
            errors.append("PCB_SCHEMATIC_NET_MISMATCH")
        for net, refs in contract["sense_nets"].items():
            for ref in refs:
                if pins52.get(ref) != net:
                    errors.append(f"SENSE_NET_MISMATCH {ref}: expected {net}")
        if {p for p,n in pins52.items() if n == "BAT_RAW"} != set(contract["sense_nets"]["BAT_RAW"]):
            errors.append("UNEXPECTED_RAW_CELL_BRANCH")
        required = {"pcb.asc", "schematic.asc", "Gerber_PCB1.zip", "cpl.csv",
                    "bom_jlc.csv", "bom_jlc_smt_only.csv", "prices.csv", "erc.json", "canvas.png"}
        if contract.get("phase") in ("5.3", "5.4", "5.5", "5.6"):
            required.update({"bottom.png", "stock.csv", "pair.json", "smt-cpl.csv", "drc.json"})
            if any(n.startswith(("B_NEG", "DW01_", "FS_MID", "CELL_SNS_")) for n in pins52.values()):
                errors.append("RETIRED_PROTECTION_NET")
        if contract.get("phase") == "5.6":
            required.update({"cpl-native.csv", "Component.json", "bom-native.csv",
                             "erc-detail.json", "ratlines.json", "pour-links.json",
                             "interface-contract.json", "Line.json", "Fill.json"})
            fab = contract["phase56"].get("fabrication")
            if fab:
                required.update({"removed.csv", "ep.log", "U2-EP.png", "U6-EP.png",
                                 "U2-copper.png", "U6-copper.png", "protected.log"})
                if "perimeter" in fab:
                    required.update({"perimeter.csv", "perimeter-contacts.csv", "ep-before.log",
                                     "bodies.json", "thermal.json"})
                    fills = json.loads((root / "Fill.json").read_text())
                    spreaders = [f for f in fills if f["Net"] == "GND" and f["Layer"] == 1]
                    if len(spreaders) != fab["perimeter"]["ground_fills"]:
                        errors.append("THERMAL_FILL_MISMATCH")
                if (fab["assembly_target"] != "Economic PCBA" or fab["finish_target"] != "HASL"
                        or fab["ep_vias_allowed"] != 0 or contract["phase55"]["POFV"]):
                    errors.append("FABRICATION_TARGET_MISMATCH")
            if "ground_stitching" in contract["phase56"]:
                required.update({"Via.json", "grid.csv", "contacts.csv", "top-grid.png",
                                 "bottom-grid.png", "antenna-after.csv", "refill.json"})

            def read_json(name):
                return json.loads((root / (name + ".json")).read_text())

            if read_json("interface-contract") != contract:
                errors.append("BUNDLED_CONTRACT_MISMATCH")
            if (len(pins52), len(set(pins52.values()))) != (489, 93):
                errors.append("PIN_OR_NET_COUNT_MISMATCH")
            drc, erc = read_json("drc"), read_json("erc")
            if (drc["error_count"], drc["warning_count"], drc["passed"]) != (0, 0, True):
                errors.append("NATIVE_DRC_FAILURE")
            details = read_json("erc-detail")
            if ((erc["error_count"], erc["warning_count"]) != (0, 1)
                    or len(details) != 1 or details[0]["rule"] != "ATTRMATCHCODE"
                    or [p["name"].split("(")[0] for p in details[0]["primitives"]] != ["F1"]):
                errors.append("UNEXPECTED_NATIVE_ERC")
            if read_json("ratlines")["result"]["total"]:
                errors.append("OPEN_RATLINES")
            pours = read_json("pour-links")["pours"]
            if (len(pours) != 4 or {p["layer"] for p in pours if p["net"] == "GND"
                                    and p["copperLinkStatus"] == "present"} != {1, 2, 15, 16}):
                errors.append("INCOMPLETE_GND_POURS")
            if len(read_json("Fill")) != contract["phase56"]["polygons_before_after"][-1]:
                errors.append("FILL_COUNT_MISMATCH")
            row_spec = contract["phase56"]
            if (row_spec["led_row_x_mm"] != [62, 69, 76, 83, 90]
                    or row_spec["led_pitch_mm"] != 7 or row_spec["led_row_y_mm"] != 63.27
                    or row_spec["led_rotation_deg"] != 270):
                errors.append("LED_ROW_CONTRACT_MISMATCH")
            pull = contract["phase55"]["I2C_pullups"]
            components = {r["Designator"]: r for r in read_json("Component")}
            for ref in ("R9", "R10", "R46"):
                comp = components[ref]
                if (comp["Component"]["uuid"] != components["R46"]["Component"]["uuid"]
                        or comp["Component"]["uuid"]["name"] != pull["mpn"]
                        or comp["ManufacturerId"] != pull["mpn"]
                        or comp["SupplierId"] != pull["lcsc"]):
                    errors.append(f"PCB_DEVICE_MISMATCH {ref}")
            for name in ("cpl-native.csv", "cpl.csv", "smt-cpl.csv"):
                with (root / name).open(encoding="utf-8-sig", newline="") as stream:
                    placements = {r["Designator"]: r for r in csv.DictReader(stream)}
                for index, target in enumerate(row_spec["led_row_x_mm"], 1):
                    ref = f"LED{index}"
                    led = placements.get(ref)
                    if (not led or parse_mm(led["Mid X"]) != target
                            or parse_mm(led["Mid Y"]) != row_spec["led_row_y_mm"]
                            or float(led["Rotation"]) % 360 != row_spec["led_rotation_deg"]):
                        errors.append(f"LED_PLACEMENT_MISMATCH {name} {ref}")
                for ref in ("R9", "R10", "R46"):
                    row = placements.get(ref, {})
                    if (row.get("Device") != pull["mpn"] or row.get("Value") != "2.2kΩ"
                            or row.get("Comment") != "2.2kΩ"):
                        errors.append(f"CPL_DEVICE_MISMATCH {name} {ref}")
            with (root / "bom-native.csv").open(encoding="utf-8-sig", newline="") as stream:
                group = [r for r in csv.DictReader(stream)
                         if set(r["reference"].split(", ")) == {"R9", "R10", "R46"}]
            if (len(group) != 1 or group[0]["quantity"] != "3" or group[0]["value"] != "2.2kΩ"
                    or group[0]["mpn"] != pull["mpn"] or group[0]["lcsc"] != pull["lcsc"]):
                errors.append("NATIVE_PULLUP_BOM_MISMATCH")
        manifest_files = json.loads((root / "manifest.json").read_text())["files"]
        if not required.issubset(manifest_files):
            errors.append("INCOMPLETE_MANIFEST")

    # 1. Check TBD in PCB sections (and enclosure if --strict-enclosure)
    pcb_sections = {k: v for k, v in contract.items() if k != "enclosure_envelope"}
    for field in find_tbd(pcb_sections):
        errors.append(f"CONTRACT_TBD: {field}")
    if args.strict_enclosure:
        for field in find_tbd(contract.get("enclosure_envelope", {}), "enclosure_envelope"):
            errors.append(f"ENCLOSURE_TBD: {field}")
        if contract.get("enclosure_envelope", {}).get("mounting_style") == "PARKED":
            errors.append("ENCLOSURE_PARKED: enclosure_envelope.mounting_style is PARKED")

    # 2. Check CPL against fixed_components and 1-sided SMT rule
    cpl_path = os.path.join(args.export_dir, "cpl.csv")
    if not os.path.isfile(cpl_path):
        errors.append(f"MISSING_FILE: {cpl_path}")
        cpl_rows = {}
    else:
        cpl_rows = {}
        with open(cpl_path, newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                ref = row["Designator"].strip()
                if ref in cpl_rows:
                    errors.append(f"DUPLICATE_CPL_REF: {ref}")
                cpl_rows[ref] = row

        if len(cpl_rows) != board["expected_total_components"]:
            errors.append(
                f"CPL_COUNT_MISMATCH: got {len(cpl_rows)}, expected {board['expected_total_components']}"
            )

        smt_side = board["smt_side"]
        wrong_side = [
            ref for ref, r in cpl_rows.items()
            if ref not in dnp and r["Layer"].strip() != smt_side
        ]
        if wrong_side:
            errors.append(f"NON_DNP_WRONG_SIDE (expected {smt_side}): {sorted(wrong_side)}")

        for fc in contract["fixed_components"]:
            ref = fc["ref"]
            if ref not in cpl_rows:
                errors.append(f"FIXED_REF_MISSING_IN_CPL: {ref}")
                continue
            r = cpl_rows[ref]
            gx, gy = parse_mm(r["Mid X"]), parse_mm(r["Mid Y"])
            gside = r["Layer"].strip()
            grot = int(round(float(r["Rotation"].strip()))) % 360
            erot = int(fc["rotation_deg"]) % 360
            if abs(gx - fc["x_mm"]) > args.tol_mm or abs(gy - fc["y_mm"]) > args.tol_mm:
                errors.append(
                    f"FIXED_POS_DRIFT {ref}: got ({gx:.2f}, {gy:.2f}) mm, expected ({fc['x_mm']:.2f}, {fc['y_mm']:.2f}) mm"
                )
            if gside != fc["side"]:
                errors.append(f"FIXED_SIDE_MISMATCH {ref}: got {gside}, expected {fc['side']}")
            if grot != erot:
                errors.append(f"FIXED_ROT_MISMATCH {ref}: got {grot} deg, expected {erot} deg")

    # 3. Check bom_jlc.csv (+ bom_jlc_smt_only.csv parity when present)
    bom_path = os.path.join(args.export_dir, "bom_jlc.csv")
    if not os.path.isfile(bom_path):
        errors.append(f"MISSING_FILE: {bom_path}")
        bom_count = 0
    else:
        with open(bom_path, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        bom_count = len(rows)
        if bom_count == 0:
            errors.append("BOM_EMPTY: bom_jlc.csv has 0 rows")
        lcsc_col = next(
            (c for c in (reader.fieldnames or []) if "lcsc" in c.lower() or "jlcpcb part" in c.lower()),
            None,
        )
        if not lcsc_col:
            errors.append(f"BOM_NO_LCSC_COLUMN: headers={reader.fieldnames}")
        else:
            missing_lcsc = [
                r.get("Designator", "?") for r in rows
                if not (contract.get("phase") in ("5.5", "5.6") and r.get("Designator") == "RT1" and not r.get(lcsc_col))
                if not re.match(r"^C\d+$", (r.get(lcsc_col) or "").strip())
            ]
            if missing_lcsc:
                errors.append(f"BOM_INVALID_LCSC: {missing_lcsc[:10]}")
        smt_path = os.path.join(args.export_dir, "bom_jlc_smt_only.csv")
        if os.path.isfile(smt_path):
            with open(smt_path, newline="", encoding="utf-8-sig") as f:
                smt_rows = list(csv.DictReader(f))
            smt_refs = [x.strip() for r in smt_rows for x in r["Designator"].split(",") if x.strip()]
            jlc_refs = [x.strip() for r in rows for x in r["Designator"].split(",") if x.strip()]
            if len(smt_refs) != board["expected_smt_components"]:
                errors.append(f"BOM_SMT_COUNT_MISMATCH: got {len(smt_refs)}, expected {board['expected_smt_components']}")
            expected_smt = set(cpl_rows) - dnp
            expected_bom = expected_smt | set(board.get("manual_bom_refs", dnp))
            if set(smt_refs) != expected_smt or not dnp.issubset(cpl_rows):
                errors.append("SMT_CPL_DNP_MISMATCH")
            if set(jlc_refs) != expected_bom or len(jlc_refs) != len(expected_bom):
                errors.append("BOM_CPL_REF_MISMATCH")
            if "sense_nets" in contract:
                with (root / "prices.csv").open(newline="") as f:
                    prices = list(csv.DictReader(f))
                quoted = sorted((r["LCSC"], r["MPN"], r["per_board"]) for r in prices)
                ordered = sorted((r["lcsc"], r["mpn"], r["quantity"]) for r in smt_rows)
                if quoted != ordered:
                    errors.append("PRICE_BOM_MISMATCH")
                for tier in ("base", "expand"):
                    parts = [r for r in prices if r["tier"] == tier]
                    qty = sum(int(r["per_board"]) for r in parts)
                    cost = sum(Decimal(r["USD_each"]) * int(r["per_board"]) for r in parts)
                    print(f"[estimate] {tier} lines={len(parts)} placements={qty} USD/board={cost}")
                full = {ref.strip(): r for r in rows for ref in r["Designator"].split(",")}
                stock_rows = rows
                if contract.get("phase") in ("5.5", "5.6"):
                    spec = contract["phase55"]
                    stock_rows = smt_rows
                    fuse = full.get("F1", {})
                    if any(fuse.get(k) != spec["F1"][k] for k in ("lcsc", "mpn")):
                        errors.append("F1_DEVICE_MISMATCH")
                    if full.get("RT1", {}).get("mpn") != spec["RT1"]["manual_mpn"]:
                        errors.append("RT1_DEVICE_MISMATCH")
                    caps = [ref for ref, row in full.items()
                            if row["lcsc"] == spec["parallel_C8"]["lcsc"]
                            and pins52.get(ref + ".1") == "5V_LCD"
                            and pins52.get(ref + ".2") == "GND"]
                    if "C8" not in caps or len(caps) < 2:
                        errors.append("MISSING_LCD_PARALLEL_CAP")
                if contract.get("phase") in ("5.3", "5.4", "5.5", "5.6"):
                    d9 = full.get("D9", {})
                    if (d9.get("lcsc"), d9.get("mpn"), d9.get("footprint")) != (
                        "C391389", "BAS116WS_R1_00001", "SOD-323_L1.9-W1.3-LS2.5-RD"
                    ):
                        errors.append("D9_DEVICE_MISMATCH")
                    with (root / "stock.csv").open(newline="") as f:
                        stock = list(csv.DictReader(f))
                    if sorted((r["lcsc"], r["catalog_mpn"], r["quantity"]) for r in stock) != sorted(
                        (r["lcsc"], r["mpn"], r["quantity"]) for r in stock_rows
                    ) or any(int(r["stock"]) <= 0 for r in stock):
                        errors.append("STOCK_SNAPSHOT_MISMATCH_OR_OOS")
                for r in rows + smt_rows:
                    refs = r["Designator"].split(",")
                    if len(refs) != int(r["quantity"]):
                        errors.append(f"BOM_QUANTITY: {refs}")
                    for ref in map(str.strip, refs):
                        if r != full.get(ref) or r["footprint"] != cpl_rows.get(ref, {}).get("Footprint"):
                            errors.append(f"BOM_PART_MISMATCH: {ref}")

    # 4. Check manifest.json SHA-256 (and bundle-manifest.json if present)
    manifest_path = os.path.join(args.export_dir, "manifest.json")
    checked_hashes = 0
    if os.path.isfile(manifest_path):
        with open(manifest_path, encoding="utf-8") as f:
            manifest = json.load(f)
        files_map = manifest.get("files") if isinstance(manifest, dict) else None
        if isinstance(files_map, dict):
            for fname, meta in files_map.items():
                expected_sha = meta.get("sha256") if isinstance(meta, dict) else meta
                if not isinstance(expected_sha, str) or len(expected_sha) != 64:
                    continue
                fpath = os.path.join(args.export_dir, fname)
                if not os.path.isfile(fpath):
                    errors.append(f"MANIFEST_MISSING_FILE: {fname}")
                elif sha256_file(fpath) != expected_sha:
                    errors.append(f"MANIFEST_SHA256_MISMATCH: {fname}")
                else:
                    checked_hashes += 1

    if "sense_nets" in contract and checked_hashes != len(manifest_files):
        errors.append("UNVERIFIED_MANIFEST_ENTRIES")

    # 5. Deep Gerber checks: 4-layer keepout, G1 no signal tracks, NPTH holes, non-EP SMT via-in-pad
    gerber_zips = [f for f in os.listdir(args.export_dir) if f.lower().endswith(".zip") and "gerber" in f.lower()]
    if "sense_nets" in contract and gerber_zips != ["Gerber_PCB1.zip"]:
        errors.append("EXPECTED_SINGLE_PHASE52_GERBER")
    if gerber_zips:
        zp = os.path.join(args.export_dir, sorted(gerber_zips)[-1])
        with zipfile.ZipFile(zp) as z:
            names = set(z.namelist())
            ko_list = contract.get("keepouts_mm", [])
            layer_map = {
                "GTL": "Gerber_TopLayer.GTL",
                "G1": "Gerber_InnerLayer1.G1",
                "G2": "Gerber_InnerLayer2.G2",
                "GBL": "Gerber_BottomLayer.GBL",
            }
            if "sense_nets" in contract:
                required_layers = set(layer_map.values()) | {"Drill_NPTH_Through.DRL",
                                  "Drill_PTH_Through_Via.DRL", "FlyingProbeTesting.json"}
                if required_layers - names:
                    errors.append(f"MISSING_GERBER_DATA: {required_layers - names}")
            for code, lname in layer_map.items():
                if lname not in names:
                    continue
                txt = z.read(lname).decode("utf-8", errors="replace")
                cx = cy = 0.0
                in_r = False
                rpts = []
                cur_c = ""
                g1_nonpour = 0
                for line in txt.splitlines():
                    s = line.strip()
                    if s.startswith("G04"):
                        cur_c = s
                        continue
                    if s.startswith("G36"):
                        in_r = True
                        rpts = []
                        continue
                    if s.startswith("G37"):
                        in_r = False
                        for ko in ko_list:
                            if code in ko["layers"] and any(ko["min_x"] < x < ko["max_x"] and ko["min_y"] < y < ko["max_y"] for x, y in rpts):
                                errors.append(f"KEEPOUT_REGION_VIOLATION: {lname} in {ko['name']}")
                        continue
                    if not s or s.startswith("%"):
                        continue
                    mx = re.search(r"X([-+]?\d+)", s)
                    my = re.search(r"Y([-+]?\d+)", s)
                    nx = int(mx.group(1)) / 100000.0 if mx else cx
                    ny = int(my.group(1)) / 100000.0 if my else cy
                    if mx or my:
                        if in_r:
                            rpts.append((nx, ny))
                        elif re.search(r"D0?1\*$", s):
                            for ko in ko_list:
                                if code in ko["layers"] and seg_hits_box(cx, cy, nx, ny, ko["min_x"], ko["min_y"], ko["max_x"], ko["max_y"]):
                                    errors.append(f"KEEPOUT_DRAW_VIOLATION: {lname} in {ko['name']}")
                            if code == "G1" and "Copper" not in cur_c:
                                g1_nonpour += 1
                        elif re.search(r"D0?3\*$", s):
                            for ko in ko_list:
                                if code in ko["layers"] and (ko["min_x"] < nx < ko["max_x"] and ko["min_y"] < ny < ko["max_y"]):
                                    errors.append(f"KEEPOUT_FLASH_VIOLATION: {lname} in {ko['name']}")
                        cx, cy = nx, ny
                if code == "G1" and g1_nonpour > 0:
                    errors.append(f"G1_SIGNAL_TRACKS: {g1_nonpour} non-pour draws on InnerLayer1")

            if "Drill_NPTH_Through.DRL" in names:
                nholes = parse_excellon_mm(z.read("Drill_NPTH_Through.DRL").decode("utf-8", errors="replace"))
                for h in contract.get("mounting_holes_mm", {}).get("holes", []) + contract.get("battery_pegs_mm", {}).get("holes", []):
                    if not nholes:
                        errors.append(f"NPTH_MISSING: {h['id']}")
                        continue
                    best = min(nholes, key=lambda hh: math.hypot(hh[1] - h["x_mm"], hh[2] - h["y_mm"]))
                    err = math.hypot(best[1] - h["x_mm"], best[2] - h["y_mm"])
                    if err > args.tol_mm:
                        errors.append(f"NPTH_DRIFT {h['id']}: err={err:.3f} mm")

            if "FlyingProbeTesting.json" in names and "Drill_PTH_Through_Via.DRL" in names:
                fpt = json.loads(z.read("FlyingProbeTesting.json").decode("utf-8"))
                pf = fpt["pins"]["fields"]
                pins = [dict(zip(pf, r)) for r in fpt["pins"]["rows"]]
                if contract.get("phase") in ("5.5", "5.6"):
                    land = contract["phase55"]["F1"]["land_pattern_mm"]
                    pair = sorted((p for p in pins if p["PIN_NAME"].startswith("F1_")),
                                  key=lambda p: p["PIN_NAME"])
                    if [p["PIN_NAME"] for p in pair] != ["F1_1", "F1_2"]:
                        errors.append("F1_PAD_COUNT_OR_NUMBER")
                    else:
                        a, b = pair
                        angle = math.atan2(b["PIN_Y"] - a["PIN_Y"], b["PIN_X"] - a["PIN_X"])
                        pitch = math.hypot(b["PIN_X"] - a["PIN_X"], b["PIN_Y"] - a["PIN_Y"]) * 0.0254
                        lengths = []
                        for p in pair:
                            delta = math.radians(p["PAD_ANGLE"] or 0) - angle
                            x, y = p["PAD_SIZEX"] * 0.0254, p["PAD_SIZEY"] * 0.0254
                            if abs(math.sin(delta)) > abs(math.cos(delta)):
                                x, y = y, x
                            lengths.append(x)
                            # Allow 0.005 mm for CAD export rounding only.
                            if (p["PAD_SHAPE"] != "R" or p["LAYER"] != "T" or p["PIN_TYPE"] != "SMD"
                                    or abs(math.sin(2 * delta)) > 0.002
                                    or abs(x - land["along_axis"]) > 0.005
                                    or abs(y - land["transverse"]) > 0.005):
                                errors.append(f"F1_LAND_MISMATCH {p['PIN_NAME']} {x:.3f} x {y:.3f} mm")
                        gap = pitch - sum(lengths) / 2
                        if abs(gap - land["inner_gap"]) > 0.005:
                            errors.append(f"F1_GAP_MISMATCH {gap:.3f} mm")
                if "sense_nets" in contract:
                    probe = {p["PIN_NAME"].replace("_", "."): p["NET_NAME"] for p in pins}
                    groups = defaultdict(set)
                    for pin, net in pins52.items():
                        groups[net].add(probe.get(pin))
                    if (None in set().union(*groups.values()) or
                            any(len(g) != 1 for g in groups.values()) or
                            len(set().union(*groups.values())) != len(groups)):
                        errors.append("PROBE_NET_PARTITION_MISMATCH")
                    print(f"[netlist] pins={len(pins52)} nets={len(groups)}")
                vias = parse_excellon_mm(z.read("Drill_PTH_Through_Via.DRL").decode("utf-8", errors="replace"))
                stitch = contract.get("phase56", {}).get("ground_stitching")
                if stitch:
                    perimeter = contract["phase56"].get("fabrication", {}).get("perimeter")
                    check_stitching(root, stitch, vias, z, layer_map, errors, perimeter)
                mil = 0.0254
                # Older bundles explicitly permitted thermal vias inside these pads.
                ep_allow = {f"{ref}_{pin}" for ref, pin in (("U2", 25), ("U6", 15))
                            if ref in contract.get("phase55", {}).get("POFV", ["U2", "U6"])}
                if contract.get("phase56", {}).get("fabrication"):
                    ep_allow.clear()
                    with (root / "removed.csv").open(newline="") as stream:
                        removed = list(csv.DictReader(stream))
                    coords = {(float(r["x_mm"]), float(r["y_mm"])) for r in removed}
                    if (len(coords) != 16 or len(removed) != 16
                            or sum(r["pad"] == "U2.25" for r in removed) != 13
                            or sum(r["pad"] == "U6.15" for r in removed) != 3
                            or coords.intersection((x, y) for _, x, y in vias)):
                        errors.append("EP_REMOVAL_MISMATCH")
                vip_bad = []
                for p in pins:
                    if (p["HOLE_SIZE"] or 0) > 0:
                        continue
                    ref = p["PIN_NAME"].rsplit("_", 1)[0]
                    if ref in dnp or p["PIN_NAME"] in ep_allow:
                        continue
                    px, py = p["PIN_X"] * mil, p["PIN_Y"] * mil
                    sx, sy = p["PAD_SIZEX"] * mil, p["PAD_SIZEY"] * mil
                    a = -math.radians(p["PAD_ANGLE"] or 0)
                    for vd, vx, vy in vias:
                        if abs(vx - px) > max(sx, sy) + 1 or abs(vy - py) > max(sx, sy) + 1:
                            continue
                        dx, dy = vx - px, vy - py
                        lx = dx * math.cos(a) - dy * math.sin(a)
                        ly = dx * math.sin(a) + dy * math.cos(a)
                        ex = max(0.0, abs(lx) - sx / 2)
                        ey = max(0.0, abs(ly) - sy / 2)
                        inside = abs(lx) <= sx / 2 and abs(ly) <= sy / 2
                        gap = -vd / 2 if inside else math.hypot(ex, ey) - vd / 2
                        if gap < 0.0:
                            vip_bad.append(f"{p['PIN_NAME']}({gap:+.3f}mm)")
                if vip_bad:
                    errors.append(f"SMT_VIA_OVERLAP: {sorted(set(vip_bad))}")

    print(
        f"[contract] export={args.export_dir} cpl={len(cpl_rows)} "
        f"fixed={len(contract['fixed_components'])} bom_rows={bom_count} "
        f"manifest_sha_ok={checked_hashes} errors={len(errors)}"
    )
    for e in errors:
        print(f"  FAIL: {e}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
