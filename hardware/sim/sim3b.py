"""SIM3B. Run from repo root with the dependencies in sim3_reproduce.py."""

import os
from time import perf_counter
from math import sqrt
from itertools import product

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np
import sim3_reproduce as sim

# From owner, currents in mA except battery branch in A. C3 estimates idle SD,
# active IMU, five dark pixels at SIM3 idle current. Zero charge denotes racing.
#         U1  GNSS ant SD IMU LCD LEDs  Icharge
LOAD = {
    "R1": (110, 60, 40, 40, 1, 150, 15, 0),
    "R2": (160, 60, 40, 40, 1, 200, 60, 0),
    "C1": (0.5, 0, 0, 0, 0, 0, 0, 1.5),
    "C2": (0.5, 0, 0, 0, 0, 0, 0, 1),
    "C3": (110, 60, 40, 0, 1, 150, 3, 0.75),
    "C4": (0.5, 0, 0, 0, 0, 0, 0, 2),
}
AIR = {c: (35, 45) if c.startswith("R") else (25, 35) for c in LOAD}
BC = {"Base": [(5, 5), (6, 6), (10, 10)], "A": [(5, 5), (6, 6), (10, 10)], "B": [(5, 15)]}
EXTRA = [(65.4, 11.45), (65.45, 12.02), (66.2, 12.05), (67, 12.05), (66.4, 10.96), (67.3, 10.96)]
# Each case has two path resistance settings crossed with three current factors.
CORNERS = list(product((False, True), (1.0, 0.95, 1.05)))
ETA_RACE = sim.power("B", 1.5)[1][-1]


def current(volts, resistance, watts):
    """Lower root of I(V-IR) = P."""
    return 2 * watts / (volts + sqrt(volts**2 - 4 * resistance * watts))


def load(c, ceramic, high, scale):
    m, g, ant, sd, imu, lcd, led = np.array(LOAD[c][:-1]) * scale / 1000
    i = LOAD[c][-1] * scale
    race, active = i == 0, lcd > 0
    rq = 0.085 if high else 0.051
    rf = (0.018 if high else 0.015) if ceramic else (0.050 if high else 0.025)
    rb = 2 * rq + rf + 0.017965 + 0.030
    p = dict(U1=3.45 * m, U4=3.3 * g, U7=0.15 * g, U11=0.135 * ant**2, U5=3.45 * imu, J3=3.45 * sd)
    p.update({f"LED{j}": 4.95 * led / 5 for j in range(1, 6)})
    p5 = 4.95 * (lcd + led)
    p8 = p5 / 0.90
    p["L3"] = 0.052 * (p8 / 3.45) ** 2
    p["U8"] = p8 - p5 - p["L3"]
    p["3V3"] = 0.053581 * m * m + 0.013908 * (p8 / 3.45) ** 2 + 0.090281 * sd**2
    out = 3.45 * (m + g + ant + imu + sd) + p8 + p["3V3"]
    pin = out / (ETA_RACE if race else 0.92) if active else out + 0.001
    if race:
        i = current(3.3, rb + 0.011235, pin)
    vsys = 3.3 - i * rb if race else 3.7 + i * rb
    isys = i if race else current(vsys, 0.011235, pin)
    p.update(
        Q2=i * i * rq, Q3=i * i * rq, F1=i * i * rf, BAT=i * i * 0.017965, SYS=0.011235 * isys**2
    )
    p["L2"] = 0.039 * (max(isys, out / 3.45) ** 2 + 0.35**2 / 12) if active else 0
    p["U6"] = pin - out - p["L2"]
    il = 0 if race else i + isys
    p["L1"] = 0.052 * (il**2 + 0.40**2 / 12) if il else 0
    buck = vsys * il / 0.89
    p["U2"] = 0.030 * i * i + buck - vsys * il - p["L1"]
    usb = current(5, 0.02017, buck)
    p["VBUS"] = 0.02017 * usb**2
    balance = (
        sum(p.values())
        + 4.95 * lcd
        + 3.45 * ant
        - p["U11"]
        + (3.7 * i if not race else -3.3 * i)
        - 5 * usb
    )
    assert min(p.values()) >= 0 and abs(balance) < 1e-10
    return p, i, usb


