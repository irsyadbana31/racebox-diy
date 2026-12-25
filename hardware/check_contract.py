#!/usr/bin/env python3
"""Deterministic gate: verify exported RaceBox artifacts against hardware/interface-contract.json."""
import argparse
import csv
import hashlib
import json
import os
import re
import sys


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


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--contract", default="hardware/interface-contract.json")
    ap.add_argument("--export-dir", default="hardware/output/pcb1-phase4.1-20261225")
    ap.add_argument("--tol-mm", type=float, default=0.15)
    ap.add_argument("--strict-enclosure", action="store_true",
                    help="Also fail if enclosure_envelope contains TBD/PARKED fields.")
    args = ap.parse_args()

    errors = []
    with open(args.contract, encoding="utf-8") as f:
        contract = json.load(f)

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
                cpl_rows[ref] = row

        board = contract["board"]
        if len(cpl_rows) != board["expected_total_components"]:
            errors.append(
                f"CPL_COUNT_MISMATCH: got {len(cpl_rows)}, expected {board['expected_total_components']}"
            )

        dnp = set(board["dnp_refs"])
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

    # 3. Check bom_jlc.csv has rows and valid LCSC codes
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
                if not re.match(r"^C\d+$", (r.get(lcsc_col) or "").strip())
            ]
            if missing_lcsc:
                errors.append(f"BOM_INVALID_LCSC: {missing_lcsc[:10]}")

    # 4. Check manifest.json SHA-256 if present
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
