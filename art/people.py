"""Sculpts and rigs the cast. Blender units metres, facing -Y, feet at z=0. The looks of Ömer, Onur and Emre follow the video of 2006.
Heads are modelled in head units (HU) round the middle of the head and scaled by HS at the end; mouths are sculpted a little open, the game closes the jaw.
UV: x = what it is made of, y = 1 - height/2.  UV2 = place in the cloth or along the hair, in metres.
usage: blender -b -P art/people.py -- <name,name|all> [preview dir]"""
import bpy,sys,os,math,numpy as np
from mathutils import Vector,Matrix
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/art'); from sdf import *
A=sys.argv[sys.argv.index('--')+1:]
C=lambda h: np.array([((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in(0,2,4)])
SKIN,LIP,SHIRT,WOOL,CLOTH,KNIT,FAIR,PLAID,HAIR,LEATHER,TOOTH,METAL=.10,.16,.22,.26,.30,.33,.36,.39,.5,.7,.76,.9
F4=np.float32
UNI=dict(shirt='F1F0EC',tie='34508C',plaid=1)
CAST={
 # tall, long face, earphones, red T-shirt under the open collar, loose tie, shirt hanging out
 'onur':dict(UNI,leg=1.10,tor=1.05,w=.97,skin='E3B08C',hair='2A1D16',style='swept',out=1,rolled=1,loose=.030,tee='A3252A',phones=1,pants='43464F',shoe='B5261F',sneaker=1,face=dict(fw=.86,jaw=.92,long=1.10,cheek=.7,nose=1.10,nw=.92,hump=.0035,brow=1.05,lip=.92,eye=.96,stub=.22)),
 # rectangular black glasses, tousled hair, thick brows, big watch, sleeves rolled up
 'omer':dict(UNI,leg=1.03,tor=1.0,w=.92,skin='E9BD9B',hair='261A15',style='tousled',out=1,rolled=1,watch=1,glasses=1,pants='4B505C',shoe='2A211D',face=dict(fw=.88,jaw=.90,long=1.03,cheek=.85,nose=1.12,nw=1.02,hump=.0045,brow=1.45,lip=1.22,eye=1.0,stub=.16)),
 # fuller face, thick side-swept hair, patterned cardigan worn open
 'emre':dict(UNI,leg=1.04,tor=1.02,w=1.03,skin='DDAA84',hair='1E1512',style='side',out=1,cardigan='2B3148',fair=1,pants='353945',shoe='26262A',tie='5A7CB4',face=dict(fw=.94,jaw=1.03,long=.98,cheek=1.25,nose=1.0,nw=1.05,brow=1.35,lip=1.10,eye=1.04,stub=.14)),
 'cafer':dict(leg=1.08,tor=1.10,w=1.06,skin='DDA684',hair='E9E6E0',brow='4A4038',style='bald',glasses=1,rim='C9A24E',shirt='E6EDF0',tie='8C5A24',pants='4A4238',shoe='3A2418',jacket='7C6A54',tweed=1,vest='2A2622',belly=.014,old=1,face=dict(fw=.93,jaw=1.0,long=1.03,cheek=.95,nose=1.22,nw=1.16,hump=.004,brow=1.25,lip=.80,eye=.92,stub=.10,age=1)),
 'kantinci':dict(leg=1.02,tor=1.08,w=1.20,skin='D79C76',hair='2A2320',style='cap',stache=1,shirt='9DB6CC',rolled=1,pants='3C4454',shoe='2A2624',apron='ECE8DD',belly=.055,old=1,face=dict(fw=1.0,jaw=1.10,long=.97,cheek=1.35,nose=1.18,nw=1.25,brow=1.4,lip=.9,eye=.92,stub=.34,age=.7)),
 'sedat':dict(leg=1.12,tor=1.06,w=.99,skin='CF9872',hair='2B2624',grey=1,style='parted',stache=1,shirt='DDD6C2',tie='6A4A1E',pants='544B3D',shoe='3A2A1E',cardigan='41594A',old=1,face=dict(fw=.90,jaw=.96,long=1.08,cheek=.75,nose=1.25,nw=1.05,hump=.005,brow=1.35,lip=.85,eye=.94,stub=.24,age=.8)),
 'guzin':dict(leg=1.02,tor=1.0,w=.93,skin='E8BB9A',hair='4A2A20',style='scarf',scarf='B793AC',glasses=1,rim='6B3A3A',shirt='EFE5D5',pants='3B2F3F',shoe='4A2028',jacket='6E3450',girl=1,face=dict(fw=.88,jaw=.86,long=1.0,cheek=1.05,nose=.95,nw=.92,brow=.85,lip=1.0,eye=1.05,age=.35)),
 'hazal':dict(UNI,leg=.98,tor=.96,w=.88,skin='EBBE9C',hair='4A2C1C',style='long',pants='43464F',shoe='26262A',cardigan='2B3148',girl=1,face=dict(fw=.86,jaw=.82,long=.97,cheek=1.05,nose=.86,nw=.86,brow=.80,lip=1.12,eye=1.14)),
 'recep':dict(UNI,leg=.96,tor=.97,w=1.0,skin='E0AC86',hair='5A3B22',style='gel',vee='2B3148',pants='4B505C',shoe='26406A',sneaker=1,face=dict(fw=.92,jaw=.98,long=.95,cheek=1.1,nose=.95,nw=1.05,brow=1.0,lip=1.0,eye=1.02,stub=.05)),
 'burak':dict(UNI,leg=1.01,tor=1.0,w=1.05,skin='C28A66',hair='17110F',style='crop',glasses=1,rim='5A5E66',vee='2B3148',pants='43464F',shoe='2F6A44',sneaker=1,face=dict(fw=.93,jaw=1.02,long=1.0,cheek=1.05,nose=1.05,nw=1.15,brow=1.3,lip=1.2,eye=1.0,stub=.18)),
 'kiz':dict(UNI,leg=.96,tor=.95,w=.88,skin='DBA780',hair='17120F',style='long',pants='43464F',shoe='4A4A52',girl=1,vee='2B3148',face=dict(fw=.88,jaw=.84,long=.96,cheek=1.1,nose=.88,nw=.9,brow=.9,lip=1.1,eye=1.12)),
 'oglan':dict(UNI,leg=1.06,tor=1.03,w=1.08,skin='E8BC98',hair='8A6234',style='tousled',pants='4B505C',shoe='2A2A30',cardigan='2B3148',face=dict(fw=.94,jaw=1.0,long=1.0,cheek=1.0,nose=1.0,nw=1.0,brow=1.0,lip=1.0,eye=1.0,stub=.05)),
 # grown women who walk by on the avenue
 'w1':dict(leg=1.08,tor=1.0,w=.90,skin='E6B793',hair='1C1410',style='long',waves=1,rings=1,shirt='0E5B49',gown=1,sash='D9B45C',beads='E6C46A',bag='D9B45C',pants='241C1C',shoe='C9A24C',lid='2F6B57',lips='B03A34'),
 'w2':dict(leg=1.03,tor=1.0,w=.93,skin='EDC5A5',hair='7E3A1C',style='curly',glasses=1,rim='C9A24E',rings=1,shirt='22336B',gown=1,glit=1,beads='F2EEE6',bag='C9CCD6',pants='1C1C28',shoe='22284A',jacket='E6DDCD',lid='8A6A9A',lips='B4584C'),
 'w3':dict(leg=1.06,tor=1.02,w=.93,skin='E1B08B',hair='2A1A14',style='scarf',scarf='E3CDB8',shirt='7C2B49',gown=1,sash='D9B45C',bag='D9B45C',pants='2A1A22',shoe='7C2B49',jacket='5E1F38',lid='A5705E',lips='A84A4C'),
 'w4':dict(leg=1.07,tor=1.0,w=.90,skin='D69F77',hair='15110F',style='bun',rings=1,shirt='B01C2E',gown=1,sash='1E1A1C',beads='F2EEE6',bag='1E1A1C',pants='1C1718',shoe='1E1A1C',lid='6E4A3A',lips='9C1C28'),
 'w5':dict(leg=1.05,tor=1.0,w=.90,skin='EEC7AA',hair='A87A42',style='bob',waves=1,rings=1,shirt='3F66B4',gown=1,glit=1,sash='C9CCD6',beads='E8ECF4',bag='C9CCD6',pants='26304A',shoe='C9CCD6',lid='6F8FC0',lips='BE5260'),
 'w6':dict(leg=1.12,tor=1.02,w=.92,skin='DFAE89',hair='3A2016',style='pony',rings=1,shirt='F4EDE0',beads='E6C46A',pants='6E1A2E',shoe='2A1C1A',jacket='7C1E34',bag='2A1C1A',lid='8A5A4A',lips='A2242C'),
}
for i,w_ in enumerate(('w1','w2','w3','w4','w5','w6')): CAST[w_].update(girl=1,adult=1,face=dict(fw=.88+.01*(i%3),jaw=.84+.02*(i%2),long=1.02-.01*(i%3),cheek=.95+.08*(i%2),nose=.88+.03*(i%3),nw=.88,brow=.85,lip=1.25,eye=1.10))
SKIRT=['hips','shinL','shinR','thighL','thighR']; HS=.84
def st(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def smax(a,b,k): return -smin(-a,-b,k)
class Part:
    """vertices, faces, colour + shade, material kind, bone weights, and the pattern place of every face corner"""
    def __init__(s): s.V=[];s.F=[];s.C=[];s.K=[];s.W=[];s.U=[];s.n=0
    def add(s,v,f,col,kind,_=None,ao=None,pat=None,wrap=None,w=None,back=False):
        v=np.asarray(v,float)
        if not len(v): return
        col=np.broadcast_to(col,(len(v),3)); s.V.append(v); s.F+=[[int(i)+s.n for i in q] for q in f]; s.C.append(np.concatenate([col,(np.ones(len(v)) if ao is None else np.asarray(ao))[:,None]],1)); s.K+=list(np.broadcast_to(kind,(len(v),))); s.W.append(w); s.n+=len(v)
        P=np.stack([v[:,0],v[:,2]],1) if pat is None else np.asarray(pat,float)
        for q in f:
            u=P[list(q)].copy()
            if wrap: d=u[:,0]-u[0,0]; u[:,0]-=np.round(d/wrap)*wrap
            if back and v[list(q),1].mean()>0: u[:,0]+=3       # the back of a shirt has no buttons
            s.U+=u.tolist()
Q=float(os.environ.get("Q",".6")); QF=float(os.environ.get("QF",".8"))   # how fine: skinning is what costs a phone most
def mesh_of(vol,tris,keep=None):
    """surface of a volume, thinned out to so many triangles; keep(p) = 0..1 where the detail must stay"""
    p,f=vol.mesh()
    if len(p)==0: return np.zeros((0,3)),[]
    me=bpy.data.meshes.new('t'); me.from_pydata(p.tolist(),[],f); o=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o; n=sum(len(q)-2 for q in f); md=o.modifiers.new('d','DECIMATE'); md.ratio=min(1,tris*(Q if keep is None else QF)/n)
    if keep is not None:
        g=o.vertex_groups.new(name='k'); k=np.clip(1-keep(p),0,1)
        for q in np.unique(np.round(k,2)): g.add(np.nonzero(np.round(k,2)==q)[0].tolist(),float(q),'REPLACE')
        md.vertex_group='k'; md.vertex_group_factor=2.0
    bpy.ops.object.modifier_apply(modifier='d'); v=np.array([q.co[:] for q in o.data.vertices]); f=[list(q.vertices) for q in o.data.polygons]; bpy.data.objects.remove(o); return v,f
def grad(vol,p,e): n=np.stack([vol.sample(p+np.eye(3)[a]*e)-vol.sample(p-np.eye(3)[a]*e) for a in range(3)],1); return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def shade(vol,p,n,es,k=.6,lo=.25,g=.6):
    a=np.ones(len(p))
    for e in es: a*=np.clip(vol.sample(p+n*e)/e*k+(1.05-k),lo,1)**g
    return a
def tube(path,r,m=6):
    path=np.asarray(path,float); T=np.gradient(path,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); v=[];ref=np.array([.3,1,.2])
    for p,t in zip(path,T): a=np.cross(t,ref); a/=np.linalg.norm(a); b=np.cross(t,a); v+=[p+r*(math.cos(q)*a+math.sin(q)*b) for q in np.linspace(0,2*np.pi,m+1)[:-1]]
    return np.array(v),[[i*m+k,i*m+(k+1)%m,(i+1)*m+(k+1)%m,(i+1)*m+k] for i in range(len(path)-1) for k in range(m)]
def curve(pts,n):
    """smooth line through points"""
    p=np.asarray(pts,float); p=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]; m=len(p)-3
    for t in np.linspace(0,m-1e-6,n): i=int(t); u=t-i; a,b,c_,d=p[i:i+4]; o.append(.5*((2*b)+(-a+c_)*u+(2*a-5*b+4*c_-d)*u*u+(-a+3*b-3*c_+d)*u**3))
    return np.array(o)
def build(name):
    c=CAST[name]; L=c['leg']; T_=c['tor']; w=c['w']; rng=np.random.default_rng(sum(map(ord,name))); girl=c.get('girl'); adult=c.get('adult'); fc=c['face']; top=c.get('cardigan') or c.get('jacket')
    zh=.80*L; zk=.44*L; za=.085; zc=zh+.29*T_; zn=zh+.455*T_; HC=np.array([0,-.012,zn+.170]); sh=np.array([.150*w,.005,zh+.405*T_]); an=math.radians(38); dr=np.array([math.sin(an),0,-math.cos(an)]); el=sh+dr*.235*T_; wr=el+dr*.215*T_; hx=.082*w; Nn=np.array([math.cos(an),0,math.sin(an)]); ha=.94 if girl else 1.0
    sx=fc['fw']/.9; lg=fc['long']; er=.0222*fc['eye']; EY=np.array([.0392*sx,-.0800,.0]); hp=lambda p: HC+np.asarray(p,float)*HS; zm=-.0785
    J={'hips':((0,0,zh),(0,0,zh+.10)),'spine':((0,0,zh+.10),(0,0,zh+.25*T_)),'chest':((0,0,zh+.25*T_),(0,0,zn)),'neck':((0,.005,zn),(0,0,zn+.075)),'head':((0,.004,zn+.075),(0,0,zn+.34)),'jaw':(tuple(hp((0,-.004,-.034))),tuple(hp((0,-.10,-.10))))}
    for s,n in((1,'L'),(-1,'R')):
        m=lambda p:(s*p[0],p[1],p[2]); J['shld'+n]=((s*.028,.0,sh[2]+.012),m(sh)); J['uarm'+n]=(m(sh),m(el)); J['farm'+n]=(m(el),m(wr)); J['hand'+n]=(m(wr),m(wr+dr*.07)); f0=wr+dr*.088*ha; J['fing'+n]=(m(f0),m(f0+dr*.04)); J['fing2'+n]=(m(f0+dr*.040*ha),m(f0+dr*.08)); t0=wr+dr*.030*ha+np.array([0,-.030,0]); J['thumb'+n]=(m(t0),m(t0+dr*.05+np.array([0,-.02,0])))
        J['thigh'+n]=((s*hx,0,zh-.02),(s*hx,-.005,zk)); J['shin'+n]=((s*hx,-.005,zk),(s*hx,.015,za)); J['foot'+n]=((s*hx,.015,za),(s*hx,-.09,.03)); J['toe'+n]=((s*hx,-.092,.022),(s*hx,-.15,.02))
        J['lid'+n]=(tuple(hp((s*EY[0],EY[1],EY[2]))),tuple(hp((s*EY[0],EY[1]-.03,EY[2])))); J['brow'+n]=(tuple(hp((s*EY[0],-.105,.030))),tuple(hp((s*EY[0],-.13,.030)))); J['mc'+n]=(tuple(hp((s*.027*sx,-.100,zm*lg))),tuple(hp((s*.03*sx,-.12,zm*lg))))
    par={'hips':None,'spine':'hips','chest':'spine','neck':'chest','head':'neck','jaw':'head'}
    for n in 'LR': par.update({'shld'+n:'chest','uarm'+n:'shld'+n,'farm'+n:'uarm'+n,'hand'+n:'farm'+n,'fing'+n:'hand'+n,'fing2'+n:'fing'+n,'thumb'+n:'hand'+n,'thigh'+n:'hips','shin'+n:'thigh'+n,'foot'+n:'shin'+n,'toe'+n:'foot'+n,'lid'+n:'head','brow'+n:'head','mc'+n:'head'})
    bones=list(J); bi={b:i for i,b in enumerate(bones)}; P_=Part(); skin=C(c['skin']); hairc=C(c['hair'])
    # ================= how the parts follow the bones
    def Wm(p,**k):
        W=np.zeros((len(p),len(bones)))
        for b,v in k.items(): W[:,bi[b]]=v
        return W
    only=lambda b: (lambda p: Wm(p,**{b:1.}))
    along=lambda p,s: (s*p[:,0]-sh[0])*dr[0]+(p[:,2]-sh[2])*dr[2]
    def w_body(p):
        x,z=p[:,0],p[:,2]; a1=st(zh+.03,zh+.17*T_,z); a2=st(zh+.16*T_,zh+.33*T_,z); W=Wm(p,hips=1-a1,spine=a1*(1-a2),chest=a1*a2)
        for s,n in((1,'L'),(-1,'R')):
            sxx=s*x; t=along(p,s); perp=np.abs((sxx-sh[0])*Nn[0]+(z-sh[2])*Nn[2]); k=st(.035,.135,sxx)*st(zn-.20,zn-.07,z)*.62; W[:,bi['shld'+n]]=W[:,bi['chest']]*k; W[:,bi['chest']]*=1-k
            lat=st(-.045,.055,t)*(sxx>sh[0]*.45)*np.where((sxx<sh[0]+.02)&(perp>.075),0,1)*st(.10,.065,perp); fo=st(.235*T_-.036,.235*T_+.036,t); W*=(1-lat)[:,None]; W[:,bi['uarm'+n]]+=lat*(1-fo); W[:,bi['farm'+n]]+=lat*fo
            # the hem over the thighs
            if n=='L': l_=st(-.07,.07,x); lo_=st(zh+.02,zh-.13,z)*.72*(1-st(.20,.26,np.abs(x))); q=W[:,bi['hips']]*lo_; W[:,bi['hips']]-=q; W[:,bi['thighL']]+=q*l_; W[:,bi['thighR']]+=q*(1-l_)
        return W
    def w_legs(p):
        x,z=p[:,0],p[:,2]; up=st(zh-.13,zh-.005,z); k_=st(zk+.055,zk-.055,z); l_=(x>=0)*1.; return Wm(p,hips=up,thighL=l_*(1-up)*(1-k_),shinL=l_*(1-up)*k_,thighR=(1-l_)*(1-up)*(1-k_),shinR=(1-l_)*(1-up)*k_)
    def w_skirt(p):
        x,z=p[:,0],p[:,2]; up=st(zh-.16,zh+.03,z); l_=st(-.13,.13,x); k_=.8*st(zk+.12,zk-.16,z); return Wm(p,hips=up,thighL=l_*(1-up)*(1-k_),shinL=l_*(1-up)*k_,thighR=(1-l_)*(1-up)*(1-k_),shinR=(1-l_)*(1-up)*k_)
    def w_hand(p,s,n):
        d=np.stack([s*p[:,0],p[:,1],p[:,2]],1)-wr; t=d@dr; k1=st(-.018,.016,t); th=st(-.030,-.036,p[:,1]+.10*np.clip(t-.03,0,.05))*st(.014,.034,t)*(t<.105*ha); f1=st(.078*ha,.098*ha,t)*(1-th); f2=st(.119*ha,.135*ha,t)*(1-th); e=st(-.18*T_,-.25*T_,t); return Wm(p,**{'uarm'+n:e*.6,'farm'+n:(1-k1)*(1-e*.6),'hand'+n:k1*(1-th)*(1-f1),'thumb'+n:k1*th,'fing'+n:k1*(1-th)*f1*(1-f2),'fing2'+n:k1*(1-th)*f1*f2})
    def w_foot(n): return lambda p: (lambda k: Wm(p,**{'foot'+n:1-k,'toe'+n:k}))(st(-.078,-.106,p[:,1]))
    def w_head(l):
        """l in head units"""
        x,y,z=np.abs(l[:,0])/sx,l[:,1],np.where(l[:,2]<0,l[:,2]/lg,l[:,2]); k=st(-.215,-.105,z+.35*np.clip(y,0,.1)); b=.0009+.60*np.clip(x-.0285,0,.06); zl=zm-.0002; j=st(zl+b,zl-b,z)*st(.034,-.012,y)*st(-.170,-.132,z); j=np.where(z>zl+.03,0,j); W=Wm(l,neck=1-k,head=k)
        for s,n in((1,'L'),(-1,'R')): g=np.exp(-((l[:,0]*s/sx-.0305)/.0125)**2-((z-zm)/.0145)**2)*st(-.05,-.085,y)*.85; W*=(1-g)[:,None]; W[:,bi['mc'+n]]+=g
        q=W[:,bi['head']]*j; W[:,bi['head']]-=q; W[:,bi['jaw']]+=q; q=W[:,bi['neck']]*j*.6; W[:,bi['neck']]-=q; W[:,bi['jaw']]+=q; return W
    # ================= body volumes (shared grid so shells can be cut from each other)
    lo=(-.60,-.25,-.01); hi=(.60,.25,zn+.09); h=.0068; g=lambda:Vol(lo,hi,h); v=g(); P=v.P; X,Y,Z=P; AX=np.abs(X); M=(AX,Y,Z); b=c.get('belly',0); fr_=(Y<0)
    fold=lambda k,a: a*(fbm(X*k+3,Y*k,Z*k*1.7+5,2)-.47)
    # creases hang from the shoulders, gather at the waist and at the inside of the elbow
    ridge=lambda u: 1-2*np.abs(u-np.floor(u)-.5)
    torso=ecap(P,(0,.0,zh-.035),(0,.0,zc+.02),(.124 if girl else .128)*w,(.136 if girl else .144)*w,.74); torso=smin(torso,ell(P,(0,.0,zc+.035),(.168*w,.106,.12)),.05); torso=smin(torso,cap(M,(.03,.005,zn-.040),sh+np.array([-.014,0,-.006]),.048,.051),.045)
    if adult or girl: torso=smin(torso,ell(P,(0,-.062,zc+.010),(.108*w,.050,.050)),.05)
    if b: torso=smin(torso,ell(P,(0,-.045,zh+.115),(.125*w,.085+b,.135)),.06)
    torsoF=torso; torso=np.maximum(torso,-(Z-(zh-.045))); at_=(AX-sh[0])*dr[0]+(Z-sh[2])*dr[2]; aw=.92 if girl else 1.; arm=cap(M,sh,el,.0525*aw,.045*aw); arm=smin(arm,cap(M,el,wr-dr*.012,.047*aw,.037*aw),.012); wr_t=np.clip(at_/(.45*T_),0,1.2); ang=np.arctan2(Y,(AX-sh[0])*Nn[0]+(Z-sh[2])*Nn[2])
    arm=arm+.0052*np.sin(wr_t*40+2.2*np.sin(ang)+3*Y/.05)*np.exp(-((wr_t-.52)/.13)**2)+.0028*np.sin(wr_t*58+ang*1.5)*np.exp(-((wr_t-.22)/.12)**2)
    neckhole=cap(P,(0,-.010,zn-.02),(0,-.012,zn+.10),.049,.051)
    drape=.0040*np.sin(X*62+9*np.sin(Z*9))*np.clip((zc-Z)/.2,0,1)*st(zh-.2,zh+.06,Z)+.0050*np.sin((AX*.85+Z)*44+1.5*np.sin(X*20))*np.exp(-((Z-(sh[2]-.10))/.07)**2)*np.exp(-((AX-.115)/.05)**2)
    base=smin(torso,arm,.035)+fold(15,.012)*np.clip((zn-.06-Z)/.1,0,1)+drape
    if c.get('out'):
        # the shirt hangs over the trousers: longer in front and behind than at the sides
        hem0=zh-.100+.030*np.clip(AX/.13,0,1)**2; skirt_=ecap(P,(0,.002,zh-.16),(0,.0,zh+.12),.176*w,.150*w,.80)+.0045*np.sin(np.arctan2(X,Y)*9+Z*14)*st(zh+.10,zh-.06,Z); base=smin(np.maximum(torsoF+.004,-(Z-(zh-.14))),np.maximum(skirt_,Z-(zh+.10)),.04); base=np.maximum(smin(base,arm,.035)+fold(15,.012)*np.clip((zn-.06-Z)/.1,0,1)+drape,-(Z-hem0))
    vz=zh+(.17 if c.get('cardigan') else .13); vee=(AX-np.clip((Z-vz)*.27,0,.085))
    if c.get('fair'): vz=zh-.2; vee=AX-(.034+.018*np.sin(Z*7+1)+.030*st(zn-.25,zn-.05,Z))
    lo_=c.get('loose',0); shirt=smax(base,-neckhole,.004); vcut=None
    if lo_ or c.get('vee') or c.get('fair') or c['style'] in('tousled','gel'): vd=.055+lo_*1.6; vcut=np.where(fr_,AX-np.clip((Z-(zn-vd))*.42,0,.05),1.); shirt=smax(shirt,-vcut,.003)
    if c.get('rolled'): rt=.262*T_; shirt=np.maximum(shirt,np.where(AX>sh[0]+.03,at_-rt,-1.)); roll=np.maximum(cap(M,el+dr*(rt-.235*T_-.034),el+dr*(rt-.235*T_+.004),.0535*aw,.0520*aw)+.0022*np.sin(at_*230+ang*2),-cap(M,el-dr*.05,el+dr*.10,.0445*aw,.0425*aw)); shirt=np.minimum(shirt,np.maximum(np.maximum(roll,at_-rt-.004),rt-.036-at_)); shirt=np.maximum(shirt,np.where(AX>sh[0]+.03,-(cap(M,el+dr*.012,el+dr*.10,.0435*aw,.042*aw)),-1.))
    legs=smin(cap(M,(hx,0,zh-.02),(hx,-.005,zk),.079*w**.5*(.95 if girl else 1),.060),cap(M,(hx,-.005,zk),(hx,.015,za-.02),.062,.062),.02); pel=ell(P,(0,.0,zh-.0),(.140*w,.104,.10)); pants=smin(legs,pel,.04)
    if b: pants=smin(pants,ell(P,(0,-.03,zh+.04),(.12*w,.08+b*.8,.10)),.05)
    beltv=np.maximum(np.maximum(smin(pants,torso,.01)-.0065,-(Z-(zh-.014))),Z-(zh+.020)); la=np.arctan2(Y,AX-hx)
    pants=pants+.0048*np.sin(Z*64+X*30+2*np.cos(la))*np.exp(-((Z-zk+.01)/.075)**2)+.0060*np.sin(Z*88+1+1.4*np.sin(la))*np.exp(-((Z-za-.035)/.055)**2)+.0040*np.sin((Z-AX)*70)*np.exp(-((Z-zh+.09)/.05)**2)*fr_+fold(13,.008)-.0026*np.exp(-((AX-hx)/.006)**2)*fr_*st(zh-.10,zh-.2,Z)
    pants=np.maximum(pants,np.maximum(-(Z-(za-.030-.012*(Y>.02))),Z-(zh+(.02 if not top and not c.get('out') else -.022)))); pants=np.maximum(pants,-(AX-.006*np.clip((zh-.09-Z)/.03,0,1)))
    aov=g(); aov.d=np.array(np.broadcast_to(np.minimum(smin(smin(torso,arm,.035),pants,.01),cap(P,(0,-.01,zn+.09),(0,-.01,zn+.30),.09)),aov.shape),F4)
    def emit(d,col,kind,wf,tris,extra=None,under=None,deep=.016,pat=None,back=True,wrap=None,keep=None):
        q=g(); q.d=np.array(np.broadcast_to(d,q.shape),F4); p,f=mesh_of(q,tris,keep)
        if under is not None and len(p):
            u=g(); u.d=np.array(np.broadcast_to(under,u.shape),F4); hid=u.sample(p)<-deep; f=[t for t in f if not all(hid[k] for k in t)]; used=sorted({int(k) for t in f for k in t}); at={k:i for i,k in enumerate(used)}; p=p[used]; f=[[at[int(k)] for k in t] for t in f]
        if not len(p): return
        n=grad(q,p,h); ao=shade(aov,p,n,(.02,.05,.10)); a2=shade(q,p,n,(.012,.028),.45,.45,.8); ao=ao*a2; col=np.tile(col,(len(p),1)); kind=np.full(len(p),kind)
        if extra:
            r=extra(p,col); col,kind=r if isinstance(r,tuple) else (r,kind)
        u=np.stack([p[:,0],p[:,2]-zh],1) if pat is None else pat(p); P_.add(p,f,col,kind,None,ao,u,wrap,wf(p),back)
    sh_c=C(c['shirt']); glit=(lambda p,col: col*(1+.7*(np.random.default_rng(4).random(len(p))**6))[:,None]) if c.get('glit') else None; sk_=SHIRT if not c.get('gown') else CLOTH
    v_=None
    if c.get('vee'):
        zv=zn-.150; vv=np.where(fr_,AX-np.clip((Z-zv)*.50,0,.085),1.); vb=torsoF+fold(15,.010)+drape*.8-.0135; v_=np.maximum(np.maximum(np.maximum(vb,-vv),-smin(neckhole-.010,cap(P,(0,-.01,zn-.03),(0,-.01,zn+.1),.062,.062),.01)),np.maximum(-(Z-(zh-.05)),-1.)); v_=smax(v_,AX-sh[0]+.004-1.2*np.clip(sh[2]-.070-Z,0,1),.018)
        shirt=np.maximum(shirt+.014*np.clip((-.001-v_)/.006,0,1),-(Z-(zh-.004)))
    if not top: emit(shirt,sh_c,sk_,w_body,3400,glit,under=v_,deep=.012)
    # what shows in the open collar: skin, or Onur's red T-shirt
    if vcut is not None: chest_=smin(torso+.010,cap(P,(0,-.010,zn-.05),(0,-.012,zn+.05),.047,.047),.02); emit(np.maximum(np.maximum(chest_,Y+.01),np.maximum(np.maximum(-(Z-(zn-.155)),AX-.085),vcut-.016)),skin,SKIN,w_body,360,back=False)
    if c.get('tee'): emit(np.maximum(np.maximum(np.maximum(smin(torso+.005,cap(P,(0,-.008,zn-.05),(0,-.010,zn+.0),.054,.052),.02),-smin(neckhole-.004,ell(P,(0,-.07,zn-.012),(.046,.05,.046)),.01)),Y-.03),np.maximum(np.maximum(-(Z-(zn-.19)),AX-.095),vcut-.018)),C(c['tee']),CLOTH,w_body,520,back=False)
    if c.get('gown'):
        emit(np.maximum(cap(M,(hx,-.005,zk),(hx,.015,za-.02),.046,.036),Z-zk),C(c['pants']),CLOTH,w_legs,500)
        t=np.clip((zh+.06-Z)/(zh-.02),0,1); rx=.134*w+.074*t**1.15; ry=.104*w+.066*t**1.1; A_=np.arctan2(X/rx,Y/ry); e=(np.sqrt((X/rx)**2+(Y/ry)**2)-1)*np.minimum(rx,ry)+.0085*t*np.sin(A_*11+Z*3); sk=np.maximum(np.maximum(e,Z-zh-.055),.060-Z); sk=smin(sk,np.maximum(torso,Z-zh-.06),.02); emit(sk,sh_c,CLOTH,w_skirt,1700,glit)
    else: emit(pants,C(c['pants']),WOOL,w_legs,2600)
    if not top and not c.get('gown') and not c.get('out') and not c.get('vee') and not c.get('apron'):
        emit(beltv,C('2A2020'),LEATHER,only('hips'),360); P_.add([(a*.021,-.105*max(w,1)-.02-b*.9+(.012 if k else 0),zh+.003+q*.016) for k in(0,1) for a,q in((-1,-1),(1,-1),(1,1),(-1,1))],[[0,1,2,3],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]],C('C8B070'),METAL,None,w=only('hips')(np.zeros((8,3))))
    zb=zn-.155*T_          # height of the knitted band on the chest
    def knitpat(p):
        a=np.arctan2(p[:,0],-p[:,1])*.150; t=np.where(p[:,0]>0,along(p,1),along(p,-1)); arm_=np.abs(p[:,0])>sh[0]+.022; Nq=(np.abs(p[:,0])-sh[0])*Nn[0]+(p[:,2]-sh[2])*Nn[2]; return np.stack([np.where(arm_,np.arctan2(p[:,1],Nq)*.050,a),np.where(arm_,.115*T_-t,p[:,2]-zb)],1)
    if top:
        tc=C(top); kn=KNIT if c.get('cardigan') else CLOTH; jac=smax(base-.0105,-np.where(Y<.02,np.maximum(vee,-(Z-vz)),1.).astype(F4),.003); jac=smax(jac,-(neckhole-.006),.004); hem=zh-(.075 if c.get('cardigan') else .10)
        jac=smin(jac,np.maximum(np.maximum(ecap(P,(0,0,zh-.14),(0,0,zh+.05),.143*w+b*.4,.141*w+b*.5,.80),-np.where(Y<.02,np.maximum(vee,-(Z-vz)),1.)),-(Z-hem)),.02); jac=np.maximum(jac,-(Z-hem))
        if c.get('rolled') is None: jac=np.minimum(jac,np.maximum(np.maximum(cap(M,el,wr-dr*.006,.050*aw,.0445*aw),-(at_-.38*T_)),at_-.445*T_))
        slit=np.maximum(AX-.0018,Y); jac=smax(jac,-np.maximum(slit,Z-vz-.02),.002) if not c.get('fair') else jac
        def tcol(p,col):
            a=np.abs(p[:,0]); z=p[:,2]; k=np.full(len(p),kn); e=np.abs(a-(np.clip((z-vz)*.27,0,.085) if not c.get('fair') else .034+.018*np.sin(z*7+1)+.030*st(zn-.25,zn-.05,z))); rib=(p[:,1]<0)&(e<.016)&(z>vz-.01)&(a<.13); rib|=(p[:,1]<0)&(a<.014)&(z<=vz); rib|=z<hem+.035; t=np.maximum(along(p,1),along(p,-1))/(.45*T_); rib|=(t>.88)&(a>sh[0]+.03); col=col.copy(); col[rib]*=(.70 if c.get('cardigan') else .8)
            if c.get('fair'): k[~rib]=FAIR
            return col,k
        emit(jac,tc,kn,w_body,3400,tcol,pat=knitpat if c.get('cardigan') else None,wrap=.3*np.pi if c.get('cardigan') else None,back=not c.get('cardigan')); emit(shirt+.013*np.clip((-.001-jac)/.008,0,1),sh_c,SHIRT,w_body,2000,under=jac)
        if c.get('vest'): zv=vz+.125; vee2=np.where(Y<.02,AX-np.clip((Z-zv)*.40,0,.085),1.); vest=np.maximum(np.maximum(base-.0060,-vee2),np.maximum(-neckhole,-(Z-zh+.03))); emit(vest+.010*np.clip((-.001-jac)/.008,0,1),C(c['vest']),KNIT,w_body,1300,under=jac,deep=.006)
    if c.get('vee'):
        # the school pullover: sleeveless, white stripes along the V
        def vcol(p,col):
            col=col.copy(); e=np.abs(p[:,0])-np.clip((p[:,2]-zv)*.50,0,.085); fr=p[:,1]<0; col[fr&(e>.010)&(e<.022)&(p[:,2]>zv-.035)]=C('D8D9DC'); col[(p[:,2]<zh+.012)]*=.7; return col
        emit(v_,C(c['vee']),KNIT,w_body,2400,vcol,keep=lambda p: np.where((p[:,1]<0)&(p[:,2]>zv-.04)&(np.abs(p[:,0])<.12),1.,.4))
    if c.get('apron'): emit(np.maximum(np.minimum(base,pants)-.012,np.maximum(np.maximum(AX-.115-.02*np.clip((zh+.1-Z)/.1,0,1),Y+.01),np.maximum(-(Z-(zk+.03)),Z-(zc+.045)))),C(c['apron']),CLOTH,lambda p: np.where((p[:,2]>zh-.04)[:,None],w_body(p),w_legs(p)),900)
    # collar + tie, cut from shells round the shirt
    op=.006+lo_*.55+(.010 if c.get('out') else 0); czl=zn+.028-.20*np.clip(-Y,0,.08); colr=np.maximum(cap(P,(0,-.012,zn-.06),(0,-.012,zn+.05),.073+op*.4,.0600),-cap(P,(0,-.010,zn-.07),(0,-.012,zn+.06),.0545+op*.4,.0525)); colr=np.maximum(colr,np.maximum(Z-czl,-(Z-(zn-.016-.50*np.clip(-Y-.01,0,.07)+.50*np.clip(AX-.02,0,.05))))); colr=np.maximum(colr,np.where(Y<0,(-(AX-.0035-op-(.42+lo_*3)*np.clip(zn+.012-Z,0,.1))),-1.))
    if not c.get('gown'): emit(colr,sh_c*.99,SHIRT,lambda p: Wm(p,chest=.85,neck=.15),900,pat=lambda p: np.stack([p[:,0]+.6,p[:,2]],1),back=False)
    if c.get('sash') and not top: zs=zh+.115; emit(np.maximum(np.maximum(base-.007,np.abs(Z-zs)-.014),AX-.17),C(c['sash']),METAL if c['sash']!='1E1A1C' else CLOTH,w_body,420)
    def sit_on(vol,x,z,off,y0=-.24):
        """the point in front of a surface"""
        y=y0
        for _ in range(90): y+=min(max((float(vol.sample(np.array([[x,y,z]]))[0])-off)*.8,-.01),.02)
        return np.array([x,y,z])
    bs=g(); outer=np.minimum(base,smin(base,cap(P,(0,-.010,zn-.05),(0,-.012,zn+.06),.056,.052),.02)); outer=np.minimum(outer,jac) if top else outer; bs.d=np.array(np.broadcast_to(outer,bs.shape),F4)
    if c.get('beads') and c['style']!='scarf':
        ring=[]
        for a in np.linspace(0,2*np.pi,61):
            f_=max(0,math.cos(a)); o=np.array([.070*math.sin(a),-(.066+.022*f_)*math.cos(a),zn+.06])
            for _ in range(80): o[2]-=max(-.01,min(.01,(float(bs.sample(o[None])[0])-.004)*.7))
            ring.append(o)
        for k in range(0,60,2):
            u=np.linspace(0,2*np.pi,7)[:-1]; pr=ring[k]; q_=[pr+np.array([0,0,.0056])]+[pr+.0056*np.array([math.cos(t)*math.sin(h_),math.sin(t)*math.sin(h_),math.cos(h_)]) for h_ in(1.05,2.1) for t in u]+[pr-np.array([0,0,.0056])]; P_.add(q_,[[0,1+i,1+(i+1)%6] for i in range(6)]+[[1+i,7+i,7+(i+1)%6,1+(i+1)%6] for i in range(6)]+[[13,7+(i+1)%6,7+i] for i in range(6)],C(c['beads']),METAL,None,w=only('chest')(np.zeros((14,3))))
    if c.get('bag'):
        o=wr+dr*.150; bg=Vol(o-[.09,.12,.09],o+[.09,.12,.09],.005); a_=(bg.X-o[0])*dr[0]+(bg.Z-o[2])*dr[2]; n_=(bg.X-o[0])*math.cos(an)+(bg.Z-o[2])*math.sin(an); y_=bg.Y-o[1]; bg.d=np.array(np.broadcast_to(np.maximum(np.maximum(np.abs(a_)-.038,np.abs(y_)-.082),np.abs(n_)-.012)-.008,bg.shape),F4); p,f=mesh_of(bg,260); P_.add(p,f,C(c['bag']),LEATHER if c['bag'] in('1E1A1C','2A1C1A') else METAL,None,w=only('handL')(p))
    if c.get('scarf'):
        edge_=lambda x,y,z: zn-.075-np.where(y<0,.115,.075)*np.clip(1-np.abs(x)/.13,0,1); dp=smin(base-.021,cap(P,(0,.002,zn-.05),(0,-.002,zn+.085),.086,.080),.045)+.0045*np.sin(np.arctan2(X,zn+.06-Z)*17); dp=np.maximum(np.maximum(dp,edge_(X,Y,Z)-Z),AX-.112*w); emit(dp,C(c['scarf']),CLOTH,lambda p: (lambda k: Wm(p,chest=1-k,neck=k))(st(zn-.02,zn+.08,p[:,2])*.8),1100,lambda p,col: np.where((p[:,2]<edge_(*p.T)+.012)[:,None],col*.72,col))
    if c.get('tie'):
        zt=zn+.010-lo_*1.35; ln=.345*T_-lo_*.4; bend=.010*math.copysign(1,rng.uniform(-1,1))*(2.2 if lo_ else 1); TX=np.abs(X-bend*np.clip((zt-Z)/.3,0,1)**1.5-(.006 if lo_ else 0)); t=np.clip((zt-Z)/.30,0,1); wd=np.where(Z>zt-.036,.0165-.15*np.clip(zt-Z,0,.05),.0100+.0235*t**.8); tip=np.clip((Z-(zt-ln))/.032,0,1); tb2=smin(base,cap(P,(0,-.018,zn-.05),(0,-.018,zn+.04),.056,.052),.02); up=.0125+.007*(Z>zt-.036)+.004*np.sin((Z-zt)*30)*(t>.1); shell=np.maximum(tb2-up,-(tb2-.002)); tie=np.maximum(np.maximum(shell,TX-wd*tip),np.maximum(Y,np.maximum(Z-zt-.004,-(Z-(zt-ln))))); tie=np.maximum(tie,vee2) if c.get('vest') else(np.maximum(tie,vee+.002) if top else tie)
        if c.get('vee'): tie=np.maximum(tie,vv+.004)
        emit(tie,C(c['tie']),PLAID if c.get('plaid') else CLOTH,w_body,560,(lambda p,col: np.where((np.floor((p[:,2]+p[:,0]*.9)/.022)%3==0)[:,None],np.clip(col*2.3+.05,0,1),col)) if not c.get('plaid') else None,pat=lambda p: np.stack([p[:,0]*.8+(p[:,2]-zt)*.8*.0,p[:,2]-zt],1),back=False)
        if lo_:   # the band of the tie round the open collar
            for s in(1,-1): q_=curve([sit_on(bs,s*x_,zt+dz,.0045) for x_,dz in((.006,.004),(.018,.018+lo_*.30),(.034,.034+lo_*.45))],6); v_,f_=tube(q_,.0058,6); P_.add(v_,f_,C(c['tie'])*.9,PLAID,None,pat=np.stack([v_[:,0],v_[:,2]],1),w=only('chest')(v_))
    # ================= hands, cuffs, watch
    for s,n in((1,'L'),(-1,'R')):
        rl=c.get('rolled'); up=.20 if rl else .05; a_=np.array([s*(wr[0]-dr[0]*up-.05),-.085,wr[2]-.20]); b_=np.array([s*(wr[0]+.17),.075,wr[2]-dr[2]*up+.05]); hv=Vol(np.minimum(a_,b_),np.maximum(a_,b_),.0038 if not rl else .0040); q=(s*hv.X,hv.Y,hv.Z); at=lambda a,y,o: wr+dr*a*ha+np.array([0,y*ha,0])+Nn*o*ha
        hv.d=np.array(np.broadcast_to(cap(q,at(-.05,0,0),at(.012,0,0),.0265*ha,.0235*ha),hv.shape),F4)
        if rl: hv.add(cap(q,el+dr*.004,el+dr*.085*T_,.0375*aw,.0365*aw),.02); hv.add(cap(q,el+dr*.08*T_,wr-dr*.03,.036*aw,.0255*aw),.02)
        lq=((q[0]-wr[0])*dr[0]+(q[2]-wr[2])*dr[2],q[1],(q[0]-wr[0])*Nn[0]+(q[2]-wr[2])*Nn[2]); hv.add(ell(lq,(.050*ha,.001,0),(.046*ha,.0385*ha,.0165*ha)),.014); hv.add(ell(lq,(.034*ha,-.022,-.006),(.028*ha,.017*ha,.015*ha)),.010)
        for y,l,k in((-.0295,.064,0),(-.0098,.074,.002),(.0100,.069,.001),(.0285,.054,-.002)): hv.add(poly(q,np.array([at(.074+k,y,.001),at(.090+k,y*1.03,.000),at(.090+k+l*.48,y*1.06,-.006),at(.090+k+l*.80,y*1.06,-.014),at(.088+k+l,y*1.05,-.022)]),[.0098*ha,.0092*ha,.0086*ha,.0080*ha,.0070*ha],.001),.0035)
        hv.add(poly(q,np.array([at(.020,-.026,-.006),at(.046,-.046,-.013),at(.070,-.056,-.018),at(.090,-.060,-.022)]),[.0130*ha,.0115*ha,.0102*ha,.0078*ha],.003),.008)
        hv.d=np.array(hv.d,F4); p,f=mesh_of(hv,1900 if rl else 1500); al=(np.stack([s*p[:,0],p[:,1],p[:,2]],1)-wr)@dr/ha; n_=grad(hv,p,.004); sk_c=np.tile(skin,(len(p),1)); kn=np.exp(-((al-.088)/.012)**2)*.10+np.exp(-((al-.128)/.008)**2)*.10+st(.135,.165,al)*.10; sk_c=sk_c*(1-kn[:,None]*np.array([.3,1.1,1.1])); nail=(al>.143)&(n_@np.array([s*Nn[0],0,Nn[2]])>.45)&(p[:,1]>-.045*ha); sk_c[nail]=sk_c[nail]*.6+C('EFC9BC')*.4; ao=shade(hv,p,n_,(.004,.009),.6,.4,.8); P_.add(p,f,sk_c,SKIN,None,ao,w=w_hand(p,s,n))
        if not rl:
            cf=Vol(hv.lo-.01,hv.lo+np.array(hv.shape)*hv.h+.01,.0045); q=(s*cf.X,cf.Y,cf.Z); d=np.maximum(cap(q,wr-dr*.040,wr+dr*.006,.0395*aw,.0385*aw),-cap(q,wr-dr*.06,wr+dr*.03,.0325*aw,.0315*aw)); al=(q[0]-wr[0])*dr[0]+(q[2]-wr[2])*dr[2]; cf.d=np.array(np.broadcast_to(np.maximum(d,np.maximum(al-.004,-(al+.036))),cf.shape),F4); p,f=mesh_of(cf,300); P_.add(p,f,sh_c*.98,SHIRT,None,np.full(len(p),.95),pat=np.stack([p[:,0]+.6,p[:,2]],1),w=w_hand(p,s,n)*0+Wm(p,**{'farm'+n:1.}))
        if c.get('watch') and n=='L':
            o=wr-dr*.022; wv=Vol(np.array([s*o[0]-.05,-.05,o[2]-.05]),np.array([s*o[0]+.05,.05,o[2]+.05]),.0026); q=(s*wv.X-o[0],wv.Y,wv.Z-o[2]); a_=q[0]*dr[0]+q[2]*dr[2]; n_=q[0]*Nn[0]+q[2]*Nn[2]; rr=np.sqrt(q[1]**2+n_**2); band=np.maximum(np.maximum(rr-.0318,.0302-rr),np.abs(a_)-.0105)
            for d,col,kd,tr in((band,'2A2A2E',METAL,420),(np.maximum(np.sqrt(a_**2+q[1]**2)-.0190,np.abs(n_-.032)-.0045)-.001,'AFB2B8',METAL,300),(np.maximum(np.sqrt(a_**2+q[1]**2)-.0150,np.abs(n_-.0372)-.0012),'8E1F24',LEATHER,120)): wv.d=np.array(np.broadcast_to(d,wv.shape),F4); p,f=mesh_of(wv,tr); P_.add(p,f,C(col),kd,None,w=only('farmL')(p))
    # ================= shoes
    for s,n in((1,'L'),(-1,'R')):
        sv=Vol((s*hx-.075,-.19,-.005),(s*hx+.075,.105,.175),.0045); X2,Y2,Z2=sv.X-s*hx,sv.Y,sv.Z; q=(X2,Y2,Z2); sn=c.get('sneaker'); wf=w_foot(n); fix=lambda d: np.array(np.broadcast_to(d,sv.shape),F4)
        foot=smin(ell(q,(s*.004,-.095,.030),(.046,.070,.040)),ell(q,(0,.015,.045),(.040,.062,.052)),.035); foot=smin(foot,cap(q,(0,.022,.055),(0,.022,.125 if sn else .10),.045,.047),.025); foot=smin(foot,cap(q,(0,-.07,.045),(0,-.005,.075),.030,.034),.03); foot=np.maximum(foot,-(Z2-.018)); topz=.140 if sn else .098; foot=np.maximum(foot,Z2-topz); inner=cap(q,(0,.022,.075),(0,.022,.20),.036,.041); up=smax(foot,-inner,.003); sole=smin(ell((X2,Y2,Z2*0),(s*.004,-.092,0),(.050,.077,1)),ell((X2,Y2,Z2*0),(0,.018,0),(.044,.068,1)),.03); sole=np.maximum(sole,np.maximum(Z2-(.028 if sn else .022),-(Z2-.001))); sole=np.maximum(sole,np.abs(X2)-.05)
        sc=C(c['shoe']); sv.d=fix(up); p,f=mesh_of(sv,1500 if sn else 900); col=np.tile(sc,(len(p),1)); rr=np.hypot(p[:,0]-s*hx,p[:,1]-.022); inn=(rr<.0415)&(p[:,2]>.06); col[inn]*=.25
        if sn: col[(p[:,1]<-.118)&(p[:,2]<.062)]=C('F1EDE2'); col[(np.abs(p[:,0]-s*hx)<.013)&(p[:,1]<-.02)&(p[:,1]>-.105)&(p[:,2]>.055)]=C('E9E2D2')
        P_.add(p,f,col,CLOTH if sn else LEATHER,None,np.clip(.55+p[:,2]*5,0,1),w=wf(p)); sv.d=fix(sole); p,f=mesh_of(sv,420); col=np.tile(C('F1EDE2') if sn else C('1A1614'),(len(p),1))
        if sn: col[(p[:,2]>.0115)&(p[:,2]<.0165)]=C('B02A22') if name=='onur' else C('26406A')
        P_.add(p,f,col,LEATHER,None,np.clip(.6+p[:,2]*12,0,1),w=wf(p)); sv.d=np.full(sv.shape,1.,F4)
        for i in range(5 if sn else 3):
            y=-.088+i*.019; z0=.0625+i*.0135+(.012 if i==4 else 0) if sn else .066+i*.010
            for k in((1,-1) if sn else(1,)): sv.near(np.array([(-.021*k,y,z0-.004),(0,y+.005,z0+.0085),(.021*k,y+.011,z0-.001)])+[s*hx,0,0],[.0036]*3)
        if sn:
            for k in(1,-1): sv.near(np.array([(0,-.004,.128),(k*.020,-.022,.135),(k*.026,-.034,.118),(k*.008,-.022,.120)])+[s*hx,0,0],[.0032]*4); sv.near(np.array([(0,-.006,.126),(k*.014,-.040,.104),(k*.020,-.052,.088)])+[s*hx,0,0],[.0030]*3)
        p,f=mesh_of(sv,520 if sn else 160); P_.add(p,f,C('F4F0E6') if sn else sc*1.4,CLOTH,None,w=wf(p))
        if sn:
            a=np.linspace(0,2*np.pi,17)[:-1]
            for side in(1,-1): cx=s*hx+side*.0475; ring=np.array([(cx+side*.0035*(k==0),.024+rr*math.cos(t),.098+rr*math.sin(t)) for k,rr in enumerate((.0,.019)) for t in(a if k else [0])]); P_.add(ring,[[0,1+i,1+(i+1)%16] if side>0 else [0,1+(i+1)%16,1+i] for i in range(16)],C('F1EDE2'),LEATHER,None,w=only('foot'+n)(ring))
    # ================= head, in head units round its middle
    HU=lambda p: hp(p); Zr=lambda z: np.where(z<0,z/lg,z)
    H=Vol([-.135,-.150,-.285],[.135,.160,.170],.0024); hx_,hy,hz=H.P; q=(hx_/sx,hy,Zr(hz).astype(F4)); ax=np.abs(q[0]); mq=(ax,q[1],q[2]); jw,ck,nw=fc['jaw'],fc['cheek'],fc['nw']; age=fc.get('age',0); old=c.get('old')
    hd=smin(ell(q,(0,.016,.034),(.1055,.128,.120)),ell(q,(0,-.022,-.046),(.0800*jw,.084,.0740)),.045)
    jl=poly(mq,np.array([(.0665*jw,.014,-.052),(.0600*jw,-.006,-.0845),(.0400*jw,-.052,-.1085),(.0150*jw,-.0885,-.1200),(0,-.0915,-.1205)]),[.0135,.0165,.0165,.0170,.0170] if not girl else [.0120,.0140,.0145,.0150,.0150],0); hd=smin(hd,jl,.026); hd=smin(hd,ell(q,(0,-.040,-.088),(.046*jw,.050,.026)),.020)
    hd=smin(hd,ell(mq,(.0600,-.064,-.024),(.026,.030,.019)),.026); hd=smin(hd,ell(mq,(.046,-.068,-.062),(.028*ck,.029*ck**.5,.034)),.030)
    hd=smin(hd,ell(q,(0,-.086,-.071),(.034,.027,.026)),.022); hd=smin(hd,ell(q,(0,-.0965,-.1140),((.0250 if not girl else .0195)*jw,.0170,.0165)),.030); hd=smin(hd,poly(mq,np.array([(.010,-.1080,.026),(.040,-.1035,.030),(.068,-.084,.022)]),[.0105,.0095,.006] if not girl else [.008,.006,.005],0),.018)
    e3=(ax-EY[0]/sx,q[1]-EY[1],q[2]); hd=smax(hd,-ell(e3,(-.003,-.034,.002),(.0255,.0200,.0175)),.013)
    nl=fc['nose']; tz=-.040*nl**.5; hd=smin(hd,poly(q,np.array([(0,-.1060,.022),(0,-.1135-fc.get('hump',0)-.002*nl,-.006),(0,-.1210-.007*nl,tz+.006)]),[.0085,.0078+.0012*nw,.0100*nw**.5],.004),.012); hd=smin(hd,sph(q,(0,-.1215-.0085*nl,tz),.0118*nw**.5),.007); hd=smin(hd,ell(mq,(.0122*nw,-.1135-.004*nl,tz-.0045),(.0082*nw,.0125,.0078)),.0045); hd=smax(hd,-ell(mq,(.0066*nw,-.1180-.006*nl,tz-.0125),(.0034*nw,.0058,.0050)),.0018)
    # lids round the eyeball, with an almond between them
    es=np.sqrt(e3[0]**2+e3[1]**2+e3[2]**2)-er; hd=smin(hd,np.maximum(es-.0046,q[1]-EY[1]),.0050); u=np.clip(np.abs(e3[0]+.0005)/(er*.93),0,1.4); k_=np.clip(1-u*u,0,1); ztop=er*(.47 if girl else .41)*k_**.62+er*.10*e3[0]/er; zbot=-er*.36*k_**.75+er*.10*e3[0]/er; alm=np.maximum(np.maximum(q[2]-ztop,zbot-q[2]),np.maximum(q[1]-EY[1]+.004,(u-1)*er)); hd=smax(hd,-alm,.0012); hd=smax(hd,-(es-.0021),.0008)
    if age: hd=smax(hd,-poly(mq,np.array([(.0190,-.1185,-.047),(.0275,-.1090,-.064),(.0330,-.1010,-.082)]),[.0030*age,.0036*age,.0010]),.006); hd=smin(hd,ell(e3,(.0,-.0150,-.0135),(.0155,.0085,.0050*age)),.006); hd=hd+.0012*age*np.sin(q[2]*330)*np.exp(-((q[2]-.062)/.020)**2)*(q[1]<0)*np.clip(1-ax/.07,0,1)
    lp=fc['lip']; l1=poly(mq,np.array([(0,-.1135,zm+.0052),(.0058,-.1140,zm+.0066),(.0185,-.1090,zm+.0046),(.0302,-.1000,zm+.0002)]),[.0052*lp,.0053*lp,.0044*lp,.0016]); l2=poly(mq,np.array([(0,-.1125,zm-.0072),(.0145,-.1100,zm-.0062),(.0296,-.1000,zm-.0012)]),[.0064*lp,.0057*lp,.0016]); hd=smin(hd,l1,.0040); hd=smin(hd,l2,.0040); hd=smax(hd,-poly(mq,np.array([(0,-.1215,zm+.0215),(0,-.1190,zm+.0135)]),[.0022,.0026]),.004)
    gap=np.maximum(np.abs(q[2]-zm+.0002)-.0032*np.clip(1-(ax/.0308)**2,0,1)**.5,np.maximum(q[1]+.075,ax-.0308)); hd=smax(hd,-gap,.0008); hd=smax(hd,-ell(q,(0,-.080,zm-.002),(.0288,.0245,.0170)),.0010)
    # ears
    eq=((ax-.1055)*.97-.24*(q[1]-.022),(q[1]-.026)+.18*(q[2]+.008)+.24*(ax-.1055),q[2]+.008); ear=ell(eq,(0,0,0),(.0078,.0205,.0320)); ear=smax(ear,-ell(eq,(.0068,-.0035,.0015),(.0062,.0135,.0225)),.003); ear=smin(ear,ell(eq,(.0025,.0070,.002),(.0042,.0042,.0170)),.003); ear=smin(ear,ell(eq,(.0015,-.0135,-.004),(.0036,.0040,.0060)),.003)
    if c['style']!='scarf': hd=smin(hd,ear,.006)
    hd=smin(hd,cap(q,(0,.034,-.06),(0,.020,-.285),.0470 if not girl else .0405,.0570 if not girl else .0490),.013)
    if not girl: hd=smin(hd,ell(q,(0,-.0205,-.178),(.0085,.010,.0130)),.012); 
    hd=smin(hd,cap(mq,(.062,.034,-.070),(.016,-.034,-.268),.0060,.0060),.030)
    H.d=np.array(np.broadcast_to(hd,H.shape),F4); face=lambda p: np.clip(st(-.02,-.075,p[:,1])*st(-.15,-.125,p[:,2])*.55+np.exp(-((np.abs(p[:,0])-EY[0])/.026)**2-(p[:,2]/.017)**2)*(p[:,1]<-.05)*.6+np.exp(-(p[:,0]/.036)**2-((p[:,2]-zm*lg)/.019)**2)*(p[:,1]<-.05)*.7+(np.abs(p[:,0])>.100*sx)*(np.abs(p[:,2])<.05)*.35,.02,1)
    p,f=mesh_of(H,7600,face); a=np.abs(p[:,0])/sx; zr=Zr(p[:,2]); y=p[:,1]; n=grad(H,p,.0024); fr=st(-.03,-.08,y); G=lambda cx,cz,sx_,sz: np.exp(-((a-cx)/sx_)**2-((zr-cz)/sz)**2)*fr; col=np.tile(skin,(len(p),1)); red=skin*np.array([1.0,.62,.56])
    mix=lambda c1,c2,k: c1*(1-np.clip(k,0,1)[:,None])+c2*np.clip(k,0,1)[:,None]
    col=mix(col,red,(.62 if girl else .42)*G(.058,-.040,.026,.020)+.55*G(0,tz,.015,.013)+.6*(a>.103)*np.exp(-((zr+.01)/.04)**2)+.25*G(0,-.118,.02,.014)); col=mix(col,skin*np.array([.70,.56,.55]),.55*np.exp(-((a-EY[0]/sx)/.022)**2-((zr+.001)/.0125)**2)*fr+.35*G(EY[0]/sx,-.015,.016,.006)*(1+age)); col=mix(col,skin*np.array([.93,.95,.90]),.5*G(0,.07,.07,.03))
    if c.get('lid'): col=mix(col,C(c['lid'])*.55+skin*.45,.75*np.exp(-((a-EY[0]/sx)/.021)**2-((zr-.011)/.0065)**2)*fr)
    if fc.get('stub'): col=mix(col,skin*np.array([.42,.44,.47]),fc['stub']*1.5*(np.exp(-((zr+.098)/.034)**2)*st(.05,.0,y)*(a<.098)*(1-G(0,zm,.021,.008)))*(1-.45*G(.048,-.055,.02,.016))*(.8+.4*fbm(p[:,0]*300,p[:,1]*300,p[:,2]*300,1)))
    mp=(a,y,zr); dl=np.minimum(poly(mp,np.array([(0,-.1135,zm+.0052),(.0058,-.1140,zm+.0066),(.0185,-.1090,zm+.0046),(.0302,-.1000,zm+.0002)]),[.0052*lp,.0053*lp,.0044*lp,.0016]),poly(mp,np.array([(0,-.1125,zm-.0072),(.0145,-.1100,zm-.0062),(.0296,-.1000,zm-.0012)]),[.0064*lp,.0057*lp,.0016])); lipm=st(.0024,.0004,dl)*(y<-.095); lc=C(c['lips']) if c.get('lips') else skin*np.array([.82,.44,.42] if not girl else [.86,.40,.40]); col=mix(col,lc,lipm*(.95 if c.get('lips') else .72)); inm=(ell(mp,(0,-.080,zm-.002),(.0296,.0252,.0177))<.0006)&(y>-.1045); col[inm]=C('3A0E0E')
    # a dark line where the lashes are
    le=np.exp(-((np.sqrt((a-EY[0]/sx)**2+(y-EY[1])**2+zr**2)-er-.0032)/.0022)**2)*np.exp(-((zr-er*.42)/.0035)**2)*(np.abs(a-EY[0]/sx)<er)*fr; col=mix(col,C('20140F'),le*(.95 if girl else .6))
    ao=shade(H,p,n,(.005,.012,.030),.55,.35,.55); ao*=np.clip(.35+(p[:,2]+.27)*5.,.35,1); ao=np.where(inm,ao*.6,ao); kd=np.where(lipm>.5,LIP,SKIN); W_=w_head(p); W_[inm&(zr<zm)]=Wm(np.zeros((1,3)),jaw=1.)[0]; P_.add(HU(p),f,col,kd,None,ao,w=W_)
    # teeth
    for up_,b_ in((1,'head'),(-1,'jaw')):
        a_=np.linspace(-1.05,1.05,15); v_=[];cl=[]
        for i,t in enumerate(a_):
            for k,zz in enumerate((0.,1.)): v_.append((.0232*sx*math.sin(t),-.0800-.0225*math.cos(t),(zm+up_*(.0008+zz*.0085))*lg)); cl.append(C('E9E3D6')*(1 if zz==0 else .55)*(1-.35*abs(t)))
        P_.add(HU(v_),[[i*2,i*2+2,i*2+3,i*2+1][::up_] for i in range(14)],np.array(cl),TOOTH,None,w=only(b_)(np.zeros((30,3))))
    v_,f_=[],[]
    for i in range(5):
        for k in range(7): u_=(k-3)/3; v_.append((u_*.0165*sx,-.066-.030*i/4*math.sqrt(1-.45*u_*u_),(zm-.0085+.0035*(1-u_*u_)-.0025*(i/4)**3)*lg))
    P_.add(HU(v_),[[i*7+k,(i+1)*7+k,(i+1)*7+k+1,i*7+k+1][::-1] for i in range(4) for k in range(6)],C('A9443F'),LIP,None,np.linspace(.4,1,5).repeat(7),w=only('jaw')(np.zeros((35,3))))
    # ================= hair: a cap with locks on it
    style=c['style']; HV=Vol([-.165,-.175,-.250],[.165,.215,.200],.0046 if style in('long','bob','curly','bun','pony','scarf') else .0040); q=(HV.X/sx*.985,HV.Y,HV.Z); X3,Y3,Z3=q; ax=np.abs(X3); fw=.885; d=None; cr=lambda e:ell(q,(0,.016,.034),(.1055+e,.128+e,.120+e))
    hl=[.092,.086,.058,-.012,-.010,-.078,-.100] if not old else [.100,.094,.062,-.008,-.010,-.075,-.095]
    if style=='side': hl=[.084,.078,.050,-.012,-.010,-.078,-.100]
    hairline=lambda y: np.interp(y,[-.15,-.085,-.050,-.020,.02,.06,.12],hl); cut=np.maximum(-(Z3-hairline(Y3)),-1); ear_c=ell((ax-.110,Y3-.026,Z3+.010),(0,0,0),(.020,.0235,.0360)); LK=[]
    def locks(pts,rs,k=.006):
        nonlocal d
        HV.d=np.array(np.broadcast_to(d,HV.shape),F4)
        for i in range(len(pts)): HV.near(np.array(pts[i])*[sx/.985,1,1],np.array(rs[i]),k)
        d=HV.d
    sc0=np.array([0,.016,.034]); sr=np.array([.1055,.128,.120]); onhead=lambda dv,e: sc0+dv*(sr+e)
    def flow(dv0,field,length,lift,n=6,sag=0.):
        """a lock that starts at a place on the head and runs along a field of directions, rising from it like lift(t)"""
        dv=dv0/np.linalg.norm(dv0); o=[]
        for i in range(n):
            t=i/(n-1); o.append(onhead(dv,lift(t))+np.array([0,0,-sag*t*t])); g_=np.asarray(field(dv,t),float); g_=g_-dv*(g_@dv); g_/=max(np.linalg.norm(g_),1e-6); dv=dv+g_*length/(n-1)/.118; dv/=np.linalg.norm(dv)
        return np.array(o)
    def roots(m,zlow=-.30):
        """evenly spread places on the head where hair grows"""
        o=[]; ga=math.pi*(3-math.sqrt(5))
        for i in range(m*2):
            z=1-2*(i+.5)/(m*2); r_=math.sqrt(1-z*z); t=i*ga; dv=np.array([r_*math.cos(t),r_*math.sin(t),z])+rng.normal(size=3)*.05; dv/=np.linalg.norm(dv); p0=onhead(dv,0)
            if p0[2]<hairline(p0[1])+.004 or(abs(p0[0])>.088 and abs(p0[1]-.026)<.022 and p0[2]<.024): continue
            o.append(dv)
        return o
    CARD=style in('swept','tousled','side','parted','gel','crop')
    if CARD:
        th={'swept':.0060,'tousled':.0070,'side':.0080,'parted':.0045,'gel':.0045,'crop':.0040}[style]; d=smax(cr(th)-.0012*np.sin(np.arctan2(X3,Y3-.06)*60),cut,.008); d=smax(d,-ear_c,.006); side=np.maximum(np.maximum(cr(.0030),np.abs(Y3-.004)-.010),np.maximum(Z3-.02,-(Z3+(.034 if style!='crop' else .018)))); d=np.minimum(d,np.where(ax>.08,side,1.)) if not old or name=='sedat' else d
        J_=lambda s_: rng.normal(size=3)*s_
        if style=='swept':     # short, brushed forward from the crown, the fringe a little to his left
            fld=lambda dv,t: np.array([.35+.45*(dv[1]<-.3)*(dv[2]>.2)-dv[0]*.2,-1.,-.25-.55*(dv[2]<.35)])
            for dv in roots(250): fro=dv[1]<-.35 and dv[2]>.15; LK.append((flow(dv,lambda v_,t,k=J_(.20): fld(v_,t)+k,rng.uniform(.045,.062)+.012*fro,lambda t,a_=rng.uniform(.004,.0075)+.004*(dv[2]>.5): .004+a_*math.sin(math.pi*min(1,t*.8+.12))+.0055*t*fro),rng.uniform(.0072,.0098)))
        if style=='tousled':   # longer and unruly, standing up in tufts
            for dv in roots(230):
                tuft=np.floor(dv*3.2+.5); r2=np.random.default_rng(int(abs(tuft@np.array([73,179,283])))+7); k=r2.normal(size=3)*.75; topk=st(.0,.6,dv[2]); fro=dv[1]<-.4 and dv[2]>.1; LK.append((flow(dv,lambda v_,t,k=k+J_(.22): np.array([.15,-.75,-.45+.5*topk])+k*(1-.3*t),rng.uniform(.040,.060)+.012*topk,lambda t,a_=(.010+.018*topk)*rng.uniform(.7,1.25): .004+a_*t**.8,sag=0.),rng.uniform(.0074,.0100)))
        if style=='side':      # thick, parted at his left, the fringe across the forehead
            px=.036
            for dv in roots(270):
                p0=onhead(dv,0); left=p0[0]>px; fro=p0[1]<-.02 and p0[2]>.05; LK.append((flow(dv,(lambda v_,t,k=J_(.13): np.array([1.,-.25,-.55-.4*t])+k) if left else(lambda v_,t,k=J_(.13),f_=fro: np.array([-1.,-.50 if f_ else -.05,-.10-.95*t if f_ else -.55-.4*t])+k) if p0[2]>.02 and p0[1]<.09 else(lambda v_,t,k=J_(.13): np.array([.0,.12,-1.])+k),rng.uniform(.060,.080)+.022*fro,lambda t,a_=rng.uniform(.010,.0150)+.004*fro: .004+a_*math.sin(math.pi*min(1,t*.70+.16))),rng.uniform(.0088,.0118)))
        if style=='parted':
            px=.040
            for dv in roots(230): p0=onhead(dv,0); LK.append((flow(dv,(lambda v_,t,k=J_(.07): np.array([1.,.35,-.8])+k) if p0[0]>px else(lambda v_,t,k=J_(.07): np.array([-1.,.55,-.25-.6*t])+k) if p0[2]>.04 and p0[1]<.10 else(lambda v_,t,k=J_(.07): np.array([0,.35,-1.])+k),rng.uniform(.05,.075),lambda t: .003+.0055*math.sin(math.pi*min(1,t*.8+.15))),.0088))
        if style=='gel':       # the fringe stands up with gel, as everybody had it that year
            for dv in roots(240):
                fro=st(-.25,-.7,dv[1])*st(.25,.6,dv[2]); LK.append((flow(dv,lambda v_,t,k=J_(.20): np.array([0,-.8 if dv[2]<.7 else -.5,-.5+1.1*fro])+k,.034+.004*fro,lambda t,a_=.006+.030*fro*rng.uniform(.75,1.2): .003+a_*t),rng.uniform(.0066,.0090)*(1-.1*fro)))
        if style=='crop':
            for dv in roots(230): LK.append((flow(dv,lambda v_,t,k=J_(.25): np.array([0,-.8,-.45])+k,.026,lambda t,a_=rng.uniform(.0035,.006): .0025+a_*t,n=4),.0075))
    if style=='cap': d=smax(cr(.006),cut,.008); d=smax(d,-ear_c,.006)
    if style=='bald':
        d=smax(-smin(-cr(.0075),-cut,.014),-ear_c,.010); d=smax(d,.0-(Y3+.030),.012); d=smax(d,Z3-.062-.24*np.clip(Y3-.05,0,1),.014); pts=[];rs=[]
        for i in range(11):       # what is left on top is combed across
            y_=-.40+i*.105; a_=np.radians(np.linspace(38,150,9)); dv=np.stack([np.cos(a_),y_+.10*np.sin(a_*1.5),np.sin(a_)],1); dv/=np.linalg.norm(dv,axis=1,keepdims=True); LK.append((sc0+dv*(sr+.0022),.0042))
        HV.d=np.array(np.broadcast_to(d,HV.shape),F4); d=HV.d
    if style in('bun','pony'):
        d=smax(-smin(-cr(.010),-cut,.008),-ear_c,.006); d=d-.0012*np.sin(np.arctan2(X3,Z3+.02)*46)
        if style=='bun': d=smin(d,ell(q,(0,.070,.170),(.050,.047,.040))+.0018*np.sin(np.arctan2(Y3-.07,X3)*9+Z3*90),.010)
        else: d=smin(d,cap(q,(.02,.125,.050),(.050,.140,.02),.026),.012); locks([[(.070+o_,.125,.020),(.098+o_,.110,-.050),(.110+o_*1.2,.050,-.120),(.100+o_,-.020,-.185)] for o_ in(-.018,-.004,.010)],[[.020,.023,.020,.005]]*3,.010)
        locks([[(.026+.02*k,-.066+.02*k,.134-.006*k),(-.026-.01*k,-.100+.022*k,.120-.010*k),(-.078-.006*k,-.072+.026*k,.078-.012*k),(-.106,-.028+.018*k,.026-.01*k)] for k in range(4)]+[[(.026+.01*k,-.068+.03*k,.134),(.068+.006*k,-.084+.03*k,.098-.01*k),(.098,-.046+.02*k,.048),(.108,-.024+.012*k,.008)] for k in range(3)]+[[(s*.097,-.046,.048),(s*.108,-.044,-.002),(s*.105,-.048,-.054),(s*.096,-.056,-.088)] for s in(1,-1)],[[.011,.013,.011,.006]]*4+[[.011,.012,.010,.006]]*3+[[.008,.008,.007,.002]]*2,.007)
    if style=='curly':
        d=smax(cr(.018),np.maximum(-(Z3-np.interp(Y3,[-.15,-.085,-.045,-.012,.02],[.092,.084,.046,-.06,-.12])),-1),.010); pts=[];rs=[]
        for i in range(260):
            z=rng.uniform(-1,1); t=rng.uniform(0,6.283); rr=math.sqrt(max(0,1-z*z)); p0=np.array([0,.022,.004])+np.array([rr*math.cos(t),rr*math.sin(t),z])*np.array([.138,.140,.164])
            if p0[1]<-.03 and p0[2]<.096 and abs(p0[0])<.094 or(p0[1]<-.070 and p0[2]<.055) or(p0[1]<.03 and p0[2]<-.05 and abs(p0[0])<.085): continue
            a_=rng.uniform(0,6.283); o=np.array([math.cos(a_),math.sin(a_),.4])*.013; pts.append([p0-o,p0*1.03,p0+o]); rs.append([.013,.0165,.012])
        locks(pts,rs,.005)
    scop=lambda x,z:(np.sqrt((x/.078)**2+((z+.020)/.103)**2)-1)*.078
    if style=='scarf':
        d=smin(cr(.017),ell(q,(0,-.028,-.095),(.088,.090,.072)),.035); d=smin(d,ell((ax,Y3,Z3),(.098,.024,-.010),(.026,.040,.050)),.020); d=smin(d,cap(q,(0,.016,-.07),(0,.008,-.27),.074,.088),.045); d=d+.0030*np.sin(np.arctan2(X3,-(Y3-.03))*13+Z3*38)*np.clip((-.045-Z3)/.05,0,1)+.0020*np.sin(Z3*70+Y3*55)*np.clip((Y3+.02)/.06,0,1); d=smax(d,-np.maximum(scop(X3,Z3),Y3+.005),.005)
    if style in('long','bob'):
        sh_=1. if style=='long' else .55; d=smax(cr(.014),np.maximum(-(Z3-np.interp(Y3,[-.15,-.085,-.045,-.012,.02],[.094,.086,.048,-.10*sh_,-.20*sh_])),-1),.010); pts=[];rs=[]
        for s in(-1,1):
            for i in range(11): u=i/10; pts.append([(s*.010,-.058+.02*u,.152),(s*(.064+.01*u),-.092+.075*u,.122-.02*u),(s*(.101+.010*u),-.066+.092*u,.036),(s*(.110+.006*u),-.036+.095*u,-.070*sh_),(s*(.100+.004*u)+rng.uniform(-.004,.004),-.030+.10*u,(-.185-.02*u)*sh_+rng.uniform(-.012,.008))]); rs.append([.010,.0125,.0125,.012,.003])
        for i in range(17): x=-.092+.184*i/16; dv=np.array([x*7,.55,.85]); dv/=np.linalg.norm(dv); d2=np.array([x*9,1.,-.05]); d2/=np.linalg.norm(d2); pts.append([tuple(onhead(dv,.010)),tuple(onhead(d2,.014)),(x*1.10,.136-abs(x)*.25,-.10*sh_),(x*1.0,.112-abs(x)*.2,(-.200-.02*math.cos(i))*sh_)]); rs.append([.015,.016,.014,.003])
        for t_,r_ in list(zip(pts,rs)):
            for j in range(3): o_=rng.normal(size=3)*[.004,.006,.004]; m_=np.array(t_)*[1.035,1.02,1.0]+o_; m_[:,2]+=np.linspace(0,1,len(m_))*rng.uniform(-.012,.010); LK.append((curve(m_,9),.0115)) if not c.get('waves') else None
        if c.get('waves'):
            for s in(-1,1):
                for i in range(8): u=i/7; z1=-.225*sh_-.02*(i%2); pts.append([(s*(.106+.010*math.sin(k*1.9+i*.8)+.010*min(k,3)/3),-.050+.145*u+.011*math.cos(k*1.9+i),.03+(z1-.03)*k/7) for k in range(8)]); rs.append([.011,.014,.016,.016,.016,.015,.012,.004])
        locks(pts,rs,.005)
    if style in('long','bob','bun','pony'):
        px=.022; back=style in('bun','pony')
        for dv in roots(210 if back else 190):
            p0=onhead(dv,0)
            if p0[2]<(.0 if back else .045): continue
            k=rng.normal(size=3)*.08; LK.append((flow(dv,(lambda v_,t,k=k: np.array([.0,1.,.35 if v_[1]<0 else -.2])+k) if back else(lambda v_,t,k=k,s_=1 if p0[0]>px else -1: np.array([s_*1.,-.12 if v_[1]<-.2 else .1,-.25-.9*t])+k),.075 if back else .085,lambda t: (.0095 if back else .0135)+.004*math.sin(math.pi*min(1,t*.8+.1))),.0095))
    HV.d=np.array(np.broadcast_to(d,HV.shape),F4); p,f=mesh_of(HV,1500 if CARD else(3800 if style in('long','bob','scarf','curly','bun','pony') else 1700)); n=grad(HV,p,.005); ao=shade(HV,p,n,(.008,.018),.7,.3,1.); hv=hairc*(.75+.5*fbm(p[:,0]*50,p[:,1]*50,p[:,2]*20,2))[:,None]
    if c.get('grey'): gk=st(-.01,-.05,p[:,2])*0+st(.075,.095,np.abs(p[:,0]))*.6; hv=mix(hv,C('B9B4AC'),gk)
    if style=='scarf': hv=C(c['scarf'])*(.92+.16*fbm(p[:,0]*20,p[:,1]*20,p[:,2]*20,2))[:,None]; hv[(np.abs(scop(p[:,0]/sx,p[:,2]))<.012)&(p[:,1]<0)]*=.72
    if CARD: hv*=.62
    P_.add(HU(p),f,hv,CLOTH if style=='scarf' else HAIR,None,ao,np.stack([np.arctan2(p[:,0],p[:,1]-.02)*.12,p[:,2]],1),.24*np.pi,w=(lambda k: Wm(p,neck=k,head=1-k))(st(-.10,-.24,p[:,2])*(.9 if style=='scarf' else .35)),back=False)
    # the locks: flat ribbons with a round top
    for pts,r_ in LK:
        m=len(pts); pts=pts*[sx/.985,1,1]; T=np.gradient(pts,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); v_=[];uv=[];ls=0; tone=rng.uniform(.72,1.28); cl=[]; ao=[]
        for i in range(m):
            nn=(pts[i]-sc0*[sx,1,1])/(sr*[sx,1,1])**2; nn[2]*=st(-.02,.05,pts[i][2]); nn/=np.linalg.norm(nn); sd=np.cross(T[i],nn); sd/=max(np.linalg.norm(sd),1e-6); nn=np.cross(sd,T[i]); t=i/(m-1); r=r_*(.55+.75*math.sin(math.pi*min(1,.25+t*.62)))*(1-t**3.2*.96); ls+=0 if i==0 else np.linalg.norm(pts[i]-pts[i-1])
            for k,(a_,o_) in enumerate(((-1.,-.10),(-.45,.34),(.45,.34),(1.,-.10))): v_.append(pts[i]+sd*a_*r+nn*o_*r); uv.append((a_*r+tone*3,ls)); cl.append(hairc*tone*(.62+.38*min(1,t*2.2))); ao.append((.55+.45*min(1,t*1.8))*(1 if k in(1,2) else .72))
        if c.get('grey') and abs(pts[0][0])>.07: cl=[x_*.45+C('B9B4AC')*.55 for x_ in cl]
        P_.add(HU(v_),[[i*4+k,i*4+k+1,(i+1)*4+k+1,(i+1)*4+k] for i in range(m-1) for k in range(3)],np.array(cl),HAIR,None,np.array(ao),uv,w=only('head')(np.zeros((len(v_),3))))
    sv_=lambda lo_,hi_,h_,d_,tr,col,kd,wf,pat=None: (lambda V_: (setattr(V_,'d',np.array(np.broadcast_to(d_((V_.X/sx,V_.Y,Zr(V_.Z).astype(F4))),V_.shape),F4)),(lambda pf: P_.add(HU(pf[0]),pf[1],col,kd,None,pat=None if pat is None else pat(pf[0]),w=wf(pf[0])) if len(pf[0]) else None)(mesh_of(V_,tr))))(Vol(lo_,hi_,h_))
    if style=='cap': sv_([-.16,-.21,.03],[.16,.18,.21],.0050,lambda q: np.minimum(smax(np.maximum(ell(q,(0,.016,.044),(.1155,.137,.120)),-(q[2]-.066)),-ell(q,(0,.016,.040),(.109,.130,.113)),.003),np.maximum(ell((q[0],q[1],q[2]-.071+.16*np.clip(-q[1]-.10,0,1)),(0,-.078,0),(.080,.096,.005)),q[1]+.03)),1000,C('EFEBE2'),CLOTH,only('head'))
    if c.get('rings'):
        for s in(1,-1): sv_([s*.112*sx-.02,-.01,-.100],[s*.112*sx+.02,.06,-.035],.003,(lambda q: np.minimum(sph((np.abs(q[0]),q[1],q[2]),(.110,.022,-.044),.0060),ell((np.abs(q[0]),q[1],q[2]),(.111,.021,-.068),(.0055,.0055,.015)))),140,C('E2B84E'),METAL,only('head'))
    if c.get('stache'): sv_([-.05,-.15,-.09],[.05,-.07,-.045],.0024,lambda q: poly((np.abs(q[0]),q[1],q[2]),np.array([(0,-.1160,-.0655),(.014,-.1135,-.0670),(.027,-.1030,-.0735),(.034,-.0960,-.0810)]),[.0058,.0078,.0058,.0014],.003)-.0010*np.sin(q[0]*1100)*np.sin(q[2]*300+1),620,hairc,HAIR,only('head'),lambda p: np.stack([p[:,2]*1.,p[:,0]],1))
    # brows, thin and made of hairs
    bk=fc['brow']*(1.0 if not girl else .8)
    for s,n in((1,'L'),(-1,'R')):
        zz=.0245+(.002 if girl else 0); cen=np.array([(.0125,-.1185,zz-.001),(.0270,-.1160,zz+.0035),(.0430,-.1075,zz+.0050),(.0580,-.0940,zz-.0005)])*[sx,1,1]; ln_=curve(cen,36); vv_=[];ff=[]
        for i,o in enumerate(ln_):
            for row in(-2,-1,0,1,2):
                if row and i>31-3*abs(row): continue
                t=i/35; hgt=.0030*bk*(1-.75*max(0,t-.45)/.55); o2=o+np.array([rng.uniform(-.001,.001),0,row*hgt*.62]); y0=o2[1]
                for _ in range(30): y0+=min(max((float(H.sample(np.array([[o2[0],y0,o2[2]*(1 if o2[2]>0 else lg)]]))[0])-.0006)*.8,-.004),.006)
                o2[1]=y0; dv=np.array([.0075+.0035*t,.0045*t+.0008,.0062*(1-t*1.35)-row*.0012]); wdt=.00165*bk**.5; b0=len(vv_); vv_+=[(s*(o2[0]-dv[2]*.12-wdt*.6),o2[1],o2[2]-wdt),(s*(o2[0]+wdt*.6),o2[1],o2[2]-wdt*.4+wdt),(s*(o2[0]+dv[0]),o2[1]+dv[1]-.0014,o2[2]+dv[2])]; ff.append([b0,b0+1,b0+2] if s<0 else [b0,b0+2,b0+1])
        vv_=np.array(vv_); P_.add(HU(vv_),[t for q_ in ff for t in(q_,q_[::-1])] if 0 else ff,C(c.get('brow',c['hair']))*.8,HAIR,None,pat=np.stack([vv_[:,2],vv_[:,0]],1),w=only('brow'+n)(vv_))
    # upper lids: shells that turn over the eye when it closes
    for s,n in((1,'L'),(-1,'R')):
        o=np.array([s*EY[0],EY[1],EY[2]]); rl_=er+.0013; nu,nv=16,8; v_=[]
        for i in range(nv+1):
            th=math.radians((23 if not girl else 27)+i*85/nv)
            for k in range(nu+1): ph=math.radians(-80+160*k/nu); y_=-math.cos(ph)*rl_; x_=math.sin(ph)*rl_; v_.append(o+np.array([x_*sx**.0,y_*math.cos(th),-y_*math.sin(th)]))
        edge=np.repeat(np.arange(nv+1),nu+1); lc=np.where((edge==0)[:,None],C('20140F'),(C(c['lid'])*.55+skin*.45 if c.get('lid') else skin*np.array([.84,.70,.68]))); P_.add(HU(v_),[[i*(nu+1)+k,(i+1)*(nu+1)+k,(i+1)*(nu+1)+k+1,i*(nu+1)+k+1][::-1] for i in range(nv) for k in range(nu)],lc,SKIN,None,w=only('lid'+n)(np.zeros((len(v_),3))))
        if girl:    # lashes
            v_=[];f_=[]
            for k in range(15): ph=math.radians(-68+146*k/14)*s; th=math.radians(27); dv=np.array([math.sin(ph),-math.cos(ph)*math.cos(th),math.cos(ph)*math.sin(th)]); r0=o+dv*(er+.0040); ln2=.0060+.0045*k/14; tp=r0+np.array([math.sin(ph)*ln2*.6,-ln2*.75,ln2*.75]); sd=np.array([.0010,0,0]); b0=len(v_); v_+=[r0-sd,r0+sd,tp]; f_+=[[b0,b0+1,b0+2],[b0,b0+2,b0+1]]
            P_.add(HU(v_),f_,C('17110F'),HAIR,None,w=only('lid'+n)(np.zeros((len(v_),3))))
    gx,gz=.0395,-.004; cy=lambda x:-.1295+.62*np.maximum(x-.014,0)**1.5
    if c.get('glasses'):
        thin=bool(c.get('rim')) and name!='burak'; gw,gh,pw=(.0300,.0195,.55) if not thin else(.0285,.0200,.78); r1=.0031 if not thin else .0015; a=np.linspace(0,2*np.pi,33); rim=np.array([(gx+gw*np.sign(np.cos(t))*abs(np.cos(t))**pw,0,gz+gh*np.sign(np.sin(t))*abs(np.sin(t))**pw) for t in a]); rim[:,1]=cy(rim[:,0]); ms=np.array([sx,1,1])
        for s in(1,-1):
            m=np.array([s,1,1]); parts_=[(np.vstack([rim]),r1),(np.array([(gx+gw-.001,cy(.069),.006),(.098,-.092,.007),(.112,-.030,.006),(.113,.016,.004),(.1105,.040,-.010)]),r1*.95)]
            for pt,r_ in parts_: v_,f_=tube(pt*ms*m,r_,6); f_=f_ if s>0 else [t[::-1] for t in f_]; P_.add(HU(v_),f_,C(c.get('rim','17171B')),METAL if thin else LEATHER,None,w=only('head')(np.zeros((len(v_),3))))
        v_,f_=tube(np.array([(-.0105,cy(.0095),.001),(-.004,cy(0)-.002,.0045),(.004,cy(0)-.002,.0045),(.0105,cy(.0095),.001)])*ms,r1*.95,6); P_.add(HU(v_),f_,C(c.get('rim','17171B')),METAL if thin else LEATHER,None,w=only('head')(np.zeros((len(v_),3))))
    if c.get('phones'):
        # one bud in each ear, the cords meet on the chest and go to the pocket
        for s in(1,-1): sv_([min(s*.09,s*.135),.00,-.03],[max(s*.09,s*.135),.05,.02],.0022,lambda q: np.minimum(ell((np.abs(q[0]),q[1],q[2]),(.1125,.0170,-.0065),(.0050,.0075,.0075)),cap((np.abs(q[0]),q[1],q[2]),(.1135,.0145,-.010),(.1145,.0120,-.024),.0024)),200,C('1B1B1F'),LEATHER,only('head'))
        jn=sit_on(bs,.012,zn-.135,.006)
        for s in(1,-1):
            e0=HU((s*.1145*sx,.0120,-.024)); path=curve([e0,HU((s*.100*sx,-.012,-.085)),(s*.074,-.052,zn+.052),sit_on(bs,s*.056,zn-.012,.010),sit_on(bs,s*.034,zn-.075,.006),jn],20); v_,f_=tube(path,.0017,5); k=st(HC[2]-.17,HC[2]-.06,v_[:,2]); P_.add(v_,f_,C('1B1B1F'),LEATHER,None,w=Wm(v_,chest=1-k,head=k))
        path=curve([jn,sit_on(bs,.020,zn-.21,.005),sit_on(bs,.035,zc-.02,.005),sit_on(bs,.062,zh+.09,.005),sit_on(bs,.080,zh+.0,.006)],14); v_,f_=tube(path,.0017,5); P_.add(v_,f_,C('1B1B1F'),LEATHER,None,w=w_body(v_))
    # ================= assemble
    V=np.concatenate(P_.V); col=np.concatenate(P_.C); K=np.array(P_.K); W=np.concatenate(P_.W); W/=np.maximum(W.sum(1,keepdims=True),1e-6); U2=np.array(P_.U)
    def mk(nm,V,F,W,col=None,uv=None,uv2=None):
        me=bpy.data.meshes.new(nm); me.from_pydata(np.asarray(V).tolist(),[],F); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
        if col is not None: a=me.color_attributes.new('Color','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.sqrt(np.clip(col,0,1)).astype(F4).ravel()); me.color_attributes.active_color=a
        l=me.uv_layers.new(name='UVMap'); li=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',li); l.data.foreach_set('uv',np.asarray(uv,F4)[li].ravel())
        if uv2 is not None: l=me.uv_layers.new(name='UV2'); l.data.foreach_set('uv',np.asarray(uv2,F4).ravel())
        o=bpy.data.objects.new(nm,me); bpy.context.scene.collection.objects.link(o); me.materials.append(bpy.data.materials.new(nm))
        for i,b in enumerate(bones):
            ix=np.nonzero(W[:,i]>.004)[0]
            if len(ix): g_=o.vertex_groups.new(name=b); [g_.add([int(j)],float(W[j,i]),'REPLACE') for j in ix]
        return o
    objs=[mk('body',V,P_.F,W,col,np.stack([K,V[:,2]/2],1),U2)]
    ev=[];ef=[];eu=[]
    for s in(1,-1):
        o=np.array([s*EY[0],EY[1],EY[2]]); b0=len(ev); nu,nv=20,10
        for i in range(nv+1):
            for k in range(nu): th=math.radians(82)*i/nv; ph=2*np.pi*k/nu; dv=np.array([math.sin(th)*math.cos(ph),-math.cos(th),math.sin(th)*math.sin(ph)]); ev.append(o+dv*er); eu.append((.5+.5*dv[0],.5+.5*dv[2]))
        ef+=[[b0+i*nu+k,b0+i*nu+(k+1)%nu,b0+(i+1)*nu+(k+1)%nu,b0+(i+1)*nu+k][::-1] for i in range(nv) for k in range(nu)]
    objs.append(mk('eyes',HU(ev),ef,only('head')(np.zeros((len(ev),3))),uv=eu))
    if c.get('glasses'):
        lv=[];lf=[];lu=[]
        for s in(1,-1):
            b0=len(lv); a=np.linspace(0,2*np.pi,25)[:-1]; lv.append((s*gx*sx,cy(gx)-.0015,gz)); lu.append((.5,.5))
            for t in a: x=gx+gw*np.sign(np.cos(t))*abs(np.cos(t))**pw; z=gz+gh*np.sign(np.sin(t))*abs(np.sin(t))**pw; lv.append((s*x*sx,cy(x),z)); lu.append((.5+.5*np.cos(t),.5+.5*np.sin(t)))
            lf+=[[b0,b0+1+i,b0+1+(i+1)%24][::s] for i in range(24)]
        objs.append(mk('lens',HU(lv),lf,only('head')(np.zeros((len(lv),3))),uv=lu))
    ar=bpy.data.armatures.new('rig'); ao_=bpy.data.objects.new(name,ar); bpy.context.scene.collection.objects.link(ao_); bpy.context.view_layer.objects.active=ao_; bpy.ops.object.mode_set(mode='EDIT')
    for b in bones: e=ar.edit_bones.new(b); e.head=J[b][0]; e.tail=Vector(J[b][0])+Vector((0,0,.06)); e.roll=0      # every bone points up: rest rotations are identity
    for b in bones:
        if par[b]: ar.edit_bones[b].parent=ar.edit_bones[par[b]]
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in objs: o.parent=ao_; m=o.modifiers.new('rig','ARMATURE'); m.object=ao_
    print('CAST',name,'tris',sum(len(q)-2 for o in objs for q in [p.vertices for p in o.data.polygons]),'height',round(float(V[:,2].max()),3),flush=True); return ao_,objs
def preview(path,name,rig,objs):
    """a quick look: the material kinds in plain colours, the mouth shut"""
    S=bpy.context.scene; hb=rig.data.bones['head'].head_local; HZ=hb.z+.115; j=rig.pose.bones['jaw']; j.rotation_mode='XYZ'; j.rotation_euler=(math.radians(-JAW),0,0)
    for o in objs:
        m=o.data.materials[0]; m.use_nodes=True; nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=.55; m.use_backface_culling=False
        if o.name.startswith('body'): v=nt.nodes.new('ShaderNodeVertexColor'); v.layer_name='Color'; g=nt.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value=2; nt.links.new(v.outputs[0],g.inputs[0]); nt.links.new(g.outputs[0],b.inputs['Base Color'])
        elif o.name.startswith('eyes'):
            u=nt.nodes.new('ShaderNodeUVMap'); vm=nt.nodes.new('ShaderNodeVectorMath'); vm.operation='DISTANCE'; vm.inputs[1].default_value=(.5,.5,0); nt.links.new(u.outputs[0],vm.inputs[0]); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; e=r.color_ramp.elements; e[0].color=(.01,.01,.01,1); e[1].position=.10; e[1].color=(.09,.04,.02,1); q=e.new(.235); q.color=(.8,.8,.78,1); nt.links.new(vm.outputs['Value'],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.08
        else: o.hide_render=True
    S.render.engine='BLENDER_EEVEE'
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7; l=bpy.data.lights.new('s','SUN'); l.energy=3.2; l.angle=.2; lo=bpy.data.objects.new('s',l); lo.rotation_euler=(.9,0,-.6); S.collection.objects.link(lo)
    for i,(loc,tg,ln) in enumerate((((.9,-4.2,1.25),(0,0,.86),62),((.05,-1.6,HZ+.0),(0,0,HZ-.02),110),((.95,-1.25,HZ+.0),(0,0,HZ-.02),110),((1.6,-.05,HZ+.0),(0,-.03,HZ-.02),110))):
        ca=bpy.data.cameras.new('c'); ca.lens=ln; co=bpy.data.objects.new('c',ca); S.collection.objects.link(co); co.location=loc; co.rotation_euler=(Vector(tg)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.camera=co; S.render.resolution_x,S.render.resolution_y=480,640; S.view_settings.view_transform='Standard'; S.render.filepath=f'{path}/{name}_{i}.png'; bpy.ops.render.render(write_still=True)
JAW=3.4        # degrees that shut the mouth, the same number is in scripts/actor.gd
if __name__=='__main__':
    for nm in(list(CAST) if A[0]=='all' else A[0].split(',')):
        bpy.ops.wm.read_factory_settings(use_empty=True); rig,objs=build(nm); bpy.ops.export_scene.gltf(filepath=R+(f'/art/extras/{nm}.glb' if nm in('kiz','oglan') else f'/assets/models/{nm}.glb'),export_format='GLB',export_yup=True,export_materials='EXPORT',export_image_format='NONE',export_vertex_color='ACTIVE',export_skins=True,export_animations=False,export_normals=True,export_all_influences=False)
        if len(A)>1: preview(A[1],nm,rig,objs)
