#!/usr/bin/env python3
"""0-token deterministic LCSC / JLCPCB part-scout pre-filter.

Filters a candidate CSV or JSON file (e.g., LCSC/JLCPCB export) down to the top
2-5 finalists BEFORE passing anything to a reasoning model.

Usage:
  python3 hardware/part_scout.py candidates.csv --min-stock 100 --package 0402 --basic-only --top 3
  python3 hardware/part_scout.py candidates.json --min-stock 500 --max-price 0.05 --query "100nF"
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

ALIASES = {
    "lcsc": ("lcsc", "lcsc part", "lcsc part #", "jlcpcb part #", "supplier part", "part_number", "code"),
    "mpn": ("mpn", "manufacturer part", "manufacturer part #", "mfr. part", "part", "model"),
    "package": ("package", "footprint", "case", "encapsulation"),
    "tier": ("tier", "library type", "jlcpcb class", "type", "class", "basic/extended"),
    "stock": ("stock", "qty", "quantity", "in stock", "inventory"),
    "price": ("price", "unit price", "unit_price", "price_usd", "usd"),
    "desc": ("description", "desc", "comment", "value", "specs", "spec"),
    "mfr": ("manufacturer", "mfr", "brand"),
}


def norm_key(k: str) -> str:
    return re.sub(r"\s+", " ", k.strip().lower())


def pick(row: dict, field: str, default: str = "") -> str:
    nmap = {norm_key(k): v for k, v in row.items() if k is not None}
    for alias in ALIASES[field]:
        if alias in nmap and nmap[alias] not in (None, ""):
            return str(nmap[alias]).strip()
    return default


def parse_int(val: str) -> int:
    m = re.search(r"\d+", val.replace(",", ""))
    return int(m.group(0)) if m else 0


def parse_float(val: str) -> float:
    m = re.search(r"\d+(?:\.\d+)?", val.replace(",", ""))
    return float(m.group(0)) if m else float("inf")


def load_rows(path: Path) -> list[dict]:
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        if isinstance(data, dict):
            for k in ("items", "parts", "candidates", "rows", "data"):
                if isinstance(data.get(k), list):
                    return data[k]
            raise ValueError("JSON object must contain a list under items/parts/candidates/rows/data")
        return data
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input", help="Path to candidate CSV or JSON file")
    ap.add_argument("--min-stock", type=int, default=100, help="Minimum stock (default: 100)")
    ap.add_argument("--max-price", type=float, default=None, help="Maximum unit price (USD)")
    ap.add_argument("--package", default=None, help="Substring match on package/footprint (case-insensitive)")
    ap.add_argument("--query", default=None, help="Regex/substring match on MPN/description")
    ap.add_argument("--basic-only", action="store_true", help="Keep only JLCPCB Basic parts")
    ap.add_argument("--top", type=int, default=3, help="Max finalists to output (default: 3)")
    args = ap.parse_args()

    rows = load_rows(Path(args.input))
    total = len(rows)
    passed = []

    for r in rows:
        lcsc = pick(r, "lcsc")
        if not re.match(r"^C\d+$", lcsc, re.I):
            continue
        stock = parse_int(pick(r, "stock"))
        if stock < args.min_stock:
            continue
        price = parse_float(pick(r, "price"))
        if args.max_price is not None and price > args.max_price:
            continue
        pkg = pick(r, "package")
        if args.package and args.package.lower() not in pkg.lower():
            continue
        tier = pick(r, "tier") or "Unknown"
        is_basic = "basic" in tier.lower()
        if args.basic_only and not is_basic:
            continue
        mpn = pick(r, "mpn")
        desc = pick(r, "desc")
        if args.query and not re.search(args.query, f"{mpn} {desc}", re.I):
            continue

        passed.append({
            "lcsc": lcsc.upper(),
            "mpn": mpn,
            "mfr": pick(r, "mfr"),
            "package": pkg,
            "tier": "Basic" if is_basic else tier,
            "is_basic": is_basic,
            "stock": stock,
            "price": price,
            "desc": desc,
        })

    # Rank: Basic first, then lowest price, then highest stock
    passed.sort(key=lambda x: (not x["is_basic"], x["price"], -x["stock"]))
    top = passed[: args.top]

    print(f"[part-scout] scanned={total} passed={len(passed)} shown={len(top)}")
    if not top:
        print("NO_MATCH: relax filters or add more candidates.")
        return 1

    print("| LCSC | MPN | Package | Tier | Stock | Price | Description |")
    print("|---|---|---|---|---:|---:|---|")
    for p in top:
        pstr = f"${p['price']:.4f}" if p["price"] != float("inf") else "n/a"
        print(f"| `{p['lcsc']}` | `{p['mpn']}` | {p['package']} | {p['tier']} | {p['stock']} | {pstr} | {p['desc'][:60]} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
