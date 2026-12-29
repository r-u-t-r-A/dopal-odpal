import json,sys,matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch,Circle
import hashlib,colorsys
def col(n):
    if n=='GND':return (.45,.55,.45)
    if n=='' or n.startswith('unc'): return (.7,.7,.7)
    h=int(hashlib.md5(n.encode()).hexdigest(),16);return colorsys.hsv_to_rgb((h%997)/997,.65,.9)
def draw(o,L,box,fn,lab=True,scale=60,zones=True):
    x0,y0,x1,y1=box;fig,ax=plt.subplots(figsize=((x1-x0)*scale/100,(y1-y0)*scale/100),dpi=100)
    fig.subplots_adjust(.03,.03,.99,.99)
    def P(poly,**k):
        v=[];c=[]
        for r in poly:
            if len(r)<3: continue
            v+=r+[r[0]];c+=[Path.MOVETO]+[Path.LINETO]*(len(r)-1)+[Path.CLOSEPOLY]
        if v: ax.add_patch(PathPatch(Path(v,c),**k))
    if zones:
        for z in sorted(o['zones'],key=lambda z:z['pr']):
            if z['L']!=L: continue
            if z['rule']:
                for p in z['out']: P(p,fc='none',ec='r',hatch='xx',lw=.5)
            else:
                for p in z['fill']: P(p,fc=col(z['net']),ec=col(z['net']),alpha=.35,lw=.4)
    for t in o['tracks']:
        if t['L']==L: 
            ax.plot([t['a'][0],t['b'][0]],[t['a'][1],t['b'][1]],color=col(t['net']),lw=t['w']*scale*.72*.96,solid_capstyle='round',alpha=.8)
    for p in o['pads']:
        if L in p['L']:
            for q in p['poly']: P(q,fc=col(p['net']),ec='k',lw=.4)
            if lab and x0<p['x']<x1 and y0<p['y']<y1 and not(p['ref']in('U8','U4') and p['drill']): ax.text(p['x'],p['y'],p['ref']+'.'+p['n']+'\n'+p['net'].split('/')[-1][:12],fontsize=scale/14,ha='center',va='center',clip_on=True)
        if p['drill']: ax.add_patch(Circle((p['x'],p['y']),p['drill']/2,fc='w',ec='k',lw=.3))
    for v in o['vias']:
        ax.add_patch(Circle((v['x'],v['y']),v['d']/2,fc=col(v['net']),ec='k',lw=.5));ax.add_patch(Circle((v['x'],v['y']),v['h']/2,fc='w',ec='k',lw=.3))
    ax.plot([-53.46,10.541,10.541,-53.46,-53.46],[-8.89,-8.89,8.89,8.89,-8.89],'k',lw=1)
    ax.set_xlim(x0,x1);ax.set_ylim(y1,y0);ax.grid(alpha=.3)
    ax.set_xticks(range(int(x0),int(x1)+1));ax.set_yticks(range(int(y0),int(y1)+1));ax.tick_params(labelsize=7);fig.savefig(fn);plt.close(fig)
if __name__=='__main__':
    o=json.load(open(sys.argv[1]));draw(o,sys.argv[2],tuple(map(float,sys.argv[3].strip().split(','))),sys.argv[4],scale=float(sys.argv[5]) if len(sys.argv)>5 else 60)
