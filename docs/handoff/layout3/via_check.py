#!/usr/bin/env python3
"""via_check.py - give every via of a board a job, and list the vias without one. Read only.

  . docs/handoff/layout/env.sh; fp via_check.py BOARD.kicad_pcb [--json out.json] [--all]
  (KiCad's Flatpak Python has pcbnew and shapely; it can read $HOME and /tmp)

Zones must be filled. Rules and numbers: via-plan.md, same folder. Exit code 1 if any via has no job
or a demand (own via for a capacitor or IC pin, RF fence gap, power current) is not met.
A few leftovers (up to about 5) can be order effects of the greedy choice: look at them, then decide.
Not checked: heat, impedance, and whether a signal needed to change layer at all.
"""
import sys,json,math,collections
from pcbnew import *
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
import numpy as np
from shapely import contains_xy
# ---- settings --------------------------------------------------------------------------------
PA,MCU='U8','U4'
RF={'RF_C5','RF_M1','RF_M2','RF_PAD','PA_IN','PA_OUT','RF_A','RF_ANT'}       # last part of the net name
CUR={'VBAT_IN':2.5,'VBAT_F':2.5,'VBAT_P':2.5,'VIN_PROT':2.5,'+5V_PA':1.7,'+5V_SYS':1.0,'VBUS':1.0,'+3V3':0.5}
APV=1.0            # ampere per 0.30 mm via
OWN='C U D FL J Y'.split()   # parts whose GND pads want their own via (not R, SW, TP, NTC: the pour serves them)
NEAR=0.8           # via centre to pad edge, for a pad's own via
FENCE=(0.2,1.4)    # via centre to RF copper edge
PITCH,FMIN=1.5,1.1 # RF fence: largest gap along the line, smallest useful spacing
CUT=1.0            # via centre to edge of an In1 cutout
HEAT=1.6           # one row of heat vias: centre to PA pad edge or lead tips at most
COVER=3.0          # no point of the F or B GND pour further than this (inside the copper) from a via
GAIN=2.0           # mm2 of otherwise uncovered pour a stitching via must bring
SRET=1.0           # GND via to a fast signal's layer change
FAST=('USB_D','SPI','FLASH','XTAL')   # nets that want a return via at a layer change
MINPIECE=3.0       # mm2; a smaller GND piece without a pad should be deleted, not stitched
H=0.1              # raster, mm
# ----------------------------------------------------------------------------------------------
mm=ToMM
def base(n): return n.split('/')[-1]
def polys(s):
    out=[]
    for i in range(s.OutlineCount()):
        o=s.Outline(i);g=Polygon([(mm(o.CPoint(k).x),mm(o.CPoint(k).y)) for k in range(o.PointCount())],
            [[(mm(s.Hole(i,q).CPoint(k).x),mm(s.Hole(i,q).CPoint(k).y)) for k in range(s.Hole(i,q).PointCount())] for q in range(s.HoleCount(i))])
        out.append(g if g.is_valid else g.buffer(0))
    return out
