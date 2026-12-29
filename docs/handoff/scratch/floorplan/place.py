from lib import *
from area import rects,B as BL
import numpy as np,json,sys
C=netlist(); FPc={}
def fp(r):
    f=C[r]['fp']
    if f not in FPc: FPc[f]=(load(f),{s:rects(f,s) for s in'FB'})
    return FPc[f]
YE=8.89; XR=10.541
XL=-39.46
G=0.05
def T(side,rot,x,y):
    if side=='B': y=-y
    a=math.radians(rot);c,s=math.cos(a),math.sin(a)
    return x*c+y*s,-x*s+y*c
def crt(r,P):
    """{board side:[rect]}"""
    side,x,y,rot=P;o={'F':[],'B':[]}
    for s in'FB':
        for q in fp(r)[1][s]:
            a=T(side,rot,q[0],q[1]);b=T(side,rot,q[2],q[3])
            t=s if side=='F' else('B' if s=='F' else'F')
            o[t].append((x+min(a[0],b[0]),y+min(a[1],b[1]),x+max(a[0],b[0]),y+max(a[1],b[1])))
    return o
def pads(r,P):
    side,x,y,rot=P;o=[]
    for p in fp(r)[0]['pads']:
        a=T(side,rot,p['x'],p['y']);w,h=p['w'],p['h']
        if rot%180==90:w,h=h,w
        o.append((p['n'],x+a[0],y+a[1],w,h,p['t'],p['lay']))
    return o
def pin(P,ref):
    r,n=ref.split('.');L=[q for q in pads(r,P[r]) if q[0]==n]
    q=max(L,key=lambda q:q[3]*q[4]);return q[1],q[2]
class Grid:
    def __init__(s):
        s.nx=int(round((XR-XL)/G));s.ny=int(round(2*YE/G)); s.o={k:np.zeros((s.nx,s.ny),bool) for k in'FB'}
    def mark(s,side,q,m=0,v=True):
        a=max(0,int(math.floor((q[0]-m-XL)/G+1e-6)));b=max(0,int(math.ceil((q[2]+m-XL)/G-1e-6)))
        c=max(0,int(math.floor((q[1]-m+YE)/G+1e-6)));d=max(0,int(math.ceil((q[3]+m+YE)/G-1e-6)))
        s.o[side][a:b,c:d]=v
    def free(s,side,w,h):
        """boolean per lower-left cell that a w x h window is free"""
        n=int(math.ceil(w/G-1e-6));k=int(math.ceil(h/G-1e-6))
        I=np.zeros((s.nx+1,s.ny+1),int);I[1:,1:]=s.o[side].cumsum(0).cumsum(1)
        if n>s.nx or k>s.ny:return np.zeros((1,1),bool)
        return (I[n:,k:]-I[:-n,k:]-I[n:,:-k]+I[:-n,:-k])==0
