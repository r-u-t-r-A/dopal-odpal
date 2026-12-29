# Layout plan (2026-12-29)

Planning only; nothing is placed or routed in the project. Netlist exported from the live schematic on 2026-12-29: 146 parts. A second export during the work differed only in values and DNP flags (R3, R4, R35-R38), not in footprints or nets.

**Result:** 50.0 x 17.78 mm. All 146 parts fit. The only courtyard overlap is J2/J3, 0.07 mm, which comes from the XIAO geometry (section 2). Placement is checked; routability is not proven.

## 1. Area and length

Courtyard area from the footprints, in mm2. "Other side" is area a part blocks on the opposite side (through-holes, thermal vias).

| Block | Parts | Own side | Other side |
|---|---|---|---|
| A DC input + 5 V | 30 | 206.7 | 0 |
| B USB + 3V3 | 17 | 184.9 | 100.2 |
| C MCU core (with R18, R19, C27) | 39 | 130.1 | 49.0 |
| D XIAO header | 1 | 111.1 | 111.1 |
| E node link | 7 | 100.8 | 0 |
| F PA enable + thermal | 19 | 62.7 | 0 |
| G RF + PA | 27 | 111.2 | 41.3 |
| H test points | 6 | 24.0 | 0 |
| **Total** | **146** | **931.5** | **301.6** |

Occupancy at 50.0 mm (blocked area included, overhang excluded):

| Zone | Front | Back | Back with heatsink land |
|---|---|---|---|
| XIAO part (21 mm) | 311 / 373 = 83% | 310 / 373 = 83% | 83% |
| Tail (29 mm) | 379 / 516 = 73% | 187 / 516 = 36% | 366 / 516 = 71% |
| Whole board | 690 / 889 = 78% | 496 / 889 = 56% | 675 / 889 = 76% |

| Length | Both sides, with heatsink land | Status |
|---|---|---|
| 47.5 mm | - | One part (L2) did not fit in this arrangement |
| **48.0 mm, minimum found** | about 78% (estimate) | Every part fits, but U7 moves to the back and the heatsink land shrinks to 12.6 x 14 mm. Not checked with KiCad DRC |
| **50.0 mm, recommended** | 77% | Checked below |
| 52 mm | about 74% (estimate) | Fallback if routing or the schematic review needs room |

48.0 mm is the shortest this search found, not a proven limit.

## 2. Placement

**Coordinates (mm).** Origin = J3 pin-grid centre, +x towards USB, +y down (KiCad). Always viewed from the top, for both sides. Rotation is KiCad's, counter-clockwise. For back parts it is the value KiCad shows after a top/bottom flip.

**Board:** x -39.46 to +10.541, y -8.89 to +8.89. Corner radius 1.905 at USB, 1.0 at the far end. Header holes and the USB-end edge match a real XIAO. J2 sits so the edge falls at its footprint x = -6.05.

### Front (97 parts)

