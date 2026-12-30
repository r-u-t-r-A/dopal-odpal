# usage: fp apply.py IN.kicad_pcb OUT.kicad_pcb   (absolute paths). Adds the silkscreen of spec.py; touches nothing else.
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pcbnew import *
import spec
b=LoadBoard(sys.argv[1]);V=lambda x,y:VECTOR2I(FromMM(float(x)),FromMM(float(y)))
if any(d.GetClass()=='PCB_TEXT' and d.GetLayer() in(F_SilkS,B_SilkS) for d in b.GetDrawings()): sys.exit('input already has board silkscreen text')
# GPIO of each header pin, from the real U4 pin (ESP32-C5 QFN-48) on the same net; J3.7 goes through R43
U={9:0,10:1,11:2,12:3,13:4,14:5,15:6,16:7,17:8,18:9,19:10,20:11,21:12,33:23,34:24,35:25,36:26,37:27,38:28}
nets=lambda r:{p.GetNumber():p.GetNetname() for p in b.FindFootprintByReference(r).Pads()}
u=nets('U4');io={u[str(p)]:g for p,g in U.items()};r=nets('R43')
for a,c in(('1','2'),('2','1')):
    if r[a] in io: io.setdefault(r[c],io[r[a]])
D={1:0,0:1,25:2,7:3,23:4,24:5,11:6,12:7,8:8,9:9,10:10}       # GPIO -> XIAO ESP32-C5 Dn
j=nets('J3');name=lambda n:{'+3V3':'3V3','GND':'GND','+5V_SYS':'5V'}.get(j[n].split('/')[-1]) or f'D{D[io[j[n]]]}'
J={'L':GR_TEXT_H_ALIGN_LEFT,'C':GR_TEXT_H_ALIGN_CENTER,'R':GR_TEXT_H_ALIGN_RIGHT}
for s in spec.T:
    x=s['text']
    if x.startswith('@name'): x=name(x[5:])
    elif x.startswith('@io'): x=str(io[j[x[3:]]])
    t=PCB_TEXT(b);t.SetText(x);t.SetLayer(F_SilkS if s['side']=='F' else B_SilkS);t.SetTextSize(V(s['w'],s['h']));t.SetTextThickness(FromMM(s['th']))
    t.SetHorizJustify(J[s['just']]);t.SetVertJustify(GR_TEXT_V_ALIGN_CENTER);t.SetTextAngleDegrees(s['rot']);t.SetMirrored(s['side']=='B');t.SetPosition(V(s['x'],s['y']));b.Add(t)
for ref,side in spec.CLEAR_TICKS:
    f=b.FindFootprintByReference(ref)
    for g in list(f.GraphicalItems()):
        if g.GetLayer()==(F_SilkS if side=='F' else B_SilkS): f.Remove(g)
for ref,uid,act,a,why in spec.FIX:
    f=b.FindFootprintByReference(ref);g=[g for g in f.GraphicalItems() if g.m_Uuid.AsString().startswith(uid)]
    if len(g)!=1: sys.exit(f'{ref} {uid}: silkscreen item not found')
    g=g[0]
    if act=='delete': f.Remove(g)
    elif act=='seg': g.SetStart(V(*a[:2]));g.SetEnd(V(*a[2:]))
    elif act=='circle': g.SetStart(V(*a[:2]));g.SetEnd(V(a[0]+a[2]-.05,a[1]));g.SetWidth(FromMM(.1))
    elif act=='text': g.SetPosition(V(*a[:2]));g.SetTextSize(V(a[2],a[2]));g.SetTextThickness(FromMM(a[3]))
b.Save(sys.argv[2])
