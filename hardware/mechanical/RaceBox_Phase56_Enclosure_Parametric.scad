// ============================================================================
// RaceBox DIY Phase 5.6 (c3cac6f, Economic PCBA + HASL) — Parametric Enclosure CAD (OpenSCAD)
// ============================================================================
// PCB Reference : hardware/output/pcb1-phase5.6-hasl-20270102/
// Board Envelope: 132.00 x 68.00 x 1.60 mm, R = 8.00 mm
// Origin (0,0,0): PCB Bottom-Left corner, Z = 0 is PCB Bottom surface
//                 Z = +1.60 is PCB Top surface
//
// Selector PART:
//   "assembly"     - Full assembled (or exploded via EXPLODE_MM) view
//   "front_shell"  - Top shell w/ open RTP LCD window, LED slot, SW1-4, M3 bosses
//   "rear_shell"   - Bottom shell w/ 21700 bay, port cutouts, BZ1 vent, RT1 groove, M8 mount
//   "battery_door" - Removable service door for 21700 & BR1220/CR1220
//   "led_diffuser" - Clear shift-light diffuser bar (X=62..90 mm, 7 mm pitch)
//   "button_caps"  - 4x TPU 95A tactile plungers (SW1-SW4)
//   "test_fit_jig" - Fast 2.0 mm verification plate matching all holes/cutouts
//   "pcb_mockup"   - Reference PCB w/ U1 cutout & key components
// ============================================================================

$fn = 48;

// --- USER CONTROLS ---
PART            = "assembly";
EXPLODE_MM      = 0;        // Set e.g. 22 for exploded preview in "assembly"
CROSS_SECTION_Y = 0;        // Set > 0 (e.g. 34 or 63.27) to cut at Y for clearance check
SHOW_PCB        = true;     // Show reference PCB & components inside assembly
J6_HEIGHT_MM    = 8.5;      // 8.5 (standard) or 5.5 (low-profile, -3 mm total height)
M8_MOUNT_STYLE  = "offset_boss"; // "offset_boss" (X=96,Y=52 clear of door/BT1/U1) or "bridge"

// --- CORE ENCLOSURE PARAMETERS (mm) ---
PCB_W      = 132.0;
PCB_H      = 68.0;
PCB_T      = 1.6;
PCB_R      = 8.0;

WALL       = 2.6;
CLEAR      = 0.35;
MARGIN_XY  = 4.0;                       // PCB edge to outer shell edge
OUT_W      = PCB_W + 2 * MARGIN_XY;     // 140.0 mm
OUT_H      = PCB_H + 2 * MARGIN_XY;     // 76.0 mm
OUT_R      = 11.0;

// Z-Stackup (Z=0 at PCB Bottom)
B2B_GAP    = (J6_HEIGHT_MM <= 6.0) ? 8.04 : 11.04;
LCD_THK    = 5.8;
TOP_BEZEL  = 2.2;
FRONT_Z_MIN = 0.0;                      // Split seam near PCB bottom/mid
FRONT_Z_MAX = PCB_T + B2B_GAP + LCD_THK + TOP_BEZEL; // 20.64 mm (J6=8.5) or 17.64 mm (5.5)

CELL_BAY_DEPTH = 23.0;                  // Confirm w/ caliper on real BH-21700 + cell!
DOOR_T         = 2.2;
REAR_Z_MIN     = -CELL_BAY_DEPTH;       // -23.0 mm
REAR_Z_MAX     = 0.0;

// --- EXACT PHASE 5.6 PCB COORDINATES (c3cac6f) ---
M3_HOLES = [
    [20.0,  5.62],
    [112.0, 5.62],
    [20.0,  55.12],
    [112.0, 55.12]
];
M3_DRILL = 3.2;
M3_BOSS_OD = 6.5;

J5_PEGS = [
    [36.0, 34.87],
    [104.0, 17.87]
];
J5_PEG_D = 4.0;

// U1 Antenna FR-4 cutout: X=[24.5..44.5], Y=[62.3..68.0], R=1.35 mm inside fillets
ANT_CUT_X0 = 24.5;
ANT_CUT_X1 = 44.5;
ANT_CUT_Y0 = 62.3;
ANT_CUT_Y1 = 68.0;
ANT_CUT_R  = 1.35;

