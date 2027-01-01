"""Reproduce the Phase 5.5 steady-state estimates in SIM3_THERMAL_REPORT.md.

Run python3 hardware/sim/sim3_reproduce.py from the repo root. Tested with
gerbonara==1.6.3 shapely==2.1.0 numpy==2.2.4 scipy==1.15.3 and, for the
optional --check-plots or --plots, matplotlib==3.10.1 (DejaVu Sans).

All inputs come from the frozen export and Sim 2 grounded-hole list. The report
is read only for regression checks. No heatmaps are written by default.
"""

import argparse
import csv
import io
import json
import os
import re
import zipfile
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

if __name__ == "__main__":
    os.environ["OPENBLAS_NUM_THREADS"] = "1"

import numpy as np
import shapely as sh
from scipy.interpolate import RegularGridInterpolator
from scipy.optimize import brentq
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import splu

from dot_sim2 import geometry as geo

HERE = Path(__file__).resolve().parent
EXPORT = HERE.parent / "output" / "pcb1-phase5.5-tuned-20261231"
HOLES = HERE / "dot_sim2" / "gerber_geometry" / "fullground_vias.json"
ROWS = [
    ("C", 25, 10),
    ("A", 25, 10),
    ("A", 50, 5),
    ("B", 50, 5),
    ("C", 40, 5),
    ("C", 50, 5),
    ("D", 25, 10),
    ("D", 50, 5),
]


def copper(archive):
    """Average 10 × 10 measured Gerber samples over each 0.5 mm cell."""
    x = (np.arange(2640) + 0.5) / 20
    y = (np.arange(1360) + 0.5) / 20
    layers = []
    # Sim 2 extracts a file per layer. Keep its tracked geometry directory clean.
    original = geo.G
    with TemporaryDirectory() as work:
        try:
            geo.G = Path(work)
            for key in ("top", "g1", "g2", "bottom"):
                polygon = geo.load_layer(archive, geo.LFILES[key])
                sh.prepare(polygon)
                samples = sh.contains_xy(polygon, x[None, :], y[:, None])
                area = samples.sum() / 400
                print(
                    f"{key} measured polygon {polygon.area:.2f} mm², raster {area:.2f} mm²",
                    flush=True,
                )
                if abs(area / polygon.area - 1) >= 0.0006:
                    raise ValueError(f"{key} raster mismatch exceeds report tolerance")
                layers.append(samples.reshape(136, 10, 264, 10).mean(axis=(1, 3)))
        finally:
            geo.G = original
    return np.array(layers)


