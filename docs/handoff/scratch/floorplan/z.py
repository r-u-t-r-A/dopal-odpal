import math,numpy as np
def ms(w,h,er,t):
    """Hammerstad-Jensen microstrip, thickness corrected"""
    u=w/h; T=t/h
    du1=T/math.pi*math.log(1+4*math.e/(T/math.tanh(math.sqrt(6.517*u))**-2)) if 0 else T/math.pi*math.log(1+4*math.e/(T*(1/math.tanh(math.sqrt(6.517*u)))**2))
    dur=.5*(1+1/math.cosh(math.sqrt(er-1)))*du1
    Z01=lambda u:59.96*math.log((6+(2*math.pi-6)*math.exp(-(30.666/u)**.7528))/u+math.sqrt(1+4/u/u))
    def ee(u):
        a=1+math.log((u**4+(u/52)**2)/(u**4+.432))/49+math.log(1+(u/18.1)**3)/18.7
        b=.564*((er-.9)/(er+3))**.053
        return (er+1)/2+(er-1)/2*(1+10/u)**(-a*b)
    e=ee(u+dur); return Z01(u+dur)/math.sqrt(e), e*(Z01(u+du1)/Z01(u+dur))**2
def solve(f,target,a,b):
    for _ in range(60):
        m=(a+b)/2
        if f(m)>target:a=m
        else:b=m
    return m
if __name__=='__main__':
    for er in(4.1,4.5):
        w=solve(lambda w:ms(w,.0993,er,.035)[0],50,.05,.5);print('er',er,'w50=',round(w,4),'Z(.1565)=',ms(.1565,.0993,er,.035),'Z(.16)',round(ms(.16,.0993,er,.035)[0],1),'Z(.17)',round(ms(.17,.0993,er,.035)[0],1))
    # finite difference: CPWG / diff, trapezoid ignored
    def fd(trs,h,er,t,gap,mask=.015,erm=3.5,d=.005,W=1.2,H=.7):
        """trs: list of (x0,x1,V); side ground on same layer beyond gap; returns C' (F/m) from energy of dielectric and air"""
        nx=int(W/d)+1;ny=int((h+H)/d)+1
        x=(np.arange(nx)-nx//2)*d;y=np.arange(ny)*d
        V=np.full((nx,ny),np.nan);V[:,0]=0;V[:,-1]=0;V[0]=0;V[-1]=0
        metal=np.zeros((nx,ny),bool);yy=(y>=h-1e-9)&(y<=h+t+1e-9);X0=min(a for a,_,_ in trs);X1=max(b for _,b,_ in trs)
        for a,b,v in trs: V[np.ix_((x>=a-1e-9)&(x<=b+1e-9),yy)]=v;metal[np.ix_((x>=a-1e-9)&(x<=b+1e-9),yy)]=1
        if gap: 
            s=(x<=X0-gap+1e-9)|(x>=X1+gap-1e-9);V[np.ix_(s,yy)]=0;metal[np.ix_(s,yy)]=1
        def eps(air):
            E=np.ones((nx-1,ny-1))
            if air:return E
            yc=(y[:-1]+y[1:])/2;xc=(x[:-1]+x[1:])/2
            E[:,yc<h]=er
            m=np.zeros_like(E,bool)
            m[:, (yc>h)&(yc<h+mask)]=1
            k=int(round(mask/d))
            near=np.zeros((nx,ny),bool)
            for i in range(-k,k+1):
                for j in range(-k,k+1): near|=np.roll(np.roll(metal,i,0),j,1)
            m|=near[:-1,:-1]&near[1:,1:]&(yc>h)[None,:]
            E[m]=erm
            return E
        out=[]
        for air in(0,1):
            E=eps(air);P=np.pad(E,1,mode='edge')
            # node i,j surrounded by cells
            c=lambda i,j:P[i:i+nx,j:j+ny]
            a,b,cc,dd=c(0,0),c(1,0),c(0,1),c(1,1)
            g={(1,0):(b+dd)/2,(-1,0):(a+cc)/2,(0,1):(cc+dd)/2,(0,-1):(a+b)/2}
            free=np.isnan(V);U=np.where(free,0,V)
            G=sum(g.values());I,J=np.indices((nx,ny));om=1.975
            col=[free&((I+J)%2==k) for k in(0,1)]
            for it in range(2500):
                for k in(0,1):
                    N=np.zeros_like(U)
                    N[1:-1,1:-1]=(g[(1,0)][1:-1,1:-1]*U[2:,1:-1]+g[(-1,0)][1:-1,1:-1]*U[:-2,1:-1]+g[(0,1)][1:-1,1:-1]*U[1:-1,2:]+g[(0,-1)][1:-1,1:-1]*U[1:-1,:-2])/G[1:-1,1:-1]
                    U[col[k]]+=om*(N[col[k]]-U[col[k]])
            W_=0.5*((g[(1,0)][:-1]*(U[1:]-U[:-1])**2).sum()+(g[(0,1)][:,:-1]*(U[:,1:]-U[:,:-1])**2).sum())
            out.append(2*W_*8.854e-12)
        return out
    c0=2.998e8
    for w in(.15,.16,.17):
      for gap in(None,.2,.3):
        for er in(4.1,4.5):
            C,C0=fd([(-w/2,w/2,1)],.1,er,.035,gap);print('SE w',w,'gap',gap,'er',er,'Z',round(1/(c0*math.sqrt(C*C0)),1),'ee',round(C/C0,2))
    for w,s in((.14,.15),(.13,.15),(.15,.15)):
        for er in(4.1,4.5):
            C,C0=fd([(-s/2-w,-s/2,1),(s/2,s/2+w,-1)],.1,er,.035,.2); # energy both lines at +-1: Codd per line =C/2
            print('DIFF w',w,'s',s,'er',er,'Zdiff',round(2/(c0*math.sqrt(C/2*C0/2)),1))
