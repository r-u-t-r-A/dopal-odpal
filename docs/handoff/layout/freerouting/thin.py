import re,sys
sys.path.insert(0,'..');import design as d
keep={(round((x+160)*1000),round((y+100)*1000)) for n,x,y,*_ in d.VI}
s=open('r1.dsn').read();cut=0
def f(m):
    global cut
    x,y=float(m[1]),-float(m[2]);px,py=x/1000-160,y/1000-100
    near=any(abs(x-a)<3 and abs(y-b)<3 for a,b in keep)
    rf=px<-6.5 and abs(py-1.7)<1.6; ring=max(abs(px+23.2),abs(py-1.6))<5.8
    if near or rf or ring: return m[0]
    cut+=1;return ''
s=re.sub(r'\(via "[^"]*"\s+(-?[\d.]+)\s+(-?[\d.]+)\s+\(net GND\)\s*\(type \w+\)\s*\)',f,s)
print('GND vias removed for test:',cut);open('r3.dsn','w').write(s)
