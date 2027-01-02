"""Support-free toolpath smoke test, no printer connection or machine-ready files saved."""

import json
import re
import subprocess
import tempfile
from pathlib import Path

from build_ip65 import KIT, NAMES, D

BASE = Path("/opt/bambu-studio/resources/profiles/BBL")
PRINTER = "Bambu Lab X1 Carbon 0.4 nozzle"


def profile(name):
    p = json.loads((BASE / "filament" / (name + ".json")).read_text())
    parent = p.pop("inherits", None)
    return (profile(parent) if parent else {}) | p


def slice_all(t):
    p = json.loads((BASE / "process/0.12mm Fine @BBL X1C.json").read_text())
    p.update(
        {
            "from": "User",
            "name": "Kit 0.1",
            "enable_support": "0",
            "wall_generator": "arachne",
            "layer_height": "0.10",
            "initial_layer_print_height": "0.20",
            "brim_type": "no_brim",
            "sparse_infill_density": "99%",
            "line_width": "0.4",
            "elefant_foot_compensation": "0.0",
        }
    )
    (t / "process.json").write_text(json.dumps(p))
    results = {}
    for grade in ("85A", "95A"):
        f = profile("Bambu TPU " + grade + " @BBL X1C")
        (t / "tp.json").write_text(json.dumps(f))
        for n in NAMES:
            dest = t / (n + grade)
            dest.mkdir(exist_ok=True)
            args = [
                "bambu-studio",
                "--load-settings",
                str(BASE / "machine" / (PRINTER + ".json"))
                + ";"
                + str(t / "process.json"),
                "--load-filaments",
                str(t / "tp.json"),
                "--arrange",
                "1",
                "--slice",
                "0",
                "--outputdir",
                str(dest),
                str(KIT / (n + ".stl")),
            ]
            subprocess.run(args, cwd=t, check=True)
            data = json.loads((dest / "result.json").read_text())
            g = (dest / "plate_1.gcode").read_text()
            opts = dict(re.findall("^; (\\w+) = (.*)$", g, re.MULTILINE))
            metrics = {
                k: opts[k]
                for k in [
                    "filament_type",
                    "filament_settings_id",
                    "layer_height",
                    "wall_generator",
                    "nozzle_diameter",
                    "enable_support",
                ]
            }
            metrics["layers"] = len(re.findall("^; Z_HEIGHT:", g, re.MULTILINE))
            metrics["features"] = sorted(
                set(re.findall("^; FEATURE: (.+)", g, re.MULTILINE))
            )
            print(n, metrics, flush=True)
            assert (
                data["return_code"] == 0
                and opts["filament_type"].startswith("TPU")
                and grade in opts["filament_settings_id"]
            )
            assert (
                opts["enable_support"] == "0"
                and float(opts["nozzle_diameter"]) == 0.4
                and not any("support" in x.lower() for x in metrics["features"])
            )
            results[n + " " + grade] = metrics
    (D / "reports/ip65_slices.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        slice_all(Path(d))
