"""The 2006 props: school desk, bags, telephones, the canteen fridge, cars, signs, cats... Same rules as props.py: metres, front towards -Y, origin in the middle of
the underside, colours live in the vertices (sqrt of linear, alpha = ambient shade), UV.x = material kind; faces with a picture use the material atlas2006.
usage: blender -b -P art/props2006.py -- [names to build, for a quick look] [out=<path>]"""
import bpy,math,random,os,sys,json,struct,numpy as np
sys.dont_write_bytecode=True; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/art')
from mathutils import Vector as V3,Matrix,noise
from mathutils.bvhtree import BVHTree
import tex2006 as T
import sdf
ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; OUT=next((a[4:] for a in ARGS if a.startswith('out=')),R+'/assets/models/props2006.glb'); ONLY=[a for a in ARGS if '=' not in a]
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
SKIN,CLOTH,HAIR,LEATHER,METAL=.1,.3,.5,.7,.9; PI=math.pi; TX='atlas2006'
def lin(h): return tuple(((c/255+.055)/1.055)**2.4 if c>10 else c/3294.6 for c in bytes.fromhex(h))
def mixc(a,b,t): t=min(1,max(0,t)); return tuple(x+(y-x)*t for x,y in zip(a,b))
def tr(x=0,y=0,z=0): return Matrix.Translation((x,y,z))
def rt(a,d): return Matrix.Rotation(math.radians(d),4,a)
def nz(p,s=1,o=0): return noise.noise(V3(p)*s+V3((o,o*1.7,0)))
ss=T.ss
def rr(w,h,r,n=3):
    """outline of a rectangle with round corners, counter-clockwise from the right"""
    r=max(1e-5,min(r,w/2-1e-5,h/2-1e-5)); return [(sx*(w/2-r)+r*math.cos(a0+PI/2*k/n),sy*(h/2-r)+r*math.sin(a0+PI/2*k/n)) for sx,sy,a0 in ((1,1,0),(-1,1,PI/2),(-1,-1,PI),(1,-1,3*PI/2)) for k in range(n+1)]
def pl(rect,x0,x1,y0,y1):
    """flat mapping: x0..x1, y0..y1 onto a cell"""
    X,Y,W,H=T.uv(rect); return lambda x,y:(X+W*min(1,max(0,(x-x0)/(x1-x0))),Y+H*min(1,max(0,(y-y0)/(y1-y0))))
