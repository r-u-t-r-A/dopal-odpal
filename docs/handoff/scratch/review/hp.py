import math
def go(V,L,R,C=0.7e-6,vz=19.5,rz=0.6,ciss=1.5e-9,Rg=1e5):
    i=0;v=0;vg=0;t=0;dt=1e-9;pk=0;ov=0;t2=None
    while t<600e-6:
        vgs=v-vg; on=vgs>1.8
        # switch: body diode 0.7V if off, 30mR if on
        va=V-R*i
        if on or i>0 or V-v>0.7:
            drop=0.03*i if on else 0.7
            di=(V-R*i-drop-v)/L
        else: di=0
        i+=di*dt
        if not on and i<0:i=0
        iz=max(0,(v-vz)/rz)
        dv=(i-iz)/C; v+=dv*dt
        vg+=dv*dt*0.92-vg/(Rg*ciss)*dt
        if v-vg>15: vg=v-15
        pk=max(pk,v)
        if v>13.5: ov+=dt
        t+=dt
    return pk,ov*1e6,v
for V in(12.6,12.0,8.4):
  for L in(0.3e-6,1e-6):
    for R in(0.05,0.2,0.5):
      print(V,L,R,'peak %.1f V, above 13.5 V for %.1f us, final %.2f'%go(V,L,R))
