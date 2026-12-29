# ESP32-C5 5.8 GHz test VTX node: design brief

**Early background. For the current state read HANDOFF.md first.**
KiCad project: `dopal-odpal-pcb/` (blank, KiCad 10.0.9 Flatpak).

## Requirements (from the user)
- Bench/range-test video transmitter based on https://github.com/zerowidth/c5-bench-vtx
- Used only indoors, in an empty underground car park the user has access to
- ESP32-C5, like the Seeed XIAO ESP32-C5
- Robust power input, TPS63070 buck-boost to 5 V preferred
- About 1 W PA plus LNA
- Several boards act as nodes: each transmits on its own channel, and they communicate with each other
- Pinout and header geometry match the XIAO, so it plugs into XIAO carriers
- Same width as a XIAO (17.8 mm), longer than a XIAO, components allowed on both sides

## Verified from the firmware source
- One radio, so one video channel per board
- Interrupts are off for whole frames; the console is polled between frames
- Firmware starts broadcasting at power-up
- PHY power backoff 0..80; the README estimates ~18 dBm at 0 and ~3 dBm at the default 60 (not measured)

## Proposed by Claude, not yet confirmed
- PA enable held off in hardware until firmware asserts it
- Extra length goes past the antenna end; XIAO pins keep standard positions
- No tall parts under the XIAO section; bare copper under the PA for a heatsink
- Wired link between nodes while transmitting (being checked)

## Research in progress
1. PA/LNA/switch selection
2. TPS63070 stage, protection, 3.3 V rail
3. XIAO ESP32-C5 geometry and reference schematic
4. TX/RX control and node link

## Tooling
- Copperpour (KiCad plugin, MCP server); the user reports it connected to Claude Code, restart pending
- KiCad is a Flatpak: `flatpak run --command=kicad-cli org.kicad.KiCad`

## Decision 2026-12-29: node link is UART with a host node (user)
Replaces the CAN recommendation in research-4. User is willing to add an extra "host" node that configures the rest.

Proposed implementation (Claude, not yet confirmed):
- Host is the same PCB (or any ESP32-C5/USB-UART adapter), connected to the PC by USB, not sending video
- HOST_TX drives every node's RX; all node TX pins are open-drain onto one shared line with a pull-up to HOST_RX; plus GND
- Only the host starts traffic. Each command carries a node ID; only the addressed node replies
- Use UART1 on internal pins (NODE_TX = GPIO4, NODE_RX = GPIO3), not UART0/D6: the boot ROM prints on U0TXD and would collide on a shared line. D6/D7 stay free
- Commands under 128 bytes (UART FIFO), one at a time, spaced over 2 video frames (~67 ms), since nodes poll only between frames
- Series resistors and ESD protection on the connector
- Remaining pins as research-4: PA_EN = 6, LNA_EN = 5, ADC = 2, fault = 26
- Firmware work needed: UART polling in the frame gap, node IDs, host USB-to-UART bridge
- OPEN: cable length. Plain 3.3 V UART for a few metres; RS-485 transceiver (same UART firmware) for longer runs

## Decision 2026-12-29: node spacing and cooling (user)
- Nodes sit a few centimetres apart, relatively compact assembly. A fan is acceptable.
- Closes the cable question: plain 3.3 V UART, no RS-485.

Consequences (Claude; estimates, not measured):
- Coupling: free-space path loss at 5.8 GHz is ~22 dB at 5 cm (near field, so indicative only). A 30 dBm neighbour arrives at about +8 dBm. Compare SKY85747 LNA input P1dB 0 dBm typ.
- So a node in the cluster cannot usefully receive 5 GHz while a neighbour transmits, and the LNA could be damaged. Default LNA_EN off; check the chosen part's absolute max RX input. Receivers under test go metres away.
- Transmitters that close intermodulate in each other's PAs. Use coax to antennas spaced as far apart as practical, and an unevenly spaced channel plan (E4, A8, A2, E5 for four nodes).
- Heat: ~4-5 W per board from the PA at 1 W out, so ~16-20 W for four. Needs a heatsink on each PA section plus a shared fan. Thermal cutoff stays, in case the fan stops.
- Fan supply: one shared fan powered from the DC input side, not from a node's 5 V rail (only ~0.3 A spare).
- Link connector: 3-pin, short jumper or cable between boards.

## Research status
Done and saved: 2 (power), 3 (XIAO reference), 4 (control and link). Pending: 1 (PA/LNA).

## Decision 2026-12-29: PA/LNA branch rule (user)
- If a combo FEM (PA+LNA+switch) meets the power target: use it.
- If research lands on a dedicated PA chip: this board is TRANSMIT ONLY. No LNA, no T/R switch. RX nodes become a separate project.
- In the TX-only case LNA_EN (GPIO5) is freed.
- Not answered yet: whether ~0.7 W from a combo is acceptable instead of 1 W.

## Status 2026-12-29: research complete, all four reports saved. NEXT: schematic via Copperpour
- RF outcome: SE5004L-R dedicated PA, so the board is TRANSMIT ONLY (user's rule). See research-1.
- Dropped: LNA, T/R switches, LNA_EN, CAN transceiver.
- Pins: PA_EN = GPIO6, NODE_TX = GPIO4, NODE_RX = GPIO3, ADC (temp / PA detector) = GPIO2, fault = GPIO26. A second ADC input is needed if both temp and detector are used (GPIO5 = no ADC per reports; check).
- PA enable: GPIO6 AND PG_5V (AND gate) -> TPS7A20285 EN -> 2.85 V VREF. Off by default.
- Channel plans inside the PA's 5.85 GHz spec (computed: spacing and 3rd-order products): 3 nodes E4/F3/R6 (5645/5780/5843, 60+ MHz clear); 4 nodes E4/E1/B5/F6 (5645/5705/5809/5840, 29+ MHz clear). Supersedes E4/A8/A2/E5, since E5 (5885) is outside the PA spec.
- First actions after restart: check Copperpour responds; verify its kicad-cli path under Flatpak; capture schematic; ERC; then layout.
- Still open: heartbeat watchdog circuit, thermal cutoff circuit, USB-C overhang, eFuse count vs area, connector type (U.FL or SMA), board length.

## Decision 2026-12-29: antenna connector is U.FL (user)
- Used with a common U.FL to SMA pigtail. Closes the connector question.
- Seeed's part: Hirose U.FL-R-SMT-1 (footprint in reference/seeed-xiao-esp32c5). Clear copper on all layers under it per Espressif's guide.
- Layout: place at the far end of the PA section, leave room for a cable hold-down (glue or tie).
- Check the connector's power rating at 5.8 GHz in its datasheet before release (not verified).
- Pigtail loss is after the PA and not in the research-1 budget. Keep it short.