class Board:
    """Top-view coordinates in mm, with layer indices GTL=0 through GBL=3."""

    def __init__(self):
        self.via = json.loads(HOLES.read_text())
        counts = Counter(r["source"] for r in self.via)
        if counts != {"Drill_PTH_Through_Via.DRL": 123, "Drill_PTH_Through.DRL": 2}:
            raise ValueError(f"Unexpected grounded holes {counts}")
        with (EXPORT / "cpl.csv").open(encoding="utf-8-sig", newline="") as stream:
            self.pos = {
                r["Designator"]: (
                    float(r["Mid X"][:-2]),
                    float(r["Mid Y"][:-2]),
                    0 if r["Layer"] == "T" else 3,
                )
                for r in csv.DictReader(stream)
            }
        with zipfile.ZipFile(EXPORT / "Gerber_PCB1.zip") as archive:
            self.cu = copper(archive)
            self.pads = json.loads(archive.read("FlyingProbeTesting.json"))["pins"]["rows"]
            npth = archive.read("Drill_NPTH_Through.DRL").decode().splitlines()

        # Include cell centers inside the rounded outline and outside all NPTHs.
        y, x = np.mgrid[0.25:68:0.5, 0.25:132:0.5]
        valid = np.hypot(np.maximum(abs(x - 66) - 58, 0), np.maximum(abs(y - 34) - 26, 0)) <= 8
        tools = {}
        for line in npth:
            if line.startswith("T") and "C" in line:
                tools[line.split("C")[0]] = float(line.split("C")[1])
            elif re.fullmatch("T[0-9]+", line):
                diameter = tools[line]
            elif line.startswith("X"):
                a, b = map(float, line[1:].split("Y"))
                valid &= np.hypot(x - a, y - b) > diameter / 2

        self.x, self.y, self.valid = x, y, valid
        self.n = n = valid.sum()
        if 4 * n != 141732:
            raise ValueError(f"Unexpected node count {4*n}")
        self.index = np.full(x.shape, -1, int)
        self.index[valid] = np.arange(n)
        print(f"Measured {len(self.via)} grounded holes, {4*n} nodes, {n*0.25} mm² per face")
        print("Measured copper fractions", self.cu[:, valid].mean(axis=1))

    def rect(self, a, b, w, h):
        """Overlap area in mm² for each cell."""
        x, y, valid = self.x, self.y, self.valid
        return (
            np.maximum(0, np.minimum(x + 0.25, a + w / 2) - np.maximum(x - 0.25, a - w / 2))
            * np.maximum(0, np.minimum(y + 0.25, b + h / 2) - np.maximum(y - 0.25, b - h / 2))
            * valid
        )

    def land(self, k):
        layer = self.pos[k.split("_")[0]][2]
        out = np.zeros_like(self.x)
        for r in self.pads:
            if r[1] == k or r[1].split("_")[0] == k:
                if r[4] != ("T" if layer == 0 else "B"):
                    raise ValueError(f"CPL and pad face disagree for {k}")
                w, h = np.array(r[9:11]) * 0.0254
                if int(r[13]) % 180 == 90:
                    w, h = h, w
                out += self.rect(r[2] * 0.0254, r[3] * 0.0254, w, h)
        if not out.any():
            raise ValueError(f"No land for {k}")
        return out

    def weight(self, k):
        """Use exposed pads for U2/U6 and the report's four trace-loss proxies."""
        if k == "U2":
            return self.land("U2_25")
        if k == "U6":
            return self.land("U6_15")
        if k == "VBUS":
            usb, charger = self.land("J1_A4B9"), self.land("U2_1")
            return 0.5 * usb / usb.sum() + 0.5 * charger / charger.sum()
        if k == "BAT":
            return self.rect(40.5, 12, 12, 2)
        if k == "SYS":
            return self.rect(54, 12, 23, 2)
        if k == "3V3":
            return self.rect(55, 30, 4, 36)
        return self.land(k)

    def matrix(self, t):
        """Insulated-edge conductance matrix in W/K. Inner foil t in µm, spans in mm."""
        cu, index, n = self.cu, self.index, self.n
        edges = []
        dz = np.array([0.0994, 1.265, 0.0994])
        fr = np.array([dz[0], dz[:2].sum(), dz[1:].sum(), dz[-1]]) * 0.5
        for layer, th in enumerate([35, t, t, 35]):
            s = 385 * th * 1e-6 * cu[layer] + 0.30 * fr[layer] * 1e-3
            # Harmonic mean of neighboring sheet conductances.
            for axis in (0, 1):
                a = np.arange(s.shape[axis] - 1)
                j, k = index.take(a, axis), index.take(a + 1, axis)
                ok = (j >= 0) & (k >= 0)
                u, v = s.take(a, axis)[ok], s.take(a + 1, axis)[ok]
                edges.append((layer * n + j[ok], layer * n + k[ok], 2 * u * v / (u + v)))
            if layer == 3:
                break
            # FR-4 plus 20 µm copper barrels in parallel across this span.
            g = np.full(n, 0.30 * 0.5**2 * 1e-3 / dz[layer])
            for r in self.via:
                j = index[int(r["y_mm"] * 2), int(r["x_mm"] * 2)]
                if j < 0:
                    raise ValueError(f"Grounded hole outside mesh {r}")
                g[j] += 385 * np.pi * r["drill_mm"] * 0.020 * 1e-3 / dz[layer]
            edges.append((layer * n + np.arange(n), (layer + 1) * n + np.arange(n), g))
        a, b, g = map(np.concatenate, zip(*edges))
        return coo_matrix(
            (np.r_[g, g, -g, -g], (np.r_[a, b, a, b], np.r_[a, b, b, a])), shape=(4 * n, 4 * n)
        ).tocsc()


