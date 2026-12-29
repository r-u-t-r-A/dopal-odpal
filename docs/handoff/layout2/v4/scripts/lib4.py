import json,math,collections
LAY=('F.Cu','In2.Cu','B.Cu');HI=('/power/VBAT_IN','/power/VBAT_F','/power/VBAT_P','VIN_PROT')
FAN=[(-19.3,-4.4,-10.6,4.6),(-16.2,-8.3,-12.0,-4.3)]
MASK=[(-43.8,-4.5,-29.45,-1.03),(-43.8,-1.03,-38.05,-.13),(-43.8,-.13,-29.45,7.75),(-37.15,-1.03,-29.45,-.13),(-29.45,.5,-25.1,7.75)]
def segd(p,a,c):
    dx,dy=c[0]-a[0],c[1]-a[1];l=dx*dx+dy*dy;u=0 if l==0 else max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/l));return math.hypot(p[0]-a[0]-u*dx,p[1]-a[1]-u*dy)
def cross(a,b,c,d):
    o=lambda p,q,r:(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]);return o(a,b,c)*o(a,b,d)<0 and o(c,d,a)*o(c,d,b)<0
def ssd(a,b,c,d): return 0 if cross(a,b,c,d) else min(segd(a,c,d),segd(b,c,d),segd(c,a,b),segd(d,a,b))
def inp(p,q):
    c=False;j=len(q)-1
    for i in range(len(q)):
        if (q[i][1]>p[1])!=(q[j][1]>p[1]) and p[0]<(q[j][0]-q[i][0])*(p[1]-q[i][1])/(q[j][1]-q[i][1])+q[i][0]: c=not c
        j=i
    return c
def pold(p,q):
    d=min(segd(p,q[i-1],q[i]) for i in range(len(q)));return -d if inp(p,q) else d
def spd(a,b,q): return 0 if inp(a,q) or inp(b,q) else min(ssd(a,b,q[i-1],q[i]) for i in range(len(q)))
near=lambda p,r,m=0:any(a-m-r<=p[0]<=c+m+r and b-m-r<=p[1]<=d+m+r for a,b,c,d in FAN)
nearU4=lambda p:FAN[0][0]<=p[0]<=FAN[0][2] and FAN[0][1]<=p[1]<=FAN[0][3]
class Bd:
    def __init__(s,f):
        o=json.load(open(f));s.o=o;s.P=[]
        for p in o['pads']:
            if p['poly'] and [l for l in p['L'] if l in LAY]:
                q=p['poly'][0][0];p['q']=q;p['bb']=(min(a for a,_ in q),min(b for _,b in q),max(a for a,_ in q),max(b for _,b in q));s.P.append(p)
        s.T=[t for t in o['tracks']];s.V=o['vias'];s.Z=[z for z in o['zones'] if not z['rule'] and z['net']!='GND' and z['L'] in LAY]
        s.X=[(-8.89,8.89)]
    def clr(s,n1,n2,n): return .2 if n1 in HI or n2 in HI else (.1 if n else .15)
    def vv(s,v,x,y,d,skip=(),h=.3,edge=.1,hh=.2):
        """violations of a via at x,y"""
        r=[];p=(x,y);nr=near(p,d/2-.02)
        if abs(y)>8.89-.3-d/2-.004 or x<-53.46+.3+d/2+.004 or x>10.541-.304-d/2 or (x<-52.46 and abs(y)>7.89 and math.hypot(x+52.46,abs(y)-7.89)+d/2>.695) or (x>8.636 and abs(y)>6.984 and math.hypot(x-8.636,abs(y)-6.984)+d/2>1.6): r.append(('edge',1))
        for t in s.T:
            if t['net']==v['net'] : continue
            m=max(d,h)/2+t['w']/2+.21
            if min(t['a'][0],t['b'][0])-m>x or max(t['a'][0],t['b'][0])+m<x or min(t['a'][1],t['b'][1])-m>y or max(t['a'][1],t['b'][1])+m<y: continue
            e=segd(p,t['a'],t['b'])-t['w']/2;need=max(h/2+.2,d/2+s.clr(v['net'],t['net'],nr))
            if e<need-1e-4: r.append(('trk '+t['net']+' '+t['L'],need-e))
        for q in s.P:
            b=q['bb'];m=.6
            if b[0]-m>x or b[2]+m<x or b[1]-m>y or b[3]+m<y: continue
            e=pold(p,q['q'])-(.005 if q['net']!=v['net'] else 0)
            if q['net']!=v['net']:
                need=max(h/2+.2,d/2+s.clr(v['net'],q['net'],nr))
                if e<need-1e-4: r.append(('pad %s.%s'%(q['ref'],q['n']),need-e))
            elif not q['drill'] and not(q['ref'] in('U4','U8') and q['n'] in('49','21')) and e<h/2+edge-1e-4: r.append(('hole-pad %s.%s'%(q['ref'],q['n']),(h/2+edge-e)*.5))
            if q['drill']:
                e=math.dist(p,(q['x'],q['y']))-q['drill']/2-h/2
                if e<hh-1e-4: r.append(('hh pad %s'%q['ref'],hh-e))
        for w in s.V:
            if w is v or w in skip: continue
            D=math.hypot(w['x']-x,w['y']-y)
            if D>1: continue
            e=D-h/2-w['h']/2
            if e<hh-1e-4: r.append(('hh via %s %.2f %.2f'%(w['net'],w['x'],w['y']),hh-e))
            if w['net']!=v['net']:
                c=s.clr(v['net'],w['net'],nr or near((w['x'],w['y']),w['d']/2-.02));need=max(d/2+w['d']/2+c,h/2+w['d']/2+.2,w['h']/2+d/2+.2)
                if D<need-1e-4: r.append(('via %s %.2f %.2f'%(w['net'],w['x'],w['y']),need-D))
        if v['net']!='GND':
            for a,b,c,e in MASK:
                D=math.hypot(max(a-x,0,x-c),max(b-y,0,y-e))
                if D<d/2+.075: r.append(('mask',d/2+.075-D))
        return r
    def tv(s,net,L,w,a,b,skip=()):
        r=[];nr=near(a,w/2-.02) or near(b,w/2-.02)
        for t in s.T:
            if t['net']==net or t['L']!=L: continue
            e=ssd(a,b,t['a'],t['b'])-w/2-t['w']/2;c=s.clr(net,t['net'],nr)
            if e<c-1e-4: r.append(('t-trk '+t['net'],c-e))
        for q in s.P:
            if q['net']==net or L not in q['L']: continue
            e=spd(a,b,q['q'])-w/2;c=s.clr(net,q['net'],nr)
            if q['drill']: e2=segd((q['x'],q['y']),a,b)-q['drill']/2-w/2;e=min(e,e2-.2+c)
            if e<c-1e-4: r.append(('t-pad %s.%s'%(q['ref'],q['n']),c-e))
        for v in s.V:
            if v['net']==net: continue
            D=segd((v['x'],v['y']),a,b)-w/2;c=max(v['h']/2+.2,v['d']/2+s.clr(net,v['net'],nr))
            if D<c-1e-4: r.append(('t-via %s %.2f %.2f'%(v['net'],v['x'],v['y']),c-D))
        return r
    def zin(s,p,r=0): return {z['name']+z['L']:(z['net']) for z in s.Z if pold(p,z['out'][0][0])<-r}
