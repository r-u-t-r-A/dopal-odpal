import pcbnew,math,collections
LD='/tmp/claude-1000/s/355935164456/scratchpad/r3/w/';mm=1e6;X=lambda p:(p.x/mm-160,p.y/mm-100);P=lambda x,y:pcbnew.VECTOR2I(int((x+160)*mm),int((y+100)*mm))
bs={n:pcbnew.LoadBoard(LD+n+'.kicad_pcb') for n in('trial','final')};b=bs['final']
def poly(b,net,L):
    s=pcbnew.SHAPE_POLY_SET()
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.GetNetname()==net and z.IsOnLayer(b.GetLayerID(L)): s.Append(pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(b.GetLayerID(L))))
    return s
# In1/In2 solidity under cutouts & RF
i1,i2=poly(b,'GND','In1.Cu'),poly(b,'GND','In2.Cu')
def cov(s,x0,x1,y0,y1):
    n=k=0;x=x0
    while x<=x1+1e-6:
        y=y0
        while y<=y1+1e-6: n+=1;k+=s.Contains(P(x,y));y+=.05
        x+=.05
    return '%d/%d'%(k,n)
viasG=[X(t.GetPosition()) for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T and t.GetNetname()=='GND']
for n,(x0,x1,y0,y1) in {'FL1.1':(-45,-43.95,.7,2.5),'FL1.3':(-48.25,-47.2,.7,2.5),'J6.1':(-49.85,-48.8,1.1,2.1)}.items():
    near=sorted((round(math.hypot(max(x0-a,0,a-x1),max(y0-c,0,c-y1)),2),round(a,2),round(c,2)) for a,c in viasG)
    print(n,'In2 GND under pad',cov(i2,x0,x1,y0,y1),'0.3 round',cov(i2,x0-.3,x1+.3,y0-.3,y1+.3),'In1 GND inside',cov(i1,x0+.05,x1-.05,y0+.05,y1-.05),'GND vias (centre to cutout edge)<=.8:',[q for q in near if q[0]<=.8])
# RF In1 coverage outside cutouts
bad=[];cut=[(-45,-43.95,.7,2.5),(-48.25,-47.2,.7,2.5),(-50.6,-48.8,.7,2.5)]
for t in b.GetTracks():
    if t.Type()!=pcbnew.PCB_VIA_T and ('RF_' in t.GetNetname() or t.GetNetname() in('/pa_rf/PA_IN','/pa_rf/PA_OUT')) and t.GetNetname()!='VDDA_RF' and t.GetLayerName()=='F.Cu' and t.GetWidth()==155000:
        s,e=X(t.GetStart()),X(t.GetEnd());l=math.dist(s,e);k=int(l/.05)+1
        for i in range(k+1):
            x,y=s[0]+(e[0]-s[0])*i/k,s[1]+(e[1]-s[1])*i/k
            for o in(-.35,-.2,0,.2,.35):
                if any(q[0]-.02<=x<=q[1]+.02 for q in cut): continue
                if not i1.Contains(P(x,y+o)): bad.append((t.GetNetname(),round(x,2),round(y+o,2)))
print('RF over In1 gaps outside cutouts',len(bad),bad[:5])
def pad(b,r,n): return next(p for p in b.FindFootprintByReference(r).Pads() if p.GetNumber()==n)
def dist(p,x,y): 
    s=p.GetEffectivePolygonShape() if hasattr(p,'GetEffectivePolygonShape') else p.GetEffectivePolygon(pcbnew.F_Cu);o=s.COutline(0);pp=[X(o.CPoint(i)) for i in range(o.PointCount())]
    if s.Contains(P(x,y)): return 0
    d=9
    for a,c in zip(pp,pp[1:]+pp[:1]):
        dx,dy=c[0]-a[0],c[1]-a[1];u=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy+1e-12)));d=min(d,math.hypot(x-a[0]-u*dx,y-a[1]-u*dy))
    return d
for r in('C46','C47','C48','C49','C50','R45'):
    out=[]
    for n,q in bs.items():
        vs=[X(t.GetPosition()) for t in q.GetTracks() if t.Type()==pcbnew.PCB_VIA_T and t.GetNetname()=='GND'];c=X(pad(q,r,'2').GetPosition())
        d,v=min((dist(pad(q,r,'2'),*v),v) for v in vs);out.append('%s: edge-to-via-centre %.2f, pad-centre %.2f @%.2f,%.2f'%(n,d,math.dist(c,v),*v))
    print(r+'.2',' | '.join(out))
for n,q in bs.items():
    for t in q.GetTracks():
        if t.Type()==pcbnew.PCB_VIA_T and t.GetNetname() in('PA_EN','VBAT_ADC','/power/EN_5V'):
            c=X(t.GetPosition());d=dist(pad(q,'FL1','1'),*c)
            if d<4: print(n,t.GetNetname(),[round(v,2) for v in c],'copper gap to FL1.1 %.3f'%(d-t.GetWidth(pcbnew.F_Cu)/2/mm))
# J1.2 spokes
p=pad(b,'J1','2');bb=p.GetBoundingBox();o=X(p.GetPosition());rad=bb.GetWidth()/2/mm;print('J1.2 dia',rad*2,'drill',p.GetDrillSize().x/mm)
for L in('F.Cu','In1.Cu','In2.Cu','B.Cu'):
    s=poly(b,'GND',L);r=rad+.15;N=7200;h=[s.Contains(P(o[0]+r*math.cos(2*math.pi*i/N),o[1]+r*math.sin(2*math.pi*i/N))) for i in range(N)]
    a=[];st=next(i for i in range(N) if not h[i]) if not all(h) else 0;c=0
    for i in range(N+1):
        if h[(st+i)%N]: c+=1
        elif c: a.append(round(c/N*2*math.pi*r,2));c=0
    print(' ',L,'spoke arc widths in the gap ring',a)
for m in ('trial','final'):
    fs={f.GetReference():(X(f.GetPosition()),f.GetOrientationDegrees(),f.IsFlipped()) for f in bs[m].GetFootprints()};bs[m]=fs if False else bs[m]
    if m=='trial': T0=fs
print('moved',[(k,[tuple(round(v,3) for v in T0[k][0]),tuple(round(v,3) for v in fs[k][0])]) for k in fs if math.dist(T0[k][0],fs[k][0])>1e-4 or T0[k][1:]!=fs[k][1:]])
print('hole-hole/thermal ok; exposed-mask check:')
