import json
o=json.load(open('w/final.json'));LAND=(-35.6,-4.78,-21.2,7.47)
def obs(L,via):
    R=[]
    for p in o['pads']:
        if L in p['L'] or p['drill']:
            for q in p['poly']:
                for r in q[:1]: xs=[a for a,b in r];ys=[b for a,b in r];R.append((min(xs),min(ys),max(xs),max(ys)))
    if via: R+=[(v['x']-.15,v['y']-.15,v['x']+.15,v['y']+.15) for v in o['vias']]
    return R
def free(b,R,g=.15): return all(b[2]+g<=r[0] or b[0]-g>=r[2] or b[3]+g<=r[1] or b[1]-g>=r[3] for r in R) and b[0]>-45.1 and b[2]<10.2 and b[1]>-8.6 and b[3]<8.6
for L in('B.Cu','F.Cu'):
    for via in(1,0):
        R=obs(L,via);res=[]
        for k in range(14):
            x=7.62-2.54*k if k<7 else -7.62+2.54*(k-7);s=-1 if k<7 else 1;best=None
            for w,h in((2.2,1.0),(1.7,.8),(1.0,2.2),(.8,1.7)):
                for yy in range(0,40):
                    y=s*(6.6-h/2+.1*0-yy*.05)
                    for dx in(0,.1,-.1,.2,-.2,.3,-.3):
                        if free((x+dx-w/2,y-h/2,x+dx+w/2,y+h/2),R): best=(w,h,round(x+dx,2),round(y,2));break
                    if best: break
                if best: break
            res.append((k+1,best))
        print(L,'avoiding via holes' if via else 'vias allowed',res)
    R=obs(L,1)+([LAND] if L=='B.Cu' else []);B=[]
    for w,h in((8,3),(7,2.5),(6,2.2),(5,2),(4,1.6),(3,1.2)):
        x=-45
        while x<10-w:
            y=-8.5
            while y<8.5-h:
                if free((x,y,x+w,y+h),R,.1): B.append((w,h,round(x,1),round(y,1)))
                y+=.25
            x+=.25
    seen=[]
    for b in B:
        if all(b[2]+b[0]<=s[2] or b[2]>=s[2]+s[0] or b[3]+b[1]<=s[3] or b[3]>=s[3]+s[1] for s in seen): seen.append(b)
    print(L,'free rectangles w,h,x,y:',seen[:12])
