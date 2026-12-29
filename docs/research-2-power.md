# Research 2: power section

Agent report, condensed 2026-12-29. Not built, not simulated in SPICE. [U] = unverified. Stock and pricing not checked.
Page refs: TPS63070 = SLVSC58B; eFuse = SLVSFC9C.

## Decisions
- Input 2S-3S LiPo, or 7-12.6 V DC. 4S NOT supported (16.8 V > 16 V recommended max); board designed to stay off if 4S is connected.
- PA runs only from the DC input, never USB, enforced by wiring.
- PA enable gated by 5 V power-good through an AND gate (a pull-up to 3V3 would read "good" with U2 unpowered on USB).
- Chain: DC -> F1 -> Q1 -> D1 TVS -> eFuse U1 -> TPS63070 U2 -> +5V_PA -> eFuse U4 -> +5V_SYS (XIAO 5V pin). USB -> eFuse U3 -> +5V_SYS. +5V_SYS -> buck U5 -> +3V3.
- Biggest risk is PA heat: ~5-6 W DC in, ~4-5 W stays on the board at 1 W out. Heatsink or duty limit.

## TPS63070RNMR/RNMT pins
1 PS/SYNC=GND (forced PWM); 2 PG=PG_5V (100k to +5V_PA); 3 VAUX=100nF only; 4 GND; 5 FB; 6 FB2=GND; 7,8 VOUT=+5V_PA; 9 L2; 10 PGND; 11 L1; 12,13 VIN=VIN_PROT; 14 EN=EN_5V; 15 VSEL=GND.
VIN/EN abs max 20 V; L2/PG/VOUT/FB abs max 12 V. EN 0.8 V rising / 0.7 V falling.

## Values
- FB: 274k / 52.3k 1% = 4.991 V (0.8 V ref). Worst case ~4.83-5.15 V, check against PA limits.
- L1: Coilcraft XFL4020-152MEC 1.5 uH (4x4x2.1).
- CIN: 10u 25V 0603 TMK107BBJ106MA-T at pins + 3x 10u 25V 0805 GRM21BC71E106ME11L.
- COUT: 10u 0603 at pins + 3x 22u 16V 0805 GRM21BC81C226ME44L + 2x 22u at PA. Total < 470 uF. DC-bias curves for exact parts [U].
- VAUX 100n 25V 0402 TMK105B7104MV-FR.

## Current and losses at 5 V
Design to 2 A. Load: PA 1.2 + ESP 0.44 = 1.64 A. PA must be off during start-up (0.7-0.8 A available before PG).
| VIN | IOUT | Loss |
|---|---|---|
| 7.4 | 1 A | 0.26 W |
| 12 | 1 A | 0.41 W |
| 7.4 | 1.65 A | 0.53 W |
| 12 | 1.65 A | 0.74 W |

## Other parts
| Ref | Part | Pinout |
|---|---|---|
| F1 | Bourns SF-1206F400-2 | 4 A 32 V, 50 A interrupt (a LiPo short can exceed this) |
| Q1 | DMP3028LFDE-7 PFET | D 1,2,5,6+large pad; G 3; S 4+small pad |
| D1 | SMAJ17A unidirectional | cathode to VBAT_P |
| U1,U3,U4 | TPS259474ARPWR | 1 EN/UVLO 2 OVLO 3 PG 4 PGTH 5 IN 6 OUT 7 DVDT 8 GND 9 ILM 10 ITIMER |
| U5 | TPS62A02ADRLR | 1 GND 2 SW 3 VIN 4 EN 5 FB 6 PG |
| L2 | XFL3012-102MEC [U suffix] | 1 uH |
| U6 | SN74LVC1G08DCKR | 1 A 2 B 3 GND 4 Y 5 VCC |
| D2 | SMF6.0A [U] | USB VBUS TVS |

eFuse resistors (top/mid/bottom; UVLO tap to EN+PGTH, OVLO tap to pin 2):
- U1: 470k/57.6k/47k, on 6.59 V, off 5.99 V, OV 14.7 V typ, RILM 1.33k = 2.5 A
- U3,U4: 470k/57.6k/130k, on 4.21, off 3.82, OV 6.07 V typ, RILM 3.32k = 1.0 A
- All: CdVdt 2.2n 50V, CITIMER 2.2n. ILM node < 50 pF.
U1's 6.0 V cutoff does NOT protect a 3S pack from over-discharge.
3V3: FB 100k/22.1k = 3.315 V; CIN 4.7-10u; COUT 22u 10V. Low-noise alternative TPS62913.

