import json,sys,importlib
m=sys.argv[1];pj=sys.argv[2];out=sys.argv[3];wf=float(sys.argv[4]);cf=float(sys.argv[5])  # far width, clearance
d=importlib.import_module(m);o=json.load(open(pj));LN={'F.Cu':0,'In2.Cu':1,'B.Cu':2}
nets=sorted({p['net'] for p in o['pads'] if p['net']});idx={n:i+1 for i,n in enumerate(nets)}
n1={}
for p in o['pads']: n1[p['net']]=n1.get(p['net'],0)+1
HW={'+3V3':(.1,.125),'+5V_SYS':(.15,.25),'+5V_PA':(.2,.25),'/power/VBUS':(.15,.25),'/power/VBAT_P':(.1,.125),'VIN_PROT':(.1,.125)}
HW.update(getattr(d,'HW',{}))
with open(out,'w') as f:
    x0,y0,x1,y1=getattr(d,'XL',-41.46),-8.89,10.541,8.89;r=.05
    f.write(f'{x0+.01} {-8.85} {int((x1-x0)/r)} {int((y1-y0)/r)} {r} .102 {cf+.002}\n')
    for n in nets:
        h=HW.get(n,(.05,wf/2));pl=1 if n=='GND' else 0;sk=1 if n.startswith('unconn') or n1[n]<2 or n in getattr(d,'SKIP',()) else 0
        f.write(f"N {n.replace(' ','_')} {h[0]} {h[1]} .225 .25 .3 .3 {pl} {sk}\n")
    for a in getattr(d,'NEAR',[(-9.3,-4.4,-.6,4.6)]): f.write('A %g %g %g %g\n'%a)
    seg=lambda a,b,c,e,m_,xc: f.write(f'S {m_} -1 {xc} 0 {a} {b} {c} {e}\n')
    for a in((x0,y0,x1,y0),(x1,y0,x1,y1),(x1,y1,x0,y1),(x0,y1,x0,y0)): seg(*a,7,.3)
    import math
    for cx,cy,rr,a0 in((8.636,6.984,1.905,0),(8.636,-6.984,1.905,270),(x0+1,7.89,1,90),(x0+1,-7.89,1,180)):
        A=[(cx+rr*math.cos(math.radians(a0+9*k)),cy+rr*math.sin(math.radians(a0+9*k))) for k in range(11)]
        for i in range(10): seg(*A[i],*A[i+1],7,.3)
    HI=('/power/VBAT_IN','/power/VBAT_F','/power/VBAT_P','VIN_PROT')
    RFN=('RF_C5','/pa_rf/RF_M1','/pa_rf/RF_M2','/pa_rf/RF_PAD','/pa_rf/PA_IN','/pa_rf/PA_OUT','/pa_rf/RF_A','/pa_rf/RF_ANT')
    for p in o['pads']:
        L=[l for l in p['L'] if l in LN]
        if not p['poly'] or not L:continue
        net=idx.get(p['net'],-1);q=p['poly'][0][0]
        th=p['drill']>0
        if th and not p['n'] : f.write(f"H -1 {p['x']} {p['y']} {p['drill']/2} .2\n");continue
        mask=sum(1<<LN[l] for l in L)
        f.write(f"P {mask} {net} {.202 if p['net'] in HI else 0} {int(th)} 0 {len(q)} "+' '.join(f'{a:.4f} {b:.4f}' for a,b in q)+'\n')
        if th: f.write(f"H {net} {p['x']} {p['y']} {p['drill']/2} .2\n")
    for net,L,w,p in d.FT:
        for i in range(len(p)-1): f.write(f"S {1<<LN[L]} {idx[net]} {.2 if net in RFN or net in HI else 0} {w/2} {p[i][0]} {p[i][1]} {p[i+1][0]} {p[i+1][1]}\n")
    for net,x,y,D_,h in d.FV: f.write(f"V {idx[net]} {max(D_/2,.25)} {h/2} {x} {y} {.202 if net in HI else 0}\n")
    for n,net,L,pr,clr,mw,conn,pts in sorted(d.FZ,key=lambda z:-z[3]):
        if net=='GND': continue
        f.write(f"Z {LN[L]} {idx[net]} {1 if L=='F.Cu' and 0 else 0} {len(pts)} "+' '.join(f'{a} {b}' for a,b in pts)+'\n')
    for n,(a,b,c,e) in d.RULES: f.write(f'C 7 {a-.1} {b-.1} {c+.1} {e+.1} 1000\n')
    for c in getattr(d,'COST',[]): f.write('C %d %g %g %g %g %g\n'%c)
