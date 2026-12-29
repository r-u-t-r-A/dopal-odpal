import json,sys
o=json.load(open(sys.argv[1]))
def inp(p,q):
    c=False;j=len(q)-1
    for i in range(len(q)):
        if (q[i][1]>p[1])!=(q[j][1]>p[1]) and p[0]<(q[j][0]-q[i][0])*(p[1]-q[i][1])/(q[j][1]-q[i][1])+q[i][0]: c=not c
        j=i
    return c
def ar(q): return abs(sum(q[i-1][0]*q[i][1]-q[i][0]*q[i-1][1] for i in range(len(q)))/2)
for z in o['zones']:
    if z['rule']: continue
    for f in z['fill']:
        q=f[0];n=sum(inp((v['x'],v['y']),q) for v in o['vias'] if v['net']==z['net'])+sum(inp((p['x'],p['y']),q) for p in o['pads'] if p['net']==z['net'] and p['drill'])
        if n==0 or z['net']!='GND': print(z['name'],z['L'],'islands',len(z['fill']),'area',round(ar(q),2),'at',[round(t,2) for t in q[0]],'vias',n)
