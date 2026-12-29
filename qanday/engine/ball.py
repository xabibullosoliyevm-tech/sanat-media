import numpy as np, itertools, cairocffi as cairo, math
phi=(1+5**.5)/2
def ico_verts():
    v=[]
    for a,b in itertools.product([-1,1],[-phi,phi]):
        v+= [(0,a,b),(a,b,0),(b,0,a)]
    return np.array(v,float)
def trunc_ico():
    V=ico_verts(); n=len(V)
    d=np.linalg.norm(V[:,None]-V[None],axis=2); e=np.min(d[d>0])
    edges=[(i,j) for i in range(n) for j in range(i+1,n) if abs(d[i,j]-e)<1e-6]
    P=[];idx={}
    for i,j in edges:
        for a,b in ((i,j),(j,i)):
            idx[(a,b)]=len(P); P.append(V[a]+(V[b]-V[a])/3)
    P=np.array(P); P/=np.linalg.norm(P,axis=1)[:,None]
    faces=[]
    nb={i:[j for j in range(n) if abs(d[i,j]-e)<1e-6] for i in range(n)}
    for i in range(n):  # pentagons
        ring=[idx[(i,j)] for j in nb[i]]; faces.append(('p',ring))
    tris=set()
    for i in range(n):
        for j in nb[i]:
            for k in nb[i]:
                if j<k and abs(d[j,k]-e)<1e-6: tris.add(tuple(sorted((i,j,k))))
    for a,b,c in tris:
        ring=[idx[(a,b)],idx[(b,a)],idx[(b,c)],idx[(c,b)],idx[(c,a)],idx[(a,c)]]; faces.append(('h',ring))
    out=[]
    for t,ring in faces:  # order ring by angle around centroid
        pts=P[ring]; c=pts.mean(0); nrm=c/np.linalg.norm(c)
        u=pts[0]-c; u-=nrm*np.dot(u,nrm); u/=np.linalg.norm(u); w=np.cross(nrm,u)
        ang=[math.atan2(np.dot(p-c,w),np.dot(p-c,u)) for p in pts]
        ring=[r for _,r in sorted(zip(ang,ring))]
        out.append((t,P[ring],nrm))
    return out
FACES=trunc_ico()
assert sum(1 for f in FACES if f[0]=='p')==12 and sum(1 for f in FACES if f[0]=='h')==20
def rot(ax,ay):
    cx,sx,cy,sy=math.cos(ax),math.sin(ax),math.cos(ay),math.sin(ay)
    Rx=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]);Ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])
    return Ry@Rx
L=np.array([-0.5,-0.7,0.9]);L/=np.linalg.norm(L)
def draw_ball(ctx,cx,cy,R,ax,ay,explode=0.0,inflate=1.0,colors=None,stitch=0.0,glow=0.0,show=None,seam=1.0):
    M=rot(ax,ay); polys=[]
    for k,(t,pts,n) in enumerate(FACES):
        if show is not None and k>=show: continue
        off=n*explode
        # curve panel slightly toward sphere surface
        c=pts.mean(0); sub=[]
        m=len(pts)
        for i in range(m):
            a,b=pts[i],pts[(i+1)%m]
            for s in np.linspace(0,1,4,endpoint=False):
                p=a+(b-a)*s; p=p*0.15+ (p/np.linalg.norm(p))*0.85
                sub.append(p)
        sub=np.array(sub)*inflate*0.985+off
        q=sub@M.T; nn=n@M.T
        if nn[2]<-0.05: continue
        z=(q[:,2]).mean()
        polys.append((z,t,q,nn,k))
    polys.sort(key=lambda x:x[0])
    for z,t,q,nn,k in polys:
        lam=max(0,np.dot(nn,L))*0.75+0.3
        base=(0.12,0.12,0.14) if t=='p' else (0.97,0.97,0.97)
        if colors: base=colors(t,k)
        col=[min(1,c*lam) for c in base]
        ctx.move_to(cx+q[0,0]*R, cy-q[0,1]*R)
        for p in q[1:]: ctx.line_to(cx+p[0]*R, cy-p[1]*R)
        ctx.close_path()
        ctx.set_source_rgb(*col); ctx.fill_preserve()
        ctx.set_line_width(R*0.012*seam); ctx.set_source_rgba(0.25,0.25,0.28,0.9); ctx.stroke()
        if stitch>0:
            ctx.set_source_rgba(0.9,0.75,0.2,0.95); ctx.set_line_width(R*0.008)
            n_=len(q); tot=int(n_*stitch)
            for i in range(tot):
                a,b=q[i],q[(i+1)%n_]; mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
                dx,dy=-(b[1]-a[1]),(b[0]-a[0]); l=math.hypot(dx,dy)+1e-9
                ctx.move_to(cx+(mx-dx/l*0.02)*R, cy-(my-dy/l*0.02)*R); ctx.line_to(cx+(mx+dx/l*0.02)*R, cy-(my+dy/l*0.02)*R); ctx.stroke()
    # specular
    g=cairo.RadialGradient(cx-R*0.35,cy-R*0.4,0,cx-R*0.35,cy-R*0.4,R*0.6)
    g.add_color_stop_rgba(0,1,1,1,0.35*inflate); g.add_color_stop_rgba(1,1,1,1,0)
    if explode<0.05:
        ctx.arc(cx,cy,R*inflate,0,2*math.pi); ctx.set_source(g); ctx.fill()
    if glow>0:
        g2=cairo.RadialGradient(cx,cy,R*0.6,cx,cy,R*1.4)
        g2.add_color_stop_rgba(0,1,0.5,0.1,0.0); g2.add_color_stop_rgba(0.5,1,0.45,0.1,0.45*glow); g2.add_color_stop_rgba(1,1,0.3,0,0)
        ctx.arc(cx,cy,R*1.4,0,2*math.pi); ctx.set_source(g2); ctx.fill()