| ref: x, y, rot | | | |
|---|---|---|---|
| C1: -36.58, -2.31, 0 | C4: -27.45, -0.18, 0 | C5: -30.80, -2.60, 270 | C6: -33.30, -7.70, 180 |
| C7: -33.30, -5.65, 180 | C8: -33.30, -3.60, 180 | C9: -25.15, -3.30, 270 | C10: -22.70, -7.72, 0 |
| C11: -22.70, -5.75, 0 | C12: -22.70, -3.79, 0 | C22: -17.45, -3.43, 0 | C23: -18.05, -2.43, 0 |
| C26: -17.55, 4.82, 90 | C30: -24.53, 5.59, 270 | C31: -23.25, 5.02, 270 | C32: -22.23, 5.05, 270 |
| C33: -21.55, -1.43, 0 | C34: -20.00, -3.43, 180 | C35: -19.75, -0.23, 0 | C36: -21.01, 7.29, 0 |
| C37: -17.56, 7.29, 0 | C41: -4.56, 4.25, 270 | C42: -5.27, 4.25, 270 | C43: -2.86, 4.25, 270 |
| C44: -2.14, 4.25, 270 | C45: 0.94, -1.89, 270 | C46: -7.26, -3.24, 180 | C47: -7.25, -1.72, 180 |
| C48: -8.36, -1.39, 90 | C49: -7.26, -2.49, 180 | C50: -8.50, -3.08, 90 | C51: -7.25, 0.67, 180 |
| C52: -8.68, 0.67, 180 | C53: -7.25, 1.38, 180 | C54: -4.51, -4.29, 90 | C55: 0.14, -5.29, 270 |
| C56: -6.35, 4.40, 270 | C57: -9.36, 4.72, 90 | C58: -1.42, 4.25, 270 | C60: -7.46, -0.16, 180 |
| C70: -7.00, 2.68, 270 | C71: -9.90, 1.72, 90 | C72: -11.35, 2.20, 180 | C73: -19.75, 1.60, 180 |
| C74: -27.00, 1.60, 180 | C75: -30.20, 1.12, 90 | D3: 2.29, -0.19, 90 | D5: 0.59, 5.06, 180 |
| D6: -11.20, 7.14, 0 | D40: -5.94, -4.56, 90 | F1: -36.75, 5.05, 180 | FL1: -33.10, 1.60, 180 |
| J1: -30.10, 6.20, 0 | J2: 4.49, 0.00, 180 | J3: 0.00, 0.00, 0 | J4: -12.75, -5.60, 180 |
| J6: -37.85, 1.60, 180 | L1: -28.15, -6.45, 0 | L5: -19.63, -1.22, 180 | L40: -7.25, -1.00, 180 |
| L41: -3.58, 4.25, 270 | NTC1: -21.25, 5.05, 90 | Q1: -37.66, -7.29, 0 | R2: -38.49, -4.81, 90 |
| R4: -38.59, -2.86, 270 | R5: -35.59, -7.01, 90 | R8: -23.47, -2.29, 180 | R9: -24.99, -1.33, 0 |
| R10: 1.87, 1.53, 180 | R12: 2.27, -1.92, 180 | R13: 1.52, -3.12, 180 | R18: -32.34, -1.61, 270 |
| R29: -13.69, 7.24, 90 | R31: -23.24, 6.94, 270 | R32: -19.98, -2.42, 0 | R33: -24.94, -5.81, 90 |
| R34: -17.83, -0.22, 0 | R35: -16.08, 4.68, 0 | R36: -16.08, 5.68, 180 | R37: -16.08, 3.68, 180 |
| R38: -19.70, 3.56, 180 | R45: -9.40, -0.16, 180 | R70: -8.45, 2.20, 180 | R71: -15.40, 2.11, 270 |
| R72: -16.85, 1.60, 180 | R73: -18.30, 2.11, 270 | SW1: -12.60, 4.05, 180 | SW2: -13.60, -0.65, 180 |
| TP3: -33.86, -1.54, 0 | U1: -36.51, -4.54, 0 | U2: -28.00, -2.40, 90 | U4: -3.00, 0.00, 90 |
| U5: -2.20, -4.85, 0 | U6: -19.40, 5.20, 0 | U7: -18.86, -5.64, 180 | U8: -23.20, 1.60, 180 |
| Y1: -7.85, 4.75, 180 |  |  |  |

### Back (49 parts)

