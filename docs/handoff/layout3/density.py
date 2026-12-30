import sys
import numpy as np
from pcbnew import *
b=LoadBoard(sys.argv[1]);mm=ToMM;X0,Y0,st=106.5,91.1,.05;nx,ny=int(64.1/st),int(17.8/st)
g={0:np.zeros((nx,ny),bool),1:np.zeros((nx,ny),bool)};parts=[]
for f in b.GetFootprints():
    s=int(f.IsFlipped());c=f.GetCourtyard(B_CrtYd if s else F_CrtYd)
    if c.OutlineCount()==0: print('no courtyard',f.GetReference());continue
    q=c.BBox();x0,x1,y0,y1=[mm(v) for v in(q.GetLeft(),q.GetRight(),q.GetTop(),q.GetBottom())]
    if f.GetReference()!='J3': g[s][max(0,int((x0-X0)/st)):int((x1-X0)/st),max(0,int((y0-Y0)/st)):int((y1-Y0)/st)]=1
    parts.append((x0,x1,y0,y1,f.GetReference(),s))
print('x from tail end, front fill %, back fill %')
for i in range(0,64,4):
    a=slice(int(i/st),int((i+4)/st));print(f'{X0+i:.0f}-{X0+i+4:.0f}: {g[0][a].mean()*100:3.0f} {g[1][a].mean()*100:3.0f}  ',' '.join(p[4]+('*' if p[5] else '') for p in sorted(parts) if X0+i<=(p[0]+p[1])/2<X0+i+4))
print('J3',[(p.GetNumber(),round(mm(p.GetPosition().x),2)) for p in b.FindFootprintByReference('J3').Pads()][:7])