// Metal-free keepout (combined ESP32_ANT_KEEPOUT + ESP32_ANT_OPEN_SIDE)
ANT_KEEP_X0 = 10.0;
ANT_KEEP_X1 = 58.5;
ANT_KEEP_Y0 = 62.2;

// LED1-LED5 (SK6812mini-012, uniform 7.0 mm pitch, center 76.0 mm)
LED_XS = [62.0, 69.0, 76.0, 83.0, 90.0];
LED_Y  = 63.27;
LED_SLOT_W = 34.0;
LED_SLOT_H = 4.6;
LED_SLOT_CX = 76.0;

// MSP3520 Resistive Touch Window (open bezel — do NOT glaze!)
LCD_ENV_X0 = 17.0;
LCD_ENV_Y0 = 2.2;
LCD_ENV_W  = 98.0;
LCD_ENV_H  = 56.34;
RTP_VA_W   = 77.84;
RTP_VA_H   = 50.56;
LCD_AA_CX  = 63.67;   // 17.0 + 9.95 + 73.44/2
LCD_AA_CY  = 30.37;   // (2.20 + 58.54) / 2

// Buttons
SW_POS = [
    [8.5,   47.0],    // SW1
    [8.5,   21.0],    // SW2
    [123.5, 47.0],    // SW3
    [123.5, 21.0]     // SW4
];

// Connectors & key parts
J1_POS  = [5.2,   34.0];   // USB-C (left edge)
J2_POS  = [112.5, 65.2];   // SMA GNSS (top edge)
J3_POS  = [124.2, 34.0];   // microSD (right edge)
J4_POS  = [101.5, 63.5];   // SH1.0 4P (top edge)
BZ1_POS = [112.0, 14.5];   // MLT-5020 Buzzer (Phase 5.6!)
U1_POS  = [34.5,  52.5];   // ESP32-S3 (Bottom)
U2_POS  = [46.5,  10.5];   // BQ25601 (Top)
U4_POS  = [105.5, 42.5];   // NEO-M9N (Top)
U5_POS  = [63.1,  36.0];   // LSM6DSV32X (Top)
U6_POS  = [66.5,  11.5];   // TPS63020 (Top)
U10_POS = [54.8,  60.3];   // LED buffer (Top)
J5_POS  = [70.0,  26.37];  // BH-21700 holder (Bottom)
BT1_POS = [70.0,  52.0];   // CR1220-A1 / BR1220 (Bottom)
RT1_POS = [54.0,  11.12];  // 103AT-2 leaded NTC (Top -> cell)

// Battery service door opening (covers J5 + BT1)
DOOR_X0 = 20.0;
DOOR_X1 = 118.0;
DOOR_Y0 = 12.0;
DOOR_Y1 = 41.0;
DOOR_SCREWS = [
    [DOOR_X0 + 3.0, DOOR_Y0 + 3.0],
    [DOOR_X1 - 3.0, DOOR_Y0 + 3.0],
    [DOOR_X0 + 3.0, DOOR_Y1 - 3.0],
    [DOOR_X1 - 3.0, DOOR_Y1 - 3.0]
];

// ============================================================================
// 2D HELPERS
// ============================================================================
module rrect2d(w, h, r) {
    offset(r = r) offset(delta = -r) square([w, h], center = false);
}

module outer_profile_2d() {
    translate([-MARGIN_XY, -MARGIN_XY])
        rrect2d(OUT_W, OUT_H, OUT_R);
}

module inner_cavity_2d() {
    translate([-MARGIN_XY + WALL, -MARGIN_XY + WALL])
        rrect2d(OUT_W - 2*WALL, OUT_H - 2*WALL, max(1.0, OUT_R - WALL));
}

module pcb_2d() {
    difference() {
        rrect2d(PCB_W, PCB_H, PCB_R);
        // U1 FR-4 edge cutout with R=1.35 mm inside fillets
        hull() {
            translate([ANT_CUT_X0 + ANT_CUT_R, ANT_CUT_Y0 + ANT_CUT_R])
                circle(r = ANT_CUT_R);
            translate([ANT_CUT_X1 - ANT_CUT_R, ANT_CUT_Y0 + ANT_CUT_R])
                circle(r = ANT_CUT_R);
            translate([ANT_CUT_X0, ANT_CUT_Y1 + 1.0])
                square([ANT_CUT_X1 - ANT_CUT_X0, 0.1]);
        }
    }
}

