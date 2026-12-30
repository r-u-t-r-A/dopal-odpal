# usage: fp verify.py FINAL.kicad_pcb STAGE2.kicad_pcb   reads only the saved boards; does not use spec.py
import sys,re,math,collections
from pcbnew import *
b=LoadBoard(sys.argv[1]);a=LoadBoard(sys.argv[2]);mm=ToMM;err=0
def ck(c,m):
    global err
    print('PASS' if c else 'FAIL',m);err+=not c
FP=b.FindFootprintByReference
last=lambda p:p.GetNetname().split('/')[-1]
net=lambda r:{p.GetNumber():last(p) for p in FP(r).Pads()}
pos=lambda p:(mm(p.GetPosition().x),mm(p.GetPosition().y))
U={9:0,10:1,11:2,12:3,13:4,14:5,15:6,16:7,17:8,18:9,19:10,20:11,21:12,33:23,34:24,35:25,36:26,37:27,38:28}   # ESP32-C5 pin -> GPIO
u=net('U4');io={u[str(p)]:g for p,g in U.items()}
def series(r):                      # resistor that carries a GPIO on to another net
    n=net(r)
    for x,y in((n['1'],n['2']),(n['2'],n['1'])):
        if x in io and y not in io: io[y]=io[x];print('series',r,x,'->',y);return
for r in('R43','R25','R26'): series(r)
D={'D0':1,'D1':0,'D2':25,'D3':7,'D4':23,'D5':24,'D6':11,'D7':12,'D8':8,'D9':9,'D10':10}
PW={'+3V3':'3V3','GND':'GND','+5V_SYS':'5V'}
Tx=[t for t in b.GetDrawings() if t.GetClass()=='PCB_TEXT'];tx=[]
for t in Tx:
    c=t.GetBoundingBox().GetCenter();tx.append((t.GetText(),t.GetLayerName()[0],mm(c.x),mm(c.y)))
ck(all(t.GetLayerName() in('F.Silkscreen','B.Silkscreen') for t in Tx),'all board text on silkscreen')
ck(all(t.IsMirrored()==(t.GetLayerName()[0]=='B') for t in Tx),'back text mirrored, front text not')
ck(all(t.GetTextHeight()>=800000 and t.GetTextThickness()>=120000 for t in Tx),f'text at least 0.8 mm / 0.12 mm (smallest {min(mm(t.GetTextHeight()) for t in Tx)} / {min(mm(t.GetTextThickness()) for t in Tx)}, widths from {min(mm(t.GetTextWidth()) for t in Tx)})')
J3=list(FP('J3').Pads());seen=collections.defaultdict(list)
for s,sd,x,y in tx:
    if sd!='B' or x<151 or not re.fullmatch(r'D?\d+|3V3|5V|GND',s) or 96<y<104: continue
    d=sorted((math.hypot(pos(p)[0]-x,pos(p)[1]-y),p.GetNumber(),last(p)) for p in J3);n=d[0][2]
    isname=not s.isdigit();want=(PW.get(n) or [k for k,v in D.items() if v==io[n]][0]) if isname else str(io.get(n))
    seen[d[0][1]].append('name' if isname else 'gpio');ck(s==want,f'back "{s}" at J3.{d[0][1]} net {n} (distance {d[0][0]:.2f}, next J3.{d[1][1]} {d[1][0]:.2f})')
for p in J3: ck(sorted(seen[p.GetNumber()])==(['name'] if last(p) in PW else ['gpio','name']),f'J3.{p.GetNumber()} has {seen[p.GetNumber()]}')
al=[t[0] for t in tx]
for pre,n in (('VBAT','VBAT_ADC'),('PA EN','PA_HB'),('PA DET','DET_ADC'),('TEMP','NTC_ADC'),('LED','LED_N')):
    t=[t for t in al if t.startswith(pre+'=')];ck(len(t)==1 and re.search(rf'=IO{io[n]}\b',t[0]),f'{t}: net {n} is GPIO{io[n]}')
