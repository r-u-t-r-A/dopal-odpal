cd /tmp/claude-1000/s/355935164456/scratchpad/layout/w
j=${1:-b.json}
python3 ../plot.py $j F.Cu -39.6,-9,-29,9 fA.png 95 & python3 ../plot.py $j F.Cu -30.5,-9,-16,9 fB.png 95 & python3 ../plot.py $j F.Cu -16,-6,2,7 fC.png 95 & python3 ../plot.py $j B.Cu -39.6,-9,-14,9 bA.png 70 & python3 ../plot.py $j In2.Cu -39.6,-9,10.6,9 i2.png 40 & python3 ../plot.py $j In1.Cu -39.6,-9,10.6,9 i1.png 40 & python3 ../plot.py $j B.Cu -16,-9,10.6,9 bB.png 60 & wait