module capsule2d(w, h) {
    r = min(w, h) / 2;
    hull() {
        translate([-(w/2 - r), 0]) circle(r = r);
        translate([ (w/2 - r), 0]) circle(r = r);
    }
}

// ============================================================================
// PORT CUTOUTS (shared by front & rear shells)
// ============================================================================
module port_cutouts_3d() {
    // J1 USB-C (left edge, centered Z slightly above PCB top)
    translate([-MARGIN_XY - 1.0, J1_POS[1], PCB_T + 1.7])
        rotate([0, 90, 0])
            linear_extrude(WALL + MARGIN_XY + 4.0)
                capsule2d(5.2, 10.5);
    // J1 cable boot relief on exterior wall
    translate([-MARGIN_XY - 0.5, J1_POS[1], PCB_T + 1.7])
        rotate([0, 90, 0])
            linear_extrude(1.6)
                capsule2d(8.0, 13.5);

    // J3 microSD (right edge)
    translate([PCB_W - 2.0, J3_POS[1], PCB_T + 1.1])
        rotate([0, 90, 0])
            linear_extrude(MARGIN_XY + WALL + 4.0)
                capsule2d(3.2, 15.0);

    // J2 SMA GNSS (top edge)
    translate([J2_POS[0], PCB_H - 2.0, PCB_T + 3.2])
        rotate([-90, 0, 0])
            cylinder(d = 7.8, h = MARGIN_XY + WALL + 5.0);

    // J4 SH1.0 4P (top edge, optional rubber plug)
    translate([J4_POS[0] - 4.1, PCB_H - 1.5, PCB_T + 0.0])
        cube([8.2, MARGIN_XY + WALL + 4.0, 5.2]);

    // BZ1 Buzzer acoustic vents (Phase 5.6: 112.0, 14.5) on rear wall
    for (dy = [-2.0, 0.0, 2.0]) {
        translate([BZ1_POS[0] - 2.0, BZ1_POS[1] + dy - 0.5, REAR_Z_MIN - 1.0])
            cube([4.0, 1.0, DOOR_T + 3.0]);
    }
}

// ============================================================================
// PART 01: FRONT SHELL
// ============================================================================
module front_shell() {
    difference() {
        union() {
            // Outer shell body
            linear_extrude(FRONT_Z_MAX - FRONT_Z_MIN)
                outer_profile_2d();

            // Gasket tongue lip at seam
            translate([0, 0, -1.2])
                linear_extrude(1.2)
                    difference() {
                        offset(delta = -WALL*0.45) outer_profile_2d();
                        offset(delta = -WALL*0.95) outer_profile_2d();
                    }
        }

        // Hollow interior cavity
        translate([0, 0, -0.1])
            linear_extrude(FRONT_Z_MAX - TOP_BEZEL + 0.1)
                inner_cavity_2d();

        // Open Resistive Touch Window (RTP VA 77.84 x 50.56 mm)
        translate([LCD_AA_CX - RTP_VA_W/2, LCD_AA_CY - RTP_VA_H/2, FRONT_Z_MAX - TOP_BEZEL - 0.5])
            cube([RTP_VA_W, RTP_VA_H, TOP_BEZEL + 1.5]);

        // LED1-LED5 shift-light slot (34.0 x 4.6 mm centered at X=76.0, Y=63.27)
        translate([LED_SLOT_CX - LED_SLOT_W/2, LED_Y - LED_SLOT_H/2, FRONT_Z_MAX - TOP_BEZEL - 0.5])
            cube([LED_SLOT_W, LED_SLOT_H, TOP_BEZEL + 1.5]);

        // SW1-SW4 plunger openings (6.0 x 4.5 mm rounded)
        for (p = SW_POS) {
            translate([p[0], p[1], FRONT_Z_MAX - TOP_BEZEL - 0.5])
                linear_extrude(TOP_BEZEL + 1.5)
                    capsule2d(6.2, 4.7);
        }

        // Port cutouts
        port_cutouts_3d();
    }

