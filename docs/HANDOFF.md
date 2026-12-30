# Handoff, 2026-12-29 (read this first)

> **DONE 2026-12-30: 56 mm board installed. START HERE.**
> - `dopal-odpal-pcb/` holds the 56.0 x 17.78 mm board (from `handoff/layout3/stage4/`, U5 changed to PY25Q32HB-UXH-IR, 4 MB). 144 parts, 208 vias, all holes 0.30 mm or larger. DRC: only the 4 known J2 errors; netlist identical to the schematic; ERC 0. The older notes below about 50 mm and 64 mm boards and about v4 are history.
> - Order files: `fab/56mm/dopal-odpal-56mm-jlcpcb.zip`; 1:1 prints beside it. `fab/r0.1/` is OLD, do not order.
> - JLCPCB settings: 4 layers, 1.2 mm, ENIG, stackup JLC04121H-3313 with impedance control, vias tented, outer copper 1 oz, stencil for both sides.
> - Before ordering: 1:1 paper check with real parts, J2 first; confirm that J2, U6, U3, D4/D5 and F1 can be bought (bom.md).
> - First board: check crystal frequency (trim C56/C57), RF spectrum, PA and U5 temperature. Nothing was simulated in a field solver or measured.
> - Do not run "Update footprints from library": it would bring back the footprint silkscreen that was trimmed on the board.
> - Heavy jobs: nice -n 19, one at a time.


High-power 5.8 GHz test video transmitter node: ESP32-C5 + SE5004L PA (~1 W), XIAO-compatible, 50.0 x 17.78 mm, 4 layers, JLCPCB. Firmware base: https://github.com/zerowidth/c5-bench-vtx (commit 87d8aa4). Used by the user only indoors, in an empty underground car park.

## State
| Item | State |
|---|---|
| Schematic (4 sheets, 146 parts) | Done. ERC 0/0. Independently reviewed, fixes applied |
| Symbol and footprint library (`dopal-odpal-pcb/lib`) | Done |
| Board | **64.0 x 17.78 mm, fully routed, silkscreen done, in the real project.** 0 unconnected, matches the schematic, only the 4 known J2 errors. Not yet ordered; committed on branch layout-64mm |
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

> **WHERE WE ARE (2026-12-29, paused to move computers).** The real project holds v4: 64.0 x 17.78 mm, complete, every plated hole 0.30 mm or larger (user decision; JLCPCB charges extra for small holes when the via pad is under 0.45 mm). Checked in place: 0 unconnected, matches the schematic, ERC 0, only the 4 known J2 errors, 12 lib_footprint_mismatch notes from edited silkscreen (do NOT run "update footprints from library"). Details: handoff/layout2/v4/RESULT.md. Branch: layout-64mm.
> **Next: export the JLCPCB files** (Copperpour export_gerber, 11 layers including F.Paste and B.Paste, subtract_soldermask on, then zip) and 1:1 PDF prints. No fab files are in git; any fab/ folder on the old computer is outdated. Order settings: 4 layers, 1.2 mm, ENIG, JLC04121H-3313, impedance control, vias tented, stencil for both sides.
> Decided: U5 = PY25Q32HB-UXH-IR, 4 MB (drop-in, datasheet checked). Schematic and board still say PY25Q64HA-UXH-KR: change value and MPN when installing the 56 mm board. Hard-to-get parts: J2, U6, U3, D4/D5, F1 (bom.md). The user should do a 1:1 paper fit check, J2 first.

> **2026-12-30, user feedback on v4: works, but not refined, and it could be shorter.** Measured: 339 of 419 trace ends on pads are off-centre (247 near the edge), 107 traces at odd angles, 104 stubs under 0.2 mm, uneven part rows, scattered GND vias. The XIAO part (board x 150-162) is only 26-39 % full on the front. New layout under way in handoff/layout3/ (quality.py and density.py measure this). Do not make fab files from v4.

> **2026-12-30 user decision: no thermal reliefs on ground copper**, all GND pads solid.

> **2026-12-30 user decision: D3 (USB data ESD) and D7 (link connector ESD) are removed; D2 stays.** Done in the schematic and parts lists. The real board (v4) still has both parts; layout3 will not.

> **2026-12-30: layout3 replaces v4.** Placement accepted by the user (handoff/layout3/stage1/), length 56 mm. Clean routing in progress: handoff/layout3/stage2/ (PROGRESS.md, then RESULT.md). Rules: via-plan.md, via_check.py, quality.py. Afterwards: independent check, silkscreen, show the user, install in the real project with KiCad closed, fab files. Heavy jobs: nice -n 19, at most 2 at once, the user works on this PC.

## Next steps
1. Fab files, see above.
2. User: 1:1 paper fit check with real parts, J2 first (no maker drawing was found for it).
3. Settle the hard-to-get parts (bom.md): U5, J2, U6, U3, D4/D5, F1.
4. Heatsink: main bare land 14.35 x 12.25 mm, so not over 14 x 12 mm. Kapton dot or relief over the DET via at board (122.4, 99.42).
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
