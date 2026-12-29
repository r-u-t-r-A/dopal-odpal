from plan import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle as R
def draw(P,fn='plan.png',xl=None):
    fig,ax=plt.subplots(2,1,figsize=(26,24))
    for a,s in zip(ax,'FB'):
        a.add_patch(R((XL,-YE),XR-XL,2*YE,fill=False,lw=2))
        if s=='B': a.add_patch(R((HS[0],HS[1]),HS[2]-HS[0],HS[3]-HS[1],color='orange',alpha=.3))
        for r,v in P.items():
            for q in crt(r,v)[s]:
                own=v[0]==s
                a.add_patch(R((q[0],q[1]),q[2]-q[0],q[3]-q[1],fc='lightblue' if own else 'lightgrey',ec='k',lw=.6,alpha=.6))
                a.text((q[0]+q[2])/2,(q[1]+q[3])/2,r,ha='center',va='center',fontsize=8)
            for n,x,y,w,h,t,l in pads(r,v):
                if v[0]==s or t[:2] in('th','np'):
                    a.add_patch(R((x-w/2,y-h/2),w,h,color='r' if n=='1' else 'brown',alpha=.35))
        a.set_xlim(XL-1,XR+2);a.set_ylim(YE+.5,-YE-.5);a.set_aspect('equal');a.set_title(s+' (top view)');a.set_xticks(range(-40,12,2));a.grid(alpha=.3)
    plt.tight_layout();plt.savefig(S_+'/'+fn,dpi=60)
S_='/tmp/claude-1000/s/355935164456/scratchpad/floorplan'
if __name__=='__main__':
    P2,f=solve(P,list(S));print('fail',f,'missing',set(C)-set(P2));json.dump(P2,open('p.json','w'));draw(P2)