def solve(board, weights, powers, ht, hb):
    """SIM3 LU with independent face coefficients and batched linear sources."""
    n = board.n
    # Factor repeated loads through their independent source combinations.
    power = np.array([[p.get(k, 0) for p in powers.values()] for k in weights])
    u, s, v = np.linalg.svd(power, full_matrices=False)
    rank = (s > 1e-14).sum()
    mix = s[:rank, None] * v[:rank]
    np.testing.assert_allclose(u[:, :rank] @ mix, power, rtol=0, atol=1e-12)
    rhs = np.zeros((4 * n, rank))
    for j, (k, area) in enumerate(weights.items()):
        layer = board.pos.get(k, (0, 0, 0))[2]
        w = area[board.valid]
        rhs[layer * n : (layer + 1) * n] += np.outer(w / w.sum(), u[j, :rank])
    watts = power.sum(axis=0)
    np.testing.assert_allclose(rhs.sum(axis=0) @ mix, watts, atol=1e-12)
    sink = np.repeat([ht, 0, 0, hb], n) * 0.25e-6
    A = board.matrix(15.2) + sim.diags(sink, format="csc")
    T = sim.splu(A, permc_spec="MMD_AT_PLUS_A").solve(rhs)
    err = np.max(abs((sink @ T) @ mix - watts))
    residual = np.max(abs((A @ T - rhs) @ mix))
    assert err < 1e-7 and residual < 1e-10
    faces = T.reshape(4, n, rank)[[0, 3]] @ mix
    maps = {}
    for j, k in enumerate(powers):
        arr = np.full((2, *board.x.shape), np.nan)
        arr[:, board.valid] = faces[:, :, j]
        maps[f"{k}_15.2_{ht}"] = arr
    return maps, err, residual


def sweep():
    start = perf_counter()
    board = sim.Board()
    ref = sim.power_cases()
    weights = {k: board.weight(k) for k in ref["A"]}
    regions = sim.probes(board, weights)
    results, images, regression = {}, {}, {}
    errors = []
    original = board.via.copy()
    for hw, boundaries in BC.items():
        board.via = original.copy()
        if hw != "Base":
            for x, y in EXTRA:
                assert weights["U6"][int(2 * y), int(2 * x)] > 0
                board.via.append(dict(x_mm=x, y_mm=y, drill_mm=0.254))
        ep = [(int(2 * v["y_mm"]), int(2 * v["x_mm"])) for v in board.via]
        assert sum(weights["U6"][cell] > 0 for cell in ep) == (3 if hw == "Base" else 9)
        loads = {
            (c, j): load(c, hw != "Base", *corner) for c in LOAD for j, corner in enumerate(CORNERS)
        }
        powers = {k: p for k, (p, i, usb) in loads.items()}
        powers["I"] = ref["I"]
        for ht, hb in boundaries:
            if hw == "Base":
                for c, a, h in sim.ROWS:
                    if h == ht:
                        powers[c] = ref[c]
            maps, err, res = solve(board, weights, powers, ht, hb)
            errors.append((err, res))
            print(hw, ht, hb, err, res, perf_counter() - start, flush=True)
            if hw == "Base":
                for c, a, h in sim.ROWS:
                    if h == ht:
                        regression[c, a, h] = sim.calc(board, regions, maps, powers, c, a, h)
            for k, (p, i, usb) in loads.items():
                c, j = k
                for a in AIR[c]:
                    info = sim.calc(board, regions, maps, powers, k, a, ht)
                    info.update(i=i, usb=usb, W=sum(p.values()))
                    if hw != "Base":
                        del info["F1hold"], info["bghold"]
                    results[hw, ht, c, a, j] = info
                if c == "C4" and j == 0 and ht == 5:
                    images[hw] = maps[f"{k}_15.2_{ht}"][1] + 25
            del maps
    sim.verify(ref, regression)
    return results, images, np.max(errors, axis=0), perf_counter() - start


