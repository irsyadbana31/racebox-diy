# RaceBox v2.4 | TPU gasket kit

**Prototype for an IP65 target · 2 January 2027 · SolidCraft 0.80.0**

Use the four flat [TPU print groups](../exports/tpu_kit/) with **all four [matching rigid parts](../exports/tpu_kit/mates/)**. The original v2.4 groove, port cutouts and door lands are incompatible. The [native assemblies](../sc/ip65/) use seated geometry. Printing the seated geometry would remove the designed interference. Keep the original rigid caps, saddle, diffuser, logo and antenna hardware. Omit the previous TPU kit and Poron insert.

[Exploded assembly](../renders/tpu_gasket_kit_exploded.png) · [Section sheet](../renders/cross_section_ip65_seals.png) · [Display drawing](../../datasheets/pdf/MSP3520_Size.pdf)

## Dimensions and closure

All dimensions in mm. Values below are nominal CAD dimensions. Axial compression is free height minus installed space, divided by free height. For radial fits the percentage basis is stated separately. Wall means minimum load-bearing TPU web or lip width. Raised bands and steps on a continuous substrate are surface features.

| Interface | Groove depth or seat | Free height or size | Target crush | Compression | Min wall |
|---|---|---|---|---|---|
| Parting line | 2.25 rear less 0.60 tongue, width 1.50 | 2.00 | 0.35 | 17.50% | 0.65 |
| J1 USB-C | 14.20 × 8.20 relief, 1.55 insertion | 14.50 × 8.50 bands | 0.15 radial | 16.48% of 0.91 band wall | 0.73 |
| J3 microSD | 15.00 × 3.20 slot, 1.55 insertion | 15.30 × 3.50 bands | 0.15 radial | 16.48% of 0.91 band wall | 0.73 |
| J4 SH1.0 | 8.00 × 4.80 port, 1.55 insertion | 8.30 × 5.10 bands | 0.15 radial | 16.48% of 0.91 band wall | 0.73 |
| 21700 L seal | 1.65 in door, width 1.50 | 2.00 × 1.40 | 0.35 | 17.50% | 0.65 |
| BR1220 ring | 0.65 door + 0.50 rear | 1.35 | 0.20 | 14.81% | 0.70 |
| 21700 cushions ×2 | 0.75 pocket + 0.20 nominal radial gap | 1.00 | up to 0.05 at tangent | up to 5.00% | 0.70 |
| Touch bezel | 1.00 recess + 0.20 glass gap | 1.46 | 0.26 | 17.81% | 0.66 |
| SW1–SW4 outer feet | Ø8.00 × 1.40 | Ø8.08 × 1.40 | 0.04 radial | 0.99% of free radius | 0.70 |
| SW1–SW4 shaft lips | Ø3.80 shaft | Ø3.76 bore | 0.02 radial stretch | 1.06% of bore radius | 0.70 |

The 1.40 crown carries two 0.65 ribs separated by 0.10. The stepped heel leaves room for lateral displacement. Measured free straight sections are 2.033 mm². The seated design preserves this area in 2.475 mm² of closed groove. The model distributes material into the heel relief. This is a geometric approximation. The four M3 shell fasteners and four battery door fasteners should bring the hard stops together uniformly. No torque, material modulus, reaction force or wall deflection has been qualified.

## Assembly notes

