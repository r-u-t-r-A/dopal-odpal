# Circuit spec, rev 0.1 (contract for library, schematic and review work)

Status: DRAFT, needs datasheet verification. Research files 1-4 hold the sources.
Items marked (CHK) are Claude's design choices or recollection and must be checked against the datasheet before use.

## Changes from the research reports
- Transmit only: no LNA, no T/R switches.
- UART node link, no CAN.
- eFuses U3/U4 (5 V ORing) replaced by two Schottky diodes. XIAO 5V pin is then ~4.6 V. Saves ~18 parts.
- AND gate removed. PA enable is a wired-AND on the enable of the VREF LDO, and that LDO is powered from +5V_PA, so USB alone can never bias the PA.
- PA enable is a HEARTBEAT: GPIO26 must keep toggling. Stuck high or low turns the PA off.

## Block A: DC input and 5 V
| Ref | Part | Connections |
|---|---|---|
| J1 | 2 wire pads, DC in | 1 VBAT_IN, 2 GND |
| F1 | SF-1206F400-2 | VBAT_IN - VBAT_F |
| Q1 | DMP3028LFDE-7 | D VBAT_F, G Q1_G, S VBAT_P |
| R1 | 100k | Q1_G - GND |
| D8 | 15 V zener SOD-323 (BZT52C15S) | K VBAT_P, A Q1_G |
| D1 | SMAJ17A | K VBAT_P, A GND |
| C1 | 1u 50V | VBAT_P - GND |
| U1 | TPS259474ARPWR | 1+4 U1_UV, 2 U1_OV, 3 EN_5V, 5 VBAT_P, 6 VIN_PROT, 7 DVDT, 8 GND, 9 ILM, 10 ITIMER |
| R2/R3/R4 | 470k / 57.6k / 47k 1% (OVLO trips ~14.7 V, releases ~13.3 V, on ~6.6 V) | VBAT_P - U1_UV - U1_OV - GND |
| R5 | 1.33k 1% | ILM - GND |
| C2, C3 | 2.2n 50V | DVDT - GND, ITIMER - GND |
| U2 | TPS63070RNMR | 1 GND, 2 PA_EN (PG, open drain), 3 VAUX, 4 GND, 5 FB_5V, 6 GND, 7+8 +5V_PA, 9 L2_SW, 10 GND, 11 L1_SW, 12+13 VIN_PROT, 14 EN_5V, 15 GND |
| R6, R7 | 59k, 10k | VIN_PROT - EN_5V, EN_5V - GND |
| R8, R9 | 274k, 52.3k 1% | +5V_PA - FB_5V, FB_5V - GND |
| C4 | 100n 25V 0402 | VAUX - GND |
| L1 | XFL4020-152MEC | L1_SW - L2_SW |
| C5 | 10u 25V 0603 | VIN_PROT - GND |
| C6-C8 | 10u 25V 0805 | VIN_PROT - GND |
| C9 | 10u 25V 0603 | +5V_PA - GND |
| C10-C12 | 22u 16V 0805 | +5V_PA - GND |
| R17 | 2.2k | +5V_PA - GND (bleed) |

Battery sensing: R18 470k 1% VIN_PROT - VBAT_ADC, R19 120k 1% VBAT_ADC - GND, C27 100n VBAT_ADC - GND (place at U4). Ratio 4.917: 12.6 V reads 2.56 V, 6.0 V reads 1.22 V, 13.96 V reads 2.84 V. Taken after eFuse U1 so an off board does not feed the ESP32 pin. Reads ~0 V on USB alone.

## Block B: USB, 5V_SYS and 3V3
| Ref | Part | Connections |
|---|---|---|
| J2 | USB-C 16-pin (Seeed: ST-USB-3316T) | VBUS, GND/shield, CC1, CC2, USB_DP_C, USB_DM_C; SBU NC |
| R10, R11 | 5.1k | CC1 - GND, CC2 - GND |
| R12, R13 | 22R | USB_DP_C - USB_DP, USB_DM_C - USB_DM |
| D2 | SMF6.0AT1G (1 K, 2 A) | K VBUS, A GND |
| D3 | TPD2E2U06DRLR (SOT-553) | 3 USB_DP_C, 5 USB_DM_C, 4 GND, 1+2 NC |
| C13 | 1u 25V | VBUS - GND |
| D4, D5 | Schottky 20V 2A low VF, SOD-323F class PMEG2020EJ,115 (1 K, 2 A) | D4: A VBUS, K +5V_SYS. D5: A +5V_PA, K +5V_SYS |
| C14 | 10u 10V | +5V_SYS - GND, at U3 |
| R16 | 1k 0402 | VBUS - GND (bleed, stops diode leakage lifting an unpowered USB port) |
| U3 | TPS62A02ADRLR | 1 GND, 2 SW_3V3, 3 +5V_SYS, 4 +5V_SYS, 5 FB_3V3, 6 NC |
| L2 | XFL3012-102MEC | SW_3V3 - +3V3 |
| R14, R15 | 100k, 22.1k 1% | +3V3 - FB_3V3, FB_3V3 - GND |
| C15 | 22u 10V | +3V3 - GND |

