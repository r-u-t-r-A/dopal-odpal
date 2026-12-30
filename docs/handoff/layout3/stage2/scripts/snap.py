import math
def fix(pts,fixed,tol=.03):
    """pts polyline, fixed[i] True = exact point. Directions rounded to 45 deg, free vertices recomputed as line crossings. returns pts,ok"""
    n=len(pts)-1;U=[];A=[];ok=True;h=math.sqrt(.5)
    D=[(1,0),(h,h),(0,1),(-h,h)]
    for i in range(n):
        a,b=pts[i],pts[i+1];k=round(math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))/45)%4;U.append(D[k])
        if fixed[i] and fixed[i+1]:
            e=abs((b[0]-a[0])*D[k][1]-(b[1]-a[1])*D[k][0])
            if e>1.2e-3: ok=False
            A.append(a)
        else: A.append(a if fixed[i] else b if fixed[i+1] else ((a[0]+b[0])/2,(a[1]+b[1])/2))
    q=[pts[0]]
    for i in range(1,n):
        if fixed[i]: q.append(pts[i]);continue
        (ux,uy),(vx,vy)=U[i-1],U[i];det=ux*vy-uy*vx
        if abs(det)<1e-9: q.append(pts[i]);continue
        ax,ay=A[i-1];bx,by=A[i];t=((bx-ax)*vy-(by-ay)*vx)/det;p=(ax+t*ux,ay+t*uy)
        if math.hypot(p[0]-pts[i][0],p[1]-pts[i][1])>.12: ok=False
        q.append(p)
    q.append(pts[-1]);return q,ok
