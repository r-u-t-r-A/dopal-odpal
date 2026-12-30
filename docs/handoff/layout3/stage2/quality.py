#!/usr/bin/env python3
"""quality2.py BOARD.kicad_pcb [--list]: finish of every trace. Read only. KiCad Flatpak Python (env.sh: fp).
Rules: end   a trace end inside a pad is at the pad centre (0.01 mm); on pads with both sides >= 0.8 mm it may be on a centre line instead
       side  small pads are entered along a centre line, through the middle of a side (0.015 mm); narrow pads (ratio > 2) through either end or the middle of a long side
       angle 0/45/90 degrees only (0.1 degree)      bend   no turn of 90 degrees or more outside pads, vias and pours
       short no piece under 0.2 mm outside pads       jog    no sidestep under 0.15 mm between parallel pieces
       split no two pieces in one line that meet with nothing else there      width  no width change at a plain joint
              a pad fully covered by a pour of its own net is served by the pour and is not judged by end and side
       open  no end without pad, via, trace or pour"""
import sys,math,collections
from pcbnew import *
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
mm=ToMM
def polys(s):
    o=[]
    for i in range(s.OutlineCount()):
        q=s.Outline(i);g=Polygon([(mm(q.CPoint(k).x),mm(q.CPoint(k).y)) for k in range(q.PointCount())],[[(mm(s.Hole(i,h).CPoint(k).x),mm(s.Hole(i,h).CPoint(k).y)) for k in range(s.Hole(i,h).PointCount())] for h in range(s.HoleCount(i))]);o.append(g if g.is_valid else g.buffer(0))
    return o