## Block C: ESP32-C5 core (copy of Seeed XIAO ESP32-C5 V1.1)
U4 ESP32-C5HR8 QFN48, U5 PY25Q64HA USON8 3x2, Y1 48 MHz 1.6x1.2.
Full netlist: circuit-spec-block-c.md (authoritative). Project-specific pins:
| Pin | Net |
|---|---|
| GPIO2 | DET_ADC |
| GPIO3 | LINK_CMD_MCU |
| GPIO4 | LINK_RSP_MCU |
| GPIO5 | NTC_ADC (ADC1_CH4) |
| GPIO6 | VBAT_ADC (ADC1_CH5, same pin Seeed uses for battery sensing) |
| GPIO26 | PA_HB |
| GPIO27 | LED_N (1.5k + LED to +3V3) |
| pin 42 ANT_2G | 10p in series with 49.9R to GND |
| pin 48 ANT_5G | RF_C5 |
SW1 reset (EN), SW2 boot (GPIO28).

## Block D: XIAO header J3 (14 pins, order and positions per research-3)
1 GPIO1, 2 GPIO0, 3 GPIO25, 4 GPIO7, 5 GPIO23, 6 GPIO24, 7 GPIO11 via 499R, 8 GPIO12, 9 GPIO8, 10 GPIO9, 11 GPIO10, 12 +3V3, 13 GND, 14 +5V_SYS.
Holes 1.524 pad / 0.889 drill at rows +/-7.62, pitch 2.54. No castellations.

## Block E: node link
J4, J5: JST-SH SM03B-SRSS-TB (mounting tabs to GND), wired in parallel: 1 LINK_CMD, 2 LINK_RSP, 3 GND.
| Part | Connections |
|---|---|
| 100R x2 (R25, R26) | LINK_CMD - LINK_CMD_MCU, LINK_RSP - LINK_RSP_MCU |
| 10k x2 (R27, R28) | LINK_CMD - +3V3, LINK_RSP - +3V3 |
| D7 TPD2E2U06DRLR (SOT-553) | 3 LINK_CMD, 5 LINK_RSP, 4 GND, 1+2 NC |
Same PCB works as node or host: nodes use GPIO3 as RX and GPIO4 as open-drain TX, the host uses GPIO3 as OPEN-DRAIN TX (never push-pull, a dead board would clamp it) and GPIO4 as RX (GPIO matrix). Power all boards from the same DC source; a dead board loads the bus.

## Block F: PA enable and protection (corrected 2026-12-29)
Two nets: PA_RES is the heartbeat reservoir, PA_EN is the enable node with the open-drain fault outputs.
| Ref | Part | Connections |
|---|---|---|
| R20 | 1k | PA_HB - HB_A |
| C20 | 1u | HB_A - HB_B |
| D6 | BAS70-04-7-F (SOT-23) | 1 GND, 2 PA_RES, 3 HB_B |
| C21 | 4.7u | PA_RES - GND |
| R21 | 150k | PA_RES - GND |
| R29 | 100k | PA_RES - PA_EN |
| C25 | 1n | PA_EN - GND |
| U6 | TMP302BDRLR (SOT-563), next to the PA | 1 TRIP0, 2 GND, 3 PA_EN (open drain), 4 +3V3 (10 C hysteresis), 5 +3V3, 6 TRIP1 |
| C26 | 100n | +3V3 - GND at U6 |
| R35, R36 | 0R DNP, 0R | TRIP0 - GND, TRIP0 - +3V3 |
| R37, R38 | 0R DNP, 0R | TRIP1 - +3V3, TRIP1 - GND |
| U7 | TPS7A20285PDBVR | 1 +5V_PA, 2 GND, 3 PA_EN, 4 NC, 5 VREF_PA |
| C22, C23 | 1u, 1u | +5V_PA - GND, VREF_PA - GND |
| R24, NTC1 | 10k, NCP15XH103F03RC near PA | +3V3 - NTC_ADC, NTC_ADC - GND |
| C24 | 100n | NTC_ADC - GND |
U2 pin 2 (PG) also connects to PA_EN.
Trip as fitted: 75 C (R36, R38 fitted; R35, R37 DNP). For 80 C fit R35, R37 instead.
Calculated, not simulated in SPICE: PA_EN 1.9-2.05 V while toggling once per 33.4 ms frame; about 3 rising edges (~0.14 s, up to 0.6 s cold) to turn on; ~1.6 s (max ~2.2 s) to turn off after toggling stops. Overheat and bad 5 V turn it off at once. Toggle from the frame loop, never from hardware PWM.

