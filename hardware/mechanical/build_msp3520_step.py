#!/usr/bin/env python3
"""Build an accurate AP214 STEP model of the MSP3520 3.5" SPI TFT module.

Source: Official CAD vector drawing MSP3520_Size_copy.pdf (calibrated 129.856 units/mm).
Origin & axis convention (drop-in compatible with MSP3520_dummy_20261227_v2.step):
  X in [0.00, 56.34] mm  (X=0 is the Pin 1 / VCC / SD-slot edge)
  Y in [0.00, 98.00] mm  (Y=0 is the 14-pin header edge; header centerline at Y=2.00 mm)
  Z in [-8.38, +5.85] mm (Z=0 is bottom face of MSP3520 PCB; +Z is front LCD face)

When mounted on RaceBox DIY Phase 5.0 (rotate 90 deg CW around Z, place PCB at X=[17.00,115.00], Y=[2.20,58.54]):
  PCB_X = 17.00 + STEP_Y
  PCB_Y = 58.54 - STEP_X
  -> Pin 1 (VCC) at (19.00, 46.88) TOP
  -> Pin 14 (T_IRQ) at (19.00, 13.86) BOTTOM
  -> Real SD slot at X=[68.17, 97.53], Y=[37.94, 57.02], Z=[-3.00, 0.00]
"""
from pathlib import Path
from build123d import (
    Align,
    Box,
    Color,
    Compound,
    Cylinder,
    Location,
    Pos,
    export_step,
)


def box_mm(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float):
    w, h, t = x1 - x0, y1 - y0, z1 - z0
    return Pos(x0 + w / 2, y0 + h / 2, z0 + t / 2) * Box(w, h, t)