def power(case, i, rq=0.051, rf=0.025, reduced=False):
    """Estimate source powers in W at battery current i (A), before rounding."""
    active = case in "AB"
    race = case == "B"
    m, g, sd, imu, lcd, led = (
        (0.355, 0.060, 0.040, 0.001, 0.20, 0.0441) if active else (0.005, 0.036, 0, 0, 0, 0.0006)
    )
    if reduced:
        m, led = 0.100, 0.0126
    p = dict(U1=3.45 * m, U4=3.3 * g, U7=0.15 * g, U11=0.04**2 * 0.135, U5=3.45 * imu, J3=3.45 * sd)
    p.update({"LED" + str(j): 4.95 * led for j in range(1, 6)})
    # Separate winding losses from the converter losses to avoid double counting.
    p5 = 4.95 * (lcd + 5 * led)
    p8 = p5 / 0.90 if active else p5 + 0.010
    p["L3"] = 0.052 * (p8 / 3.45) ** 2
    p["U8"] = p8 - p5 - p["L3"]
    p["3V3"] = 0.053581 * m * m + 0.013908 * (p8 / 3.45) ** 2 + 0.090281 * sd**2
    out = 3.45 * (m + g + 0.04 + imu + sd) + p8 + p["3V3"]
    batR = 2 * rq + rf + 0.017965 + 0.030
    p.update(Q2=i * i * rq, Q3=i * i * rq, F1=i * i * rf, BAT=i * i * 0.017965)
    vsys = 3.3 - i * batR if race else 3.7 + i * batR
    pin = i * (vsys - i * 0.011235) if race else out / 0.92 if active else out + 0.045
    isys = i if race else (vsys - np.sqrt(vsys**2 - 4 * 0.011235 * pin)) / (2 * 0.011235)
    p["SYS"] = 0.011235 * isys**2
    p["L2"] = 0.039 * (max(isys, out / 3.45) ** 2 + 0.35**2 / 12)
    p["U6"] = pin - out - p["L2"]
    il = 0 if race else i + isys
    p["L1"] = 0 if race else 0.052 * (il**2 + 0.40**2 / 12)
    buck = vsys * il / 0.89
    p["U2"] = 0.030 * i * i + buck - vsys * il - p["L1"]
    usb = (5 - np.sqrt(25 - 4 * 0.02017 * buck)) / (2 * 0.02017)
    p["VBUS"] = 0.02017 * usb**2
    assert min(p.values()) >= 0
    assert (
        abs(
            sum(p.values())
            + 4.95 * lcd
            + 3.45 * 0.04
            - p["U11"]
            + (3.7 * i if not race else -3.3 * i)
            - 5 * usb
        )
        < 1e-8
    )
    return p, np.array([i, usb, vsys, il, isys, out, pin, out / pin])


def power_cases():
    """A–D plus the report’s sensitivity cases and unit F1 response."""
    imax = brentq(lambda i: power("A", i)[1][1] - 2, 0, 1.5)
    cases = {c: power(c, 2 if c == "D" else 1.5) for c in "ABCD"}
    cases.update(
        E=power("A", imax), F=power("C", 0.96), G=power("C", 0), H=power("D", 2, 0.085, 0.050)
    )

    # Solve the reduced racing load using the same conversion efficiency.
    def balance(i):
        a = power("B", i, reduced=True)[1]
        return a[-1] - cases["B"][1][-1]

    cases["J"] = power("B", brentq(balance, 0.77, 1.5), reduced=True)
    powers = {k: v[0] for k, v in cases.items()}
    powers["I"] = {"F1": 1}

    return powers


