import re,sys
t=open('n.net').read()
tok=re.findall(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()]+',t)
def P(i):
    r=[]
    while True:
        x=tok[i]
        if x=='(':
            v,i=P(i+1); r.append(v)
        elif x==')': return r,i+1
        else: r.append(x.strip('"')); i+=1
tree,_=P(1)
g=lambda n,k:[x for x in n if isinstance(x,list) and x and x[0]==k]
comps={}
for c in g(g(tree,'components')[0],'comp'):
    f={x[1][1]:(x[2] if len(x)>2 else '') for x in g(g(c,'fields')[0],'field')} if g(c,'fields') else {}
    pr=[p[1][1] for p in g(c,'property')]
    comps[g(c,'ref')[0][1]]=(g(c,'value')[0][1],(g(c,'footprint') or [['','']])[0][1],f,[p for p in pr if p in('dnp','exclude_from_bom')])
nets={}
pins={}
for n in g(g(tree,'nets')[0],'net'):
    name=g(n,'name')[0][1]
    for x in g(n,'node'):
        r=g(x,'ref')[0][1];p=g(x,'pin')[0][1];pf=(g(x,'pinfunction') or [['','']])[0][1]
        nets.setdefault(name,[]).append(f'{r}.{p}')
        pins.setdefault(r,[]).append((p,pf,name))
k=lambda s:[int(a) if a.isdigit() else a for a in re.split(r'(\d+)',s)]
for r in sorted(comps,key=k):
    v,fp,f,pr=comps[r]
    f={a:b for a,b in f.items() if b and a not in('Footprint','Datasheet','Description')}
    print(r,'|',v,'|',fp,'|',f,pr)
print()
for n in sorted(nets,key=k): print(n,':',' '.join(sorted(nets[n],key=k)))
print()
for r in sorted(pins,key=k):
    if r[0] in 'UQDJLYFS' or len(pins[r])>2:
        print(r,comps[r][0]); [print('   ',a,b,'->',c) for a,b,c in sorted(pins[r],key=lambda z:k(z[0]))]
