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
| **48.0 mm, minimum found** | about 79% (estimate) | Every part fits, but U7 moves to the back and the heatsink land shrinks to 12.6 x 14 mm. Not checked with KiCad DRC |
| **50.0 mm, recommended** | 77% | Checked below |
| 52 mm | about 74% (estimate) | Fallback if routing or the schematic review needs room |

48.0 mm is the shortest this search found, not a proven limit.

## 2. Placement

**Coordinates (mm).** Origin = J3 pin-grid centre, +x towards USB, +y down (KiCad). Always viewed from the top, for both sides. Rotation is KiCad's, counter-clockwise. For back parts it is the value KiCad shows after a top/bottom flip.

**Board:** x -39.46 to +10.541, y -8.89 to +8.89. Corner radius 1.905 at USB, 1.0 at the far end. Header holes and the USB-end edge match a real XIAO. J2 sits so the edge falls at its footprint x = -6.05.

### Front (97 parts)