    // Internal M3 standoff bosses (keep well clear of U1 antenna keepout!)
    difference() {
        union() {
            for (h = M3_HOLES) {
                translate([h[0], h[1], PCB_T])
                    cylinder(d = M3_BOSS_OD, h = FRONT_Z_MAX - TOP_BEZEL - PCB_T);
            }
        }
        // Brass insert pilot bores (Ø4.0 mm for M3x4x5 heat-set inserts)
        for (h = M3_HOLES) {
            translate([h[0], h[1], PCB_T - 0.1])
                cylinder(d = 4.0, h = 6.5);
        }
    }

    // Optical baffles between LED1..LED5 (4 dividers)
    for (i = [0 : len(LED_XS) - 2]) {
        dx = (LED_XS[i] + LED_XS[i+1]) / 2;
        translate([dx - 0.55, LED_Y - LED_SLOT_H/2, PCB_T + 1.5])
            cube([1.1, LED_SLOT_H, FRONT_Z_MAX - TOP_BEZEL - PCB_T - 1.5]);
    }
}

// ============================================================================
// PART 02: REAR SHELL
// ============================================================================
module rear_shell() {
    difference() {
        union() {
            // Outer rear tub
            translate([0, 0, REAR_Z_MIN])
                linear_extrude(REAR_Z_MAX - REAR_Z_MIN)
                    outer_profile_2d();

            // Optional reinforced M8 kart-stud boss (offset clear of door/BT1/U1)
            if (M8_MOUNT_STYLE == "offset_boss") {
                translate([96.0, 52.0, REAR_Z_MIN - 4.0])
                    cylinder(d = 22.0, h = 4.2);
            }
            if (M8_MOUNT_STYLE == "bridge") {
                // External structural saddle bridging across Battery_Door at X=66
                translate([54.0, 4.0, REAR_Z_MIN - 4.5])
                    cube([24.0, 60.0, 4.5]);
            }
        }

        // Hollow interior cavity
        translate([0, 0, REAR_Z_MIN + WALL])
            linear_extrude(REAR_Z_MAX - REAR_Z_MIN - WALL + 0.1)
                inner_cavity_2d();

        // Gasket groove at seam
        translate([0, 0, REAR_Z_MAX - 1.4])
            linear_extrude(1.5)
                difference() {
                    offset(delta = -WALL*0.40) outer_profile_2d();
                    offset(delta = -WALL*1.00) outer_profile_2d();
                }

        // Service opening for Battery_Door (J5 21700)
        translate([DOOR_X0, DOOR_Y0, REAR_Z_MIN - 0.2])
            cube([DOOR_X1 - DOOR_X0, DOOR_Y1 - DOOR_Y0, WALL + 0.6]);

        // Door mounting screw pilot bores (brass inserts)
        for (s = DOOR_SCREWS) {
            translate([s[0], s[1], REAR_Z_MIN - 0.2])
                cylinder(d = 4.0, h = 6.0);
        }

        // M8 stud hex pocket & bore
        if (M8_MOUNT_STYLE == "offset_boss") {
            translate([96.0, 52.0, REAR_Z_MIN - 4.5]) {
                cylinder(d = 8.4, h = 8.0);
                cylinder(d = 15.0, h = 4.0, $fn = 6); // M8 hex nut/head pocket
            }
        }
        if (M8_MOUNT_STYLE == "bridge") {
            translate([66.0, 34.0, REAR_Z_MIN - 5.0]) {
                cylinder(d = 8.4, h = 5.5);
                cylinder(d = 15.0, h = 3.5, $fn = 6);
            }
        }

        // RT1 NTC leaded wire channel (routes from X=54,Y=11.12 into 21700 bay)
        translate([RT1_POS[0] - 1.2, RT1_POS[1] - 1.0, REAR_Z_MIN + WALL - 1.0])
            cube([2.4, 10.0, 2.2]);

        // Shared port & BZ1 buzzer vents
        port_cutouts_3d();
    }

    // Internal landing pads for U2/U6 silicone thermal pads (1.5-2.0 mm)
    for (tp = [U2_POS, U6_POS]) {
        translate([tp[0] - 5.0, tp[1] - 5.0, -4.0])
            cube([10.0, 10.0, 2.2]);
    }
}

