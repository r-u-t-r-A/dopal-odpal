. /tmp/claude-1000/s/355935164456/scratchpad/r5/env.sh; cd $LD
python3 -c "
import p54 as d,pv
for s,f in (('F','top'),('B','bottom')): pv.draw(d.P,s,(d.XL-.5,-9.2,11,9.2),f'w/{f}.png',44,d.XL,d.LAND,rat=False,lab='')"
for s in top bottom; do nice -n 19 ionice -c3 "$CLI" pcb render --side $s --zoom 2.2 -w 2400 --height 860 --background opaque -o w/${s}3d.png w/s1.kicad_pcb >/dev/null 2>&1; done
