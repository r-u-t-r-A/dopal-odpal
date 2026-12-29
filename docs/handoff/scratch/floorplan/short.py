import sys; sh=float(sys.argv[1])
import place; place.XL=-39.46+sh
src=open('plan.py').read()
ns={}
exec(compile(src,'plan','exec'),ns)
import re
P=ns['P'];XL0=-39.46
ns['XL']=place.XL
P={r:((v[0],v[1]+(sh if v[1]<-16.3 or r in('R71',) else 0),v[2],v[3])) for r,v in P.items()}
hs=ns['HS'];ns['HS']=(hs[0]+sh,hs[1],-16.4,hs[3])
S=ns['S']
for r,(sd,reg,t) in list(S.items()):
    reg=tuple((q+sh if q<-16.3 and q>-39.4 else(max(q,place.XL+.1))) if i%2==0 else q for i,q in enumerate(reg))
    S[r]=(sd,reg,[(a,(b if isinstance(b,str) or b[0]>-16.3 else(b[0]+sh,b[1])),w) for a,b,w in t])
P['SW2']=('F',-13.6,-1.06,180);P['R71']=('F',-15.4+sh,1.13,90);P['R73']=('F',-18.3+sh,1.13,90)
S['U7']=('FB',(-35,-8.89,-16.2,1),S['U7'][2]); S['C22']=('FB',)+S['C22'][1:]
for i in range(1,7): S[f'TP{i}']=('FB',(place.XL,-8.8,3 if i==2 else -16.2,8.8),S[f'TP{i}'][2])
P2,f=ns['solve'](P,list(S),2)
from collections import Counter
bad=[]
L=[(r,s,q) for r,v in P2.items() for s,qq in ns['crt'](r,v).items() for q in qq]
for i,a in enumerate(L):
    for b in L[i+1:]:
        if a[0]!=b[0] and a[1]==b[1] and min(a[2][2],b[2][2])-max(a[2][0],b[2][0])>1e-3 and min(a[2][3],b[2][3])-max(a[2][1],b[2][1])>1e-3: bad.append((a[0],b[0],a[1]))
print(sh,'L=',round(place.XR-place.XL,2),'fail',f,'overlap',bad)
