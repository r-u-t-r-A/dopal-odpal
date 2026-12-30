# Independent review of stage2/final.kicad_pcb (2026-12-30)

**Verdict: nothing that must be fixed before ordering. Two "should fix" items, both at the ESP32's lower edge.** Silkscreen was not there yet and is not reviewed.
Coordinates are board mm (plan + 160, 100). Nothing was changed; all work was done on copies.
Marks: [C] calculated by me on the real copper, [D] from a datasheet in `reference/datasheets`, [E] estimate.

## Should fix
**S1. Crystal Y1 is closer to U4 than Espressif advises.** Pad Y1.1 (151.62, 104.47) to pin U4.4 (153.40, 102.95): 1.70 mm edge to edge [C]; v4 had 3.22. The guide asks for a gap of at least 2.4 mm [D: c5hdg 1.4.3]; it does not say from which edge. Risk: 48 MHz noise in the 5 GHz output. Not proven to fail.
**S2. The small RF supply capacitors of pins 1 and 3 moved away.** Pad to pin U4.1 [C]: C41 (0.8 pF) 2.48 mm (v4 0.64), C42 (0.3 pF) 3.41 (v4 1.49), C40 (10 uF) 4.36 (v4 2.90). The supply vias (151.10, 103.22) and (151.70, 103.22) sit at the pins, so current reaches them before it passes the capacitors. The 10 uF is fine; the pF parts lose much of their effect. The guide wants these close to the pins.
Fix for both, one job: rework the row C40, C42, C41, C56, Y1. About 0.6 mm is free below it if the GND vias at y 106.15 move; then C41 and C42 may fit nearer the pins. I did not draw it, so this is not proven to fit. Alternative: accept both and check the 5.8 GHz spectrum and frequency error on the first board.

## 1. Netlist and DRC: fine
144 of 144 parts, values and footprints equal; all pads match a fresh netlist (429 pins, 0 differences). Zones refilled on a copy: 0 unconnected, only the 4 known J2 errors (0.183 mm), the rest are library and silkscreen warnings.

## 2. Power paths: all acceptable
Resistance solved on a 0.05 mm grid, copper at about 70 C, F/B 35 um, inner 15.2 um, via wall 18 um [C]. "Rise" is the local rise over the board around it, from heat flow through 0.1 mm prepreg [E]. In brackets: IPC-2221 for a long isolated trace, far too pessimistic here.
| Path | Current | Narrowest | Vias | Drop (v4) | Rise |
|---|---|---|---|---|---|
| VBAT_IN J1-F1 | 2.5 A | 1.42 F | none | 0.6 mV (0.5) | under 1 K |
| VBAT_F F1-Q1 | 2.5 A | 0.38 F + 0.62 In2, about 1.5 + 1.0 A | 4 + 4, max 0.45 A each | 18 mV (18) | 2-3 K (16 / 63) |
| VBAT_P Q1-U1.5 | 2.5 A | 0.26 F at the pin, under 0.5 mm long | parallel only | 2.8 mV (2.2) | small |
| VIN_PROT U1.6-U2 | 2.5 A | 0.26 F at the pin, then 0.78 | none | 13 mV (8) | small |
| +5V_PA U2-U8.18-20 | 1.7 A total | 1.10 In2 | 4 + 4, max 0.46 A | 23 mV (25) | about 1 K |
| same plus 1 A to D5 | 2.7 A total | 1.10 In2 carries about 2 A | max 0.76 A | 43 mV (42) | about 1.5 K (109) |
| +5V_PA to D5 | 1 A | 0.90 In2 | 2, 0.56 + 0.44 A | 38 mV (26) | under 1 K |
| +5V_SYS D5-U3 | 1 A | 0.54 | 2 | 4 mV (15) | about 1 K |
| +5V_SYS D4-U3 | 1 A | 0.54 In2 at (157.9, 105.4) | 2 at each end, max 0.85 A | 70 mV (15) | 1-2 K (73) |
| VBUS J2-D4 | 1 A | 0.50 F | parallel only | 2.5 mV (2.8) | 4 K by IPC |
| +3V3 L2-U4 | 0.5 A | 0.91 In2 | 3 at L2 and more | under 3 mV (4) | under 1 K |
| +3V3 L2-J3.12 | 0.5 A | about 0.25 In2 at (162.6, 104.0) | 1 at (163.45, 104.90) | 12 mV (5) | about 1 K |
- VBAT_F: loss 45 mW, the same as v4. The split works.
- GND return U2-J1.2 at 2.5 A: 2.2 mV.
- +5V_SYS is the only path clearly worse than v4 (USB supply only). 70 mV does not matter to U3.

