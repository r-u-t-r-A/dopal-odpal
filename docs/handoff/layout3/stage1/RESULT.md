# Layout 3, stage 1: placement (2026-12-30)

**54.0 x 17.78 mm (v4: 64.0 mm). Placement only: no traces, vias, power pours or silkscreen text yet.** The real project was not touched.
Pictures: `top.png`, `bottom.png` (bottom seen from below); `top-refs.png`, `bottom-refs.png` with part names, both seen from the top.
Coordinates are plan (board = plan + (160, 100)).

## Lengths tried
Trial = automatic router on a 0.05 mm grid, with v4's power copper at the tail kept. "Open" = connections left in the best run.

| Length | Fits | Best trial | Judgement |
|---|---|---|---|
| 52 mm | Only with 5 more parts on the back and no spare room | 6 open (12 runs) | Not credible |
| **54 mm** | Yes, courtyards clear | **0 open** (1 of 6 runs; the others left 8-13) | Recommended. Routes, but tight |
| 56 mm | Yes | 0 open (1 of 12 runs; next best 1) | More margin |
| 58 mm | Yes | 2 open (12 runs) | No better than 56 mm in this test |

The 52, 56 and 58 mm runs used earlier versions of the placement, so small differences between lengths mean little.
The trial shows that a route exists. It does not meet the finish rules of stage 2 and does not include stitching vias.

## Checks on the delivered board
- KiCad DRC: no courtyard overlaps; the 4 known J2 hole items; 11 footprint/library difference notes; 1 silkscreen overlap; 212 connections still to route.
- Schematic: 144 parts and 429 pads, 0 differences. D3 and D7 are gone.
- Smallest gap between pads of different parts: 0.35 mm, except C33-R8 0.345 mm.
- Heatsink land 14.4 x 12.25 mm (x -33.6..-19.2, y -4.5..7.75). Live pads at least 0.6 mm away.
- All GND zones and pads are solid; the pad overrides are removed.

## Main changes
- U4 moved 10 mm toward USB, between the header rows, same rotation. Flash above it, crystal and capacitors in one row below it.
- RF line: U4 pin 48 to U8 pin 3 is 16.4 mm, with one 0.6 mm step as before.
- 0.7 mm between the two capacitor columns left of U4, for one close GND via per capacitor.
- R12/R13 sit right behind J2, symmetric about its centre line.

**Moved front to back (18):** 3V3 buck U3, L2, C14, C15, R14, R15 (behind the XIAO part); C21, R21; C54, C55, R44; C24, C27, C38, R16, R19, R24, R43. None moved back to front.
Under the XIAO outline the back has only 0402 parts and TP2.

## Weak spots
1. Right of U4: 9 signals leave through a 3 mm wide field. This decides whether 54 mm routes.
2. C54 and C55 (flash supply) are on the back, against the via plan's front rule. C55 is 0.6 mm from U5 pin 8. On the front they would block the flash traces.
3. ADC capacitors C24, C27, C38 are on the back, about 1.6 mm (C24), 2.8 mm (C38) and 4.8 mm (C27) from their pins.
4. SW1 is 0.6 mm out of line with SW2. Aligning it coincided with worse trials.
5. C10-C12, R8, C33 and a few others are off the 0.1 mm grid to keep courtyards apart.
6. Soldering now needs two full sides: the buck and L2 are on the back.
7. Silkscreen: by calculation the back has room for pin name plus IO number at each header pin. On the front the IO numbers must stand rotated between the holes. Not drawn yet.
8. The 0.10 mm clearance area at U4 is drawn 0.9 mm further right than in v4.
