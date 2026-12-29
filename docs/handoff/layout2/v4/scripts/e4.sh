. /tmp/claude-1000/s/355935164456/scratchpad/r4/env.sh; cd $LD
n=$2; cp w/new.kicad_pro w/$n.kicad_pro; cp w/new.kicad_dru w/$n.kicad_dru
fp $LD/ap.py "$@" 2>&1 | grep -v -i warn; cp w/new.kicad_pro w/$n.kicad_pro; "$CLI" pcb drc --refill-zones --format json --severity-all --units mm -o w/$n.drc.json w/$n.kicad_pcb >/dev/null 2>&1; python3 drc.py w/$n.drc.json | grep -v "of J2 on F.Cu.*NPTH"; fp $LD/dump.py $LD/w/$n.kicad_pcb $LD/w/$n.json 2>&1|tail -1
