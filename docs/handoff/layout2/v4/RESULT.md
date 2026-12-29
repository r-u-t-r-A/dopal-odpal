# Layout 2, version 4: no plated hole below 0.30 mm (2026-12-29)

Built from `v3/final.kicad_pcb`. The real project was not changed. Coordinates are plan (board = plan + (160, 100)).

## Checks
| Check | Result |
|---|---|
| Smallest plated hole (`scripts/hole.py` on the delivered file) | 0.30 mm |
| Via pads, all with 0.30 mm holes | 48 x 0.60, 373 x 0.50, 6 x 0.45 mm. None at 0.40 |
| Unconnected / DRC errors | 0 / 4, all inside J2 |
| Pad nets against the schematic | 439 pads, 0 differences |
| Hole to other-net copper, hole to hole | at least 0.20 mm by DRC. 23 vias have a neighbour closer than 0.25 mm |
| Schematic parity | 19 field-text notes, the same number as v3 |

The six 0.45 mm vias: GND (-20.62, -2.36), (-22.81, -0.50), (-22.92, -1.89), (-16.76, 5.10); +3V3 (-20.82, -1.42), (-20.76, -0.90).
Five stand among the RF filter parts left of U4, up to 5 mm outside its body. The sixth is just below U4, beside the crystal trace.

## To apply besides the board
- U4 footprint: 16 exposed-pad vias from 0.40/0.20 to 0.45/0.30. The edited library file is in this folder; only size and drill changed.
- `final.kicad_dru`: minimum hole 0.30, minimum via pad 0.45 everywhere.
- `final.kicad_pro`: minimum hole 0.30, ring 0.075, via pad 0.45, net class vias 0.50/0.30, hole-to-hole now an error.

## Parts moved
- R7 (back): 0.15 mm up. R18 (front): 0.05 mm left and 0.05 mm up. Both make room for the EN_5V via.

## Routing changed
- New routes: GPIO0, 1, 7, 8, 9, 10, 11, 12, 23, 24, 25, U0TXD, EN, LINK_CMD, LINK_RSP (both sides), NTC_ADC, DET_ADC, PA_RES, and VBAT_ADC on the back.
- GPIO9 now runs under L2 instead of GPIO10. GPIO9 and GPIO10 have 4 vias each (2 before).
- DET_ADC crosses below RF_M1 and PA_RES below RF_M2, both on In2 with solid In1 between. DET_ADC also crosses below XTAL_P_Y on In2.
- Most other vias moved by less than 0.2 mm. 427 vias (430 before); GND 285 (291 before).
- RF line, crystal, USB pair and flash traces have the same lengths and layers as in v3.

## Narrowest copper, mm (filled copper, 0.02 mm grid)
| Path | v3 | v4 |
|---|---|---|
| +5V_PA In2 trunk | 1.05 | 1.08 |
| +5V_PA In2 from the top vias | 0.72 | 0.80 |
| +5V_PA front, U2 output | 0.72 | 0.71 |
| VBAT_F In2, to the right / left Q1 vias | 0.89 / 0.86 | 0.87 / 0.87 |
| VBAT_F back | 1.25 | 1.22 |
| VIN_PROT at U1 / to U2 | 0.25 / 0.70 | 0.25 / 0.70 |
| +3V3 In2, L2 to U4 pins 44-46 / pins 1, 3 | 1.09 / 0.78 | 1.32 / 0.78 |
| VBAT_IN, VBAT_P, +5V_SYS, VBUS | 1.42, 0.26, 0.51, 0.54 | same |

## Weaker than v3
- C46.2 and C47.2 share one close GND via (0.27 mm from both pads) instead of two. A second one is at (-20.80, -3.50), above C46.2.
- C49.2 to its GND via: 0.41 mm (0.21 before).
- C59.2 and C24.2 lost their own GND via and rely on the GND pour and tracks.
- FL1.1: the GND row above it has 2 vias instead of 3. Gaps to FL1.1: PA_EN 0.895, VBAT_ADC 0.725 mm.
- Hole edge closer than 0.10 mm to a solder pad (v3 had 16 places): C5.2 0.04 and 0.07, C36.2 0.06, C48.1 and L40.1 0.08, Q1.4 0.09 mm.
- In2 under the middle of U4 is now a small GND island inside the +3V3 pour.

## Silkscreen
No text or line crosses a pad opening. Many texts already sat on tented vias. Texts that now have a via hole in them and had none:
back "D5=IO24" and "D7=IO12", front "DOPAL-ODPAL" and "IO" (at (-10.0, -7.6)).

## Not verified
- JLCPCB's price and its limit for a 0.075 mm ring were not checked.
- No RF, thermal or noise simulation. Nothing tested on hardware.
