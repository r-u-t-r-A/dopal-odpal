# Layout stage 1 status (2026-12-29, stopped early)

Offset: board = plan + (160, 100) mm. Scripts use the plan frame, y down. Outline board x 120.54..170.54, y 91.11..108.89.

## On the saved board (all through Copperpour)
- 146 parts placed exactly per plan (script: 0 mismatches), 4 copper layers, outline, title block, 9 net classes (no nets assigned).
- References and values on Fab layers; only J1 + and - remain as silkscreen text (script).
- Custom rules in dopal-odpal-pcb.kicad_dru (hole to copper 0.20). U8: 25 vias at 0.30 mm drill, 0.208 mm hole to hole.
- lib/dopal.pretty edited: J2 courtyard y +/-6.10; SE5004L via drill 0.25 -> 0.30.
- NO tracks, vias, zones or keepouts, and none of the part shifts below.

## Only in scripts (not on the board)
- design.py: part shifts, 21 zones, J6 keepout, tracks, hand-placed vias. build.py: applies them to a scratch copy and adds automatic GND vias.
- Result: scratch-board/w.kicad_pcb (135 track segments, 186 vias). copper.json holds tracks and vias; moves.json holds shifts in BOARD coordinates.
- Covers RF line, U8, buck-boost, DC input, crystal, U4 RF supply/decoupling, and +5V_PA to U8's lower pins (a stage 2 net, moved up because it sets the In2 split).
- Ring vias, 2.8-5.5 mm from U8: 32 on the last run.

## Run
1. Fix the paths, then `bash chk.sh` (about 17 s: build, fill, CLI DRC, dump), `bash plots.sh`, `python3 gnd.py`, `python3 isl.py w/b.json`. Needs a w/ folder beside the scripts.
2. build.py reads the project board and writes only w/. Never copy w.kicad_pcb over the project board.

## Paths to change on another computer
- env.sh: kicad-cli shim, LB, LD, flatpak. build.py: sys.path, LD, SRC. chk.sh, plots.sh, gnd.py: the /tmp/claude-1000/... folder.
- cmp.py: L and S (S = scratch-board/fit.kicad_pcb). plot.py, dump.py, isl.py, silk.py take arguments.

## Part shifts (dx, dy in mm)
R2 -0.30,0 | R4 +0.07,+0.87 | C1 +0.10,+0.90 | R5 0,-0.20 | R1 0,+0.20 | C6 C7 C8 +0.06,0 | C47 C48 -0.20,0
L40 -0.20,0 and turned 180 | R41 R26 -0.20,0 | R8 +0.25,0 | C33 0,+0.07
C2 +2.55,-4.55 (large: clears VIN_PROT on the back) | R3 to plan (-38.09,-1.95), turned horizontal (large)

## Open problems
- Last scratch DRC: EN_5V to U2 pin 15 is 0.130 mm (rule 0.15): the point (-29.75,-1.34) in design.py must move down slightly.
- Two GND fill pieces without a via: front near (-36.3,-2.0) (C1.2 pad), back near (-38.3,-5.7) (R1.2 pad).
- J2 pads A1, A12, B1, B12 to its locating holes: 0.1834 mm. In the footprint; leave.
- +3V3 vias at U4 end in nothing until stage 2 (7 warnings).
- VBAT_F runs on In2 alone for about 7 mm (15 um copper), against the plan's "parallel only" rule. Not measured at 2.5 A.
- +5V_PA vias pass through the heatsink land at x -25.42, -21.13, -17.7. The mask opening must leave them covered.
- Heatsink mask opening: not made. import_svg_logo on B.Mask is an untested idea.
- XTAL_N is about 7 mm (plan 3.6) so C41/C42 can reach U4 pins 1 and 3 directly.
- Not done: critical-item proof, layer images, silkscreen label fit, ESP32 fan-out / 52 mm verdict.
- Need the board CLOSED: stackup (prepreg 0.0994 Dk 4.1, inner 0.0152, core 0.865 Dk 4.6, mask Dk 3.8), Board Setup minima, net-to-class.
- J5, D7, U3 cannot be moved or flipped by the tools until the board is reopened.

## Update 12:55
- Part shifts (moves.json) ARE NOW APPLIED on the real board and saved. Do not apply them again: always use build.py --live from now on.
- J6 keepout and all 21 zones ARE NOW on the real board and saved. Only tracks and vias remain: build.py --live, then plan_routed_board_import and apply_copper.
- EN_5V clearance fixed in design.py. VBAT_F on In2 is fine: about 1-3 mOhm, under 0.02 W at 2.5 A.

