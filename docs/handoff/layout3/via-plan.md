# Via plan for the 52-58 mm board (2026-12-30)

Every via has one of the jobs below, or it goes. Check with `via_check.py BOARD.kicad_pcb` (needs filled zones, read only).
Coordinates of the old board's jobless vias: run the checker on `../layout2/v4/final.kicad_pcb`.

## What v4 showed
| | All vias | GND | Result |
|---|---|---|---|
| v4 as built | 427 | 285 | 146 GND vias have no job under the rules below |
| Those 146 removed, zones refilled, GND solid | 281 | 139 | 0 unconnected, no new DRC item, no dangling copper, In1 still one piece |
| Lowest count that still connects everything | 237 | 95 | 0 unconnected, but no RF fence and long unstitched pour: do not use |

The 25 holes under U8 and 16 under U4 are footprint pads. They are extra to all counts here.

## Target
| Job | Count | Rule |
|---|---|---|
| U8 pad heat (footprint) | 25, not counted | Keep all. 16 would cost about 3 K/W (13 C at 4.7 W) |
| U4 pad (footprint) | 16, not counted | Espressif asks for at least 9. Up to 7 may go if a trace needs the room |
| Heat row round U8 | 8-12 | One row, 1.0-1.2 mm pitch, centre at most 1.6 mm from the pad or lead tips. No second row |
| RF fence | 12-16 | One row each side of RF_C5...RF_ANT, pitch 1.2-1.5 mm, centre 0.5-1.0 mm from the RF copper edge. A shunt part's GND via counts as a fence via |
| RF cutouts in In1 (FL1.1, FL1.3, J6.1) | 8-12 | 2 each side of a cutout, within 1.0 mm of its edge. FL1.1 and FL1.3 may share |
| Own via of a capacitor, IC pin, clamp diode, connector | 65-70 | See below |
| Pour stitching, edge included | 20-28 | See below |
| **GND total** | **about 125, ceiling 145** | |
| Power | 50-60 | See below |
| Signal layer changes | 50-60 | As few as routing allows. v4 used 4 each on GPIO9 and GPIO10: aim for 2 |
| **All vias** | **about 240, ceiling 265** | Above the ceiling, justify each extra one |

## Rules per job
**Own via.** One via per GND pad, 0.8 mm or less from via centre to pad edge; aim for 0.5 mm at RF parts, U4 supply capacitors and U8 supply capacitors.
- Nearer beats more. A second via beside a front capacitor saves about 0.001 nH; 1 mm of extra 0.5 mm wide copper costs 0.25 nH.
- Two pads may share a via if both meet the distance.
- Pads over 2 mm2 (0805, tabs, clamp diodes): 2 vias. J1.2: 4 vias in one row (2.5 A), not the 20 or so of v4.
- Capacitors on the back have about 0.27 nH through the board to In1. Keep RF, buck-boost and U4 supply capacitors on the front. If one must be on the back, give it 2 vias.
- Resistors, switches, test points, NTC1: no own via. The pour serves them. Exception: resistors on the RF line.
- Buck-boost: join U2's GND pins to C5 and C9 in front copper first, then 2 vias at each capacitor. Vias do not replace that copper.

**Pour stitching.** Place it last, after a refill.
- No point of the front or back GND pour is further than 3.0 mm from a GND via or GND through-hole, measured inside the copper.
- Each stitching via must bring at least 2 mm2 of pour within that distance. If not, delete it.
- That gives roughly a 4-5 mm grid in open pour. Put vias on a common 0.5 mm raster and line them up in rows.
- Along the board edge the same 3.0 mm rule applies. No separate edge fence.
- A GND piece without a GND pad and under 3 mm2: delete the piece (keepout or island setting), do not stitch it. This includes the slivers between header pins and between L1's pads.
- A larger piece, or any piece holding a GND pad, needs at least 1 via; 2 if it is longer than 3 mm.
- In2 GND islands do not count as a reason for a via.

**Power.** 1 A per 0.30 mm via, plus 1 spare, each time the main current changes layer:
| Net | Current | Vias per layer change |
|---|---|---|
| VBAT_IN, VBAT_F, VBAT_P, VIN_PROT | 2.5 A | 4 |
| +5V_PA main path | 1.7 A | 3 |
| +5V_SYS, VBUS | 1 A | 2 |
| +3V3 trunk | 0.5 A | 2 |
| Branch to one light load (sense, pull-up, LED) | below 0.1 A | 1 |

If front and back copper run in parallel, count both paths together. One layer change per net is better than more vias. Rows, 0.8-1.0 mm pitch, across the current.

**Signal return via.** Only for fast nets: USB, flash, crystal. One GND via within 1.0 mm of each layer change. Route these without vias first. Slow lines (UART, EN, BOOT, LED, ADC, PA_EN) need none.

## No stitching here
- Inside the gap between RF copper and pour, or closer than 0.5 mm to RF copper (it shifts the 50 ohm line).
- In an In2 power path where it narrows the copper: check the neck before adding a GND via.
- In or under L1, L2 and the switch copper; between Y1 and its U4 pins on the trace side.
- In solder pads (U8 and U4 pads excepted), or with the hole edge under 0.10 mm from a pad.
- Within 0.5 mm hole centre to hole centre of another via. JLCPCB's limit is 0.2 mm between hole edges.
- Second rows round U8, along the edge, or along the RF line.

## Does a via earn its place?
1. Name its job from the table. "Ground is good" is not a job.
2. Remove it and refill. If nothing disconnects, no pad loses its near via, no fence gap exceeds 1.5 mm and no pour is beyond 3.0 mm, leave it out.
3. Before adding one, try moving a neighbour so that one via does both jobs.

## Order of work
Pads and RF first, power second, signals third, refill, stitching last. Then run the checker: no GND via without a job except up to 5 explained ones, no unexplained MISSING line, totals under the ceiling.
