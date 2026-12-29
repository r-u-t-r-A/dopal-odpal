import re,sys,collections
sys.path.insert(0,'.')
from sx import *
n=parse(open('net.net').read())
comps={kid(c,'ref')[1]:c for c in kids(kid(n,'components'),'comp')}
act={}; nets=collections.defaultdict(set)
for x in kids(kid(n,'nets'),'net'):
    nm=kid(x,'name')[1]
    for d in kids(x,'node'):
        p=(kid(d,'ref')[1],kid(d,'pin')[1]); act[p]=nm; nets[nm].add(p)
exp={}
def P(ref,*a):
    for i,v in enumerate(a,1):
        if v: exp[(ref,str(i))]=v
def M(ref,s):
    for t in s.split(','):
        pins,net=t.split('=')
        for p in pins.split('+'): exp[(ref,p.strip())]=net.strip()
G='GND';V3='+3V3';PA='+5V_PA';SYS='+5V_SYS';VP='VIN_PROT'
# A
P('J1','VBAT_IN',G);P('F1','VBAT_IN','VBAT_F')
Q={'D':'VBAT_F','G':'Q1_G','S':'VBAT_P'}
P('R1','Q1_G',G);P('D8','VBAT_P','Q1_G');P('D1','VBAT_P',G);P('C1','VBAT_P',G)
M('U1','1+4=U1_UV,2=U1_OV,3=EN_5V,5=VBAT_P,6=VIN_PROT,7=DVDT,8=GND,9=ILM,10=ITIMER')
P('R2','VBAT_P','U1_UV');P('R3','U1_UV','U1_OV');P('R4','U1_OV',G);P('R5','ILM',G);P('C2','DVDT',G);P('C3','ITIMER',G)
M('U2','1+4+6+10+15=GND,2=PA_EN,3=VAUX,5=FB_5V,7+8=+5V_PA,9=L2_SW,11=L1_SW,12+13=VIN_PROT,14=EN_5V')
P('R6',VP,'EN_5V');P('R7','EN_5V',G);P('R8',PA,'FB_5V');P('R9','FB_5V',G);P('C4','VAUX',G);P('L1','L1_SW','L2_SW')
for c in 'C5 C6 C7 C8'.split():P(c,VP,G)
for c in 'C9 C10 C11 C12 R17'.split():P(c,PA,G)
P('R18',VP,'VBAT_ADC');P('R19','VBAT_ADC',G);P('C27','VBAT_ADC',G)
# B
P('R10','CC1',G);P('R11','CC2',G);P('R12','USB_DP_C','USB_DP');P('R13','USB_DM_C','USB_DM');P('D2','VBUS',G)
M('D3','3=USB_DP_C,5=USB_DM_C,4=GND');P('C13','VBUS',G);P('D4',SYS,'VBUS');P('D5',SYS,PA);P('C14',SYS,G);P('R16','VBUS',G)
M('U3','1=GND,2=SW_3V3,3+4=+5V_SYS,5=FB_3V3');P('L2','SW_3V3',V3);P('R14',V3,'FB_3V3');P('R15','FB_3V3',G);P('C15',V3,G)
# C
t=open('/home/ruter/dopał-odpał/docs/circuit-spec-block-c.md').read()
for l in t.splitlines():
    if l.startswith('|'):
        c=[x.strip() for x in l.strip('|').split('|')]
        if len(c)==6:
            for a,b in zip(c[::2],c[1::2]):
                m=re.match(r'(\d+) ',a)
                if m and b!='NC': exp[('U4',m.group(1))]=b.split(' ')[0]
        elif len(c)==4 and re.match(r'^(C|L|R|SW|D)\d+$',c[0]):
            k=c[2]
            if c[0]=='D40': P('D40','LED_N','LED_A')
            else: P(c[0],*k.split(' - '))
