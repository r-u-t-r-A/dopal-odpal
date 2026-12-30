import json,sys,subprocess,numpy as np
from matplotlib.path import Path
o=json.load(open(sys.argv[1]));R=.02;x0,y0=-45.6,-9;W,H=2810,900
P='/power/'
LEG=[(P+'VBAT_IN','F.Cu','J1.1 to F1.1',(-37.3,6.2,-40,5)),
(P+'VBAT_F','F.Cu','F1.2 to Q1.7 (front strip)',(-43.5,5,-43.3,-7.6)),(P+'VBAT_F','In2.Cu','vias at F1 to vias at Q1',(-44.76,4.0,-44.76,-6.0)),
(P+'VBAT_P','F.Cu','Q1.4 to U1.5',(-42.4,-6.65,-41.75,-4.5)),(P+'VBAT_P','F.Cu','U1.5 to C1.1',(-41.75,-4.5,-42.2,-1.5)),(P+'VBAT_P','B.Cu','vias to D1.1',(-42,-6.0,-41.5,-4.5)),
('VIN_PROT','F.Cu','U1.6 to C8.1',(-41.25,-4.5,-37.2,-3.7)),('VIN_PROT','F.Cu','C8.1 to C6.1',(-37.0,-3.9,-37.0,-7.7)),('VIN_PROT','F.Cu','C8.1 to U2.12/13',(-37.2,-3.7,-34.4,-2.95)),('VIN_PROT','F.Cu','C5.1 to U2.12/13',(-35.8,-3.4,-34.4,-2.95)),
('+5V_PA','F.Cu','U2.7/8 to C12.1',(-31.6,-2.95,-28.6,-3.8)),('+5V_PA','F.Cu','U2.7/8 to vias',(-31.6,-2.95,-30.35,-6.6)),('+5V_PA','F.Cu','U2.7/8 to U8.8/9',(-31.6,-2.95,-28.45,-.75)),
('+5V_PA','In2.Cu','top vias to bottom vias (trunk)',(-30.1,-6.15,-30.45,7.9)),('+5V_PA','In2.Cu','bottom vias to C36, C37',(-30.45,8.0,-22.7,8.0)),('+5V_PA','In2.Cu','bottom vias to D5 vias',(-30.45,8.0,-12.4,8.0)),('+5V_PA','In2.Cu','top vias to U7 via',(-30.1,-6.15,-21.75,-5.95)),
('+5V_PA','F.Cu','bottom vias to U8.18-20',(-30.45,8.2,-27.7,4)),('+5V_PA','F.Cu','bottom vias to C36.1',(-30.45,8.2,-26.9,7.7)),('+5V_PA','F.Cu','via to C37.1',(-22.7,8.3,-23.5,7.7)),('+5V_PA','F.Cu','via to U7.1',(-21.57,-5.72,-22.76,-4.75)),
('+5V_SYS','In2.Cu','D4 vias to J3.14',(1.3,-5.8,7.3,5.5)),('+5V_SYS','In2.Cu','J3.14 to D5 vias',(7.3,6.0,-10.5,7.2)),('+5V_SYS','B.Cu','D5 vias to C14.1',(-10.5,7.0,-12.2,5.3)),('+5V_SYS','B.Cu','C14.1 to U3.3',(-12.2,5.3,-13.85,5.3)),('+5V_SYS','F.Cu','vias to D5.1',(-10.5,7.2,-9.9,7.2)),
(P+'VBUS','F.Cu','J2 (y-2.4) to vias',(4.0,-2.4,3.1,-2.5)),(P+'VBUS','F.Cu','C13 to D4.2',(2.4,-3.3,2.7,-5.1)),(P+'VBUS','In2.Cu','top to bottom vias',(3.1,-2.5,3.1,2.5)),(P+'VBUS','F.Cu','J2 (y2.4) to vias',(4.0,2.4,3.1,2.6)),(P+'VBUS','F.Cu','vias to D2.1',(3.04,2.8,2.4,4.3)),
(P+'SW_3V3','B.Cu','U3.2 to L2.1',(-14.35,5.2,-14.35,3.8)),('+3V3','F.Cu','U4.3 to C41.1',(-7.0,3.15,-7.48,3.93)),('+3V3','F.Cu','vias to C42.1',(-8.88,3.22,-8.6,3.93)),('+3V3','F.Cu','C42.1 to C41.1',(-8.6,3.93,-7.48,3.93)),('+3V3','In2.Cu','L2 vias to U4 bottom',(-16.3,1.05,-8.6,3.2)),('+3V3','In2.Cu','L2 vias to U4 left',(-16.3,1.05,-9.25,1.0)),('+3V3','In2.Cu','L2 vias to U4 right (C45)',(-16.3,1.05,-.6,-2.72))]
gx=np.arange(W)*R+x0;gy=np.arange(H)*R+y0;C={}
def mask(net,L):
    m=np.zeros((H,W),bool)
    def fill(rings):
        a=np.array(rings[0]);i0,i1=max(0,int((a[:,0].min()-x0)/R)-1),min(W,int((a[:,0].max()-x0)/R)+2);j0,j1=max(0,int((a[:,1].min()-y0)/R)-1),min(H,int((a[:,1].max()-y0)/R)+2)
        X,Y=np.meshgrid(gx[i0:i1],gy[j0:j1]);q=np.c_[X.ravel(),Y.ravel()];r=Path(rings[0]).contains_points(q)
        for h in rings[1:]: r&=~Path(h).contains_points(q)
        m[j0:j1,i0:i1]|=r.reshape(X.shape)
    def seg(a,b,w):
        i0,i1=int((min(a[0],b[0])-w-x0)/R),int((max(a[0],b[0])+w-x0)/R)+2;j0,j1=int((min(a[1],b[1])-w-y0)/R),int((max(a[1],b[1])+w-y0)/R)+2
        X,Y=np.meshgrid(gx[i0:i1],gy[j0:j1]);dx,dy=b[0]-a[0],b[1]-a[1];l=dx*dx+dy*dy;u=0 if l==0 else np.clip(((X-a[0])*dx+(Y-a[1])*dy)/l,0,1);m[j0:j1,i0:i1]|=np.hypot(X-a[0]-u*dx,Y-a[1]-u*dy)<=w/2+1e-9
    for z in o['zones']:
        if z['net']==net and z['L']==L and not z['rule']:
            for p in z['fill']: fill(p)
    for p in o['pads']:
        if p['net']==net and L in p['L']:
            for q in p['poly']: fill(q)
    for t in o['tracks']:
        if t['net']==net and t['L']==L: seg(t['a'],t['b'],t['w'])
    for v in o['vias']:
        if v['net']==net: seg((v['x'],v['y']),(v['x'],v['y']),v['d'])
    return m
from collections import OrderedDict
G=OrderedDict()
for n,L,s,p in LEG: G.setdefault((n,L),[]).append((s,p))
for (n,L),l in G.items():
    r=subprocess.run(['./nk',str(W),str(H),str(R),str(x0),str(y0)]+[str(v) for s,p in l for v in p],input=mask(n,L).astype(np.uint8).tobytes(),capture_output=True).stdout.decode().split('\n')
    for (s,p),q in zip(l,r):
        w,x,y,e=q.split();print(f'{n:16}{L:7}{s:34}{w:>6}  at ({x}, {y}){" (end point)" if e=="1" else ""}')
