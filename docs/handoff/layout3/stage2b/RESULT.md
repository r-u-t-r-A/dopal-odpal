# Stage 2b: U4 lower edge reworked (S1, S2)

Based on stage 2 (56.0 x 17.78 mm, unchanged outline). Board coordinates in mm, distances copper edge to copper edge.

## Distances

| | v4 | stage 2 | stage 2b |
|---|---|---|---|
| Y1.1 to U4.4 (goal 2.4 or more) | 3.22 | 1.70 | **3.63** |
| C41 to U4.1 | 0.64 | 2.48 | **0.42** |
| C42 to U4.1 | 1.49 | 3.41 | **0.66** |
| C40 to U4.1 (bulk, has its own supply via) | 2.90 | 4.36 | 4.38 |
| C41.2 to its nearest GND via hole | | 0.61 | 0.21 |
| C42.2 to its nearest GND via hole | | 0.24 | 0.15 |
| XTAL_N copper, all, including C56 | 5.86 | 4.05 | 7.61 |
| XTAL_P copper, all, both sides of L41 | 4.72 | 3.73 | 6.52 |

- S2: the two +3V3 vias meet the pour at C42.1. The pour runs C42.1, C41.1, then U4.1 and U4.3; there is no copper from the vias directly to the pins.
- S1: the distance is met with margin, but the crystal traces are longer than before, also longer than in v4. C41 and C42 now stand between Y1 and U4, so XTAL_N runs round below them. All crystal copper is on the front, without vias, above solid In1 GND. GND copper is on the outer sides; the strip between XTAL_N and XTAL_P has none.

## Moved parts (x, y, rotation)

| Part | stage 2 | stage 2b |
|---|---|---|
| C40 | (147.600, 105.000, -90) | (147.580, 105.000, -90) |
| C41 | (149.600, 105.000, -90) | (152.520, 104.410, -90) |
| C42 | (148.600, 105.000, -90) | (151.400, 104.410, -90) |
| C43 | (155.550, 105.000, -90) | (155.550, 105.050, -90) |
| C44 | (156.550, 105.000, -90) | (156.550, 105.050, -90) |
| C56 | (150.600, 104.955, -90) | (148.550, 105.330, -90) |
| C57 | (154.480, 105.045, 90) | (154.480, 105.055, 90) |
| L41 | (153.500, 105.040, -90) | (153.500, 105.050, -90) |
| Y1 | (152.050, 105.000, -90) | (149.960, 105.000, -90) |

## Moved vias

| Net | stage 2 | stage 2b | Why |
|---|---|---|---|
| +3V3 | (151.10,103.22), (151.70,103.22) | (150.87,103.22), (151.37,103.22) | feed C42 first |
| GPIO23, GPIO25 | (153.40,96.56), (152.60,96.56) | y 96.50 | hole off the U4 pads |
| GPIO0, DET_ADC | (155.40,103.46), (156.20,103.46) | y 103.51 | hole off the U4 pads |
| GPIO24 | (153.00,96.14) | y 96.08 | keeps the spacing in the row |
| GPIO1, LINK_CMD | (155.80,103.875), (156.60,103.875) | y 103.925 | keeps the spacing in the row |
| LED_N | (152.65,95.60), pad 0.50 | same place, pad 0.45 | clearance to GPIO24 |
| GND | (148.70,106.15) | (147.90,106.15) | C40/C56 return |
| GND | (150.60,106.15), (151.62,106.15) | (150.35,106.26) and the two new ones below | Y1 moved |
| GND | (129.25,102.95) | (129.25,103.00) | in line with the new row at U8 |

## New vias, each with its job

| Net | Place | Job |
|---|---|---|
| GND, pad 0.45 | (151.96,104.445) | C41 return, also C58 |
| GND, pad 0.45 | (150.91,104.445) | C42 and Y1.4 return |
| +3V3, pad 0.45 | (148.20,104.252) | supply for C40, no longer in the common pour |
| GND | (125.65,98.75), (125.05,98.40) | U2 power ground current |
| GND | (128.75,103.00), (129.75,103.00), (130.25,103.00) | PA heat; one row with (129.25,103.00) |
| GND | (133.50,103.00), (134.05,103.00) | PA heat, other side |
| GND | (130.20,100.20) | PA heat, top left corner |

Three of the reviewer's PA heat positions were shifted to form straight rows: (129.40,103.50) to (129.75,103.00), (128.85,102.50) to (128.75,103.00), (134.10,103.10) to (134.05,103.00).

Redrawn traces: XTAL_N, XTAL_P, +3V3 at C40-C44, EN on the back (runs at y 105.40 instead of 104.55, to clear the new GND vias), and the ends of GPIO0, GPIO1, GPIO23, GPIO24, GPIO25, LINK_CMD and DET_ADC at the moved vias.

## Checks

- DRC: 0 unconnected; errors are only the 4 known J2 ones. Warnings: 11 footprint library, 1 silk overlap (both as before), and **1 new**: the U4 pin 1 dot on the silkscreen (152.20,103.65) touches pad C41.1. To be moved in the silkscreen stage.
- Netlist: 429 nodes, 144 parts, no differences to the schematic.
- quality.py: 555 pieces, 208 vias, 697 mm; the only entry is the known 0.15 mm piece at U4.13.
- via_check.py: 105 GND vias, 4 marked "no job": (143.67,104.15) as before, and (125.65,98.75), (129.75,103.00) and (124.50,99.00). The last three only count as surplus because the script does not know heat and current jobs; they belong to the U2 and U8 groups above, and (124.50,99.00) was already there.
- Necks: every path measured in stage 2 is unchanged except the one that was rebuilt: vias to C42 0.42, C42 to C41 0.38, C41 to U4.3 0.18 at the 0.20 mm pin (stage 2 also 0.18 there).
- Holes all 0.30 mm; vias 180 x 0.50, 28 x 0.45. The 0.45 ones are all around U4.
- Back label areas at the header pins: all 14 are still available on the same terms as in stage 2.

Pictures: `pictures/`. Scripts that generated the board: `scripts/`.
