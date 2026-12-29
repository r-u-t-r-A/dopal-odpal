# Notes: limits, first power-up and firmware

Last updated 2026-12-29, before the schematic was drawn. Nothing here has been measured yet.

## Never
- Never run the PA without an antenna or dummy load. The datasheet does not promise it survives that at full power.
- Never connect a 4S pack. Supported input: 2S or 3S LiPo, or 7-12.6 V DC. The cutoff does not reliably block 4S: below about 3.7 V per cell the board can start.
- Use a fused battery lead. The small fuse on the board may not safely stop a shorted LiPo.
- Never cable the 1 W output straight into a receiver. Use attenuators.

## First board: do these in order
1. Assemble one board WITHOUT the PA (U8, SE5004L).
2. Check 5 V and 3.3 V, USB flashing and the UART link.
3. C5 power: run it LOW (user requirement, continuous transmit). Levels below use the firmware README's estimated table.
   - The attenuator is 6 dB. Firmware default backoff 60 (~3 dBm) should give roughly 0.5 W, and about 46 should give 1 W.
   - DANGER: backoff below about 23 can exceed the PA's +6 dBm input limit. Clamp firmware to 38-80 BEFORE fitting the PA.
4. Check that PA enable turns off after the firmware stops toggling GPIO26 (calculated about 1.6 s, at most about 2.2 s).
5. Fit the PA, with heatsink, fan and a dummy load. Raise power gradually.
6. Measure output power, current, PA temperature and harmonics. 1 W is likely, not guaranteed: the weakest in-spec PA gives about 0.75 W.
7. Only then build more boards.

## Known limits of this board
- Transmit only. RX nodes are a separate project.
- No 2.4 GHz radio: that pin is terminated with a resistor. Boards talk over the UART cable only.
- One video channel per board.
- PA range is 5.15-5.85 GHz.
- Channels: three boards E4, F3, R6. Four boards E4, E1, B5, F6. Five is not practical (15 MHz spacing, signals are about 16 MHz wide).
- The PA runs only from the DC input. USB is for flashing and setup.
- Never feed more than 5.5 V into USB or the XIAO 5V pin. Above 6.5 V kills the 3.3 V regulator.
- XIAO 5V pin is about 4.6 V. A short on the XIAO 3V3 pin takes down the ESP32.

## Using several boards
- Power every connected board from the same DC supply. One unpowered board stops the UART link.
- Spread the antennas as far apart as practical, ideally 1 m or more.
- Heat is roughly 4-5 W per board: heatsink on each PA, one shared fan powered from the DC input.
- Use a low-voltage alarm on 3S packs. The board only cuts off near 6 V.
- U.FL: about 30 connections. Plug the pigtail in once, secure it, and connect at the SMA end. Check it is clicked in before power-up.
- Keep pigtails short: very roughly 0.5 dB per 10 cm at 5.8 GHz.

## Firmware changes needed
- Start with the transmitter OFF. The current firmware starts broadcasting at power-up.
- Toggle GPIO26 once per video frame to keep the PA on, from the frame loop and never from hardware PWM. Turn-on takes about 0.15 s. Turn-off after a stop takes about 1.6 s, so stop the C5's tone first.
- Turn the PA off before changing channel, stopping, or running a console command, because the carrier stays on during commands.
- REQUIRED before fitting the PA: limit the backoff setting to 38-80 everywhere, including the console, the web page and the value loaded from flash. Lower numbers are stronger and can destroy the PA. Above about 88 the signal also gets STRONGER again.
- GPIO6 reads the battery (pin voltage x 4.917), GPIO5 temperature, GPIO2 the PA's power detector. Use the detector to confirm the PA is on.
- Calibrate the battery reading once per board against a multimeter. It reads about 0 V on USB power alone.
- UART link: GPIO3 carries commands, GPIO4 carries replies. All transmitters on the link must be open-drain, including the host.
- Node numbers, addressed replies, commands under 128 bytes, about 70 ms apart.
- Host program: passes USB terminal commands to the addressed node.

## Soldering by hand
- The PA (U8) must be soldered to its centre pad: that joint carries nearly all its heat. The vias under it are open. After reflow, feed solder into them from the back until they are full, then wick the back flat so the heatsink sits flush.
- ESP32, PA, converter and eFuse have pads underneath: use paste and hot air or a hotplate, not only an iron. A stencil helps a lot.
- Check for shorts on VIN_PROT, +5V_PA, +5V_SYS and +3V3 to GND before the first power-up.
