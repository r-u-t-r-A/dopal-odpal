# mk.sh <copper json> <name>: build board, dump, DRC
. /tmp/claude-1000/s/355935164456/scratchpad/r5/env.sh; cd $LD
fp $LD/build.py $LD/w/v4.kicad_pcb $LD/w/placement.json $LD/w/$2.kicad_pcb $LD/$1 2>&1 | grep -vi "warn\|swig\|removed\|^fill\|debug"
cp w/v4.kicad_pro w/$2.kicad_pro; cp w/v4.kicad_dru w/$2.kicad_dru
nice -n 19 ionice -c3 "$CLI" pcb drc --format json --severity-all --units mm -o w/$2.drc.json w/$2.kicad_pcb >/dev/null 2>&1; python3 drc.py w/$2.drc.json > w/$2.drc.txt; grep -v "^unconn\|isolated" w/$2.drc.txt; grep -c ^unconn w/$2.drc.txt
fp $LD/dump.py $LD/w/$2.kicad_pcb $LD/w/$2.json 2>&1 | tail -1
