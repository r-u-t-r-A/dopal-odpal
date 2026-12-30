import sys,math,des as d
from des import FT,FV,FZ,I,P,XL,X,LAND
out=sys.argv[1];wf=.15;cf=.15;LN={'F.Cu':0,'In2.Cu':1,'B.Cu':2};ML={'F':1,'B':4,'FB':7}
pads=[dict(ref=r,**p) for r,q in I.items() for p in q['pads']]
nets=sorted({p['net'] for p in pads if p['net']});idx={n:i+1 for i,n in enumerate(nets)};cnt={}
for p in pads: cnt[p['net']]=cnt.get(p['net'],0)+1
HW={'+3V3':(.075,.1),'+5V_SYS':(.15,.2),'+5V_PA':(.1,.15),'/power/VBUS':(.1,.15),'/power/VBAT_P':(.1,.15),'VIN_PROT':(.1,.1)}
HI=('/power/VBAT_IN','/power/VBAT_F','/power/VBAT_P','VIN_PROT')
RFN=('RF_C5','/pa_rf/RF_M1','/pa_rf/RF_M2','/pa_rf/RF_PAD','/pa_rf/PA_IN','/pa_rf/PA_OUT','/pa_rf/RF_A','/pa_rf/RF_ANT','/mcu/ANT_2G')
NEAR=[(X-7.9+.05,-4.0,X+5.2,5.7),(X-.2,-6.1,X+4.1,-3.4)]
import opt
with open(out,'w') as f:
    x0,y0,x1,y1=XL,-8.89,10.541,8.89;r=.05
    f.write(f'{x0+.01} {-8.85} {int((x1-x0)/r)} {int((y1-y0)/r)} {r} .102 {cf+.002}\n')
    for n in nets:
        h=HW.get(n,(.05,wf/2));sk=n.startswith('unconn') or cnt[n]<2 or n in opt.SKIP or n=='GND'
        f.write(f"N {n.replace(' ','_')} {h[0]} {h[1]} .25 .25 .3 .3 {int(n=='GND')} {int(sk)}\n")
    for a in NEAR: f.write('A %g %g %g %g\n'%a)
    seg=lambda a,b,c,e: f.write(f'S 7 -1 .3 0 {a} {b} {c} {e}\n')
    for a in((x0,y0,x1,y0),(x1,y0,x1,y1),(x1,y1,x0,y1),(x0,y1,x0,y0)): seg(*a)
    for cx,cy,rr,a0 in((8.636,6.984,1.905,0),(8.636,-6.984,1.905,270),(x0+1,7.89,1,90),(x0+1,-7.89,1,180)):
        A=[(cx+rr*math.cos(math.radians(a0+9*k)),cy+rr*math.sin(math.radians(a0+9*k))) for k in range(11)]
        for i in range(10): seg(*A[i],*A[i+1])
    for p in pads:
        net=idx.get(p['net'],-1);q=p['q'];th=p['drill']>0;m=ML[p['L']]
        if th and not p['n']: f.write(f"H -1 {p['x']} {p['y']} {p['drill']/2} .2\n");continue
        hi=.202 if p['net'] in HI else 0
        f.write(f"P {m} {net} {hi} {int(th)} 0 {len(q)} "+' '.join(f'{a:.4f} {b:.4f}' for a,b in q)+'\n')
        if th: f.write(f"H {net} {p['x']} {p['y']} {p['drill']/2} .2\n");f.write(f"S 7 {net} 0 .1 {p['x']} {p['y']} {p['x']} {p['y']}\n");continue
        xs=[a for a,b in q];ys=[b for a,b in q];w,h=max(xs)-min(xs),max(ys)-min(ys);bits=1 if w>1.6*h else 2 if h>1.6*w else 3
        if (p['ref'],p['n']) in opt.BITS: bits=opt.BITS[p['ref'],p['n']]
        if p['net']!='GND': f.write(f"R {m} {bits} {p['x']} {p['y']} {w/2} {h/2} .05\n")
    for net,L,w,p in FT:
        for i in range(len(p)-1): f.write(f"S {1<<LN[L]} {idx[net]} {.2 if net in RFN or net in HI else 0} {w/2} {p[i][0]} {p[i][1]} {p[i+1][0]} {p[i+1][1]}\n")
    for net,x,y,D_,h in FV: f.write(f"V {idx[net]} {D_/2} {h/2} {x} {y} {.202 if net in HI else .132 if D_<.5 else 0}\n")
    for n,net,L,pr,clr,mw,conn,pts in sorted(FZ,key=lambda z:-z[3]):
        f.write(f"Z {LN[L]} {idx[net]} {0 if n in('3V3_IN2',) else 1} {len(pts)} "+' '.join(f'{a} {b}' for a,b in pts)+'\n')
    for n,(a,b,c,e) in d.RULES: f.write(f'C 7 {a-.1} {b-.1} {c+.1} {e+.1} 1000\n')
    L=LAND;f.write('C 4 %g %g %g %g 2000\n'%(L[0]-.5,L[1]-.5,L[2]+.5,L[3]+.1))
    for c in opt.COST: f.write('C %d %g %g %g %g %g\n'%c)
