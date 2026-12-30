# go.sh <name> <iters> "seeds"
cd /tmp/claude-1000/s/355935164456/scratchpad/r5
python3 prob.py t_$1 w/tr_$1.json w/p_$1.txt .15 .15
S="${3:-1 2}"   # at most 2 routers at once, low priority
printf "%s\n" $S | xargs -P2 -I{} nice -n 19 ionice -c3 sh -c "./rt w/p_$1.txt w/o_$1_{}.txt ${2:-60} {} 2>w/l_$1_{}"
for s in $S; do echo "$(grep clean w/l_$1_$s|tail -1|awk '{print $4}') $(grep ^len w/l_$1_$s | awk '{print $6,$2,$4}') $(grep -c '^it' w/l_$1_$s) $(grep '^it' w/l_$1_$s|tail -1|cut -c1-60) $s"; done|sort -n -k1,1 -k2,2 | tee w/rank_$1 | head -${N:-8}
b=$(head -1 w/rank_$1|awk '{print $NF}'); echo best $b; cp w/o_$1_$b.txt w/best_$1.txt
tac w/l_$1_$b | sed '/clean 1/,$d' | grep FAIL | sort -u
cat w/l_$1_* | grep FAIL | sort | uniq -c | sort -rn | head -12
