import sys
from pcbnew import *
b=LoadBoard(sys.argv[1]);n=0
for d in b.GetDrawings():
    if d.GetLayer()==B_Mask:
        o=d.GetPolyShape().Outline(0)
        for i in range(o.PointCount()):
            p=o.CPoint(i)
            if abs(p.y-FromMM(95.1))<10: o.SetPoint(i,VECTOR2I(p.x,FromMM(95.5)));n+=1
        print([(round(ToMM(o.CPoint(i).x),2),round(ToMM(o.CPoint(i).y),2)) for i in range(o.PointCount())])
print('moved',n)
for r,m in(('L40','LQG15HS2N0S02D'),('L41','LQW15AN24NJ00D')): b.FindFootprintByReference(r).SetField('MPN',m)
b.FindFootprintByReference('L40').SetValue('2.0n 900mA')
ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[1])