| ref: x, y, rot | | | |
|---|---|---|---|
| C2: -35.40, -2.28, 0 | C3: -35.10, -6.83, 0 | C13: -7.68, 4.34, 90 | C14: -12.08, 5.29, 270 |
| C15: -11.48, 2.06, 270 | C20: -8.95, 2.27, 270 | C21: -11.33, 7.99, 0 | C24: -7.50, 1.82, 180 |
| C25: -18.20, -6.58, 180 | C27: 1.50, 1.42, 0 | C38: -5.95, 4.02, 180 | C40: -4.05, 4.02, 0 |
| C59: -7.50, -0.73, 180 | C61: -7.50, -2.98, 180 | D1: -34.76, -4.54, 0 | D2: 0.39, 4.71, 180 |
| D4: 1.79, -1.69, 90 | D7: -13.21, -1.29, 0 | D8: -37.66, -7.29, 180 | J5: -12.75, -5.60, 0 |
| L2: -14.26, 1.98, 90 | R1: -38.79, -5.36, 270 | R3: -38.79, -3.41, 270 | R6: -32.03, -1.17, 0 |
| R7: -32.03, -2.17, 180 | R11: 1.77, -3.82, 180 | R14: -13.83, 7.03, 180 | R15: -15.49, 5.24, 90 |
| R16: 1.52, 3.03, 180 | R17: -23.13, -7.72, 0 | R19: 1.52, 0.43, 0 | R20: -3.94, -4.56, 90 |
| R21: -13.83, 8.08, 180 | R24: -5.93, 5.03, 0 | R25: -7.53, 0.28, 0 | R26: -8.99, -1.31, 270 |
| R27: -14.94, -1.31, 90 | R28: -11.49, -1.31, 90 | R40: -2.59, 4.49, 90 | R41: -7.53, -1.72, 0 |
| R42: -5.43, -5.02, 180 | R43: -2.28, -4.07, 180 | R44: -0.79, -4.56, 270 | TP1: -25.11, -6.39, 0 |
| TP2: -10.26, 4.81, 0 | TP4: -20.16, -6.59, 0 | TP5: -27.16, -6.39, 0 | TP6: -29.21, -6.39, 0 |
| U3: -13.91, 5.14, 270 |  |  |  |

### Check results
Checked by script, then by building a scratch board with KiCad 10.0.9 and running its DRC.

| Check | Result |
|---|---|
| Courtyard overlap, front | J2/J3 only: 0.07 mm deep, at both header rows |
| Courtyard overlap, back | J2/J3 only, same |
| Copper clearance between different parts | No violation at 0.2 mm |
| Through-hole pads to other parts' pads, both sides | At least 0.94 mm |
| Parts past the board edge | None except J2 (intended) |
| Pad to board edge | 0.30 mm at J2's shield slots, 0.35 mm or more elsewhere |

- J2/J3: both positions are fixed. Real copper there is 0.94 mm apart. Trim J2's courtyard from y = +/-6.17 to +/-6.10 in the library.
- With KiCad's default rules the scratch board also reports 26 clearance, 8 hole-clearance, 16 edge and 41 drill errors. The clearance and hole ones are inside single footprints (0.15 mm at U2, D3, D7; 0.18 mm hole to pad at J2). The rules in section 4 are set for them.

## 3. Placement reasoning

**Order from USB to the far end:** USB, ESP32, link connectors and buttons, PA, RF output. The buck-boost sits above the PA and the DC input in the far corner.

**RF**
- U4 is turned as on Seeed's board, so pin 48 faces the tail and the crystal pins face the lower header row.
- U4 pin 48 to U8 pin 3: 15.4 mm with the pad network in it. One 45 degree jog, y 2.2 to 1.6. Loss here is before the PA and is made up by drive.
- U8 pin 13 to J6: 11.3 mm, dead straight at y = 1.6, no vias. C75 is 5 mm from U8's package edge, as on Skyworks' board.
- No other parts stand in the RF strip. Crystal to PA input: 14 mm.

**Crystal:** 3.6 mm (XTAL_N) and 5.3 mm (XTAL_P) from its pins, L41 at the chip. That meets Espressif's 2.4 mm minimum gap. L1 is 22 mm away and L2 7.7 mm, on the other side of the board.

**Buck-boost** (pad centre to pad centre)
- C5 to VIN 1.4 mm; C9 to VOUT 2.0 mm; L1 to its pins 3.4 mm; R9 to FB 1.2 mm; C4 to VAUX 1.1 mm.
- Bulk caps stand either side: C6-C8 input, C10-C12 output, right above U8's supply pins.
- SW copper stays between U2 and L1 on the front only.