## Block G: RF chain
RF_C5 - [shunt C DNP] - 0R - [shunt C DNP] - 10p C0G DC block - pi pad 150R / 37.4R / 150R 1% (6 dB, 0402) - 10p - U8 pin 3.
| Ref | Part | Connections |
|---|---|---|
| U8 | SE5004L-R | 3 PA_IN, 5 VREF_PA, 6 SP1, 7 SP2, 8+19 VCC2, 9+18 VCC3, 10 DET, 13 PA_OUT, 20 VCC1; all VCC = +5V_PA; GND 2,4,11,12,14-17,EP; pin 1 GND |
| C30 | 10u + | +5V_PA - GND at VCC3 |
| C31 + R31 | 220p + 3.3R series | +5V_PA - GND at pin 18 |
| C32, C33 | 100n | VCC1, VCC2 to GND |
| R32 + C34 | 510R + 100n series | SP1 - VREF_PA |
| C35 + L5 | 220p + 4.7n series | SP2 - VREF_PA |
| C36, C37 | 22u 16V 0805 | +5V_PA - GND near U8 |
| R33, R34, C38 | 26.7k 1%, 1k, 100n | DET - GND, DET - DET_ADC, DET_ADC - GND |
PA_OUT - 10p - RF_A - [0.3p high-Q shunt] - FL1 LFCN-6000+ - RF_ANT - J6 U.FL-R-SMT-1.

RF refs: C70 shunt DNP, R70 0R, C71 shunt DNP, C72 10p DC block, R71 150R, R72 37.4R, R73 150R, C73 10p (PA input), C74 10p (PA output), C75 0.3p high-Q shunt, all 0402 C0G. Nets: RF_C5, RF_M1, RF_M2, RF_PAD, PA_IN, PA_OUT, RF_A, RF_ANT.

## Block H: test points
+5V_PA, +3V3, VIN_PROT, PA_EN, VREF_PA, GND.

