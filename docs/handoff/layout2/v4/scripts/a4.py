from a2 import *
import a2
b=Bd('w/v3.json');prep(b)
RIP=set(CL)|{'/mcu/GPIO23','/mcu/U0TXD','/mcu/EN','/mcu/GPIO24','/mcu/GPIO25','/mcu/GPIO11_HDR','/pa_rf/PA_RES','/mcu/LINK_CMD','/mcu/LINK_RSP'}
b.T=[t for t in b.T if t['net'] not in RIP];b.V=[v for v in b.V if v['net'] not in RIP]
def gv(net,x,y): 
    v=min((v for v in b.V if v['net']==net),key=lambda v:math.dist((v['x'],v['y']),(x,y)));assert math.dist((v['x'],v['y']),(x,y))<.03,(net,x,y);return v
def mv(net,x,y,X,Y,mode='B',d=None):
    v=gv(net,x,y);T=ties(b,v);moveto(b,v,X,Y,T,mode);v['pin']=1
    if d: v['d']=d
def rm(net,x,y,tracks=0):
    v=gv(net,x,y)
    if tracks:
        for t,e,q in ties(b,v):
            if e and math.dist(t['a'],t['b'])<.6 and t in b.T: b.T.remove(t)
    b.V.remove(v)
def T(net,L,w,*p):
    for a,c in zip(p,p[1:]): b.T.append(dict(net=net,L=L,w=w,a=list(a),b=list(c),new=1))
def rt(net,L,f):
    n=len(b.T);b.T=[t for t in b.T if not(t['net']==net and t['L']==L and f(min(t['a'][0],t['b'][0]),max(t['a'][0],t['b'][0]),min(t['a'][1],t['b'][1]),max(t['a'][1],t['b'][1])))];assert len(b.T)<n,(net,L)
F,B_='F.Cu','B.Cu';P='/power/'
def V(net,x,y,d=.5): b.V.append(dict(net=net,x=x,y=y,d=d,h=.3,d0=0,o=(x,y),new=1,pin=1))
# VBAT_F groups
for x,X in((-49.8,-49.8),(-49.3,-49.28)):
    mv(P+'VBAT_F',x,-8.33,X,-8.335);mv(P+'VBAT_F',x,-7.88,X,-7.81)
for x,X in((-48.6,-48.62),(-48.1,-48.12),(-47.6,-47.62),(-47.1,-47.12),(-46.65,-46.62)): mv(P+'VBAT_F',x,-.35,X,-.35)
rm('GND',-49.3,-7.2)
# RF filter grounds and +3V3 between the capacitors
rm('GND',-20.13,-2.36,1);mv('GND',-20.6,-2.36,-20.62,-2.36,d=.45);mv('+3V3',-20.76,-.93,-20.76,-.9,d=.45);mv('+3V3',-21.04,-1.415,-20.82,-1.42,d=.45)
T('GND',F,.45,(-20.62,-2.36),(-20.23,-2.36))
for x,y in((-22.81,-.5),(-22.72,-1.895)): gv('GND',x,y)['d']=.45
# 3V3 tracks beside EN pin 7
rt('+3V3',F,lambda x0,x1,y0,y1:abs(x0+14.4)<.01 and abs(x1+14.4)<.01);rt('+3V3',F,lambda x0,x1,y0,y1:abs(x0+15.2)<.01 and y1<4.1 and y0>2.9 );rt('+3V3',F,lambda x0,x1,y0,y1:abs(x0+15.2)<.01 and abs(x1+14.9)<.01)
T('+3V3',F,.15,(-14.4,3.0),(-14.4,3.2),(-14.35,3.3),(-14.35,4.2));T('+3V3',F,.15,(-15.2,3.0),(-15.2,3.2),(-15.25,3.3),(-15.25,4.0),(-14.95,4.23))
V('/mcu/EN',-14.8,3.55,.45);T('/mcu/EN',F,.12,(-14.8,3.0),(-14.8,3.55))
# FL1.1 row
mv('GND',-44.7,.3,-44.5,.294);mv('GND',-44.2,.3,-43.98,.3);rm('GND',-43.68,.24)
# EN_5V between R6 and R7
for q in b.P:
    if q['ref']=='R18': q['q']=[(x-.05,y-.05) for x,y in q['q']];q['bb']=(q['bb'][0]-.05,q['bb'][1]-.05,q['bb'][2]-.05,q['bb'][3]-.05);q['x']-=.05;q['y']-=.05
    if q['ref']=='R7': q['q']=[(x,y-.15) for x,y in q['q']];q['bb']=(q['bb'][0],q['bb'][1]-.15,q['bb'][2],q['bb'][3]-.15);q['y']-=.15
