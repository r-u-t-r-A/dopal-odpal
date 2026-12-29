# Handoff, 2026-12-29 (read this first)

High-power 5.8 GHz test video transmitter node: ESP32-C5 + SE5004L PA (~1 W), XIAO-compatible, 50.0 x 17.78 mm, 4 layers, JLCPCB. Firmware base: https://github.com/zerowidth/c5-bench-vtx (commit 87d8aa4). Used by the user only indoors, in an empty underground car park.

## State
| Item | State |
|---|---|
| Schematic (4 sheets, 146 parts) | Done. ERC 0/0. Independently reviewed, fixes applied |
| Symbol and footprint library (`dopal-odpal-pcb/lib`) | Done |
| Board | Stage 1 copper is ON the board and saved: RF path, PA, buck-boost, DC input, crystal, ESP32 RF supply, ground areas. Stage 2 (ordinary signals) not routed. See `handoff/layout/STATUS.md`, last two sections |
| Rest of routing, silkscreen labels, DRC, layout review | Not started |
| Exact part numbers for R, C, L5, D40, J3 | Not started |
| Manufacturing files | Not started |
| Firmware changes | Not started, not yet requested by the user |

## Which document to trust
1. `circuit-spec.md` and `circuit-spec-block-c.md`: the circuit, with a dated log at the end.
2. `layout-plan.md`: placement and rules. **Section 8 overrides the earlier sections** (JLCPCB, vias, silkscreen).
3. `notes-bringup-and-limits.md`: what never to do, first-board order, firmware needs.
4. `design-brief.md` and `research-*.md`: background. Partly superseded: no LNA, transmit only, PA enable is GPIO26, GPIO6 is battery sense, UART not CAN.

## User decisions
- Transmit only; RX nodes are a separate project. U.FL output. No 2.4 GHz. UART link with a host node.
- The ESP32 must run at LOW output power: it cannot transmit long at high power (hence the 6 dB pad).
- 52 mm board (approved 2026-12-29, was 50), heatsink on the underside of the tail, tall sockets or a short carrier.
- USB-C may stick out about 2 mm (plan: 1.6). Buttons C&K KXT321LHS.
- No reference designators on silkscreen. Full pinout labels instead: list at the end of layout-plan.md.
- Fab is JLCPCB. Resin-filled, capped vias under U8, not copper paste.

## Open
- User checks in JLCPCB's order form: is there a 1.2 mm, 4-layer stackup with 3313 prepreg (0.0994 mm)? If not, recalculate the 0.155 mm RF width. Also the price of filled vias.
- Freerouting is installed on the OLD computer through KiCad's Plugin and Content Manager. Install it the same way on the new one (needs Java). Under Flatpak pass its .jar path to Copperpour as jar_path: look under ~/.var/app/org.kicad.KiCad/data/kicad/10.0/3rdparty/plugins. Tested: works.
- 1 W continuous probably needs a larger heatsink than 14 mm (estimate).

## Next steps
1. Closed-board settings are DONE. The autorouter was tried on copies and fails around the ESP32: read 'Autorouter findings' in handoff/layout/STATUS.md. Re-place around U4 first. The user APPROVED growing the board from 50 to 52 mm (2026-12-29). The USB end and header stay; the far edge and the PA end move 2 mm away from USB. Not done on the board yet.
2. Check stage 1 (XTAL_N is ~7 mm against 3.6 planned; +5V_PA vias in the heatsink land must stay covered by mask). VBAT_F on In2 was checked: loss under 0.02 W, fine.
3. Stage 2: remaining signals, then silkscreen labels, DRC, independent layout review.
4. Part numbers, then JLCPCB files.

## Working rules
- Change KiCad files only through the Copperpour MCP tools. Board edits need the board open in the PCB Editor, and only the user can open it. One agent edits the board at a time.
- Keep the user's email out of requests to outside services. Send no Copperpour issue reports without the user's approval.

## Setting up another computer
1. Install KiCad 10 with the Copperpour plugin and connect it to Claude Code. Enable KiCad's API (Preferences > Plugins).
2. Only if KiCad is a Flatpak there: `handoff/host-config/` has the two launcher scripts and Copperpour's config.toml. They belong in `~/.local/share/kicad-flatpak-shim/bin` and `~/.config/copperpour/`. Fix the home path in config.toml, and recreate `share/kicad/` with links to the Flatpak library folders (symbols, footprints, 3dmodels, template tables under /var/lib/flatpak/runtime/org.kicad.KiCad.Library.*).
3. The libraries use project-relative paths and need no change.
4. Scripts in `handoff/` contain paths from the old computer.

`handoff/scratch/`: floorplan, review and netlist-check scripts, heat model. `handoff/backup-pre-layout/`: project before layout.