**3V3 buck:** on the back just past the XIAO outline. C14 1.3 mm from VIN, L2 1.5 mm from SW.

**Thermal sensors:** NTC1 3.5 mm and U6 4.7 mm from U8's centre, with their GND pads on the PA's copper. They read below the case temperature; measure the offset.

**Heatsink land (back):** x -31.0 to -16.4, y -5.3 to +8.7 = **14.6 x 14.0 mm**, bare GND copper, no parts. U8 is 0.5 mm off its centre in x and 0.1 mm in y. Fits a 14 x 14 mm heatsink. TP1 and TP4-TP6 sit just above it: use a non-conductive edge or cut the heatsink to size.

**PA heat (estimate, not simulated).** Heat is about 4.7 W (5 V x 1.2 A less 1.3 W of RF). The PA case limit is 85 C, so at 25 C air the whole path may be at most 12.8 K/W.

| Part of the path | K/W |
|---|---|
| 25 vias, 0.25 mm, 20 um plating, resin filled | 8.5 |
| Same vias, copper filled | 2.5 |
| 0.1 mm thermal adhesive, 3 W/mK, over 5 x 5 mm | 1.3 |
| 0.5 mm pad, same material | 6.7 |

- Resin-filled vias leave about 3 K/W for the heatsink: not realistic at 1 W continuous.
- Copper-filled vias plus thin adhesive leave about 9 K/W: hard for a 14 mm heatsink even with a fan. Heat also spreads through the board, which this ignores.
- **Expect the thermal cutoff, not the RF, to set the continuous power.**

**Access**

| Item | Where |
|---|---|
| USB (J2) | Right end, front |
| DC wires (J1) | Lower edge near the far end, front. Plus is the pad nearer the far end (x = -32.35) |
| J4 / J5 | Upper edge, front and back, cables leave sideways |
| J6 | Far end, front; pigtail leaves over the end |
| SW1 reset, SW2 boot | Front, just past the XIAO outline |

There is no hole for a pigtail tie. Glue the cable at the far edge.

**Underside over a carrier**
- XIAO part, x > -10.4: small parts only (0402, 0603, SOD-323F, SMF, SOT-class). Limit 1.5 mm. That leaves about 1 mm if the header plastic holds the board 2.5 mm up. Keep any later parts there within it.
- J5 reaches 1.1 mm into this zone, at the upper edge beside the end of the header row. It is about 3 mm tall.
- Tail: D1 about 2.3 mm, J5 about 3 mm, plus the heatsink. **The tail therefore needs either a carrier that ends at the XIAO outline or female sockets.** With 8.5 mm sockets the gap is about 11 mm, enough for a heatsink up to about 8 mm.
- On the Grove Shield, connectors start 2.62 mm past the XIAO end and may hit the tail. Their height is unknown.

## 4. Stackup and rules

| Layer | Thickness | Use |
|---|---|---|
| F.Cu | 0.035 mm | Parts, RF, switch nodes, +5V_PA and VIN_PROT pours, GND fill |
| Prepreg | 0.0993 mm | |
| In1 | 0.0178 mm | Solid GND. No traces, no splits |
| Core | 0.885 mm | |
| In2 | 0.0178 mm | Power areas and slow signals. GND under U4, Y1 and the RF line |
| Prepreg | 0.0993 mm | |
| B.Cu | 0.035 mm | Parts, heatsink land, second path for VBAT, VIN_PROT and +5V_PA, GND fill |

Same build as Seeed's board, 1.2 mm in total.

**50 ohm line: 0.155 mm**, ground on the same layer 0.2 mm or more away, over In1.
- Method 1, Hammerstad-Jensen formula without solder mask: 50 ohm at 0.162 mm (er 4.5) or 0.175 mm (er 4.1).
- Method 2, own 2D field solution with 15 um mask and side ground at 0.2 mm, cells 5 um: 0.15 mm gives 48.2 ohm (er 4.5) and 50.0 ohm (er 4.1); 0.16 mm gives 46.7 and 48.4.
- 0.155 mm is expected to land at about 47-52 ohm. Seeed uses 0.1565 mm. Order controlled impedance and use the fab's own width.