## Net list
| Net | Connections |
|---|---|
| VBAT_IN | DC+, F1.1 |
| VBAT_F | F1.2, Q1 drain |
| Q1_G | Q1 gate, 100k to GND |
| VBAT_P | Q1 source, D1 cathode, 1u 50V, U1.5, U1 divider top |
| U1_UV | U1.1, U1.4, 470k/57.6k junction |
| U1_OV | U1.2, 57.6k/47k junction |
| VIN_PROT | U1.6, U2.12, U2.13, input caps, 59k to EN_5V |
| EN_5V | U2.14, U1.3, 59k, 10k to GND |
| L1_SW / L2_SW | U2.11 - L1 - U2.9 |
| VAUX | U2.3, 100n |
| FB_5V | U2.5, 274k to +5V_PA, 52.3k to GND |
| +5V_PA | U2.7, U2.8, caps, PA VCC, U4.5, U4 divider top, 100k to PG_5V |
| PG_5V | U2.2, U6.1 |
| PA_EN_MCU | GPIO, U6.2, 100k to GND |
| PA_EN | U6.4, PA enable |
| VBUS | USB VBUS, D2, 1u 50V, U3.5, U3 divider top |
| CC1, CC2 | 5.1k each to GND |
| +5V_SYS | U3.6, U4.6, XIAO 5V pin, 22u, U5.3, U5.4 |
| SW_3V3 | U5.2, L2.1 |
| FB_3V3 | U5.5, 100k to +3V3, 22.1k to GND |
| +3V3 | L2.2, 22u, ESP32, XIAO 3V3, U6.5 + 100n |
| GND | U2.1/4/6/10/15, U1/U3/U4.8, U5.1, U6.3, D1/D2 anodes |
| Per eFuse | 7: 2.2n, 9: RILM, 10: 2.2n, all to GND. U3/U4 repeat UV/OV taps |
| NC | U3.3, U4.3, U5.6 |

XIAO 5V pin: as output <= ~1 A (0.5 A total on default USB). As input it runs the ESP32 but not the PA; > 5.5 V would damage U5 (6.5 V abs max).

## Land patterns (package centre, +y up, mm)
TPS63070 RNM0015A: 1-4 at x=-1.15, y=.75/.25/-.25/-.75, .6x.25; 15,14 at x=-.725/-.225, y=1.4, .25x.6; 5,6 same x, y=-1.4; 11,9 at x=.775, y=+/-.5, 1.35x.25; 10 at (.6,0) 1.7x.25; 13+12 and 7+8 at (.525, +/-1.4) .75x.6 U-shape: .25 legs at x=.275/.775 on the outer side, .25 bar on the inner side. Pads 7-13 are SOLDER-MASK DEFINED (sizes are mask openings, copper >= .05 larger all round). 9-11 paste 85%.
TPS259474 RPW0010A: 5,6 at x=-/+.25, .3x2.4; 2,3 and 9,8 at x=-/+.9, y=+.225/-.225, .6x.25; corners 1,4,7,10 .6x.3 at (+/-.9,+/-.7) plus .25 leg at x=+/-.725 to y=+/-1.2.
TPS62A02A DRL0006A: six .67x.3, .5 pitch, 1.48 between columns.
KiCad stock libraries have no RNM or RPW footprint (filename search). The user's easyeda2kicad library has a TPS63070RNMR footprint; the agent's read was blocked, so it is UNCHECKED.

## Layout
0603 caps directly at VIN-PGND and VOUT-PGND, then inductor, then bulk. Short wide L1/L2. Quiet FB ground joined near the IC. Solid GND on layer 2. D1 and 1u at U1. Inductors far from RF, crystal and antenna. Feed PA from output caps, not through U4.

## Open
Area is tight with three eFuses. Bench-check: 3S hot-plug at VBAT_P/VIN_PROT, +5V_PA droop on PA switching, USB/battery handover, board temperature.
