"""IP65 prototype variant. All features, booleans, interference checks and exports use SolidCraft 0.80.
Acceptance before export:
inspect.interference   0 pairs, no skips including at 8.5 mm
inspect.measure        flat components 1/4/1/4, Zmin 0, heights 2.40/2/1.46/1.4 ±.001
section dimensions     gasket 1.50 x (2.25-.60), closure .35/2, walls >=.65
display aperture       VA + .75 per edge minimum, lip .80, deflection .26
ports                  14.2x8.2,15x3.2,8x4.8, .15 radial, four 8 mm wipers
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import build_enclosure as v

D = Path(__file__).resolve().parent
SC = D / "sc/ip65"
KIT = D / "exports/tpu_kit"
NAMES = [
    "tpu_01_perimeter_and_flaps",
    "tpu_02_doors_and_cell_cushion",
    "tpu_03_screen_deadborder_seal",
    "tpu_04_button_wiper_seals_x4",
]
PORTS = {"J1": (14.2, 8.2, 3.2), "J3": (15.0, 3.2, 2.7), "J4": (8.0, 4.8, 3.8)}
TEAL = "#10d6bc"
AMBER = "#ff9f31"
PINK = "#ff5479"
BLUE = "#4fbbff"
cmd = v.cmd


def blk(c, n, b, p, q, op="join"):
    v.box(
        c,
        n,
        [round(x, 6) for x in p],
        *[round(y - x, 6) for x, y in zip(p, q)],
        op,
        **({"body_name": b} if op == "new" else {"targets": [b]}),
    )


def ring(c, n, b, pts, inside, z, h, op):
    sk = n + "_path"
    c.append(cmd("sketch.create", {"plane": "XY", "offset": z, "name": sk}))
    for loop in [pts, inside]:
        c.append(cmd("sketch.line", {"points": loop, "closed": True, "sketch": sk}))
    c.append(cmd("sketch.finish", {}))
    opts = {"body_name": b} if op == "new" else {"targets": [b]}
    c.append(
        cmd("solid.extrude", dict(name=n, sketch=sk, distance=h, operation=op, **opts))
    )


def rect(a, b, x, y, d=0):
    return [[a + d, b + d], [x - d, b + d], [x - d, y - d], [a + d, y - d]]


def contour(d):
    return [
        [29.65 + d, 13.65 + d],
        [106.55 - d, 13.65 + d],
        [106.55 - d, 19.65 + d],
        [107.1 - d, 19.65 + d],
        [107.1 - d, 39.05 - d],
        [29.65 + d, 39.05 - d],
    ]


def twin(c, b, z, seated, door=False):
    # Narrow heel and expanding shoulders leave lateral displacement volume.
    stages = [
        (0.35, 1.05, 0, 0.85),
        (0.23, 1.17, 0.85, 0.15),
        (0.11, 1.29, 1, 0.15),
        (0, 1.40, 1.15, 0.15),
        (0, 0.65, 1.30, 0.35 if seated else 0.70),
        (0.75, 1.40, 1.30, 0.35 if seated else 0.70),
    ]
    if seated:
        # Redistribute the lost .455 mm² into the open flanks (equal section area).
        stages[:3] = [
            (0.115882353, 1.284117647, 0, 0.85),
            (0.10, 1.30, 0.85, 0.15),
            (0.05, 1.35, 1, 0.15),
        ]
    for i, (l, r, t, h) in enumerate(stages):
        op = "join" if i else "new"
        n = b + str(i)
        if door:
            ring(c, n, b, contour(l), contour(r), z + t, h, op)
        else:
            v.extrude_rounded_ring(
                c,
                n,
                1.20 + l,
                1.20 + r,
                z + t,
                h,
                op,
                **({"targets": [b]} if i else {"body_name": b}),
            )


def local(j, u, r, z):
    # u along wall, r outboard from OD, z across split
    if j == "J1":
        return [-5 - r, 34 + u, z]
    if j == "J3":
        return [137 + r, 34 + u, z]
    return [101.5 + u, 87.6 + r, z]


def portbox(c, j, name, b, u, r, z, U, R, Z, op="join"):
    p, q = local(j, u, r, z), local(j, U, R, Z)
    blk(c, j + name, b, list(map(min, p, q)), list(map(max, p, q)), op)


def perimeter(c, s):
    b = "CaptiveSeal"
    twin(c, b, -4.05 if s else 0, s)
    for j, (w, h, zc) in PORTS.items():
        a = w / 2
        floor = zc - h / 2 - 0.80
        if s:
            portbox(c, j, "Anchor", b, -2, -1.85, -4.05, 2, 0.85, -3.25)
            portbox(c, j, "Hinge", b, -2, 0, -3.26, 2, 0.85, floor + 0.15)
        else:
            portbox(c, j, "Flex", b, -2, -1.85, 0, 2, floor + 4.18, 0.8)

        # Axial d goes into the port. Printed flat on its outer face.
        def face(n, u, vv, d, U, V, E, op="join", j=j, zc=zc):
            if s:
                portbox(c, j, n, b, u, -E, zc + vv, U, -d, zc + V, op)
            else:
                portbox(
                    c,
                    j,
                    n,
                    b,
                    u,
                    zc + 4.05 + vv,
                    0.85 + d,
                    U,
                    zc + 4.05 + V,
                    0.85 + E,
                    op,
                )

        k = h / 2
        face("Lid", -a - 1.1, -k - 0.8, -0.85, a + 1.1, k + 0.8, 0)
        face("Pull", -2.8, k + 0.7, -0.85, 2.8, k + 3.6, 0)
        face("Grip", -1.95, k + 1.6, -1, 1.95, k + 2.8, 0.1, "cut")
        # Thin open skirt, pressure bands protrude .15 past aperture.
        face("Skirt", -a + 0.03, -k + 0.03, -0.05, a - 0.03, k - 0.03, 1.55)
        q = 0 if s else 0.15
        for i, d in enumerate([0.20, 0.95]):
            face("Rib" + str(i), -a - q, -k - q, d, a + q, k + q, d + 0.48)
        core = 0.86 if s else 0.76
        face("Core", -a + core, -k + core, 0, a - core, k - core, 1.65, "cut")
    v.appearance(c, [b], TEAL)
    return [b]


def doors(c, s):
    twin(c, "CellSeal", -24.15 if s else 0, s, True)
    br = "CoinSeal"
    ring(
        c,
        "CoinHeel",
        br,
        rect(60.65, 43.35, 80.8, 61.15),
        rect(60.65, 43.35, 80.8, 61.15, 1.20),
        -6.65 if s else 0,
        0.7,
        "new",
    )
    ring(
        c,
        "CoinLip",
        br,
        rect(60.65, 43.35, 80.8, 61.15, 0.25),
        rect(60.65, 43.35, 80.8, 61.15, 0.95),
        -5.95 if s else 0.7,
        0.45 if s else 0.65,
        "join",
    )
    names = ["CellSeal", br]
    for i, y in enumerate([15.87, 26.47]):
        b = "Cushion" + str(i + 1)
        names.append(b)
        z = -23.05 if s else 0
        yy = y if s else 66 + 14 * i
        blk(c, b + "Foot", b, [47.5, yy, z], [92.5, yy + 10.4, z + 0.70], "new")
        for k in range(7):
            x = 48.2 + 7 * k
            blk(
                c,
                b + "Land" + str(k),
                b,
                [x, yy, z + 0.70],
                [x + 1.6, yy + 10.4, z + (0.95 if s else 1)],
            )
    v.appearance(c, names, AMBER)
    return names


def screen(c, s):
    b = "TouchSeal"

    def frame(d):
        return rect(25.96, 3.08, 108.1, 57.66, d)

    def inner(d):
        return rect(27.31, 4.34, 106.75, 56.40, -d)

    ring(
        c,
        "ScreenSeat",
        b,
        frame(0),
        inner(0),
        "Z_FRONT_INNER + 0.34 mm" if s else 0,
        0.66,
        "new",
    )
    spread = (0.8 * 0.8 / 0.54 - 0.8) / 2 if s else 0
    ring(
        c,
        "ScreenLip",
        b,
        rect(26.26, 3.29, 107.8, 57.45, -spread),
        inner(0.25 - spread),
        "Z_FRONT_INNER - DISPLAY_GAP" if s else 0.66,
        0.54 if s else 0.80,
        "join",
    )
    v.appearance(c, [b], PINK)
    return [b]


def wipers(c, s):
    names = []
    for sid, x, y in v.BUTTONS:
        b = "Wiper" + sid
        names.append(b)
        v.cyl(
            c,
            b + "Foot",
            [x, y, "Z_FRONT_INNER - 1.40 mm" if s else 0],
            8 if s else 8.08,
            0.7,
            "new",
            body_name=b,
        )
        v.cyl(
            c,
            b + "Lip",
            [x, y, "Z_FRONT_INNER - 0.70 mm" if s else 0.7],
            5.2 if s else 5.16,
            0.7,
            "join",
            targets=[b],
        )
        v.cyl(
            c,
            b + "ID",
            [x, y, "Z_FRONT_INNER - 1.50 mm" if s else -0.1],
            3.80 if s else 3.76,
            1.6,
            "cut",
            targets=[b],
        )
    v.appearance(c, names, BLUE)
    return names


KIT_FUNCS = [perimeter, doors, screen, wipers]


def front(c):
    b = "FrontShell"
    raw = []
    v.build_front_shell(raw)
    del raw[
        next(
            i for i, t in enumerate(raw) if t["params"].get("name") == "FS_LCD_Sk"
        ) : next(
            i for i, t in enumerate(raw) if t["params"].get("name") == "FS_LED_ShroudLo"
        )
    ]
    for item in raw:
        p = item["params"]
        n = p.get("name", "")
        if n.startswith(("FS_Seat_J", "FS_Tether", "FS_Cut_J3_Scoop")):
            continue
        if n == "FS_Cut_J3_Slot":
            p.update(corner=[131.5, 26.5, 1.1], width=15.0)
        if n == "FS_J3_WallS":
            p.update(width=1.0)
        if n == "FS_J3_WallN":
            p.update(corner=[118.4, 41.5, 1.9], width=1.0)
        if n == "FS_LED_ShroudLo":
            # VA as dimensioned in MSP3520_Size.pdf. Square corners keep VA corners clear.
            v.box(
                c,
                "TouchOpening",
                [27.31, 4.34, "Z_FRONT_INNER - .1 mm"],
                79.44,
                52.06,
                2.4,
                "cut",
                targets=[b],
            )
            v.box(
                c,
                "TouchRabbet",
                [25.86, 2.98, "Z_FRONT_INNER - .1 mm"],
                82.34,
                54.78,
                1.1,
                "cut",
                targets=[b],
            )
        c.append(item)
    for sid, x, y in v.BUTTONS:
        v.cyl(
            c,
            "Socket" + sid,
            [x, y, "Z_FRONT_INNER - 1.4 mm"],
            8.0,
            1.5,
            "cut",
            targets=[b],
        )
    # Inside chamfer pocket behind 1.65 mm uninterrupted engagement land.
    v.cyl(c, "SDthumb", [131.50, 34, -0.5], 7.70, 7.0, "cut", targets=[b])
    for j in PORTS:
        portbox(c, j, "Bridge", b, -2.05, -1.15, -3.25, 2.05, -0.4, -1.7)
    v.appearance(c, [b], "#39495c")


def rear(c):
    b = "RearShell"
    raw = []
    v.build_rear_shell(raw)
    del raw[
        next(
            i
            for i, t in enumerate(raw)
            if t["params"].get("name") == "RS_ORingGroove_Sk"
        ) : next(
            i for i, t in enumerate(raw) if t["params"].get("name") == "RS_CavWingHi_Sk"
        )
    ]
    for item in raw:
        p = item["params"]
        n = p.get("name", "")
        if n == "RS_CavWingHi_Sk":
            v.extrude_rounded_ring(
                c, "CrushGroove", 1.15, 2.65, -4.05, 2.35, "cut", targets=[b]
            )
        if n == "RS_DoorOpen_Sk":
            ring(
                c,
                "StiffenCellLand",
                b,
                rect(29, 12.25, 107.25, 40),
                rect(31.4, 15.49, 105.24, 37.3),
                -22.6,
                1.50,
                "join",
            )
        sk = p.get("sketch", "")
        if sk == "RS_DoorOpen_Sk":
            p.update(p0=[31.5, 15.55], p1=[104.95, 37.25])
        if sk == "RS_DoorRabbet_Sk":
            p.update(
                points=[
                    [22.8, 12.8],
                    [107.35, 12.8],
                    [107.35, 19.0],
                    [113.2, 19.0],
                    [113.2, 39.8],
                    [22.8, 39.8],
                ]
            )
        if sk == "RS_Br1220Open_Sk":
            p.update(p0=[62, 45], p1=[79.0, 59.5])
        if sk == "RS_Br1220Rabbet_Sk":
            p.update(p0=[54.9, 42.7], p1=[81.6, 61.8])
        if n.startswith("RS_BZSlot_"):
            p.update(
                corner=[112 + (int(n[-1]) - 2) * 1.8 - 0.45, 13.0, -26],
                length=0.90,
                width=3.0,
                height=4.0,
            )
        c.append(item)
    for j in PORTS:
        portbox(c, j, "Breakout", b, -2.05, -1.18, -4.05, 2.05, 0.1, -1.7, "cut")
    # Preserve a continuous support under the coin land beyond the old thin rabbet.
    ring(
        c,
        "CoinSupport",
        b,
        rect(60.4, 43.10, 81.05, 61.4),
        rect(61.99, 44.93, 79.18, 59.57),
        -5.05,
        0.75,
        "join",
    )
    # Retain clearance for the two original hooks.
    for i, y in enumerate([47, 54.2]):
        blk(
            c,
            "Hook" + str(i),
            b,
            [78.40, y - 0.10, -5.0],
            [81.3, y + 3.3, -4.15],
            "cut",
        )
    ring(
        c,
        "CoinTrack",
        b,
        rect(60.55, 43.25, 80.90, 61.25),
        rect(61.95, 44.65, 79.5, 59.85),
        -6.1,
        0.60,
        "cut",
    )
    v.cyl(c, "VentSpotface", [112, 14.5, -22.3], 8.6, 3.8, "cut", targets=[b])
    v.cyl(c, "VentSeat", [112, 14.5, -22.60], 8.0, 0.45, "cut", targets=[b])
    v.appearance(c, [b], "#53647b")


def battery(c):
    b = "BatteryDoor"
    pts = [
        [23.05, 13.05],
        [107.1, 13.05],
        [107.1, 19.25],
        [112.95, 19.25],
        [112.95, 39.55],
        [23.05, 39.55],
    ]
    v.extrude_poly(c, "NotchedPanel", pts, -25.3, 2.8, "new", body_name=b)
    blk(c, "CellKey", b, [31.75, 15.8, -22.55], [104.7, 37.0, -22.30])
    for i, y in enumerate([15.82, 26.42]):
        blk(
            c,
            "PadPocket" + str(i),
            b,
            [47.4, y, -23.05],
            [92.6, y + 10.5, -22.1],
            "cut",
        )
    ring(c, "CellTrack", b, contour(-0.05), contour(1.45), -24.15, 1.8, "cut")
    for bid, x, y in v.BATTERY_DOOR_M3:
        v.cyl(c, bid + "Clear", [x, y, -25.5], 3.4, 3.4, "cut", targets=[b])
        v.cyl(c, bid + "Head", [x, y, -25.4], 6, 0.50, "cut", targets=[b])
    v.appearance(c, [b], "#b45232")


def coin(c):
    b = "Br1220Door"
    blk(c, "CoinPanel", b, [55.15, 42.95, -7.6], [81.35, 61.55, -6.0], "new")
    blk(c, "CoinKey", b, [62.25, 45.25, -6.1], [78.75, 59.25, -5.0])
    raw = []
    v.build_br1220_door(raw)
    for i in raw:
        if "BR_Tab" in i["params"].get("name", ""):
            c.append(i)
    v.cyl(c, "CoinClear", [58.2, 52, -7.8], 3.4, 2.2, "cut", targets=[b])
    v.cyl(c, "CoinHead", [58.2, 52, -7.7], 5.8, 0.4, "cut", targets=[b])
    ring(
        c,
        "CoinChannel",
        b,
        rect(60.55, 43.25, 80.90, 61.25),
        rect(61.95, 44.65, 79.5, 59.85),
        -6.65,
        0.75,
        "cut",
    )
    v.appearance(c, [b], "#b45232")


MATES = {
    "front_shell": front,
    "rear_shell": rear,
    "battery_door": battery,
    "br1220_door": coin,
}


def assembly(c, mode):
    for f in MATES.values():
        f(c)
    if mode == "exploded":
        for f in KIT_FUNCS:
            f(c, True)
        layers = [
            (["FrontShell"], 76),
            (["TouchSeal"], 24),
            (["Wiper" + sw[0] for sw in v.BUTTONS], 24),
            (["CaptiveSeal"], 0),
            (["RearShell"], -37),
            (["CoinSeal", "CellSeal", "Cushion1", "Cushion2"], -76),
            (["BatteryDoor", "Br1220Door"], -113),
        ]
        for i, (group, dz) in enumerate(layers):
            if dz:
                c.append(
                    cmd(
                        "solid.move",
                        {
                            "name": "Separate" + str(i),
                            "bodies": group,
                            "translate": [0, 0, dz],
                        },
                    )
                )
        return
    if mode != "no_saddle":
        v.build_m8_saddle(c)
    v.build_heat_slug(c)
    v.build_led_diffuser(c)
    v.build_gegaz_logo(c)
    v.build_button_caps(c)
    for f in KIT_FUNCS:
        f(c, True)
    if mode == "with_pcb":
        gko, cpl, _ = v.load_pcb_inputs()
        v.build_pcb_3d(c, cpl, gko)
        hw = []
        v.build_gnss_and_thermal_hardware(hw)
        c.extend(i for i in hw if "Poron" not in str(i))
    v.cyl(c, "Membrane", [112, 14.5, -22.6], 7.9, 0.25, "new", body_name="ePTFE")
    v.appearance(c, ["ePTFE"], "#ffdf84")


def invoke(args, c=None):
    r = subprocess.run(
        ["solidcraft-cli"] + list(map(str, args)),
        input=json.dumps({"commands": c}) if c else None,
        capture_output=True,
        check=False,
        text=True,
    )
    if r.returncode:
        raise RuntimeError(str(args) + "\n" + r.stderr[-1200:] + "\n" + r.stdout[-700:])
    return json.loads(r.stdout) if r.stdout.strip() else None


def build(n):
    c = []
    v.add_params(c)
    dst = None
    if n in NAMES:
        KIT_FUNCS[NAMES.index(n)](c, False)
        dst = KIT / n
    elif n in MATES:
        MATES[n](c)
        dst = KIT / "mates" / n
    else:
        assembly(c, n)
    v.hide_construction(c)
    c.extend([cmd("inspect.measure", {}), cmd("inspect.interference", {})])
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td) / n
        args = ["run", "-", "--save", tmp.with_suffix(".sc"), "--results"]
        if dst:
            args += [
                "--out",
                tmp.with_suffix(".step"),
                "--out",
                tmp.with_suffix(".stl"),
                "--quality",
                "fine",
            ]
        info, fit = invoke(args, c)[-2:]
        print(
            n,
            len(info["bodies"]),
            fit["count"],
            fit.get("interferences"),
            fit["unchecked"],
            flush=True,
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
        assert all(b["closed"] for b in info["bodies"])
        if n in NAMES:
            assert len(info["bodies"]) == [1, 4, 1, 4][NAMES.index(n)]
            assert all(abs(b["bbox"]["min"][2]) < 1e-5 for b in info["bodies"])
        for path in Path(td).iterdir():
            out = (SC if path.suffix == ".sc" else dst.parent) / path.name
            out.parent.mkdir(exist_ok=True, parents=True)
            out.write_bytes(path.read_bytes())
        return info, fit


if __name__ == "__main__":
    for name in sys.argv[1:] or [
        *NAMES,
        *MATES,
        "with_pcb",
        "no_saddle",
        "assembled",
        "exploded",
    ]:
        build(name)
