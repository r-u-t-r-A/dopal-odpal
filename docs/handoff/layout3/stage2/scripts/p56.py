# final placement, 56.0 mm. Tail = stage 1 tail moved 2 mm out; U4 group 0.6 mm toward the tail
import p54
XL=-45.46;X=-5.6;LAND=(-35.6,-4.5,-21.2,7.75);P={}
FIX={'J2','J3','D2','D4','C13','R10','R11','R12','R13','C54','C55','R44','C38','C27','C24','R16'}
LINK={'J4','J5','R25','R26','R27','R28','L2','U3','C14','C15','R14','R15'}
MID={'D6','C21','R29','C25','R21','R43','R19','R24','D5'}
for r,(x,y,a,s) in p54.P.items():
    if r in FIX: d=0
    elif r in LINK: d=-.35
    elif r in MID: d=0
    elif x>-14.8: d=-.6
    elif x<-17.5 or r in(): d=-2
    else: d=-.6
    P[r]=(round(x+d,3),y,a,s)
def m(r,x=None,y=None,a=None):
    o=P[r];P[r]=(o[0] if x is None else x,o[1] if y is None else y,o[2] if a is None else a,o[3])
m('SW1',-17.0);m('SW2',-17.0);m('R40',-17.8);m('C72',X-10.1)
if __name__=='__main__':
    import pv
    print(set(P)^set(pv.G));pv.check(P,XL,LAND)
    pv.draw(P,'F',(XL-.5,-9,-20,9),'w/a.png',72,XL);pv.draw(P,'F',(-23,-9,11,9),'w/c.png',58,XL);pv.draw(P,'B',(XL-.5,-9,11,9),'w/b.png',35,XL,LAND)