1. Print the four TPU files as supplied at 1:1, broad face down, Z minimum zero. Start with dry 85A, direct drive, a 0.4 nozzle, variable-width walls, 0.20 first layer and 0.10 subsequent layers, supports off. Check the two distinct rib paths and the 0.10 valley in a short coupon. Inspect for stringing and fused ribs. The 1.46 screen seal slices to 1.50 in the test profile, at the 0.30 upper crush limit. Measure the actual print and glass stack. Reject extra preload, including film under the lip. Repeat the fit and force tests for 95A.
2. Place the seam heel down, ribs toward the tongue. Route the 4.00-wide tethers out through the three rear breakouts before closing the shell. Fold the lids up, skirts inward, with the pull slots above the openings. The flexible necks and front bridges capture the straps. The two pressure bands start at 0.20 and 0.95 into each port. J1 and J3 lie at Y 34, J4 at X 101.5. J3 has an internal finger relief behind a continuous sealing land. Pull the J4 lid down clear of the RPM Pod harness before insertion. The open port and a connected unsealed harness have no claimed ingress rating.
3. Seat the battery ring in the door with crowns toward the rear shell. The extended L notch clears the BZ1 vent. Pads measure 45 × 10.4 × 1.00 each so both fit the available 21.2-wide door key, with a centre gap and edge clearance. Place their ribs toward the cell. The 21.2 diameter cell is a reference envelope. Check actual cell diameter and J5 load. Fit the smaller ring over BT1 at (70, 52), engage the two hooks, then fit the screw. The coin panel projects 0.60 farther aft than the original. Check fastener length and use sealed fastener interfaces on wet-side penetrations.
4. Seat the screen backing in the front recess with its 0.80 lip toward the glass. The drawing puts VA at X 28.11–105.95 and Y 5.09–55.65 after rotation. The through opening and seal aperture are X 27.31–106.75, Y 4.34–56.40, **79.44 × 52.06**. Minimum nominal margin is 0.80 in X and 0.75 in Y. The outer seal is X 25.96–108.10, Y 3.08–57.66, **82.14 × 54.58**, inside the modeled glass X 24.00–108.36, Y 2.87–57.87. The spread lip stays within the backing. Centre the glass carefully and keep matte hydrogel inside the aperture. No cover plate. The section sheet shows the far edge of the open bezel in solid pink behind the hatched cut.
5. Press each wiper foot into its counterbore with the small lip toward the cap. The shaft slides through the lip. The guide remains clear below it. SW1–SW4 use (8.5, 47), (8.5, 21), (123.5, 47), (123.5, 21). Confirm return and feel on each switch after cycling.
6. Bond the LED diffuser permanently with a continuous neutral-cure silicone or compatible epoxy bead. At BZ1 (112, 14.5), use the internal **Ø8.00 × 0.30** flat seat with an adhesive IP65/IP67 acoustic ePTFE membrane. The model uses a Ø7.90 × 0.25 reference disc. Verify the supplier's adhesive annulus clears all three 0.90 × 3.00 slots. Keep TPU and sealant out of the sound path. Check sound level with the populated PCB in place.

## Reopened models and exports

| SolidCraft check | Bodies | Intersections | Unchecked |
|---|---:|---:|---:|
| Seated, PCB and saddle, J6 5.5 | 68 | 0 | 0 |
| Seated, PCB and saddle, J6 8.5 | 68 | 0 | 0 |
| Enclosure with saddle | 28 | 0 | 0 |
| Enclosure without saddle | 27 | 0 | 0 |
| Exploded kit view | 14 | 0 | 0 |
| Plungers displaced 0.35 toward switches, each against assembly | 4 | 0 | 0 |

No excluded pairs, timeouts or truncation. [Free sections](ip65_sections.json) · [Native checks and TPU mesh results](ip65_geometry.json) · [Rigid meshes](ip65_mates.json) · [Pre-travel endpoint](ip65_pretravel.json) · [Support-free slices](ip65_slices.json).

STEP readback and directed-edge STL checks returned 1, 4, 1 and 4 closed connected solids in print groups 01–04. Each rigid mate also returned one closed solid. All meshes were exported at fine quality. Bambu Studio sliced all four groups at both 85A and 95A with a 0.4 nozzle, TPU material in the resulting toolpaths, supports disabled, zero support features. This is a digital test only.

## Scope and remaining gates

PCB reference `55dad18` and the interface contract are unchanged. Mechanical inputs came from the v2.4 builder, the Phase 5.6 perimeter CPL/GKO and the MSP3520 drawing. The PCB model uses the existing selected component envelopes. The 8.5 variant is a parameter rebuild of the native assembly. Rigid exports use J6 5.5.

`make check` passed. The separate `make check-enclosure` gate remains open because the contract still lists both component height limits as TBD and the mount as PARKED. No chassis release or mounting change is implied.

IP65 remains a target. Check print porosity, door hooks, screw seals, wall bow, cable and flap motion, lip wear, button force, vibration and cell loading on real parts. Test full-area touch response and absence of idle touches under clamp load, temperature and wet conditions. Verify dust and water-jet ingress with all closures installed before exposing electronics. No pressure, fatigue, material simulation or physical qualification was performed.

## Reproduction

Run from `hardware/enclosure-v24` with SolidCraft CLI 0.80.0 on PATH. The render sheet uses Pillow for typography and page layout. Slicer checks use the local Bambu Studio profiles at the path in `slice_ip65.py`.

```sh
python3 -B build_ip65.py
python3 -B verify_ip65.py
python3 -B slice_ip65.py
python3 -B render_ip65.py
```