**USB pair:** 0.14 mm traces, 0.15 mm gap: 88-91 ohm differential by method 2. J2 - D3 - R12/R13 - U4, matched within 0.5 mm, In1 unbroken below.

**Net classes.** Minimum is IPC-2221 for outer 35 um copper at a 10 C rise.

| Class | Nets | Design current | Minimum | Use |
|---|---|---|---|---|
| VBAT | VBAT_IN, VBAT_F, VBAT_P | 2.5 A (eFuse limit) | 1.06 mm | Pour, 2 mm or more |
| VIN | VIN_PROT | 2.5 A | 1.06 mm | Pour, 2 mm or more |
| 5V_PA | +5V_PA | 2 A (load 1.64 A) | 0.78 mm | Pour, 2 mm or more |
| SW | L1_SW, L2_SW | 3 A peak | 1.37 mm | Pour, short, front only |
| SW3 | SW_3V3 | 1 A | 0.30 mm | 0.8 mm |
| 5V_SYS | +5V_SYS, VBUS | 1 A | 0.30 mm | 0.6 mm |
| 3V3 | +3V3 | 0.5 A | 0.12 mm | 0.8 mm trunk, 0.5 mm to pins 1, 3, 40, 41, 0.25 mm elsewhere (Espressif) |
| RF50 | RF_C5 to RF_ANT | - | - | 0.155 mm, clearance 0.2 mm |
| USB90 | USB_DP, USB_DM, both sides of R12/R13 | - | - | 0.14 / 0.15 mm |
| Default | the rest | below 0.1 A | - | 0.15 mm, 0.1 mm at U4 |

In2 is half as thick: 2 A needs 4.0 mm there at 10 C. Use In2 only in parallel with an outer pour.

**Rules**

| Rule | Value |
|---|---|
| Clearance | 0.10 mm minimum, 0.15 default, 0.2 on VBAT and VIN |
| Copper to edge | 0.30 mm |
| Hole to copper | 0.18 mm |
| Signal via | 0.45 / 0.2 mm |
| Power via | 0.5 / 0.25 mm, one per 0.5 A, at least 4 per layer change |
| Minimum drill | 0.2 mm |

**Vias**
- U8: 25 x 0.25 mm on the 0.508 mm grid, as in the footprint. Filled and capped, copper fill preferred. Add GND vias around it.
- U4: 16 x 0.2 mm, as in the footprint (Espressif asks for at least 9).
- RF line: GND vias both sides every 1.5 mm or less.

## 5. Routing order

1. Outline, header, J2, stackup, rules, keepouts. J6: no copper on any layer under the connector.
2. RF line, U8 grounds and vias, U8 supply caps (C30-C33).
3. Buck-boost: U2, C5, C9, L1, then bulk caps and FB.
4. DC input and VIN_PROT. VBAT_F must cross the RF output: use B.Cu under FL1, between J6 and the heatsink land, with In1 solid above it and clear of FL1's two GND vias.
5. Crystal, then the RF supply filter (L40, C47-C50) and the other U4 capacitors.
6. +5V_PA to U8, U7 and D5. Then the 3V3 buck and the 3V3 star.
7. Flash, USB.
8. Header pins, link, ADC and enable lines.
9. GND fill, stitching, DRC.

**Critical nets:** RF_C5 to RF_ANT, XTAL_N/P, L1_SW, L2_SW, FB_5V, ILM (under 50 pF), VDDA_RF, USB pair, PA_EN, VREF_PA. NTC_ADC (about 25 mm) and DET_ADC (about 20 mm) are long: run them on In2, away from L1. C24 is 7 mm from its U4 pin; move it closer if routing allows.

