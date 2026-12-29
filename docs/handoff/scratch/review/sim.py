import math
def run(Tc,c20,c21,vdd,Is25=2.5e-8,n=1.05,ileak=0.2e-6,rpd=None,th=33.4e-3,vih=0.9,vil=0.3,r=1.0,stop=3.0,tend=7,lab=''):
    T=Tc+273.15;vt=8.617e-5*T*n
    # schottky Is temp scaling, Eg_eff~0.69eV
    Is=Is25*(T/298.15)**2*math.exp(-0.69/8.617e-5*(1/T-1/298.15))
    R20=1e3;R21=150e3*r;R29=100e3*r;C25=1e-9
    dt=2e-6 if False else 5e-6
    vc=0.0;vr=0.0;t=0;on=None;off=None;lo=9;hi=0;st=False
    def idf(v): 
        x=min(v/vt,60); return Is*(math.exp(x)-1)
    vb=0.0
    while t<tend:
        g=vdd if (t<stop and int(t/th)%2==1) else (0 if t<stop else g_last)
        g_last=g
        # solve node B: (g-vc-vb)/R20 = i_up(vb-vr) - i_dn(-vb)
        lo_,hi_=-1.0,4.0
        for _ in range(34):
            m=(lo_+hi_)/2
            f=(g-vc-m)/R20-idf(m-vr)+idf(-m)
            if f>0: lo_=m
            else: hi_=m
        vb=(lo_+hi_)/2
        i=(g-vc-vb)/R20
        iu=idf(vb-vr)
        # EN node: pulldown 500k only when below VEN hi
        rp=500e3 if not st else 1e12
        en=(vr/R29-ileak)/(1/R29+1/rp)
        en=max(en,0)
        ir=(vr-en)/R29
        vc+=i/c20*dt; vr+=(iu-vr/R21-ir)/c21*dt
        if not st and en>vih: st=True; on=on or t
        if st and en<vil: st=False; off=t if t>stop else off
        if stop-0.5<t<stop: lo=min(lo,en);hi=max(hi,en)
        t+=dt
    print(f'{lab:32s} T={Tc:4d} ss PA_EN {lo:.2f}-{hi:.2f}V on(0.9V) {on and round(on,3)}s off(0.3V) {off and round(off-stop,2)}s')
run(25,1e-6,4.7e-6,3.3,lab='nominal')
run(25,0.65e-6,4.2e-6,3.3,lab='C20 derated 35%')
run(-20,0.55e-6,4.7e-6,3.2,lab='cold, C20 -45%')
run(85,0.6e-6,4e-6,3.2,ileak=1.5e-6,lab='hot, 1.5uA leakage')
run(85,0.6e-6,4e-6,3.2,ileak=4e-6,lab='hot, 4uA leakage')
