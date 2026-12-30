# Silkscreen for the 56 mm board. Board mm. x,y = text anchor; j: L/C/R as read; h,w = letter size; th = line.
# "Left" on the back means left as seen from the back (= larger x).
T=[]
def t(s,side,x,y,h=.85,w=.75,th=.15,rot=0,j='C'): T.append(dict(text=s,side=side,x=x,y=y,h=h,w=w,th=th,rot=rot,just=j))
# ---- back: header. Row 1 XIAO name, row 2 GPIO number. Text is chosen from the nets in apply.py ("@pin").
N1,N2,G1,G2=93.79,106.20,94.98,105.02          # rows: name top/bottom, GPIO top/bottom
DX={ 1:(0,0),2:(0,0),3:(0,.38),4:(-.45,-.08),5:(-.15,.18),6:(0,-.07),7:(.34,.42),   # small sideways shifts (name,GPIO): vias and parts
     8:(.12,.1),9:(-.22,0),10:(-.08,-.16),11:(.12,.05),12:(.5,0),13:(.17,0),14:(0,0)}
for n in range(1,15):
    x=167.62-2.54*(n-1) if n<8 else 152.38+2.54*(n-8);top=n<8
    t(f'@name{n}','B',round(x+DX[n][0],2),N1 if top else N2,w=.68 if n in(11,12,13) else .75)
    if n not in(12,13,14): t(f'@io{n}','B',round(x+DX[n][1],2),G1 if top else G2)
t('D=XIAO','B',170.0,101.9,.8,.58,.13,j='L');t('#=GPIO','B',170.0,103.1,.8,.58,.13,j='L')
# ---- back: legend
for i,s in enumerate(('PA EN=IO26 TOGGLE','VBAT=IO6 x4.917','PA DET=IO2','LED=IO27')): t(s,'B',165.85,98.25+1.12*i,.8,.66,.13,j='L')
t('DOPAL-ODPAL r0.1','B',124.05,101.6,1.1,.635,.17,j='L')
for s,y in zip(('ANT FIRST','DC IN 7-12.6V','2S-3S ONLY','TEMP=IO5','HEATSINK=GND'),(103.56,104.67,105.78,106.89,108.16)): t(s,'B',124.05,y,.8,.68,.13,j='L')
# ---- back: link connector and test points
t('GND','B',146.2,96.95);t('IO3','B',140.3,97.05);t('LINK GND IO4 IO3','B',146.95,108.12,.8,.6,.13,j='L')
t('VREF','B',132.23,94.12,.8,.58,.13);t('5VPA','B',129.78,94.12,.8,.58,.13);t('PA EN','B',127.08,94.12,.8,.58,.13);t('GND','B',123.85,92.2,.8,.62,.13)
t('3V3','B',151.35,102.0,.85,.72)
# ---- front
t('DOPAL-ODPAL','F',125.65,103.58,.8,.62,.14)
t('BOOT','F',142.0,101.45);t('RST','F',144.95,106.5)
t('GND','F',140.2,97.2);t('LINK','F',138.2,91.85)
t('LINK','F',139.1,106.8,.8,.63,.13,j='L');t('GND IO4 IO3','F',139.1,108.1,.8,.75,.13,j='L')
t('VIN','F',119.14,97.48,.8,.66,.13)
t('ANT FIRST','F',115.27,101.0,.85,.72,rot=90)
t('2S-3S','F',114.85,107.15,.8,.57,.13,j='L');t('7-12.6V','F',114.93,108.24,.8,.75,.13,j='L')
# ---- footprint silkscreen changes: (ref, uuid start, action, args, why)
CLEAR_TICKS=[('C54','B'),('C55','B'),('C27','B'),('C38','B')]   # body ticks removed: GPIO numbers stand between these parts
FIX=[
('D2','f8e4dbbe','delete',(),'silk_overlap with the J2 pin mark; body side line only'),
('D2','191f1e80','seg',(163.3,103.62,163.3,104.62),'cathode bar kept, shortened away from the J2 pin mark and a via'),
# pin 1 dots that sat on a via hole, moved beside it: (x, y, outer radius)
('Q1','737b5e31','circle',(115.25,91.65,.15),'dot was on a via'),
('L1','ea857421','circle',(124.39,92.85,.2),'dot was on a via'),
('FL1','05c1cc28','circle',(123.52,100.42,.15),'dot was on a via'),
('U5','1a5c0939','circle',(158.22,95.92,.12),'dot was on a via'),
('J2','08105e0a','circle',(163.3,103.27,.12),'dot was on a via'),
]
