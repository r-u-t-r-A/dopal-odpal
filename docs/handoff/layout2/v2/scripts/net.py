import pcbnew,re
LD='/tmp/claude-1000/s/355935164456/scratchpad/r3/w/'
s=open(LD+'sch.net').read();N={}
for blk in re.split(r'\n\t\t\(net\n',s[s.index('(nets'):])[1:]:
    nm=re.search(r'\(name "([^"]*)"',blk).group(1)
    for r,p in re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)',blk): N[r,p]=nm
b=pcbnew.LoadBoard(LD+'final.kicad_pcb');B={}
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetNumber(): B.setdefault((f.GetReference(),p.GetNumber()),set()).add(p.GetNetname())
C={}
comps=s[s.index('(components'):s.index('(libparts')]
for blk in re.split(r'\n\t\t\(comp\n',comps)[1:]:
    C[re.search(r'\(ref "([^"]+)"',blk).group(1)]=(re.search(r'\(value "([^"]*)"',blk).group(1),(re.search(r'\(footprint "([^"]*)"',blk) or [0,''])[1])
F={f.GetReference():(f.GetValue(),f.GetFPIDAsString()) for f in b.GetFootprints()}
print('sch nodes',len(N),'board pads',len(B),'net diffs',[(k,N.get(k),B.get(k)) for k in sorted(set(N)|set(B)) if {N.get(k,'')}!=B.get(k)][:20])
print('comps',len(C),len(F),'diffs',[(k,C.get(k),F.get(k)) for k in sorted(set(C)|set(F)) if C.get(k)!=F.get(k)][:20])