// ============================================================================
// PART 03: BATTERY DOOR (21700 + BR1220/CR1220 service access)
// ============================================================================
module battery_door() {
    difference() {
        union() {
            // Outer flush flange
            translate([DOOR_X0 - 4.5, DOOR_Y0 - 4.5, REAR_Z_MIN - DOOR_T])
                linear_extrude(DOOR_T)
                    rrect2d((DOOR_X1 - DOOR_X0) + 9.0, (DOOR_Y1 - DOOR_Y0) + 9.0, 3.0);
            // Inner alignment plug
            translate([DOOR_X0 + CLEAR, DOOR_Y0 + CLEAR, REAR_Z_MIN])
                linear_extrude(WALL)
                    rrect2d((DOOR_X1 - DOOR_X0) - 2*CLEAR, (DOOR_Y1 - DOOR_Y0) - 2*CLEAR, 2.0);
        }
        // 4x M3 countersunk/clearance holes
        for (s = DOOR_SCREWS) {
            translate([s[0], s[1], REAR_Z_MIN - DOOR_T - 0.2])
                cylinder(d = 3.4, h = DOOR_T + WALL + 0.5);
        }
    }
}

// ============================================================================
// PART 04: LED DIFFUSER (PETG Clear / Frosted Acrylic 2-3 mm)
// ============================================================================
module led_diffuser() {
    translate([LED_SLOT_CX - (LED_SLOT_W - 0.4)/2, LED_Y - (LED_SLOT_H - 0.4)/2, FRONT_Z_MAX - TOP_BEZEL])
        cube([LED_SLOT_W - 0.4, LED_SLOT_H - 0.4, 2.4]);
}

// ============================================================================
// PART 05: BUTTON CAPS x4 (TPU 95A)
// ============================================================================
module button_caps() {
    for (p = SW_POS) {
        translate([p[0], p[1], FRONT_Z_MAX - TOP_BEZEL - 1.2]) {
            // Retention flange inside bezel
            linear_extrude(1.0) capsule2d(8.2, 6.5);
            // Tactile plunger protruding +0.8 mm
            translate([0, 0, 1.0]) linear_extrude(TOP_BEZEL + 1.0) capsule2d(5.7, 4.2);
        }
    }
}

// ============================================================================
// PART 06: TEST-FIT JIG (fast 2.0 mm verification print!)
// ============================================================================
module test_fit_jig() {
    difference() {
        linear_extrude(2.0) pcb_2d();
        // M3 mounting holes
        for (h = M3_HOLES)
            translate([h[0], h[1], -0.2]) cylinder(d = M3_DRILL, h = 2.4);
        // J5 alignment pegs
        for (peg = J5_PEGS)
            translate([peg[0], peg[1], -0.2]) cylinder(d = J5_PEG_D + 0.3, h = 2.4);
        // LED1-LED5 centers
        for (lx = LED_XS)
            translate([lx, LED_Y, -0.2]) cylinder(d = 3.8, h = 2.4);
        // SW1-SW4 centers
        for (p = SW_POS)
            translate([p[0], p[1], -0.2]) linear_extrude(2.4) capsule2d(6.0, 4.5);
        // J1, J2, J3, J4, BZ1 markers
        translate([J1_POS[0], J1_POS[1], -0.2]) cube([6.0, 10.0, 2.4], center = true);
        translate([J2_POS[0], J2_POS[1], -0.2]) cylinder(d = 7.4, h = 2.4);
        translate([J3_POS[0], J3_POS[1], -0.2]) cube([10.0, 15.0, 2.4], center = true);
        translate([J4_POS[0], J4_POS[1], -0.2]) cube([8.2, 5.2, 2.4], center = true);
        translate([BZ1_POS[0], BZ1_POS[1], -0.2]) cylinder(d = 5.0, h = 2.4);
        // RT1 hole
        translate([RT1_POS[0], RT1_POS[1], -0.2]) cylinder(d = 2.5, h = 2.4);
    }
}

