import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from sx import *
S='/var/lib/flatpak/runtime/org.kicad.KiCad.Library.Symbols/x86_64/stable/5efd3530156c3956dc77edb7eae96d17af84a272e6e510235ad3a35ef8f3773e/files/symbols/'
D='/home/ruter/dopał-odpał/dopal-odpal-pcb/lib/dopal.kicad_sym'
want=sys.argv[1:]
cache={}
def lib(l):
    if l not in cache:
        t=parse(open(D if l=='dopal' else S+l+'.kicad_sym').read()); cache[l]={s[1]:s for s in kids(t,'symbol')}
    return cache[l]
if want==['LIST']: print(*lib('dopal'),sep='\n'); sys.exit()
for w in want:
    l,n=w.split(':'); s=lib(l).get(n)
    if not s: print('!!',w,'missing'); continue
    b=s
    while kid(b,'extends'): b=lib(l)[kid(b,'extends')[1]]
    pr={p[1]:p[2] for p in kids(s,'property')}
    print('==',w,{k:v for k,v in pr.items() if not k.startswith('ki_') and k not in('Description','Datasheet')})
    xs=[]
    for u in [b]+kids(b,'symbol'):
        for r in kids(u,'rectangle'): print('  rect',kid(r,'start')[1:],kid(r,'end')[1:])
        for p in kids(u,'pin'):
            a=kid(p,'at'); print('  %s %s %s (%s,%s,%s) %s%s'%(kid(p,'number')[1],kid(p,'name')[1],p[1],a[1],a[2],a[3],'len'+kid(p,'length')[1],' HID' if kid(p,'hide') or 'hide' in p else ''),end=';')
        if kids(u,'pin'): print()
