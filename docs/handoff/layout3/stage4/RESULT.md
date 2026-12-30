# Stage 4: silkscreen on stage 2b (56.0 x 17.78 mm)

`final.kicad_pcb` = stage 2b plus silkscreen. Copper, vias, pads, zones, placement, values and nets are identical to stage 2b.
Apply again: `run.sh INPUT_DIR OUT_DIR WORK_DIR` (absolute paths, WORK_DIR under /tmp). Texts and positions: `spec.py`.

## Text
Back: header rows with XIAO name and GPIO number (key `D=XIAO`, `#=GPIO`); `PA EN=IO26 TOGGLE`, `VBAT=IO6 x4.917`, `PA DET=IO2`, `LED=IO27`; `DOPAL-ODPAL r0.1`, `ANT FIRST`, `DC IN 7-12.6V`, `2S-3S ONLY`, `TEMP=IO5`, `HEATSINK=GND`; J5 `GND`, `IO3`, `LINK GND IO4 IO3`; test points `VREF`, `5VPA`, `PA EN`, `GND`, `3V3`.
Front: `DOPAL-ODPAL`, `BOOT`, `RST`, `ANT FIRST`, `+`, `-`, `2S-3S`, `7-12.6V`, `VIN`, J4 `LINK` and `GND`. No header labels.

## Changes against stage 3
- Front `LINK / GND IO4 IO3` at the bottom edge removed. IO4 and IO3 do not fit at the J4 pins; the back has the full order.
- Pin 1 dots: U4 to (151.96, 103.47), Y1 to (149.54, 103.76), U8 to (134.24, 102.60).
- Via holes: the VBAT line, D9 and 12 are clear. D9 and D6 have the hole inside the letter D. D6 still touches the rim of the hole at (153.00, 93.50).
- Body ticks also removed at C41, C42 (vias) and C58 (number 12). Header names slightly wider with 0.13 mm lines (D6: 0.12).
- Front name slightly narrower and moved, clear of the new via at (128.75, 103.00).

## Checks
verify.py 0 errors, check.py 0 failures, DRC 0 unconnected, only the 4 known J2 errors, no silkscreen warnings.
30 library warnings (footprints without a matching library entry, or edited silkscreen).
