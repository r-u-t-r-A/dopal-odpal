import pcbnew,json,sys
S='/tmp/claude-1000/s/355935164456/scratchpad/floorplan';J=json.load(open(S+'/b.json'))
mm=pcbnew.FromMM;V=pcbnew.VECTOR2I_MM;OX,OY=100,100
b=pcbnew.NewBoard(S+'/fit.kicad_pcb');b.SetCopperLayerCount(4)
nets={}
def net(n):
    if n not in nets: nets[n]=pcbnew.NETINFO_ITEM(b,n);b.Add(nets[n])
    return nets[n]
for r,d in J['parts'].items():
    l,n=d['fp'].split(':');p=S+'/lib/dopal.pretty' if l=='dopal' else S+'/stock/'+l+'.pretty'
    f=pcbnew.FootprintLoad(p,n)
    b.Add(f);f.SetReference(r);f.SetPosition(V(0,0))
    s,x,y,rot=d['p']
    if s=='B': f.Flip(f.GetPosition(),pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
    f.SetOrientationDegrees(rot);f.SetPosition(V(x+OX,y+OY))
    for q in f.Pads():
        if q.GetNumber() in d['nets']: q.SetNet(net(d['nets'][q.GetNumber()]))
xl,xr,ye=J['xl']+OX,J['xr']+OX,J['ye']
def line(a,c):
    s=pcbnew.PCB_SHAPE(b);s.SetShape(pcbnew.SHAPE_T_SEGMENT);s.SetStart(V(*a));s.SetEnd(V(*c));s.SetLayer(pcbnew.Edge_Cuts);b.Add(s)
def arc(a,m,c):
    s=pcbnew.PCB_SHAPE(b);s.SetShape(pcbnew.SHAPE_T_ARC);s.SetArcGeometry(V(*a),V(*m),V(*c));s.SetLayer(pcbnew.Edge_Cuts);b.Add(s)
k=2**.5/2;t,bt=OY-ye,OY+ye;A,B=1.0,1.905
line((xl+A,t),(xr-B,t));line((xr,t+B),(xr,bt-B));line((xr-B,bt),(xl+A,bt));line((xl,bt-A),(xl,t+A))
arc((xr-B,t),(xr-B+B*k,t+B-B*k),(xr,t+B));arc((xr,bt-B),(xr-B+B*k,bt-B+B*k),(xr-B,bt))
arc((xl+A,bt),(xl+A-A*k,bt-A+A*k),(xl,bt-A));arc((xl,t+A),(xl+A-A*k,t+A-A*k),(xl+A,t))
pcbnew.SaveBoard(S+'/fit.kicad_pcb',b)
f=b.FindFootprintByReference('D1');print([(q.GetNumber(),q.GetPosition().x/1e6-OX,q.GetPosition().y/1e6-OY) for q in f.Pads()])
f=b.FindFootprintByReference('U3');print([(q.GetNumber(),q.GetPosition().x/1e6-OX,q.GetPosition().y/1e6-OY) for q in f.Pads()])
