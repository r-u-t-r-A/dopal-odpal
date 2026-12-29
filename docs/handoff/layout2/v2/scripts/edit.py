import pcbnew,json,math
LD='/tmp/claude-1000/s/355935164456/scratchpad/r3/w/'
b=pcbnew.LoadBoard(LD+'trial.kicad_pcb');mm=lambda v:int(round(v*1e6));V=lambda x,y:pcbnew.VECTOR2I(mm(160+x),mm(100+y));X=lambda p:(p.x/1e6-160,p.y/1e6-100)
isv=lambda t:t.Type()==pcbnew.PCB_VIA_T
def dv(net,x,y):
    n=0
    for t in list(b.GetTracks()):
        if isv(t) and t.GetNetname()==net and math.dist(X(t.GetPosition()),(x,y))<.03: b.Delete(t);n+=1
    assert n==1,(net,x,y,n)
def dt(net,L,f):
    n=0
    for t in list(b.GetTracks()):
        if not isv(t) and t.GetNetname()==net and (L is None or t.GetLayerName()==L):
            a,c=X(t.GetStart()),X(t.GetEnd())
            if f(min(a[0],c[0]),max(a[0],c[0]),min(a[1],c[1]),max(a[1],c[1])): b.Delete(t);n+=1
    print('rip',net,L,n);assert n
def v(net,x,y,d=.45,h=.2):
    q=pcbnew.PCB_VIA(b);q.SetPosition(V(x,y));q.SetWidth(mm(d));q.SetDrill(mm(h));q.SetNet(b.FindNet(net));b.Add(q)
def t(net,L,w,*p):
    for a,c in zip(p,p[1:]):
        q=pcbnew.PCB_TRACK(b);q.SetNet(b.FindNet(net));q.SetLayer(b.GetLayerID(L));q.SetWidth(mm(w));q.SetStart(V(*a));q.SetEnd(V(*c));b.Add(q)
F,B,I2='F.Cu','B.Cu','In2.Cu';P='/power/';M='/mcu/'
fp=lambda r:b.FindFootprintByReference(r)
al=lambda *a:True
# 1 RF filter grounds
dt('GND',F,lambda x0,x1,y0,y1:x0>-23 and x1<-20.2 and y0>-3.55 and y1<-1.05)
dv('+3V3',-20.87,-1.37);dv('+3V3',-20.87,-2.36);dt('+3V3',F,lambda x0,x1,y0,y1:abs(x0+21.27)<.01 and abs(x1+20.87)<.01)
t('GND',F,.5,(-20.23,-2.85),(-20.23,-1.87));t('GND',F,.45,(-20.6,-2.36),(-20.13,-2.36));v('GND',-20.6,-2.36);v('GND',-20.13,-2.36);t('GND',F,.3,(-20.8,-3.6),(-20.3,-3.0))
t('GND',F,.5,(-22.23,-2.87),(-22.23,-.93));t('GND',F,.5,(-23.25,-.93),(-22.23,-.93));v('GND',-22.72,-1.895);t('GND',F,.45,(-22.72,-1.895),(-22.23,-1.895));t('GND',F,.4,(-22.81,-.5),(-22.81,-.93))
v('+3V3',-20.76,-.93);v('+3V3',-21.04,-1.415);t('+3V3',F,.4,(-21.05,-1.415),(-21.27,-1.415))
r=fp('R26');r.SetPosition(V(-22.2,-2.6))
dt(M+'LINK_RSP_MCU',B,lambda x0,x1,y0,y1:x1<=-19.29);dt(M+'LINK_CMD_MCU',B,lambda x0,x1,y0,y1:x1<=-19.74 and y1<.5);dt(M+'LINK_RSP',B,lambda x0,x1,y0,y1:x0>-24.1)
dt('VBAT_ADC',B,lambda x0,x1,y0,y1:x1<=-19.29);dv('VBAT_ADC',-32.75,-5.4);dt(M+'LINK_CMD',B,lambda x0,x1,y0,y1:x0>-24.1)
# 2 vias beside FL1.1
dv('PA_EN',-44.3,.2);dv('VBAT_ADC',-44.9,.25);dv(P+'EN_5V',-44.3,-.45)
dt('PA_EN',F,lambda x0,x1,y0,y1:x1<-41.46);dt('PA_EN',I2,al);dv('PA_EN',-41.4,-7.15);dt('PA_EN',B,lambda x0,x1,y0,y1:x1<-32.25);dt('VBAT_ADC',I2,al);dt('VBAT_ADC',F,lambda x0,x1,y0,y1:x1<-44)
dt(P+'EN_5V',B,lambda x0,x1,y0,y1:x1<-44.2 and y1>-.95);dt(P+'EN_5V',B,lambda x0,x1,y0,y1:abs(x0+44.52)<.01 and y1>-1.2+.05 and y0<-2) ;t(P+'EN_5V',B,.15,(-44.52,-1.17),(-44.52,-2.17))
dt(P+'EN_5V',F,lambda x0,x1,y0,y1:x0<-44 and x1>-43 and y0>-.5)
v(P+'EN_5V',-44.66,-1.67);t(P+'EN_5V',B,.15,(-44.52,-1.67),(-44.66,-1.67));v('PA_EN',-44.2,-.47);v('VBAT_ADC',-44.84,-.3);t('VBAT_ADC',F,.15,(-45.3,-1.0),(-44.84,-.55),(-44.84,-.3));t(P+'EN_5V',B,.12,(-49.3,-.5),(-49.3,-.75),(-49.175,-.875),(-46.2,-.875),(-45.83,-.5),(-45.5,-.487),(-45.36,-.455),(-44.87,-.838),(-44.6,-1.0))
t('PA_EN',F,.15,(-41.45,0),(-43.1,0),(-43.5,-.36),(-44.2,-.47));dt(P+'EN_5V',F,lambda x0,x1,y0,y1:abs(x0+42.95)<.01 and y1<-.4);t(P+'EN_5V',F,.15,(-42.79,-.65),(-42.86,-.72),(-43.7,-.72),(-44.02,-1.04),(-44.36,-1.2),(-44.66,-1.5),(-44.66,-1.67))
dv('GND',-43.85,-1.12);v('GND',-43.8,-2.49)
for x,y in((-44.7,.3),(-44.2,.3),(-43.68,.24)): v('GND',x,y)
# 3 vias round the In1 cutouts
dv('GND',-43.3,2.4);v('GND',-43.5,2.28);v('GND',-44.2,2.9);v('GND',-45.4,1.6)
dv('GND',-49.05,.6);v('GND',-48.68,.6);v('GND',-48.68,2.6);v('GND',-46.79,1.6)
for d in b.GetDrawings():
    if d.GetLayerName()=='B.Mask':
        q=d.GetPolyShape().COutline(0);pp=[X(q.CPoint(i)) for i in range(q.PointCount())]
        d.SetPolyPoints([V(-43.8 if abs(x+43.95)<.01 else x,y) for x,y in pp])