mv(P+'EN_5V',-44.66,-1.67,-44.685,-1.745)
rm('GND',-41.45,-6.45,1);rm('GND',-22.35,-4.05,1);rm('GND',-20.8,-3.6,1);rm('GND',-33.89,4.93,1);rm('GND',-9.47,3.6);rm('GND',-11.7,-4.85);mv('GND',-43.8,-2.49,-43.84,-2.465)
b.T=[t for t in b.T if not(t['net']=='VBAT_ADC' and t['L']==B_ and max(t['a'][0],t['b'][0])<=-19.29)]
rt('GND',B_,lambda x0,x1,y0,y1:y1<-7.19 and x0>-51 and x1<-49.6);gv('GND',-49.7,-7.2).update(x=-49.45,y=-7.125);T('GND',B_,.15,(-49.45,-7.125),(-50.1,-7.125),(-50.45,-7.5),(-50.7,-7.8))
def addg(pad,net='GND',d=.5,L=F,rmax=1.6,w=.25):
    q=next(q for q in b.P if q['ref']+'.'+q['n']==pad);n=0;nw=dict(net=net,h=.3,d0=0)
    for dx,dy in cands(rmax,.05):
        x,y=round(q['x']+dx,3),round(q['y']+dy,3)
        if b.vv(nw,x,y,d) or b.tv(net,L,w,(q['x'],q['y']),(x,y)) or any(nt!=net for nt in b.zin((x,y),-d/2-.2).values()): continue
        V(net,x,y,d);T(net,L,w,(q['x'],q['y']),(x,y));print('add',pad,x,y);return
    print('NO',pad)
mv('VIN_PROT',-46.3,-2.45,-46.34,-2.5);mv('GND',-46.79,1.6,-46.74,1.6);mv('GND',-48.68,2.6,-48.71,2.6);mv('PA_EN',-30.65,-7.15,-30.6,-7.21);mv('GND',-31.6,-6.0,-31.64,-5.97)
for x in(-37.8,-37.3): mv('GND',x,7.05,x,7.06)
mv('GND',-36.75,7.1,-36.75,7.06);mv('GND',-28.85,7.1,-28.85,7.06);mv('GND',-38.85,-2.95,-38.79,-2.94);mv('+3V3',-22.4,2.8,-22.4,2.83);mv('GND',-16.8,5.1,-16.765,5.1,d=.45)
mv('PA_EN',-24.75,3.35,-24.755,3.35)
V('GND',-20.8,-3.5);T('GND',F,.4,(-20.8,-3.5),(-20.35,-3.0))
if __name__=='__main__':
    ov={}
    vv0=b.vv
    for ps,(rmx,edge) in enumerate([(.12,.1),(.25,.1),(.4,.1),(.6,.1),(.4,.08),(.6,.08),(.6,.05)]):
        b.vv=lambda v,x,y,d,skip=(),h=.3,e=edge:vv0(v,x,y,d,skip,h,max(e,.1) if v.get('eok')else e)
        B=[v for v in b.V if b.vv(v,v['x'],v['y'],v['d'])];print(ps,len(B))
        B.sort(key=lambda v:(v['net']=='GND',random.random()))
        for v in B:
            if not b.vv(v,v['x'],v['y'],v['d']): continue
            r=fix(b,v,rmx)
            if r: moveto(b,v,*r)
    b.vv=vv0
    for q in('C59.2','NTC1.2','U6.2','C24.2'): addg(q)
    for v in b.V:
        r=b.vv(v,v['x'],v['y'],v['d'])
        if r: print(v['net'],'%.2f %.2f'%(v['x'],v['y']),len(ties(b,v)),[(k,round(e,3)) for k,e in r])
    print('tracks:')
    for t in b.T:
        if 'new' in t or 'mod' in t:
            r=b.tv(t['net'],t['L'],t['w'],t['a'],t['b'])
            if r: print(t['net'],t['L'],[round(q,2) for q in(*t['a'],*t['b'])],[(k,round(e,3)) for k,e in r])
    json.dump(dict(T=b.T,V=b.V,RIP=sorted(RIP)),open('w/s2.json','w'));print(len(b.V))
