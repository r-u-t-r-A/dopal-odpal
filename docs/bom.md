> **Update 2026-12-29 (overrides the text below).** Boards are hand-soldered, 4 layers, unfilled vias, so JLCPCB stock, assembly fees and via filling no longer matter. All 0201 parts became 0402: C41-C49, C51-C58, L40, L41. The 0201 capacitor part numbers below no longer apply and must be re-chosen in 0402.
> - L40: Murata LQG15HS2N0S02D, 2.0 nH, 900 mA, LCSC C18216
> - L41: Murata LQW15AN24NJ00D, 24 nH, 280 mA, 0.52 ohm (LCSC number not looked up)

# Parts list for JLCPCB assembly

Checked 2026-12-29. Stock, class and prices come from JLCPCB's public parts search on that day. Each LCSC number links to its product page. Same data in `bom.csv`. The BOM was exported fresh from the schematic; test points TP1-TP6 need no part and are left out.

## What blocks an order

| Item | Problem | Way out |
|---|---|---|
| Filled vias under U8 | JLCPCB's order form greys out "Epoxy Filled & Capped" for 2 and 4 layers, "until further notice" | See Board options |
| J2 ST-USB-3316T | Not in the JLCPCB search, LCSC number not found, no drawing found. Maker is SUNGTECH (Seeed's KiCad file: 12+4P, 7.35 x 8.94 x 3.25 mm, 3 A) | Ask Seeed (their stock code 320011419) or SUNGTECH, then consign or hand-solder. No verified drop-in |
| U5 PY25Q64HA-UXH-KR | 0 in stock, marked no longer manufactured. The -IR version (C42370895) also 0. No other seller found | See Flash |
| U6 TMP302BDRLR | 0 in stock | Global sourcing or consignment. Search results showed about 14,500 at DigiKey and 10,900 at Mouser |
| U3 TPS62A02ADRLR | 16 in stock, but a minimum order of 75 is shown | Mouser (about 3,700 in a search result), or fallback C5350187 |
| D4, D5 PMEG2020EJ | 2 in stock, 10 needed | Fallback C7380001 |
| F1 SF-1206F400-2 | 0 in stock | DigiKey (about 8,400 in a search result), or fallback C187596 |
| L41 LQP03HQ24NH02D | 0 in stock | Fallback C206441 |

Low stock, reserve early: FL1 (10 left, 5 needed) and U1 (20 left, 5 needed).

## Fallback parts, for approval

| Ref | Fallback | LCSC | Stock | Compared with the chosen part |
|---|---|---|---|---|
| U3 | TI TPS62A02DRLR | C5350187 | 22250 | Same package and pinout. Drops into power-save mode at light load instead of forced PWM, so 3.3 V ripple rises at light load |
| D4, D5 | MSKSEMI MS2A40LWS | C7380001 | 159690 | 40 V 2 A, 0.50 V max at 2 A (original 0.525 V). SOD-323 with bent leads, 2.55-2.75 mm long; by its drawing the feet land on the SOD-323F pads |
| F1 | Littelfuse 0466004.NRHF | C187596 | 622 | Also 4 A, 32 V, 50 A interrupt, 1206, fast. Melting I2t 1.76 against 0.95 A2s, so it opens somewhat later. Rated to 90 C |
| L41 | Murata LQP03TN24NH02D | C206441 | 77235 | Same maker, size, value and 3%. 2.3 against 1.6 ohm, 140 against 170 mA. It sits in series with the crystal, so check start-up |
| U5 | Puya PY25Q32HB-UXH-IR | C42456671 | 2391 | NOT equivalent: 4 MB instead of 8 MB, and presumably 85 C instead of 105 C. Same package name; datasheet not opened |

### Flash
Better 8 MB candidates to source outside JLCPCB: GigaDevice GD25Q64H in USON8 3x2 mm (listed in their selection guide; order code, stock and pads not checked). Listed at JLCPCB with 0 stock: Puya P25Q64SH-UXH-IR (C49197341) and XTX XT25F64FDTIGT (C22462349). Use the 4 MB part only if the firmware and its partition table fit.

### ESP32-C5
C54951940 is Espressif's current chip revision v1.2. Their change notice PCN20251201 lists only the revision change for ESP32-C5HR8 (the pin change is for the HF4). ESP-IDF v5.5.2 or later is required; check the firmware's version.

## Board options (order form, 5 boards of 18 x 52 mm, 1.2 mm, ENIG, not signed in)

| Build | Price | Filled vias |
|---|---|---|
| 4 layers, JLC04121H-3313, vias plugged with solder mask | $22.12 | No. Solder can run into the vias under U8 |
| 4 layers, copper-paste filled and capped | $354.77 (via option alone $331.60) | Yes |
| 6 layers, resin filled and capped | $48.80 | Yes, free |

- A 1.2 mm 4-layer stackup with 3313 exists: **JLC04121H-3313**. Copper 0.035, prepreg 0.0994, copper 0.0152, core 0.865, then mirrored. No surcharge shown.
- The 4-layer resin price cannot be read while the option is off.
- The 6-layer **JLC06121H-3313** has the same 0.0994 mm outer prepreg, so the 0.155 mm RF line should keep its impedance if layer 2 is ground. It means adding two inner layers and rechecking vias and heat. The $48.80 was read before picking that stackup; its listed surcharge is 0.
- JLC04121H-3313 "doesn't support economic PCB assembly". Standard assembly charges about $1.53 per part type, basic or extended alike, plus $25.56 (one side) or $51.12 (two sides) setup. So cutting the number of different parts saves money; swapping extended for basic does not.

## Capacitance left at working voltage

Typical values at 25 C from Samsung's DC-bias curves, before tolerance and ageing.

| Part | Nominal | 3.3 V | 5 V | 12.6 V |
|---|---|---|---|---|
| CL21A106KAYNNNE 0805 (C6-C8) | 10 uF | 7.0 | 5.0 | 1.8 |
| CL10A106MA8NRNC 0603 (C5, C9, C14, C30) | 10 uF | 6.6 | 4.7 | 1.7 |
| CL21A226MAQNNNE 0805 (C10-C12, C15, C36, C37) | 22 uF | 14.9 | 10.7 | 3.8 |

| TPS63070 | On the board | Datasheet |
|---|---|---|
| Input, C5-C8 at 12.6 V | about 7.0 uF | at least 4.7 uF |
| Output, C9-C12 at 5 V | about 37 uF | at least 15 uF, and 10x the inductance (18 uF) |
| Output with C36, C37 | about 58 uF | 40 uF is the test condition for its lowest duty-cycle figure |

The input margin is thin once 10-20% tolerance and ageing are counted. Using C45783 (22 uF 25 V) for C6-C8 gives about 13 uF, with no extra part type.

## RF pad resistors
R71-R73 are 0.1 W thick film. Thin film at 0.1 W: 150R exists (TNPW0402150RBEED, C2075331, 178 in stock), 37.4R has none in stock (MCS04020C3749FE000, C2121644). Even at the 12.3 dBm firmware limit the whole pad sees about 17 mW.

## Suggestions to cut part types (not applied)

| Change | Effect |
|---|---|
| R43 499R to 510R (C25123, same as R32) | One type fewer, harmless on a UART line |
| R6 59k to 57.6k (same as R3) | One type fewer. Converter enable goes from about 5.5 to 5.4 V |
| C6-C8 to 22 uF (C45783, same as C10) | One type fewer and more input capacitance |

Only useful if a stackup that allows economic assembly is chosen: R15 to 22k (C25768, basic; rail 3.327 V) and C40, C50, C61 to the 6.3 V C15525 (basic, same 3.75 uF at 3.3 V).

## Full list

| Refs | Qty | Value | Footprint | Maker | MPN | LCSC | Class | Stock | Status | Note |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 1 | 1u 50V | C_0603_1608Metric | Samsung Electro-Mechanics | CL10A105KB8NNNC | [C15849](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl10a105kb8nnnc_C15849.html) | basic | 11269940 | OK | X5R 50V. About 0.27 uF left at 12.6 V |
| C2, C3 | 2 | 2.2n 50V | C_0402_1005Metric | FH (Guangdong Fenghua Advanced Tech) | 0402B222K500NT | [C1531](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_fh-guangdong-fenghua-advanced-tech-0402b222k500nt_C1531.html) | preferred | 629412 | OK | X7R 50V |
| C4 | 1 | 100n 25V | C_0402_1005Metric | Samsung Electro-Mechanics | CL05B104KB54PNC | [C307331](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl05b104kb54pnc_C307331.html) | basic | 24256479 | OK | X7R, 50V part covers the 25V requirement |
| C5, C9 | 2 | 10u 25V | C_0603_1608Metric | Samsung Electro-Mechanics | CL10A106MA8NRNC | [C96446](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl10a106ma8nrnc_C96446.html) | basic | 6049488 | OK | X5R. 1.7 uF left at 12.6 V, 4.7 uF at 5 V |
| C6, C7, C8 | 3 | 10u 25V | C_0805_2012Metric | Samsung Electro-Mechanics | CL21A106KAYNNNE | [C15850](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl21a106kaynnne_C15850.html) | basic | 9238565 | OK | X5R. 1.8 uF each left at 12.6 V. See capacitance table |
| C10, C11, C12, C36, C37 | 5 | 22u 16V | C_0805_2012Metric | Samsung Electro-Mechanics | CL21A226MAQNNNE | [C45783](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl21a226maqnnne_C45783.html) | basic | 3516000 | OK | X5R, 25V part covers the 16V requirement. 10.7 uF each left at 5 V |
| C13 | 1 | 1u 25V | C_0603_1608Metric | Samsung Electro-Mechanics | CL10A105KB8NNNC | [C15849](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl10a105kb8nnnc_C15849.html) | basic | 11269940 | OK | X5R, 50V part covers 25V. Same part as C1 |
| C14, C30 | 2 | 10u 10V | C_0603_1608Metric | Samsung Electro-Mechanics | CL10A106MA8NRNC | [C96446](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl10a106ma8nrnc_C96446.html) | basic | 6049488 | OK | X5R, 25V part keeps more capacitance than a 10V one (5.1 against 3.1 uF at 4.6 V). Same part as C5, C9 |
| C15 | 1 | 22u 10V | C_0805_2012Metric | Samsung Electro-Mechanics | CL21A226MAQNNNE | [C45783](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl21a226maqnnne_C45783.html) | basic | 3516000 | OK | X5R, 25V part. 14.9 uF left at 3.3 V. Same part as C10 |
| C20, C22, C23 | 3 | 1u | C_0402_1005Metric | Samsung Electro-Mechanics | CL05A105KA5NQNC | [C52923](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl05a105ka5nqnc_C52923.html) | basic | 14993193 | OK | X5R 25V. C22 keeps 0.55 uF at 5 V, C23 0.78 uF at 2.85 V; U7 needs 0.47 uF effective |
| C21 | 1 | 4.7u | C_0603_1608Metric | Samsung Electro-Mechanics | CL10A475KO8NNNC | [C19666](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl10a475ko8nnnc_C19666.html) | basic | 3454067 | OK | X5R 16V |
| C24, C26, C27, C32, C33, C34, C38 | 7 | 100n | C_0402_1005Metric | Samsung Electro-Mechanics | CL05B104KB54PNC | [C307331](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl05b104kb54pnc_C307331.html) | basic | 24256479 | OK | X7R 50V. Same part as C4 |
| C25 | 1 | 1n | C_0402_1005Metric | FH (Guangdong Fenghua Advanced Tech) | 0402B102K500NT | [C1523](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_fh-guangdong-fenghua-advanced-tech-0402b102k500nt_C1523.html) | basic | 3901487 | OK | X7R 50V |
| C31, C35 | 2 | 220p | C_0402_1005Metric | Murata Electronics | GRM1555C1H221JA01D | [C71693](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_murata-electronics-grm1555c1h221ja01d_C71693.html) | extended | 1216585 | OK | C0G 50V. The basic 220 pF part (C1530) is X7R, so it does not qualify |
| C40, C50, C61 | 3 | 10u 10V | C_0402_1005Metric | Samsung Electro-Mechanics | CL05A106MP5NUNC | [C315248](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl05a106mp5nunc_C315248.html) | extended | 351880 | OK | X5R 10V. 3.75 uF left at 3.3 V |
| C41 | 1 | 0.8p C0G | C_0201_0603Metric | Murata Electronics | GJM0335C1ER80BB01D | [C161294](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_murata-electronics-gjm0335c1er80bb01d_C161294.html) | extended | 1794 | OK | C0G high-Q, +/-0.1 pF |
| C42 | 1 | 0.3p C0G | C_0201_0603Metric | Murata Electronics | GJM0335C1ER30BB01D | [C237456](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_murata-electronics-gjm0335c1er30bb01d_C237456.html) | extended | 2966 | OK | C0G high-Q, +/-0.1 pF |
| C43, C44, C53, C54, C58 | 5 | 1u 6.3V | C_0201_0603Metric | Samsung Electro-Mechanics | CL03A105MP3NSNC | [C170153](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl03a105mp3nsnc_C170153.html) | extended | 412793 | OK | X5R 10V. 0.38 uF left at 3.3 V, normal for this size |
| C45, C46, C49, C51, C55 | 5 | 100n 10V | C_0201_0603Metric | Samsung Electro-Mechanics | CL03A104KP3NNNC | [C49062](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl03a104kp3nnnc_C49062.html) | extended | 304987 | OK | X5R 10V |
| C47 | 1 | 2.6p C0G | C_0201_0603Metric | Murata Electronics | GJM0335C1E2R6BB01D | [C2981739](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_murata-electronics-gjm0335c1e2r6bb01d_C2981739.html) | extended | 490 | OK | C0G high-Q, +/-0.1 pF. Stock is modest |
| C48 | 1 | 3.0p C0G | C_0201_0603Metric | Murata Electronics | GJM0335C1E3R0BB01D | [C161286](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_murata-electronics-gjm0335c1e3r0bb01d_C161286.html) | extended | 1409 | OK | C0G high-Q, +/-0.1 pF |
| C52 | 1 | 10n 16V | C_0201_0603Metric | Murata Electronics | GRM033R71E103KE14D | [C85930](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_murata-electronics-grm033r71e103ke14d_C85930.html) | extended | 629130 | OK | X7R 25V |
| C56, C57 | 2 | 10p C0G | C_0201_0603Metric | Murata Electronics | GJM0335C1E100JB01D | [C85870](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_murata-electronics-gjm0335c1e100jb01d_C85870.html) | extended | 26757 | OK | C0G 5% |
| C59 | 1 | 15p | C_0402_1005Metric | FH (Guangdong Fenghua Advanced Tech) | 0402CG150J500NT | [C1548](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_fh-guangdong-fenghua-advanced-tech-0402cg150j500nt_C1548.html) | basic | 1495889 | not fitted | Not fitted. C0G |
| C60, C72, C73, C74 | 4 | 10p C0G | C_0402_1005Metric | Murata Electronics | GJM1555C1H100JB01D | [C85874](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_murata-electronics-gjm1555c1h100jb01d_C85874.html) | extended | 17841 | OK | C0G high-Q series (GJM), 5%. Check self-resonance at 5.8 GHz, see Not verified |
| C70, C71 | 2 | tune | C_0402_1005Metric | - | - | - | - | - | not fitted | Not fitted, value chosen by tuning |
| C75 | 1 | 0.3p C0G | C_0402_1005Metric | Murata Electronics | GJM1555C1HR30BB01D | [C85885](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_murata-electronics-gjm1555c1hr30bb01d_C85885.html) | extended | 27317 | OK | The kit part, C0G high-Q |
| D1 | 1 | SMAJ17A | D_SMA | Littelfuse | SMAJ17A | [C223986](https://www.lcsc.com/product-detail/esd-and-surge-protection-tvs-esd_littelfuse-smaj17a_C223986.html) | extended | 5569 | OK |  |
| D2 | 1 | SMF6.0AT1G | D_SMF | Littelfuse | SMF6.0A | [C207260](https://www.lcsc.com/product-detail/esd-and-surge-protection-tvs-esd_littelfuse-smf6-0a_C207260.html) | extended | 6975 | OK | Littelfuse SMF6.0A. The schematic says SMF6.0AT1G; same ratings and SOD-123FL package |
| D3, D7 | 2 | TPD2E2U06DRL | SOT-553 | Texas Instruments | TPD2E2U06DRLR | [C1972959](https://www.lcsc.com/product-detail/esd-and-surge-protection-tvs-esd_texas-instruments-tpd2e2u06drlr_C1972959.html) | extended | 10405 | OK |  |
| D4, D5 | 2 | PMEG2020EJ | D_SOD-323F | Nexperia | PMEG2020EJ | [C552838](https://www.lcsc.com/product-detail/schottky-diodes_nexperia-pmeg2020ej_C552838.html) | extended | 2 | PROBLEM | 2 in stock, 10 needed. C841776 (PMEG2020EJ,115) has 0 |
| D6 | 1 | BAS70-04-7-F | SOT-23 | Diodes Incorporated | BAS70-04-7-F | [C134375](https://www.lcsc.com/product-detail/schottky-diodes_diodes-incorporated-bas70-04-7-f_C134375.html) | extended | 5812 | OK |  |
| D8 | 1 | BZT52C15S | D_SOD-323 | Jiangsu Changjing Electronics Technology Co., Ltd. | BZT52C15S | [C17283](https://www.lcsc.com/product-detail/zener-diodes_jiangsu-changjing-electronics-technology-co-ltd-bzt52c15s_C17283.html) | extended | 130014 | OK |  |
| D40 | 1 | yellow | LED_0402_1005Metric | XINGLIGHT | XL-1005UYC | [C25503856](https://www.lcsc.com/product-detail/led-indication-discrete_xinglight-xl-1005uyc_C25503856.html) | extended | 126952 | OK | Yellow 590 nm, 2.4 V max. About 0.8 mA through R42 at a typical 2.0-2.1 V |
| F1 | 1 | SF-1206F400-2 | SF-1206F | BOURNS | SF-1206F400-2 | [C3164339](https://www.lcsc.com/product-detail/disposable-fuses_bourns-sf-1206f400-2_C3164339.html) | extended | 0 | PROBLEM | 0 in stock |
| FL1 | 1 | LFCN-6000+ | LFCN-6000_1206-4 | Mini-Circuits | LFCN-6000+ | [C879870](https://www.lcsc.com/product-detail/rf-filters_mini-circuits-lfcn-6000_C879870.html) | extended | 10 | OK, low stock | Only 10 in stock, 5 needed |
| J2 | 1 | ST-USB-3316T | USB_C_ST-USB-3316T | SUNGTECH | ST-USB-3316T | not found | - | - | PROBLEM | LCSC: not found. Not in the JLCPCB search. Maker is SUNGTECH, per Seeed's KiCad file |
| J3 | 1 | XIAO_Header_14P | XIAO_Header_14P | - | - | - | - | - | hand-solder | Hand-solder two 1x7 2.54 mm headers. Optional part: C32713273 |
| J4, J5 | 2 | SM03B-SRSS-TB | JST_SH_SM03B-SRSS-TB_1x03-1MP_P1.00mm_Horizontal | JST | SM03B-SRSS-TB(LF)(SN) | [C160403](https://www.lcsc.com/product-detail/wire-to-board-connector_jst-sm03b-srss-tb-lf-sn_C160403.html) | extended | 55585 | OK |  |
| J6 | 1 | U.FL-R-SMT-1 | U.FL-R-SMT-1 | HRS(Hirose) | U.FL-R-SMT-1(80) | [C88374](https://www.lcsc.com/product-detail/coaxial-connectors-rf_hrs-hirose-u-fl-r-smt-1-80_C88374.html) | extended | 183311 | OK | Suffix (80) is packaging. C88373, suffix (10), is the alternative |
| L1 | 1 | XFL4020-152MEC | L_XFL4020 | Coilcraft | XFL4020-152MEC | [C3033018](https://www.lcsc.com/product-detail/power-inductors_coilcraft-xfl4020-152mec_C3033018.html) | extended | 27274 | OK |  |
| L2 | 1 | XFL3012-102MEC | L_XFL3012 | Coilcraft | XFL3012-102MEC | [C3911750](https://www.lcsc.com/product-detail/power-inductors_coilcraft-xfl3012-102mec_C3911750.html) | extended | 939 | OK |  |
| L5 | 1 | 4.7n | L_0402_1005Metric | Murata Electronics | LQG15HN4N7S02D | [C97989](https://www.lcsc.com/product-detail/inductors-smd_murata-electronics-lqg15hn4n7s02d_C97989.html) | extended | 10265 | OK | The kit part |
| L40 | 1 | 2.0n 600mA | L_0201_0603Metric | Murata Electronics | LQP03HQ2N0B02D | [C237446](https://www.lcsc.com/product-detail/inductors-smd_murata-electronics-lqp03hq2n0b02d_C237446.html) | extended | 18518 | OK |  |
| L41 | 1 | 24n | L_0201_0603Metric | Murata Electronics | LQP03HQ24NH02D | [C1857893](https://www.lcsc.com/product-detail/inductors-smd_murata-electronics-lqp03hq24nh02d_C1857893.html) | extended | 0 | PROBLEM | 0 in stock |
| NTC1 | 1 | NCP15XH103F03RC | R_0402_1005Metric | Murata Electronics | NCP15XH103F03RC | [C77131](https://www.lcsc.com/product-detail/ntc-thermistors_murata-electronics-ncp15xh103f03rc_C77131.html) | extended | 1462646 | OK |  |
| Q1 | 1 | DMP3028LFDE-7 | DMP3028LFDE_U-DFN2020-6E | Diodes Incorporated | DMP3028LFDE-7 | [C461077](https://www.lcsc.com/product-detail/mosfets_diodes-incorporated-dmp3028lfde-7_C461077.html) | extended | 1236 | OK |  |
| R1, R29 | 2 | 100k | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF1003TCE | [C25741](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf1003tce_C25741.html) | basic | 12748271 | OK | 1% |
| R2, R18 | 2 | 470k 1% | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF4703TCE | [C25790](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf4703tce_C25790.html) | preferred | 695374 | OK | 1% |
| R3 | 1 | 57.6k 1% | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF5762TCE | [C26983](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf5762tce_C26983.html) | extended | 58157 | OK | 1% |
| R4 | 1 | 47k 1% | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF4702TCE | [C25792](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf4702tce_C25792.html) | basic | 3559682 | OK | 1% |
| R5 | 1 | 1.33k 1% | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF1331TCE | [C423242](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf1331tce_C423242.html) | extended | 17557 | OK | 1% |
| R6 | 1 | 59k 1% | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF5902TCE | [C32297](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf5902tce_C32297.html) | extended | 72960 | OK | 1% |
| R7, R24 | 2 | 10k 1% | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF1002TCE | [C25744](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf1002tce_C25744.html) | basic | 34747825 | OK | 1% |
| R8 | 1 | 274k 1% | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF2743TCE | [C27004](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf2743tce_C27004.html) | extended | 36546 | OK | 1% |
| R9 | 1 | 52.3k 1% | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF5232TCE | [C26982](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf5232tce_C26982.html) | extended | 507107 | OK | 1% |
| R10, R11 | 2 | 5.1k | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF5101TCE | [C25905](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf5101tce_C25905.html) | basic | 6800722 | OK | 1% |
| R12, R13 | 2 | 22R | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF220JTCE | [C25092](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf220jtce_C25092.html) | basic | 6032578 | OK | 1% |
| R14 | 1 | 100k 1% | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF1003TCE | [C25741](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf1003tce_C25741.html) | basic | 12748271 | OK | 1%. Same part as R1 |
| R15 | 1 | 22.1k 1% | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF2212TCE | [C43473](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf2212tce_C43473.html) | extended | 439041 | OK | 1% |
| R16, R20, R34 | 3 | 1k | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF1001TCE | [C11702](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf1001tce_C11702.html) | basic | 16251577 | OK | 1% |
| R17 | 1 | 2.2k | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF2201TCE | [C25879](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf2201tce_C25879.html) | basic | 4563646 | OK | 1% |
| R19 | 1 | 120k 1% | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF1203TCE | [C25750](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf1203tce_C25750.html) | preferred | 533910 | OK | 1% |
| R21 | 1 | 150k | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF1503TCE | [C25755](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf1503tce_C25755.html) | preferred | 513621 | OK | 1% |
| R25, R26 | 2 | 100R | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF1000TCE | [C25076](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf1000tce_C25076.html) | basic | 9036655 | OK | 1% |
| R27, R28, R40, R41 | 4 | 10k | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF1002TCE | [C25744](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf1002tce_C25744.html) | basic | 34747825 | OK | 1%. Same part as R7 |
| R31 | 1 | 3.3R | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF330KTCE | [C270612](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf330ktce_C270612.html) | extended | 30932 | OK | 1% |
| R32 | 1 | 510R | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF5100TCE | [C25123](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf5100tce_C25123.html) | basic | 2594769 | OK | 1% |
| R33 | 1 | 26.7k 1% | R_0402_1005Metric | YAGEO | RC0402FR-0726K7L | [C138023](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_yageo-rc0402fr-0726k7l_C138023.html) | extended | 37872 | OK | 1% |
| R35, R37 | 2 | 0R | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF0000TCE | [C17168](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf0000tce_C17168.html) | basic | 11792958 | not fitted | Not fitted |
| R36, R38, R70 | 3 | 0R | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF0000TCE | [C17168](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf0000tce_C17168.html) | basic | 11792958 | OK | R70 is in the RF path |
| R42 | 1 | 1.5k | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF1501TCE | [C25867](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf1501tce_C25867.html) | basic | 1241152 | OK | 1% |
| R43 | 1 | 499R | R_0402_1005Metric | YAGEO | RC0402FR-07499RL | [C137970](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_yageo-rc0402fr-07499rl_C137970.html) | extended | 636806 | OK | 1% |
| R44 | 1 | 10k | R_0402_1005Metric | UNI-ROYAL(Uniroyal Elec) | 0402WGF1002TCE | [C25744](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf1002tce_C25744.html) | basic | 34747825 | not fitted | Not fitted |
| R45 | 1 | 49.9R 1% | R_0402_1005Metric | PANASONIC | ERJ2RKF49R9X | [C441726](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_panasonic-erj2rkf49r9x_C441726.html) | extended | 98704 | OK | 0.1 W, 1%, thick film. Thin film 0.1 W: C2074312 |
| R71, R73 | 2 | 150R 1% | R_0402_1005Metric | PANASONIC | ERJ2RKF1500X | [C413067](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_panasonic-erj2rkf1500x_C413067.html) | extended | 12862 | OK | 0.1 W, 1%, thick film. Thin film: see RF pad note |
| R72 | 1 | 37.4R 1% | R_0402_1005Metric | PANASONIC | ERJ2RKF37R4X | [C2986584](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_panasonic-erj2rkf37r4x_C2986584.html) | extended | 9832 | OK | 0.1 W, 1%, thick film. No thin-film 0.1 W part in stock |
| SW1, SW2 | 2 | KXT321LHS | SW_CK_KXT321LHS | C&K | KXT321LHS | [C221821](https://www.lcsc.com/product-detail/tactile-switches_c-k-kxt321lhs_C221821.html) | extended | 5509 | OK |  |
| U1 | 1 | TPS259474ARPWR | TPS259474_RPW0010A | Texas Instruments | TPS259474ARPWR | [C3662807](https://www.lcsc.com/product-detail/surge-protection-devices-spds_texas-instruments-tps259474arpwr_C3662807.html) | extended | 20 | OK, low stock | Only 20 in stock, 5 needed. Do not swap for TPS259474LRPWR: it latches off after a fault |
| U2 | 1 | TPS63070RNMR | TPS63070_RNM0015A | Texas Instruments | TPS63070RNMR | [C109322](https://www.lcsc.com/product-detail/dc-dc-converters_texas-instruments-tps63070rnmr_C109322.html) | extended | 19991 | OK |  |
| U3 | 1 | TPS62A02ADRL | Texas_R-PDSO-N6_DRL-6 | Texas Instruments | TPS62A02ADRLR | [C5820994](https://www.lcsc.com/product-detail/dc-dc-converters_texas-instruments-tps62a02adrlr_C5820994.html) | extended | 16 | PROBLEM | 16 in stock but the search shows a minimum order of 75 |
| U4 | 1 | ESP32-C5HR8 | ESP32-C5_QFN-48_6x6mm_EP4.7mm | Espressif Systems | ESP32-C5HR8-V1.2 | [C54951940](https://jlcpcb.com/partdetail/C54951940) | extended | 3475 | OK | Listed as ESP32-C5HR8-V1.2. The plain listing C51950746 has 0. Needs ESP-IDF v5.5.2 or later |
| U5 | 1 | PY25Q64HA-UXH-KR | USON-8_3x2mm | PUYA | PY25Q64HA-UXH-KR | [C42370894](https://jlcpcb.com/partdetail/C42370894) | extended | 0 | PROBLEM | 0 in stock, listing marked no longer manufactured |
| U6 | 1 | TMP302BDRLR | TMP302_SOT-563 | Texas Instruments | TMP302BDRLR | [C129187](https://www.lcsc.com/product-detail/temperature-sensors_texas-instruments-tmp302bdrlr_C129187.html) | extended | 0 | PROBLEM | 0 in stock. No drop-in: A, C and D versions trip at other temperatures |
| U7 | 1 | TPS7A20285PDBVR | SOT-23-5 | Texas Instruments | TPS7A20285PDBVR | [C2866495](https://www.lcsc.com/product-detail/voltage-regulators-linear-low-drop-out-ldo-regulators_texas-instruments-tps7a20285pdbvr_C2866495.html) | extended | 994 | OK |  |
| U8 | 1 | SE5004L-R | SE5004L_QFN-20_4x4mm | Skyworks Solutions | SE5004L-R | [C210263](https://www.lcsc.com/product-detail/rf-amplifiers_skyworks-solutions-se5004l-r_C210263.html) | extended | 805 | OK |  |
| Y1 | 1 | 48MHz | Crystal_1612-4Pin | Shenzhen SCTF Elec | SX0B48.000F0810F30 | [C7301928](https://www.lcsc.com/product-detail/crystals_shenzhen-sctf-elec-sx0b48-000f0810f30_C7301928.html) | extended | 1609 | OK |  |

## Cost
About $150 in parts for 5 boards, including JLCPCB's listed spare quantities, at today's prices. It uses the fallback parts for U3, U5, D4/D5, F1 and L41 and the JLCPCB list price for U6. It leaves out J2, J3, boards, assembly, shipping, tax and any sourcing or consignment fees. Biggest items: U1 $23, U8 $21, U4 $18, FL1 $16, L2 $14, L1 $12.

## Not verified
- DigiKey and Mouser stock comes from search results, not live pages.
- What JLCPCB's "minimum 75" on U3 means when 16 are in stock. Test it by uploading the BOM.
- The self-resonance of the 10 pF GJM capacitors (C72-C74) at 5.8 GHz; Murata's data was not reached.
- J3: ordinary 0.64 mm square pins are 0.905 mm across the corners and the drill is 0.889 mm. Try a header, or enlarge the hole slightly.
- Footprints were matched by package name and size. Only the fallback diode's drawing was compared with its pads.
