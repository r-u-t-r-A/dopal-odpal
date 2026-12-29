cd /tmp/claude-1000/s/355935164456/scratchpad/r2; python3 view.py $1 w/place.json ${2} w/v.json
a=${3:--19,-9,10.6,9}; s=${4:-64}
for L in F.Cu In2.Cu B.Cu; do python3 plot.py w/v.json $L " $a" w/v_$L.png $s & done; wait
