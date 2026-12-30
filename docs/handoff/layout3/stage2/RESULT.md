# Stage 2 result: 56.0 x 17.78 mm (2026-12-30)

`final.kicad_pcb` is complete: 144 parts, 0 unconnected, netlist, values and footprints identical to the exported schematic.
DRC: only the 4 known J2 items (its own GND pads 0.183 mm from its own locating holes). Library and silkscreen warnings are not counted.
Coordinates are plan mm: board = plan + (160, 100), +x to USB, y down.

## Numbers against v4
| | v4 (64 mm) | 56 mm |
|---|---|---|
| Trace pieces / length | 832 / 821 mm | 545 / 689 mm |
| Pad ends exactly at the centre | 83 | 260 |
| Ends off centre / wrong entry side | 355 / 15 | 0 / 0 |
| Odd angles / right or acute bends | 112 / 13 | 0 / 0 |
| Pieces under 0.2 mm / jogs | 103 / 23 | 1 / 0 |
| Collinear splits / width changes / open ends | 0 / 25 / 38 | 0 / 0 / 0 |
| Vias (GND) | 427 (285) | 198 (96) |
| Via sizes | | 174 x 0.50/0.30, 24 x 0.45/0.30 (U4 and flash area) |

`quality.py BOARD --list` gives the first block. Rule for pads covered by a pour of their own net: the pour is the connection, so no entry side is judged.
The one short piece: LINK_RSP at U4.13, 0.15 mm, in the turn from the pin to its via.

## Copper necks, mm (same tool on both boards)
| Path | v4 | 56 mm |
|---|---|---|
| VBAT_IN | 1.42 | 1.42 |
| VBAT_F, F1 to Q1 | In2 0.87 | **In2 0.62 and front 0.38 in parallel** |
| VBAT_P at U1 | 0.26 | 0.26 |
| VIN_PROT at U1 / to U2 / to C6 | 0.25 / 0.70 / 1.46 | 0.26 / 0.78 / 1.46 |
| +5V_PA U2 output | 0.71 | 0.74 |
| +5V_PA In2 trunk / to D5 | 1.08 / 1.02 | 1.10 / **0.90** |
| +5V_PA to U8.18-20 / U8.8-9 / U7 | 0.58 / 0.61 / 0.46 | 0.72 / 0.62 / 0.54 |
| +5V_SYS to D5 / C14 / D4 | 0.51 / 0.77 / 0.78 | 0.54 / **0.54** / **0.74** |
| VBUS at J2 / between rows / to D4 | 0.58 / 0.66 / 0.54 | **0.54** / 0.82 / **0.50** |
| +3V3 In2, L2 to U4 left / bottom | 1.32 / 0.78 | **0.91** / 0.91 |

Bold = narrower than v4. VBAT_F is the one that carries full battery current; the two layers together are 1.0 mm.

## via_check.py
1 via flagged: (-16.33, 4.15), second GND via of C15, kept because C15 is an output capacitor on the back.
Lines reported as MISSING:
- Y1.4, C57.2: a via would sit between crystal and U4, which the plan forbids. Front pour only.
- U2.4, U2.6: a via under U2 would cut the +5V_PA In2 trunk. Front copper to the vias at C4 and C9.
- U1.8, U6.2: no room for a via within 0.8 mm; front pour.
- C58.2 (EN filter, back): its piece of back pour has one via, a few mm away.
- RF line, x -17.7 to -16.2: +3V3 copper and the UART pair block a via within 1.5 mm. In1 below is solid.
- Two GND scraps (1.7 and 0.2 mm2) stay; each is grounded by a via that has a job.
- 30 mm2 of front and 49 mm2 of back pour are beyond 3.0 mm from a via, in small patches where a via is forbidden or gains under 2.1 mm2.

## Clearances
Heatsink land 14.4 x 12.25 mm. J5 body 1.5 mm away; D1 0.60; R34 0.60; L2, C15 and test points over 2 mm. No live back copper within 0.6 mm.
SW1 and SW2 are aligned. RF line 0.155 mm; In1 has no traces, cutouts only at J6.1, FL1.3, FL1.1. The 50 ohm figure comes from the earlier calculation, it was not simulated again.

## Placement changes against stage 1 (beyond the added 2 mm)
- Moved to a new place: C58 to the back beside U4.7 (-6.68, 4.0); R43 to (-8.4, -5.1), upright; R6 and R7 to x -38.5.
- Turned 180 degrees: R9, R41. Turned: R42.
- L2, U3, C14, C15, R14, R15 down 0.48. C54, C55, R44 up about 0.3. R19, R21, R29, C25 up 0.4 to 0.5. D1 right 0.35.
- About 35 small parts by 0.01 to 0.3 mm to line pads up with their traces. Full list: `python3 p56b.py` in `scripts/`.

## Weak spots
- DET_ADC runs diagonally through the In2 GND area, x -24.5 to -13.9. In1 is unaffected.
- LINK_CMD and LINK_RSP pass under L2 between its pads, on the back. Slow UART, but close to the switch node.
- +5V_SYS narrows to 0.54 mm between the DET_ADC and GPIO12 vias.

## Room for silkscreen (no text placed)
- Back, header names, 1.0 mm high, 2.2 mm wide: y -6.1 at J3.1, 2, 6; y 6.1 at J3.8 to 14. J3.3, 4, 5: 0.8 mm high, 1.7 mm wide at y -6.2. J3.7: only rotated, at (-7.42, -5.5). Some names cross tented vias (J3.4, 5, 7, 9, 10, 11, 12); clear of all holes needs smaller or shifted text.
- Front: room at J3.1, 3, 4, 11, 12, 14; J3.10 rotated. None at J3.2, 5 to 9, 13.
- Legend, back: 7 x 2.5 mm at x -43.8 to -36.8, y 4.2 to 6.7. Second choice 6 x 2.2 mm at x 2.0 to 8.0, y -6.8 to -4.6, which competes with the header names.
