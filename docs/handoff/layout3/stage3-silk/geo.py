import sys,json
from pcbnew import *
b=LoadBoard(sys.argv[1]);mm=ToMM
def polys(ps): return [[[mm(o.CPoint(k).x),mm(o.CPoint(k).y)] for k in range(o.PointCount())] for o in (ps.Outline(i) for i in range(ps.OutlineCount()))]
def P(it,L):
    s=SHAPE_POLY_SET()
    if it.GetClass()=='PCB_TEXT': it.TransformTextToPolySet(s,0,2000,ERROR_OUTSIDE);s.Fracture();return polys(s)
    it.TransformShapeToPolygon(s,L,0,5000,ERROR_OUTSIDE);return polys(s)
O={}
for s,(mk,fab,sk,cu) in {'F':(F_Mask,F_Fab,F_SilkS,F_Cu),'B':(B_Mask,B_Fab,B_SilkS,B_Cu)}.items():
    o=dict(mask=[],body=[],silk=[],text=[],holes=[]);O[s]=o
    for f in b.GetFootprints():
        r=f.GetReference();bb=None
        for p in f.Pads():
            if p.IsOnLayer(mk): o['mask']+=[(r+'.'+p.GetNumber(),q) for q in P(p,mk)]
            if p.GetDrillSizeX() and (p.GetAttribute()==PAD_ATTRIB_NPTH): o['mask']+=[(r+'.hole',q) for q in P(p,cu)]
        for g in f.GraphicalItems():
            if g.GetClass()=='PCB_SHAPE' and g.GetLayer()==fab:
                x=g.GetBoundingBox();q=[mm(v) for v in(x.GetLeft(),x.GetTop(),x.GetRight(),x.GetBottom())];bb=q if bb is None else [min(bb[0],q[0]),min(bb[1],q[1]),max(bb[2],q[2]),max(bb[3],q[3])]
            if g.GetLayer()==sk: o['silk']+=[(r,q) for q in P(g,sk)]
        if bb and r!='J3': o['body'].append((r,[[bb[0]+.05,bb[1]+.05],[bb[2]-.05,bb[1]+.05],[bb[2]-.05,bb[3]-.05],[bb[0]+.05,bb[3]-.05]]))
    for d in b.GetDrawings():
        if d.GetLayer()==mk: o['mask']+=[('HEATSINK',q) for q in P(d,mk)]
        if d.GetLayer()==sk: n=d.GetText() if d.GetClass()=='PCB_TEXT' else 'line';z=P(d,sk);o['text']+=[(n,q) for q in z];o.setdefault('groups',[]).append((n,len(z)))
    o['via']=[(mm(t.GetPosition().x),mm(t.GetPosition().y),mm(t.GetDrill()),mm(t.GetWidth(cu))) for t in b.GetTracks() if t.GetClass()=='PCB_VIA']+[(mm(p.GetPosition().x),mm(p.GetPosition().y),mm(p.GetDrillSizeX()),.5) for f in b.GetFootprints() for p in f.Pads() if p.GetDrillSizeX() and not p.IsOnLayer(mk)]
json.dump(O,open(sys.argv[2],'w'))
