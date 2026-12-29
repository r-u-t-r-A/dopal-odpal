from lib import *
C=netlist()
B={'A DC in + 5V':'J1 F1 Q1 R1 D8 D1 C1 U1 R2 R3 R4 R5 C2 C3 U2 R6 R7 R8 R9 C4 L1 C5 C6 C7 C8 C9 C10 C11 C12 R17',
'B USB + 3V3':'J2 R10 R11 R12 R13 D2 D3 C13 D4 D5 C14 R16 U3 L2 R14 R15 C15',
'C MCU core':'U4 U5 Y1 C40 C41 C42 C43 C44 C45 C46 C47 L40 C48 C49 C50 C51 C52 C53 C54 C55 C56 C57 L41 R40 C58 SW1 R41 C59 SW2 R42 D40 R43 R44 C60 R45 C61 R18 R19 C27',
'D header':'J3','E link':'J4 J5 R25 R26 R27 R28 D7',
'F PA enable + thermal':'R20 C20 D6 C21 R21 R29 C25 U6 C26 R35 R36 R37 R38 U7 C22 C23 R24 NTC1 C24',
'G RF + PA':'U8 C30 C31 R31 C32 C33 R32 C34 C35 L5 C36 C37 R33 R34 C38 C70 R70 C71 C72 R71 R72 R73 C73 C74 C75 FL1 J6',
'H test points':'TP1 TP2 TP3 TP4 TP5 TP6'}
allr=[r for v in B.values() for r in v.split()]
assert sorted(allr)==sorted(C),set(C)^set(allr)
def rects(fp,side):
    f=load(fp); L=[]
    segs=[p for k,p in f['cy'][side] if k!='fp_rect']
    for k,p in f['cy'][side]:
        if k=='fp_rect': L.append((min(a[0] for a in p),min(a[1] for a in p),max(a[0] for a in p),max(a[1] for a in p)))
    if segs:
        P=[q for s in segs for q in s]; L.append((min(a[0] for a in P),min(a[1] for a in P),max(a[0] for a in P),max(a[1] for a in P)))
    return L
if __name__=='__main__':
    T=[0,0,0]
    for b,v in B.items():
        s=[sum((r[2]-r[0])*(r[3]-r[1]) for x in v.split() for r in rects(C[x]['fp'],sd)) for sd in'FB']
        print(f"{b:24s} n={len(v.split()):3d} own-side {s[0]:7.1f} other-side {s[1]:6.1f}"); T[0]+=s[0];T[1]+=s[1];T[2]+=len(v.split())
    print(T)
