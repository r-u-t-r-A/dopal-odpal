# go.sh name [st]: full rebuild of the final copper
cd /tmp/claude-1000/s/355935164456/scratchpad/r6; python3 p56b.py | head -6 | cut -c1-110; python3 des.py; python3 fin.py $2 && bash mk.sh w/final.json $1 2>&1 | grep -v "Pad [AB]1\|^parts\|size" |cut -c1-300;grep ^unconn w/$1.drc.txt | cut -c1-260; . ./env.sh; fp $LD/q2.py $LD/w/$1.kicad_pcb --list 2>&1 | grep -v -i "warn\|swig"
