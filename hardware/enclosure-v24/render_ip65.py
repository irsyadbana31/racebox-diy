"""Generate technical sheets from native SolidCraft snapshots of the checked models."""

import json
import subprocess
import tempfile
from math import radians
from pathlib import Path

from build_ip65 import SC, D

OUT = D / "renders"


def snap(key, base, target, yaw, pitch, distance, w, h, section=None):
    camera = {
        "target": target,
        "yaw": radians(yaw),
        "pitch": radians(pitch),
        "distance": 160 if section else distance,
        "fov": distance * 0.35265 / 160 if section else radians(20),
    }
    path = base / (key + ".png")
    args = [
        "solidcraft-cli",
        "snapshot",
        "--in",
        str(SC / ("with_pcb.sc" if section else "exploded.sc")),
        "--camera",
        json.dumps(camera),
        "--width",
        str(w),
        "--height",
        str(h),
        "--no-axes",
        "--no-grid",
        "--quality",
        "fine",
        "--out",
        str(path),
    ]
    if section:
        args += ["--section", section]
    subprocess.run(args, check=True)
    print(path, flush=True)


def snapshots(base, keys):
    for k, target, d, sec in [
        ("split", [-3.1, 14, -2.8], 13, "y=14,flip"),
        ("screen", [27.35, 30, 16.0], 13, "y=30,flip"),
        ("flap", [-4, 34, 3], 44, "y=34,flip"),
        ("vent", [112, 14.5, -23.6], 22, "y=14.5,flip"),
    ]:
        if k in keys:
            snap(k, base, target, 0, 0.1, d, 1050, 560, sec)
    if "stack" in keys:
        snap("stack", base, [66, 42, -19], -17, 16, 810, 1440, 1920)


# Layout only. The geometry, shading, section cuts and hatching are native CLI output.
def sheets(base):
    from PIL import Image, ImageDraw, ImageFont

    colors = ["#48e2ca", "#ffad54", "#ff789a", "#72caff"]
    navy = "#101c2a"
    white = "#eff6ff"
    grey = "#afc4d6"

    def label(x, y, s, size=28, color=white, bold=False):
        font = (
            "/usr/share/fonts/truetype/dejavu/DejaVuSans"
            + ("-Bold" if bold else "")
            + ".ttf"
        )
        draw.text(
            (x, y), s, font=ImageFont.truetype(font, size), fill=color, anchor="lt"
        )

    im = Image.new("RGB", (2220, 1920), navy)
    draw = ImageDraw.Draw(im)
    im.paste(Image.open(base / "stack.png"), (0, 0))
    label(1496, 112, "RACEBOX    /    V2.4     +     TPU", 30, colors[0], True)
    label(1496, 213, "Seal kit", 83, white, True)
    label(1496, 337, "IP65 design target   /   Seated profiles", 29, grey)
    for i, y, title, desc, desc2 in [
        (
            2,
            515,
            "Active touch",
            "Open centre, dead-border lip",
            "79.44 × 52.06 mm aperture",
        ),
        (
            3,
            770,
            "Plunger wipers",
            "4 wiper lips on Ø3.80 shafts",
            "0.35 mm pre-travel",
        ),
        (
            0,
            1025,
            "Seam & ports",
            "Continuous twin rib with 3 tethers",
            "USB-C  /  microSD  /  SH1.0",
        ),
        (
            1,
            1280,
            "Doors & cell",
            "Notched 21700 seal, coin ring",
            "Two ribbed vibration pads",
        ),
    ]:
        draw.rectangle((1496, y, 1558, y + 7), fill=colors[i])
        label(1496, y + 35, "0" + str(i + 1), 35, colors[i], True)
        label(1575, y + 35, title, 35, white, True)
        label(1496, y + 101, desc, 30, grey)
        label(1496, y + 152, desc2, 30, grey)
    draw.line((1496, 1600, 2150, 1600), "#35536a", 3)
    label(1496, 1664, "FLAT PRINT     /     0.4 mm     /     85A", 29, colors[0], True)
    label(1496, 1730, "Prototype   •   Physical validation pending", 26, grey)
    im.save(OUT / "tpu_gasket_kit_exploded.png")
    im = Image.new("RGB", (2220, 1730), navy)
    draw = ImageDraw.Draw(im)
    label(42, 43, "Sealing interfaces", 57, white, True)
    label(
        1420,
        63,
        "RACEBOX   /   V2.4     •     SEATED     •     mm",
        29,
        colors[0],
        True,
    )
    for i, (name, heading, detail) in enumerate(
        [
            (
                "split",
                "Twin ribs   /   Y 14.0",
                "1.50 groove   •   2.00 free → 1.65 seated   •   17.5%",
            ),
            (
                "screen",
                "Touch border   /   Y 30.0",
                "0.80 free lip   •   0.26 crush   •   VA starts at X 28.11",
            ),
            (
                "flap",
                "USB-C engagement   /   Y 34.0",
                "1.55 insertion   •   2 bands at +0.15 radial before insertion",
            ),
            (
                "vent",
                "BZ1 membrane   /   Y 14.5",
                "Ø8.00 × 0.30 recess   •   ePTFE in gold   •   3 open slots",
            ),
        ]
    ):
        x, y = 40 + 1090 * (i % 2), 154 + 750 * (i // 2)
        label(x, y, heading, 34, white, True)
        label(x, y + 55, detail, 28, grey)
        y += 111
        im.paste(Image.open(base / (name + ".png")), (x, y))
        if i == 1:
            # SolidCraft section at zero yaw, 160 mm distance and 0.02865 rad vertical FOV.
            for yy in range(95, 460, 18):
                draw.line((x + 618, y + yy, x + 618, y + yy + 9), white, 4)
            draw.line((x + 521, y + 402, x + 618, y + 402), white, 3)
            draw.line((x + 521, y + 386, x + 521, y + 418), white, 3)
            label(x + 642, y + 389, "0.80 to VA", 27, white, True)
        if i == 2:
            for yy in (140, 403):
                draw.line((x + 240, y + yy, x + 492, y + yy), "#182736", 3)
                draw.ellipse((x + 486, y + yy - 6, x + 498, y + yy + 6), fill=navy)
            label(x + 82, y + 247, "Skirt", 32, navy, True)
    label(
        42,
        1645,
        "Hatching marks cut material. Solid colours show surfaces behind the section, including the far edge of the open bezel.",
        27,
        grey,
    )
    im.save(OUT / "cross_section_ip65_seals.png")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        snapshots(base, ["stack", "split", "screen", "flap", "vent"])
        sheets(base)