## STAGE 1 COPPER IS ON THE REAL BOARD (saved)
135 tracks, 186 vias, 21 zones, J6 keepout. Everything above that says otherwise is history. Do not rerun build.py or the import.

## Next step
1. Stage 2 signals: about 56 nets plus the rest of +3V3 and +5V_PA. Freerouting is an option; lock stage 1 copper first.
2. Connect the two GND fill pieces at C1 pad 2 and R1 pad 2.
3. Heatsink mask opening, silkscreen labels, review of stage 1 (RF, XTAL_N length ~7 mm).
4. Board closed: stackup, Board Setup minimums, net-to-class.
- Stage 1 tracks and vias are LOCKED on the board (321 items), ready for the Freerouting export (export_specctra_dsn, then route_specctra_dsn with the jar_path, then plan_specctra_ses_import).
- Before that, with KiCad closed: the Default net class still has 0.2 mm tracks and 0.6/0.3 vias. Set 0.15 mm and 0.45/0.2 per layout-plan.md section 4 and assign nets to classes, or the autorouter will not fit around U4.
- DONE with KiCad closed: stackup (1.184 mm, 3313), Default class 0.15 / via 0.45/0.2 / clearance 0.15, Board Setup minimums, classes for +3V3, +5V_SYS, VBUS, SW_3V3 and the four USB nets.
- Not assigned on purpose: +5V_PA, VBAT_*, VIN_PROT, L1_SW, L2_SW (2 mm classes, already poured; the autorouter would fail on them). The remaining +5V_PA links (U7, D5, R8, R17): D5 needs at least 0.4 mm by hand.
- NEXT: user opens the board in the PCB Editor, then the Freerouting export.
- Freerouting trial (2026-12-29, on a copy): current sizes (0.15/0.15, via 0.45) stall at 42 of ~130 connections unrouted after 8 passes. Method that works: pcbnew.ExportSpecctraDSN on a copy inside the Flatpak (the Copperpour export refuses U1's custom pads), set In1.Cu to type power in the DSN, run the jar with --gui.enabled=false -de/-do -mp, about 40 s per pass. NOTHING from it is on the board. Next idea: 0.12 mm traces and gaps (JLCPCB allows 0.09), then ImportSpecctraSES into the copy and plan_routed_board_import.

## Autorouter findings (2026-12-29, copies only, real board untouched)
| Trial | Router's unrouted count |
|---|---|
| 0.15 mm traces and gaps, 8 passes | 42 (best) |
| 0.12 mm, 2 passes | 44 |
| 0.15 mm without 39 GND vias, 1 pass | 49 (51 with them), but shorts appear |
| 0.10 mm everywhere, 1 pass | 37 |
- Nearly all failures are at U4: flash (SPIQ, SPIHD, SPICLK, SPID, CS0), USB, GPIO0/1/7/8/9/10/12/23/24/25, EN, BOOT. The tail mostly routes.
- So trace width, GND vias and pass count are not the main limit. The likely cause is placement: parts stand 0.3-1.6 mm from U4's pads on all four sides (U5, C54, D40 / C41-C44, C58, L41 / C47, C49, C51, C53, C60, C70, L40 / C45, R10), and stage 1 supply traces fill the gap. Not proven; a person may route more than the autorouter.
- NEXT: re-place around U4 with escape channels. Extra length only helps if it is used to move non-critical parts (D40, C60, R45, buttons, back-side R/C) out of the XIAO part. Decoupling, crystal and L41 must stay close. Route flash and USB by hand first, then the GPIOs, then the autorouter for the rest.
- Files: freerouting/ (r1.dsn = current sizes, r4.dsn/.ses = 0.10 mm trial, scripts).

## Growing to 52 mm: method (approved, NOT started)
- Split line plan x about -15.9 (board x 144.1). Only ONE stage 1 track crosses it: /pa_rf/RF_M2. Everything left of it can slide -2.0 mm in x as one rigid block: parts, tracks, vias, zones, J6 keepout.
- Zones GND_F/IN1/IN2/B span the whole board: do not slide them, replace them with x 118.84..170.24.
- Tool: mcp__copperpour__transform_pcb_items (references + uuids, offset, dry run first, one undo step). It refuses locked items: unlock with set_routing_lock first, relock afterwards. The UUID list is long (~300) and must be sent twice, so do this with a fresh token budget.
- Then replace_board_outline: left edge x 120.54 -> 118.54, same corner radii (1.0 left, 1.905 USB). Lengthen RF_M2 by 2 mm, keep y = 1.6 and its GND stitching. Refill, save, DRC, compare with the 4 known errors.
- Design the new placement around U4 on a scratch copy BEFORE sliding, so parts move only once. Freed strip: plan x -17.9 to -15.9.
