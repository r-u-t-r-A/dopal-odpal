import numpy as np
def Z(w,cut,gap=.2,top=1.0):
    dy=.025;Y=3.2;ny=int(2*Y/dy)+1;y=np.linspace(-Y,Y,ny)
    # z levels upward: In2 at 0, core .865, In1 .0152, prepreg .0994, Cu .035, air
    zl=[np.linspace(0,.865,26),np.array([.8802]),np.linspace(.8802,.9796,9)[1:],np.array([.9971,1.0146]),1.0146+np.cumsum(.0175*1.22**np.arange(23))]
    z=np.concatenate(zl);nz=len(z);dz=np.diff(z)
    er=np.where(z[:-1]<.8649,4.6,np.where(z[:-1]<.9795,4.1,1.0))
    fix=np.full((nz,ny),np.nan);fix[0]=0;fix[-1]=0;fix[:,0]=0;fix[:,-1]=0
    i1=[26-1,26];it=[i for i in range(nz) if .9795<z[i]<1.0147]
    for i in i1: fix[i,(np.abs(y)>=cut/2-1e-6)]=0
    for i in it: fix[i,np.abs(y)<=w/2+1e-6]=1;fix[i,np.abs(y)>=w/2+gap-1e-6]=0
    def C(e):
        ez=e/dz                                  # vertical conductance per dy
        gv=ez*dy;gh=np.zeros(nz);gh[:-1]+=e*dz/2;gh[1:]+=e*dz/2;gh/=dy
        V=np.where(np.isnan(fix),0,fix).astype(float);free=np.isnan(fix);U=np.zeros((nz,1));D=np.zeros((nz,1));U[:-1,0]=gv;D[1:,0]=gv;G=gh[:,None];S=U+D+2*G
        jj,ii=np.meshgrid(np.arange(ny),np.arange(nz));rb=[free&((ii+jj)%2==k) for k in(0,1)]
        P=np.zeros((nz+2,ny+2));P[1:-1,1:-1]=V
        for n in range(6000):
            for m in rb:
                N=(U*P[2:,1:-1]+D*P[:-2,1:-1]+G*(P[1:-1,2:]+P[1:-1,:-2]))/S
                q=P[1:-1,1:-1];q[m]+=1.93*(N-q)[m]
        V=P[1:-1,1:-1];E=.5*np.sum(gv[:,None]*np.diff(V,axis=0)**2)+.5*np.sum(G*np.diff(V,axis=1)**2);return 2*E*8.854e-12
    a=C(er);b=C(np.ones_like(er));return 1/(2.998e8*np.sqrt(a*b)),a*1e12/1e3,a/b
print('trace .155 (check)',Z(.15,0))
for n,w in(('FL1.1 / FL1.3 (1.8 wide)',1.8),('J6.1 (1.0 wide)',1.0)):
    for c in(0,w): r=Z(w,c);print(n,'cut' if c else 'solid In1','Z=%.1f ohm C=%.3f pF/mm -> %.2f pF for 1.05 mm, er_eff %.2f'%(r[0],r[1],r[1]*1.05,r[2]))