// ============================================================================
// REFERENCE PCB MOCKUP (Phase 5.6 c3cac6f)
// ============================================================================
module pcb_mockup() {
    color([0.05, 0.25, 0.12])
        difference() {
            linear_extrude(PCB_T) pcb_2d();
            for (h = M3_HOLES)
                translate([h[0], h[1], -0.2]) cylinder(d = M3_DRILL, h = PCB_T + 0.4);
            for (peg = J5_PEGS)
                translate([peg[0], peg[1], -0.2]) cylinder(d = J5_PEG_D, h = PCB_T + 0.4);
        }
    // MSP3520 TFT envelope
    color([0.10, 0.18, 0.28, 0.85])
        translate([LCD_ENV_X0, LCD_ENV_Y0, PCB_T + B2B_GAP])
            cube([LCD_ENV_W, LCD_ENV_H, LCD_THK]);
    // 21700 cell cylinder on Bottom
    color([0.15, 0.40, 0.80])
        translate([J5_POS[0], J5_POS[1], -11.5])
            rotate([0, 90, 0])
                cylinder(d = 21.4, h = 70.5, center = true);
    // BR1220 / CR1220 coin cell on Bottom
    color([0.75, 0.78, 0.80])
        translate([BT1_POS[0], BT1_POS[1], -3.0])
            cylinder(d = 12.5, h = 2.5);
    // LED1-LED5 shift lights
    for (i = [0 : len(LED_XS) - 1]) {
        c = (i < 2) ? [0.1, 0.95, 0.2] : (i == 2 ? [0.98, 0.8, 0.05] : [0.98, 0.15, 0.1]);
        color(c) translate([LED_XS[i] - 1.85, LED_Y - 1.75, PCB_T]) cube([3.7, 3.5, 1.1]);
    }
    // U1 ESP32-S3 shield (Bottom)
    color([0.7, 0.72, 0.74])
        translate([U1_POS[0] - 9.0, U1_POS[1] - 9.1, -3.2]) cube([18.0, 18.2, 3.2]);
    // BZ1 buzzer (Top)
    color([0.12, 0.12, 0.14])
        translate([BZ1_POS[0] - 2.5, BZ1_POS[1] - 2.75, PCB_T]) cube([5.0, 5.5, 2.0]);
    // Thermal pads U2 / U6
    color([0.3, 0.65, 0.95, 0.8]) {
        translate([U2_POS[0] - 5.0, U2_POS[1] - 5.0, PCB_T + 0.8]) cube([10.0, 10.0, 1.5]);
        translate([U6_POS[0] - 5.0, U6_POS[1] - 5.0, PCB_T + 0.8]) cube([10.0, 10.0, 1.5]);
    }
    // Keepout visualization (semi-transparent red box in assembly preview only)
    %translate([ANT_KEEP_X0, ANT_KEEP_Y0, -2.0])
        cube([ANT_KEEP_X1 - ANT_KEEP_X0, 6.7, 6.0]);
}

// ============================================================================
// MAIN DISPATCH
// ============================================================================
module render_part() {
    if (PART == "front_shell")  color([0.12, 0.13, 0.15]) front_shell();
    if (PART == "rear_shell")   color([0.10, 0.11, 0.13]) rear_shell();
    if (PART == "battery_door") color([0.15, 0.16, 0.18]) battery_door();
    if (PART == "led_diffuser") color([0.90, 0.95, 1.0, 0.55]) led_diffuser();
    if (PART == "button_caps")  color([0.78, 0.15, 0.15]) button_caps();
    if (PART == "test_fit_jig") color([0.2, 0.55, 0.85]) test_fit_jig();
    if (PART == "pcb_mockup")   pcb_mockup();
    if (PART == "assembly") {
        translate([0, 0,  EXPLODE_MM * 1.35]) color([0.90, 0.95, 1.0, 0.55]) led_diffuser();
        translate([0, 0,  EXPLODE_MM * 1.15]) color([0.78, 0.15, 0.15]) button_caps();
        translate([0, 0,  EXPLODE_MM * 0.85]) color([0.12, 0.13, 0.15, 0.92]) front_shell();
        if (SHOW_PCB) pcb_mockup();
        translate([0, 0, -EXPLODE_MM * 0.95]) color([0.10, 0.11, 0.13]) rear_shell();
        translate([0, 0, -EXPLODE_MM * 1.45]) color([0.15, 0.16, 0.18]) battery_door();
    }
}

if (CROSS_SECTION_Y > 0) {
    difference() {
        render_part();
        translate([-50, CROSS_SECTION_Y, -60]) cube([250, 120, 150]);
    }
} else {
    render_part();
}
