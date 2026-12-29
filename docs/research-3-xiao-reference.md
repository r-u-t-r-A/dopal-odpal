# Research 3: XIAO ESP32-C5 V1.1 reference data

Agent report, condensed 2026-12-29. Source: Seeed KiCad project, in `reference/seeed-xiao-esp32c5/`.
Licence text in the schematics: CC BY-SA 4.0 (attribution and ShareAlike apply to derivatives).

## Conclusions
- Does not fit in 21 mm. Extend past the antenna end, suggested 12-15 mm (estimate, not a placement).
- Use the PIN GRID as origin; it is 0.0635 mm off the board centre toward the antenna.
- Grove Shield connectors start 2.62 mm past the antenna edge, so a longer board must clear them in height on tall sockets. Heights NOT determined.
- UNRESOLVED: USB-C overhang (2.32 vs ~1.5 mm) and exact chip suffix (ESP32-C5HR8 is an inference).

## Board
20.955 x 17.78 mm, corner radius 1.905, 1.2 mm thick, 4 layers.
Stackup: Cu .035 / prepreg .0993 / In1 .0178 / core .885 / In2 .0178 / prepreg .0993 / Cu .035; FR4 er 4.5.
Seeed notes: 50 ohm = 6.16 mil top; 90 ohm diff = 5.59/6 mil. Smallest track .1016; main via .3556/.2032.

## Edge pins (mm from board centre, USB at +x, KiCad y down)
Header holes y = +/-7.62 (rows 15.24 apart), pitch 2.54, .95 pad/.85 drill in Seeed's board; DIP footprint 1.524/.889.
Castellations y = +/-8.89. SMD pads 1.626 x 1.725 at y = +/-8.028.

| Pin | Name | x | y | GPIO |
|---|---|---|---|---|
| 1 | D0 | 7.5565 | - | 1 |
| 2 | D1 | 5.0165 | - | 0 |
| 3 | D2 | 2.4765 | - | 25 (strap) |
| 4 | D3 | -0.0635 | - | 7 (strap) |
| 5 | D4/SDA | -2.6035 | - | 23 |
| 6 | D5/SCL | -5.1435 | - | 24 |
| 7 | D6/TX | -7.6835 | - | 11 via 499R |
| 8 | D7/RX | -7.6835 | + | 12 |
| 9 | D8/SCK | -5.1435 | + | 8 |
| 10 | D9/MISO | -2.6035 | + | 9 |
| 11 | D10/MOSI | -0.0635 | + | 10 |
| 12 | 3V3 out | 2.4765 | + | |
| 13 | GND | 5.0165 | + | |
| 14 | VBUS 5V | 7.5565 | + | |

## ESP32-C5 (QFN48 6x6) circuit
- +3V3: 1,3,6,8,24,39,44-46. GND: 2,43,47,49. XTAL_N/P: 4/5. EN: 7. VDDA1/2: 40+41. ANT_2G 42, ANT_5G 48.
- GPIO pins: 9=0, 10=1, 11=2, 12=3, 13=4, 14=5, 15=6, 16-19=7-10, 20=U0TXD, 21=U0RXD, 22=USB D-, 23=USB D+, 33-35=23-25, 36=26, 37=27 LED, 38=28 boot.
- Flash: 26 CS, 27 Q, 28 WP, 30 HD, 31 CLK, 32 D, 29 VDD_SPI; Puya PY25Q64HA-UXH-IR.
- Crystal 48 MHz SCTF SX0B48.000F0810F30, 2x 10 pF, 24 nH in series with XTAL_P.
- VDDA1/2 filter: 2.0 nH, 2.6 pF chip side, 3 pF supply side.
- EN 10K up + 1 uF. BOOT 10K up + 15 pF. USB 22R series, 5.1K CC, DF2B7ASL ESD.
- 3V3: SGM6029CYG buck, .47 uH, 1 A.

## 5 GHz path
Pin 48 -> 0R (R17) -> diplexer -> 0R -> U.FL, trace .1565 on F.Cu over In1 GND. All shunt pads DNP. PA tap point is R17, before the diplexer.

## Internal GPIO choice
GPIO27 and 28 are pulled up at reset: NEVER PA_EN. GPIO4 gets a pull-up after reset: not for active-high enables.
This report suggests PA_EN=26, LNA_EN=5, temp=6, PG=4. Research 4 suggests PA_EN=6, LNA_EN=5, CAN_TX=4, CAN_RX=3, ADC=2, fault=26.
CONFLICT to resolve at integration (CAN needs two pins).

## Area (mm2, between pad rows)
MCU core 54, USB 47, buttons/U.FL 25, power 18; largest free front rectangle 16.7.
