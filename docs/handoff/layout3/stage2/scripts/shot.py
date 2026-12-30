import json,plot,sys
o=json.load(open(f'w/{sys.argv[1]}.json'));L={'F':'F.Cu','B':'B.Cu','I':'In2.Cu','1':'In1.Cu'}[sys.argv[2]]
plot.draw(o,L,eval(sys.argv[3]),sys.argv[4],scale=float(sys.argv[5]))
