. /tmp/claude-1000/s/355935164456/scratchpad/r2/env.sh
cd $LD; m=$1; fp $LD/asm.py $m $LD/w/${PL:-place}.kicad_pcb $LD/w/best_$m.txt $LD/w/final.kicad_pcb 2>&1 | grep -v Warn|tail -3
cp proj/*.kicad_pro w/final.kicad_pro; cp final.kicad_dru w/final.kicad_dru
"$CLI" pcb drc --format json --severity-all --units mm -o w/final.drc.json w/final.kicad_pcb >/dev/null 2>&1
python3 drc.py w/final.drc.json
fp $LD/dump.py $LD/w/final.kicad_pcb $LD/w/final.json 2>&1 | tail -1