## 6. Risks

| Risk | Handling |
|---|---|
| Continuous 1 W may overheat the PA | Copper-filled vias, thin adhesive, fan; measure on the first board |
| XIAO part is 83% full, so GPIO fan-out is tight | Route U4 early; go to 52 mm if it fails |
| Heatsink, J5 and D1 can hit a carrier | Decide the mounting before layout |
| Supply noise from U2 beside the PA | SW copper on the front only, In1 solid, output caps between U2 and U8 |
| PA output picked up by DET, FB or UART | Keep them off the front layer near U8's output and J6 |
| J1 is soldered by hand next to F1, FL1 and J6 | Solder wires before the heatsink and pigtail; keep heat short |

## 7. Not verified
- Routability: no trace was drawn.
- Part heights of D1, J5, D2 and the SOD-323F parts, and the header standoff, are typical values, not from their drawings.
- SW1/SW2 pads against C&K's drawing, and J2 against a manufacturer drawing (none found).
- Thermal and impedance numbers are calculations. No fab was asked about this stackup or copper-filled vias.

## 8. Corrections for JLCPCB (2026-12-29, overrides the sections above)
- Fab: JLCPCB. Their page lists prepreg 3313 as 0.0994 mm, Dk 4.1, core Dk 4.6, impedance tolerance +/-10%. RF width stays 0.155 mm (about 49 ohm). Their page names stackups only for 1.6 mm (JLC04161H-3313); confirm a 1.2 mm version with 3313 prepreg in the order form.
- Their copper via fill is a paste of 8 W/mK, not solid copper. The 2.5 K/W copper-filled figure in section 3 is wrong for this fab: about 8.1 K/W, against 8.5 with resin. Copper paste is not worth extra money. Resin-filled and capped is enough.
- PA cooling now uses 0.30 mm vias under U8 plus a ring of GND vias around it. Own layer model, not measured: about 7.3 K/W from the PA to the heatsink, including 0.1 mm adhesive over the whole land. That leaves about 5.5 K/W for the heatsink at 4.7 W and 25 C air.
- Conclusion: 1 W continuous is not realistic with a 14 mm heatsink. It needs a larger heatsink with a 14 mm foot, strong airflow, or lower power / short bursts.
- Limits: hole to copper 0.20 mm, trace/space 0.09 mm, drill 0.15 mm, copper to routed edge 0.2 mm.
- Silkscreen (user, 2026-12-29): no reference designators or values on either side. Keep pin 1 dots, diode polarity and J1 plus/minus. References stay on the Fab layers.
- Silkscreen text (user, 2026-12-29): a reader must be able to work out the whole pinout from the board alone. Place after routing, never over pads, exposed copper or under parts. Aim for 1.0 mm high / 0.15 mm stroke; 0.8 mm is the floor. Check JLCPCB's silkscreen limit first.
  Must have:
  - Board name and revision: DOPAL-ODPAL r0.1. RST at SW1, BOOT at SW2.
  - Header, front: GPIO numbers. USB-left row (pins 1-7): 1, 0, 25, 7, 23, 24, 11. Other row (pins 8-14): 12, 8, 9, 10, 3V3, GND, 5V. Back: XIAO names D0-D6 and D7-D10, 3V3, GND, 5V. Mark on each side which numbering is used (IO / D).
  - VBAT IO6 (x4.917). PA EN IO26, with "TOGGLE" (a steady level leaves the PA off).
  - J1: + and -, 7-12.6V. J4/J5: IO3, IO4, GND.
  If room allows: PA DET IO2, TEMP IO5, LED IO27, "ANT FIRST" at J6.
  Verify every label against the netlist by script or pad-by-pad, including the mirrored back side.
- Length is now 52.0 mm: plan x -41.46 to +10.541. Tail parts, zones and copper move by -2.0 mm in x.
- 2026-12-29: vias under U8 are not filled (user decision, hand soldering). Overrides every instruction to order filled vias.