M('U5','1=SPICS0,2=SPIQ,3=SPIWP,4=GND,5=SPID,6=SPICLK,7=SPIHD,8=VDD_SPI');P('Y1','XTAL_N',G,'XTAL_P_Y',G)
P('J3','GPIO1','GPIO0','GPIO25','GPIO7','GPIO23','GPIO24','GPIO11_HDR','GPIO12','GPIO8','GPIO9','GPIO10',V3,G,SYS)
for j in('J4','J5'):P(j,'LINK_CMD','LINK_RSP',G);exp[(j,'MP')]=G
P('R25','LINK_CMD','LINK_CMD_MCU');P('R26','LINK_RSP','LINK_RSP_MCU');P('R27','LINK_CMD',V3);P('R28','LINK_RSP',V3)
M('D7','3=LINK_CMD,5=LINK_RSP,4=GND')
# F
P('R20','PA_HB','HB_A');P('C20','HB_A','HB_B');P('D6',G,'PA_RES','HB_B');P('C21','PA_RES',G);P('R21','PA_RES',G);P('R29','PA_RES','PA_EN');P('C25','PA_EN',G)
P('U6','TRIP0',G,'PA_EN',V3,V3,'TRIP1');P('C26',V3,G);P('R35','TRIP0',G);P('R36','TRIP0',V3);P('R37','TRIP1',V3);P('R38','TRIP1',G)
M('U7','1=+5V_PA,2=GND,3=PA_EN,5=VREF_PA');P('C22',PA,G);P('C23','VREF_PA',G);P('R24',V3,'NTC_ADC');P('NTC1','NTC_ADC',G);P('C24','NTC_ADC',G)
# G
M('U8','3=PA_IN,5=VREF_PA,6=SP1,7=SP2,8+19+9+18+20=+5V_PA,10=DET,13=PA_OUT,1+2+4+11+12+14+15+16+17+21=GND')
for c in 'C30 C32 C33 C36 C37'.split():P(c,PA,G)
P('C31',PA,'*a');P('R31','*a',G);P('R32','SP1','*b');P('C34','*b','VREF_PA');P('C35','SP2','*c');P('L5','*c','VREF_PA')
P('R33','DET',G);P('R34','DET','DET_ADC');P('C38','DET_ADC',G)
P('C70','RF_C5',G);P('R70','RF_C5','RF_M1');P('C71','RF_M1',G);P('C72','RF_M1','RF_M2');P('R71','RF_M2',G);P('R72','RF_M2','RF_PAD');P('R73','RF_PAD',G);P('C73','RF_PAD','PA_IN')
P('C74','PA_OUT','RF_A');P('C75','RF_A',G);M('FL1','1=RF_A,3=RF_ANT,2+4=GND');P('J6','RF_ANT',G)
for i,x in enumerate([PA,V3,VP,'PA_EN','VREF_PA',G],1):P(f'TP{i}',x)
nm=lambda s:s.split('/')[-1]
E2=collections.defaultdict(set)
for k,v in exp.items():E2[v].add(k)
A2=collections.defaultdict(set)
for k,v in act.items():A2[v].add(k)
refs2=lambda r:comps[r]
two=set(r for r in comps if re.match(r'^(R|C|L|SW|F)\d+$',r))
bad=0
# named nets; two-terminal unpolarised parts: compare as sets
def canon(k): return k
used=collections.defaultdict(set)
for r in sorted(set(k[0] for k in exp)|set(comps)):
    if r in('Q1','J2'):continue
    if r not in comps: print('MISSING COMP',r);bad+=1;continue
    e={k[1]:v for k,v in exp.items() if k[0]==r}; a={k[1]:nm(v) for k,v in act.items() if k[0]==r}
    if not e: print('NOT IN SPEC',r,a);bad+=1;continue
    fix=lambda v:'*' if v.startswith('*') or v.startswith('Net-(') else v
    if r in two:
        if sorted(map(fix,e.values()))!=sorted(map(fix,a.values())): print('DIFF',r,e,a);bad+=1
    else:
        for p in sorted(set(e)|set(a)):
            x,y=e.get(p),a.get(p)
            if x is None and y and y.startswith('unconnected-'):continue
            if (x and fix(x))!=(y and fix(y)): print('DIFF',r,p,'spec',x,'got',y);bad+=1
        for p in e: pass
print('Q1',{k[1]:nm(v) for k,v in act.items() if k[0]=='Q1'},Q)
print('J2',{k[1]:nm(v) for k,v in act.items() if k[0]=='J2'})
for a,b in(('C31','R31'),('R32','C34'),('C35','L5')):
    s={v for k,v in act.items() if k[0]==a}&{v for k,v in act.items() if k[0]==b}; print(a,b,s,[nets[x] for x in s])
base=collections.defaultdict(set)
for x in nets: base[nm(x)].add(x)
print('SPLIT',[v for v in base.values() if len(v)>1])
for x in('PA_HB','VBAT_ADC'):print(x,sorted(nets[x]))
print('+5V_PA pwrpins',[p for p in nets['+5V_PA'] if p[0][0] in 'UD'])
real=[x for x in nets if not x.startswith('unconnected-')]
print('components',len(comps),'nets',len(nets),'named/real',len(real),'NC',sorted(p for x in nets if x.startswith('unconnected-') for p in nets[x]))
print('pins compared',len(exp),'differences',bad)
print('no footprint',[r for r,c in comps.items() if not (kid(c,'footprint') or [0,''])[1]])
import os
L={'dopal':'/home/ruter/dopał-odpał/dopal-odpal-pcb/lib/dopal.pretty'}
fps=collections.defaultdict(list)
for r,c in comps.items(): fps[kid(c,'footprint')[1]].append(r)
for f,rs in sorted(fps.items()):print(f,' '.join(sorted(rs)))
print('DNP',[r for r,c in comps.items() if any(kid(p,'name')[1]=='dnp' for p in kids(c,'property'))])
