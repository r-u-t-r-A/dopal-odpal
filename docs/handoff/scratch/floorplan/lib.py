import re,math,os,xml.etree.ElementTree as ET
FP='/home/ruter/.local/share/kicad-flatpak-shim/share/kicad/footprints'
PR='/home/ruter/dopał-odpał/dopal-odpal-pcb/lib'
S='/tmp/claude-1000/s/355935164456/scratchpad/floorplan'
def sx(t):
    st=[[]]
    for m in re.finditer(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)',t):
        if m.group(2)=='(': st.append([])
        elif m.group(2)==')':
            x=st.pop(); st[-1].append(x)
        else: st[-1].append(m.group(1) if m.group(1) is not None else m.group(3))
    return st[0][0]
def get(n,k): return [c for c in n if isinstance(c,list) and c and c[0]==k]
def g1(n,k):
    r=get(n,k); return r[0] if r else None
def load(fpid):
    l,n=fpid.split(':'); p=f'{PR}/{l}.pretty/{n}.kicad_mod' if l=='dopal' else f'{FP}/{l}.pretty/{n}.kicad_mod'
    f=sx(open(p).read()); cy={'F':[],'B':[]}; pads=[]; fab=[]
    for k in('fp_line','fp_rect','fp_poly','fp_circle','fp_arc'):
        for i in get(f,k):
            lay=g1(i,'layer')[1]
            pts=[]
            if k=='fp_poly': pts=[(float(a[1]),float(a[2])) for a in get(g1(i,'pts'),'xy')]
            elif k=='fp_circle':
                c=g1(i,'center');e=g1(i,'end');r=math.hypot(float(e[1])-float(c[1]),float(e[2])-float(c[2]))
                pts=[(float(c[1])+a*r,float(c[2])+b*r) for a in(-1,1) for b in(-1,1)]
            else:
                pts=[(float(g1(i,q)[1]),float(g1(i,q)[2])) for q in('start','mid','end') if g1(i,q)]
            if lay in('F.CrtYd','B.CrtYd'): cy[lay[0]].append((k,pts))
            if lay=='F.Fab': fab+=pts
    for p in get(f,'pad'):
        a=g1(p,'at');s=g1(p,'size');d=g1(p,'drill')
        pads.append(dict(n=p[1],t=p[2],shape=p[3],x=float(a[1]),y=float(a[2]),r=float(a[3]) if len(a)>3 else 0,w=float(s[1]),h=float(s[2]),lay=g1(p,'layers')[1:],drill=d))
    return dict(cy=cy,pads=pads,fab=fab)
def netlist():
    r=ET.parse(S+'/net.xml').getroot(); C={}
    for c in r.find('components'):
        C[c.get('ref')]=dict(v=c.findtext('value'),fp=c.findtext('footprint'),dnp=any(p.get('name')=='dnp' for p in c.findall('property')),nets={})
    for n in r.find('nets'):
        for k in n: C[k.get('ref')]['nets'][k.get('pin')]=n.get('name')
    return C
