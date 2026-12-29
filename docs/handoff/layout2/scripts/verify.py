import pcbnew,json,math,sys,collections
LD='/tmp/claude-1000/s/355935164456/scratchpad/r2/'
a=pcbnew.LoadBoard(LD+'proj/dopal-odpal-pcb.kicad_pcb');b=pcbnew.LoadBoard(LD+'w/final.kicad_pcb')
def nets(x): 
    r={}
    for f in x.GetFootprints():
        for p in f.Pads():
            if p.GetNumber(): r.setdefault((f.GetReference(),p.GetNumber()),set()).add(p.GetNetname())
    return r
A,B=nets(a),nets(b);print('pads',len(A),len(B),'diff',[(k,A.get(k),B.get(k)) for k in set(A)|set(B) if A.get(k)!=B.get(k)][:10])
fp=lambda x:{f.GetReference():(f.GetValue(),f.GetFPIDAsString()) for f in x.GetFootprints()}
Fa,Fb=fp(a),fp(b);print('footprint changes',{k:(Fa.get(k),Fb.get(k)) for k in sorted(set(Fa)|set(Fb)) if Fa.get(k)!=Fb.get(k)})
mm=1e6;X=lambda p:(p.x/mm-160,p.y/mm-100)
tr=[t for t in b.GetTracks() if t.Type()!=pcbnew.PCB_VIA_T];vi=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T]
print('tracks on In1',sum(b.GetLayerName(t.GetLayer())=='In1.Cu' for t in tr))
RF=('RF_C5','/pa_rf/RF_M1','/pa_rf/RF_M2','/pa_rf/RF_PAD','/pa_rf/PA_IN','/pa_rf/PA_OUT','/pa_rf/RF_A','/pa_rf/RF_ANT')
in1=None
for z in b.Zones():
    if z.GetZoneName()=='GND_IN1': in1=z.GetFilledPolysList(b.GetLayerID('In1.Cu'))
bad=0;n=0;L=0
for t in tr:
    if t.GetNetname() in RF:
        assert b.GetLayerName(t.GetLayer())=='F.Cu' and t.GetWidth()==155000,(t.GetNetname(),t.GetWidth())
        s,e=X(t.GetStart()),X(t.GetEnd());l=math.dist(s,e);L+=l;k=int(l/.05)+1;ux,uy=(e[0]-s[0])/l,(e[1]-s[1])/l
        for i in range(k+1):
            for o in [j*.1 for j in range(-4,5)]:
                x=s[0]+ux*l*i/k-uy*o;y=s[1]+uy*l*i/k+ux*o;n+=1
                if not in1.Contains(pcbnew.VECTOR2I(int((x+160)*mm),int((y+100)*mm))):bad+=1;last=(t.GetNetname(),round(x,2),round(y,2))
print('RF copper length %.2f, In1 samples within +-0.4mm %d missing %d'%(L,n,bad),last if bad else '')
for nn in ('USB_DP','USB_DM','/power/USB_DP_C','/power/USB_DM_C','/mcu/XTAL_N','/mcu/XTAL_P_U','/mcu/XTAL_P_Y')+tuple('/mcu/SPI'+k for k in('CLK','CS0','D','Q','WP','HD'))+RF:
    print(nn,'len %.2f'%sum(t.GetLength()/mm for t in tr if t.GetNetname()==nn),'vias',sum(v.GetNetname()==nn for v in vi))
for nn in('/power/VBAT_IN','/power/VBAT_F','/power/VBAT_P','VIN_PROT','/power/L1_SW','/power/L2_SW','+5V_PA','+5V_SYS','/power/VBUS','/power/SW_3V3','+3V3','GND'):
    w=collections.Counter(round(t.GetWidth()/mm,3) for t in tr if t.GetNetname()==nn);print(nn,'widths',dict(sorted(w.items())),'vias',sum(v.GetNetname()==nn for v in vi),'zones',sorted({z.GetZoneName() for z in b.Zones() if z.GetNetname()==nn}))
x0,y0,x1,y1=-51.95,.7,-49.9,2.5;print('keepout items',[t.GetNetname() for t in b.GetTracks() if t.GetBoundingBox().Intersects(pcbnew.BOX2I(pcbnew.VECTOR2I(int((x0+160)*mm),int((y0+100)*mm)),pcbnew.VECTOR2I(int((x1-x0)*mm),int((y1-y0)*mm))))])
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    for l in z.GetLayerSet().Seq():
        q=pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(l));c=q.Contains(pcbnew.VECTOR2I(int((x0+x1)/2*mm+160*mm),int(101.6*mm)));
        if c: print('FILL IN KEEPOUT',z.GetZoneName())
ms=[d for d in b.GetDrawings() if d.GetLayerName()=='B.Mask'];
for d in ms:
    s=d.GetPolyShape();print('mask area %.1f mm2'%(s.Area()/1e12));
    for v in vi:
        if v.GetNetname()!='GND' and s.Collide(v.GetPosition(),v.GetWidth(pcbnew.F_Cu)//2+int(.08*mm)): print('exposed/near non-GND via',v.GetNetname(),X(v.GetPosition()))
    for t in tr:
        if b.GetLayerName(t.GetLayer())=='B.Cu' and t.GetNetname()!='GND' and s.Collide(t.GetEffectiveShape(),int(.08*mm)): print('exposed track',t.GetNetname(),X(t.GetStart()))
# gaps between parts (pad to pad of different parts, same side)
g=[]
fs=list(b.GetFootprints())
for i,f in enumerate(fs):
    for h in fs[i+1:]:
        if f.IsFlipped()!=h.IsFlipped(): continue
        if math.dist(X(f.GetPosition()),X(h.GetPosition()))>14: continue
        m=min((math.hypot(max(0,abs((p.GetBoundingBox().GetCenter()-q.GetBoundingBox().GetCenter()).x)-(p.GetBoundingBox().GetWidth()+q.GetBoundingBox().GetWidth())//2),max(0,abs((p.GetBoundingBox().GetCenter()-q.GetBoundingBox().GetCenter()).y)-(p.GetBoundingBox().GetHeight()+q.GetBoundingBox().GetHeight())//2))/mm for p in f.Pads() for q in h.Pads()),default=9)
        if m<.42: g.append((round(m,2),f.GetReference(),h.GetReference()))
print('pad gaps <0.42',sorted(g))
bk=[f.GetReference() for f in fs if f.IsFlipped()];print('back parts',len(bk),sorted(bk))
print('pin1:',[(f.GetReference(),round(f.GetOrientationDegrees()),f.IsFlipped()) for f in fs if f.GetReference()[0] in 'UQDY'])
