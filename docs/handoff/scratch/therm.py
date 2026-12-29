import numpy as np
K=390.;P=4.7
def run(T=1.2,fill=8.,drill=.25,n=25,ring=0.0,plate=.02,hs_iso=True,adh_k=3.,adh_t=.1,topspread=.3):
    h=.2;N=70;core=T-2*(.0994+.035+.0152)
    tc=[.035,.0152,.0152,.035];td=[.0994,core,.0994]
    x=(np.arange(N)+.5)*h-7;X,Y=np.meshgrid(x,x)
    ep=(abs(X)<1.3)&(abs(Y)<1.3); area=ep.sum()*h*h
    r=drill/2;A=np.pi*(r*r-(r-plate)**2);Af=np.pi*(r-plate)**2
    kep=(n*A*K+n*Af*fill)/area
    rg=(np.maximum(abs(X),abs(Y))>2.8)&(np.maximum(abs(X),abs(Y))<5.5)
    kr=ring*np.pi*(.15**2-.13**2)*K
    kz=np.full((N,N),.35)
    kz[ep]+=kep;kz[rg]+=kr
    a=(h*1e-3)**2
    gl=[K*tc[l]*1e-3*.95*(np.where(ep,1.,topspread) if l==0 else np.ones((N,N))) for l in range(4)]
    gx=np.array([2*g[1:]*g[:-1]/(g[1:]+g[:-1]) for g in gl]);gy=np.array([2*g[:,1:]*g[:,:-1]/(g[:,1:]+g[:,:-1]) for g in gl])
    gz=np.array([kz*a/((td[l]+tc[l])*1e-3) for l in range(3)]);gs=adh_k*a/(adh_t*1e-3)
    def op(t):
        o=np.zeros_like(t)
        d=gx*(t[:,1:]-t[:,:-1]);o[:,1:]+=d;o[:,:-1]-=d
        d=gy*(t[:,:,1:]-t[:,:,:-1]);o[:,:,1:]+=d;o[:,:,:-1]-=d
        d=gz*(t[1:]-t[:-1]);o[1:]+=d;o[:-1]-=d
        o[3]+=gs*t[3];return o
    b=np.zeros((4,N,N));b[0][ep]=P/ep.sum()
    D=np.zeros((4,N,N))
    D[:,1:]+=gx;D[:,:-1]+=gx;D[:,:,1:]+=gy;D[:,:,:-1]+=gy;D[1:]+=gz;D[:-1]+=gz;D[3]+=gs
    t=np.zeros_like(b);r_=b.copy();z=r_/D;p=z.copy();rz=(r_*z).sum()
    for _ in range(20000):
        q=op(p);al=rz/(p*q).sum();t+=al*p;r_-=al*q
        if np.abs(r_).max()<1e-9:break
        z=r_/D;n_=(r_*z).sum();p=z+n_/rz*p;rz=n_
    assert abs((gs*t[3]).sum()-P)<1e-3
    return t[0][ep].mean()/P,t[0].max()/P
for kw in [dict(fill=.3),dict(fill=8),dict(fill=390),dict(fill=8,ring=.6),dict(fill=8,ring=.6,drill=.3),dict(fill=.3,ring=.6,drill=.3),dict(fill=8,ring=.6,drill=.3,T=1.0),dict(fill=8,ring=.6,drill=.3,T=.8),dict(fill=8,ring=.6,drill=.3,T=.8,plate=.018)]:
    m,x=run(**kw); print(kw,'mean %.1f max %.1f K/W -> heatsink budget at 25C air: %.1f K/W (4.7W)'%(m,x,60/P-x))
