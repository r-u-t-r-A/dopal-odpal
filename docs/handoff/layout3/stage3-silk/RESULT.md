# Stage 3: silkscreen on stage 2 (56.0 x 17.78 mm)

`final.kicad_pcb` = stage 2 plus silkscreen. Copper, vias, pads, zones, placement and nets are identical (compared by `verify.py`).
Apply again to a changed board: `run.sh STAGE2_DIR OUT_DIR WORK_DIR` (absolute paths, WORK_DIR under /tmp). It applies, checks, runs DRC and renders. Text positions are in `spec.py`.

## Back (reads correctly from the back)
- Header: XIAO name next to each hole, GPIO number in the second row. Key: `D=XIAO`, `#=GPIO`. Both are generated from the nets.
- Legend: `PA EN=IO26 TOGGLE`, `VBAT=IO6 x4.917`, `PA DET=IO2`, `LED=IO27`, `TEMP=IO5`.
- `DOPAL-ODPAL r0.1`, `ANT FIRST`, `DC IN 7-12.6V`, `2S-3S ONLY`, `HEATSINK=GND`.
- J5: `GND` and `IO3` at the outer pins, `LINK GND IO4 IO3` at the edge. Test points: `VREF`, `5VPA`, `PA EN`, `GND`, `3V3`.

## Front
`DOPAL-ODPAL`, `BOOT`, `RST`, `ANT FIRST`, `+`, `-`, `2S-3S`, `7-12.6V`, `VIN` (TP3), J4: `LINK`, `GND` at pin 3, `LINK / GND IO4 IO3` at the edge.
No header labels on the front: 7 of 14 pins have no room. Only the pin 1 mark stays.

## Via holes crossed (tented)
`VBAT=IO6 x4.917` (158.05, 99.40), `D6` (153.00, 93.50), `D9` (157.95, 106.26). Board mm.

## Footprint silkscreen changed
- Body ticks removed: C27, C38, C54, C55 (GPIO numbers stand there).
- D2: side line removed, cathode bar shortened (this was the silk_overlap warning).
- Pin 1 dots moved off via holes: Q1, L1, FL1, U5, J2.

## Checks
verify.py 0 errors; check.py 0 failures; DRC 0 unconnected, 4 known J2 hole_clearance errors, no silkscreen warnings.
27 library warnings (stage 2 has 23): the 4 new ones come from the edited footprint silkscreen.