## Verification log
- 2026-12-29 blocks C, D, E, G checked: pin maps correct; 8 corrections applied above. Pad resistor and R45 need >= 0.1 W parts.
- FL1 LFCN-6000+: 1 in, 3 out, 2 and 4 GND.
- Accepted risk: XIAO 3V3 pin is wired directly to +3V3, so a short there takes down the MCU.
- Accepted: no 2.4 GHz radio on this board.
- U.FL: 30 mating cycles, DC-6 GHz (older catalogue) or 8 GHz (newer). no power rating published; user accepts 1 W through it.
- 2026-12-29: pad raised from 15 to 17 dB. The PA input limit (+6 dBm) is then reached at ~23.3 dBm from the C5, 5 dB above its 18 dBm typical, so no pre-assembly measurement is required. 1 W stays reachable: ~31.5 dBm at the connector at 18 dBm drive and typical PA gain, before PA compression.
- 2026-12-29 blocks A, B, F checked: all pin maps correct. PA_EN node redesigned, 13.5 V overvoltage cutoff, bleeds and gate zener added.
- Accepted: VBUS and the XIAO 5V pin must stay <= 5.5 V. Above 6.5 V kills U3.
- Accepted: a 4S pack below ~3.3-3.5 V/cell can still start the board. No damage expected.
- 2026-12-29 (user requirement, supersedes the 17 dB entry): the C5 must run at LOW output for continuous transmit. Pad set to 6 dB. 1 W at the connector then needs ~6.5 dBm from the C5 with typical PA gain (~8.5 dBm at minimum gain), about backoff 46 (38). At the firmware default of 60 (~3 dBm) expect ~0.55 W.
- CONSEQUENCE: the PA input limit (+6 dBm) is reached at ~12.3 dBm from the C5, about backoff 23. The board no longer protects the PA by itself. Firmware must clamp backoff to 38 or higher. C5 levels are the README's estimates.
- 2026-12-29 footprints installed in lib/dopal.pretty (17). ESP32-C5 uses the EP4.7mm version per Espressif's datasheet; Seeed's board uses 3.7. Open: USB-C overhang (measure a real connector), button part, filled vias under U8.
- 2026-12-29 battery sensing added at the user's request (boards may be reused in other projects). GPIO6 became VBAT_ADC, PA_HB moved to GPIO26, PA_ON_SENSE removed. PA status is to be read from the detector instead (DET is 0.325 V with the PA on and no RF; the level with the PA off is not in the datasheet, check on the bench).
- 2026-12-29 USB-C overhang: user accepts about 2 mm. Layout: put the board edge at footprint x = -6.05, so the shell sticks out ~1.6 mm (by Seeed's footprint) and the shield pads clear the edge by 0.3 mm. At a full 2 mm the edge would cut into the shield pads. Closes the overhang question; board edge and header positions stay as on the XIAO.
- 2026-12-29 buttons SW1, SW2: C&K KXT321LHS (LCSC C221821), footprint dopal:SW_CK_KXT321LHS, pads from the user's easyeda2kicad library, not checked against C&K's drawing. Replaces TD-1183SN-A3N-D1R.
- 2026-12-29 no 2.4 GHz antenna connector (user decision).
- 2026-12-29 independent review of the drawn schematic: no wiring or pin errors. OVLO returned to 14.7 V because at 13.5 V the release point (~12.3 V) is below a full 3S pack, so a hot-plug spike could lock the board off. Cost: a 4S pack below ~3.7 V/cell can start the board. Overheat trip lowered to 75 C.
- KXT321LHS footprint checked against C&K's drawing: fits.
- To check on the first board: +5V_PA dip and PA_EN at PA turn-on (TP1, TP4), +5V_SYS spike at USB plug-in, PA_EN on a hot board, sensor-to-PA temperature offset.
- BOM still needs exact MPNs for resistors, capacitors, L5, D40, J3. C20, C21 X5R/X7R >= 10 V; C22 >= 10 V; C31, C35 C0G; C75 GJM1555C1HR30BB01D; L5 LQG15HN4N7S02D.
- 2026-12-29 user approved the board: 50.0 x 17.78 mm, heatsink on the underside of the tail, mounted in tall (~8.5 mm) sockets or on a carrier that ends at the XIAO outline. Placement per layout-plan.md. Order resin-filled, capped vias under U8 (JLCPCB, see layout-plan.md section 8).
- 2026-12-29 board length 52.0 mm (user approved; was 50.0) to make room around the ESP32. Overrides the 50 mm entries.
- 2026-12-29 no filled vias, 4 layers, hand-soldered by the user. Overrides 'order resin-filled, capped vias'.
- 2026-12-29 user decision: all 0201 parts become 0402 for hand soldering; the board may grow to at most 72 mm. Overrides the 0201 sizes in circuit-spec-block-c.md and the 52 mm entry.
- 2026-12-29 user decision: all plated holes 0.30 mm or larger, because smaller holes cost extra at JLCPCB. Overrides the 0.20 mm drill minimum.
- 2026-12-30 user request: refine the layout (clean traces entering pads at the centre, tidy rows) and make the board shorter than 64 mm.
- 2026-12-30 user decision: no thermal reliefs on ground copper; every GND pad connects solid, J1.2 and the through-hole GND pins included. Overrides the thermal relief items of the layout review. Solder J1.2 and those pins with preheat.
- 2026-12-30 user decision: remove D3 (USB data line ESD chip) and D7 (link connector ESD chip) to save space. D2 stays. Removed from the schematic the same day.
- 2026-12-30 user request: far fewer stitching vias; every via needs a job, in regular patterns. Plan: handoff/layout3/via-plan.md (being written).
- 2026-12-30 user decision: placement of layout3 stage 1 accepted, board length 56 mm. Clean routing (stage 2) started; result in handoff/layout3/stage2/.
- 2026-12-30 layout3 stage 2 delivered (56 mm, fully routed). Rechecked by the main session: DRC 0 unconnected, only the 4 known J2 errors; quality.py and via_check.py numbers confirmed; close-ups viewed. Waiting for the user's opinion, then silkscreen and independent electrical review.
- 2026-12-30 user decisions: happy with the 56 mm design; 4 MB flash is enough, U5 PY25Q32HB-UXH-IR stays. Crystal and RF supply capacitors at U4 reworked in handoff/layout3/stage2b/; silkscreen goes onto it in stage4/. Not yet answered: OK to install in the real project, commit and push.
- 2026-12-30: 56 mm board installed in dopal-odpal-pcb with the user's OK; U5 is PY25Q32HB-UXH-IR (4 MB). Fab files in fab/56mm/. The front has no header pin names (no room for 7 of 14), the back has the full pinout.