class P:
    def __init__(s,name,keep=False,wall=False): s.n=name; s.V=[]; s.C=[]; s.F=[]; s.keep=keep; s.wall=wall; s.flat=set(); s.soft=set()
    def add(s,v,f,col=(1,1,1),kind=LEATHER,mat='v',uv=None,M=None,flat=False,soft=False):
        b=len(s.V); v=[V3(p) for p in v]; w=[M@p for p in v] if M else v; s.V+=w; flip=M and M.to_3x3().determinant()<0
        s.C+=[col(p) for p in v] if callable(col) else col if isinstance(col,list) else [col]*len(v)
        for k,q in enumerate(f):
            u=uv[k] if uv and uv[k] else None; m=(mat[k] if isinstance(mat,list) else mat); q=[b+i for i in q]
            if flip: q=q[::-1]; u=u[::-1] if u else None
            if flat: s.flat.add(len(s.F))
            elif soft and len(q)<5: s.soft.add(len(s.F))
            s.F.append((q,m,u or [(kind,1.)]*len(q)))
        return s
    def box(s,lo,hi,col,bev=0,M=None,tex=None,**k):
        """tex = {'-y':('cell',turns)}: pictures on the big faces, turned by quarter turns"""
        c=[(a+b)/2 for a,b in zip(lo,hi)]; e=[(b-a)/2 for a,b in zip(lo,hi)]; bev=min(bev,min(e)*.95); tex=tex or {}; v=[];ix={}; f=[];uv=[];mt=[]
        for sx in(-1,1):
            for sy in(-1,1):
                for sz in(-1,1):
                    for a in(range(3) if bev else (0,)): sg=(sx,sy,sz); ix[sg,a]=len(v); v.append([c[i]+sg[i]*(e[i]-(bev if i!=a else 0)) for i in range(3)])
        g=(lambda sg,a:ix[sg,a]) if bev else (lambda sg,a:ix[sg,0])
        def fc(q,n,t=None):
            p=[V3(v[i]) for i in q]; nn=(p[1]-p[0]).cross(p[2]-p[0])
            if nn.dot(V3(n))<0: q=q[::-1]
            f.append(q); return q
        for a in range(3):
            for sg in(-1,1):
                o=[i for i in range(3) if i!=a]; q=[]
                for i,j in((-1,-1),(1,-1),(1,1),(-1,1)): t=[0,0,0]; t[a]=sg; t[o[0]]=i; t[o[1]]=j; q.append(g(tuple(t),a))
                n=[0,0,0]; n[a]=sg; q=fc(q,n); key='-+'[sg>0]+'xyz'[a]; t=tex.get(key)
                if t:
                    t=(t,0) if isinstance(t,str) else t; X,Y,W,H=T.uv(t[0]) if len(t)<3 else sub(t[0],*t[2]); rgt={'-y':(1,0,0),'+y':(-1,0,0),'+x':(0,1,0),'-x':(0,-1,0),'+z':(1,0,0),'-z':(1,0,0)}[key]; up=(0,0,1) if a<2 else (0,1,0) if sg>0 else (0,-1,0); uu=[]
                    for i in q:
                        p=[(v[i][m]-c[m])/max(1e-6,(e[m]-(bev if m!=a else 0))) for m in range(3)]; x=sum(b*d for b,d in zip(p,rgt)); y=sum(b*d for b,d in zip(p,up))
                        for _ in range(t[1]%4): x,y=y,-x
                        uu.append((X+W*(x*.5+.5),Y+H*(y*.5+.5)))
                    uv.append(uu); mt.append(TX)
                else: uv.append(None); mt.append('v')
        if bev:
            for a in range(3):
                o=[i for i in range(3) if i!=a]
                for i in(-1,1):
                    for j in(-1,1):
                        t=[0,0,0]; t[o[0]]=i; t[o[1]]=j; A=list(t); B=list(t); A[a]=-1; B[a]=1; fc([g(tuple(A),o[0]),g(tuple(B),o[0]),g(tuple(B),o[1]),g(tuple(A),o[1])],t); uv.append(None); mt.append('v')
            for sg in [(x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1)]: fc([g(sg,0),g(sg,1),g(sg,2)],sg); uv.append(None); mt.append('v')
        k.setdefault('mat',mt); return s.add(v,f,col,uv=uv,M=M,**k)
    def lathe(s,pr,n=16,M=None,a0=0,a1=2*PI,tex=None,**k):
        """pr = [(r,z,colour)]; tex = {ring: cell} puts a picture round that band; a ring with r=0 becomes one point"""
        full=abs(a1-a0-2*PI)<1e-6; m=n if full else n+1; v=[];c=[];f=[];uv=[];mt=[]; row=[]
        for r,z,col in pr:
            if r<=1e-6: row.append([len(v)]*(n+1)); v.append((0,0,z)); c.append(col)
            else: b=len(v); row.append([b+i%m for i in range(n+1)]); v+=[(r*math.cos(a0+(a1-a0)*i/n),r*math.sin(a0+(a1-a0)*i/n),z) for i in range(m)]; c+=[col]*m
        for j in range(len(pr)-1):
            A,B=row[j],row[j+1]; t=tex and tex.get(j)
            for i in range(n):
                q=[A[i],A[i+1],B[i+1],B[i]]; u=None
                if t: X,Y,W,H=T.uv(t); u=[(X+W*i/n,Y),(X+W*(i+1)/n,Y),(X+W*(i+1)/n,Y+H),(X+W*i/n,Y+H)]
                if A[0]==A[1] and len(set(A))==1: q=[A[i],B[i+1],B[i]]; u=u and [u[0],u[2],u[3]]
                elif len(set(B))==1: q=q[:3]; u=u and u[:3]
                if len(set(q))>2: f.append(q); uv.append(u); mt.append(TX if t else k.get('mat','v'))
        k['mat']=mt; return s.add(v,f,c,uv=uv,M=M,**k)
    def tube(s,path,r,n=8,col=(1,1,1),closed=False,prof=None,cap=True,up=None,**k):
        """a round (or prof-shaped) bar along a path; r may be a list"""
        P_=[V3(p) for p in path]; m=len(P_); R_=r if isinstance(r,(list,tuple)) else [r]*m; prof=prof or [(math.cos(2*PI*i/n),math.sin(2*PI*i/n)) for i in range(n)]; n=len(prof)
        tg=[((P_[(i+1)%m]-P_[i-1]) if closed else (P_[min(i+1,m-1)]-P_[max(i-1,0)])).normalized() for i in range(m)]
        u=V3(up) if up else None
        N=(u-tg[0]*u.dot(tg[0])).normalized() if u else tg[0].orthogonal().normalized(); v=[]
        for i in range(m):
            N=(u-tg[i]*u.dot(tg[i])) if u else (N-tg[i]*N.dot(tg[i])); N=N.normalized() if N.length>1e-6 else tg[i].orthogonal().normalized(); B=tg[i].cross(N); sc=1.
            if 0<i<m-1 or closed: d0=(P_[i]-P_[i-1]).normalized(); sc=1/max(.6,d0.dot(tg[i])) if prof and len(prof)!=k.get('_n',-1) else 1
            v+=[P_[i]+(N*a*sc+B*b)*R_[i] for a,b in prof]
        L=m if closed else m-1; f=[[i*n+j,i*n+(j+1)%n,((i+1)%m)*n+(j+1)%n,((i+1)%m)*n+j] for i in range(L) for j in range(n)]
        if cap and not closed: f+=[list(range(n))[::-1],[(m-1)*n+j for j in range(n)]]
        soft=len(prof)>4 and len({round(math.hypot(*q),5) for q in prof})==1
        return s.add(v,f,col if not (isinstance(col,list) and len(col)==m) else [c for c in col for _ in range(n)],soft=soft,**k)
    def sq(s,path,w,col,up=(0,1,0),**k):
        """square steel tube, w wide, with softened corners"""
        h=w/2; q=h*.68; return s.tube(path,1,col=col,prof=[(h,-q),(h,q),(q,h),(-q,h),(-h,q),(-h,-q),(-q,-h),(q,-h)],up=up,kind=k.pop('kind',METAL),**k)
    def ribbon(s,path,w,t,col,side,**k): return s.tube(path,1,col=col,prof=[(w/2,-t/2),(w/2,t/2),(-w/2,t/2),(-w/2,-t/2)],up=side,**k)
    def grid(s,fn,us,vs,closed=False,col=(1,1,1),rect=None,uvf=None,flip=False,**k):
        """surface fn(u,v); rect: the cell it is painted with (u right, v up)"""
        n,m=len(us),len(vs); v=[fn(a,b) for b in vs for a in us]; f=[];uv=[]
        c=[col(a,b) for b in vs for a in us] if callable(col) else col
        for j in range(m-1):
            for i in range(n if closed else n-1):
                i2=(i+1)%n; q=[j*n+i,j*n+i2,(j+1)*n+i2,(j+1)*n+i]; ua,ub=us[i],(us[i2] if i2 else us[0]+1)
                if rect: X,Y,W,H=T.uv(rect); g=uvf or (lambda a,b:(a,b)); u=[(X+W*min(1,max(0,g(a,b)[0])),Y+H*min(1,max(0,g(a,b)[1]))) for a,b in((ua,vs[j]),(ub,vs[j]),(ub,vs[j+1]),(ua,vs[j+1]))]
                else: u=None
                if flip: q=q[::-1]; u=u[::-1] if u else None
                f.append(q); uv.append(u)
        return s.add(v,f,c,uv=uv,mat=k.pop('mat',TX if rect else 'v'),**k)
    def quad(s,a,b,c,d,rect=None,col=(1,1,1),turn=0,**k):
        """corners: lower left, lower right, upper right, upper left"""
        if rect: X,Y,W,H=T.uv(rect) if isinstance(rect,str) else rect; u=[(X,Y),(X+W,Y),(X+W,Y+H),(X,Y+H)]; u=u[turn:]+u[:turn]; return s.add([a,b,c,d],[[0,1,2,3]],col,mat=TX,uv=[u],**k)
        return s.add([a,b,c,d],[[0,1,2,3]],col,**k)
    def slab(s,w,h,r,rings,n=3,M=None,face=None,back=None,shape=None,col=None,**k):
        """a flat thing with round corners, lying in the xy plane; rings=[(inset,z,colour)] upwards; face/back: a flat mapping (x,y)->uv for its ends"""
        v=[];c=[];sh=shape or (lambda i:rr(w-2*i,h-2*i,max(r-i,.0002),n))
        for i,z,cc in rings: o=sh(i); m=len(o); v+=[(x,y,z) for x,y in o]; c+=[cc]*m
        L=len(rings); f=[[j*m+i,j*m+(i+1)%m,(j+1)*m+(i+1)%m,(j+1)*m+i] for j in range(L-1) for i in range(m)]; uv=[None]*len(f); mt=['v']*len(f)
        f.append([(L-1)*m+i for i in range(m)]); uv.append([face(*v[i][:2]) for i in f[-1]] if face else None); mt.append(TX if face else 'v'); f.append([i for i in range(m)][::-1]); uv.append([back(*v[i][:2]) for i in f[-1]] if back else None); mt.append(TX if back else 'v')
        return s.add(v,f,c,uv=uv,M=M,mat=mt if 'mat' not in k else k.pop('mat'),**k)
    def disc(s,r,n=16,rect=None,col=(1,1,1),M=None,r0=0,z=0,**k):
        v=[(r*math.cos(2*PI*i/n),r*math.sin(2*PI*i/n),z) for i in range(n)]; g=pl(rect,-r,r,-r,r) if rect else None
        if r0: v+=[(r0*math.cos(2*PI*i/n),r0*math.sin(2*PI*i/n),z) for i in range(n)]; f=[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]
        else: f=[list(range(n))]
        return s.add(v,f,col,mat=TX if rect else k.pop('mat','v'),uv=[[g(*v[i][:2]) for i in q] for q in f] if rect else None,M=M,**k)
    def ball(s,r,n=10,m=6,col=(1,1,1),M=None,amp=0,seed=0,freq=1.7,**k):
        rx,ry,rz=r if isinstance(r,(tuple,list)) else (r,)*3; v=[(0,0,-rz)]+[(rx*math.cos(2*PI*i/n)*math.sin(PI*j/m),ry*math.sin(2*PI*i/n)*math.sin(PI*j/m),-rz*math.cos(PI*j/m)) for j in range(1,m) for i in range(n)]+[(0,0,rz)]
        if amp: v=[tuple(q*(1+amp*nz((p[0]/rx,p[1]/ry,p[2]/rz),freq,seed*7.3)) for q in p) for p in v]
        e=len(v)-1; f=[[0,1+(i+1)%n,1+i] for i in range(n)]+[[1+j*n+i,1+j*n+(i+1)%n,1+(j+1)*n+(i+1)%n,1+(j+1)*n+i] for j in range(m-2) for i in range(n)]+[[e,1+(m-2)*n+i,1+(m-2)*n+(i+1)%n] for i in range(n)]; return s.add(v,f,col,M=M,soft=not k.get('flat'),**k)
    def chips(s,rnd,n,o,du,dv,size,cols,kind=LEATHER,rough=.5):
        """flaked paint: small torn patches on a flat face (o = corner, du, dv = its sides)"""
        o,du,dv=V3(o),V3(du),V3(dv); N=du.cross(dv).normalized(); a,b=du.normalized(),dv.normalized()
        for _ in range(n):
            p=o+du*rnd.uniform(.08,.92)+dv*rnd.uniform(.1,.9)+N*.0004; z=rnd.uniform(*size); m=rnd.randint(5,7); s.add([p+(a*math.cos(6.283*i/m)*1.5+b*math.sin(6.283*i/m))*z*rnd.uniform(1-rough,1+rough*.4) for i in range(m)],[list(range(m))],cols[rnd.randrange(len(cols))],kind=kind)
        return s
    def hidden(s):
        """throw away the faces nobody can ever see: those from which every line of sight ends in the back of another face"""
        V=s.V; fan=lambda q:[(q[0],q[i],q[i+1]) for i in range(1,len(q)-1)]; tree=BVHTree.FromPolygons(V,[t for q,m,_ in s.F if m not in('glass','lamp') for t in fan(q)]); g=np.random.default_rng(2); D=g.normal(size=(54,3)); D=[V3(d/np.linalg.norm(d)) for d in D]; keep=[]
        for k,(q,m,u) in enumerate(s.F):
            pts=[]; seen=False                                                  # sampled on the very triangles the tree holds: bent quads would hide themselves
            for t in fan(q):
                p=[V[i] for i in t]; n=(p[1]-p[0]).cross(p[2]-p[0])
                if n.length<1e-12: continue
                n.normalize(); c=(p[0]+p[1]+p[2])/3; pts+=[(w,n) for w in [c]+[c.lerp(a,.9) for a in p]+[c.lerp((a+b)/2,.9) for a,b in zip(p,p[1:]+p[:1])]]
            for w,n in pts:
                for d in D:
                    if d.dot(n)<0: d=-d
                    o=w+n*2e-5; free=True
                    for _ in range(10):
                        h=tree.ray_cast(o,d)
                        if h[0] is None: break
                        if h[1].dot(d)>0: free=False; break
                        o=h[0]+d*2e-5
                    if free: seen=True; break
                if seen: break
            if seen or m in('glass','lamp'): keep.append(k)
        s.flat={i for i,k in enumerate(keep) if k in s.flat}; s.soft={i for i,k in enumerate(keep) if k in s.soft}; s.F=[s.F[k] for k in keep]; us=sorted({i for q,_,_ in s.F for i in q}); ix={a:b for b,a in enumerate(us)}; s.V=[s.V[i] for i in us]; s.C=[s.C[i] for i in us]; s.F=[([ix[i] for i in q],m,u) for q,m,u in s.F]
    def done(s):
        s.hidden(); had=set()
        for k,(q,m,u) in enumerate(s.F):                                        # sheets seen from both sides: Blender drops a second face on the same corners, so give it its own
            if frozenset(q) in had: b=len(s.V); s.V+=[s.V[i].copy() for i in q]; s.C+=[s.C[i] for i in q]; s.F[k]=(list(range(b,b+len(q))),m,u)
            had.add(frozenset(q))
        V=np.array([tuple(p) for p in s.V],float)
        if not s.keep: lo,hi=V.min(0),V.max(0); s.sh=np.array([-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,-lo[2]]); V=V+s.sh
        else: s.sh=np.zeros(3)
        me=bpy.data.meshes.new(s.n); me.from_pydata(V.tolist(),[],[q for q,_,_ in s.F]); names=[]
        for _,m,_ in s.F:
            if m not in names: names.append(m)
        for m in names: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        me.polygons.foreach_set('material_index',[names.index(m) for _,m,_ in s.F]); me.polygons.foreach_set('use_smooth',[i not in s.flat for i in range(len(s.F))]); me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.array([q for _,_,u in s.F for q in u],np.float32).ravel()); me.update()
        # soft shade: how much of the half sphere over every point is free
        solid=[q for q,m,_ in s.F if m not in('glass','lamp')]; ext=float(np.linalg.norm(V.max(0)-V.min(0))); far=min(.60,max(.012,ext*.28)); tree=BVHTree.FromPolygons([V3(p) for p in V],solid); g=np.random.default_rng(1); D=g.normal(size=(36,3)); D/=np.linalg.norm(D,axis=1)[:,None]; D=[V3(d) for d in D]; ao=[]
        nm=np.zeros(len(V)*3,np.float32); me.vertices.foreach_get('normal',nm); nm=nm.reshape(-1,3); used=np.zeros(len(V),bool); used[[i for q,_,_ in s.F for i in q]]=True
        [setattr(q,'use_smooth',False) for q in me.polygons if min(float(np.linalg.norm(nm[i])) for i in q.vertices)<.5]      # two-sided sheets
        for i,p in enumerate(V):
            if not used[i]: ao.append(1); continue
            n=V3(nm[i]); o=V3(p)+n*(ext*.0015+.0002); t=w=0
            for d in D:
                c=d.dot(n)
                if c<0: d,c=-d,-c
                w+=c; h=tree.ray_cast(o,d,far); q=h[3] if h[0] is not None else far
                if not s.wall and d.z<-.02: q=min(q,o.z/-d.z)
                t+=c*(max(0,min(q,far))/far)**.6
            ao.append(.30+.70*(t/w)**1.1 if w>0 else .85)
        C=np.array([tuple(c)[:3] for c in s.C],float); a=me.color_attributes.new('Color','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([np.sqrt(np.clip(C,0,1)),np.array(ao)[:,None]],1).astype(np.float32).ravel()); me.color_attributes.active_color=a
        me.set_sharp_from_angle(angle=math.radians(50)); ek={}; [ek.setdefault(k,[]).append(i) for i,q in enumerate(me.polygons) for k in q.edge_keys]; [setattr(e,'use_edge_sharp',False) for e in me.edges if e.use_edge_sharp and all(i in s.soft for i in ek[tuple(sorted(e.vertices))])]; o=bpy.data.objects.new(s.n,me); S.collection.objects.link(o); w=o.modifiers.new('w','WEIGHTED_NORMAL'); w.keep_sharp=True; w.weight=60
        me2=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me2; bpy.data.meshes.remove(me); me2.name=s.n; return o
def sub(rect,x,y,w,h): X,Y,W,H=T.uv(rect); return (X+W*x,Y+H*y,W*w,H*h)
def even(hw,hd,e,n=2000):
    """u (0..1, front in the middle) -> angle, so that u runs evenly along a rounded-box outline"""
    a=np.linspace(-PI,PI,n+1); s,c=np.sin(a),np.cos(a); x=hw*np.sign(s)*np.abs(s)**e; y=-hd*np.sign(c)*np.abs(c)**e; L=np.concatenate([[0],np.cumsum(np.hypot(np.diff(x),np.diff(y)))]); return lambda u:float(np.interp(u,L/L[-1],a))
def arc(c,r,a0,a1,n,pl_='xz'):
    o=[]
    for i in range(n+1): a=math.radians(a0+(a1-a0)*i/n); d=(r*math.cos(a),r*math.sin(a)); o.append((c[0]+(d[0] if pl_[0]=='x' else 0),c[1]+(d[0] if pl_[0]=='y' else d[1] if pl_[1]=='y' else 0),c[2]+(d[1] if pl_[1]=='z' else 0)))
    return o
def spl(pts,n=6):
    """smooth curve through points"""
    p=[V3(q) for q in pts]; p=[p[0]*2-p[1]]+p+[p[-1]*2-p[-2]]; o=[]
    for i in range(1,len(p)-2):
        for k in range(n): t=k/n; o.append(.5*((2*p[i])+(p[i+1]-p[i-1])*t+(2*p[i-1]-5*p[i]+4*p[i+1]-p[i+2])*t*t+(3*p[i]-p[i-1]-3*p[i+1]+p[i+2])*t**3))
    return o+[p[-2]]
NAVY=lin('1f2b4e'); PRIMER=[lin('8b8f96'),lin('6a4028'),lin('a9adb3')]; BLK=(.02,.02,.022); RUB=(.035,.035,.038); CHR=(.60,.61,.63); STEEL=(.34,.35,.37); BRASS=lin('c79a3e'); WHT=(.80,.80,.77); RED=lin('b3202a'); CREAM=lin('f1e6cc'); PAPER=(.80,.79,.74)
MK={}
def prop(f): MK[f.__name__]=f; return f
# ---------------------------------------------------------------- classroom
def frame(c,xs,ys,zt,r,foot=True):
    """two side frames of navy square tube on rubber feet, tied together"""
    for sx in(-1,1):
        x=sx*xs; [c.sq([(x,y,.012),(x,y,zt)],.030,NAVY) for y in ys]; c.sq([(x,ys[0]-.0,.10),(x,ys[1]+.0,.10)],.026,NAVY,up=(0,0,1)); c.sq([(x,ys[0]-.012,zt-.012),(x,ys[1]+.012,zt-.012)],.026,NAVY,up=(0,0,1)); [c.box((x-.019,y-.019,0),(x+.019,y+.019,.022),RUB,.004) for y in ys]
        for y in ys: c.chips(r,3,(x-.012,y-.0152,.03),(.024,0,0),(0,0,.30),(.002,.0055),PRIMER); c.chips(r,3,(x+sx*.0152,y+.010*sx*-1,.03),(0,.020*sx,0),(0,0,.45),(.002,.005),PRIMER)
@prop
def desk():
    """the board side is -Y, the two pupils sit at +Y and read the scribbles the right way up"""
    c=P('desk'); r=random.Random(4); DK=lin('3a2415'); frame(c,.535,(-.19,.19),.735,r); c.box((-.60,-.25,.735),(.60,.25,.760),DK,.0045,tex={'+z':('desk',2)}); c.sq([(-.53,-.19,.30),(.53,-.19,.30)],.026,NAVY,up=(0,0,1)); c.sq([(-.53,-.19,.705),(.53,-.19,.705)],.026,NAVY,up=(0,0,1)); c.sq([(-.53,.19,.10),(.53,.19,.10)],.026,NAVY,up=(0,0,1)); c.chips(r,9,(-.45,.2032-.0,.09),(.9,0,0),(0,0,.02),(.003,.007),PRIMER)
    W2=lin('8d6434'); c.box((-.518,-.175,.585),(.518,.16,.600),W2,.003,tex={'+z':('wood',2),'-z':('wood',0)}); c.box((-.518,-.190,.585),(.518,-.176,.72),W2,.003,tex={'-y':('wood',0),'+y':('wood',0)}); c.box((-.008,-.175,.600),(.008,.13,.735),W2,.002)
    for i in range(13):                                                     # chewing gum
        x,y=r.uniform(-.5,.5),r.choice((r.uniform(.17,.235),r.uniform(-.1,.2))); q=r.uniform(.006,.011); c.ball((q,q*.85,q*.42),7,4,[lin('d98a9c'),lin('b9b4a8'),lin('9fb59a'),lin('c9c3b4')][i%4],tr(x,y,.7345),.35,i)
    c.box((-.33,-.02,.600),(-.20,.11,.606),lin('b8433a'),.001); c.ball((.02,.017,.017),7,5,PAPER,tr(.31,.02,.615),.5,3,2.6,flat=True); return c
@prop
def bench2():
    c=P('bench2'); r=random.Random(5); DK=lin('4a2e18'); frame(c,.50,(-.115,.115),.42,r)
    for sx in(-1,1): c.sq([(sx*.50,.115,.40),(sx*.50,.128,.50),(sx*.50,.165,.80)],.030,NAVY); c.box((sx*.50-.017,.15,.798),(sx*.50+.017,.184,.808),RUB,.003)
    c.box((-.575,-.155,.42),(.575,.135,.445),DK,.005,tex={'+z':('bench',2)}); c.box((-.575,-.012,0),(.575,.012,.14),DK,.005,tr(0,.134,.625)@rt('X',-7),tex={'-y':('bench',0,(0,.0,1,.62)),'+y':('wood',0)}); c.sq([(-.49,.115,.10),(.49,.115,.10)],.026,NAVY,up=(0,0,1)); [c.lathe([(.006,0,CHR),(.005,.003,CHR),(0,.0035,CHR)],8,tr(sx*.50,-.013+.134+.004+dz*.06,.66+dz*.07)@rt('X',83),kind=METAL) for sx in(-1,1) for dz in(0,1)]; return c
def bag(n,cell,seed,H,trim,strap,lean,extra=None):
    c=P(n); u0,u1,v0,v1=T.BAGPOCKET; HW,HD=.165,.095
    ev=even(HW,HD,.62); us=[.0,.06,.12,.17,.22,.27,.305,.335,u0-.008,u0+.012,.42,.46,.5,.54,.58,u1-.012,u1+.008,.665,.695,.73,.78,.83,.88,.94]; vs=[0,.012,.04,v0-.012,v0+.02,.16,.24,.32,.40,v1-.03,v1,v1+.035,.60,.68,.75,.82,.88,.93,.965,.99,1.0]
    def fn(u,v):
        a=ev(u); e=.62; sx=math.copysign(abs(math.sin(a))**e,math.sin(a)); cy=math.copysign(abs(math.cos(a))**e,math.cos(a)); t=max(0,(v-.74)/.26); s_=math.sqrt(max(0,1-t**2.6)); b=ss(0,.05,v)*.10+.90
        w=HW*(.93+.10*math.exp(-((v-.25)/.25)**2))*b*(.30+.70*s_); d=HD*(.80+.42*math.exp(-((v-.22)/.26)**2))*b*(.10+.90*s_); m=ss(u0-.008,u0+.012,u)*(1-ss(u1-.012,u1+.008,u))*ss(v0-.012,v0+.02,v)*(1-ss(v1-.03,v1+.01,v))
        x,y,z=w*sx,-d*cy-m*.042*(1-.35*((u-.5)/.129)**2)*(1.05-.5*ss(.2,.5,v)),v*H; q=nz((x*9,y*9,z*9),1,seed)*.013+nz((x*24,y*24,z*18),1,seed+3)*.005; y-=lean*v*v; x+=.022*math.sin(v*2.4+seed)*v; z-=.030*ss(.5,1,v)*(1+math.sin(u*6.28+seed))*.5; k=1+q/.12*ss(.02,.12,v); return (x*k,(y+lean*v*v)*k-lean*v*v,z)
    c.grid(fn,us,vs,True,rect=cell); n_=len(us); c.F.append(([len(c.V)-n_+i for i in range(n_)],TX,[tuple(np.add(T.uv(cell)[:2],np.multiply(T.uv(cell)[2:],(.5,.99))))]*n_)); c.F.append((list(range(n_))[::-1],'v',[(CLOTH,1.)]*n_))
    top=V3(fn(.0,.93)); c.ribbon(spl([top+V3((-.035,.0,-.012)),top+V3((-.032,.012,.022)),top+V3((0,.012,.036)),top+V3((.032,.012,.022)),top+V3((.035,0,-.012))],4),.022,.005,trim,(0,1,0),kind=CLOTH)
    # two padded shoulder straps, one of them fallen to the side
    for sd in(-1,1):
        p0=V3(fn(.0,.88))+V3((sd*.055,.004,0)); p3=V3(fn(0,.10))+V3((sd*.105,.0,0))
        path=spl([p0,p0+V3((sd*.012,.035,-.01)),p0+V3((sd*.035,.070,-.12)),p3+V3((sd*.03,.075,.09)),p3+V3((sd*.02,.05,.015)),p3],4) if sd<0 else spl([p0,p0+V3((.030,.030,-.015)),p0+V3((.095,.045,-.12)),V3((.212,.050,.15)),V3((.236,.046,.055)),V3((.246,.044,.018)),V3((.226,.044,.0085)),V3((.170,.046,.0085)),V3((.12,.05,.012))],4)
        m=len(path); c.tube(path,1,col=[strap if i<m*.62 else trim for i in range(m)],prof=[(.030,-.004),(.030,.004),(.022,.008),(-.022,.008),(-.030,.004),(-.030,-.004)],up=(1,.15,0) if sd<0 else (.25,1,.1),kind=CLOTH); q=path[int(m*.62)]; c.box((-.020,-.005,-.012),(.020,.005,.012),BLK,.002,tr(*q))
    for (u,v) in((.5,.905),(u0+.03,v1-.035)): q=V3(fn(u,v)); c.box((-.004,-.0025,-.030),(.004,.0,.002),CHR,.001,tr(q.x,q.y-.006,q.z)@rt('X',12),kind=METAL); c.box((-.0025,-.003,-.062),(.0025,.0,-.030),trim,.001,tr(q.x,q.y-.011,q.z)@rt('X',9),kind=CLOTH)
    extra and extra(c,fn); return c
@prop
def bag_a():
    def ex(c,fn): q=V3(fn(.76,.30)); c.lathe([(.030,0,(.10,.30,.52)),(.033,.02,(.10,.30,.52)),(.033,.12,(.12,.34,.58)),(.028,.135,(.12,.34,.58)),(.014,.15,WHT),(.014,.172,WHT),(0,.174,WHT)],10,tr(q.x+.012,q.y,.05)@rt('Y',6)); c.lathe([(.040,0,NAVY),(.043,.075,NAVY),(.041,.076,NAVY)],10,tr(q.x+.012,q.y,.035)@rt('Y',6),kind=CLOTH)
    return bag('bag_a','bag_a',1,.44,lin('20263c'),lin('2c3856'),.035,ex)
@prop
def bag_b():
    def ex(c,fn):
        for (u,v),k in(((.40,.68),'taso2'),((.61,.655),'taso1')): q=V3(fn(u,v)); M=tr(q.x,q.y-.004,q.z)@rt('X',90-4)@rt('Z',12); c.lathe([(.0165,-.004,CHR),(.0175,.001,CHR),(.0158,.0035,CHR)],14,M,kind=METAL); c.disc(.0158,14,k,M=M,z=.0036)
        q=V3(fn(.5,.905)); c.tube([(q.x+.0025*math.cos(t*1.2),q.y-.012+.003*math.sin(t*1.2),q.z-.03-t*.0042) for t in range(12)],.0016,4,CHR,kind=METAL); c.ball((.013,.012,.014),8,6,(.72,.70,.62),tr(q.x,q.y-.013,q.z-.095)); [c.ball((.0032,.002,.004),6,4,BLK,tr(q.x+s*.005,q.y-.0245,q.z-.094)) for s in(-1,1)]; c.box((-.006,-.009,-.012),(.006,.006,0),(.72,.70,.62),.002,tr(q.x,q.y-.013,q.z-.104))
    return bag('bag_b','bag_b',6,.47,lin('17171a'),lin('1c1c1f'),.05,ex)
@prop
def bag_c(): return bag('bag_c','bag_c',9,.41,lin('242024'),lin('7c1418'),.02)
def coat(n,k,cell,slv,L,flare,lining,extra):
    c=P(n,wall=True); us=[i/32 for i in range(32)]; ev=even(.20,.08,.8); vs=[0,.04,.13,.24,.36,.48,.59,.68,.75,.81,.86,.905,.95,1.0]; prf=[(0,.205+flare,.088),(.3,.192+flare*.5,.084),(.6,.176,.082),(.72,.164,.078),(.80,.140,.070),(.86,.108,.062),(.91,.080,.058),(1,.070,.054)]
    def at(v): 
        for (a,b,d),(e,f,g) in zip(prf,prf[1:]):
            if v<=e: t=(v-a)/(e-a); return b+(f-b)*t,d+(g-d)*t
        return prf[-1][1:]
    def fn(u,v):
        w,d=at(v); a=ev(u); s_=math.copysign(abs(math.sin(a))**.8,math.sin(a)); q=math.copysign(abs(math.cos(a))**.8,math.cos(a)); g=1+.13*T.fold(k,u,v)*(1.1-.7*ss(.80,1,v)); x=w*s_*g; y=-d*q*g; z=v*L+(.012*math.sin(a*2+1)+.010*T.fold(k,u,0))*(1-v)**2; y=min(y,.062+.012*(1-v)); return (x,y,z)
    c.grid(fn,us,vs,True,rect=cell); m=len(us)
    top=[fn(u,1.0) for u in us]; bot=[fn(u,0) for u in us]; c.grid(lambda u,v:tuple(V3(fn(u,1.0-.16*v))*1 if v else V3(fn(u,1.0)))if v==0 else (fn(u,1-.13*v)[0]*.62,fn(u,1-.13*v)[1]*.62,L*(1-.13*v)),us,[0,.4,1],True,col=lambda u,v:lining,flip=False,kind=CLOTH); c.add([(p[0]*.6,p[1]*.6,L*.87) for p in top],[list(range(m))],tuple(q*.4 for q in lining),kind=CLOTH); c.add([(p[0]*.985,p[1]*.985,p[2]+.012) for p in bot],[list(range(m))[::-1]],tuple(q*.5 for q in lining),kind=CLOTH)
    for sd in(-1,1):
        N=10; ax=[(.070,.006,L*.865),(.130,.002,L*.795),(.182,-.004,L*.690),(.212,-.012,L*.555),(.224+flare,-.022,L*.39),(.216+flare,-.038,L*.20)]; pa=spl(ax,2)+[V3((.214+flare,-.040,L*.165))]; mm=len(pa); us2=[i/N for i in range(N)]; vs2=[i/(mm-1) for i in range(mm)]
        def sf(u,v,sd=sd,pa=pa):
            i=min(mm-1,round(v*(mm-1))); p=pa[i]; t=(pa[min(mm-1,i+1)]-pa[max(0,i-1)]).normalized(); X=V3((0,1,0)); X=(X-t*X.dot(t)).normalized(); Y=t.cross(X); a=2*PI*u; r_=(.040+.024*ss(0,.32,v)-.016*v)*(1+.09*math.sin(a*2+v*17+sd)*ss(.15,.4,v)+.06*math.sin(v*27+a+sd*2)*ss(.1,.3,v)); q=p+X*math.cos(a)*r_*.92+Y*math.sin(a)*r_; return (sd*q.x,min(.075,q.y),q.z)
        c.grid(sf,us2,vs2,True,rect=slv,uvf=lambda a,b:(a,1-b),flip=sd>0); e=[sf(u,1.0) for u in us2]; cen=V3((0,0,0)); [cen.__iadd__(V3(p)/N) for p in e]; c.add([V3(p)*.86+cen*.14+V3((0,0,.012)) for p in e],[list(range(N)) if sd<0 else list(range(N))[::-1]],tuple(q*.35 for q in lining),kind=CLOTH)
    c.tube(spl([(-.016,.050,L*.985),(-.012,.050,L*1.03),(0,.050,L*1.045),(.012,.050,L*1.03),(.016,.050,L*.985)],3),.0018,4,BLK,kind=CLOTH); extra(c,fn,L); return c
@prop
def coat_a():
    def ex(c,fn,L):                                                         # hood sunk down behind, two cords
        NV=lin('26304c')
        def h(u,v): a=2*PI*u; r_=math.sin(PI*(.06+.88*v))**.7; g=1+.07*math.sin(a*3+v*9)+.05*math.sin(a*7+2); return (.122*r_*math.cos(a)*g,-.012+.066*r_*math.sin(a)*g,L*.900+.105*(v-.5)*1.7+.036*math.sin(a)*(.4+v)+.012*math.cos(a*2))
        c.grid(lambda u,v:h(u,v*.86),[i/18 for i in range(18)],[i/6 for i in range(7)],True,col=lambda u,v:mixc(NV,lin('5a6680'),.25*max(0,math.sin(v*17+u*25))),kind=CLOTH); e=[h(i/18,.86) for i in range(18)]; c.grid(lambda u,v:tuple(V3(h(u,.86))*(1-.35*v)+V3((0,-.004,L*.90))*(.35*v)),[i/18 for i in range(18)],[0,1],True,col=lin('b9a88c'),kind=CLOTH); c.add([tuple(V3(p)*.65+V3((0,-.004,L*.90))*.35) for p in e],[list(range(18))],lin('5a4e3e'),kind=CLOTH)
        for sd in(-1,1): c.tube(spl([(sd*.032,-.078,L*.86),(sd*.038,-.090,L*.82),(sd*.034,-.094,L*.76),(sd*.040,-.092,L*.71)],3),.0022,4,WHT,kind=CLOTH); c.lathe([(.0045,0,CHR),(.0045,.016,CHR),(0,.017,CHR)],6,tr(sd*.040,-.092,L*.695),kind=METAL)
    return coat('coat_a','a','coat_a','slv_a',.80,.01,lin('6a5a48'),ex)
@prop
def coat_b():
    def ex(c,fn,L):                                                         # toggles, a turned-down collar and a striped scarf left round the neck
        cu=[i/20 for i in range(20)]; kf=lambda u:.55+.45*ss(.0,.10,abs(u-.5)); c.grid(lambda u,t:(lambda p,k:(p[0]*k[0],min(.066,p[1]*k[1]),L*(1.004-k[2])))(fn(u,1.0),((.96,.96,.004),(1.10,1.12,-.006),(1.34,1.36,.03),(1.52,1.55,.085*(1.25-.25*kf(u))))[t]),cu,[3,2,1,0],True,rect='coat_b',uvf=lambda a,b:(a,.62+.05*b))
        for v in(.84,.66,.48,.30): q=V3(fn(.5,v)); c.tube([(q.x-.018,q.y-.006,q.z+.002),(q.x-.009,q.y-.009,q.z),(q.x+.009,q.y-.009,q.z),(q.x+.018,q.y-.006,q.z-.002)],[.003,.0052,.0052,.003],6,lin('d8b98a'))
        A,B=lin('6e1420'),lin('d9c9a0'); 
        for sd,LL in((-1,.40),(1,.29)):
            pa=spl([(0,.040,L*.985),(sd*.066,.022,L*.975),(sd*.082,-.040,L*.93),(sd*.066,-.088,L*.84),(sd*.070,-.104,L*.84-LL*.45),(sd*.074+.012,-.106,L*.84-LL)],5); m=len(pa); cl=[A if int(i/2.0)%2 else B for i in range(m)]; c.tube(pa,1,col=[q for q in cl for _ in range(8)],prof=[(.032,-.003),(.032,.003),(.012,.010),(-.012,.005),(-.032,.004),(-.032,-.003),(-.01,-.002),(.012,.001)],up=(1,0,0),kind=CLOTH)
            for k in range(6): p=pa[-1]+V3((-.027+k*.0108,0,0)); c.tube([p,p+V3((.002*(-1)**k,0,-.028))],.0024,3,B if k%2 else A,kind=CLOTH,cap=False)
    return coat('coat_b','b','coat_b','slv_b',.86,.02,lin('4a2c22'),ex)
@prop
def hookrow():
    c=P('hookrow',wall=True); W2=lin('6d4424'); c.box((-.60,-.012,0),(.60,.012,.115),W2,.004,tex={'-y':('wood',0)})
    for i in range(6):
        x=-.5+i*.2; bent=i==4; c.slab(.022,.060,.010,[(0,0,STEEL),(.0008,.004,STEEL)],2,tr(x,-.012,.058)@rt('X',90)@(rt('Z',18) if bent else rt('Z',0)),kind=METAL)
        for up in(1,0): c.tube(spl([(x,-.014,.066 if up else .046),(x,-.030,.056 if up else .032),(x,-.052 if up else -.040,.062 if up else .026),(x+(.012 if bent else 0),-.066 if up else -.052,.092 if up else .040)],2),.0045,5,STEEL,kind=METAL); c.ball(.0075,6,4,STEEL,tr(x+(.012 if bent else 0),-.066 if up else -.052,.094 if up else .042),kind=METAL)
        [c.disc(.0034,6,col=CHR,M=tr(x,-.0166,.058+s*.022)@rt('X',90),kind=METAL) for s in(-1,1)]
    c.quad((-.455,-.0124,.006),(-.345,-.0124,.004),(-.345,-.0124,.026),(-.455,-.0124,.028),'vhs'); return c
def crt(c,M):
    """television with a 55 cm tube"""
    G=lin('2e2e31'); W,H=.57,.475; c.box((-W/2,.006,0),(W/2,.035,H),G,.004,M); sw,sh,zc=.222,.167,.272; [c.box(a,b,G,.006,M) for a,b in(((-W/2,-.012,0),(W/2,.010,zc-sh-.012)),((-W/2,-.012,zc+sh+.012),(W/2,.010,H)),((-W/2,-.012,zc-sh-.016),(-sw-.012,.010,zc+sh+.016)),((sw+.012,-.012,zc-sh-.016),(W/2,.010,zc+sh+.016)))]; c.box((-W/2+.006,-.0130,.004),(W/2-.006,-.0115,.080),G,0,M,tex={'-y':'tvpanel'}); 
    fr=[(-1,-1),(1,-1),(1,1),(-1,1)]; ins=[(sw+.014,sh+.014,-.0100),(sw,sh,.004)]; c.add([(sx*a,y,zc+sz*b) for a,b,y in ins for sx,sz in fr],[[i,(i+1)%4,4+(i+1)%4,4+i] for i in range(4)],(.012,.012,.013),M=M)
    us=[-1,-.6,-.2,.2,.6,1]; c.grid(lambda u,v:(u*sw,.004-.016*(1-(u*u*.55+v*v*.45)),zc+v*sh),us,us,rect='tvscreen',uvf=lambda a,b:(a*.5+.5,b*.5+.5),M=M)
    prof=[(W/2-.008,H-.010,.004,.035),(W/2-.025,H-.030,.012,.16),(W/2-.10,H-.13,.045,.30),(W/2-.14,H-.19,.055,.42),(W/2-.15,H-.21,.06,.45)]; v=[];f=[]
    for w,t,b,y in prof: v+=[(sx*(w-q),y,z) for sx,z,q in((-1,b,.0),(1,b,0),(1,t-.02,0),(1,t,.02),(-1,t,.02),(-1,t-.02,0))]
    f=[[j*6+i,(j+1)*6+i,(j+1)*6+(i+1)%6,j*6+(i+1)%6][::-1] for j in range(4) for i in range(6)]+[[24+i for i in range(6)][::-1]]; c.add(v,f,lin('28282b'),M=M)
    for k in range(7): y=.17+k*.018; t=(y-.16)/.14; z=(H-.030)+(-.10)*t; c.box((-.13,-.003,-.001),(.13,.003,.0012),(.004,.004,.004),0,M@tr(0,y,z)@rt('X',-35.5))
@prop
def tvcart():
    c=P('tvcart'); G=lin('8f9498'); r=random.Random(2); X,Y=.33,.24
    for sx in(-1,1):
        for sy in(-1,1): c.sq([(sx*X,sy*Y,.085),(sx*X,sy*Y,1.10)],.026,G); c.lathe([(0,-.012,RUB),(.034,-.012,RUB),(.038,-.007,RUB),(.038,.007,RUB),(.034,.012,RUB),(0,.012,RUB)],12,tr(sx*X+.012,sy*Y,.038)@rt('Z',25*sx*sy)@rt('Y',90)); c.box((sx*X-.018,sy*Y-.02,.045),(sx*X+.018,sy*Y+.02,.088),STEEL,.004,kind=METAL); c.chips(r,5,(sx*X-.010,-Y-.0132,.1),(.020,0,0),(0,0,.9),(.002,.006),[lin('6a4028'),lin('5a3a28')]) if sy<0 else None
    for z,t in((.16,.02),(.70,.02),(1.10,.022)): c.box((-X-.02,-Y-.02,z),(X+.02,Y+.02,z+t),lin('84898d'),.005,kind=METAL)
    c.box((-X-.018,-Y-.018,1.1221),(X+.018,Y+.018,1.124),(.03,.03,.032),0); c.sq([(-X,Y,.42),(X,Y,.42)],.022,G,up=(0,0,1)); [c.tube([(sx*(X+.013),-.20,.93),(sx*(X+.055),-.20,.93),(sx*(X+.055),.20,.93),(sx*(X+.013),.20,.93)],.009,6,STEEL,kind=METAL) for sx in(-1,1)]
    crt(c,tr(0,-.155,1.124)); M=tr(-.06,-.02,.7205); K=lin('3a3a3e'); c.box((-.19,-.16,.008),(.19,.15,.095),K,.004,M,tex={'-y':'vcr'}); [c.box((sx*.15-.015,sy*.12-.015,0),(sx*.15+.015,sy*.12+.015,.009),RUB,0,M) for sx in(-1,1) for sy in(-1,1)]
    c.box((-.094,-.052,0),(.094,.052,.025),(.018,.018,.020),.003,tr(-.10,-.02,.8160)@rt('Z',8),tex={'-y':('vhs',0)}); c.box((-.094,-.052,0),(.094,.052,.025),(.018,.018,.020),.003,tr(-.085,.0,.8412)@rt('Z',-6),tex={'-y':('vhs',0)})
    c.slab(.050,.165,.010,[(.002,0,BLK),(0,.004,BLK),(0,.016,BLK),(.003,.020,BLK)],2,tr(.225,-.10,.7205)@rt('Z',-20),face=pl('remote',-.025,.025,-.0825,.0825)); c.box((-.030,-.095,.0),(.030,.090,.0225),(1,1,1),.004,tr(.225,-.10,.7201)@rt('Z',-20),mat='glass')
    c.tube(spl([(.05,.22,1.30),(.07,.29,1.15),(.02,.28,.95),(-.05,.22,.80),(-.06,.14,.77)],5),.0045,5,BLK); c.tube(spl([(-.10,.14,.75),(-.16,.26,.62),(-.24,.27,.40),(-.10,.22,.23),(.06,.10,.187),(.16,-.04,.187),(.06,-.10,.187),(-.04,-.02,.187),(.04,.06,.193)],5),.0045,5,BLK); c.box((-.13,-.025,0),(.13,.025,.035),WHT,.006,tr(-.10,-.06,.18)@rt('Z',14)); [c.lathe([(.016,.0352,(.4,.4,.38)),(.016,.0356,(.1,.1,.1)),(0,.0356,(.12,.12,.12))],10,tr(-.10,-.06,.18)@rt('Z',14)@tr(-.09+k*.055,0,0)) for k in range(4)]; return c
@prop
def ohp():
    c=P('ohp'); B=lin('b9b5a4'); D=lin('55564f'); c.box((-.175,-.18,.018),(.175,.18,.20),lambda p:mixc(B,lin('8a7f66'),.5-p.z*2.4),.012); c.box((-.180,-.185,.175),(.180,.185,.215),D,.008); [c.box((sx*.14-.015,sy*.145-.015,0),(sx*.14+.015,sy*.145+.015,.02),RUB,.003) for sx in(-1,1) for sy in(-1,1)]
    c.box((-.143,-.148,.2152),(.143,.137,.2162),(1,.96,.86),0,mat='lamp'); c.box((-.115,-.13,0),(.115,.10,.0008),WHT,0,tr(.004,.012,.2170)@rt('Z',4),tex={'+z':'slide'}); [c.box((-.10,-.1815,.05+k*.012),(.02,-.1795,.055+k*.012),(.02,.02,.02),0) for k in range(8)]; c.box((.075,-.186,.09),(.115,-.178,.115),BLK,.002); c.box((.082,-.189,.096),(.096,-.184,.109),RED,.001); c.box((-.176,-.10,.05),(-.1755,.10,.14),(.03,.03,.03),0)
    c.box((.145,.135,.20),(.185,.175,.25),D,.006); c.sq([(.165,.155,.24),(.165,.155,.60)],.020,CHR); c.box((.147,.137,.44),(.183,.173,.50),D,.005); c.lathe([(.018,0,BLK),(.018,.022,BLK),(.014,.026,BLK),(0,.026,BLK)],10,tr(.183,.155,.47)@rt('Y',90)); c.sq([(.165,.155,.565),(.01,.0,.565)],.018,CHR,up=(0,0,1))
    c.box((-.060,-.060,.545),(.060,.060,.595),D,.008,tr(0,0,0)); c.lathe([(.040,-.012,BLK),(.045,0,BLK),(.045,.02,BLK)],14,tr(0,0,.530)); c.disc(.040,14,col=(.25,.34,.38),M=tr(0,0,.519)@rt('X',180),kind=METAL); M=tr(0,.055,.600)@rt('X',42); c.box((-.066,-.115,0),(.066,.005,.008),D,.003,M); c.box((-.060,-.110,-.002),(.060,.0,.0),(.55,.60,.64),0,M,kind=METAL); c.lathe([(.040,-.03,BLK),(.045,-.028,BLK),(.045,-.01,BLK),(.03,-.008,(.2,.28,.33)),(0,-.012,(.3,.4,.46))],14,tr(0,-.090,.572)@rt('X',90)@tr(0,0,.02),kind=METAL)
    c.box((-.03,-.02,0),(.03,.02,.001),PAPER,0,tr(-.10,-.1812,.155)@rt('X',90),tex={'+z':'vhs'}); c.tube(spl([(-.10,.18,.06),(-.12,.24,.02),(-.05,.27,.006),(.06,.25,.006),(.10,.29,.006)],4),.0045,5,BLK); return c
@prop
def globe():
    c=P('globe'); W2=lin('5a3218'); c.lathe([(.0,0,W2),(.088,0,W2),(.092,.006,W2),(.090,.014,W2),(.060,.024,W2),(.030,.034,W2),(.016,.050,W2),(.012,.075,BRASS),(.010,.085,BRASS),(0,.086,BRASS)],20); Z=.262; M=tr(0,0,Z)@rt('Y',23.5); r_=.150; N,K=24,14; X,Y,W,H=T.uv('globe'); us=[i/N for i in range(N+1)]; vs=[i/K for i in range(K+1)]
    c.grid(lambda u,v:(r_*math.sin(PI*v)*math.cos(2*PI*(u-.60)-PI/2),r_*math.sin(PI*v)*math.sin(2*PI*(u-.60)-PI/2),-r_*math.cos(PI*v)),us,[.02]+vs[1:-1]+[.98],rect='globe',M=M); BR=BRASS
    path=[M@V3((-.161*math.cos(a),0,.161*math.sin(a))) for a in [math.radians(-92+i*184/18) for i in range(19)]]; c.ribbon(path,.014,.004,BR,(0,1,0),kind=METAL); [c.lathe([(.008,0,BR),(.008,.012,BR),(.004,.018,BR),(0,.018,BR)],8,M@(tr(0,0,.150) if s>0 else tr(0,0,-.150)@rt('X',180)),kind=METAL) for s in(1,-1)]
    c.tube([(0,0,.080),(-.02,0,.094),(-.052,0,.106)],[.009,.008,.007],8,BR,kind=METAL); return c
def book(c,w,d,t,M,cover,spine,back,top=None,col=PAPER):
    """lies flat, the back (spine) towards -Y; w = height of the book, along x"""
    c.box((-w/2,-d/2,0),(w/2,d/2,.0016),back,.0006,M); c.box((-w/2,-d/2,t-.0016),(w/2,d/2,t),back,.0006,M,tex={'+z':(top,3)} if top else None); c.box((-w/2,-d/2-.0014,.0),(w/2,-d/2+.001,t),back,.0010,M,tex={'-y':(spine,0)})
    c.box((-w/2+.004,-d/2+.001,.0016),(w/2-.004,d/2-.004,t-.0016),PAPER,0,M,tex={'+x':'pages','-x':'pages','+y':'pages'})
@prop
def testbooks():
    c=P('testbooks'); book(c,.275,.200,.030,tr(0,0,0)@rt('Z',3),None,'tb2',lin('1c7a46')); book(c,.275,.200,.036,tr(.008,-.004,.0302)@rt('Z',-6),None,'tb1',lin('bc2422')); book(c,.280,.205,.046,tr(-.004,.004,.0664)@rt('Z',5),None,'tb0',lin('163680'),'tb_cover')
    M=tr(-.004,.004,.0664)@rt('Z',5); [c.box((x,.095,.040-k*.012),(x+.010,.112+k*.002,.0403-k*.012),cl,0,M) for k,(x,cl) in enumerate(((-.10,lin('f0d020')),(-.06,lin('f060a0')),(.02,lin('60c060'))))]; pen(c,tr(.02,-.02,.1165)@rt('Z',38),lin('b01c24')); return c
def pen(c,M,col):
    """a cheap ballpoint lying along x"""
    c.lathe([(0,-.074,(.5,.42,.3)),(.0008,-.074,(.5,.42,.3)),(.0032,-.062,(.75,.72,.62)),(.0036,-.060,(.80,.78,.70)),(.0036,.040,(.80,.78,.70)),(.0042,.040,col),(.0042,.072,col),(.0030,.074,col),(0,.074,col)],6,M@tr(0,0,.0043)@rt('Y',90)); c.box((.036,-.0012,.0082),(.070,.0012,.0096),col,.0004,M)
@prop
def notebook_open():
    c=P('notebook_open'); W,H=.170,.240
    def z(x,y,s): a=abs(x)/W; return (.0125*(1-math.exp(-a*16))*(1-.35*a)+.004*math.exp(-a*16)+(.0035 if s<0 else 0)*(1-math.exp(-a*12)))+ (.007*ss(.72,1,a)*ss(.55,1,(y/H+.5)) if s>0 else 0)
    us=[-1,-.85,-.6,-.35,-.18,-.09,-.035,0,.035,.09,.18,.35,.6,.80,.92,1]; vs=[0,.35,.7,1]
    c.grid(lambda u,v:(u*W,(v-.5)*H,z(u*W,(v-.5)*H,u)),us,vs,rect='notebook',uvf=lambda a,b:(a*.5+.5,b)); PG=(.72,.70,.64); e=len(us)
    for v in(0,1): p=[(u*W,(v-.5)*H,z(u*W,(v-.5)*H,u)) for u in us]; q=[(x,y,.0012) for x,y,_ in p]; c.add(p+q,[[i,i+1,e+i+1,e+i] if v else [i+1,i,e+i,e+i+1] for i in range(e-1)],PG)
    for s in(-1,1): p=[(s*W,(v-.5)*H,z(s*W,(v-.5)*H,s)) for v in vs]; q=[(x,y,.0012) for x,y,_ in p]; c.add(p+q,[[i+1,i,4+i,5+i] if s<0 else [i,i+1,5+i,4+i] for i in range(3)],PG)
    c.box((-W-.004,-H/2-.004,0),(W+.004,H/2+.004,.0014),lin('1f4f9c'),.0004); pen(c,tr(.055,-.052,.0122)@rt('Z',24)@rt('Y',1),lin('1d3f9c')); c.box((-.0165,-.009,0),(.0165,.009,.011),WHT,.003,tr(-.10,.088,.0135)@rt('Z',-28)); c.box((-.0170,-.0095,-.0003),(.006,.0095,.0113),lin('3a68b0'),.001,tr(-.10,.088,.0135)@rt('Z',-28)); return c
@prop
def magpile():
    c=P('magpile'); r=random.Random(7); z=0; CV=['mag2','mag1','mag0','mag2','mag1','mag2','mag0']; A=[14,-9,22,-16,4,-24,7]; O=[(.0,.0),(.018,-.012),(-.022,.012),(.030,.014),(-.026,-.014),(.024,-.02),(0,0)]
    for i,k in enumerate(CV):
        t=r.uniform(.0035,.0060); M=tr(*O[i],z)@rt('Z',A[i]); last=i==len(CV)-1; curl=(lambda x,y,t=t,last=last:t+(.020 if last else .003)*ss(.35,1,x/.105)*ss(-.2,1,y/.14)+.0012*math.sin(y*30)); us=[-.105,-.05,0,.045,.08,.105]; vs=[-.14,-.05,.03,.09,.14]; c.grid(lambda x,y:(x,y,curl(x,y)),us,vs,rect=k,uvf=lambda a,b:(a/.21+.5,b/.28+.5),M=M)
        rim=[(u,vs[0]) for u in us]+[(us[-1],v) for v in vs[1:]]+[(u,vs[-1]) for u in us[-2::-1]]+[(us[0],v) for v in vs[-2:0:-1]]; m=len(rim); c.add([(x,y,curl(x,y)) for x,y in rim]+[(x,y,0) for x,y in rim],[[i_,m+i_,m+(i_+1)%m,(i_+1)%m] for i_ in range(m)],lambda p:(.62,.60,.54) if p.z>0 else (.40,.38,.34),M=M); z+=t+.0004
    return c
@prop
def eraser_sponge():
    c=P('eraser_sponge'); r=random.Random(3); Y1=lin('e0b040'); 
    def f(p): return mixc(mixc(Y1,(.80,.80,.76),max(0,.9-p.z*26)),lin('9a6a20'),.25+.5*nz(p,60))
    M=rt('Z',12); vs=[-.055,-.052,-.03,-.01,.01,.03,.052,.055]
    def ft(p): x,y,z_=p; k=1+.05*nz((x*40,y*40,z_*40)); return V3((x*k,y*k*(1-.10*math.exp(-(x/.02)**2)),z_*(1+.10*nz((x*26,y*26,1)))))
    c.slab(.110,.072,.012,[(.006,0,Y1),(.001,.004,Y1),(0,.012,Y1),(.0,.026,Y1),(.001,.037,Y1),(.006,.041,Y1)],3,M,kind=CLOTH); b=len(c.V); c.V=[M@ft(M.inverted()@p) for p in c.V]; c.C=[f(p) for p in c.V]
    for i in range(70):
        q=r.uniform(.0007,.0022); s_=r.random()
        if s_<.5: p=M@V3((r.uniform(-.046,.046),r.uniform(-.028,.028),.0413)); m=rt('Z',r.uniform(0,90)); p.z=.041*(1+.10*nz((p.x*26,p.y*26,1)))+.0008
        elif s_<.85: p=M@V3((r.uniform(-.042,.042),-.0364,r.uniform(.008,.034))); m=M@rt('X',90)
        else: p=M@V3((.0555,r.uniform(-.022,.022),r.uniform(.008,.034))); m=M@rt('Y',90)
        c.disc(q,5,col=lin('8a5e1c'),M=tr(*p)@m@Matrix.Diagonal((1,r.uniform(.6,1),1,1)),kind=CLOTH)
    for i in range(9): c.ball((r.uniform(.002,.005),.002,.0012),5,3,(.80,.80,.78),tr(r.uniform(-.07,.07),r.uniform(-.05,.05),.0008),.3,i)
    return c
@prop
def trashbin():
    c=P('trashbin'); r=random.Random(5); n=26; G=lin('8b9094'); zs=[0,.012,.05,.058,.066,.12,.17,.22,.228,.236,.29,.318,.326]; rib={.058,.228}
    def rad(a,z): q=.118+z*.125+(.004 if z in rib else 0); q-=.020*math.exp(-((a-4.3)/.30)**2-((z-.19)/.055)**2)+.013*math.exp(-((a-5.5)/.22)**2-((z-.10)/.045)**2)+.010*math.exp(-((a-3.2)/.3)**2-((z-.30)/.03)**2); return q
    us=[i/n for i in range(n)]; cl=lambda u,v:mixc(mixc(G,lin('b9bec2'),.5+.9*nz((math.cos(u*6.28)*3,math.sin(u*6.28)*3,v*14))),lin('6e4a30'),.75*ss(.05,0,v)+.45*max(0,nz((u*22,v*30,2)))); c.grid(lambda u,v:(rad(u*2*PI,v)*math.cos(u*2*PI),rad(u*2*PI,v)*math.sin(u*2*PI),v),us,zs,True,col=cl,kind=METAL); c.grid(lambda u,v:((rad(u*2*PI,.326-v)-.006)*math.cos(u*2*PI),(rad(u*2*PI,.326-v)-.006)*math.sin(u*2*PI),.326-v),us,[0,.036,.09,.106,.156,.206,.300],True,col=lambda u,v:mixc(G,(.05,.05,.05),v*3.2),kind=METAL)
    c.tube([(rad(a,.326)*math.cos(a),rad(a,.326)*math.sin(a),.326) for a in [i*2*PI/n for i in range(n)]],.0042,5,G,True,kind=METAL); c.disc(.115,n,col=(.05,.05,.05),z=.02); [c.tube([(s*.146,-.02,.275),(s*.170,-.02,.262),(s*.170,.02,.262),(s*.146,.02,.275)],.0035,5,STEEL,kind=METAL) for s in(-1,1)]
    for i in range(7): a=i*2.4; q=(.078,.074,.080,.070,.076,.02,.03)[i]; z=.225+.012*(i%3)+(.045 if i>4 else 0); c.ball(r.uniform(.034,.044),7,5,[PAPER,(.82,.82,.80),(.70,.72,.78),lin('e8d98a')][i%4],tr(q*math.cos(a),q*math.sin(a),z)@rt('X',r.uniform(0,180)),.55,i,2.9,flat=True)
    c.box((-.024,-.016,-.05),(.024,.016,.05),lin('d8791e'),.002,tr(.05,-.05,.30)@rt('X',28)@rt('Y',24)); c.tube([(.075,-.075,.335),(.088,-.088,.372),(.105,-.085,.378)],.002,5,WHT); return c
@prop
def sebil():
    c=P('sebil'); MB=lin('c9c7bf'); W,D=.70,.24
    def mb(lo,hi,bev,M=None,**t): c.box(lo,hi,MB,bev,M,tex={k:(('marble',0,q) if q else 'marble') for k,q in t.items()} and {{'f':'-y','b':'+y','l':'-x','r':'+x','t':'+z'}[k]:('marble',0,q) for k,q in t.items()})
    mb((-W,.12,0),(W,D,1.25),.010,f=(0,0,1,1),l=(0,.0,.18,1),r=(.5,0,.18,1),t=(0,.4,1,.1)); mb((-W-.03,.10,1.25),(W+.03,D+.0,1.31),.014,f=(0,.82,1,.08),l=(.1,.1,.2,.1),r=(.1,.1,.2,.1),t=(0,.1,1,.2))
    mb((-W+.03,-.20,0),(W-.03,.12,.52),.008,f=(.02,0,.96,.62),l=(.3,0,.3,.6),r=(.6,0,.3,.6)); mb((-W,-D,.52),(W,-D+.06,.70),.012,f=(0,.40,1,.24),t=(0,.5,1,.06)); mb((-W,-D+.06,.52),(-W+.06,.12,.70),.010,l=(.2,.3,.3,.2),r=(.2,.3,.3,.2),t=(.2,0,.06,.3)); mb((W-.06,-D+.06,.52),(W,.12,.70),.010,l=(.2,.3,.3,.2),r=(.2,.3,.3,.2),t=(.2,0,.06,.3))
    c.quad((-W+.05,-D+.05,.585),(W-.05,-D+.05,.585),(W-.05,.125,.592),(-W+.05,.125,.592),sub('marble',0,.1,1,.35)); c.quad((-W+.06,-D+.0602,.585),(-W+.06,-D+.0602,.69),(W-.06,-D+.0602,.69),(W-.06,-D+.0602,.585),col=lin('9c968a')) 
    for i in range(3):
        x=(i-1)*.44; c.lathe([(.030,0,BRASS),(.030,.004,BRASS),(.024,.008,BRASS)],12,tr(x,.120,.96)@rt('X',90),kind=METAL); c.tube(spl([(x,.12,.96),(x,.07,.96),(x,.040,.955),(x,.030,.925),(x,.030,.900)],3),[.013]*3+[.0135]*4+[.012]*6,8,BRASS,kind=METAL); c.lathe([(.012,0,BRASS),(.014,.012,BRASS),(.008,.018,BRASS),(.008,.036,BRASS),(0,.037,BRASS)],8,tr(x,.066,.970),kind=METAL); c.box((-.034,-.006,0),(.034,.006,.008),BRASS,.003,tr(x,.066,1.004)@rt('Z',(12,-30,70)[i]),kind=METAL); c.lathe([(.034,.0,STEEL),(.030,.003,STEEL),(.0,.001,(.02,.02,.02))],12,tr(x,-.04,.5895),kind=METAL)
        c.add([(x-.02,-.02,.5905),(x+.02,-.02,.5905),(x+.05,.05,.592),(x+.02,.115,.5925),(x-.03,.115,.5925),(x-.045,.04,.592)],[[0,1,2,3,4,5]],lin('8c7a58')) if i==1 else None
    c.box((-.12,.112,1.075),(.12,.121,1.165),lin('24407c'),.003); c.quad((-.11,.1115,1.082),(.11,.1115,1.082),(.11,.1115,1.158),(-.11,.1115,1.158),'musluk'); return c
# ---------------------------------------------------------------- in the pockets
@prop
def phone():
    """lies on its back, the top towards +Y"""
    c=P('phone'); B=lin('2c344a'); w,h=.046,.108; g=pl('phone',-w/2,w/2,-h/2,h/2); sh=lambda i:[(x*(1-.07*math.cos(y/h*PI*1.0)**2*0-.05*math.exp(-((y+.004)/.022)**2)),y) for x,y in rr(w-2*i,h-2*i,.014-i*.5,4)]
    c.slab(w,h,.014,[(.004,0,B),(.0010,.003,B),(0,.008,B),(0,.013,B),(.0016,.0165,B),(.0035,.0178,B)],4,face=g,shape=sh,kind=LEATHER)
    def key(x,y,kw,kh,z,e): c.slab(kw,kh,kh*.45,[(0,.0172,(.35,.36,.38)),(.0003,.0178+e*.6,(.6,.61,.63)),(.0011,.0178+e,(.6,.61,.63))],2,tr(x,y,0),face=lambda a,b:g(a+x,b+y))
    sx=w/124; sy=h/270; [key((28+k%3*34-62)*sx,(135-(164+k//3*25))*sy,29*sx,17*sy,0,.0011) for k in range(12)]; key(0,(135-134)*sy,34*sx,15*sy,0,.0014); [key((x-62)*sx,(135-138)*sy,24*sx,12*sy,0,.0011) for x in(28,96)]
    c.lathe([(.0045,0,BLK),(.0045,.006,BLK),(.0038,.012,BLK),(.0030,.013,BLK),(0,.0132,BLK)],8,tr(.013,h/2-.004,.0085)@rt('X',-90)); c.box((-w/2-.0008,.012,.007),(-w/2+.001,.026,.0115),lin('8a90a0'),.0006); c.ball((.0022,.0008,.0018),5,4,(.02,.02,.02),tr(0,-h/2,.008))
    q=V3((-.018,h/2-.003,.008)); c.tube(spl([q,q+V3((-.004,.008,-.004)),q+V3((-.014,.012,-.0066)),q+V3((-.022,.004,-.0066)),q+V3((-.024,-.010,-.0064))],3),.0006,4,lin('c02030'),kind=CLOTH); c.ball((.005,.005,.004),8,5,lin('1c4fc0'),tr(-.042,h/2-.018,.004)); c.disc(.0030,8,col=WHT,M=tr(-.042,h/2-.018,.0078)); c.disc(.0016,8,col=BLK,M=tr(-.042,h/2-.018,.0081)); return c
@prop
def phone_flip():
    c=P('phone_flip'); w,h=.046,.086; S1=lin('a4acb8'); S2=lin('5c6270'); g=pl('flip',-w/2,w/2,-h/2,h/2); c.slab(w,h,.010,[(.003,0,S2),(.0004,.003,S2),(0,.0095,S2),(.001,.0112,S2)],4); c.slab(w,h,.010,[(.001,.0118,S1),(0,.0132,S1),(0,.0185,S1),(.0018,.0212,S1),(.0036,.0220,S1)],4,face=g)
    c.lathe([(0,-.016,S2),(.0068,-.016,S2),(.0068,.016,S2),(0,.016,S2)],10,tr(0,h/2-.002,.0118)@rt('Y',90)); c.lathe([(.0040,0,S2),(.0040,.012,S2),(.0050,.013,S2),(.0050,.020,S2),(.0030,.022,S2),(0,.022,S2)],8,tr(.016,h/2-.005,.0065)@rt('X',-90)); c.box((-w/2-.0010,-.012,.004),(-w/2+.001,.008,.0082),S1,.0006); c.box((w/2-.001,-.006,.0045),(w/2+.0008,.004,.0078),S1,.0006); return c
def buds(c,a,b,col=BLK):
    """a pair of earphones, lying"""
    for p,ang in((a,30),(b,150)): M=tr(*p)@rt('Z',ang)@rt('X',80); c.lathe([(0,-.004,col),(.0045,-.0035,col),(.0080,.0,col),(.0082,.003,col),(.0070,.0055,(.05,.05,.055)),(0,.0065,(.05,.05,.055))],10,M); c.lathe([(.0028,0,col),(.0022,.014,col),(0,.014,col)],6,M@tr(0,-.004,0)@rt('X',90))
@prop
def mp3():
    c=P('mp3'); S1=lin('b8bfc8'); w,h=.078,.029; c.slab(w,h,.008,[(.002,0,S1),(0,.002,S1),(0,.0105,S1),(.002,.0128,S1)],3,face=pl('mp3',-w/2,w/2,-h/2,h/2),kind=METAL); c.lathe([(.0072,.0124,(.72,.73,.75)),(.0070,.0140,(.75,.76,.78)),(.0062,.0145,(.75,.76,.78))],14,tr(.0185,0,0)); c.add([(.0185+.0062*math.cos(i*PI/7),.0062*math.sin(i*PI/7),.01455) for i in range(14)],[list(range(14))],mat=TX,uv=[[pl('mp3',-w/2,w/2,-h/2,h/2)(.0185+.0062*math.cos(i*PI/7)*1.25,.0008+.0062*math.sin(i*PI/7)*1.25) for i in range(14)]])
    c.box((w/2-.001,-.0085,.003),(w/2+.018,.0085,.0098),(.06,.10,.20),.0015); c.box((-w/2-.003,-.004,.004),(-w/2,.004,.0085),CHR,.001,kind=METAL)
    c.tube(spl([(-.041,.001,.006),(-.058,.010,.002),(-.085,.045,.0016),(-.06,.105,.0016),(.02,.125,.0016),(.09,.10,.0016),(.105,.05,.0016),(.07,.032,.0016),(.02,.045,.0036),(-.03,.036,.0016),(-.052,.015,.002),(-.041,-.001,.006)],4),.0015,4,lin('20304c'),kind=CLOTH)
    c.lathe([(.0024,0,BLK),(.0024,.012,BLK),(.0012,.018,BLK)],6,tr(-.024,h/2,.0065)@rt('X',-90)); A=(-.095,-.045,.0085); B=(-.050,-.068,.0085); J=(-.10,.01,.0014); c.tube(spl([(-.024,h/2+.016,.0065),(-.026,.050,.002),(-.075,.062,.0040),(-.112,.045,.0014),J],4),.0011,4,BLK); [c.tube(spl([J,(J[0]+dx,-.01,.0014),(p[0]+ex,p[1]+ey,.0014),(p[0],p[1],.006)],4),.0009,4,BLK) for p,dx,ex,ey in((A,-.012,-.015,.012),(B,.022,.012,.014))]; buds(c,A,B); return c
@prop
def discman():
    c=P('discman'); S1=lin('8e96a4'); S2=lin('3c4048'); w=.134; g=pl('discman',-w/2,w/2,-w/2,w/2); c.slab(w,w,.045,[(.006,0,S2),(.001,.004,S2),(0,.009,S2),(0,.012,S2)],6); c.slab(w,w,.045,[(.0006,.0126,S1),(0,.0145,S1),(.0,.0190,S1),(.004,.0235,S1),(.012,.0250,S1)],6,face=g,kind=METAL)
    [c.box((-.045+k*.020,-w/2-.0012,.0045),(-.030+k*.020,-w/2+.002,.0100),S1,.001) for k in range(5)]; c.box((w/2-.002,-.01,.005),(w/2+.0008,.004,.0095),lin('d8a030'),.0008)
    M=tr(.135,-.018,.0008)@rt('Z',18); c.disc(.060,32,'cd0',M=M,z=.0012); c.lathe([(.060,0,(.6,.62,.65)),(.060,.0012,(.6,.62,.65))],32,M,kind=METAL)
    BD=(.025,.025,.028); H=tr(-.012,.105,0); rr_=.072; pa=[H@V3((rr_*1.0*math.cos(a),.030+rr_*.95*math.sin(a)*.95,.026)) for a in [math.radians(-8+i*196/14) for i in range(15)]]; c.ribbon(pa,.009,.0016,STEEL,(0,0,1),kind=METAL)
    for s in(-1,1): m=H@tr(s*.064,.012,.026)@rt('Y',90*s)@rt('X',0); c.lathe([(0,.012,BD),(.017,.012,BD),(.021,.008,BD),(.021,.004,BD)],12,m); c.lathe([(.022,.005,(.05,.05,.052)),(.024,.0,(.05,.05,.052)),(.022,-.006,(.05,.05,.052)),(.012,-.009,(.05,.05,.052)),(0,-.008,(.05,.05,.052))],12,m,kind=CLOTH)
    e=H@V3((-.066,-.008,.008)); c.tube(spl([e,e+V3((-.012,-.03,-.006)),(-.095,.05,.0014),(-.10,-.02,.0014),(-.088,-.055,.0014),(-.066,-.052,.0075)],5),.0012,4,BLK); return c
@prop
def camera2006():
    c=P('camera2006'); S1=lin('b4b8be'); w,h,d=.098,.060,.024; M=tr(0,d/2,h/2)@rt('X',90); c.slab(w,h,.009,[(.0025,0,S1),(.0004,.0014,S1),(0,.004,S1),(0,d-.004,S1),(.0004,d-.0014,S1),(.0025,d,S1)],3,M,face=pl('cam_f',-w/2,w/2,-h/2,h/2),back=lambda x,y,g=pl('cam_b',-w/2,w/2,-h/2,h/2):g(-x,y),kind=METAL)
    x0,z0=(84/216-.5)*w,h/2+(65-72)/130*h; L=tr(x0,-d/2,z0)@rt('X',90); DK=(.10,.10,.11); c.lathe([(.0205,-.001,S1),(.0205,.002,S1),(.0195,.003,CHR),(.0175,.003,DK),(.0172,.012,S1),(.0168,.0125,DK),(.0150,.0125,DK),(.0148,.021,S1),(.0142,.022,S1),(.0118,.022,DK),(.0100,.0195,DK),(.0085,.019,(.02,.03,.06)),(.004,.0202,(.05,.07,.16)),(0,.0205,(.10,.14,.26))],22,L,kind=METAL); c.disc(.0022,6,col=(.5,.6,.8),M=L@tr(-.004,.004,.0204),kind=METAL)
    c.lathe([(.0052,0,CHR),(.0055,.001,CHR),(.0055,.0032,CHR),(.004,.004,CHR),(0,.004,CHR)],12,tr(.026,0,h),kind=METAL); c.box((.006,-.003,h-.0005),(.014,.003,h+.0014),CHR,.0006,kind=METAL); c.box((-.030,-.006,h-.0005),(-.010,.006,h+.0006),DK,.0003)
    c.box((w/2-.001,-.003,.040),(w/2+.002,.003,.050),CHR,.0008,kind=METAL); q=V3((w/2+.001,0,.045)); c.tube(spl([q,q+V3((.010,.004,-.008)),q+V3((.022,.004,-.036)),q+V3((.030,-.012,-.0437)),q+V3((.016,-.030,-.0437)),q+V3((.004,-.020,-.0437)),q+V3((.012,-.002,-.034)),q],4),.0011,4,BLK,kind=CLOTH); return c
@prop
def keys():
    c=P('keys'); r=random.Random(2); c.tube(arc((0,0,.0045),.0135,0,345,20,'xy'),.0011,5,CHR,kind=METAL)
    for ang,cl,L,hd in((205,BRASS,.030,'r'),(238,CHR,.034,'s'),(272,lin('b8a070'),.028,'r'),(300,CHR,.022,'k')):
        z={205:.0008,238:.0030,272:.0012,300:.0046}[ang]; M=rt('Z',ang)@tr(.0125,0,z)@rt('Y',4); W2=.0105
        if hd=='k': c.slab(.026,.020,.006,[(.001,0,BLK),(0,.001,BLK),(0,.0035,BLK),(.001,.0045,BLK)],2,M@tr(.014,0,0))
        else: c.slab(.022,.021,W2 if hd=='r' else .004,[(0,0,cl),(0,.0022,cl)],3,M@tr(.011,0,0),kind=METAL)
        pts=[(.020,-.0035)]+[(.022+k*(L-.004)/9,(-.0040 if k%2 else -.0022-(k%3)*.0005)) for k in range(10)]+[(.022+L,0),(.020+L,.0035),(.020,.0035)]; n=len(pts); c.add([(x,y,z_) for z_ in(.0002,.0020) for x,y in pts],[list(range(n))[::-1],list(range(n,2*n))]+[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],cl,kind=METAL,M=M)
    c.tube(spl([(0,.0135,.0045),(.003,.024,.003),(.001,.032,.004)],3),.0009,4,CHR,kind=METAL); B=lin('1238a8'); c.lathe([(0,0,B),(.012,0,B),(.0148,.002,B),(.0140,.0048,B),(.0098,.0062,B),(.0096,.0063,WHT),(.0062,.0068,WHT),(.0060,.0069,lin('58b0e0')),(.0034,.0071,lin('58b0e0')),(.0032,.0072,BLK),(0,.0074,BLK)],18,tr(.001,.046,0)); return c
@prop
def watch():
    c=P('watch'); K=(.03,.03,.034); w=.036; Z=.052; pa=[(0,.030*math.sin(a)*(1.0),.026-.0245*math.cos(a)) for a in [math.radians(28-0+i*304/20) for i in range(21)]]; pa=[(0,-.029*math.sin(a),.0265+.0245*math.cos(a)) for a in [math.radians(36+i*288/22) for i in range(23)]]; m=len(pa); c.tube(pa,1,col=K,prof=[(.0095,-.0011),(.0095,.0011),(.008,.0018),(-.008,.0018),(-.0095,.0011),(-.0095,-.0011)],up=(1,0,0))
    c.slab(.036,.040,.007,[(.003,0,K),(0,.002,K),(0,.007,K),(.002,.0095,K),(.0035,.0098,K)],3,tr(0,0,.0445),face=pl('watch',-.0155,.0155,-.0175,.0175)); [c.lathe([(.0018,0,CHR),(.0018,.0022,CHR),(0,.0022,CHR)],6,tr(s*.0175,y,.049)@rt('Y',90*s),kind=METAL) for s in(-1,1) for y in(-.010,.010)]; on=lambda a,o=0:tr(0,-.029*math.sin(math.radians(a)),.0265+.0245*math.cos(math.radians(a)))@Matrix.Rotation(math.atan2(-.0245*math.sin(math.radians(a)),-.029*math.cos(math.radians(a))),4,'X')@tr(0,0,-o); c.tube([(-.0112,-.0045,0),(-.0112,.0045,0),(.0112,.0045,0),(.0112,-.0045,0)],.0011,5,CHR,True,kind=METAL,M=on(222,.0022)); c.box((-.0008,-.004,-.0006),(.0008,.005,.0006),CHR,.0002,on(222,.0030),kind=METAL); c.box((-.0108,-.0025,-.0030),(.0108,.0025,.0026),K,.0008,on(246)); c.box((-.0088,-.0045,-.0008),(.0088,.0045,.0008),K,.0003,on(234,.0020)); return c
@prop
def glasses():
    """origin in the middle of the bridge, lenses in the xz plane, the arms run back to +Y"""
    c=P('glasses',keep=True,wall=True); K=(.016,.016,.018); lw,lh=.052,.031; cx=.0355
    for s in(-1,1):
        M=tr(s*cx,0,-.004)@rt('Z',-s*5); o=rr(lw+.004,lh+.004,.008,3); o=[(x,(y+(.0015 if y>0 else 0)*(1+x*s/.03))) for x,y in o]; c.tube([(x,0,y) for x,y in o],1,col=K,closed=True,prof=[(.0022,-.0018),(.0024,.0010),(.0010,.0022),(-.0018,.0022),(-.0024,.0004),(-.0020,-.0018)],up=(0,1,0),M=M)
        i_=rr(lw+.001,lh+.001,.0065,3); c.add([(x,-.0002,y) for x,y in i_],[list(range(len(i_)))],mat='glass',M=M)
        hx=s*.0665; c.box((-.0045,-.0030,-.0042),(.0045,.0042,.0042),K,.0012,tr(hx,.0025,.0085)); pa=spl([(hx,.003,.0085),(hx+s*.0012,.040,.0085),(hx+s*.001,.085,.0072),(hx-s*.003,.112,.0010),(hx-s*.006,.140,-.0200)],4); m=len(pa); c.tube(pa,1,col=K,prof=[(.0044,-.0014),(.0044,.0010),(0,.0016),(-.0044,.0010),(-.0044,-.0014)],up=(0,0,1)); c.box((-.0003,-.0009,-.0009),(.0003,.0009,.0009),CHR,0,tr(hx+s*.0045,.0006,.0085),kind=METAL)
        c.ball((.0016,.0036,.0062),6,5,(.05,.05,.055),tr(s*.0088,.0042,-.0085)@rt('Y',s*14))
    c.tube(spl([(-.0086,.0004,.0005),(-.0050,-.0004,.0030),(0,-.0008,.0040),(.0050,-.0004,.0030),(.0086,.0004,.0005)],3),1,col=K,prof=[(.0024,-.0016),(.0024,.0010),(0,.0018),(-.0024,.0010),(-.0024,-.0016)],up=(0,0,1)); return c
@prop
def taso():
    c=P('taso'); r=random.Random(6); TS=['taso0','taso1','taso2','taso3']; L=[(0,0,0,0,0),(.026,.012,0,0,1),(-.016,.026,0,0,2),(-.024,-.014,0,0,3),(.012,-.026,0,0,0),(.004,.006,1.9,3,3),(-.010,-.004,2.8,7,1),(.006,-.008,5.0,-7,2),(.030,-.018,2.2,9,1),(-.002,.004,6.6,5,0)]
    for x,y,z,t,k in L: M=tr(x*.95,y*.95,z*.001+(.0021*math.sin(math.radians(abs(t)))*9))@rt('Z',r.uniform(0,360))@rt('X',t); E=(.75,.74,.70); c.lathe([(.0195,0,E),(.0200,.0008,E),(.0195,.0016,E)],20,M); c.disc(.0195,20,TS[k],M=M,z=.0016); 
    return c
@prop
def kontor():
    c=P('kontor'); w,h=.0856,.054
    for k,M in(('kontor2',tr(-.012,.010,0)@rt('Z',14)),('kontor',tr(.012,-.008,.0009)@rt('Z',-9)@rt('Y',-1.2))): c.slab(w,h,.0032,[(0,0,WHT),(0,.0008,WHT)],3,M,face=pl(k,-w/2,w/2,-h/2,h/2))
    CN=lin('d0b060'); c.lathe([(0,0,CHR),(.0118,0,CHR),(.0120,.0009,CHR),(.0116,.0018,CHR),(.0085,.0016,CHR),(.0083,.0017,CN),(0,.0017,CN)],20,tr(-.030,.018,.0009),kind=METAL); r=random.Random(1); [c.add([(-.0012,-.0004,.0002),(.0012,-.0003,.0002),(.0010,.0004,.0003),(-.0008,.0003,.0003)],[[0,1,2,3]],(.36,.36,.38),M=tr(r.uniform(-.05,.0),r.uniform(-.035,-.02),.0002)@rt('Z',r.uniform(0,180))) for _ in range(12)]; return c
@prop
def tea():
    c=P('tea'); W2=(.82,.82,.80); RD2=lin('b8242c'); c.lathe([(0,0,W2),(.026,0,W2),(.030,.003,W2),(.050,.0095,W2),(.0525,.0125,RD2),(.0535,.0140,RD2),(.0525,.0142,RD2),(.0500,.0115,W2),(.034,.0050,W2),(.021,.0042,RD2),(.019,.0042,RD2),(.017,.0042,W2),(0,.0042,W2)],22); G=(.8,.9,.92); z0=.0046; pr=[(.0185,.0),(.0190,.004),(.0185,.016),(.0160,.032),(.0165,.046),(.0205,.062),(.0245,.078),(.0265,.084)]
    c.lathe([(0,z0,G)]+[(r_,z0+z,G) for r_,z in pr]+[(.0252,z0+.084,G)],18,mat='glass'); T1,T2=lin('6a1404'),lin('b83c0c'); tp=[(r_-.0016,z0+z+.0022,mixc(T1,T2,z/.06)) for r_,z in pr[:6]]+[(.0212,z0+.070,lin('e07020'))]; c.lathe([(0,z0+.002,T1)]+tp+[(.0195,z0+.0702,lin('c84c10')),(0,z0+.0702,lin('b03c0a'))],18,kind=METAL); c.lathe([(.0266,z0+.0835,(.9,.92,.92)),(.0268,z0+.0845,(.9,.92,.92)),(.0252,z0+.0845,(.9,.92,.92)),(.0254,z0+.0832,(.9,.92,.92))],18,kind=METAL)
    for x,y,a,zz in((.036,-.012,20,.0062),(.030,.016,-24,.0060)): c.box((-.0068,-.0050,0),(.0068,.0050,.0090),(.86,.86,.85),.0012,tr(x,y,zz)@rt('Z',a)@rt('Y',-9),kind=CLOTH)
    SP=CHR; M=tr(-.020,-.034,.0125)@rt('Z',-22)@rt('Y',3); c.tube([(-.030,0,0),(-.010,0,.0015),(.020,0,.0022),(.052,0,.0034),(.068,0,.0042)],[.0016,.0014,.0013,.0017,.0026],5,SP,kind=METAL,M=M); c.ball((.0115,.0065,.0022),10,5,SP,M@tr(-.038,0,-.0008),kind=METAL); return c
@prop
def simit():
    c=P('simit'); r=random.Random(5); A,B=lin('a8581a'),lin('7a3a0e'); N,m=42,8; R0=.060
    def ctr(t,ph): a=2*PI*t; q=a*7.0+ph; rr_=.0074; return V3(((R0+rr_*math.cos(q))*math.cos(a),(R0+rr_*math.cos(q))*math.sin(a),.0150+rr_*.75*math.sin(q)))
    for ph in(0,PI):
        pa=[ctr(i/N,ph) for i in range(N)]; c.tube(pa,.0108,m,lambda p:mixc(A,B,.5+.8*nz(p,60)-(p.z-.014)*20*0) if p.z>.008 else mixc(A,lin('d8a050'),.6),True,kind=CLOTH)
    for i in range(250):
        t=r.random(); ph=r.choice((0,PI)); p=ctr(t,ph); a=2*PI*t; d=V3((r.gauss(0,1),r.gauss(0,1),abs(r.gauss(0,1))+.35)).normalized(); q=p+d*.0109
        if q.z<.012: continue
        n=d; u=n.orthogonal().normalized(); w=n.cross(u); b=r.uniform(0,6.28); u,w=u*math.cos(b)+w*math.sin(b),w*math.cos(b)-u*math.sin(b); c.add([q-u*.0021,q-w*.0012+n*.0004,q+u*.0017,q+w*.0012+n*.0004],[[0,1,2,3]],mixc(lin('ecd6a2'),lin('c89c58'),r.random()*.7),kind=CLOTH)
    return c
def cdisc(c,M,rect,n=32): c.lathe([(.0600,0,(.62,.64,.67)),(.0600,.0012,(.62,.64,.67))],n,M,kind=METAL); c.disc(.0600,n,rect,M=M,z=.0012,r0=.0072)
@prop
def cdpile():
    c=P('cdpile'); GL=(1,1,1); 
    for i,(x,y,a,k) in enumerate(((-.028,.020,10,'cd1'),(.016,.026,-30,'cd2'),(-.012,-.016,24,'cd2'),(.020,-.010,-12,'cd0'))): cdisc(c,tr(x,y,.0128+i*.0018)@rt('Z',a)@rt('X',.6),k)
    M=tr(.012,.006,0)@rt('Z',7); c.box((-.071,-.0625,0),(.071,.0625,.0098),(.05,.05,.055),.0006,M); c.box((-.069,-.0635,.0008),(.069,-.0600,.0090),WHT,.0003,M,tex={'-y':'vhs'}); c.box((-.071,-.0630,.0099),(.071,.0630,.0114),GL,.0,M,mat='glass'); c.box((-.060,-.0610,.0098),(.062,.0605,.0103),lin('7a2030'),0,M,tex={'+z':('mag1',0,(0,.16,1,.76))}); c.box((-.0625,-.0625,0),(.0625,.0625,.0016),(.78,.77,.74),.0003,tr(.115,-.035,0)@rt('Z',-19)); cdisc(c,tr(.128,-.050,.0018)@rt('Z',-15),'cd1'); return c
# ---------------------------------------------------------------- canteen and corridor
def bottle(c,x,y,z,h,r_,col,cap,lab,kind=METAL):
    a0,a1=PI*1.02,PI*1.98; c.lathe([(r_*.95,0,col),(r_,h*.22,col),(r_,h*.54,col),(r_*.93,h*.64,col),(r_*.42,h*.84,col),(r_*.42,h*.915,cap),(r_*.44,h*.99,cap),(0,h,cap)],5,tr(x,y,z),a0,a1,tex={1:lab},kind=kind)
def can(c,x,y,z,col,lab): r_=.031; c.lathe([(r_*.85,0,CHR),(r_,.008,col),(r_,.105,col),(r_*.86,.114,CHR),(0,.112,CHR)],5,tr(x,y,z),PI*1.02,PI*1.98,tex={1:lab},kind=METAL)
@prop
def fridge():
    c=P('fridge'); W,D,H=.31,.30,1.92; RD2=lin('a81622'); WH=lin('d8d8d2'); c.box((-W,-D+.05,.06),(W,D,H),RD2,.012); c.box((-W+.02,-D+.08,0),(W-.02,D-.02,.07),BLK,0); c.box((-W,-D,.10),(W,-D+.05,.20),RD2,.006); c.box((-W,-D-.004,1.68),(W,-D+.05,H),RD2,.010,tex={'-y':'fridge'}); [c.box((-.22+k*.05,-D-.0015,.125),(-.19+k*.05,-D,.175),BLK,0) for k in range(9)]
    iw=W-.045; z0,z1=.22,1.66; yb=-D+.0505; y0=-D+.003                          # the hollow is painted on a shallow recess in front of the body
    c.V=c.V; c.box((-W,-D,.20),(-iw,yb,1.68),WH,.004); c.box((iw,-D,.20),(W,yb,1.68),WH,.004); c.box((-iw,-D,.20),(iw,yb,.225),WH,.004); c.box((-iw,-D,1.655),(iw,yb,1.68),WH,.004)
    c.quad((-iw,yb-.001,z0),(iw,yb-.001,z0),(iw,yb-.001,z1),(-iw,yb-.001,z1),col=[(.16,.19,.20),(.16,.19,.20),(.50,.56,.58),(.50,.56,.58)])
    c.lathe([(.008,0,(1,1,1)),(.008,1.36,(1,1,1))],6,tr(-iw+.014,-D+.040,.26),mat='lamp'); c.lathe([(.008,0,(1,1,1)),(.008,.44,(1,1,1))],6,tr(-.22,-D+.040,1.640)@rt('Y',90),mat='lamp')
    CL=[(lin('5a1008'),RED,'lab0'),(lin('e07818'),lin('2a8038'),'lab1'),(lin('9ac040'),lin('e0c020'),'lab2'),(lin('90b8d0'),lin('2060b0'),'lab3'),(lin('e8e8e4'),lin('2050a0'),'lab4'),(lin('4a0820'),lin('b02040'),'lab5')]; SH=[(3,'b',.215),(0,'b',.225),(1,'b',.225),(2,'c',0),(4,'b',.17)]; r=random.Random(3)
    for k in range(5):
        z=.245+k*.282; c.box((-iw,y0+.004,z-.012),(iw,yb-.002,z),CHR,.0,kind=METAL); c.box((-iw+.002,y0+.001,z-.022),(iw-.002,y0+.005,z+.004),(.75,.75,.72),0); first,t,h=SH[k]
        for i in range(7 if t=='c' else 6):
            if (k,i) in((1,4),(4,5)): continue
            j=(first+(i//2 if k in(1,3) else i//3))%6; x=-iw+.050+i*(2*iw-.085)/(6 if t=='c' else 5)+r.uniform(-.003,.003); q=CL[j]
            can(c,x,-D+.040,z,q[0],q[2]) if t=='c' else bottle(c,x,-D+.042,z,h,.031,q[0],q[1],q[2])
        for i in range(3): c.quad((-.19+i*.17,y0+.0005,z-.021),(-.135+i*.17,y0+.0005,z-.021),(-.135+i*.17,y0+.0005,z+.003),(-.19+i*.17,y0+.0005,z+.003),'vhs')
    c.quad((-iw,-D+.001,z0),(iw,-D+.001,z0),(iw,-D+.001,z1),(-iw,-D+.001,z1),mat='glass'); c.tube([(W-.022,-D,.86),(W-.022,-D-.035,.875),(W-.022,-D-.035,1.165),(W-.022,-D,1.18)],.009,7,STEEL,kind=METAL); c.quad((-iw+.01,-D+.0002,.235),(-iw+.13,-D+.0002,.235),(-iw+.13,-D+.0002,.315),(-iw+.01,-D+.0002,.315),'lab3'); return c
@prop
def toaster():
    c=P('toaster'); IR=(.035,.034,.034); BD=lin('9a9da0'); W=.30; c.box((-W,-.20,.03),(W,.20,.115),BD,.010,kind=METAL); [c.lathe([(.018,0,RUB),(.016,.032,RUB)],8,tr(sx*.26,sy*.16,0)) for sx in(-1,1) for sy in(-1,1)]; c.quad((-.10,-.2006,.045),(.10,-.2006,.045),(.10,-.2006,.104),(-.10,-.2006,.104),'toaster')
    for sx in(-1,1): c.lathe([(.024,0,BLK),(.022,.016,BLK),(.018,.020,BLK),(0,.020,BLK)],12,tr(sx*.20,-.20,.072)@rt('X',90)); c.box((-.002,-.022,.0),(.002,-.004,.022),WHT,0,tr(sx*.20,-.2,.072)@rt('X',90)@rt('Z',35*sx)); c.lathe([(.005,0,(1,.25,.08)),(.005,.003,(1,.35,.10)),(0,.004,(1,.4,.12))],8,tr(sx*.145,-.20,.072)@rt('X',90),mat='lamp')
    BR,CH,DK,HM=lin('b8722c'),lin('f0b030'),lin('5a2c0e'),lin('c86a5a')
    def sand(M,hot):
        for k in range(2):
            m=M@tr(0,(k-.5)*.128,0); c.box((-.075,-.058,0),(.075,.058,.016),BR,.006,m,kind=CLOTH); c.box((-.077,-.060,.0145),(.077,.060,.0195),CH,.002,m); c.box((-.073,-.056,.0185),(.073,.056,.0215),HM,.001,m); c.box((-.075,-.058,.0205),(.075,.058,.036),BR,.006,m,kind=CLOTH); [c.box((-.066+i*.0215,-.052,.0358),(-.057+i*.0215,.052,.0365),DK,0,m,kind=CLOTH) for i in range(7 if hot else 0)]; c.ball((.010,.004,.007),6,4,CH,m@tr(.03,-.060,.013),.3,k)
    def rib(M):
        for k in range(12): a=-.126+k*.0215; c.add([(a,-.165,0),(a+.002,-.165,.0045),(a+.010,-.165,.0045),(a+.012,-.165,0),(a,.155,0),(a+.002,.155,.0045),(a+.010,.155,.0045),(a+.012,.155,0)],[[0,1,5,4][::-1],[1,2,6,5],[2,3,7,6],[0,3,2,1]],IR,kind=METAL,M=M)
    for sx in(-1,1):
        x=sx*.148; c.box((x-.135,-.175,.115),(x+.135,.165,.138),IR,.006,kind=METAL); rib(tr(x,0,.1380)); 
        op=sx>0; sand(tr(x,-.005,.1415),op); H=tr(x,.165,.150 if op else .160)@rt('X',-62 if op else -1.5)@tr(0,-.165,0); z=.0 if op else .022; H=H@tr(0,0,z); c.box((-.135,-.175,0),(.135,.165,.030),IR,.008,H,kind=METAL); op and rib(H@rt('Y',180))
        c.tube([(-.10,-.165,.018),(-.10,-.225,.030),(.10,-.225,.030),(.10,-.165,.018)],.006,6,CHR,kind=METAL,M=H); c.lathe([(0,-.075,BLK),(.012,-.075,BLK),(.0145,-.06,BLK),(.0145,.06,BLK),(.012,.075,BLK),(0,.075,BLK)],10,H@tr(0,-.225,.030)@rt('Y',90)); c.lathe([(0,-.12,STEEL),(.010,-.12,STEEL),(.010,.12,STEEL),(0,.12,STEEL)],8,tr(x,.172,.150)@rt('Y',90),kind=METAL); [c.box((sy*.09-.008,-.02,.03),(sy*.09+.008,.02,.045),STEEL,.003,H,kind=METAL) for sy in(-1,1)]
    r=random.Random(3); [c.ball((r.uniform(.002,.004),.003,.0018),5,3,BR if i%3 else DK,tr(r.uniform(-.27,.27),-.187,.116),.4,i,kind=CLOTH) for i in range(9)]; c.tube(spl([(.24,.20,.07),(.27,.245,.03),(.20,.27,.006),(.08,.25,.006)],4),.005,5,BLK); return c
def pack(c,w,h,d,rect,M):
    """a puffed bag"""
    us=[0,.2,.5,.8,1]; vs=[0,.07,.35,.70,.93,1]; f=lambda u,v:(w*(u-.5),-d*(math.sin(PI*min(1,max(0,u)))**.6)*(math.sin(PI*min(1,max(0,(v-.05)/.9)))**.55 if .05<v<.95 else 0),h*v); c.grid(f,us,vs,rect=rect,M=M)
@prop
def snackrack():
    c=P('snackrack'); W,D=.30,.17; WR=lin('d8d8d4'); r=random.Random(8)
    for sx in(-1,1): c.tube([(sx*W,.15,.012),(sx*W,.15,1.50)],.009,6,WR,kind=METAL); c.tube([(sx*W,.15,.03),(sx*W,-D,.03),(sx*W,-D-.0,.012)],.008,6,WR,kind=METAL); c.lathe([(.014,0,RUB),(.012,.018,RUB)],6,tr(sx*W,-D,0)); c.lathe([(.014,0,RUB),(.012,.018,RUB)],6,tr(sx*W,.15,0))
    [c.tube([(-W,.15,z),(W,.15,z)],.006,5,WR,kind=METAL) for z in(.06,.55,1.0,1.49)]; c.box((-W-.012,.128,1.40),(W+.012,.142,1.55),RED,.006,tex={'-y':'rack'}); PK=[[0,0,0,1,1],[2,2,7,7,7],[1,0,2,2,1]]
    for k in range(4):
        z=.20+k*.29; y1=-D+k*.012; c.tube([(-W,.145,z),(-W,y1,z-.03),(W,y1,z-.03),(W,.145,z)],.004,5,WR,kind=METAL); c.tube([(-W,.145,z+.055),(-W,y1,z+.045),(W,y1,z+.045),(W,.145,z+.055)],.004,5,WR,kind=METAL)
        for i in range(7): x=-W+.0+(i+.5)*(2*W/7); c.tube([(x,.145,z),(x,y1,z-.03),(x,y1,z+.045)],.0022,3,WR,cap=False,kind=METAL)
        [c.tube([(sx*W,y1,z-.03),(sx*W,y1,z+.045)],.003,4,WR,cap=False,kind=METAL) for sx in(-1,1)]
        if k in(0,1,3):
            row=PK[k if k<3 else 2]
            for i,p in enumerate(row):
                for dp in((1,0) if i%2==0 or k==1 else (0,)): x=-W+.062+i*.119; pack(c,.118,.190,.030,'pk%d'%p,tr(x+r.uniform(-.004,.004),y1+.055+dp*.055,z-.024+dp*.012)@rt('X',-9+r.uniform(-3,3))@rt('Y',r.uniform(-4,4)))
        else:                                                               # boxes of wafers, cake and gum
            for i,p in enumerate((3,5,4,6)):
                x=-W+.078+i*.148; c.box((-.064,-.055,0),(.064,.060,.075),[lin('5a2e18'),lin('b81820'),lin('e8d0a8'),lin('28643a')][i],0,tr(x,y1+.075,z-.02)@rt('X',-5),tex={'-y':('pk%d'%p,0,(0,.36,1,.44))})
                for j in range(4): M=tr(x,y1+.035+j*.024,z+.050)@rt('X',-14+j*3); q=[M@V3(e) for e in((-.05,-.008,0),(.05,-.008,0),(.05,-.008,.03),(-.05,-.008,.03),(.05,.008,.03),(-.05,.008,.03))]; c.quad(*q[:4],sub('pk%d'%p,0,.45,1,.34)); c.quad(q[3],q[2],q[4],q[5],col=(.6,.6,.62))
    c.box((-.055,-.03,0),(.055,.03,.045),lin('e85a9a'),.002,tr(-.20,-D-.005+.05,.030),tex={'-y':'gum'}); c.box((-.055,-.03,0),(.055,.03,.045),lin('e85a9a'),.002,tr(-.20,-D+.045,.076)@rt('Z',7),tex={'-y':'gum'}); c.box((-.075,-.06,0),(.075,.06,.09),lin('b88a58'),.002,tr(.12,.03,.030)@rt('Z',-8)); return c
def telephone(c,M,deep=.13):
    """card telephone, 28 x 37 cm, back at y=0 of M"""
    B=lin('1e4a94'); c.box((-.14,-deep,0),(.14,0,.37),B,.010,M,tex={'-y':'pay'}); C1=lin('1a1a1d'); c.box((-.128,-deep-.022,.275),(-.062,-deep+.005,.325),B,.006,M); c.box((-.128,-deep-.022,.055),(-.062,-deep+.005,.085),B,.006,M)
    H=M@tr(-.095,-deep-.030,0); c.tube([(0,.004,.075),(0,-.014,.115),(0,-.018,.19),(0,-.014,.265),(0,.004,.305)],[.012,.0125,.0115,.0125,.012],8,C1,M=H); [c.lathe([(.026,-.016,C1),(.028,-.004,C1),(.022,.010,C1),(0,.012,C1)],12,H@tr(0,0,z)@rt('X',90)) for z in(.078,.302)]
    n=40; p0,p1=V3((0,0,.055)),V3((.07,.03,.0)); pa=[H@(p0.lerp(p1,i/n)+V3((-.030*math.sin(PI*i/n)+.0065*math.cos(i*1.5),.0065*math.sin(i*1.5),-.16*math.sin(PI*i/n)))) for i in range(n+1)]; c.tube(pa,.0028,3,C1)
@prop
def payphone():
    c=P('payphone',wall=True); OR,BL2=lin('e0701a'),lin('1e4a94'); W,HH,D=.31,.80,.40; c.box((-W-.0,-.02,0),(W,0,HH-.10),lin('d8d6cc'),.004); telephone(c,tr(0,-.02,.17))
    n=14; ys=[0,.35,.7,.92,1.0]
    def dome(a,t,o=0): r_=(1-.0*t); x=W*math.cos(a)*(1-(t**3)*.30)+o*math.cos(a)*-1; z=(HH-.34)+(.34*math.sin(a))*(1-(t**3)*.34)-o*math.sin(a)+.0; return (x,-D*t,z)
    AA=[PI*i/n for i in range(n+1)]; side=[(W,z) for z in(.10,.28)]
    def sh(u,t,o):                                                             # u: from the right bottom, over the top, to the left bottom
        L=.36; 
        if u<0: return (W-o-(t**3)*W*.10,-D*t*(1-.35*(-u)),HH-.34+L*u)
        if u>1: return (-W+o+(t**3)*W*.10,-D*t*(1-.35*(u-1)),HH-.34-L*(u-1))
        x,y,z=dome(PI*u,t*1.0,o); k=(1-(t**3)*.10)/(1-(t**3)*.30); return (x*k,y,z)
    us=[-1,-.5]+[i/n for i in range(n+1)]+[1.5,2]; stripe=lambda u,t:OR if t<.86 else BL2
    ys=[0,.4,.75,.86,.861,1.0]; c.grid(lambda u,t:sh(u,t,0),us,ys,col=stripe); c.grid(lambda u,t:sh(u,t,.012),us,ys,col=lambda u,t:lin('d9b48c'),flip=True); c.grid(lambda u,t:sh(u,1.0,.012*t),us,[0,1],col=BL2); [c.grid(lambda t,k:sh(ue,t,.012*k),ys,[0,1],col=OR,flip=ue>0) for ue in(-1,2)]
    c.quad((-.15,-D-.003,HH-.135),(.15,-D-.003,HH-.135),(.15,-D-.003,HH-.066),(-.15,-D-.003,HH-.066),'paysign'); c.box((-.155,-D-.002,HH-.14),(.155,-D+.008,HH-.061),BL2,.003); c.box((-.22,-.20,.115),(.22,-.02,.127),STEEL,.004,kind=METAL); c.box((-.09,-.09,0),(.09,.09,.022),lin('e8c840'),.002,tr(.12,-.11,.1275)@rt('Z',14)); c.quad((.19,-.0205,.38),(.28,-.0205,.385),(.28,-.0205,.45),(.19,-.0205,.445),'lab1'); return c
@prop
def noticeboard2006():
    c=P('noticeboard2006',wall=True); W,H=.60,.45; F=lin('5e3a1e'); c.box((-W,-.010,0),(W,.012,2*H),lin('a87848'),0,tex={'-y':'board'})
    for z in(0,2*H): c.box((-W-.022,-.020,z-.020),(W+.022,.012,z+.020),F,.004,tex={'-y':('wood',0,(0,.1,1,.25))})
    for x in(-W,W): c.box((x-.020,-.0205,.018),(x+.020,.012,2*H-.018),F,.004,tex={'-y':('wood',1,(0,.5,1,.25))})
    # a few sheets that stand off the cork
    for x,z,w,h,k,rot,uvs in((.34,.655,.188,.22,'exam',0,None),): pass
    def curl(x,z,w,h,ang,rect,part): M=tr(x,-.012,z)@rt('Y',ang); X=sub(rect,*part); us=[0,.5,1]; vs=[0,.15,.35,1]; c.add([((u-.5)*w,-.018*(1-min(1,v/.35))**2*(1.2-abs(u-.75)),(v-1)*h) for v in vs for u in us],[[j*3+i,j*3+i+1,(j+1)*3+i+1,(j+1)*3+i] for j in range(3) for i in range(2)],mat=TX,uv=[[(X[0]+X[2]*us[a],X[1]+X[3]*vs[b]) for a,b in((i,j),(i+1,j),(i+1,j+1),(i,j+1))] for j in range(3) for i in range(2)],M=M)
    curl(.505,.40,.14,.17,2,'notebook',(.0,0,.5,1)); 
    for x,z,cl in((.505,.392,RED),(-.10,.86,lin('2060b0')),(.52,.30,lin('e0b020')),(-.55,.03,lin('208040'))): c.lathe([(.0022,0,cl),(.0022,.006,cl),(.0052,.008,cl),(.0052,.011,cl),(.003,.0125,cl),(0,.0125,cl)],8,tr(x,-.011,z)@rt('X',90))
    c.lathe([(.006,0,CHR),(.006,.002,CHR),(0,.003,CHR)],8,tr(0,-.0205,2*H)@rt('X',90),kind=METAL); return c
def cup(c,M,h,col,seed=0,han=True):
    s_=h/.24; B=(.05,.05,.055); c.box((-.034*s_,-.034*s_,0),(.034*s_,.034*s_,.034*s_),B,.003,M); c.lathe([(.022,.034,col),(.008,.050,col),(.006,.075,col),(.011,.082,col),(.006,.090,col),(.028,.125,col),(.044,.165,col),(.052,.221,col),(.048,.221,col),(.034,.150,mixc(col,(0,0,0),.6)),(0,.14,mixc(col,(0,0,0),.7))],13,M@Matrix.Scale(s_,4),kind=METAL)
    if han: [c.tube([V3((sd*x*s_,0,z*s_)) for x,z in((.046,.200),(.066,.212),(.080,.198),(.076,.172),(.058,.152),(.036,.140))],.0040*s_,4,col,kind=METAL,M=M,cap=False) for sd in(-1,1)]
@prop
def trophycase():
    c=P('trophycase'); WD=lin('6a3f20'); W,D,H=.45,.16,1.00; GO,SI=lin('d0a23c'),(.62,.63,.65); c.box((-W,-D,0),(W,D,.10),WD,.006,tex={'-y':('wood',0,(0,0,1,.5))}); c.box((-W,-D,H-.06),(W,D,H),WD,.006,tex={'-y':('wood',0,(0,.4,1,.4))}); c.box((-W,D-.015,.10),(W,D,H-.06),lin('3c5a48'),0)
    for sx in(-1,1): [c.box((sx*(W-.012)-.012,sy*(D-.012)-.012,.10),(sx*(W-.012)+.012,sy*(D-.012)+.012,H-.06),WD,.003) for sy in(-1,1)]
    for z in(.50,): c.box((-W+.024,-D+.012,z),(W-.024,D-.016,z+.007),(.40,.52,.50),.001,kind=METAL)
    cup(c,tr(-.29,.02,.10),.30,GO); cup(c,tr(-.07,.03,.10),.24,SI); cup(c,tr(-.32,.02,.507),.20,SI); cup(c,tr(-.17,.02,.507),.26,GO); cup(c,tr(.33,.03,.507),.21,lin('b06a34'))
    c.lathe([(0,0,GO),(.036,.0,GO),(.036,.004,GO),(0,.004,GO)],18,tr(.06,.03,.55)@rt('X',78),kind=METAL); c.box((-.035,-.012,0),(.035,.012,.012),BLK,.002,tr(.06,.03,.507)); [c.quad((x-.030,D-.0165,.74),(x+.030,D-.0165,.74),(x+.030,D-.0165,.86),(x-.030,D-.0165,.86),k) for x,k in()]
    M=tr(.17,.045,.107)@rt('X',-12); c.box((-.155,-.006,0),(.155,.006,.215),(.05,.045,.04),.003,M,tex={'-y':'photo'}); c.box((-.075,-.004,0),(.075,.004,.044),BRASS,.001,tr(.17,-.08,.10)@rt('X',-25),tex={'-y':'plaque'})
    for x,k,cl in((-.03,'penn0',lin('961828')),(.13,'penn1',lin('183c82')),(.21,'penn0',lin('961828'))):                       # pennants on the back wall
        X,Y,W2,H2=T.uv(k); w,h=.062,.150; z=.905; y=D-.018-(.004 if x==.21 else 0); c.add([(x-w/2,y,z),(x-w/2,y-.004,z-h*.7),(x,y-.006,z-h),(x+w/2,y-.004,z-h*.7),(x+w/2,y,z)],[[0,1,2,3,4]],mat=TX,uv=[[(X,Y+H2),(X,Y+H2*.3),(X+W2/2,Y),(X+W2,Y+H2*.3),(X+W2,Y+H2)]]); c.tube([(x-w/2-.006,y-.002,z),(x+w/2+.006,y-.002,z)],.0025,5,GO,kind=METAL)
    gl=W-.024; c.quad((-gl,-D+.010,.10),(gl,-D+.010,.10),(gl,-D+.010,H-.06),(-gl,-D+.010,H-.06),mat='glass'); [c.quad((s*(W-.010),-D+.02,.10),(s*(W-.010),D-.02,.10),(s*(W-.010),D-.02,H-.06),(s*(W-.010),-D+.02,H-.06),mat='glass') for s in(-1,1)]; c.box((.0,-D+.002,.10),(.006,-D+.010,H-.06),STEEL,0,kind=METAL); c.lathe([(.009,0,BRASS),(.009,.006,BRASS),(0,.007,BRASS)],8,tr(.03,-D+.010,.52)@rt('X',90),kind=METAL); return c
# ---------------------------------------------------------------- street
def lerp_(a,b,t): return a+(b-a)*t
def wheel(c,x,y,r_,w,sd,cap,n=14):
    K=(.028,.028,.030); H=(.30,.31,.33); c.lathe([(r_*.90,-w/2,K),(r_,-w/2+.02,K),(r_,w/2-.02,K),(r_*.93,w/2,K),(r_*.66,w/2+.002,K),(r_*.60,w/2-.012,cap),(r_*.34,w/2-.008,cap),(r_*.28,w/2+.005,cap),(0,w/2+.009,cap)],n,tr(x,y,r_)@rt('Y',90*sd),kind=METAL)
    [c.disc(r_*.055,5,col=(.03,.03,.03),M=tr(x,y,r_)@rt('Y',90*sd)@tr(r_*.45*math.cos(k*1.047),r_*.45*math.sin(k*1.047),w/2-.0125)) for k in range(6)]
def sedan(name,paint,cap,taxi):
    c=P(name); WB=(-1.27,1.20); RW=.285; AR=.350; Z0=.205; r=random.Random(3); MUD=lin('6e6250'); G0,G1=(.016,.020,.024),(.16,.20,.23)
    def hw(y): return .800-.055*ss(1.55,2.12,-y)**1.0-.040*ss(1.6,2.10,y)
    def zt(y): return lerp_(.735,.885,ss(-2.12,-.75,y)) if y<0 else lerp_(.905,.895,ss(.9,2.1,y))
    def z0(y):
        for q in WB:
            if abs(y-q)<AR: return max(Z0,RW+math.sqrt(max(0,AR*AR-(y-q)**2)))
        return Z0
    ys=sorted({-2.09,-2.05,-1.95,-.70,-.35,.0,.40,1.70,1.99,2.05,2.08}|{q+AR*k for q in WB for k in(-1,-.94,-.78,-.5,0,.5,.78,.94,1)}); rows=[]
    def sec(y):
        w,z,t=hw(y),z0(y),zt(y); e=.03*(ss(2.03,2.09,abs(y))); return [(w-.05-e,z),(w-.004-e,z+(.09 if z<.3 else .012)),(w-e,max(.53,z+.03)),(w-.006-e,max(.56,z+.04)),(w-.030-e,max(t-.045,z+.06)),(w-.075-e,t-.010),(w*.55,t+.012),(0,t+.018)]
    n=8; v=[];
    for y in ys: q=sec(y); yy=y; v+=[(x,yy,z) for x,z in q]+[(-x,yy,z) for x,z in q[-2::-1]]
    m=2*n-1; f=[[j*m+i,(j+1)*m+i,(j+1)*m+i+1,j*m+i+1] for j in range(len(ys)-1) for i in range(m-1)]+[list(range(m)),[(len(ys)-1)*m+i for i in range(m)][::-1]]
    def pc(p): q=ss(.52,.20,p[2])*.75+.22*max(0,nz(p,3))*(1 if p[2]<.7 else .4); return mixc(paint,MUD,q)
    c.add(v,f,[pc(p) for p in v],kind=METAL); c.box((-.70,-2.0,.18),(.70,2.0,.30),(.012,.012,.012),0)
    for q in WB: c.box((-.74,q-AR+.005,.22),(.74,q+AR-.005,.655),(.008,.008,.008),0); [wheel(c,s*.712,q,RW,.165,s,cap) for s in(-1,1)]
    # the cabin
    def ring(z,ya,yb,w,rn=.05): return [(-w,ya+rn,z),(-w+rn,ya,z),(w-rn,ya,z),(w,ya+rn,z),(w,yb-rn,z),(w-rn,yb,z),(-w+rn,yb,z),(-w,yb-rn,z)]
    A,B=dict(z=.885,ya=-.735,yb=1.420,w=.745),dict(z=1.345,ya=-.115,yb=.985,w=.590); rg=[ring(**A),ring(**B),ring(1.378,-.060,.930,.545),ring(1.400,.12,.76,.36)]; c.add([p for q in rg for p in q],[[j*8+i,j*8+(i+1)%8,(j+1)*8+(i+1)%8,(j+1)*8+i] for j in range(3) for i in range(8)]+[[24+i for i in range(8)]],paint,kind=METAL)
    def pane(a,b,c_,d,off,s0=.0,rub=True,lit=None):
        a,b,c_,d=[V3(q) for q in(a,b,c_,d)]; N=(b-a).cross(d-a).normalized(); cen=(a+b+c_+d)/4
        if rub: c.add([q+(q-cen).normalized()*.016+N*off*.5 for q in(a,b,c_,d)],[[0,1,2,3]],(.012,.012,.012))
        l,h=.5,.5; c.add([q+N*off for q in(a,b,b.lerp(c_,.55),a.lerp(d,.55),c_,d)],[[0,1,2,3],[3,2,4,5]],[G0,G0,mixc(G0,G1,.35),mixc(G0,G1,.25),G1,mixc(G0,G1,.8)],kind=METAL)
    def bil(z,t): return None
    def fr(sgn,u,k):                                                        # front (-1) or rear screen: u across, k up
        y=lerp_(A['ya'],B['ya'],k) if sgn<0 else lerp_(A['yb'],B['yb'],k); return (u*lerp_(A['w'],B['w'],k),y,lerp_(A['z'],B['z'],k))
    pane(fr(-1,-.86,.10),fr(-1,.86,.10),fr(-1,.84,.90),fr(-1,-.84,.90),.006); pane(fr(1,.84,.14),fr(1,-.84,.14),fr(1,-.82,.88),fr(1,.82,.88),.006)
    def sd(s,y,k): return (s*lerp_(A['w'],B['w'],k),y,lerp_(A['z'],B['z'],k))
    for s in(-1,1):
        for (a,b,d,e) in((-.50,.235,.235,.03-.0),(.335,.90,.835,.335)):
            q=[sd(s,a,.12),sd(s,b,.12),sd(s,d,.86),sd(s,e if a>0 else -.055,.86)]; pane(*(q if s>0 else [q[1],q[0],q[3],q[2]]),.006)
        q=[sd(s,.965,.12),sd(s,1.16,.12),sd(s,.965,.74)]; q=q if s>0 else q[::-1]; N=V3((s,0,.3)).normalized(); c.add([V3(p)+N*.006 for p in q],[[0,1,2]],[G0,G0,G1] if s>0 else [G1,G0,G0],kind=METAL)
        X=lambda y,z:hw(y)-.004 if z<.6 else hw(y)-.006-(z-.56)*.075
        def gap(y0,z0_,y1,z1,w_=.004): c.add([(s*(X(y0,z0_)+.0035),y0-w_,z0_),(s*(X(y0,z0_)+.0035),y0+w_,z0_),(s*(hw(y0)+.0025),y0+w_,.545),(s*(hw(y0)+.0025),y0-w_,.545),(s*(X(y1,z1)+.004),y1+w_,z1),(s*(X(y1,z1)+.004),y1-w_,z1)],[[0,1,2,3],[3,2,4,5]] if s>0 else [[3,2,1,0],[5,4,2,3]],(.02,.02,.02))
        gap(-.66,.28,-.62,.86); gap(.28,.28,.28,.86); gap(.80,.60,.93,.86); c.box((s*hw(0)-.003,-.86,.485),(s*hw(0)+.012,.83,.525),(.022,.022,.024),.004); [c.box((s*(hw(0)-.02),y,.735),(s*(hw(0)-.02)+s*.022 if s>0 else s*(hw(0)-.02),y+.15,.765),CHR if not taxi else BLK,.004,kind=METAL) if s>0 else c.box((-(hw(0)-.02)-.022,y,.735),(-(hw(0)-.02),y+.15,.765),CHR if not taxi else BLK,.004,kind=METAL) for y in(.09,.66)]
        c.box((-.02,-.075,-.05),(.075,.03,.06),BLK if taxi else paint,.012,tr(s*.80,-.50,.965)@(rt('Z',0) if s>0 else rt('Z',180)@Matrix.Scale(-1,4,(0,1,0)))); c.quad(*[(s*.80+s*x_,-.467,.965+z_) for x_,z_ in((-.012,-.04),(.066,-.04),(.066,.05),(-.012,.05))][::-s],col=(.35,.40,.44),kind=METAL); c.box((s*hw(-1.7)-.006,-1.78,.60),(s*hw(-1.7)+.004,-1.70,.635),lin('e08018'),.002)
        if taxi: c.quad(*([(s*(hw(0)+.0065),y,z) for y,z in((-.86,.575),(.83,.575),(.83,.655),(-.86,.655))] if s>0 else [(s*(hw(0)+.0065),y,z) for y,z in((.83,.575),(-.86,.575),(-.86,.655),(.83,.655))]),'check')
    K=(.024,.024,.026); c.box((-.795,-2.20,.335),(.795,-2.02,.500),K,.022); c.box((-.795,2.00,.345),(.795,2.17,.515),K,.022); [c.box((-.80,ya,.41),(.80,ya+.012,.425),CHR,.003,kind=METAL) for ya in(-2.207,2.165)] if not taxi else None
    yf=-2.093; c.quad((-.40,yf-.004,.535),(.40,yf-.004,.535),(.40,yf-.004,.700),(-.40,yf-.004,.700),'grille')
    for s in(-1,1):
        lm=dict(mat='lamp') if taxi else dict(kind=METAL); c.box((s*.535-.125,yf-.012,.540),(s*.535+.125,yf+.02,.695),CHR,.008,kind=METAL); c.box((s*.535-.112,yf-.017,.552),(s*.535+.112,yf-.006,.683),(1,.93,.74) if taxi else (.55,.58,.58),.006,**lm); c.box((s*.705-.030,yf-.008,.545),(s*.705+.030,yf+.03,.690),lin('e8871c'),.006,kind=METAL)
        yr=2.083; c.box((s*.575-.150,yr-.03,.590),(s*.575+.150,yr+.012,.760),lin('8e0c12'),.008,kind=METAL); c.box((s*.40-.030,yr-.028,.592),(s*.40+.030,yr+.0135,.758),(.60,.58,.55),.006,kind=METAL); c.box((s*.655-.06,yr-.028,.680),(s*.655+.06,yr+.0135,.757),lin('d86a14'),.006,kind=METAL)
    c.quad((-.26,-2.2045,.355),(.26,-2.2045,.355),(.26,-2.2045,.475),(-.26,-2.2045,.475),'plate'); c.quad((.26,2.086,.60),(-.26,2.086,.60),(-.26,2.086,.725),(.26,2.086,.725),'plate'); c.box((-.27,2.079,.592),(.27,2.0855,.733),K,0)
    c.quad((-.70,-.94,.884),(.70,-.94,.884),(.70,-.80,.905),(-.70,-.80,.905),col=(.015,.015,.015)); [c.tube([(x,-.82,.912),(x+.26,-.735,.945),(x+.40,-.66,.965)],.006,4,BLK) for x in(-.45,.10)]; [c.box((-.68,y-.004,z),(.68,y+.004,z+.003),(.02,.02,.02),0) for y,z in((1.47,.919),)]; [c.box((x-.004,-1.95,0),(x+.004,-.95,.0),(0,0,0),0) for x in()]; c.tube([(.35,2.10,.24),(.35,2.20,.235)],.022,8,STEEL,kind=METAL); c.tube([(-.70,-.80,.90),(-.715,-.55,1.65)],.0035,4,BLK)
    if taxi: c.box((-.21,.16,1.408),(.21,.36,1.420),BLK,.004); c.box((-.19,.20,1.42),(.19,.32,1.555),lin('ffcf30'),.012,tex={'-y':'taksi','+y':'taksi'}); c.quad(*[tuple(V3(fr(1,u,k))+V3((0,.008,.008))) for u,k in((.42,.17),(-.42,.17),(-.42,.40),(.42,.40))],'masal'); [c.box((s*.36-.09,-2.0905,.0),(s*.36+.09,-2.09,.0),BLK,0) for s in()]
    return c
@prop
def car_sedan(): return sedan('car_sedan',lin('d6cdb4'),(.42,.43,.45),False)
@prop
def taxi(): return sedan('taxi',lin('f2b010'),(.10,.10,.11),True)
@prop
def minibus():
    c=P('minibus'); BL2,CR=lin('2a5a9a'),lin('e6dcc0'); MUD=lin('6e6250'); r=random.Random(5); K=(.024,.024,.026); G0,G1=(.018,.022,.026),(.17,.21,.24)
    # rings from the sill to the roof: z, front y, back y, half width
    RG=[(.26,-2.40,2.44,.86),(.34,-2.46,2.48,.925),(.80,-2.50,2.50,.950),(.98,-2.47,2.50,.950),(.985,-2.47,2.50,.950),(1.10,-2.42,2.50,.945),(1.95,-1.98,2.46,.895),(2.14,-1.84,2.42,.85),(2.24,-1.66,2.30,.72),(2.27,-1.3,2.0,.40)]; n=16
    def ring(z,ya,yb,w): rn=.16 if z<2.2 else .12; q=rr(2*w,yb-ya,rn,3); return [(x,y+(ya+yb)/2,z) for x,y in q]
    vs=[ring(*q) for q in RG]; m=16; f=[[j*m+i,j*m+(i+1)%m,(j+1)*m+(i+1)%m,(j+1)*m+i] for j in range(len(RG)-1) for i in range(m)]+[[(len(RG)-1)*m+i for i in range(m)]]; col=[]
    for (z,*_),q in zip(RG,vs): col+=[mixc(BL2 if z<.982 else CR,MUD,.7*ss(.62,.26,z)+.16*max(0,nz(p,2.6))) for p in q]
    c.add([p for q in vs for p in q],f,col,kind=METAL); c.box((-.80,-2.2,.20),(.80,2.3,.28),(.01,.01,.01),0)
    def wy(z,k):                                                             # interpolate a column of the ring table
        for a,b in zip(RG,RG[1:]):
            if a[0]<=z<=b[0]: t=(z-a[0])/(b[0]-a[0]); return lerp_(a[k],b[k],t)
    def pane(P4,N,lit=0,off=.006):
        P4=[V3(p) for p in P4]; cen=sum(P4,V3())/4; N=V3(N).normalized(); c.add([q+(q-cen).normalized()*.022+N*off*.5 for q in P4],[[0,1,2,3]],(.012,.012,.012)); a,b,d,e=P4
        if lit: c.add([q+N*off for q in P4],[[0,1,2,3]],[(.17,.10,.035),(.17,.10,.035),(.42,.28,.12),(.42,.28,.12)],mat='lamp')
        else: c.add([q+N*off for q in(a,b,b.lerp(d,.55),a.lerp(e,.55),d,e)],[[0,1,2,3],[3,2,4,5]],[G0,G0,mixc(G0,G1,.35),mixc(G0,G1,.25),G1,mixc(G0,G1,.8)],kind=METAL)
    for s in(-1,1):
        X=lambda z:s*wy(z,3); SW=[(-1.50,-.86,0),(-.78,-.02,1),(.06,.82,1),(.90,1.66,1),(1.74,2.26,1)]
        for y0,y1,l in SW:
            z0,z1=1.14,1.78; y0b=y0+(.30 if y0<-1.4 else 0); q=[(X(z0),y0-.24 if y0<-1.4 else y0,z0),(X(z0),y1,z0),(X(z1),y1,z1),(X(z1),y0b-.10 if y0<-1.4 else y0,z1)]; pane(q if s>0 else [q[1],q[0],q[3],q[2]],(s,0,.06),l)
            if l:
                yc=(y0+y1)/2+r.uniform(-.1,.1); 
                if not(y0>1.5 and s>0): c.add([(X(1.14)+s*.009,yc+dx,z) for dx,z in((-.19,1.145),(.19,1.145),(.16,1.30),(.06,1.36),(.105,1.44),(.10,1.55),(0,1.60),(-.10,1.55),(-.105,1.44),(-.06,1.36),(-.16,1.30))],[list(range(11)) if s>0 else list(range(11))[::-1]],(.012,.010,.010))
                c.box((X(1.62)-.004,y0,1.60),(X(1.62)+.004,y1,1.612),(.02,.02,.02),0,tr(s*.006,0,0))
        c.box((min(X(.8)-s*.004,X(.8)+s*.012),-1.05,.62),(max(X(.8)-s*.004,X(.8)+s*.012),1.10,.665),K,.004); [c.box((X(.9)-.003,y-.004,.34),(X(.9)+.003,y+.004,1.93 if k else 1.93),(.02,.02,.02),0,tr(s*.0005,0,0)) for k,y in enumerate((-.82,)+((.86,) if s>0 else ()))]
        for y in(-1.52,1.45):
            M=tr(X(.6)+s*.002,y,.33)@rt('Z',90 if s>0 else -90)@rt('X',90); n2=14; pts=[(.405*math.cos(a),.405*math.sin(a),.002) for a in [math.radians(-10+i*200/n2) for i in range(n2+1)]]; c.add(pts,[list(range(n2+1))],(.008,.008,.008),M=M); c.tube([(x*1.04,y_*1.04,.004) for x,y_,_ in pts],.016,4,K,M=M); wheel(c,X(.6)-s*.036,y,.325,.15,s,(.38,.39,.41))
        c.box((-.03,-.03,-.13),(.09,.04,.13),K,.012,tr(s*1.02,-1.98,1.36)@(rt('Z',0) if s>0 else rt('Z',180)@Matrix.Scale(-1,4,(0,1,0)))); c.tube([(s*.93,-1.90,1.22),(s*1.03,-1.98,1.25)],.012,5,K); c.box((X(.9)-.012,-.66,.90),(X(.9)+.012,-.52,.93),CHR,.004,kind=METAL)
        c.box((s*.62-.17,-2.518,.60),(s*.62+.17,-2.46,.80),CHR,.012,kind=METAL); c.box((s*.62-.145,-2.525,.622),(s*.62+.10,-2.50,.778),(1,.93,.74),.008,mat='lamp'); c.box((s*.86-.055,-2.45,.60),(s*.86+.055,-2.38,.80),lin('e8871c'),.010,kind=METAL,M=tr(0,0,0)); c.box((s*.80-.07,2.47,.62),(s*.80+.07,2.515,.98),lin('8e0c12'),.008,kind=METAL); c.box((s*.80-.068,2.474,.80),(s*.80+.068,2.517,.88),lin('e07818'),.006,kind=METAL)
    sl=lambda x,z:(x*wy(z,3),wy(z,1),z); N=(0,-1,.55); pane([sl(-.84,1.16),sl(.84,1.16),sl(.82,1.86),sl(-.82,1.86)],N); c.quad(*[tuple(V3(sl(a,z))+V3((0,-.012,.006))) for a,z in((-.42,1.20),(.42,1.20),(.42,1.345),(-.42,1.345))],'route'); q=[(-.62,2.0),(.62,2.0)]; c.box((-.60,-1.99,2.10),(.60,-1.80,2.30),K,.012); c.quad((-.575,-1.9925,2.115),(.575,-1.9925,2.115),(.575,-1.9925,2.285),(-.575,-1.9925,2.285),'route')
    pane([(.66,2.50,1.18),(-.66,2.50,1.18),(-.64,2.465,1.80),(.64,2.465,1.80)],(0,1,.05),1); c.quad((.36,2.512,1.22),(-.36,2.512,1.22),(-.36,2.505,1.36),(.36,2.505,1.36),'masal'); c.box((-.92,-2.60,.36),(.92,-2.42,.54),K,.025); c.box((-.92,2.44,.36),(.92,2.58,.54),K,.025); c.quad((-.36,-2.507,.62),(.36,-2.507,.62),(.36,-2.503,.79),(-.36,-2.503,.79),'grille'); c.quad((-.26,-2.605,.385),(.26,-2.605,.385),(.26,-2.605,.51),(-.26,-2.605,.51),'plate'); c.quad((.26,2.509,.62),(-.26,2.509,.62),(-.26,2.507,.745),(.26,2.507,.745),'plate')
    c.quad(*[tuple(V3(sl(a,z))+V3((0,-.011,.006))) for a,z in((.60,1.19),(.80,1.19),(.80,1.36),(.60,1.36))],'ogr'); [c.tube([V3(sl(x,1.12))+V3((0,-.02,0)),V3(sl(x+.42,1.42))+V3((0,-.022,.012)),V3(sl(x+.5,1.60))+V3((0,-.02,.012))],.008,4,BLK) for x in(-.70,.05)]; c.box((-.004,2.499,.36),(.004,2.506,1.12),(.02,.02,.02),0); [c.tube([(sx*.60,-1.2,2.27),(sx*.60,1.9,2.27)],.014,5,STEEL,kind=METAL) for sx in(-1,1)]; [c.tube([(-.60,y,2.275),(.60,y,2.275)],.012,5,STEEL,kind=METAL) for y in(-1.0,.0,1.0,1.8)]; return c
@prop
def dish():
    c=P('dish',wall=True); W2=lin('c9c8c0'); R0=.40; M=tr(0,-.34,.50)@rt('Z',14)@rt('X',62); rs=[0,.10,.20,.30,.375,.40]; z=lambda q:q*q*.62-.10
    def cl(q,k): return mixc(W2,lin('7a4a2a'),k)
    c.lathe([(q,z(q),mixc(W2,lin('8a8272'),.15+.3*(q<.12))) for q in rs]+[(.404,z(.40)-.004,W2),(.40,z(.40)-.012,W2)]+[(q,z(q)-.012,mixc(W2,lin('8a7a62'),.35)) for q in(.30,.18,.0)],28,M); foc=V3((0,-.04,.34)); 
    for a in(-90,40,140): e=V3((.385*math.cos(math.radians(a)),.385*math.sin(math.radians(a)),z(.385))); c.tube([e,foc],.006,5,STEEL,kind=METAL,M=M) if a==-90 else c.tube([e,foc],.0035,4,STEEL,kind=METAL,M=M)
    c.lathe([(.026,-.05,W2),(.030,-.04,W2),(.030,.0,W2),(.018,.01,W2),(.018,.06,W2),(0,.06,W2)],10,M@tr(*foc)); c.box((-.022,-.02,.04),(.022,.03,.10),lin('d8d8d0'),.005,M@tr(*foc)); B=M@V3((0,0,-.12)); c.box((-.05,-.05,-.02),(.05,.05,.02),STEEL,.004,M@tr(0,0,-.125),kind=METAL)
    c.tube([(0,-.02,.18),(0,-.16,.18),(0,-.20,.21),(0,-.20,.46)],.020,8,STEEL,kind=METAL); c.tube([tuple(B),(0,-.20,.42)],.017,7,STEEL,kind=METAL); c.box((-.06,-.02,.08),(.06,0,.28),STEEL,.004,kind=METAL); [c.lathe([(.009,0,lin('7a4a2a')),(.007,.006,lin('7a4a2a')),(0,.007,CHR)],6,tr(x,-.02,z_)@rt('X',90),kind=METAL) for x in(-.04,.04) for z_ in(.10,.26)]; c.tube(spl([M@(foc+V3((0,.02,.09))),M@(foc+V3((0,-.10,.06))),M@V3((0,-.41,.02)),(.02,-.20,.17),(.02,-.03,.10),(.03,-.006,.0)],5),.0035,4,BLK); return c
@prop
def aircon():
    c=P('aircon',wall=True); W2=lin('cfccbe'); c.box((-.40,-.32,.06),(.40,-.04,.62),W2,.012,tex={'-y':'aircon'}); [c.box((sx*.28-.02,-.34,.0),(sx*.28+.02,0,.022),STEEL,.003,kind=METAL) for sx in(-1,1)]; [c.box((sx*.28-.02,-.022,-.20),(sx*.28+.02,0,.022),STEEL,.003,kind=METAL) for sx in(-1,1)]; [c.sq([(sx*.28,-.31,.005),(sx*.28,-.015,-.18)],.018,STEEL,up=(1,0,0)) for sx in(-1,1)]; [c.box((sx*.28-.025,y-.02,.02),(sx*.28+.025,y+.02,.062),RUB,.004) for sx in(-1,1) for y in(-.28,-.08)]
    [c.box((.399,-.28+k*.03,.12),(.4012,-.265+k*.03,.30),(.05,.05,.05),0) for k in range(7)]; c.box((-.38,-.325,.605),(.38,-.05,.628),W2,.006); c.tube(spl([(.40,-.10,.18),(.46,-.10,.16),(.47,-.06,.05),(.46,-.02,-.10),(.46,-.015,-.24)],4),.013,6,lin('b8b4a4')); c.tube(spl([(.40,-.14,.16),(.475,-.13,.13),(.49,-.06,.02),(.485,-.02,-.12),(.485,-.015,-.24)],4),.009,6,WHT); c.tube(spl([(.0,-.20,.06),(.02,-.20,-.02),(.03,-.10,-.08),(.03,-.02,-.12),(.03,-.015,-.24)],4),.008,5,lin('9ab0b8')); return c
def sign(n,rect,w,h,d,tube,box=(.05,.05,.055)):
    c=P(n,wall=True); c.box((-w/2,-d,0),(w/2,0,h),box,.010); e=.022; c.quad((-w/2+e,-d-.0015,e),(w/2-e,-d-.0015,e),(w/2-e,-d-.0015,h-e),(-w/2+e,-d-.0015,h-e),rect); q=[(x,-d-.010,z+h/2) for x,z in rr(w-.022,h-.022,.03,3)]; c.tube(q,.0075,6,tube,True,mat='lamp')
    for sx in(-1,1): c.box((sx*w*.38-.015,-d*.6,h-.002),(sx*w*.38+.015,-d*.4,h+.06),STEEL,.003,kind=METAL); c.box((sx*w*.38-.015,-d*.6,h+.05),(sx*w*.38+.015,0,h+.06),STEEL,.002,kind=METAL); [c.box((sx*(w/2-.02)-.006,-d-.016,z-.010),(sx*(w/2-.02)+.006,-d,z+.010),BLK,.001,tr(-sx*-.009,0,0)) for z in(h*.3,h*.7)]
    c.tube(spl([(w*.30,-d*.5,h),(w*.31,-d*.45,h+.05),(w*.33,-.01,h+.07),(w*.34,-.006,h+.12)],4),.005,4,BLK); return c
@prop
def netcafe(): return sign('netcafe','netcafe',1.60,.50,.12,(.45,.80,1))
@prop
def kaset(): return sign('kaset','kaset',1.00,.362,.10,(1,.30,.62))
@prop
def atari(): return sign('atari','atari',1.00,.362,.10,(.30,1,.45))
@prop
def phonebox():
    c=P('phonebox'); BL2,OR=lin('1e4a94'),lin('e0701a'); G=lin('9aa0a6'); c.box((-.20,-.02,0),(.20,.28,.025),(.10,.10,.105),.006); c.sq([(0,.20,.02),(0,.20,2.10)],.09,G); c.box((-.33,-.02,.86),(.33,.16,.89),STEEL,.006,kind=METAL); c.box((-.34,.145,.86),(.34,.165,1.98),BL2,.006); telephone(c,tr(0,.145,1.08))
    for sx in(-1,1): c.add([(sx*.34,.16,.92),(sx*.34,-.12,1.0),(sx*.34,-.26,1.20),(sx*.34,-.26,1.98),(sx*.34,.16,1.98)],[[0,1,2,3,4] if sx<0 else [4,3,2,1,0]],mat='glass'); c.tube([(sx*.34,.16,.92),(sx*.34,-.12,1.0),(sx*.34,-.26,1.20),(sx*.34,-.26,1.98)],.010,6,BL2)
    c.box((-.37,-.30,1.96),(.37,.19,2.16),BL2,.030,tex=None); [c.quad(*q,'paysign') for q in([(-.34,-.3012,1.985),(.34,-.3012,1.985),(.34,-.3012,2.135),(-.34,-.3012,2.135)],)]; c.box((-.374,-.304,1.955),(.374,.194,1.972),OR,.003); c.box((-.25,-.18,1.945),(.25,-.10,1.958),(1,1,.95),0,mat='lamp'); c.quad((.17,.1435,1.52),(.32,.1435,1.525),(.32,.1435,1.63),(.17,.1435,1.625),'gum'); c.quad((-.32,.1435,1.18),(-.18,.1435,1.17),(-.18,.1435,1.30),(-.32,.1435,1.31),'kontor'); c.quad((-.30,.1435,1.60),(-.16,.1435,1.60),(-.16,.1435,1.80),(-.30,.1435,1.80),'mag1'); c.box((.05,-.10,.89),(.27,.10,.925),lin('e8d040'),.004,rt('Z',4)); return c
def furry(name,vol,where,tris,ears,extra):
    """a cat from soft volumes; where(face centre) -> f(p) -> (stripe phase, paleness 0..1) looks up the coat"""
    c=P(name); p,f=vol.mesh(); me=bpy.data.meshes.new('t'); me.from_pydata([tuple(q) for q in p],[],[list(q) for q in f]); me.update(); o=bpy.data.objects.new('t',me); S.collection.objects.link(o); sm=o.modifiers.new('s','SMOOTH'); sm.iterations=3; d=o.modifiers.new('d','DECIMATE'); n=sum(len(q)-2 for q in f); d.ratio=tris/n; m2=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v=[V3(q.co) for q in m2.vertices]; g=[list(q.vertices) for q in m2.polygons]; bpy.data.objects.remove(o); uv=[]
    for q in g: h=where(sum((v[i] for i in q),V3())/len(q)); uv.append([furuv(a,max(b,.17+.15*math.sin(p.x*75+p.y*90+p.z*62+1.6*nz(p,14)))) for p in(v[i] for i in q) for a,b in(h(p),)])
    c.add(v,g,mat=TX,uv=uv); ears(c); extra(c); return c
def furuv(ph,pale): X,Y,W,H=T.uv('fur'); return (X+W*(.5+.499*max(-1,min(1,ph/(12*PI)))),Y+H*max(.02,min(.98,pale)))
FUR=[lin('a8845c'),lin('4a3220'),lin('ead9bc')]
def ear(c,a,tip,b,back,inner=lin('c89484')):
    a,b,tip,back=map(V3,(a,b,tip,back)); m=(a+b)/2; f=(m-back).normalized()*.0010; t2=tip.lerp(m,.12)+f*2; l,r_=a.lerp(tip,.55)+(a-m)*.16,b.lerp(tip,.55)+(b-m)*.16; g=lambda k,p:furuv(k,p)
    c.add([a,l,tip,r_,b,back],[[0,1,5],[1,2,5],[2,3,5],[3,4,5]][::1],mat=TX,uv=[[g(.6,.05)]*3]*4); c.add([a,l,tip,r_,b],[[4,3,2,1,0]],mat=TX,uv=[[g(-1.4,.45)]*5]); q=.24; c.add([p.lerp(m+(tip-m)*.3,q)+f for p in(a,l,tip,r_,b)],[[4,3,2,1,0]],inner,kind=CLOTH)
def whisk(c,a,e): c.add([a,a+V3((0,0,.0009)),e],[[0,1,2],[2,1,0]],(.85,.85,.82))
@prop
def cat_sit():
    vo=sdf.Vol((-.13,-.20,-.012),(.17,.21,.45),.0055); P_=vo.P
    vo.add(sdf.ell(P_,(0,.055,.090),(.080,.100,.090))); vo.add(sdf.ell(P_,(0,-.005,.175),(.064,.070,.105)),.05); vo.add(sdf.ell(P_,(0,-.036,.225),(.054,.052,.062)),.03); vo.add(sdf.cap(P_,(0,-.040,.250),(0,-.058,.300),.044,.040),.03); vo.add(sdf.ell(P_,(0,-.070,.322),(.059,.054,.049)),.016); vo.add(sdf.ell(P_,(0,-.112,.305),(.025,.020,.0175)),.016); [vo.add(sdf.ell(P_,(s*.011,-.126,.301),(.0140,.011,.0110)),.006) for s in(-1,1)]; [vo.add(sdf.ell(P_,(s*.036,-.090,.302),(.021,.022,.020)),.014) for s in(-1,1)]
    for s in(-1,1): vo.add(sdf.cap(P_,(s*.032,-.052,.190),(s*.029,-.072,.030),.024,.0155),.018); vo.add(sdf.ell(P_,(s*.030,-.086,.015),(.019,.028,.0155)),.008); vo.add(sdf.ell(P_,(s*.062,.040,.065),(.036,.072,.064)),.02); vo.add(sdf.ell(P_,(s*.072,-.035,.016),(.020,.036,.016)),.010)
    vo.add(sdf.poly(P_,[(0,.14,.030),(.06,.150,.019),(.110,.105,.018),(.122,.040,.018),(.100,-.030,.018),(.062,-.095,.018),(.030,-.124,.018)],[.023,.021,.020,.0195,.019,.018,.016],.01),.012); vo.d=np.maximum(vo.d,-np.broadcast_to(P_[2],vo.shape)).astype(np.float32)
    def where(m):
        x,y,z=m
        if z>.272:
            if z>.336 and y<-.02: return lambda p:(p[0]*300+PI*.35,0)
            return lambda p:(math.atan2(p[2]-.318,abs(p[0])+.012)*6-6+p[1]*70,max(ss(-.098,-.114,p[1])*ss(.332,.312,p[2]),ss(.292,.276,p[2])*ss(-.05,-.09,p[1])))
        if z<.040 and (x*x+(y-.03)**2)>.0092 and not(x<.055 and y<-.05): return lambda p:(math.atan2(p[1]-.03,p[0])*9,0)
        if y<-.045 and abs(x)<.055: return lambda p:((p[2]-.13)*150,max(ss(-.055,-.085,p[1])*ss(.11,.17,p[2])*ss(.040,.012,abs(p[0])),ss(.050,.026,p[2])))
        return lambda p:((p[2]-.13)*150+abs(p[0])*40,0)
    def er(c): [ear(c,*((s*.053,-.066,.340),(s*.050,-.070,.396),(s*.013,-.076,.364))[::1 if s<0 else -1],(s*.034,-.040,.356)) for s in(-1,1)]
    def ex(c):
        for s in(-1,1):
            M=tr(s*.0240,-.1125,.3275)@rt('Z',s*24)@rt('X',90-8); c.ball((.0118,.0100,.0055),10,4,(.02,.018,.016),M); c.ball((.0100,.0086,.0056),10,4,lin('a4b83e'),M@tr(0,0,.0012),kind=METAL); c.disc(.0080,10,col=(.008,.008,.008),M=M@tr(0,0,.0066)@Matrix.Diagonal((.42,1,1,1))); c.disc(.0018,6,col=(1,1,1),M=M@tr(.002,.0035,.0071)); [whisk(c,V3((s*.019,-.134,.300+k*.003)),V3((s*.082,-.140+k*.004,.286+k*.015))) for k in range(3)]
        c.add([(-.0065,-.1370,.3115),(.0065,-.1370,.3115),(0,-.1396,.3045),(0,-.1315,.3150)],[[0,2,1],[0,1,3]],lin('b8685e')); c.add([(-.0006,-.1390,.3045),(.0006,-.1390,.3045),(.0006,-.1382,.2965),(-.0006,-.1382,.2965)],[[0,3,2,1]],(.05,.03,.03))
    return furry('cat_sit',vo,where,1400,er,ex)
@prop
def catcorner():
    vo=sdf.Vol((-.24,-.23,-.012),(.24,.22,.17),.0055); P_=vo.P; A=lambda d,r_,z:(r_*1.12*math.cos(math.radians(d)),r_*.95*math.sin(math.radians(d)),z)
    vo.add(sdf.poly(P_,[A(-30,.105,.062),A(10,.112,.070),A(55,.112,.074),A(100,.108,.076),A(145,.106,.068),A(185,.108,.056)],[.066,.074,.072,.068,.060,.050],.03)); vo.add(sdf.ell(P_,(0,0,.030),(.10,.085,.045)),.04); H=(-.078,-.094,.060); vo.add(sdf.cap(P_,A(185,.108,.056),H,.044,.040),.03); vo.add(sdf.ell(P_,H,(.056,.052,.046)),.014); d=V3((.50,-.68,0)).normalized(); MZ=V3(H)+d*.046+V3((0,0,-.014)); vo.add(sdf.ell(P_,tuple(MZ),(.021,.020,.0165)),.015)
    vo.add(sdf.ell(P_,(.075,-.045,.055),(.062,.058,.058)),.03); vo.add(sdf.cap(P_,(.04,-.085,.018),(-.020,-.150,.016),.021,.017),.012); vo.add(sdf.cap(P_,(.07,-.07,.018),(.012,-.158,.016),.020,.017),.010); vo.add(sdf.poly(P_,[A(-30,.172,.030),A(-52,.176,.023),A(-78,.184,.020),A(-102,.194,.019),A(-122,.200,.018)],[.025,.021,.020,.019,.016],.01),.010); vo.d=np.maximum(vo.d,-np.broadcast_to(P_[2],vo.shape)).astype(np.float32)
    HV=V3(H); sdv=V3((-d.y,d.x,0))
    def where(m):
        q=m-HV; x,y,z=m
        if q.length<.064 or (m-MZ).length<.024:
            if z>.078: return lambda p:((V3(p)-HV).dot(sdv)*300+PI*.35,0)
            return lambda p:(math.atan2(p[2]-.056,abs((V3(p)-HV).dot(sdv))+.012)*6-6+(V3(p)-HV).dot(d)*-70,ss(.030,.050,(V3(p)-HV).dot(d))*ss(.070,.052,p[2]))
        if z<.046 and math.hypot(x/1.12,y/.95)>.150: return lambda p:((math.atan2(p[1],p[0])+1.3)*18,0)
        return lambda p:((lambda a:((a+2*PI if a<-1.9 else a)-1.24)*11.5+math.hypot(p[0],p[1])*26-3)(math.atan2(p[1]/.95,p[0]/1.12)),max(ss(.070,.020,math.hypot(p[0],p[1]))*.8,ss(-.095,-.125,p[1])*ss(.050,.030,p[2])))
    def er(c):
        for s in(-1,1): f=lambda u,z,k:tuple(HV+sdv*s*u+V3((0,0,z))+d*k); ear(c,*(f(.050,.018,.002),f(.047,.070,.004),f(.013,.041,.006))[::1 if s<0 else -1],f(.032,.030,-.026))
    def ex(c):
        for s in(-1,1): q=[HV+d*(.0510-.0010*k*k)+sdv*(s*.0235+k*.0048)+V3((0,0,.006+.0011*k*k)) for k in(-2,-1,0,1,2)]; c.tube(q,.0012,4,(.03,.02,.015)); [whisk(c,MZ+d*.014+sdv*s*.014+V3((0,0,-.002)),MZ+d*.026+sdv*s*.070+V3((0,0,-.010+k*.012))) for k in range(3)]
        c.ball((.0055,.004,.004),7,4,lin('b06a60'),tr(*(MZ+d*.0195+V3((0,0,.006)))))
    return furry('catcorner',vo,where,1400,er,ex)
@prop
def chestnutcart():
    c=P('chestnutcart'); W,D=.50,.30; RD2=lin('9a1a22'); GD=BRASS; r=random.Random(4); WD=lin('6a4022'); c.box((-W,-D,.34),(W,D,.86),RD2,.010); [c.box((-W-.006,-D-.006,z),(W+.006,D+.006,z+.022),GD,.004,kind=METAL) for z in(.335,.845)]; c.quad((-.42,-D-.003,.47),(.42,-D-.003,.47),(.42,-D-.003,.685),(-.42,-D-.003,.685),'kestane'); [(c.quad((x,-D-.001,.735),(x+.06,-D-.001,.735),(x+.06,-D-.001,.815),(x,-D-.001,.815),col=(.012,.012,.012)),c.quad((x+.005,-D-.002,.738),(x+.055,-D-.002,.738),(x+.050,-D-.002,.768),(x+.010,-D-.002,.762),col=[(1,.42,.06),(1,.30,.04),(.7,.10,.02),(.8,.14,.02)],mat='lamp')) for x in [-.4325+k*.115 for k in range(8)]]
    for sx in(-1,1):                                                         # spoked wheels and legs
        M=tr(sx*(W+.035),.10,.24)@rt('Y',90); n=16; c.tube([M@V3((.225*math.cos(2*PI*i/n),.225*math.sin(2*PI*i/n),0)) for i in range(n)],.014,5,(.04,.04,.042),True); [c.tube([M@V3((0,0,0)),M@V3((.22*math.cos(k*PI/4),.22*math.sin(k*PI/4),0))],.008,3,RD2,cap=False) for k in range(8)]; c.lathe([(0,-.03,GD),(.030,-.03,GD),(.034,0,GD),(.022,.03,GD),(0,.034,GD)],10,M@rt('X',0 if sx>0 else 180),kind=METAL); c.sq([(sx*(W-.05),-.24,0),(sx*(W-.05),-.24,.34)],.030,STEEL); c.tube([(sx*(W-.06),D,.80),(sx*(W-.06),D+.20,.82)],.013,6,WD)
    c.tube([(-W+.06,D+.20,.82),(W-.06,D+.20,.82)],.015,7,WD); c.tube([(-W-.03,.10,.24),(W+.03,.10,.24)],.012,5,STEEL,kind=METAL)
    c.lathe([(.235,0,(.03,.03,.03)),(.235,.075,(.03,.03,.03)),(.225,.075,(.03,.03,.03))],20,tr(-.14,0,.866)); c.disc(.225,16,col=(1,.26,.03),M=tr(-.14,0,.915),mat='lamp'); r2=random.Random(1); [c.ball((.020,.016,.012),5,3,[(1,.42,.08),(1,.22,.03),(.30,.05,.02)][i%3],tr(-.14+.15*math.cos(i*2.4)*(.3+.07*(i%10)),.15*math.sin(i*2.4)*(.3+.07*(i%10)),.918),.4,i,mat='lamp') for i in range(14)]
    Z=.975; c.lathe([(0,Z,GD),(.18,Z,GD),(.262,Z+.030,GD),(.272,Z+.034,GD),(.268,Z+.040,GD),(.250,Z+.034,mixc(GD,(0,0,0),.3)),(.18,Z+.008,mixc(GD,(0,0,0),.5)),(0,Z+.008,mixc(GD,(0,0,0),.55))],26,tr(-.14,0,0),kind=METAL); [c.tube([(-.14+.23*math.cos(a),.23*math.sin(a),.935),(-.14+.225*math.cos(a),.225*math.sin(a),Z+.02)],.007,5,STEEL,kind=METAL) for a in(.8,2.35,3.9,5.5)]
    CN,CT=lin('4a200c'),lin('e0b870')
    for i in range(34):
        q=.205*math.sqrt((i+.5)/34); a=i*2.4; p=(-.14+q*math.cos(a),q*math.sin(a),Z+.018+(.012 if q<.10 and i%2 else 0)+(q>.18)*.008); M=tr(*p)@rt('Z',r.uniform(0,360))@rt('X',r.uniform(-25,25)); c.ball((.019,.017,.012),6,3,CN,M,.1,i,kind=METAL); i%2 or c.add([(-.010,-.002,.0122),(.010,-.0025,.0122),(.009,.0035,.0122),(-.008,.003,.0122)],[[0,1,2,3]],CT,M=M)
    for i in range(3): c.lathe([(.006,0,PAPER),(.034,.12,PAPER),(.032,.12,PAPER),(.018,.06,(.3,.28,.22))],9,tr(.20+i*.075,-.19,.868)@rt('X',0)); [c.ball((.014,.013,.010),5,3,CN,tr(.20+i*.075+.013*math.cos(k*2.1),-.19+.013*math.sin(k*2.1),.985),kind=METAL) for k in range(3)]
    c.box((.16,-.06,.868),(.42,.20,.90),lin('8a6a44'),.004); [c.ball((.018,.016,.012),5,3,CN,tr(.20+.05*(i%5)+r.uniform(-.01,.01),-.02+.05*(i//5)+r.uniform(-.01,.01),.908),.1,i,kind=METAL) for i in range(14)]; c.tube([(-.02,-.10,1.012),(.10,-.24,1.03)],.004,5,STEEL,kind=METAL)
    PW,PD=.60,.46; Z1=1.92; [c.tube([(sx*.47,sy*.27,.86),(sx*.47,sy*.27,Z1+.10)],.012,6,STEEL,kind=METAL) for sx in(-1,1) for sy in(-1,1)]; ns=10; WH=lin('e8e2d2')
    for k in range(ns):                                                      # striped awning with a scalloped edge
        x0,x1=-PW+k*2*PW/ns,-PW+(k+1)*2*PW/ns; cl=RD2 if k%2==0 else WH; xm=(x0+x1)/2; dk=mixc(cl,(.12,.10,.08),.25); c.add([(x0,-PD,Z1),(x1,-PD,Z1),(x1,0,Z1+.20),(x0,0,Z1+.20),(x1,PD,Z1),(x0,PD,Z1)],[[0,1,2,3],[3,2,4,5]],[dk,dk,cl,cl,dk,dk],kind=CLOTH); c.add([(x0,-PD,Z1-.006),(x1,-PD,Z1-.006),(x1,0,Z1+.194),(x0,0,Z1+.194),(x1,PD,Z1-.006),(x0,PD,Z1-.006)],[[3,2,1,0],[5,4,2,3]],mixc(cl,(0,0,0),.25),kind=CLOTH)
        for sy in(-1,1): q=[(x0,Z1),(x0,Z1-.078),(xm-.03,Z1-.108),(xm+.03,Z1-.108),(x1,Z1-.078),(x1,Z1)]; b=[(x,sy*(PD+.002),z) for x,z in q]; c.add(b,[list(range(6)),list(range(6))[::-1]],[cl]*6,kind=CLOTH)
    for sx in(-1,1): q=[(sx*PW,-PD,Z1),(sx*PW,PD,Z1),(sx*PW,0,Z1+.2)]; c.add(q,[[0,1,2],[2,1,0]],RD2,kind=CLOTH)
    c.tube([(0,0,Z1+.19),(0,0,Z1-.10)],.003,4,BLK); c.lathe([(.012,0,BLK),(.012,.03,BLK)],8,tr(0,0,Z1-.13)); c.ball((.030,.030,.036),10,7,(1,.86,.50),tr(0,0,Z1-.16),mat='lamp'); c.lathe([(.10,-.02,lin('2a5a3a')),(.03,.03,lin('2a5a3a')),(.012,.035,lin('2a5a3a'))],12,tr(0,0,Z1-.125)); return c
# ---------------------------------------------------------------- write
def slim(path):
    """colours and normals to one byte, uv to two bytes a number: the file shrinks by a third and nobody can see it.
    Byte normals belong to KHR_mesh_quantization; Godot 4.8 reads them, but turns the file away if the extension is listed as required, so it is only listed as used"""
    b=open(path,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); D=b[28+n:]; A=j['accessors']; at={v:k for m in j['meshes'] for p in m['primitives'] for k,v in p['attributes'].items()}; part={}
    for i,a in enumerate(A):
        v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; ty=a['componentType']; k=c*{5126:4,5123:2,5125:4,5121:1}[ty]; d=D[o:o+k*a['count']]; kind=at.get(i)
        if kind=='COLOR_0': q=np.frombuffer(d,np.uint16)/65535 if ty==5123 else np.frombuffer(d,np.float32); d=np.round(np.clip(q,0,1)*255).astype(np.uint8).tobytes(); a.update(componentType=5121,normalized=True)
        elif kind=='NORMAL': q=np.frombuffer(d,np.float32).reshape(-1,3); q=np.concatenate([np.round(np.clip(q,-1,1)*127),np.zeros((len(q),1))],1).astype(np.int8); d=q.tobytes(); a.update(componentType=5120,normalized=True)
        elif kind=='TEXCOORD_0': d=np.round(np.clip(np.frombuffer(d,np.float32),0,1)*65535).astype(np.uint16).tobytes(); a.update(componentType=5123,normalized=True)
        if kind!='POSITION': a.pop('min',0); a.pop('max',0)
        else: a['min']=[round(q-5e-6,5) for q in a['min']]; a['max']=[round(q+5e-6,5) for q in a['max']]
        a.pop('byteOffset',0)
        w,q=part.setdefault(kind or 'index',(len(part),bytearray())); a.update(bufferView=w); len(q) and a.update(byteOffset=len(q)); q+=d; q+=b'\0'*(-len(q)%4)
    out=bytearray(); bv=[]
    for kind,(w,q) in part.items(): bv.append(dict(buffer=0,byteOffset=len(out),byteLength=len(q),target=34963 if kind=='index' else 34962)); kind=='index' or bv[-1].update(byteStride={'POSITION':12}.get(kind,4)); out+=q
    j['bufferViews']=bv; j['buffers']=[dict(byteLength=len(out))]; j['extensionsUsed']=sorted(set(j.get('extensionsUsed',[]))|{'KHR_mesh_quantization'}); j.pop('extensionsRequired',None); t=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode(); t+=b' '*(-len(t)%4); open(path,'wb').write(b'glTF'+struct.pack('<II',2,28+len(t)+len(out))+struct.pack('<I',len(t))+b'JSON'+t+struct.pack('<I',len(out))+b'BIN\0'+bytes(out))
if __name__=='__main__':
    OB=[]; info={}
    for n,f in MK.items():
        if ONLY and n not in ONLY: continue
        c=f(); o=c.done(); OB.append(o); V=np.array([tuple(v.co) for v in o.data.vertices]); d=V.max(0)-V.min(0); t=sum(len(p.vertices)-2 for p in o.data.polygons); info[n]=dict(size=[round(float(q),3) for q in d],tris=t,shift=[round(float(q),4) for q in c.sh],mats=[m.name for m in o.data.materials]); print('PROP',n,'%.3f x %.3f x %.3f'%tuple(d),t,'tris',flush=True)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in OB]; bpy.context.view_layer.objects.active=OB[0]
    bpy.ops.export_scene.gltf(filepath=OUT,use_selection=True,export_format='GLB',export_materials='EXPORT',export_image_format='NONE',export_yup=True,export_normals=True,export_vertex_color='ACTIVE',export_tangents=False); slim(OUT); print('TOTAL',len(OB),sum(q['tris'] for q in info.values()),'tris',os.path.getsize(OUT)//1024,'KB'); json.dump(info,open(OUT+'.json','w')) if OUT.startswith('/private') else None
