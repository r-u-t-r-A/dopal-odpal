import pcbnew,sys
L="/home/ruter/dopał-odpał/dopal-odpal-pcb/dopal-odpal-pcb.kicad_pcb"
S="/tmp/claude-1000/s/355935164456/scratchpad/floorplan/fit.kicad_pcb"
a=pcbnew.LoadBoard(sys.argv[1] if len(sys.argv)>1 else L);b=pcbnew.LoadBoard(S)
A={f.GetReference():f for f in a.GetFootprints()};B={f.GetReference():f for f in b.GetFootprints()}
print(len(A),len(B),set(A)^set(B)); bad=0
for r,g in B.items():
    f=A[r]
    p=f.GetPosition();q=g.GetPosition();dx=p.x-q.x-60_000_000;dy=p.y-q.y
    if abs(dx)>5000 or abs(dy)>5000 or f.GetLayer()!=g.GetLayer() or abs((f.GetOrientationDegrees()-g.GetOrientationDegrees()+180)%360-180)>.01: print('POSE',r,dx/1e6,dy/1e6,f.GetLayerName(),f.GetOrientationDegrees(),g.GetOrientationDegrees());bad+=1
    k=lambda F,ox:sorted((x.GetNumber(),round((x.GetPosition().x-ox)/1e4),round(x.GetPosition().y/1e4),x.GetNetname()) for x in F.Pads())
    P,Q=k(f,60_000_000),k(g,0)
    m=[(u,v) for u,v in zip(P,Q) if u[0]!=v[0] or u[3]!=v[3] or abs(u[1]-v[1])>1 or abs(u[2]-v[2])>1]
    if len(P)!=len(Q) or m: print('PADS',r,m[:3]);bad+=1
print('mismatch',bad)
for r in sorted(A):
    if r[0] in'UDQJYFLS' and not r.startswith('TP') and r not in('J3',):
        f=A[r];o=[(x.GetNumber(),round(x.GetPosition().x/1e6-160,2),round(x.GetPosition().y/1e6-100,2),x.GetNetname()) for x in f.Pads() if x.GetNumber() in('1','A1','2','3')][:4]
        print(r,f.GetLayerName(),f.GetOrientationDegrees(),o)