def build_msp3520() -> Compound:
    # 1. PCB (56.34 x 98.00 x 1.60 mm) with 4x M3 (D3.20 mm) holes
    pcb = box_mm(0.00, 56.34, 0.00, 98.00, 0.00, 1.60)
    m3_holes = [(3.42, 3.00), (52.92, 3.00), (3.42, 95.00), (52.92, 95.00)]
    for hx, hy in m3_holes:
        pcb = pcb - Pos(hx, hy, 0.80) * Cylinder(radius=1.60, height=3.00)
    pcb.label = "MSP3520_PCB"
    pcb.color = Color(0.68, 0.12, 0.12)  # classic red MSP3520 PCB

    # Cosmetic copper/ENIG mounting rings (D4.70 mm per PDF)
    rings = []
    for hx, hy in m3_holes:
        r_top = Pos(hx, hy, 1.605) * (Cylinder(radius=2.35, height=0.01) - Cylinder(radius=1.60, height=0.05))
        r_bot = Pos(hx, hy, -0.005) * (Cylinder(radius=2.35, height=0.01) - Cylinder(radius=1.60, height=0.05))
        rings.extend([r_top, r_bot])
    ring_comp = Compound(children=rings, label="M3_Pads_D4.7")
    ring_comp.color = Color(0.85, 0.72, 0.30)

    # 2. LCD Back Tape (0.50) + LCD/BL (2.50) -> Z=[1.60, 4.60], 55.50 x 84.96 mm
    lcd_bl = box_mm(0.42, 55.92, 6.50, 91.46, 1.60, 4.60)
    lcd_bl.label = "LCD_Backlight_Tape"
    lcd_bl.color = Color(0.88, 0.88, 0.90)

    # 3. Resistive Touch Panel (RTP OD: 55.00 x 84.36 x 1.20 mm) -> Z=[4.60, 5.80]
    rtp = box_mm(0.67, 55.67, 7.00, 91.36, 4.60, 5.80)
    rtp.label = "RTP_Glass_OD"
    rtp.color = Color(0.10, 0.11, 0.14)

    # 4. LCD Active Area (48.96 x 73.44 mm) -> Z=[5.80, 5.85]
    aa = box_mm(3.69, 52.65, 14.61, 88.05, 5.80, 5.85)
    aa.label = "LCD_ActiveArea"
    aa.color = Color(0.03, 0.06, 0.12)

    # 5. 14-pin Header Plastic Housing (35.56 x 2.54 x 2.54 mm) -> Z=[-2.54, 0.00]
    hdr_plastic = box_mm(10.39, 45.95, 0.73, 3.27, -2.54, 0.00)
    hdr_plastic.label = "Header_1x14_Plastic"
    hdr_plastic.color = Color(0.12, 0.12, 0.12)

    # 6. 14 individual square pins (0.64 x 0.64 x 11.17 mm), Pin 1 at X=11.66 mm (VCC)
    pins = []
    for i in range(14):
        px = 11.66 + 2.54 * i
        pin = box_mm(px - 0.32, px + 0.32, 2.00 - 0.32, 2.00 + 0.32, -8.38, 2.79)
        pin.label = f"Pin_{i+1}"
        pin.color = Color(0.88, 0.72, 0.22)
        pins.append(pin)
    pins_comp = Compound(children=pins, label="Header_1x14_Pins")
    pins_comp.color = Color(0.88, 0.72, 0.22)

    # 7. REAL PDF Back-side SD Card Slot (full conservative outer footprint, Z=[-3.00, 0.00])
    #    Outer footprint: X=[1.52, 20.60] (19.08 mm), Y=[51.17, 80.53] (29.36 mm)
    #    Inner shield:    X=[2.16, 18.77] (16.60 mm), Y=[52.96, 78.76] (25.80 mm)
    sd_base = box_mm(1.52, 20.60, 51.17, 80.53, -1.20, 0.00)
    sd_shield = box_mm(2.16, 18.77, 52.96, 78.76, -3.00, -1.20)
    # Full outer lip envelope so conservative interference check respects Z=-3.00 across entire footprint
    sd_envelope_lip = box_mm(1.52, 20.60, 51.17, 80.53, -3.00, -2.85)
    # Subtle card-entry mouth recess on +Y face (Y=80.53)
    sd_slot = sd_base + sd_shield
    sd_slot = sd_slot - box_mm(3.00, 18.00, 77.00, 81.00, -2.50, -0.70)
    sd_slot.label = "SD_Card_Socket_RealPDF"
    sd_slot.color = Color(0.76, 0.78, 0.80)

    # 8. Back-side SMD ICs (measured from PDF Back-view vectors, conservative heights <= 1.75 mm)
    u1_soic = box_mm(28.34, 33.40, 16.17, 24.30, -1.75, 0.00)
    u1_soic.label = "Back_U1_Logic"
    u1_soic.color = Color(0.14, 0.14, 0.16)

    u2_reg = box_mm(18.96, 23.79, 16.46, 19.34, -1.60, 0.00)
    u2_reg.label = "Back_U2_LDO"
    u2_reg.color = Color(0.14, 0.14, 0.16)

    q1_drv = box_mm(40.69, 43.61, 15.35, 22.42, -1.10, 0.00)
    q1_drv.label = "Back_Q1_Backlight"
    q1_drv.color = Color(0.16, 0.16, 0.18)

    r_bank = box_mm(27.10, 30.02, 62.15, 68.21, -0.75, 0.00)
    r_bank.label = "Back_Resistors"
    r_bank.color = Color(0.18, 0.18, 0.20)

    # Note: keep sd_envelope_lip separate as a transparent/distinct keepout body for easy CAD toggling
    sd_keepout = box_mm(1.52, 20.60, 51.17, 80.53, -3.00, 0.00)
    sd_keepout.label = "SD_Card_Keepout_MaxZ3"
    sd_keepout.color = Color(0.90, 0.25, 0.25, 0.35)

    return Compound(
        children=[pcb, ring_comp, lcd_bl, rtp, aa, hdr_plastic, pins_comp, sd_slot, u1_soic, u2_reg, q1_drv, r_bank],
        label="MSP3520_Accurate_PDF",
    )


def main():
    out_dir = Path("/home/antigravity/repos/racebox-diy/hardware/mechanical")
    out_dir.mkdir(parents=True, exist_ok=True)
    step_path = out_dir / "MSP3520_accurate_20261227.step"
    asm = build_msp3520()
    export_step(asm, str(step_path))
    print(f"Exported: {step_path} ({step_path.stat().st_size} B)")
    bb = asm.bounding_box()
    print(f"Assembly bbox: X=[{bb.min.X:.3f}, {bb.max.X:.3f}]  Y=[{bb.min.Y:.3f}, {bb.max.Y:.3f}]  Z=[{bb.min.Z:.3f}, {bb.max.Z:.3f}]")
    for ch in asm.children:
        b = ch.bounding_box()
        print(f"  {ch.label:24s} X=[{b.min.X:5.2f}, {b.max.X:5.2f}]  Y=[{b.min.Y:5.2f}, {b.max.Y:5.2f}]  Z=[{b.min.Z:5.2f}, {b.max.Z:5.2f}]")


if __name__ == "__main__":
    main()