def solve(board, powers, weights):
    """Solve all loads together for each foil/h pair. Save both surface rises in K."""
    n = board.n
    B = np.zeros((4 * n, len(powers)))
    for k, area in weights.items():
        layer = board.pos.get(k, (0, 0, 0))[2]
        w = area[board.valid]
        B[layer * n : (layer + 1) * n] += np.outer(
            w / w.sum(), [p.get(k, 0) for p in powers.values()]
        )
    np.testing.assert_allclose(
        B.sum(axis=0), [sum(p.values()) for p in powers.values()], atol=1e-12
    )

    # Exposed area in m². Interior sheets only exchange heat with other sheets.
    sink = np.repeat([1.0, 0, 0, 1.0], n) * 0.25e-6
    results = {}
    for foil in [15.2, 17.5]:
        M = board.matrix(foil)
        for h in [5, 6, 10, 12]:
            A = M + diags(h * sink, format="csc")
            T = splu(A, permc_spec="MMD_AT_PLUS_A").solve(B)
            err = abs(h * sink @ T - B.sum(axis=0)).max()
            residual = abs(A @ T - B).max()
            print(
                f"Measured foil setting {foil} µm, h={h}, imbalance {err:.3g} W, residual {residual:.3g} W",
                flush=True,
            )
            if not (err < 1e-7 and residual < 1e-10):
                raise ArithmeticError("Thermal balance failed")
            for c, t in zip(powers, T.T):
                arr = np.full((2, *board.x.shape), np.nan)
                arr[:, board.valid] = t.reshape(4, n)[[0, 3]]
                results[f"{c}_{foil}_{h}"] = arr
    return results


def probes(board, weights):
    x, y, valid = board.x, board.y, board.valid
    rect, land = board.rect, board.land
    regions = weights.copy()
    regions.update(
        F1=land("F1") + rect(28.5, 19.3, 4.73, 3.41),
        U5=rect(63.1, 36, 3, 2.5),
        BT1=(np.hypot(x - 70, y - 52) <= 6.25) * valid,
        J5=rect(70, 26.37, 82.5, 25),
        JP=land("J5_1"),
        JN=land("J5_2"),
    )

    return regions


def calc(board, regions, maps, powers, c, amb, h, t=15.2):
    """Local PCB peaks, area means and junction estimates in °C."""
    pos, x, y = board.pos, board.x, board.y
    R = dict(U2=11.9, U6=17, U7=54.4, U8=31, L1=100, L2=100, Q2=80, Q3=80, U11=55, U4=30)
    T = maps[f"{c}_{t}_{h}"] + amb
    s = {}
    for k, w in regions.items():
        side = pos.get(k, (0, 0, 3 if k in ["JP", "JN"] else 0))[2] // 3
        p = T[side][w > 1e-8]
        s[k] = p.max()
        s[k + "avg"] = np.average(p, weights=w[w > 1e-8])
        s[k + "d"] = p.max() - p.min()
        if k in R:
            s[k + "j"] = s[k] + powers[c][k] * R[k]
        if k == "F1":
            s["bg"] = (T[0] - maps[f"I_{t}_{h}"][0] * powers[c]["F1"])[w > 1e-8].max()
            for key in ["bg", "F1"]:
                s[key + "hold"] = np.interp(
                    s[key],
                    [25, 40, 50, 60, 70, 85],
                    [3, 2.55, 2.28, 2.01, 1.61, 1.33],
                    right=np.nan,
                )
    for face in [0, 1]:
        ix = np.unravel_index(np.nanargmax(T[face]), x.shape)
        s["peak" + str(face)] = T[face][ix]
        s["at" + str(face)] = (float(x[ix]), float(y[ix]))
    s["peak"] = np.nanmax(T)
    return s


def gradient(board, maps, c, a, h):
    x, y = board.x, board.y
    f = RegularGridInterpolator((y[:, 0], x[0]), maps[f"{c}_15.2_{h}"][0] + a)
    yy, xx = np.mgrid[34.75:37.25:51j, 61.6:64.6:61j]
    z = f((yy, xx))
    return z.max() - z.min(), (z[25, -1] - z[25, 0]) / 3, (z[-1, 30] - z[0, 30]) / 2.5


def table(report, header):
    """Read a Markdown table only as an independent comparison target."""
    body = report.split(header, 1)[1].split("\n\n", 1)[0]
    for row in body.splitlines()[2:]:
        yield [cell.strip() for cell in row.strip("|").split("|")]


