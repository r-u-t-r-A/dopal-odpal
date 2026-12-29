from lib4 import *
import random,sys,itertools
random.seed(3)
CL=dict.fromkeys(['/mcu/LINK_CMD_MCU','/mcu/LINK_RSP_MCU','NTC_ADC','/mcu/GPIO7','/mcu/GPIO8','/mcu/GPIO9','/mcu/GPIO10','/mcu/GPIO12','/mcu/GPIO0','/mcu/GPIO1','DET_ADC'])
RF=('RF_C5','/pa_rf/RF_M1','/pa_rf/RF_M2','/pa_rf/RF_PAD','/pa_rf/PA_IN','/pa_rf/PA_OUT','/pa_rf/RF_A','/pa_rf/RF_ANT')
def prep(b):
    for p in b.P:
        if p['ref']=='U4' and p['drill']:
            p['drill']=.3;p['q']=[(p['x']+.225*math.cos(k*math.pi/12),p['y']+.225*math.sin(k*math.pi/12)) for k in range(24)];p['bb']=(p['x']-.225,p['y']-.225,p['x']+.225,p['y']+.225)
    for v in b.V: v['h']=max(v['h'],.3);v['d0']=v['d'];v['d']=.45 if nearU4((v['x'],v['y'])) else .5;v['o']=(v['x'],v['y'])
    b.rf=[t for t in b.T if t['net'] in RF]
def ties(b,v):
    """own tracks touching the via: (track, end index or None, nearest point)"""
    r=[];p=(v['x'],v['y'])
    for t in b.T:
        if t['net']!=v['net']: continue
        if math.dist(t['a'],p)<.03: r.append((t,'a',p))
        elif math.dist(t['b'],p)<.03: r.append((t,'b',p))
        elif segd(p,t['a'],t['b'])<t['w']/2:
            a,c=t['a'],t['b'];l=math.dist(a,c)**2;u=max(0,min(1,((p[0]-a[0])*(c[0]-a[0])+(p[1]-a[1])*(c[1]-a[1]))/l));r.append((t,None,(a[0]+u*(c[0]-a[0]),a[1]+u*(c[1]-a[1]))))
    return r
def rfd(b,x,y): return min(segd((x,y),t['a'],t['b']) for t in b.rf)
def ev(b,v,x,y,T,mode,skip=()):
    r=b.vv(v,x,y,v['d'],skip)
    for t,e,q in T:
        if mode=='A' and e: r+=b.tv(t['net'],t['L'],t['w'],(x,y),t['b'] if e=='a' else t['a'])
        elif math.dist((x,y),q)>.02: r+=b.tv(t['net'],t['L'],min(t['w'],.4),q,(x,y))
    return r
def okpos(b,v,x,y,ow,fo,rd):
    if v['net']!='GND':
        d=rfd(b,x,y)
        if d<.8 and d<rd-1e-3: return False
    n=b.zin((x,y),v['d']/2-.03)
    if any(z not in n for z in ow): return False
    return all(z in fo for z,nt in b.zin((x,y),-v['d']/2-.2).items() if nt!=v['net'])
def moveto(b,v,x,y,T,mode):
    for t,e,q in T:
        if mode=='A' and e: t[e]=[x,y];t['mod']=1
        elif math.dist((x,y),q)>.02: b.T.append(dict(net=t['net'],L=t['L'],w=min(t['w'],.4),a=list(q),b=[x,y],new=1))
    v['x'],v['y']=x,y;v['mv']=1
def cands(rm,st=.025):
    n=int(rm/st);c=[(i*st,j*st) for i in range(-n,n+1) for j in range(-n,n+1)];return sorted([q for q in c if 0<math.hypot(*q)<=rm],key=lambda q:math.hypot(*q))
def fix(b,v,rm,skip=()):
    x0,y0=v['x'],v['y'];T=ties(b,v);own={z for z,nt in b.zin((x0,y0)).items() if nt==v['net']};fo={z for z,nt in b.zin((x0,y0),-v['d']/2-.2).items() if nt!=v['net']};rd=rfd(b,x0,y0)
    best=None
    for dx,dy in cands(rm):
        x,y=round(x0+dx,4),round(y0+dy,4)
        r=b.vv(v,x,y,v['d'],skip)
        if r: continue
        if not okpos(b,v,x,y,own,fo,rd): continue
        for m in('A','B') if T else ('A',):
            if not ev(b,v,x,y,T,m,skip): return x,y,T,m
    return None
def bad(b,skipn=()): return [v for v in b.V if v['net'] not in skipn and b.vv(v,v['x'],v['y'],v['d'])]
