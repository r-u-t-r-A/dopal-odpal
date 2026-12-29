# Block C: ESP32-C5 core, explicit netlist (rev 0.1)

Checked against the ESP32-C5 datasheet v1.5, hardware guide and Seeed V1.1 files. Not simulated or measured.

U4 = ESP32-C5HR8 (QFN48 6x6, 8 MB in-package PSRAM on pins 25, 27, 28, 30-32, no flash). Pin 25 must have no connection.

| Pin | Net | Pin | Net | Pin | Net |
|---|---|---|---|---|---|
| 1 VDDA6 | +3V3 | 18 GPIO9 | GPIO9 | 35 GPIO25 | GPIO25 |
| 2 GND | GND | 19 GPIO10 | GPIO10 | 36 GPIO26 | PA_HB |
| 3 VDDA7 | +3V3 | 20 U0TXD | U0TXD | 37 GPIO27 | LED_N |
| 4 XTAL_N | XTAL_N | 21 U0RXD | GPIO12 | 38 GPIO28 | BOOT |
| 5 XTAL_P | XTAL_P_U | 22 GPIO13 | USB_DM | 39 VDDPST3 | +3V3 |
| 6 VDDA8 | +3V3 | 23 GPIO14 | USB_DP | 40 VDDA1 | VDDA_RF |
| 7 CHIP_PU | EN | 24 VDDPST2 | +3V3 | 41 VDDA2 | VDDA_RF |
| 8 VDDPST1 | +3V3 | 25 SPICS1 | NC | 42 ANT_2G | ANT_2G |
| 9 GPIO0 | GPIO0 | 26 SPICS0 | SPICS0 | 43 GND | GND |
| 10 GPIO1 | GPIO1 | 27 SPIQ | SPIQ | 44 VDDA3 | +3V3 |
| 11 GPIO2 | DET_ADC | 28 SPIWP | SPIWP | 45 VDDA4 | +3V3 |
| 12 GPIO3 | LINK_CMD_MCU | 29 VDD_SPI | VDD_SPI | 46 VDDA5 | +3V3 |
| 13 GPIO4 | LINK_RSP_MCU | 30 SPIHD | SPIHD | 47 GND | GND |
| 14 GPIO5 | NTC_ADC | 31 SPICLK | SPICLK | 48 ANT_5G | RF_C5 |
| 15 GPIO6 | VBAT_ADC | 32 SPID | SPID | 49 EP | GND (>= 9 vias) |
| 16 GPIO7 | GPIO7 | 33 GPIO23 | GPIO23 | | |
| 17 GPIO8 | GPIO8 | 34 GPIO24 | GPIO24 | | |

VDD_SPI is an output. Never tie it to +3V3.

U5 = PY25Q64HA-UXH-KR (105 C grade): 1 SPICS0, 2 SPIQ, 3 SPIWP, 4 GND, 5 SPID, 6 SPICLK, 7 SPIHD, 8 VDD_SPI.
Y1 = SCTF SX0B48.000F0810F30: 1 XTAL_N, 2 GND, 3 XTAL_P_Y, 4 GND.

| Ref | Value | Connection | Note |
|---|---|---|---|
| C40 | 10u 10V 0402 | +3V3 - GND | pins 1, 3 |
| C41 | 0.8p C0G 0201 | +3V3 - GND | pins 1, 3 |
| C42 | 0.3p C0G 0201 | +3V3 - GND | pins 1, 3 |
| C43 | 1u 6.3V 0201 | +3V3 - GND | pin 6 |
| C44 | 1u 6.3V 0201 | +3V3 - GND | pin 8 |
| C45 | 100n 10V 0201 | +3V3 - GND | pin 24 |
| C46 | 100n 10V 0201 | +3V3 - GND | pin 39 |
| C47 | 2.6p C0G 0201 | VDDA_RF - GND | chip side of L40 |
| L40 | 2.0n 600mA 0201 LQP03HQ2N0B02D | +3V3 - VDDA_RF | |
| C48 | 3.0p C0G 0201 | +3V3 - GND | supply side of L40 |
| C49 | 100n 10V 0201 | +3V3 - GND | supply side of L40 |
| C50 | 10u 10V 0402 | +3V3 - GND | supply side of L40 |
| C51 | 100n 10V 0201 | +3V3 - GND | pins 44, 45 |
| C52 | 10n 16V 0201 | +3V3 - GND | pins 44, 45 |
| C53 | 1u 6.3V 0201 | +3V3 - GND | pin 46 |
| C54 | 1u 6.3V 0201 | VDD_SPI - GND | pin 29 |
| C55 | 100n 10V 0201 | VDD_SPI - GND | U5 pin 8 |
| C56 | 10p C0G 0201 | XTAL_N - GND | |
| C57 | 10p C0G 0201 | XTAL_P_Y - GND | |
| L41 | 24n 0201 LQP03HQ24NH02D | XTAL_P_U - XTAL_P_Y | close to U4 |
| R40 | 10k | +3V3 - EN | |
| C58 | 1u 6.3V 0201 | EN - GND | |
| SW1 | TD-1183SN-A3N-D1R | EN - GND | reset |
| R41 | 10k | +3V3 - BOOT | |
| C59 | 15p DNP | BOOT - GND | |
| SW2 | TD-1183SN-A3N-D1R | BOOT - GND | boot |
| R42 | 1.5k | +3V3 - LED_A | |
| D40 | yellow 0402 LED | A LED_A, K LED_N | |
| R43 | 499R | U0TXD - GPIO11_HDR | J3 pin 7 |
| R44 | 10k DNP | VDD_SPI - SPICS0 | |
| C60 | 10p C0G 0402 | ANT_2G - ANT2G_T | |
| R45 | 49.9R 1% >= 0.1 W | ANT2G_T - GND | 2.4 GHz terminated, not usable |
| C61 | 10u 10V 0402 | +3V3 - GND | supply entry |