# 4 U4 pins 1/3
dv('GND',-17.2,5.31);v('+3V3',-17.38,4.94)
def zone(n,net,L,pr,pts,clr,mw):
    z=pcbnew.ZONE(b);z.SetLayer(b.GetLayerID(L));z.SetNet(b.FindNet(net));z.SetAssignedPriority(pr);z.SetLocalClearance(mm(clr));z.SetMinThickness(mm(mw));z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL);z.SetThermalReliefGap(mm(.25));z.SetThermalReliefSpokeWidth(mm(.4));z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS);z.SetZoneName(n);z.Outline().NewOutline()
    for p in pts: z.Outline().Append(V(*p))
    b.Add(z)
zone('3V3_U4P1_F','+3V3',F,12,[(-17.32,2.9),(-17.08,2.9),(-17.08,3.36),(-16.52,3.36),(-16.52,2.9),(-16.29,2.9),(-16.25,3.4),(-16.62,3.85),(-17.05,3.85),(-17.05,5.2),(-18.2,5.2),(-18.2,3.68),(-17.64,3.55),(-17.32,3.36)],.1,.15)
for z in b.Zones():
    if z.GetZoneName()=='3V3_IN2':
        o=z.Outline().COutline(0);pts=[X(o.CPoint(i)) for i in range(o.PointCount())];new=[]
        for p in pts:
            if abs(p[0]+17.7)<.01 and abs(p[1]-4.8)<.01: new+=[(-17.0,4.8),(-17.0,5.25),(-17.7,5.25)]
            else: new.append(p)
        assert len(new)==len(pts)+2;z.Outline().RemoveAllContours();z.Outline().NewOutline();[z.Outline().Append(V(*p)) for p in new]
