# Research 1: 5.8 GHz front end

Agent report, condensed 2026-12-29. Page refs: SE5004L datasheet 202393B, EVB 202643A.

## Outcome
Dedicated PA: Skyworks SE5004L-R. By the user's rule this board is TRANSMIT ONLY (no LNA, no T/R switches).
NOT GUARANTEED: no in-production part found has a datasheet figure backing 1 W continuous at the connector. SE5004L: P1dB 34 typ / 30 MIN dBm, unmodulated, at 5.4 GHz only. No Psat, current above 26 dBm, theta-JC or CW/duty limit given.

## SE5004L-R (QFN-20 4x4, LCSC C210263, 805 in stock on 2026-12-29)
Pins: 1 NU; 2,4,11,12,14-17,pad GND; 3 RFin; 5 VREF; 6 SP1; 7 SP2; 8,19 VCC2; 9,18 VCC3; 10 DET; 13 RFOUT; 20 VCC1.
- 5.15-5.85 GHz specified. Above 5.85 is outside spec.
- Gain 30 min / 32 typ dB. 600 typ / 800 max mA at 26 dBm OFDM; 300 mA quiescent.
- Supply 3.0-5.5 V, abs max 6 V; VCC1/VCC2 must not exceed VCC3.
- ABS MAX RF IN +6 dBm. Tcase max 85 C, Tj max 160 C.
- Mismatch: 6:1 survival only at -10 dBm in. Never key without a load.
- DET: 0.325 V no RF, 1.000 V at 27 dBm; 0.7k out, 26.5k load.
- VREF on 2.80-2.90 V at 10 mA, off 0-0.5 V. NOT GPIO logic. Use TPS7A20285PDBVR (LCSC C2866495): 1 IN 2 GND 3 EN 4 NC 5 OUT; EN has internal pulldown; start-up 750 us typ / 1150 max.
- Land (Fig 5 p7): pads .25x.70, pitch .5, extent 4.40; centre metal 2.60 sq, mask 2.40; 25 vias .25 on .508 grid; stencil 4x .95 windows, .20 gaps.
- EVB circuit: 10p series RFin (C19); 10p series RFout (C18), then .3p high-Q shunt (C21) 5 mm from IC edge. VCC3: 10u, plus 220p + 3.3R series to GND. VCC1 100n. VCC2 100n. SP1: 510R + 100n series to VREF. SP2: 220p + 4.7nH series to VREF.

## Harmonic filter
Mini-Circuits LFCN-6000+ (1206): .74 dB at 5.8 GHz, 1.2 max; 58 dB at 10 GHz, 31 at 12, 21 at 18. 9 W at 25 C, 3 W at 100 C. LCSC had only 10; buy direct.

## TX-only chain (Claude, derived)
C5 pin 48 -> matching pads -> 15 dB pi pad (137R series, 71.5R shunts, input shunt >= .1 W) -> 10p -> SE5004L -> 10p -> .3p shunt -> LFCN-6000+ -> connector
- C5 18 dBm - .3 - 15 = +2.7 dBm at the PA, 3.3 dB under abs max. C5 CW output is unmeasured.
- Loss after PA ~1.15 dB typ (cap .1, filter .75, trace/connector .3).
- 30 dBm at the connector needs ~31.2 dBm at the PA, ~-0.8 dBm in, ~14.5 dBm from the C5. Firmware must cap power.
- A minimum-spec PA (30 dBm P1dB) gives ~28.8 dBm (~0.76 W) at the connector.
- DC ESTIMATE ~1.1-1.3 A at 5 V. Heat ~4-5 W: heatsink and fan required.

## Combo alternatives (not chosen)
- QPF4588ASR: OP1dB 31 dBm from secondary sources only; full datasheet not public. Digi-Key 305 in stock.
- SKY85747-11: 27 dBm typ, no P1dB given, abs max 800 mA; no stock at LCSC (search extract).

## Prototype checks
CW Pout, current, case temperature and harmonics at 5.65-5.85 GHz, raising power gradually.