def main(fn,show):
    b=LoadBoard(fn);S=[];V=[];P=[];Z=[]
    for t in b.GetTracks():
        if t.Type()==PCB_VIA_T: V.append((t.GetNetname(),mm(t.GetPosition().x),mm(t.GetPosition().y),mm(t.GetWidth(F_Cu))/2))
        else: S.append(dict(n=t.GetNetname(),L=t.GetLayer(),w=mm(t.GetWidth()),e=[(mm(t.GetStart().x),mm(t.GetStart().y)),(mm(t.GetEnd().x),mm(t.GetEnd().y))]))
    for f in b.GetFootprints():
        for p in f.Pads():
            for L in(F_Cu,In2_Cu,B_Cu):
                if p.IsOnLayer(L):
                    g=unary_union(polys(p.GetEffectivePolygon(L)));a=g.bounds
                    P.append(dict(n=p.GetNetname(),L=L,id=f.GetReference()+'.'+p.GetNumber(),g=g,c=(mm(p.GetPosition().x),mm(p.GetPosition().y)),w=a[2]-a[0],h=a[3]-a[1],th=p.GetDrillSizeX()>0))
    for z in b.Zones():
        if z.GetIsRuleArea(): continue
        for L in z.GetLayerSet().CuStack():
            Z+=[(z.GetNetname(),L,g) for g in polys(z.GetFilledPolysList(L))]
    R=collections.defaultdict(list);cen=0;J=collections.defaultdict(list)
    for s in S:
        for k in(0,1): J[s['n'],s['L'],round(s['e'][k][0],3),round(s['e'][k][1],3)].append((s,k))
    def where(n,L,q): return [p for p in P if p['n']==n and p['L']==L and p['g'].distance(Point(q))<1e-3]
    for s in S:
        a,c=s['e'];l=math.dist(a,c);d=math.degrees(math.atan2(c[1]-a[1],c[0]-a[0]))%45;at='%s %s (%.2f,%.2f)'%(s['n'].split('/')[-1],b.GetLayerName(s['L']),a[0]-160,a[1]-100)
        if min(d,45-d)>.1 and l>.01: R['angle'].append(at+' %.1f'%d)
        pa=[where(s['n'],s['L'],q) for q in(a,c)]
        inp=any(p in pa[1] for p in pa[0])
        if l<.2-1e-3 and not inp: R['short'].append(at+' %.3f'%l)
        for k in(0,1):
            q=s['e'][k];o=s['e'][1-k]
            if pa[k] and any(z[0]==s['n'] and z[1]==s['L'] and z[2].buffer(.02).covers(pa[k][0]['g']) for z in Z): cen+=math.dist(q,pa[k][0]['c'])<.01;continue
            for p in pa[k]:
                if p['th']:
                    if math.dist(q,p['c'])<.01: cen+=1
                    elif len(J[s['n'],s['L'],round(q[0],3),round(q[1],3)])==1: R['end'].append(at+' '+p['id'])
                    continue
                if p['g'].distance(Point(o))<1e-3: continue            # piece inside the pad
                dx,dy=q[0]-p['c'][0],q[1]-p['c'][1];big=min(p['w'],p['h'])>=.8
                if len(J[s['n'],s['L'],round(q[0],3),round(q[1],3)])>1 and math.hypot(dx,dy)>.01:   # bend inside a pad: the next piece must reach the centre
                    if not any(math.dist(t['e'][1-m],p['c'])<.01 for t,m in J[s['n'],s['L'],round(q[0],3),round(q[1],3)] if t is not s): R['end'].append(at+' '+p['id'])
                    else: R['side'].append(at+' '+p['id']+' bend in pad')
                    continue
                if math.hypot(dx,dy)<.01: cen+=1
                elif big and min(abs(dx),abs(dy))<.01: cen+=1
                else: R['end'].append(at+' '+p['id']);continue
                ux,uy=abs(o[0]-q[0])/l,abs(o[1]-q[1])/l
                if max(ux,uy)<.9999: R['side'].append(at+' '+p['id']+' diagonal')
            if not pa[k]:
                j=J[s['n'],s['L'],round(q[0],3),round(q[1],3)]
                if len(j)==1 and not any(v[0]==s['n'] and math.dist(v[1:3],q)<.01 for v in V) and not any(z[0]==s['n'] and z[1]==s['L'] and z[2].contains(Point(q)) for z in Z) and not any(t is not s and t['n']==s['n'] and t['L']==s['L'] and LineString(t['e']).distance(Point(q))<.002 for t in S): R['open'].append(at)
    for (n,L,x,y),j in J.items():
        q=(x,y);at='%s %s (%.2f,%.2f)'%(n.split('/')[-1],b.GetLayerName(L),x-160,y-100)
        if len(j)!=2 or where(n,L,q) or any(v[0]==n and math.dist(v[1:3],q)<.01 for v in V) or any(z[0]==n and z[1]==L and z[2].contains(Point(q)) for z in Z): continue
        (s,i),(t,k)=j;u=[(s['e'][1-i][0]-x,s['e'][1-i][1]-y),(t['e'][1-k][0]-x,t['e'][1-k][1]-y)]
        g=math.degrees(math.acos(max(-1,min(1,(u[0][0]*u[1][0]+u[0][1]*u[1][1])/math.hypot(*u[0])/math.hypot(*u[1])))))
        if g<91: R['bend'].append(at+' inner angle %.0f'%g)
        if g>179.5: R['split' if abs(s['w']-t['w'])<1e-4 else 'width'].append(at)
        elif abs(s['w']-t['w'])>1e-4: R['width'].append(at+' %.3f/%.3f'%(s['w'],t['w']))
    for s in S:
        nb=[]
        for k in(0,1):
            j=[t for t in J[s['n'],s['L'],round(s['e'][k][0],3),round(s['e'][k][1],3)] if t[0] is not s]
            nb.append(j[0] if len(j)==1 else None)
        if None in nb: continue
        v=[(t['e'][1-k][0]-t['e'][k][0],t['e'][1-k][1]-t['e'][k][1]) for t,k in nb];l0,l1=math.hypot(*v[0]),math.hypot(*v[1])
        if (v[0][0]*v[1][0]+v[0][1]*v[1][1])/l0/l1<-.999:
            off=abs((s['e'][1][0]-s['e'][0][0])*v[0][1]-(s['e'][1][1]-s['e'][0][1])*v[0][0])/l0
            if .01<off<.149: R['jog'].append('%s %s (%.2f,%.2f) %.3f'%(s['n'].split('/')[-1],b.GetLayerName(s['L']),s['e'][0][0]-160,s['e'][0][1]-100,off))
    print('%s: %d pieces, %d vias, length %.0f mm; pad ends at the centre: %d'%(fn.split('/')[-1],len(S),len(V),sum(math.dist(*s['e']) for s in S),cen))
    for k in('end','side','angle','bend','short','jog','split','width','open'):
        print('  %-6s %d'%(k,len(R[k])));
        if show: [print('         ',x) for x in R[k]]
    return sum(map(len,R.values()))
if __name__=='__main__': sys.exit(1 if main(sys.argv[1],'--list' in sys.argv) else 0)