print('  PA_EN chain: C20',net('C20'),'R20',net('R20'),'D6',net('D6'))
def val(r): m=re.match(r'([\d.]+)k',FP(r).GetValue());return float(m[1])
ck(net('R18')['1'] in net('R19').values() or net('R18')['2'] in net('R19').values(),f'R18 {net("R18")} R19 {net("R19")}');k=(val('R18')+val('R19'))/val('R19');ck(any(f'x{k:.3f}' in t for t in al),f'divider x{k:.3f}')
for lab,r in(('RST','EN'),('BOOT','BOOT')):
    t=[z for z in tx if z[0]==lab][0];c=sorted((math.hypot(f.GetPosition().x/1e6-t[2],f.GetPosition().y/1e6-t[3]),f.GetReference(),net(f.GetReference())) for f in b.GetFootprints() if f.GetReference()[:2]=='SW')
    ck(r in c[0][2].values(),f'{lab} nearest {c[0]}, other {c[1][0]:.2f}')
ck(u['7']=='EN' and io['BOOT']==28,'EN is U4.7, BOOT is GPIO28')
for r,sg,sd in(('J4',1,'F'),('J5',-1,'B')):
    P=[p for p in FP(r).Pads() if p.GetNumber() in('1','2','3')];o=' '.join(PW.get(n) or f'IO{io[n]}' for _,n in sorted((sg*pos(p)[0],last(p)) for p in P))
    full=[z[0] for z in tx if z[1]==sd and len(z[0])>9 and 'IO4' in z[0]]
    ck(all(z.endswith(o) for z in full) and (full or sd=='F'),f'{r} pads left to right as seen: {o}; printed: {full}')
    for z in tx:
        if z[1]==sd and z[0] in('GND','IO3') and 138<z[2]<149 and 95<z[3]<99:
            p=min(P,key=lambda p:abs(pos(p)[0]-z[2]));n=last(p);ck((PW.get(n) or f'IO{io[n]}')==z[0],f'{sd} "{z[0]}" beside {r}.{p.GetNumber()} {n}')
for g in FP('J1').GraphicalItems():
    if g.GetClass()=='PCB_TEXT' and g.GetText() in '+-':
        p=min(FP('J1').Pads(),key=lambda p:abs(p.GetPosition().x-g.GetPosition().x));ck((g.GetText()=='-')==(last(p)=='GND'),f'J1 {g.GetText()} beside {last(p)}')
TP={'GND':'GND','PA EN':'PA_EN','3V3':'+3V3','VREF':'VREF_PA','5VPA':'+5V_PA','VIN':'VIN_PROT'};got=set()
for f in b.GetFootprints():
    if f.GetReference()[:2]!='TP': continue
    sd='B' if f.IsFlipped() else 'F';x,y=pos(f);n=net(f.GetReference())['1'];w=[k for k,v in TP.items() if v==n][0]
    d=min((math.hypot(z[2]-x,z[3]-y),z[0]) for z in tx if z[1]==sd and z[0]==w);ck(d[0]<2.6,f'{f.GetReference()} {n}: "{w}" at {d[0]:.2f} mm')
