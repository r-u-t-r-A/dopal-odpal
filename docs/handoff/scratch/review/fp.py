import re,sys
for f in sys.argv[1:]:
    t=open(f).read()
    print('##',f.split('/')[-1])
    for m in re.finditer(r'\(pad\s+"([^"]*)"\s+(\w+)\s+(\w+)(.*?)(?=\n\s*\(pad |\Z)',t,re.S):
        b=m[4]
        at=re.search(r'\(at ([^)]*)\)',b)[1]; sz=re.search(r'\(size ([^)]*)\)',b)[1]
        dr=re.search(r'\(drill ([^)]*)\)',b)
        ly=re.search(r'\(layers ([^)]*)\)',b)[1]
        print('  ',m[1] or '-',m[2],m[3],'at',at,'size',sz,'drill '+dr[1] if dr else '',ly.replace('"',''))
