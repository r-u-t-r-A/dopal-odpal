import json,sys,subprocess,numpy as np
from matplotlib.path import Path
o=json.load(open(sys.argv[1]));R=.02;x0,y0=-53.5,-9;W,H=3205,900
P='/power/'
LEG=[(P+'VBAT_IN','F.Cu','J1.1 to F1.1',(-45.3,6.2,-48,5)),
(P+'VBAT_F','F.Cu','F1.2 to vias',(-51.5,5,-50.13,5)),(P+'VBAT_F','B.Cu','vias at F1 to vias y-0.35',(-49.5,4.9,-47.6,.15)),(P+'VBAT_F','In2.Cu','vias y-0.35 to Q1 right vias',(-47.6,-.5,-48.6,-7.9)),(P+'VBAT_F','In2.Cu','to Q1 left vias',(-47.6,-.5,-52.4,-7.7)),(P+'VBAT_F','F.Cu','right vias to Q1.7',(-49.55,-8.1,-51.3,-7.6)),
(P+'VBAT_P','F.Cu','Q1.8 to U1.5',(-51.3,-6.65,-49.77,-4.5)),(P+'VBAT_P','F.Cu','U1.5 to C1.1',(-49.77,-4.5,-50.2,-1.5)),(P+'VBAT_P','B.Cu','vias to D1.1',(-50.1,-6.15,-49.8,-4.5)),
('VIN_PROT','F.Cu','U1.6 to C8.1',(-49.27,-4.5,-45.2,-3.7)),('VIN_PROT','F.Cu','C8.1 to C6.1',(-45.2,-3.7,-45.2,-7.7)),('VIN_PROT','F.Cu','C8.1 to U2.12/13',(-45.2,-3.7,-42.4,-2.95)),('VIN_PROT','F.Cu','C5.1 to U2.12/13',(-43.8,-3.4,-42.4,-2.95)),
('+5V_PA','F.Cu','U2.7/8 to C12.1',(-39.6,-2.95,-36.6,-3.8)),('+5V_PA','F.Cu','U2.7/8 to vias',(-39.6,-2.95,-38.3,-7.65)),('+5V_PA','F.Cu','U2.7/8 to U8.8/9',(-39.6,-2.95,-36.25,-.75)),
('+5V_PA','In2.Cu','top vias to (-31,-5)',(-38.3,-7.4,-31,-5)),('+5V_PA','In2.Cu','(-31,-5) to (-31,6.5)',(-31,-5,-31,6.7)),('+5V_PA','In2.Cu','(-31,6.5) to C36 vias',(-31,6.7,-36.8,7.95)),('+5V_PA','In2.Cu','(-31,6.5) to D5 vias',(-31,6.7,-23,7.5)),
('+5V_PA','F.Cu','bottom vias to U8.18-20',(-37.1,8.22,-35.7,4)),('+5V_PA','F.Cu','bottom vias to C36.1',(-37.1,8.22,-34.75,7.7)),('+5V_PA','F.Cu','via to C37.1',(-30.7,8.3,-31.3,7.7)),('+5V_PA','F.Cu','via to U7.1',(-29.05,-4.55,-30.7,-4.7)),
('+5V_SYS','B.Cu','J3.14 to D4 vias',(6.7,6.1,-3.45,-3.6)),('+5V_SYS','B.Cu','J3.14 to C14 vias',(6.7,6.1,-7.62,2.65)),('+5V_SYS','B.Cu','J3.14 to D5 vias',(6.7,6.1,-20.55,6.25)),('+5V_SYS','F.Cu','C14.1 to U3.3',(-7.35,3.5,-5.8,3.5)),('+5V_SYS','F.Cu','C14.1 to U3.4 (EN)',(-7.35,3.5,-5.8,5)),('+5V_SYS','F.Cu','vias to D5.1',(-20.85,6.3,-20.71,7.2)),
(P+'VBUS','F.Cu','J2 (y-2.4) to vias',(4.4,-2.4,2.6,-2.65)),(P+'VBUS','F.Cu','vias to D4.2',(2.6,-2.65,-.55,-3.6)),(P+'VBUS','B.Cu','top to bottom vias',(2.6,-2.65,2.85,3)),(P+'VBUS','F.Cu','J2 (y2.4) to vias',(4.4,2.4,2.85,3)),(P+'VBUS','F.Cu','vias to D2.1',(2.85,3,2,4.7)),
(P+'SW_3V3','F.Cu','U3.2 to L2.1',(-5.3,3.5,-5.3,2)),('+3V3','F.Cu','U4.3 to C41.1',(-16.4,2.95,-17.92,3.98)),('+3V3','In2.Cu','L2 vias to U4',(-5.3,-.78,-17.3,4.46)),('+3V3','In2.Cu','L2 vias to U4 left',(-5.3,-.78,-18.6,1.3))]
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
