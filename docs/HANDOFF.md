# Handoff, 2026-12-29 (read this first)

High-power 5.8 GHz test video transmitter node: ESP32-C5 + SE5004L PA (~1 W), XIAO-compatible, 50.0 x 17.78 mm, 4 layers, JLCPCB. Firmware base: https://github.com/zerowidth/c5-bench-vtx (commit 87d8aa4). Used by the user only indoors, in an empty underground car park.

## State
| Item | State |
|---|---|
| Schematic (4 sheets, 146 parts) | Done. ERC 0/0. Independently reviewed, fixes applied |
| Symbol and footprint library (`dopal-odpal-pcb/lib`) | Done |
| Board | **64.0 x 17.78 mm, fully routed, silkscreen done, in the real project.** 0 unconnected, matches the schematic, only the 4 known J2 errors. Not yet ordered; not committed |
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
- 64 mm board (user allows up to 72 for 0402 parts and easy hand soldering), heatsink on the underside of the tail, tall sockets or a short carrier.
- USB-C may stick out about 2 mm (plan: 1.6). Buttons C&K KXT321LHS.
- No reference designators on silkscreen. Full pinout labels instead: list at the end of layout-plan.md.
- Fab is JLCPCB, bare boards only. **4 layers, unfilled vias, user solders by hand** (2026-12-29; JLCPCB has suspended resin fill on 4 layers). U8's vias stay open so solder can be fed in from the back. Stackup JLC04121H-3313 confirmed to exist at 1.2 mm.
- Parts: `bom.md`. Hand soldering means any distributor will do, so JLCPCB stock no longer blocks a part.

## Open
- Freerouting is installed on the OLD computer through KiCad's Plugin and Content Manager. Install it the same way on the new one (needs Java). Under Flatpak pass its .jar path to Copperpour as jar_path: look under ~/.var/app/org.kicad.KiCad/data/kicad/10.0/3rdparty/plugins. Tested: works.
- 1 W continuous probably needs a larger heatsink than 14 mm (estimate).

## Next steps
1. **Release candidate: handoff/layout2/v3/final.kicad_pcb** (v2 layout + silkscreen + new L40/L41 data). 64 x 17.78 mm. Checks 2026-12-29: 0 unconnected, only the 4 J2 errors, 12 lib_footprint_mismatch notes from edited silkscreen (do NOT run "update footprints from library"). v2/RESULT.md explains the layout.
2. DONE 2026-12-29 with the user's OK: v3 is now the real board (kicad_pcb and kicad_dru). The old 50 mm version is in git (b3f3367).
3. Heatsink: main land 14.35 x 12.25 mm (board x 116.2-130.55, y 95.5-107.75) plus 4.35 x 7.25 mm. Not over 14 x 12 mm. Kapton dot or relief over the DET via at (122.4, 99.42). TP5 (VREF_PA) is 0.62 mm from the land.
4. Re-choose the 17 converted capacitors in 0402 (bom.md), then JLCPCB Gerbers and a stencil.
5. Open question: GPIO7 has no pull resistor (selects the JTAG source at boot); check against Espressif's documents.
6. Firmware changes (see notes), if the user wants them.

## Working rules
- Change KiCad files only through the Copperpour MCP tools. Board edits need the board open in the PCB Editor, and only the user can open it. One agent edits the board at a time.
- Keep the user's email out of requests to outside services. Send no Copperpour issue reports without the user's approval.

## Setting up another computer
1. Install KiCad 10 with the Copperpour plugin and connect it to Claude Code. Enable KiCad's API (Preferences > Plugins).
2. Only if KiCad is a Flatpak there: `handoff/host-config/` has the two launcher scripts and Copperpour's config.toml. They belong in `~/.local/share/kicad-flatpak-shim/bin` and `~/.config/copperpour/`. Fix the home path in config.toml, and recreate `share/kicad/` with links to the Flatpak library folders (symbols, footprints, 3dmodels, template tables under /var/lib/flatpak/runtime/org.kicad.KiCad.Library.*).
3. The libraries use project-relative paths and need no change.
4. Scripts in `handoff/` contain paths from the old computer.

`handoff/scratch/`: floorplan, review and netlist-check scripts, heat model. `handoff/backup-pre-layout/`: project before layout.
