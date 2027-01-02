"""Read back native assemblies and STEP, check mesh topology independently using STL triangle indices."""

import collections
import json
import struct

from build_ip65 import KIT, MATES, NAMES, SC, D, cmd, invoke, v


def mesh(path):
    raw = path.read_bytes()
    triangles = struct.unpack_from("<I", raw, 80)[0]
    assert len(raw) == 84 + 50 * triangles
    edges = collections.Counter()
    groups = {}

    def root(a):
        while groups[a] != a:
            groups[a] = groups[groups[a]]
            a = groups[a]
        return a

    for tri in struct.iter_unpack("<12fH", raw[84:]):
        p, q, r = tri[3:6], tri[6:9], tri[9:12]
        for a, b in [(p, q), (q, r), (r, p)]:
            assert a != b
            edges[(a, b)] += 1
            groups.setdefault(a, a)
            groups.setdefault(b, b)
            groups[root(b)] = root(a)
    assert all(n == 1 and edges[(b, a)] == 1 for (a, b), n in edges.items())
    z = {}
    for a in groups:
        vs = z.setdefault(root(a), [])
        vs.append(a[2])
    return {
        "triangles": triangles,
        "watertight": True,
        "components": len(z),
        "limits": sorted((round(min(w), 4), round(max(w), 4)) for w in z.values()),
    }


def check():
    out = {}
    for i, n in enumerate(NAMES):
        m = mesh(KIT / (n + ".stl"))
        m["expected_max_z"] = [2.40, 2.0, 1.46, 1.4][i]
        step = invoke(["exec", "--in", KIT / (n + ".step"), "inspect.measure", "{}"])[
            "bodies"
        ]
        assert len(step) == m["components"] == [1, 4, 1, 4][i] and all(
            x["closed"] for x in step
        )
        assert all(lo == 0 for lo, hi in m["limits"])
        assert max(hi for lo, hi in m["limits"]) == m["expected_max_z"]
        m["step_closed"] = len(step)
        out[n] = m
        print(n, m, flush=True)
    for n, h in [
        ("with_pcb", 5.5),
        ("with_pcb", 8.5),
        ("assembled", 5.5),
        ("no_saddle", 5.5),
        ("exploded", 5.5),
    ]:
        args = ["run", "-", "--in", SC / (n + ".sc"), "--results"]
        if h != 5.5:
            args += ["--param", "J6_HEIGHT=" + str(h)]
        bounds, fit = invoke(
            args, [cmd("inspect.measure", {}), cmd("inspect.interference", {})]
        )
        assert all(x["closed"] for x in bounds["bodies"])
        assert (
            fit["checked"]
            == len(bounds["bodies"])
            == {"with_pcb": 68, "assembled": 28, "no_saddle": 27, "exploded": 14}[n]
        )
        assert not any(
            fit[k]
            for k in (
                "count",
                "unchecked",
                "budget_exceeded",
                "truncated",
                "pairs_not_checked",
                "pairs_excluded",
                "skipped_pairs",
            )
        )
        r = {
            k: fit[k]
            for k in (
                "checked",
                "count",
                "unchecked",
                "budget_exceeded",
                "truncated",
                "pairs_not_checked",
                "pairs_excluded",
                "skipped_pairs",
            )
        }
        print(n, h, r, flush=True)
        out[n + " " + str(h)] = r
    (D / "reports/ip65_geometry.json").write_text(json.dumps(out, indent=2) + "\n")


def check_mates_and_travel():
    out = {}
    for n in MATES:
        a = mesh(KIT / "mates" / (n + ".stl"))
        s = invoke(
            ["exec", "--in", KIT / "mates" / (n + ".step"), "inspect.measure", "{}"]
        )["bodies"]
        assert a["components"] == 1 and len(s) == 1 and s[0]["closed"]
        out[n] = dict(**a, step_closed=1)
    (D / "reports/ip65_mates.json").write_text(json.dumps(out, indent=2) + "\n")
    btn = ["ButtonCap_" + sw[0] for sw in v.BUTTONS]
    res = invoke(
        ["run", "-", "--in", SC / "with_pcb.sc", "--results"],
        [
            cmd(
                "solid.move",
                {"bodies": btn, "translate": [0, 0, -0.35], "name": "Pretravel"},
            ),
            cmd("inspect.interference", {"bodies": btn, "against": "*"}),
        ],
    )[-1]
    assert res["checked"] == 4 and not any(
        res[k]
        for k in (
            "count",
            "unchecked",
            "budget_exceeded",
            "truncated",
            "pairs_not_checked",
            "pairs_excluded",
            "skipped_pairs",
        )
    )
    (D / "reports/ip65_pretravel.json").write_text(json.dumps(res, indent=2) + "\n")


def sections():
    out = {}
    for n, y, area, count in zip(
        NAMES, [14, 23, 30, 47], [2.033, 2.033, 1.531, 2.002], [2, 2, 2, 4], strict=True
    ):
        result = invoke(
            [
                "exec",
                "--in",
                SC / (n + ".sc"),
                "inspect.section.measure",
                json.dumps({"plane": "XZ", "offset": -y}),
            ]
        )
        regions = [
            round(r["area_mm2"], 6) for b in result["bodies"] for r in b["regions"]
        ]
        assert regions == [area] * count
        out[n] = {"y_mm": y, "free_areas_mm2": regions}
    (D / "reports/ip65_sections.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    sections()
    check()
    check_mates_and_travel()