def limits(c, upgraded=False):
    t = dict(
        U2j=95,
        U6j=110,
        U7j=110,
        U8j=110,
        U5=80,
        U1=80 if upgraded else 65,
        BT1=80 if upgraded else 60,
    )
    if c.startswith("C"):
        t.update(J5avg=45, JP=45)
    return t


def violations(c, s, upgraded=False):
    over = [k for k, t in limits(c, upgraded).items() if s[k] > t]
    if "F1hold" in s:
        if not s["F1hold"] >= 1.2 * s["i"]:
            over.append("F1")
    elif s["F1"] > 85:
        over.append("F1")
    if s["usb"] > 2:
        over.append("USB")
    return over


def grade(c, points, upgraded=False):
    """Strict nominal violations fail. Separate conditional screening for ceramic F1."""
    issues = [violations(c, s, upgraded) for s in points]
    if issues[0]:
        return "FAIL"
    if any(issues) or "F1hold" not in points[0]:
        return "MARGIN"
    return "PASS"


def plot(results, images, path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    from matplotlib.colors import LinearSegmentedColormap

    ink, muted, teal, red = "#132f41", "#4b6376", "#006f70", "#ac3429"
    cmap = LinearSegmentedColormap.from_list(
        "heat",
        [
            "#1b355b",
            "#256491",
            "#168e9c",
            "#78c1ad",
            "#f3df86",
            "#efa351",
            "#dd562c",
            "#9f243c",
            "#540c39",
        ],
    )
    fig = plt.figure(figsize=(14, 6.6), facecolor="#f5f8fa")

    def label(x, y, msg, size=11, color=ink, weight="normal", ha="left"):
        fig.text(x, y, msg, fontsize=size, va="center", ha=ha, color=color, weight=weight)

    label(0.04, 0.94, "RACEBOX   /   PHASE 5.5      •      SIM 3B     /     C4", 11, teal, "bold")
    label(0.04, 0.868, "2.0 A charging with peripheral loads off", 24, ink, "bold")
    label(
        0.04,
        0.806,
        "Estimated bottom copper temperature at 25 °C ambient   •   Nominal losses   •   Top-view coordinates",
        12,
        muted,
    )
    cbax = fig.add_axes([0.724, 0.89, 0.23, 0.022])
    label(0.724, 0.939, "Board temperature  /  °C", 10, ink, "bold")
    for j, (hw, title) in enumerate(zip(BC, ["Baseline", "Option A", "Option B"])):
        x = 0.04 + j * 0.314
        w = 0.29
        label(x, 0.718, title, 15, ink, "bold")
        label(
            x + w,
            0.718,
            "h = 5 / " + ("15" if hw == "B" else "5") + " W/m²K",
            10,
            muted,
            ha="right",
        )
        ax = fig.add_axes([x, 0.375, w, 0.32])
        im = ax.imshow(
            images[hw],
            extent=[0, 132, 0, 68],
            origin="lower",
            vmin=25,
            vmax=70,
            cmap=cmap,
            interpolation="nearest",
        )
        ax.axis("off")
        ax.contour(
            np.arange(0.25, 132, 0.5),
            np.arange(0.25, 68, 0.5),
            images[hw],
            levels=[45],
            colors="white",
            linewidths=1.1,
        )
        for width, color in [(2.6, "#fff"), (1.3, ink)]:
            ax.add_patch(Rectangle((23.2, 21.87), 7.5, 9, fill=False, ec=color, lw=width))
        ax.annotate(
            "J5+",
            (26.95, 30.87),
            (18, 48),
            ha="center",
            color=ink,
            fontsize=10,
            weight="bold",
            bbox=dict(boxstyle="round,pad=.23", fc="white", ec="none"),
            arrowprops=dict(arrowstyle="-", lw=1.2, color="white"),
        )
        for k, (name, idx) in enumerate(
            [("Nominal", 0), ("Higher resistance", 3), ("Higher resistance and +5% current", 5)]
        ):
            temp = results[hw, 5, "C4", 25, idx]["JP"]
            label(x, 0.327 - k * 0.055, name, 10.5, muted)
            label(
                x + w,
                0.327 - k * 0.055,
                f"{temp:.2f} °C",
                12,
                teal if temp <= 45 else red,
                "bold",
                "right",
            )
        fig.add_artist(
            plt.Line2D(
                [x, x + w], [0.299, 0.299], transform=fig.transFigure, lw=0.6, color="#c3d2db"
            )
        )
    cb = fig.colorbar(im, cax=cbax, orientation="horizontal", ticks=[25, 35, 45, 55, 65, 70])
    cb.outline.set_visible(False)
    cb.ax.tick_params(labelsize=9, length=0, colors=muted)
    label(
        0.04,
        0.125,
        "The box marks the positive battery land. The white contour marks 45 °C. Values below each map are peak land temperatures.",
        11,
        ink,
        "bold",
    )
    label(
        0.04,
        0.066,
        "h is listed top / bottom. The model omits cell self-heating. Option B assumes a uniform rear sink. The Phase 5.5 charge ceiling remains 1.5 A.",
        10.5,
        muted,
    )
    fig.savefig(path, dpi=160)
    plt.close(fig)


def export_csv(results, path):
    import csv

    keys = ["peak", "U2j", "U6j", "U7j", "U8j", "U5", "U1", "BT1", "J5avg", "JP", "F1"]
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(
            [
                "case",
                "air_C",
                "hw",
                "h_top",
                "h_bot",
                "path",
                "current_factor",
                "branch_A",
                "USB_A",
                "PCB_W",
                *(k + "_C" for k in keys),
                "required_hold_A",
                "PTC_hold_A",
                "PTC_margin_pct",
                "exceeded",
                "corner_grade",
                "grade_with_ECC_and_BR",
                "sweep_grade",
            ]
        )
        for (hw, h, c, a, j), s in results.items():
            high, factor = CORNERS[j]
            group = [results[hw, h, c, a, n] for n in range(len(CORNERS))]
            ptc = s.get("F1hold")
            hold = [] if ptc is None else [ptc, 100 * (ptc / s["i"] - 1)]
            values = [s[k] for k in ["i", "usb", "W", *keys]] + [1.2 * s["i"]] + hold
            writer.writerow(
                [
                    c,
                    a,
                    hw,
                    h,
                    dict(BC[hw])[h],
                    "high" if high else "nominal",
                    factor,
                    *(f"{v:.6f}" if np.isfinite(v) else "outside" for v in values),
                    *([] if hold else ["", ""]),
                    " ".join(violations(c, s)),
                    grade(c, [s]),
                    grade(c, [s], True),
                    grade(c, group),
                ]
            )


if __name__ == "__main__":
    from pathlib import Path
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="Write per-corner data")
    parser.add_argument("--plot", type=Path, help="Write comparison PNG")
    args = parser.parse_args()
    results, images, errors, elapsed = sweep()
    print(f"Measured sweep {elapsed:.2f} s, maximum heat imbalance / nodal residual (W) {errors}")
    for c in LOAD:
        for a in AIR[c]:
            print(
                c,
                a,
                *(
                    f"{hw}({ht}/{hb}) "
                    + grade(c, [results[hw, ht, c, a, j] for j in range(len(CORNERS))])
                    for hw in BC
                    for ht, hb in BC[hw]
                ),
            )
    if args.csv:
        export_csv(results, args.csv)
    if args.plot:
        plot(results, images, args.plot)