# 6 TP5
dt('/pa_rf/VREF_PA',I2,al);dt('/pa_rf/VREF_PA',B,al);dv('/pa_rf/VREF_PA',-40.9,-6.2)
dv('/pa_rf/VREF_PA',-33.35,-5.45);dt('/pa_rf/VREF_PA',F,lambda x0,x1,y0,y1:abs(x0+33.35)<.01 and abs(x1+33.35)<.01);fp('TP4').SetPosition(V(-40.15,-6.4));fp('TP5').SetPosition(V(-33.3,-5.62));dv('GND',-33.95,-5.7);v('GND',-34.75,-4.725)
v('/pa_rf/VREF_PA',-32.65,-5.3);t('/pa_rf/VREF_PA',F,.25,(-32.65,-5.3),(-32.65,-4.75));t('/pa_rf/VREF_PA',B,.25,(-32.65,-5.3),(-33.1,-5.55))
# 7 GPIO10
#dt(M+'GPIO10',None,lambda x0,x1,y0,y1:x1>-10.5 and y0>-1 or x1>-10.6);dv(M+'GPIO10',-9.3,-.85)
# 8 chokes in the power pours
dv('VIN_PROT',-46.11,-1.4)
dv('GND',-33.95,-7.9);dv('GND',-33.95,-7.35);dv('GND',-33.6,-7.6);dt('GND',B,lambda x0,x1,y0,y1:abs(x1+33.6)<.01 and y0<-7.5)
v('GND',-34.55,-6.735);v('GND',-34.05,-6.735);t('GND',F,.4,(-34.55,-6.735),(-34.05,-6.735));t('GND',B,.3,(-34.6,-7.5),(-34.55,-6.735));t('GND',F,.4,(-34.75,-7.2),(-34.75,-6.3));t('GND',F,.4,(-34.75,-5.2),(-34.75,-4.2))
dv('GND',-38.05,5.6);dv('GND',-38.05,7.0);v('GND',-37.8,7.05);v('GND',-37.3,7.05);t('GND',F,.4,(-37.8,7.05),(-37.75,6.5));t('GND',F,.4,(-37.3,7.05),(-37.3,6.5))
dv('GND',1.85,-3.1);t('GND',F,.4,(2.6,-3.9),(3.1,-4.35))
t('VIN_PROT',F,.26,(-49.25,-3.5),(-49.25,-3.24))
# J1.2: keep via rings out of the relief gap
for q in list(b.GetTracks()):
    if isv(q) and q.GetNetname()=='GND':
        x,y=X(q.GetPosition())
        if abs(x+42.4)<.06 and y>4.3: q.SetPosition(V(-42.72,y))
        elif abs(x+39.35)<.06 and y>4.2: b.Delete(q)
for x,y in((-39.35,5.93),(-39.35,6.49),(-43.28,4.95),(-43.28,5.65),(-43.28,6.6),(-43.28,7.3),(-43.28,7.9)): v('GND',x,y,.55,.3)
def repts(name,fn):
    for z in b.Zones():
        if z.GetZoneName()==name:
            o=z.Outline().COutline(0);old=[X(o.CPoint(i)) for i in range(o.PointCount())];new=fn(old);assert new!=old,name
            z.Outline().RemoveAllContours();z.Outline().NewOutline();[z.Outline().Append(V(*q)) for q in new]
near=lambda q,x,y:math.dist(q,(x,y))<.01
def ins(old,x,y,pts):
    r=[]
    for q in old: r+=pts if near(q,x,y) else [q]
    return r
repts('5V_IN2',lambda o:ins(o,-32.3,6.3,[(-33.35,6.3),(-33.35,2.5),(-32.3,1.6)]))
repts('5V_F_BOT',lambda o:[(-38.93 if abs(x+38.75)<.01 else x,y) for x,y in o])
repts('VIN_F',lambda o:ins(o,-49.32,-3.45,[(-49.42,-3.3),(-49.42,-4.6),(-49.0,-4.6),(-49.0,-3.45)]))
def J1gap(f):   # this pcbnew has no working setter for the pad gap: write it in the saved scratch file, then refill
    global b
    s=open(f).read();i=s.index('(property "Reference" "J1"');j=s.index('(pad "2"',i);k=s.index('(thermal_bridge_width 1)',j);assert k-j<1500
    s=s[:k]+'(thermal_bridge_width 1)\n\t\t\t(thermal_gap 0.3)'+s[k+len('(thermal_bridge_width 1)'):];open(f,'w').write(s)
    b=pcbnew.LoadBoard(f);print('J1 gap',[p.GetLocalThermalGapOverride() for p in b.FindFootprintByReference('J1').Pads()]);pcbnew.ZONE_FILLER(b).Fill(b.Zones());b.Save(f)
# 5 thermal pads
SOL={'C59','C5','C9','C14','C15','C60','R45','C70','C71','R71','R73','C75','C1','C6','C7','C8','C10','C11','C12','C13','C36','C37'}|{f'C{i}' for i in range(30,34)}|{f'C{i}' for i in range(41,54)}
OV=[];SO=[]
for f in b.GetFootprints():
    r=f.GetReference()
    for p in f.Pads():
        if p.GetNetname()!='GND': continue
        s=None
        if r=='J1' and p.GetNumber()=='2': s=(1.0,.3)
        elif (r[0] in 'CR' or r=='NTC1') and r not in SOL: s=(.35,.25)
        if r in('FL1','J6'): p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL);SO.append((r,p.GetNumber()))
        if s: p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_THERMAL);p.SetLocalThermalSpokeWidthOverride(mm(s[0]));OV.append((r,p.GetNumber(),*s))
json.dump(OV,open(LD+'ov.json','w'));print(len(OV),sorted({o[0] for o in OV}))
pcbnew.ZONE_FILLER(b).Fill(b.Zones());b.Save(LD+'e1.kicad_pcb');J1gap(LD+'e1.kicad_pcb')
