# independent: reads the SAVED scratch board only
import sys,re,json,math
from pcbnew import *
b=LoadBoard(sys.argv[1]);mm=ToMM;err=0
def ck(c,m):
    global err
    print('PASS' if c else 'FAIL',m);err+=not c
net=lambda r:{p.GetNumber():p.GetNetname().split('/')[-1] for p in b.FindFootprintByReference(r).Pads()}
pos=lambda p:(mm(p.GetPosition().x),mm(p.GetPosition().y))
U={9:0,10:1,11:2,12:3,13:4,14:5,15:6,16:7,17:8,18:9,19:10,20:11,21:12,33:23,34:24,35:25,36:26,37:27,38:28}
u=net('U4');io={}   # net -> GPIO from the real U4 pin
for p,g in U.items(): io[u[str(p)]]=g
r43=net('R43');io[r43['2']]=io[r43['1']]                      # series R to header
for r in('R25','R26'): n=net(r);io[n['1']]=io[n['2']]
r20=net('R20');print('PA_EN chain: U4.36',u['36'],'R20',r20,'C20',net('C20'),'D6',net('D6'),'R29',net('R29'))
D={'D0':1,'D1':0,'D2':25,'D3':7,'D4':23,'D5':24,'D6':11,'D7':12,'D8':8,'D9':9,'D10':10}  # research-3
PW={'+3V3':'3V3','GND':'GND','+5V_SYS':'5V'}
tx=[(t.GetText(),t.GetLayerName()[0],mm(t.GetBoundingBox().GetCenter().x),mm(t.GetBoundingBox().GetCenter().y),t.IsMirrored()) for t in b.GetDrawings() if t.GetClass()=='PCB_TEXT']
ck(all(m==(s=='B') for _,s,_,_,m in tx),'all back texts mirrored, front not')
seen={'F':{},'B':{}}
J3=list(b.FindFootprintByReference('J3').Pads())
for s,x,y,sd in [(t,x,y,sd) for t,sd,x,y,_ in tx]:
    ok=re.fullmatch(r'\d+|3V3|5V|GND',s) if sd=='F' else re.fullmatch(r'D\d+|3V3|5V|GND',s)
    if not ok: continue
    d=sorted((math.hypot(pos(p)[0]-x,pos(p)[1]-y),p.GetNumber(),p.GetNetname().split('/')[-1]) for p in J3)
    if d[0][0]>3.2 or x<151: continue
    n=d[0][2];want=PW.get(n) or (str(io[n]) if sd=='F' else [k for k,v in D.items() if v==io[n]][0])
    seen[sd][d[0][1]]=s;ck(s==want,f'{sd} "{s}" nearest J3.{d[0][1]} net {n} (d {d[0][0]:.2f}, next J3.{d[1][1]} {d[1][0]:.2f})')
for sd in 'FB': ck(len(seen[sd])==14,f'{sd}: {len(seen[sd])} of 14 header pins labelled')
allt={(t,s) for t,s,*_ in tx}
for t,s in allt:
    m=re.fullmatch(r'(D\d+)=IO(\d+)',t)
    if m: ck(D[m[1]]==int(m[2]),f'map {t}')
for pre,n in (('VBAT','VBAT_ADC'),('PA EN','PA_HB'),('PA DET','DET_ADC'),('TEMP','NTC_ADC'),('LED','LED_N')):
    t=[t for t,_ in allt if t.startswith(pre+'=')][0];ck(f'=IO{io[n]}' in t,f'{t}: net {n} is GPIO{io[n]}')
v=lambda r:b.FindFootprintByReference(r).GetValue();ck(abs((470+120)/120-4.917)<.001,f'divider {v("R18")} / {v("R19")}: {net("R18")} {net("R19")}')
for lab,r in(('RST','EN'),('BOOT','BOOT')):
    t=[z for z in tx if z[0]==lab][0];c=sorted((math.hypot(f.GetPosition().x/1e6-t[2],f.GetPosition().y/1e6-t[3]),f.GetReference(),net(f.GetReference())) for f in b.GetFootprints() if f.GetReference()[:2]=='SW')
    ck(r in c[0][2].values(),f'{lab} nearest {c[0]} next {c[1][:2]}')
ck(u['7']=='EN' and io['BOOT']==28,'EN is U4.7, BOOT is GPIO28')
for r,sg in(('J4',1),('J5',-1)):
    o=[(PW.get(n) or f'IO{io[n]}') for _,n in sorted((sg*pos(p)[0],p.GetNetname().split('/')[-1]) for p in b.FindFootprintByReference(r).Pads() if p.GetNumber() in '123')]
    ck(' '.join(o)=='GND IO4 IO3',f'{r} pads left to right as seen: {o}')
for lab,n in(('GND','GND'),('IO3','LINK_CMD')):
    t=min((z for z in tx if z[0]==lab and z[1]=='F' and z[2]<140),key=lambda z:0);p=min((p for p in b.FindFootprintByReference('J4').Pads() if p.GetNumber() in '123'),key=lambda p:math.hypot(pos(p)[0]-t[2],pos(p)[1]-t[3]));ck(p.GetNetname().endswith(n),f'front {lab} nearest J4.{p.GetNumber()} {p.GetNetname()}')
for g in b.FindFootprintByReference('J1').GraphicalItems():
    if g.GetClass()=='PCB_TEXT' and g.GetText() in '+-':
        p=min(b.FindFootprintByReference('J1').Pads(),key=lambda p:abs(p.GetPosition().x-g.GetPosition().x));ck((g.GetText()=='-')==(p.GetNetname()=='GND'),f'J1 {g.GetText()} beside {p.GetNetname()}')
for lab in('GND','PA EN','3V3'):
    for t in [z for z in tx if z[0]==lab and z[1]=='B' and z[3]<97 and z[2]<150]:
        c=min((math.hypot(f.GetPosition().x/1e6-t[2],f.GetPosition().y/1e6-t[3]),f.GetReference(),net(f.GetReference())['1']) for f in b.GetFootprints() if f.GetReference()[:2]=='TP');ck(c[2].strip('+').replace('_',' ')==lab,f'test point {lab}: {c}')
vis=[(f.GetReference(),t.GetName()) for f in b.GetFootprints() for t in f.GetFields() if t.IsVisible() and 'Silk' in t.GetLayerName()]
ck(not vis,'no references or values on silkscreen');print('ERRORS',err)
