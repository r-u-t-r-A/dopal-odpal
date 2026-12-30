# 52.0 mm study: p54 with the tail 2 mm closer to U4
import p54_old as p54,copy
from p54_old import X
XL=-41.46;LAND=(-31.6,-4.5,-17.2,7.75);P=dict(p54.P);D=2.0
for r,(x,y,a,s) in list(P.items()):
    if (x<-13.5 and r!='C72') or r in('J4','J5','R25','R26','R27','R28','L2','U3','C14','C15','R14','R15'): P[r]=(round(x+D,3),y,a,s)
def f(r,x,y,a=0,s='F'): P[r]=(x,y,a%360,s)
def b(r,x,y,a=0): f(r,x,y,a,'B')
f('J4',-14.45,-5.6,180);b('J5',-14.45,-5.6,0)
f('D6',-14.2,4.4,0);f('SW1',-14.6,7.35,180);f('R71',-16.4,1.1,90);f('D5',-10.72,7.2,180)
f('SW2',-14.95,-1.05,180);f('R45',X-6.7,1.2,0);f('C52',X-6.7,-1.8,180)
for i,r in enumerate(('R29','C25','R21','R43','R19','R24')): b(r,-10.1,-5.6+i,0)
b('C50',1.2,-3.3,0);b('C49',-.55,-2.3,0) ;b('R41',1.6,-2.3,0);b('C59',1.6,-1.3,0);b('R40',1.6,-.3,0);b('C21',.9,1.7,0);b('TP2',-.4,-.6)
def extra(*a):
    p54.DT=2;p54.DB=2;p54.XB=-16.5;p54.P=P;p54.extra(*a);p54.DT=0
if __name__=='__main__':
    import pv
    pv.check(P,XL,LAND);pv.draw(P,'F',(-21,-9,11,9),'w/c2.png',61,XL);pv.draw(P,'B',(XL-.5,-9,11,9),'w/b2.png',36,XL,LAND)
DT=2.0