t=[z for z in tx if z[0]=='ANT FIRST' and z[1]=='F'][0];ck(math.hypot(t[2]-pos(FP('J6'))[0],t[3]-pos(FP('J6'))[1])<2.5,'ANT FIRST beside J6')
vis=[(f.GetReference(),t.GetName()) for f in b.GetFootprints() for t in f.GetFields() if t.IsVisible() and 'Silk' in t.GetLayerName()];ck(not vis,f'no references or values on silkscreen {vis}')
reft=[t.GetText() for f in b.GetFootprints() for t in f.GraphicalItems() if t.GetClass()=='PCB_TEXT' and t.GetLayer() in(F_SilkS,B_SilkS) and t.GetText() not in '+-'];ck(not reft,f'no other footprint silkscreen text {reft}')
for r in('U4','U8','Y1','U5','Q1','L1','J2'):       # pin 1 dot: nearest pad of all parts on that side must be pin 1 of its own part
    f=FP(r);g=[g for g in f.GraphicalItems() if g.GetLayer()==F_SilkS and g.GetClass()=='PCB_SHAPE' and g.GetShape()==SHAPE_T_CIRCLE][0];c=g.GetCenter()
    d=sorted((math.hypot(max(abs(p.GetPosition().x-c.x)-p.GetBoundingBox().GetWidth()/2,0),max(abs(p.GetPosition().y-c.y)-p.GetBoundingBox().GetHeight()/2,0))/1e6,p.GetNumber()) for p in f.Pads())
    ck(d[0][1] in('1','A1','B12','A12','B1'),f'{r} dot nearest own pad {d[0][1]} ({d[0][0]:.2f}), next {d[1][1]} ({d[1][0]:.2f})')
# ---- everything except silkscreen identical to stage 2
def shp(o,L):
    s=SHAPE_POLY_SET();o.TransformShapeToPolygon(s,L,0,5000,ERROR_OUTSIDE);return hash(s.Format())
def state(b):
    S={}
    S['tracks and vias']=sorted((t.GetClass(),t.GetNetname(),t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y,t.GetWidth(F_Cu) if t.GetClass()=='PCB_VIA' else t.GetWidth(),t.GetDrill() if t.GetClass()=='PCB_VIA' else 0,t.GetLayerName(),t.m_Uuid.AsString()) for t in b.GetTracks())
    S['placement']=sorted((f.GetReference(),f.GetValue(),f.GetFPIDAsString(),f.GetPosition().x,f.GetPosition().y,f.GetOrientationDegrees(),f.GetLayer()) for f in b.GetFootprints())
    S['pads']=sorted((f.GetReference(),p.GetNumber(),p.GetNetname(),p.GetPosition().x,p.GetPosition().y,p.GetDrillSizeX(),p.GetDrillSizeY(),str(p.GetLayerSet().FmtHex()),shp(p,F_Cu),shp(p,B_Cu),shp(p,F_Mask),shp(p,B_Mask)) for f in b.GetFootprints() for p in f.Pads())
    S['zones and fills']=sorted((z.GetNetname(),z.GetZoneName(),z.GetAssignedPriority(),z.GetIsRuleArea(),hash(z.Outline().Format()),tuple(hash(z.GetFilledPolysList(L).Format()) for L in z.GetLayerSet().CuStack())) for z in b.Zones())
    S['other drawings']=sorted((d.GetClass(),d.GetLayerName(),d.GetStart().x,d.GetStart().y,d.GetEnd().x,d.GetEnd().y,hash(d.GetPolyShape().Format()) if d.GetShape()==SHAPE_T_POLY else 0) for d in b.GetDrawings() if d.GetClass()=='PCB_SHAPE' and d.GetLayer() not in(F_SilkS,B_SilkS))
    S['netlist']=sorted(str(n) for n in b.GetNetsByName())
    return S
x,y=state(a),state(b)
for k in x: ck(x[k]==y[k] and len(x[k])>0,f'same as input board: {k} ({len(x[k])})')
sk=lambda b:{(f.GetReference(),g.m_Uuid.AsString()):(g.GetClass(),g.GetPosition().x,g.GetPosition().y,g.GetEnd().x if g.GetClass()=='PCB_SHAPE' else 0) for f in b.GetFootprints() for g in f.GraphicalItems() if g.GetLayer() in(F_SilkS,B_SilkS)}
p,q=sk(a),sk(b);print('footprint silkscreen removed:',collections.Counter(k[0] for k in p if k not in q),'changed:',[k[0] for k in q if p.get(k)!=q[k]])
print('ERRORS',err)
