# Layout 2, version 2 (review fixes, 2026-12-29)

Built on `review/trial.kicad_pcb`. Same outline: 64.0 x 17.78 mm, 4 layers. The real project was not changed.
Coordinates below are plan coordinates (board = plan + (160, 100)). JSON files use board coordinates.

## Acceptance checks
| Check | Result |
|---|---|
| Unconnected (zones refilled) | 0 |
| DRC errors | 4, all inside J2 (0.183 mm hole clearance). Also 11 silkscreen warnings |
| Pad nets against the current schematic | 439 pads, 0 differences |
| Values and footprints against the schematic | 1 difference: L40 value text is "2.0n 600mA" on the board, "2.0n 900mA" in the schematic |
| Via holes in small-part pads | 0. In 15 places a hole edge is only 0.08 to 0.095 mm from a pad (9 before) |
| Copper | 766 tracks, 430 vias, 28 copper zones, 6 rule areas |

## Parts moved
- R26: 0.2 mm up, to (-22.2, -2.6).
- TP5 (VREF_PA) and TP4 (PA_EN) swapped places. TP5 is at (-33.3, -5.62), TP4 at (-40.15, -6.4), both on the back.
  **The silkscreen must follow this:** the "PA EN" text in the current `silk.json` sits at the old TP4 place.

## Changes
1. RF filter grounds: 0.5 mm GND bars. Pad edge to GND via centre: C47.2 0.18, C48.2 0.37, C49.2 0.21, C46.2 0.18, R45.2 0.26 mm.
2. Copper gap from FL1.1: PA_EN via 0.275 to 0.945 mm, VBAT_ADC 0.225 to 0.775, EN_5V 0.925 to 2.145. Three GND vias between.
   The left edge of the mask opening moved from x = -43.95 to -43.80 for the PA_EN via.
3. In1 cutouts: GND vias added round FL1.1, FL1.3 and J6.1. In2 is solid GND under all three.
4. U4 pins 1 and 3: front pour `3V3_U4P1_F`, second +3V3 via at (-17.38, 4.94).
5. Thermal relief on J1.2 and the GND pads of 35 small parts: `pad_overrides.json`. J1.2 has **3 spokes, not 4**: the board edge
   leaves no room for the bottom one. Vias beside J1.2 moved out of the relief gap.
6. The VREF_PA branch on In2 is gone.
7. GPIO10: **not changed**, still runs under L2 on the front. The best route round L2 needed 5 more vias and crossed the USB pair twice.
8. Power necks, see below.

## Narrowest copper, mm
Measured on filled copper, 0.02 mm grid. "Limit" = the chip pad or the via ring at the end of the path, not the pour.

| Net | Before | Now | Where now |
|---|---|---|---|
| +5V_PA, In2 trunk to the bottom vias | 0.18 (first version), 0.46 (trial) | 1.05 | (-32.28, 2.28) |
| +5V_PA, In2 from the top vias | 0.50 | 0.72 | (-31.06, -6.50) |
| +5V_PA, front feed to U8 pins 18-20 | 0.30 | 0.58 | limit: via at (-37.1, 8.3) |
| +5V_PA, U2 output | 0.72 | 0.72 | (-39.50, -3.36) |
| +5V_PA, to U7 | 0.46 | 0.46 | limit: single via (-29.05, -4.55) |
| VBAT_IN | 1.42 | 1.42 | limit: F1 pad |
| VBAT_F, In2 | 0.55 | 0.86 | (-49.10, -8.06) |
| VBAT_F, back | 1.29 | 1.25 | (-47.70, 2.14), cut by the new GND vias |
| VBAT_P | 0.26 | 0.26 | limit: U1 pin 5, 0.30 mm wide |
| VIN_PROT, at U1 pin 6 | 0.18 | 0.25 | (-49.20, -3.20); the pin is 0.30 mm wide |
| VIN_PROT, to U2 | 0.70 | 0.70 | limit: U2 pads |
| +5V_SYS, back | 0.51 | 0.51 | limit: vias at D5; trunk 0.77 |
| VBUS, front | 0.38 | 0.54 | (1.96, -2.60) and (3.36, 2.48) |

## Impedance of the three pads (estimate only)
Own 2D field calculation, solid In1 against cutout, 0.2 mm side gap. Check: it gives 51 ohm for the 0.155 mm trace.
It ignores pad ends, vias and the parts themselves. Not a 3D simulation and not measured.

| Pad | Before | After | Pad capacitance |
|---|---|---|---|
| FL1.1, FL1.3 | about 9 ohm | about 26 ohm | 0.76 to 0.23 pF |
| J6.1 | about 15 ohm | about 31 ohm | 0.45 to 0.19 pF |

## Not verified
- No RF, thermal or voltage-drop simulation. No test of hand soldering.
- C59.2 stays solid: only one spoke fitted. Bulk and power capacitors also stay solid.
- EN_5V has a 0.12 mm trace on the back past the VIN_PROT copper.

## Transfer list (from the first version's layout, or from an empty board)
1. Outline is unchanged. Place parts from `placements.json`; against version 1 only R26, TP4 and TP5 differ.
2. Delete all tracks, vias and zones. Set `final.kicad_dru` and the rule areas from `zones.json` first, including the In1 areas FL1_1, FL1_3, J6_1.
3. Tracks and vias from `copper.json`; check the numbers in `copper_counts.json`.
4. Pad settings from `pad_overrides.json`. The J1.2 gap of 0.3 mm had to be written into the file; the pcbnew setter failed.
5. Copper zones from `zones.json`, then refill.
6. Replace the B.Mask opening with the 5 rectangles in `outline.json`.
7. Update from the schematic for L40's value. Run DRC: expect 0 unconnected and the 4 J2 items.

`scripts/` holds edit.py, d4.py, fin.py (build), neck.py, nk.c, z.py, ck.py, net.py, j1.py (checks).