def verify(powers, summaries):
    report = (HERE / "SIM3_THERMAL_REPORT.md").read_text(encoding="utf-8")
    errors = []
    expected = {name: values for name, _, *values in table(report, "| Source | CPL mm")}
    if set(expected) != set(powers["A"]) | {"**Total**"}:
        raise ValueError("Source list disagrees with report")
    for name, targets in expected.items():
        values = []
        for c in "ABCD":
            watts = sum(powers[c].values()) if name == "**Total**" else powers[c][name]
            values.append(f"{watts*1000:.3f}")
        if name == "**Total**":
            print("Estimated A/B/C/D totals (mW)", *values)
        if values != targets:
            errors.append(f"{name} mW report {targets}, reproduced {values}")

    print("Estimated °C (report / reproduced)   Peak PCB      U2 T_J        BT1         J5 mean")
    rows = list(table(report, "| Case · air | Peak PCB |"))
    if len(rows) != len(ROWS):
        raise ValueError("Unexpected number of operating points")
    for (c, a, h), (label, *cells) in zip(ROWS, rows):
        if label != f"{c} · {a} °C":
            raise ValueError(f"Expected {c} at {a} °C, found {label}")
        s = summaries[c, a, h]
        values = [f"{s[k]:.1f}" for k in ("peak", "U2j", "BT1", "J5avg")]
        print(f"{label:<33}", " ".join(f"{r:>5}/{v:<5}" for r, v in zip(cells[:4], values)))
        if values != cells[:4]:
            errors.append(f"{label} report {cells[:4]}, reproduced {values}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(
        "PASS — all source powers, totals and 32 temperature estimates match at report precision."
    )


