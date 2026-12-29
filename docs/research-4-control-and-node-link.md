# Research 4: PA/LNA control and node link

Agent report, condensed 2026-12-29. Nothing was run on hardware.
[V] = read in source or datasheet. [I] = inference or arithmetic.
Line refs: FW = c5-bench-vtx main/cmd_scene.c; DS = ESP32-C5 datasheet v1.5; HDG = hardware design guidelines; TRM v1.1; IDF v6.1.

## Conclusions
1. T/R control: static PA_EN and LNA_EN GPIOs, on pins that could later carry ANT_SEL.
2. Node link: CAN on the C5 TWAI, daisy-chained, start at classic CAN 500 kbit/s.
3. One RF channel per board. No Wi-Fi/ESP-NOW/BLE during video.
4. PA default off: 10k pull-down on PA_EN, plus hardware interlock and heartbeat watchdog.

## TX/RX output
- [V] No documented TX-active/RX-active signal in gpio_sig_map.h. ANT_SEL0-15 are signals 138-153.
- [V] phy_ant_update() programs separate TX and RX antenna values. [I] So ANT_SEL may switch PA_EN/LNA_EN per packet (tx=ANT1, rx=ANT0, enabled_ant1=0b01, enabled_ant0=0b10). Lead/lag, idle level, ACK and CW-mode behaviour are UNKNOWN; scope before use.
- Video: static TX. Receive tests: static RX. RF-detect switching: fallback only.
- [V] SKY85747 (example FEM): PA_EN/LNA_EN 1/0 TX, 0/1 LNA, 0/0 bypass, 1/1 NOT supported; VIL max 0.4 V; control pins 3.6 V max. Prevent 1/1 in logic.

## Timing for the bus
- [V] Interrupts go off at FW:199 and on at FW:222; during a broadcast they stay off until a full console line arrives.
- [I] Frame 33.36 ms; C-code gap 63.6 us, about 54 us already used by sc_frame, so ~5 us spare. Bus polling must be register-level.
- [V] TWAI: 2 controllers, 128-word RX FIFO (21 frames of 8 bytes), 4 TX buffers. UART FIFO is 128 bytes.
- [V] LP core can reach TWAI, but IDF only supports LP IO/I2C/UART there. LP UART is fixed to GPIO4/5.

## Link hardware
- [V] TCAN3414 or TCAN3413, 3.3 V, SOT-23-8, STB has internal pull-up (standby until driven low). Pin 5 differs: SHDN on 3414, VIO on 3413.
- [I] 120 ohm at the two bus ends only (jumper), CAN ESD diode, two parallel 3-pin JST-SH (CANH, CANL, GND). Do not bus 5 V between boards.

## Proposed internal pins (all 11 XIAO D-pins stay free) [I]
| Function | GPIO | Note |
|---|---|---|
| PA_EN | 6 | input, no pull at reset; not a strap |
| LNA_EN | 5 | same |
| CAN_TX | 4 | weak pull-up = recessive. Never use for PA_EN |
| CAN_RX | 3 | strap only affects SDIO clock edges |
| Temp / PA detector ADC | 2 | ADC1_CH1; listed as strap, keep source high-impedance |
| Fault / power-good in | 26 | strap, only matters if GPIO28 low at boot |

Costs the JTAG pads and Seeed's battery sensing. USB-JTAG remains.

## Radio link when video is off
- [V] Separate RF pins: ANT_2G = pin 42, ANT_5G = pin 48. A 5 GHz front end does not block 2.4 GHz.
- [I] Best: ESP-NOW on 2.4 GHz with its own match and antenna. Assume a reboot between video and network modes.

## Firmware hook points
| Need | Location |
|---|---|
| Force PA/LNA off first | main.c:13 |
| Broadcast defaults on; change to off | FW:233, NVS override FW:246 |
| PA on + warm-up | after FW:313 and 317, before play() at 318 |
| PA off before retune/stop | before FW:312 and FW:304 |
| Foreground scene | on after FW:416, off before FW:418 |
| Before software restart | FW:89 |
| Per-frame fault/heartbeat | FW:216-219 |
| Slow checks (temp, ADC) | FW:301, FW:319-321 |

- [V] Tone stays on while a console command runs (FW:322-332): PA would send bare carrier.
- [V] Both watchdogs are disabled, so a hang leaves the PA on. [I] Needs hardware: PA_EN = GPIO AND 5V power-good AND thermistor OK AND heartbeat OK (timeout well above 33 ms).
- [V] Backoff above ~88 gives a STRONGER tone. Clamp is at FW:394; the NVS value (FW:248) is not clamped.
- [V] SKY85747 max TX input +10 dBm, gain >32 dB; C5 can deliver ~18 dBm. Attenuator pad is mandatory.

## Co-location [I unless marked]
- Occupied bandwidth ~16 MHz (Carson); not measured.
- 30 dBm, 0 dBi, free space: -18 dBm at 1 m, -24 at 2 m, -38 at 10 m. Bypass the LNA below ~2 m.
- Three nodes: R1, R2, R4. Four nodes: E4, A8, A2, E5 (5645, 5725, 5845, 5885). Avoid even spacing such as R1/R2/R3.
- [V] C5 specified 5180-5885 MHz. Avoid R8, E6, E7, E8.
- TX antennas at least 1 m apart. Never key the PA without a load; never cable 30 dBm into a receiver.

## Open, needs hardware
ANT_SEL timing; spare time in the gap with TWAI polling; jitter from LP core/DMA; librftest to Wi-Fi handover without reboot; real bandwidth and spurs after the PA.
