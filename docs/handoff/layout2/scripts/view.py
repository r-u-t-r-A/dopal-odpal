import json,sys,importlib
m,pj,rt,out=sys.argv[1:5];d=importlib.import_module(m);o=json.load(open(pj))
for net,L,w,p in d.FT:
    for i in range(len(p)-1): o['tracks'].append(dict(net=net,L=L,a=p[i],b=p[i+1],w=w))
for net,x,y,D,h in d.FV: o['vias'].append(dict(net=net,x=x,y=y,d=D,h=h))
LN=['F.Cu','In2.Cu','B.Cu']
if rt!='-':
  for l in open(rt):
    q=l.split()
    if q[0]=='T': o['tracks'].append(dict(net=q[1],L=LN[int(q[2])],w=float(q[3]),a=(float(q[4]),float(q[5])),b=(float(q[6]),float(q[7]))))
    else: o['vias'].append(dict(net=q[1],x=float(q[2]),y=float(q[3]),d=float(q[4]),h=float(q[5])))
o['zones']=[dict(name=n,net=net,L=L,rule=False,pr=pr,out=[],fill=[[[list(p) for p in pts]]]) for n,net,L,pr,clr,mw,conn,pts in d.FZ if net!='GND']
json.dump(o,open(out,'w'))