def draw(board, maps, powers, c, s):
    """Render a 50 °C sealed map in memory for comparison or explicit export."""
    pos, land, x, y = board.pos, board.land, board.x, board.y
    import matplotlib as mpl

    mpl.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle
    import matplotlib.patheffects as pe
    from matplotlib.colors import LinearSegmentedColormap

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    dark = "#112538"
    muted = "#456075"
    accent = "#006f70"
    bg = "#f5f8fa"
    cmap = LinearSegmentedColormap.from_list(
        "heat",
        [
            "#18274f",
            "#275c93",
            "#158f9c",
            "#4bbba2",
            "#e1d15d",
            "#f69e40",
            "#dd532e",
            "#9d183e",
            "#4c1133",
        ],
    )
    outline = [pe.withStroke(linewidth=2.2, foreground="#102536bd")]
    A = c == "A"
    fig = plt.figure(figsize=(14, 12), facecolor=bg)

    def tx(a, b, msg, size=11, weight="normal", color=dark, **kw):
        fig.text(a, b, msg, fontsize=size, weight=weight, color=color, va="center", **kw)

    def rule(y0, x0=0.70, x1=0.97):
        fig.add_artist(
            plt.Line2D([x0, x1], [y0, y0], transform=fig.transFigure, lw=0.8, color="#c1d2db")
        )

    tx(
        0.047,
        0.978,
        "RACEBOX   /   PHASE 5.5      •      SIMULATION 03      /      CASE " + c,
        11,
        "bold",
        accent,
    )
    tx(0.047, 0.943, "Charging under full load" if A else "Racing on battery power", 26, "bold")
    tx(
        0.047,
        0.910,
        (
            "5 V USB   /   1.5 A requested charge   /   full backlight"
            if A
            else "3.3 V battery   /   1.5 A discharge   /   full backlight"
        )
        + "     •     50 °C sealed ambient     •     h = 5 W/m²K per face",
        12,
        color=muted,
    )
    tx(0.967, 0.955, f"{sum(powers[c].values()):.2f} W", 25, "bold", ha="right")
    tx(0.967, 0.930, "estimated PCB heat", 10, color=muted, ha="right")
    T = maps[f"{c}_15.2_5"] + 50
    for j, base in enumerate([0.501, 0.089]):
        ax = fig.add_axes([0.047, base, 0.614, 0.37])
        im = ax.imshow(
            T[j],
            extent=[0, 132, 0, 68],
            origin="lower",
            cmap=cmap,
            vmin=75,
            vmax=140,
            interpolation="nearest",
        )
        ax.set_facecolor(bg)
        ax.spines[:].set_visible(False)
        ax.set_xticks(np.arange(0, 131, 10))
        ax.set_yticks([0, 10, 20, 30, 40, 50, 60, 68])
        ax.tick_params(length=0, pad=4, colors=muted, labelsize=9)
        tx(0.047, base + 0.382, ["TOP    /    GTL", "BOTTOM    /    GBL"][j], 11, "bold", accent)
        tx(0.661, base + 0.382, f"Peak   {s['peak'+str(j)]:.1f} °C", 13, "bold", ha="right")

        def boxpart(k, w, h, dx=0, dy=0, label=None, ls="-"):
            a, b, _ = pos[k]
            r = Rectangle(
                (a - w / 2, b - h / 2),
                w,
                h,
                fill=False,
                ec="white",
                lw=1,
                ls=ls,
                path_effects=outline,
            )
            ax.add_patch(r)
            if label != "":
                ax.text(
                    a + dx,
                    b + dy,
                    label or k,
                    color="white",
                    fontsize=9.5,
                    ha="center",
                    va="center",
                    weight="bold",
                    path_effects=outline,
                )

        if not j:
            for i in range(1, 6):
                boxpart("LED" + str(i), 3.7, 3.5, 0, -4.2)
            for args in [
                ("U4", 12.2, 16),
                ("U5", 3, 2.5, -4, 2),
                ("U7", 1.6, 2.9, 4, 0),
                ("U11", 1.6, 2.9, 4.6, 1),
                ("U2", 4, 4, 0, -4.1),
                ("U6", 3, 4, -3.9, -1),
                ("U8", 1.2, 1.6, 3.8, -1),
                ("L1", 4, 4, 0, 4.3),
                ("L2", 4, 4, 0, -4.2),
                ("L3", 4, 4, 4.3, 1),
                ("Q2", 1.3, 2.9, 0, 3.8),
                ("Q3", 1.3, 2.9, 0, -3.7),
                ("F1", 4.73, 3.41, -5.1, 0),
            ]:
                boxpart(*args)
        else:
            boxpart("U1", 18, 25.5)
            boxpart("J5", 82.5, 25, 0, 1, "J5   /   21700 holder", "--")
            for k in ["J5_1", "J5_2"]:
                q = land(k)
                a = np.average(x, weights=q)
                b = np.average(y, weights=q)
                ax.add_patch(
                    Rectangle(
                        (a - 3.75, b - 4.5),
                        7.5,
                        9,
                        fill=False,
                        ec="white",
                        lw=1,
                        path_effects=outline,
                    )
                )
            ax.add_patch(Circle((70, 52), 6.25, ec="white", fill=False, lw=1, path_effects=outline))
            ax.text(
                70,
                52,
                "BT1",
                color="white",
                ha="center",
                va="center",
                weight="bold",
                path_effects=outline,
            )
        loc = s["at" + str(j)]
        ax.plot(*loc, marker="o", ms=5, mfc="white", mec=dark, mew=1, zorder=6)
        dst = [(54, 24), (56, 7)][j] if A else [(43, 45), (53, 44)][j]
        ax.annotate(
            f"{s['peak'+str(j)]:.1f} °C",
            loc,
            dst,
            ha="center",
            color="white",
            fontsize=11,
            weight="bold",
            bbox=dict(boxstyle="round,pad=.34", fc=dark, ec="white", lw=0.8),
            arrowprops=dict(arrowstyle="-", lw=1.5, color=dark),
        )
    tx(0.70, 0.837, "BOARD TEMPERATURE    /    °C", 11, "bold", accent)
    cb = fig.colorbar(
        im,
        cax=fig.add_axes([0.70, 0.799, 0.27, 0.016]),
        orientation="horizontal",
        ticks=[75, 90, 100, 110, 120, 130, 140],
    )
    cb.outline.set_visible(False)
    cb.ax.tick_params(length=0, labelsize=9, colors=muted)
    tx(0.70, 0.741, "Local board peaks", 15, "bold")
    for i, (k, name) in enumerate(
        [
            ("U2", "Charger"),
            ("L1", "Charge inductor"),
            ("U6", "Buck-boost"),
            ("U1", "ESP32 module"),
            ("F1", "Resettable fuse"),
            ("U5", "IMU"),
            ("BT1", "Coin cell region"),
            ("J5", "Holder region"),
        ]
    ):
        yy = 0.701 - i * 0.036
        tx(0.70, yy, k, 11, "bold", accent)
        tx(0.747, yy, name, 11)
        tx(0.97, yy, f"{s[k]:.1f} °C", 11, "bold", ha="right")
        rule(yy - 0.018)
    tx(0.70, 0.388, "Junction estimates", 15, "bold")
    for i, k in enumerate(["U2", "U6", "U8"]):
        yy = 0.35 - i * 0.034
        tx(0.7, yy, k + "    " + dict(U2="BQ25601", U6="TPS63020", U8="TPS61023")[k], 11)
        tx(0.97, yy, f'{s[k+"j"]:.1f} °C', 11, "bold", ha="right")
    rule(0.259)
    tx(0.70, 0.228, "Operating limits", 14, "bold", "#973124")
    notes = (
        [
            "Requested load needs 2.35 A from USB.",
            "The input limit is 2.00 A. U2 would",
            "throttle before this steady state.",
            "Inhibit charging at 50 °C.",
        ]
        if A
        else [
            "LED1 is the hottest top-side location.",
            "The BT1 region exceeds 60 °C and",
            "the IMU region exceeds 85 °C.",
            "Reduce heat and verify in the enclosure.",
        ]
    )
    for i, note in enumerate(notes):
        tx(0.70, 0.195 - 0.023 * i, note, 10.6)
    rule(0.063, 0.047)
    tx(
        0.047,
        0.043,
        "Both faces use top-view coordinates in mm. Outlines show approximate bodies. White dots mark surface peaks.",
        10,
        color=muted,
    )
    tx(
        0.047,
        0.020,
        "Estimated steady state   /   0.5 mm grid   /   15.2 µm inner copper   /   125 grounded holes   /   fixed losses with no thermal feedback or automatic shutdown",
        10,
        color=muted,
    )

    png = io.BytesIO()
    fig.savefig(png, format="png", dpi=180)
    plt.close(fig)
    return png.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    plots = parser.add_mutually_exclusive_group()
    plots.add_argument(
        "--check-plots", action="store_true", help="compare PNG bytes without writing"
    )
    plots.add_argument("--plots", action="store_true", help="write only missing or changed PNGs")
    parser.add_argument(
        "--verbose", action="store_true", help="print local probes and U5 gradients"
    )
    args = parser.parse_args()
    start = perf_counter()
    board = Board()
    powers = power_cases()
    weights = {k: board.weight(k) for k in powers["A"]}
    maps = solve(board, powers, weights)
    regions = probes(board, weights)
    summaries = {}
    for c, a, h in ROWS:
        s = calc(board, regions, maps, powers, c, a, h)
        summaries[c, a, h] = s
        if args.verbose:
            print(c, a, h, {k: round(float(v), 3) for k, v in s.items() if not k.startswith("at")})
            print("U5 delta, dx, dy", gradient(board, maps, c, a, h))
    verify(powers, summaries)
    if args.check_plots or args.plots:
        changed = []
        for c, name in (("A", "charging"), ("B", "racing")):
            path = HERE / "plots" / f"sim3_thermal_map_{name}_50C.png"
            png = draw(board, maps, powers, c, summaries[c, 50, 5])
            if path.exists() and path.read_bytes() == png:
                print(path.name, "byte-identical")
            elif args.plots:
                path.write_bytes(png)
                print(path.name, "written")
            else:
                changed.append(path.name)
        if changed:
            raise SystemExit("PNG mismatch: " + ", ".join(changed))
    print(f"Measured elapsed time {perf_counter() - start:.1f} s")


if __name__ == "__main__":
    main()