def main(fn,show=False,js=None):
    b=LoadBoard(fn);F,B=F_Cu,B_Cu
    V=[];SIG=[];gt={F:[],B:[]};rf=[]
    for t in b.GetTracks():
        n=t.GetNetname()
        if t.Type()==PCB_VIA_T:
            p=t.GetPosition();V.append(dict(x=mm(p.x),y=mm(p.y),net=n,job=None,why='',also=[]))
        else:
            l=LineString([(mm(t.GetStart().x),mm(t.GetStart().y)),(mm(t.GetEnd().x)+1e-6,mm(t.GetEnd().y))]).buffer(mm(t.GetWidth())/2)
            if n=='GND' and t.GetLayer() in gt: gt[t.GetLayer()].append(l)
            if base(n) in RF: rf.append((l,t.GetLayer()))
    pads=[];tht=[];ep={}
    for f in b.GetFootprints():
        r=f.GetReference();pre=r.rstrip('0123456789')
        rfpart=any(base(p.GetNetname()) in RF for p in f.Pads())
        for p in f.Pads():
            n=p.GetNetname();c=p.GetPosition();L=F if p.IsOnLayer(F) else B
            g=unary_union(polys(p.GetEffectivePolygon(L)))
            if base(n) in RF: rf.append((g,L))
            if n!='GND': continue
            if p.GetAttribute()==PAD_ATTRIB_PTH: tht.append((mm(c.x),mm(c.y),r+'.'+p.GetNumber()));continue
            if g.area>4 and r in(PA,MCU): ep[r]=g;continue
            pads.append(dict(id=r+'.'+p.GetNumber(),g=g,L=L,own=pre in OWN or (pre=='R' and rfpart),big=g.area>2.0,crit=rfpart,a=g.area))
    pcs=[];cut=[]
    for z in b.Zones():
        if z.GetIsRuleArea():
            bb=z.GetBoundingBox()
            if z.IsOnLayer(In1_Cu) and not z.IsOnLayer(F) and z.GetDoNotAllowZoneFills(): cut.append(box(mm(bb.GetLeft()),mm(bb.GetTop()),mm(bb.GetRight()),mm(bb.GetBottom())))
        elif z.GetNetname()=='GND':
            for l in (F,B):
                if z.IsOnLayer(l): pcs+=[dict(L=l,g=g) for g in polys(z.GetFilledPolysList(l))]
    G=[v for v in V if v['net']=='GND'];pt=lambda v:Point(v['x'],v['y'])
    def give(v,job,why):
        if v['job'] is None: v['job'],v['why']=job,why
        else: v['also'].append(job+' '+why)
    bad=[]
    # exposed pads (usually footprint pads, not vias)
    fpv=collections.Counter()
    for r,g in ep.items():
        fpv[r]=sum(g.buffer(.05).contains(Point(x,y)) for x,y,_ in tht)
        for v in G:
            if g.contains(pt(v)): give(v,r+' exposed pad','')
    # In1 cutouts
    for v in G:
        for c in cut:
            if c.distance(pt(v))<=CUT: give(v,'RF cutout return','');break
    # own via of capacitors, IC pins, connectors
    for p in sorted(pads,key=lambda p:not p['crit']):
        if not p['own']: continue
        host=[g['g'] for g in pcs if g['L']==p['L'] and g['g'].distance(p['g'])<.02]+[l for l in gt[p['L']] if l.intersects(p['g'])]
        near=sorted((p['g'].distance(pt(v)),i) for i,v in enumerate(G) if p['g'].distance(pt(v))<=NEAR and any(h.distance(pt(v))<.05 for h in host))
        e=[g for r,g in ep.items() if p['id'].startswith(r+'.') and g.distance(p['g'])<1.0]
        if e and not p['big']: continue                     # IC pin beside its own exposed pad
        if not near:
            if not any(p['g'].distance(Point(x,y))<1.2 for x,y,_ in tht): bad.append('no own GND via within %.1f mm: %s'%(NEAR,p['id']))
            continue
        want=4 if p['a']>8 and p['id'].startswith('J') else 2 if p['big'] else 1
        for d,i in near[:want]: give(G[i],'pad return',p['id'])
    # RF fence, both sides, one kept via per FMIN
    if rf:
        for L in (F,B):
            line=unary_union([g for g,l in rf if l==L])
            if line.is_empty: continue
            xs=[v for v in G if FENCE[0]<=line.distance(pt(v))<=FENCE[1]]
            kept=[v for v in xs if v['job']]
            for v in sorted((v for v in xs if not v['job']),key=lambda v:line.distance(pt(v))):
                if all(math.hypot(v['x']-k['x'],v['y']-k['y'])>=FMIN or line.intersects(LineString([(v['x'],v['y']),(k['x'],k['y'])])) for k in kept): give(v,'RF fence','');kept.append(v)
    # one row of heat vias round the PA
    if PA in ep:
        body=box(*ep[PA].bounds).union(unary_union([p['g'] for p in pads if p['id'].startswith(PA+'.')]))
        body=box(*body.bounds);kept=[]
        for v in sorted(G,key=lambda v:body.distance(pt(v))):
            if body.distance(pt(v))<=HEAT and all(math.hypot(v['x']-k['x'],v['y']-k['y'])>=.9 for k in kept): give(v,'PA heat row','');kept.append(v)
    # layer changes and power
    for v in V:
        n=base(v['net'])
        if v['net']=='GND':continue
        if n in CUR: give(v,'power',n)
        else:
            give(v,'signal layer change',n)
            if any(k in n for k in FAST):
                q=sorted((math.hypot(g['x']-v['x'],g['y']-v['y']),i) for i,g in enumerate(G))
                if q and q[0][0]<=SRET: give(G[q[0][1]],'signal return',n)
                else: bad.append('fast net %s changes layer at (%.2f, %.2f) without a GND via within %.1f mm'%(n,v['x'],v['y'],SRET))
    left=[v for v in V if base(v['net']) in CUR];groups=[]
    while left:
        q=[left.pop()];k=0
        while k<len(q):
            for w in left[:]:
                if w['net']==q[0]['net'] and math.hypot(w['x']-q[k]['x'],w['y']-q[k]['y'])<1.6: q.append(w);left.remove(w)
            k+=1
        groups.append(q)
    # pour coverage on a raster: distance is measured inside the copper
    allg=[p['g'] for p in pcs]
    if allg:
        x0,y0,x1,y1=unary_union([g.envelope for g in allg]).bounds;nx,ny=int((x1-x0)/H)+3,int((y1-y0)/H)+3
        X,Y=np.meshgrid(x0+np.arange(nx)*H,y0+np.arange(ny)*H,indexing='ij')
        ij=lambda x,y:(min(nx-1,max(0,round((x-x0)/H))),min(ny-1,max(0,round((y-y0)/H))))
        mask={}
        for l in(F,B):
            m=np.zeros((nx,ny),bool)
            for g in [p['g'] for p in pcs if p['L']==l]+[p['g'] for p in pads if p['L']==l]+gt[l]+list(ep.values() if l==F else []): m|=contains_xy(g.buffer(.01),X,Y)
            mask[l]=m
        def reach(l,seeds,R):
            d=np.zeros((nx,ny),bool)
            for x,y in seeds:
                i,j=ij(x,y);d[max(0,i-2):i+3,max(0,j-2):j+3]=1
            m=mask[l];d&=m
            for k in range(int(round(R/H/1.2))):   # alternating 4/8 neighbours: octagon, about R
                e=d.copy();e[1:]|=d[:-1];e[:-1]|=d[1:];e[:,1:]|=d[:,:-1];e[:,:-1]|=d[:,1:]
                if k%2:
                    e[1:,1:]|=d[:-1,:-1];e[:-1,:-1]|=d[1:,1:];e[1:,:-1]|=d[:-1,1:];e[:-1,1:]|=d[1:,:-1]
                d=e&m
            return d
        seeds=[(v['x'],v['y']) for v in G if v['job']]+[(x,y) for x,y,_ in tht]
        cov={l:reach(l,seeds,COVER) for l in(F,B)}
        # greedy: each further via must bring GAIN mm2; a via that alone holds a piece counts too
        cand=[v for v in G if not v['job']];r={id(v):{l:reach(l,[(v['x'],v['y'])],COVER) for l in(F,B)} for v in cand}
        while cand:
            s=[(sum((r[id(v)][l]&~cov[l]).sum() for l in(F,B))*H*H,i) for i,v in enumerate(cand)];g,i=max(s)
            if g<GAIN: break
            v=cand.pop(i);give(v,'pour stitching','%.1f mm2'%g)
            for l in(F,B): cov[l]|=r[id(v)][l]
        far={l:mask[l]&~cov[l] for l in(F,B)}
    for p in pcs:
        q=p['g'].buffer(.05);p['v']=[v for v in G if q.contains(pt(v))];p['t']=[i for x,y,i in tht if q.intersects(Point(x,y).buffer(.8))]
        p['pads']=[k['id'] for k in pads if k['L']==p['L'] and q.intersects(k['g'])]
        if len(p['v'])==1 and not p['t'] and p['v'][0]['job'] is None and (p['pads'] or p['g'].area>=MINPIECE): give(p['v'][0],'joins piece','%.1f mm2'%p['g'].area)
    # ---- report
    cnt=collections.Counter(v['job'] or 'NO JOB' for v in V)
    print('%s: %d vias, %d GND; plus footprint vias in exposed pads: %s'%(fn.split('/')[-1],len(V),len(G),dict(fpv)))
    for k,n in cnt.most_common(): print('  %4d  %s'%(n,k))
    nj=[v for v in V if v['job'] is None]
    out=SHAPE_POLY_SET();b.GetBoardPolygonOutlines(out,True);edge=polys(out)[0].exterior;line=unary_union([g for g,l in rf]) if rf else Polygon()
    for v in nj:                                        # what it looks like, though it is not needed for it
        q=pt(v);small=[p for p in pcs if p['v']==[v] and not p['t'] and not p['pads']]
        v['why']='holds only a scrap of pour' if small else 'surplus RF fence' if rf and line.distance(q)<=FENCE[1] else 'surplus PA heat' if PA in ep and ep[PA].distance(q)<=4 else \
          'surplus beside a pad' if any(p['g'].distance(q)<=1.0 for p in pads if p['own'] or p['big']) or any(math.hypot(x-v['x'],y-v['y'])<2.0 for x,y,_ in tht) else 'surplus at the board edge' if edge.distance(q)<=1.0 else 'surplus in open pour'
    print('GND vias without a job (%d):'%len(nj))
    for w,n in collections.Counter(v['why'] for v in nj).most_common():
        print('  %3d %s: '%(n,w)+' '.join('(%.2f,%.2f)'%(v['x'],v['y']) for v in sorted(nj,key=lambda v:(v['x'],v['y'])) if v['why']==w))
    if rf:   # fence gaps: RF copper edge points further than PITCH from the nearest GND via or GND pad
        fl=unary_union([g for g,l in rf if l==F]);gp=[p['g'] for p in pads if p['L']==F]+list(ep.values());pts=[pt(v) for v in G];gaps=[]
        for poly in getattr(fl,'geoms',[fl]):
            e=poly.exterior
            for k in range(int(e.length/.25)):
                q=e.interpolate(k*.25)
                if min(q.distance(z) for z in pts+gp)>PITCH: gaps.append((round(q.x,1),round(q.y,1)))
        if gaps: bad.append('RF copper edge further than %.1f mm from any GND via or pad at %s'%(PITCH,sorted(set(gaps))[:12]))
    print('Power via groups (count, needed = current/%.1f A, +1 spare):'%APV)
    for q in sorted(groups,key=lambda q:-len(q)):
        n=base(q[0]['net']);need=math.ceil(CUR[n]/APV)+1
        print('  %-9s %2d at (%.1f,%.1f)  main path wants %d%s'%(n,len(q),sum(v['x'] for v in q)/len(q),sum(v['y'] for v in q)/len(q),need,'  <- branch, or too few?' if len(q)<need else '  <- %d spare'%(len(q)-need) if len(q)>need else ''))
    for p in pcs:
        n=len(p['v'])+len(p['t'])
        if n<=1: print('GND piece %s %.2f mm2 at (%.1f,%.1f): %d via, pads %s%s'%('F' if p['L']==F else 'B',p['g'].area,p['g'].centroid.x,p['g'].centroid.y,n,p['pads'],'  -> delete the piece' if not p['pads'] and p['g'].area<MINPIECE else ''))
    if allg:
        for l,n in((F,'F'),(B,'B')): print('%s GND pour further than %.1f mm from a via that has a job: %.1f of %.0f mm2'%(n,COVER,far[l].sum()*H*H,mask[l].sum()*H*H))
    for s in bad: print('MISSING:',s)
    if show:
        for v in V: print('%.2f %.2f %s | %s %s | %s'%(v['x'],v['y'],v['net'],v['job'],v['why'],'; '.join(v['also'])))
    if js: json.dump(V,open(js,'w'))
    return 1 if nj or bad else 0
if __name__=='__main__':
    a=sys.argv[1:];js=a[a.index('--json')+1] if '--json' in a else None
    sys.exit(main(a[0],'--all' in a,js))
