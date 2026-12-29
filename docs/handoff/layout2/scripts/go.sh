cd /tmp/claude-1000/s/355935164456/scratchpad/r2
python3 prob.py $1 w/${PL:-place}.json w/p_$1.txt ${3:-.15} ${4:-.15}
S="${5:-1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16}"
for s in $S; do ./rt w/p_$1.txt w/o_$1_$s.txt ${2:-60} $s st 2>w/l_$1_$s & done; wait
for s in $S; do echo "$(grep clean w/l_$1_$s|tail -1|awk '{print $4}') $(grep ^len w/l_$1_$s | awk '{print $6,$2,$4}') $s"; done|sort -n -k1,1 -k2,2 | tee w/rank_$1 | head -6
b=$(head -1 w/rank_$1|awk '{print $5}'); echo best $b; cp w/o_$1_$b.txt w/best_$1.txt
tac w/l_$1_$b | sed '/clean 1/,$d' | grep FAIL | sort -u