## 3. Converters: acceptable
- U2: C5 and C9 (0603) sit at the VIN and VOUT pins on the same layer; VIN to C5 0.7 squares, VOUT to C9 1.0. PGND U2.10 to C5.2 and C9.2 in front copper: 2.7 and 4.4 squares (v4: open and 4.1) [C]. This follows TI's advice [D].
- U2.6 is FB2, a logic pin, not power ground [D]: no via needed. U2.4 is control ground and reaches C4.2 in 0.85 squares: good. The real power ground is U2.10.
- U2.10 has one GND via near it, (126.40, 98.00), 1.12 A average: allowed. Optional: vias at (125.65, 98.75) and (125.05, 98.40), clear on all layers; they take it to 0.94 A.
- FB_5V: 3.7 mm, away from the switch pads, fine. FB_3V3: 3.5 mm, on the far side of U3 from the switch node, fine.
- U3: C14 GND returns through In2, unbroken between (144.55, 105.70) and (146.95, 106.15), 0.1 mm below the parts. Fine.
- U1.8 (119.40, 95.68): nearest GND via 2.29 mm (v4 0.36). TI wants the shortest trace [D]. The pin carries only small current and the front pour reaches C8. No free via spot within 2 mm. Acceptable.
- U2 heat: 36 K/W from pads to heatsink (v4 29) [C, simple model]. At 0.74 W (project estimate) the junction is about 37 K above the heatsink. More GND vias gain only 1 K/W.

## 4. RF chain: acceptable
- Line 0.155 mm, gap 0.20 mm (RF_PAD 0.27, RF_ANT 0.21): 52-53 ohm from my 2D field calculation, 50.5 to 56 for prepreg 0.09 to 0.109 mm. Reflection better than -25 dB. Still order impedance control.
- In1 is one piece without traces. RF copper is off In1 only at FL1.1, FL1.3 and J6.1, as intended.
- GND vias at C75, C70, C71, R71, R73, U8: 0.26 to 0.49 mm. FL1 has vias in its GND pads.
- Stretch at x 142 to 145: pour beside the line is up to 4.46 mm from a via at (144.55, 102.75) and 3.83 at (142.80, 101.75) [C]; v4 at most 2.80. A quarter wave is about 7 mm, so no resonance expected. No free via spot nearby.
- On the front: +3V3 0.68 mm away, EN 0.75, VREF_PA 0.80, DET 1.05. All slow or DC. +3V3, PA_EN and DET_ADC cross below solid In1.

## 5. U4 area: acceptable apart from S1 and S2
- C54, C55 on the back: pin 29 to C55 2.0 mm, to C54 4.0 mm, one VDD_SPI via at (155.75, 95.75). About 2.5 nH [E], good enough for this flash bus. v4 had both on the front.
- Flash traces 2.1 to 4.1 mm, no vias (SPICS0 one, to R44). USB 8.4 and 9.9 mm, not a 90 ohm pair; irrelevant at 12 Mbit/s over this length.
- EN runs under Y1 on the back, DET_ADC on In2; In1 is between. Both are quiet.
- LINK_CMD is 0.245 mm from the L2 switch pad. About 0.1 pF [E] against a slow line: small spikes only.
- DET_ADC passes directly under the switch copper on In2 near (145, 103.7), 0.22 mm2. C38 (100 nF) at U4 reduces the coupling to nothing [E]. The slot is crossed only by slow back traces (LINK, PA_EN, GPIO0, GPIO1) and +3V3. It cuts no important return path.
- ADC capacitors: C24 2.1 mm, C38 3.2 mm, C27 5.3 mm from their pins. Fine for slow signals.
- C57.2 and Y1.4 reach a GND via only after 1.5 mm of front pour. Acceptable.

## 6. Heatsink land: fine
- 14.40 x 12.25 mm, 100 % GND, no non-GND copper or via inside. Nearest: exactly 0.60 mm (R34, DET, DET_ADC, PA_EN, +5V_PA). Heatsink at most 14 x 12 mm, centred on (131.6, 101.35).
- PA pad to heatsink 7.9 K/W (v4 7.3), so 2.6 K hotter at 4 W [C]. Reason: 5 GND vias within 5 mm of U8 against 31.
- Optional: 6 GND vias at (130.25, 103.0), (130.2, 100.2), (133.5, 103.0), (129.4, 103.5), (134.1, 103.1), (128.85, 102.5), clear on all layers: 7.5 K/W.

## 7. Manufacture and soldering: acceptable
- All holes 0.30 mm or larger. Vias 174 x 0.50/0.30 and 24 x 0.45/0.30 (ring 0.075 mm, inside JLCPCB's limits as I remember them; confirm at order).
- No via hole in a solder pad except the planned ones in U8, U4 and FL1. Four are nearly touching: hole edge to pad 0.042 mm at U4.33 (153.40, 96.56) and U4.35 (152.60, 96.56), 0.062 at U4.11 (156.20, 103.46) and U4.9 (155.40, 103.46). They must be tented. If the board is reopened, move them out 0.05 mm.
- Pads of different parts are at least 0.35 mm apart. Tight for an iron at R71-R73, R35/R36, C57/L41: use paste and hot air.
- Hard to solder with solid GND: J1.2, J3.13, D1.2, J2 shield, C10-C12, C36, C37. Preheat the board to about 120 C.
- No courtyard errors. J2, J4, J5, J6, SW1 and SW2 are reachable.

## Not checked
Real part fit (J2 above all), RF matching and filter behaviour, crystal frequency, loop stability, solder wicking, silkscreen, exact JLCPCB limits online. The thermal model has no air flow and assumes 1 K cm2/W between board and heatsink.
