# Layout 2 result (scratch board, 2026-12-29)

**64.0 x 17.78 mm, 4 layers, fully routed. 0 unconnected items. All 0201 parts are now 0402.**
Nothing in the real project was changed. Coordinates in the JSON files are board coordinates (plan = board - (160, 100)).

## DRC (kicad-cli, zones refilled, all severities)
- 0 errors from routing. 4 hole-clearance items (0.183 mm, limit 0.20), all inside J2's own footprint: leave.
- 10 silkscreen warnings (pin 1 dots and outlines close to pads or the edge). No courtyard overlaps.
- Pad nets compared by script with the original board: 439 pads, no difference.
- DRC opened from this folder also lists "library not found" notes, because the project libraries are not here.

## What changed from the real board
- Outline: far edge moves 14.0 mm out (plan x -53.46). USB end, width, J2 and J3 did not move. The tail moved 13.0 mm;
  Q1, R1, C3, D8 use the extra 1.0 mm so that Q1's vias sit beside its pads.
- 0201 to 0402 (19 parts): C41-C49, C51-C58, L40, L41. None had to stay 0201.
- Board side: 24 parts on the back, only TP2 of them in the XIAO part. The 3V3 buck, USB parts and CC resistors are on the front.
- U4 is at plan (-15, 0), 90 deg. U5 is straight above it: all flash traces on the front, no vias, 2.3 to 8.6 mm.
- Bare heatsink land on the back: about 225 mm2 (was 204 planned). Main part 14.6 x 13.4 mm, plus 4.3 x 8.0 mm at the lower right.
  The mask opening is a polygon on B.Mask (in outline.json).

## Checks
| Item | Result |
|---|---|
| RF line | 0.155 mm on F.Cu, no vias. U4 to U8 about 16.5 mm, about 1 mm longer than in the 52 mm version |
| In1 under RF | Solid. One via clearance hole starts 0.4 mm beside RF_M1 at plan (-22.65, 2.6); nothing under the trace |
| Traces on In1 / copper in J6 keepout | none / none |
| Vias in small-part pads | none (script, hole to pad). Only U4 and U8 exposed pads have them |
| U8 vias | 25 x 0.30 mm, front inside the pad, back open through the mask opening |
| Crystal | XTAL_N about 4.6 mm to Y1 plus 1.25 mm to C56. XTAL_P 1.1 mm to L41, then 3.6 mm in total to Y1 and C57 |
| USB | 0.14 mm pair, no vias, about 16.4 and 16.1 mm (0.35 mm apart) |
| Trace / space | 0.15 / 0.15 mm; 0.10 mm traces and space in the U4 area, 0.12 mm flash traces |
| Vias | 420: 0.45/0.2 or larger; 22 are 0.4/0.2, all in the U4 area |
| Gap between parts | courtyards clear; tightest pads 0.32 mm (R73-R35), most rows 0.35 mm, not the 0.4 mm asked for |

| Net | Narrowest main path | Vias |
|---|---|---|
| VBAT_IN, VBAT_F, VBAT_P, VIN_PROT | pours on F, In2, B | 0, 17, 5, 8 |
| L1_SW, L2_SW, SW_3V3 | front pours | 0 |
| +5V_PA | pours; 0.6 mm front strip to U8 pins 18-20; 0.5 mm to D5 and U7 | 16 (U7 has one) |
| +5V_SYS | 0.8 mm on B | 6 |
| VBUS | pours, about 0.8 mm front, 1.4 mm back | 4 |
| +3V3 | In2 pour under U4; 0.15-0.3 mm only at the pins; 0.25 mm to tail parts | 21 |

## Weak points
1. +5V_PA vias of C36 and C37 and the DET via lie inside the heatsink area, under mask, in notches of the opening.
   The heatsink must not press on them bare: use insulating thermal pad or tape there. A thin mask web (0.1 mm) leads to the DET via.
2. U8 pins 18-20 get +5V from C36 through a front strip about 6 mm long. I removed four live vias from the middle of the land for this.
3. DET_ADC takes a long path (front, B, In2). C38 filters it at the U4 end.
4. DET_ADC crosses once below the RF line (RF_M2, before the PA) on In2, with solid In1 between.
5. RF values at U4 (C41, C42, C47, C48, L40) were chosen for 0201. 0402 parts have more parasitics: check on the first board.
6. L40 and L41 still carry Murata LQP03 part numbers, which are 0201. New 0402 part numbers are needed; check every converted capacitor too.
7. 64.0 mm is the only long version I tried. It routed with several router seeds, so a little shorter may work. Not tested.

## Hardest to solder or inspect by hand
U8 (pads under the body, exposed pad), U4 (48 pads at 0.4 mm, exposed pad), U5, U1, U2, U6 and Q1 (no visible leads),
J2 (0.5 mm pads, shell legs), Y1, D3 and D7 (0.5 mm pitch), FL1. The capacitors left of U4 stand in two tight columns: fit U4 first.
R27/R28 next to D7 are close to J5: fit them before J5.

## Not verified
- No thermal, impedance or signal simulation. No silkscreen labels placed; room for them was not measured.
- Pin 1: pad numbers and nets match, rotations were not checked against part drawings again.
- Part heights were not measured; L2, C14, C15 are on the front, so the XIAO part's back holds only TP2.
- Schematic parity: the schematic must have the 0402 footprints first.

## Transfer list, in this order
1. Schematic: 19 footprints to 0402, new part numbers. Update the board from it.
2. Delete all tracks, vias and zones on the real board. Outline from `outline.json` (`edge_cuts`).
3. Placement, rotation and side from `placements.json` (146 parts).
4. Rules: `final.kicad_dru`. Then the rule areas from `zones.json` (J6_KEEPOUT, U4_FANOUT, FLASH_FANOUT): the rules use their names.
5. Tracks (755) and vias (420) from `copper.json`. Expected numbers per net are in `copper_counts.json`.
6. Zones from `zones.json` (27 copper zones). Refill.
7. Mask opening on B.Mask from `outline.json` (`back_mask_openings`).
8. DRC: expect 0 unconnected and the 4 J2 items.
`scripts/` holds the generator (place3.py, d3.py, prob.py, rt.c, asm.py, verify.py); d3a, place.py and d2.py are older versions.
