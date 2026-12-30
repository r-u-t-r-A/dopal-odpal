# trial.py <placement module> <tail shift from v4>: writes w/tr_<m>.json (pads) and is imported by prob.py through t_<m>.py
import json,pv,importlib
def make(m,dx):
    d=importlib.import_module(m);I=pv.inst(d.P);LY={'F':['F.Cu'],'B':['B.Cu'],'FB':['F.Cu','In1.Cu','In2.Cu','B.Cu']}
    json.dump(dict(pads=[dict(ref=r,n=p['n'],net=p['net'],L=LY[p['L']],x=p['x'],y=p['y'],poly=[[p['q']]],drill=p['drill']) for r,q in I.items() for p in q['pads']]),open(f'w/tr_{m}.json','w'))
    o=json.load(open('w/v4.json'));X=d.X;FT=[];FV=[];FZ=[]
    PW={'/power/VBAT_IN','/power/VBAT_F','/power/VBAT_P','VIN_PROT','/power/L1_SW','/power/L2_SW'}
    SM={'/power/'+k for k in('DVDT','U1_OV','U1_UV','ILM','ITIMER','Q1_G','FB_5V','VAUX')}
    s=lambda p:(p[0]+dx,p[1])
    g=getattr(d,'TS',lambda p:p)
    for t in o['tracks']:
        x=max(t['a'][0],t['b'][0])
        if t['net'] in PW or t['net']=='+5V_PA' and x<-33.5 or t['net'] in('/pa_rf/RF_ANT','/pa_rf/RF_A','/pa_rf/PA_OUT') or t['net'] in SM or t['net']=='/power/EN_5V' and x<-44: FT.append((t['net'],t['L'],t['w'],[g(s(t['a'])),g(s(t['b']))]))
    for v in o['vias']:
        if v['net'] in PW|SM|{'/power/EN_5V'} or v['net']=='+5V_PA' and v['x']<-33.5: FV.append((v['net'],*g(s((v['x'],v['y']))),.5,.3))
    for z in o['zones']:
        if z['rule'] or z['net']=='GND' or z['L']=='In1.Cu': continue
        if z['net'] in PW or z['net']=='+5V_PA':
            pts=[g(s(q)) for q in z['out'][0][0]]
            if z['name']=='5V_IN2': pts=[g(s(q)) for q in [(-39.1,-8.5),(-31.0,-8.5),(-31.0,-3.3),(-32.3,-3.3),(-32.3,1.6),(-33.35,2.5),(-33.35,6.65),(-30.0,6.65),(-30,8.5),(-38.65,8.5),(-38.65,6.3),(-34.0,6.3),(-34.0,1.6),(-34,-6.3),(-39.1,-6.3)]]
            FZ.append((z['name'],z['net'],z['L'],z['pr'],.2,.2,'solid',pts))
    d.extra(FT,FV,FZ)
    return FT,FV,FZ
