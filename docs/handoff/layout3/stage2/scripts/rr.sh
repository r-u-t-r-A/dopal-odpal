# rr.sh "<seeds>" [iters]: at most 2 routers, low priority
cd /tmp/claude-1000/s/355935164456/scratchpad/r5; python3 des.py >/dev/null; python3 prob2.py w/q.txt || exit
printf "%s\n" $1 | xargs -P2 -I{} nice -n 19 ionice -c3 sh -c "./r2 w/q.txt w/q{}.out ${2:-60} {} 3 2>w/q{}.log"
for s in $1; do echo "== $s"; head -1 w/q$s.log; grep "^it" w/q$s.log | tail -2; grep "^clean\|^len" w/q$s.log; tac w/q$s.log | sed '/clean 1/,$d' | grep FAIL | sort -u; done
