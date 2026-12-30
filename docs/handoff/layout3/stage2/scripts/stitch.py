# stitch.py BOARD.kicad_pcb OUT.json : GND stitching vias on a 0.5 mm raster, greedy by pour area brought within 3.0 mm of a GND via (fp python)
import sys,math,json,numpy as np
from pcbnew import *
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely import contains_xy,prepare
from shapely.strtree import STRtree
sys.path.insert(0,'/tmp/claude-1000/s/355935164456/scratchpad/r5')
from q2 import polys
mm=ToMM;b=LoadBoard(sys.argv[1]);F,B=F_Cu,B_Cu;H=.1;COVER=3.0;GAIN=2.1
obst=[];holes=[];seeds=[];pads={F:[],B:[]};pg={F:[],B:[]};gp=[];rf=[]
RF={'RF_C5','RF_M1','RF_M2','RF_PAD','PA_IN','PA_OUT','RF_A','RF_ANT'}
sh=lambda x,y:(x-160,y-100)
from shapely import affinity
tr=lambda g:affinity.translate(g,-160,-100)
for t in b.GetTracks():
    n=t.GetNetname()
    if t.Type()==PCB_VIA_T:
        x,y=mm(t.GetPosition().x)-160,mm(t.GetPosition().y)-100;holes.append((x,y,mm(t.GetDrillValue())/2))
        if n=='GND': seeds.append((x,y))
        else: obst.append(Point(x,y).buffer(mm(t.GetWidth(F))/2))
    else:
        l=LineString([(mm(t.GetStart().x)-160,mm(t.GetStart().y)-100),(mm(t.GetEnd().x)-160,mm(t.GetEnd().y)-100+1e-6)]).buffer(mm(t.GetWidth())/2)
        if n!='GND': obst.append(l)
        if n.split('/')[-1] in RF: rf.append(l)
for f in b.GetFootprints():
    for p in f.Pads():
        n=p.GetNetname();x,y=mm(p.GetPosition().x)-160,mm(p.GetPosition().y)-100;d=mm(p.GetDrillSizeX())/2
        if d: holes.append((x,y,d))
        if d and n=='GND': seeds.append((x,y))
        for l in(F,B):
            if p.IsOnLayer(l):
                g=tr(unary_union(polys(p.GetEffectivePolygon(l))))
                if n=='GND': pg[l].append(g);(gp.append(g) if not d else 0)
                else: obst.append(g)
                if n.split('/')[-1] in RF: rf.append(g)
pour={F:[],B:[]};other=[]
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    for l in z.GetLayerSet().CuStack():
        q=[tr(g) for g in polys(z.GetFilledPolysList(l))]
        if z.GetNetname()=='GND':
            if l in pour: pour[l]+=q
        elif z.GetZoneName()!='3V3_IN2': other+=q
        else: other+=q
obst+=other
nx,ny=int(56.4/H)+1,int(18/H)+1;x0,y0=-45.6,-9.0;X,Y=np.meshgrid(x0+np.arange(nx)*H,y0+np.arange(ny)*H,indexing='ij')
mask={l:np.zeros((nx,ny),bool) for l in(F,B)}
for l in(F,B):
    for g in pour[l]+pg[l]: prepare(g);mask[l]|=contains_xy(g.buffer(.01),X,Y)
ij=lambda x,y:(int(round((x-x0)/H)),int(round((y-y0)/H)))
def reach(l,S,R=COVER):
    d=np.zeros((nx,ny),bool)
    for x,y in S: i,j=ij(x,y);d[max(0,i-2):i+3,max(0,j-2):j+3]=1
    m=mask[l];d&=m
    for k in range(int(round(R/H/1.2))):
        e=d.copy();e[1:]|=d[:-1];e[:-1]|=d[1:];e[:,1:]|=d[:,:-1];e[:,:-1]|=d[:,1:]
        if k%2: e[1:,1:]|=d[:-1,:-1];e[:-1,:-1]|=d[1:,1:];e[1:,:-1]|=d[:-1,1:];e[:-1,1:]|=d[1:,:-1]
        d=e&m
    return d
cov={l:reach(l,seeds) for l in(F,B)};print('uncovered',{l:round((mask[l]&~cov[l]).sum()*H*H,1) for l in cov})
T=STRtree(obst);GP=STRtree(gp);RFU=unary_union(rf);cand=[]
PF=unary_union(pour[F]);PB=unary_union(pour[B]);prepare(PF);prepare(PB)
for i in range(-90,21):
    for j in range(-16,17):
        x,y=i*.5,j*.5;p=Point(x,y)
        if (x,y)==(-20.0,6.0): continue
        if any(math.hypot(x-a,y-c)<max(.5,r+.15+.25) for a,c,r in holes): continue
        if not(PF.contains(p) or PB.contains(p)): continue
        if obst and obst[T.nearest(p)].distance(p)<.4: continue
        if gp[GP.nearest(p)].distance(p)<.26: continue
        if RFU.distance(p)<.55: continue
        if y>8.2 or y<-8.2 or x<-44.7: continue
        cand.append((x,y))
print(len(cand),'candidates');out=[]
R={c:{l:reach(l,[c]) for l in(F,B)} for c in cand}
while True:
    best=None
    for c in cand:
        g=sum((R[c][l]&~cov[l]).sum() for l in(F,B))*H*H
        if g<GAIN: continue
        s=g*(1+.12*(c[0]%1==0)+.12*(any(o[1]==c[1] for o in out))+.08*any(o[0]==c[0] for o in out))
        if best is None or s>best[0]: best=(s,g,c)
    if not best: break
    _,g,c=best;out.append(c);cand=[k for k in cand if math.dist(k,c)>=.5]
    for l in(F,B): cov[l]|=R[c][l]
    print('%.1f %.1f gain %.1f'%(*c,g))
print(len(out),'vias; left',{l:round((mask[l]&~cov[l]).sum()*H*H,1) for l in cov});json.dump(out,open(sys.argv[2],'w'))

for l in(F,B):
    m=mask[l]&~cov[l]
    while m.any():
        i,j=np.argwhere(m)[0];st=[(i,j)];m[i,j]=0;q=[]
        while st:
            i,j=st.pop();q.append((i,j))
            for u,v in((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
                if 0<=u<nx and 0<=v<ny and m[u,v]: m[u,v]=0;st.append((u,v))
        if len(q)*H*H>.8: q=np.array(q);c=q.mean(0);print('left','F' if l==F else 'B',round(len(q)*H*H,1),'centre',round(x0+c[0]*H,1),round(y0+c[1]*H,1),'x',round(x0+q[:,0].min()*H,1),round(x0+q[:,0].max()*H,1),'y',round(y0+q[:,1].min()*H,1),round(y0+q[:,1].max()*H,1))
