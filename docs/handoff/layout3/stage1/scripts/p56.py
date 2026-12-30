# 56.0 mm study: p54 with the tail moved 2.0 mm away from U4
import p54
from p54 import X
D=-2.0;XL=-43.46+D;DT=D;LAND=tuple(a+D if i%2==0 else a for i,a in enumerate(p54.LAND));P=dict(p54.P)
for r,(x,y,a,s) in list(P.items()):
    if x<-13.5 and r not in('C72','R45','C71','C59') or r in('L2','U3','C14','C15','R14','R15','R25','R26','R27','R28'): P[r]=(round(x+D,3),y,a,s)
def extra(*a):
    p54.DT=D;p54.DB=D;p54.XB=-18.5+D;p54.P=P;p54.extra(*a);p54.DT=0
if __name__=='__main__':
    import pv;pv.check(P,XL,LAND)
