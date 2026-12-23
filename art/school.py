"""Builds the school in Blender, bakes its light with Cycles, and exports the pieces the game loads.
Blender: x east, y north, z up. The sun side (windows, yard) is -y, which is +z in Godot.
usage: blender -b -P art/school.py -- <zone|all|preview|probe> [samples]"""
import bpy,bmesh,json,math,os,sys,random,numpy as np
from mathutils import Vector,Matrix
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T=R+'/assets/textures/'; AT=json.load(open(R+'/art/atlas.json')); PO=json.load(open(R+'/art/posters.json')); AT.update(PO)
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['preview']; MODE=A[0]; SPP=int(A[1]) if len(A)>1 else 128
SUN=Vector((.6269,-.5609,.5408)).normalized(); H=3.2
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
# name: (texture, metres per tile, tint (linear), roughness, metallic)
M={'wall_up':('wall',2.4,(.80,.72,.56),.8,0),'wall_low':('wall',2.4,(.36,.50,.34),.35,0),'trim':('wall',2.4,(.20,.30,.22),.35,0),'floor':('floor',2.4,(.62,.58,.52),.28,0),'ceil':('plaster',2.4,(.86,.85,.80),.9,0),
 'oak':('oak',1.6,(1.35,1.22,1.0),.38,0),'ply':('ply',1.2,(1.6,1.38,1.1),.5,0),'door':('ply',1.4,(1.35,.82,.48),.42,0),'white':(None,1,(.82,.82,.79),.35,0),'steel':(None,1,(.13,.15,.18),.4,.6),'chrome':(None,1,(.62,.64,.66),.25,.9),
 'plastic_blue':(None,1,(.05,.16,.42),.4,0),'red':(None,1,(.55,.035,.03),.35,0),'dark':(None,1,(.035,.04,.05),.3,0),'curtain':('cloth_n',1,(.86,.76,.56),.95,0),'atlas':('atlas',0,(1,1,1),.6,0),'lamp':(None,1,(1,1,1),.5,0),
 'facade':('plaster',2.4,(.88,.74,.52),.85,0),'facade2':('plaster',2.4,(.62,.24,.16),.85,0),'asphalt':('asphalt',4,(.235,.222,.205),.9,0),'pavers':('pavers',2.4,(.50,.46,.42),.85,0),'paint':(None,1,(.85,.85,.80),.7,0),'paint_y':(None,1,(.85,.58,.08),.7,0),
 'window_dark':(None,1,(.06,.09,.13),.08,0),'grass':(None,1,(.13,.19,.055),.95,0),'cork':('ply',.5,(1.9,1.25,.70),.95,0),'bark':('ply',.6,(.30,.21,.14),.9,0),'green':(None,1,(.05,.25,.12),.5,0),'soil':(None,1,(.10,.06,.035),.95,0),'leafy':(None,1,(.10,.20,.05),.7,0),
 'posters':('posters',0,(1,1,1),.55,0),'rug':('cloth_n',1,(.34,.055,.06),.95,0),'rug2':('cloth_n',1,(.75,.58,.32),.95,0),'cush_r':('cloth_n',1,(.62,.07,.06),.95,0),'cush_b':('cloth_n',1,(.06,.20,.50),.95,0),'cush_y':('cloth_n',1,(.80,.50,.07),.95,0),'bulb':(None,1,(1,.72,.35),.5,0),'tape':(None,1,(.85,.80,.62),.4,0)}
EM={'lamp':((1,.95,.86),13,3.2),'bulb':((1,.62,.25),9,2.4)}   # colour, strength in the bake, glow in the game
mats={}
def mat(n):
    if n in mats: return mats[n]
    tx,sc,c,ro,me=M[n]; m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=ro; b.inputs['Metallic'].default_value=0; b.inputs['Base Color'].default_value=(*c,1)
    if n in EM: b.inputs['Emission Color'].default_value=(*EM[n][0],1); b.inputs['Emission Strength'].default_value=EM[n][1]
    if tx and tx!='cloth_n':
        im=nt.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(T+tx+('.png' if tx=='atlas' else '.jpg'),check_existing=True); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; k=1 if tx in('atlas','oak','ply','posters') else 2.9
        mx.inputs[7].default_value=(c[0]*k,c[1]*k,c[2]*k,1); nt.links.new(im.outputs[0],mx.inputs[6]); nt.links.new(mx.outputs[2],b.inputs['Base Color'])
    t=nt.nodes.new('ShaderNodeTexImage'); t.name='BAKE'; mats[n]=m; return m
class Zone:
    def __init__(s,n): s.n=n; s.g={}          # material -> [verts],[faces],[uvs]
    def add(s,m,v,f,uv=None):
        V,F,U=s.g.setdefault(m,([],[],[])); b=len(V); V+=[tuple(p) for p in v]
        for k,q in enumerate(f):
            F.append([b+i for i in q])
            if uv is not None: U.append(uv[k]); continue
            p=[Vector(v[i]) for i in q]; n=(p[1]-p[0]).cross(p[2]-p[0]) if len(p)>2 else Vector((0,0,1)); 
            if len(p)>3 and n.length<1e-9: n=(p[2]-p[1]).cross(p[3]-p[1])
            a=max(range(3),key=lambda i:abs(n[i])); sc=M[m][1] or 1; U.append([((c.y if a==0 else c.x)/sc,(c.y if a==2 else c.z)/sc) for c in p])
Z={k:Zone(k) for k in('class','hall','kantin','outside')}; COL=[]; cur=Z['class']
def zone(k): global cur; cur=Z[k]
def collide(lo,hi,tag=''): COL.append([*lo,*hi])
def xf(v,rot,off):
    if rot: c,s=math.cos(rot),math.sin(rot); v=[(p[0]*c-p[1]*s,p[0]*s+p[1]*c,p[2]) for p in v]
    return [(p[0]+off[0],p[1]+off[1],p[2]+off[2]) for p in v]
def box(m,lo,hi,rot=0,off=(0,0,0),bev=0.0,skip=''):
    x0,y0,z0=lo; x1,y1,z1=hi
    if bev>0:
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(x1-x0,y1-y0,z1-z0),verts=bm.verts); bmesh.ops.translate(bm,vec=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),verts=bm.verts)
        bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=1,affect='EDGES'); bm.verts.index_update(); v=[tuple(p.co) for p in bm.verts]; f=[[q.index for q in g.verts] for g in bm.faces]; bm.free()
    else:
        v=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]; f=[q for k,q in {'d':[0,3,2,1],'u':[4,5,6,7],'s':[0,1,5,4],'n':[2,3,7,6],'w':[3,0,4,7],'e':[1,2,6,5]}.items() if k not in skip]
    cur.add(m,xf(v,rot,off),f)
def quad(m,a,b,c,d,rect=None):
    """a b c d counter-clockwise from bottom left; rect = name in the atlas"""
    uv=None
    if rect: x,y,w,h=AT[rect]; uv=[[(x,y),(x+w,y),(x+w,y+h),(x,y+h)]]
    cur.add('posters' if rect in PO else m,[a,b,c,d],[[0,1,2,3]],uv)
def panel(rect,p,right,w,h,th=.012,frame=None,fw=.03):
    """picture on a wall: p = centre on the wall, right = unit vector to the viewer's right"""
    r=Vector(right); u=Vector((0,0,1)); n=r.cross(u); c=Vector(p)+n*th; e=lambda a,b: tuple(c+r*a+u*b); quad('atlas',e(-w/2,-h/2),e(w/2,-h/2),e(w/2,h/2),e(-w/2,h/2),rect)
    if frame:
        for (a0,b0,a1,b1) in((-w/2-fw,-h/2-fw,w/2+fw,-h/2),(-w/2-fw,h/2,w/2+fw,h/2+fw),(-w/2-fw,-h/2,-w/2,h/2),(w/2,-h/2,w/2+fw,h/2)):
            P=[Vector(p)+r*a+u*b+n*k for k in(0,th+.012) for a,b in((a0,b0),(a1,b0),(a1,b1),(a0,b1))]; cur.add(frame,P,[[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])
def poster(rect,p,right,w,h,tilt=0,th=.006):
    r0=Vector(right); u0=Vector((0,0,1)); n=r0.cross(u0); c=Vector(p)+n*th; r=r0*math.cos(tilt)+u0*math.sin(tilt); u=u0*math.cos(tilt)-r0*math.sin(tilt); e=lambda a,b,k=0: tuple(c+r*a+u*b+n*k); quad('atlas',e(-w/2,-h/2),e(w/2,-h/2),e(w/2,h/2),e(-w/2,h/2),rect)
    for sx in(-1,1):
        x,z=sx*(w/2-.02),h/2-.01; quad('tape',e(x-.04,z-.018,.002),e(x+.04,z-.006,.002),e(x+.04,z+.024,.002),e(x-.04,z+.012,.002))
def pillow(m,lo,hi,rot=0,off=(0,0,0)): box(m,lo,hi,rot,off,min(hi[2]-lo[2],hi[0]-lo[0])*.42)
def cyl(m,a,b,r,n=10,r2=None,cap=True):
    a,b=Vector(a),Vector(b); r2=r if r2 is None else r2; d=(b-a).normalized(); t=d.orthogonal().normalized(); s=d.cross(t); v=[]; 
    for c,q in((a,r),(b,r2)): v+=[c+(t*math.cos(i*2*math.pi/n)+s*math.sin(i*2*math.pi/n))*q for i in range(n)]
    f=[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]
    if cap: f+=[list(range(n))[::-1],list(range(n,2*n))]
    cur.add(m,v,f)
def skin(p0,p1,ops,m,z0=0,z1=H,low=None,lz=1.25):
    """one-sided wall from p0 to p1 (visible from its left side), with openings (u0,u1,z0,z1)"""
    p0,p1=Vector((*p0,0)),Vector((*p1,0)); L=(p1-p0).length; d=(p1-p0)/L; us=sorted({0,L,*[o[i] for o in ops for i in(0,1)]}); zs=sorted({z0,z1,*([lz,lz+.06] if low else []),*[o[i] for o in ops for i in(2,3)]})
    for i in range(len(us)-1):
        for j in range(len(zs)-1):
            u,w=(us[i]+us[i+1])/2,(zs[j]+zs[j+1])/2
            if any(o[0]<u<o[1] and o[2]<w<o[3] for o in ops): continue
            a,b=p0+d*us[i],p0+d*us[i+1]; q=lambda p,z: (p.x,p.y,z); mm=m if not low or w>lz+.06 else (low if w<lz else 'trim')
            quad(mm,q(b,zs[j]),q(a,zs[j]),q(a,zs[j+1]),q(b,zs[j+1]))
def reveal(axis,c0,c1,o,m='white'):
    """lining of an opening through a wall; axis 'x' = wall runs along x at y c0..c1"""
    u0,u1,z0,z1=o; P=(lambda u,c,z:(u,c,z)) if axis=='x' else (lambda u,c,z:(c,u,z))
    fs=[[P(u0,c0,z0),P(u0,c1,z0),P(u0,c1,z1),P(u0,c0,z1)],[P(u1,c1,z0),P(u1,c0,z0),P(u1,c0,z1),P(u1,c1,z1)],[P(u0,c0,z1),P(u0,c1,z1),P(u1,c1,z1),P(u1,c0,z1)],[P(u0,c1,z0),P(u0,c0,z0),P(u1,c0,z0),P(u1,c1,z0)]]
    mid=Vector(P((u0+u1)/2,(c0+c1)/2,(z0+z1)/2))
    for f in fs:
        p=[Vector(q) for q in f]; n=(p[1]-p[0]).cross(p[2]-p[0]); f=f if n.dot(mid-p[0])>0 else f[::-1]; cur.add(m,f,[[0,1,2,3]])
def window(o,c,axis='x',mull=2,fr=.05,m='white'):
    u0,u1,z0,z1=o; y0,y1=c-.03,c+.03
    def b(a0,a1,h0,h1): box(m,(a0,y0,h0) if axis=='x' else (y0,a0,h0),(a1,y1,h1) if axis=='x' else (y1,a1,h1))
    b(u0,u1,z0,z0+fr); b(u0,u1,z1-fr,z1); b(u0,u0+fr,z0+fr,z1-fr); b(u1-fr,u1,z0+fr,z1-fr)
    for i in range(1,mull): x=u0+(u1-u0)*i/mull; b(x-fr/2,x+fr/2,z0+fr,z1-fr)
    zt=z0+(z1-z0)*.72; b(u0+fr,u1-fr,zt-.02,zt+.02)
def radiator(x0,x1,y,s=1):
    n=int((x1-x0)/.09)
    for i in range(n): box('white',(x0+i*.09,min(y,y+.09*s),.16),(x0+i*.09+.07,max(y,y+.09*s),.78),bev=.014)
def door(axis,c,u0,u1,face,sign=None,col='door',h=2.1):
    """closed door leaf with frame, on a wall face at coordinate c; face=+1/-1 = side the viewer is on"""
    P=(lambda u,d,z:(u,c+d*face,z)) if axis=='x' else (lambda u,d,z:(c+d*face,u,z))
    def b(m,a0,a1,z0,z1,d0,d1,bev=0): p,q=P(a0,d0,z0),P(a1,d1,z1); box(m,tuple(map(min,p,q)),tuple(map(max,p,q)),bev=bev)
    b(col,u0,u1,.01,h,0,.03); 
    for z0,z1 in((.18,.95),(1.08,h-.18)): b(col,u0+.12,u1-.12,z0,z1,.03,.045,.012)
    for a0,a1 in((u0-.09,u0),(u1,u1+.09)): b('trim' if 0 else 'white',a0,a1,0,h+.09,0,.06)
    b('white',u0,u1,h,h+.09,0,.06); b('chrome',u1-.12,u1-.09,1.0,1.03,.03,.09); b('chrome',u1-.24,u1-.09,1.0,1.03,.08,.10)
    if sign: r=(1,0,0) if (axis=='x' and face<0) else (-1,0,0); panel(sign,P((u0+u1)/2,.045,1.72),r,.44,.11)
def lamps(pts,dx=1.2,dy=.16):
    for x,y in pts: box('white',(x-dx/2-.05,y-dy/2-.04,H-.07),(x+dx/2+.05,y+dy/2+.04,H-.002),skip='u'); box('lamp',(x-dx/2,y-dy/2,H-.085),(x+dx/2,y+dy/2,H-.07),skip='u')
def curtain(x0,x1,y,z0=.75,z1=2.8,amp=.035):
    n=max(6,int((x1-x0)/.035)); v=[];f=[]
    for i in range(n+1):
        x=x0+(x1-x0)*i/n; 
        for k in range(3): v.append((x,y+math.sin(i*1.15)*amp*(1-.25*k)+.01*math.sin(i*2.7+k),z0+(z1-z0)*k/2))
    for i in range(n):
        for k in range(2): a=i*3+k; f.append([a+3,a,a+1,a+4]); 
    cur.add('curtain',v,f); cur.add('curtain',[(p[0],p[1]-.006,p[2]) for p in v],[q[::-1] for q in f])
def bench_desk(x,y,seat=True,w=1.25):
    """two-seat school bench, pupils face -x (towards the board)"""
    o=(x,y,0); box('oak',(-.24,-w/2,.70),(.24,w/2,.735),off=o,bev=.008); box('oak',(.19,-w/2+.03,.42),(.21,w/2-.03,.70),off=o) if 0 else box('oak',(-.21,-w/2+.04,.30),(-.19,w/2-.04,.70),off=o)
    box('ply',(-.18,-w/2+.05,.56),(.2,w/2-.05,.575),off=o)
    for s in(-1,1):
        q=s*(w/2-.07); box('steel',(-.20,q-.015,.02),(-.17,q+.015,.70),off=o); box('steel',(.17,q-.015,.02),(.20,q+.015,.70),off=o); box('steel',(-.22,q-.015,0),(.78,q+.015,.03),off=o); box('steel',(.66,q-.015,.03),(.69,q+.015,.43),off=o); box('steel',(.74,q-.015,.40),(.765,q+.015,.80),off=o); box('steel',(.46,q-.015,.40),(.765,q+.015,.425),off=o)
    box('oak',(.42,-w/2,.425),(.74,w/2,.455),off=o,bev=.007); box('oak',(.745,-w/2,.60),(.77,w/2,.80),off=o,bev=.006)
    collide((x-.25,y-w/2,0),(x+.25,y+w/2,.75)); collide((x+.42,y-w/2,0),(x+.78,y+w/2,.8))
def book(x,y,z,rot,i,flat=True,w=.17,d=.24,h=.028):
    r='book%d'%i; X,Y,W,Hh=AT[r]; u=[(X+W*.05,Y+Hh*.05),(X+W*.1,Y+Hh*.05),(X+W*.1,Y+Hh*.1),(X+W*.05,Y+Hh*.1)]; v=xf([(-w/2,-d/2,0),(w/2,-d/2,0),(w/2,d/2,0),(-w/2,d/2,0),(-w/2,-d/2,h),(w/2,-d/2,h),(w/2,d/2,h),(-w/2,d/2,h)],rot,(x,y,z)); cur.add('atlas',v,[[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],[u]*5)
def paper(x,y,z,rot,rect='note2',w=.21,h=.29): v=xf([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],rot,(x,y,z)); quad('atlas',*v,rect)
def spines(x0,x1,y,z,h=.24,axis='x',face=-1,seed=0):
    r=random.Random(seed); u=x0
    while u<x1-.06:
        w=r.uniform(.028,.05); hh=h*r.uniform(.8,1); i=r.randrange(16); X,Y,W,Hh=AT['book%d'%i]
        P=(lambda a,d,z_:(a,y+d,z_)) if axis=='x' else (lambda a,d,z_:(y+d,a,z_)); a,b=(u,u+w) if (axis=='x')==(face<0) else (u+w,u)
        quad('atlas',P(a,0,z),P(b,0,z),P(b,0,z+hh),P(a,0,z+hh),'book%d'%i); q=[P(a,0,z+hh),P(b,0,z+hh),P(b,.17*-face,z+hh),P(a,.17*-face,z+hh)]; cur.add('atlas',q,[[0,1,2,3]],[[(X+W*.05,Y+Hh*.05)]*4]); u+=w+.002
def room(x0,x1,y0,y1,ops,floor='floor',low='wall_low',up='wall_up'):
    """ops: dict side-> openings in world coordinate along that side"""
    skin((x0,y0),(x1,y0),[(a-x0,b-x0,c,d) for a,b,c,d in ops.get('s',[])],up,low=low); skin((x1,y0),(x1,y1),[(a-y0,b-y0,c,d) for a,b,c,d in ops.get('e',[])],up,low=low)
    skin((x1,y1),(x0,y1),[(x1-b,x1-a,c,d) for a,b,c,d in ops.get('n',[])],up,low=low); skin((x0,y1),(x0,y0),[(y1-b,y1-a,c,d) for a,b,c,d in ops.get('w',[])],up,low=low)
    quad(floor,(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)); quad('ceil',(x0,y1,H),(x1,y1,H),(x1,y0,H),(x0,y0,H))
    for side,(a,b,c) in {'s':(x0,x1,y0),'n':(x0,x1,y1),'w':(y0,y1,x0),'e':(y0,y1,x1)}.items():     # skirting
        cuts=sorted([(o[0],o[1]) for o in ops.get(side,[]) if o[2]<.1]); u=a
        for q0,q1 in cuts+[(b,b)]:
            if q0>u: s=.02 if side in 'sw' else -.02; box('trim',(u,min(c,c+s),0) if side in 'sn' else (min(c,c+s),u,0),(q0,max(c,c+s),.10) if side in 'sn' else (max(c,c+s),q0,.10))
            u=q1
def wallcol(axis,c0,c1,a,b,ops=()):
    u=a
    for q0,q1,z0,z1 in sorted(o for o in ops if o[2]<.1): collide((u,c0,0) if axis=='x' else (c0,u,0),(q0,c1,H) if axis=='x' else (c1,q0,H)); u=q1
    collide((u,c0,0) if axis=='x' else (c0,u,0),(b,c1,H) if axis=='x' else (c1,b,H))
# ------------------------------------------------------------------ openings
W=lambda a,b:(a,b,.95,2.65)
CW=[W(-4.3,-2.0),W(-1.15,1.15),W(2.0,4.3)]; D1=(-4.4,-3.4,0,2.12); D2=(-9.6,-8.6,0,2.12); TW=[W(-12.2,-10.2),W(-9.0,-7.0)]
HE=(.75,2.45,0,2.3); HW=(.75,2.45,0,2.3); HN=[W(x,x+2) for x in(-12,-7,-2,3,8,12.6)]; KD=(17.0,18.8,0,2.3); KW=[W(19.6,21.4),W(21.9,23.6)]
def classroom():
    zone('class'); room(-5,5,-7,0,{'s':CW,'n':[D1]}); reveal('x',0,.2,D1,'door')
    for o in CW: reveal('x',-7.2,-7,o); window(o,-7.12); box('white',(o[0]-.06,-7.02,.91),(o[1]+.06,-6.84,.95),bev=.006); radiator(o[0]+.35,o[1]-.35,-6.97)
    for o in CW: curtain(o[0]-.32,o[0]+.12,-6.86); curtain(o[1]-.12,o[1]+.32,-6.86); 
    box('steel',(-4.9,-6.875,2.80),(4.9,-6.855,2.82))
    # blackboard wall (west)
    w,h,cy,cz=3.8,1.33,-3.6,1.72; panel('board',(-5,cy,cz),(0,1,0),w,h,.02,'door',.07); box('door',(-5,cy-w/2-.07,cz-h/2-.12),(-4.87,cy+w/2+.07,cz-h/2-.07),bev=.006)
    panel('flag',(-5,cy-.05,2.80),(0,1,0),.60,.40,.012,'door',.02); panel('mars',(-5,cy+.75,2.78),(0,1,0),.33,.44,.012,'door',.025); panel('clockface',(-5,cy-1.0,2.80),(0,1,0),.34,.34,.03,'dark',.012)
    # platform + teacher desk
    box('oak',(-4.98,-6.2,0),(-3.75,-1.35,.12),skip='dw'); collide((-5,-6.2,0),(-3.75,-1.35,.12))
    o=(-4.05,-5.75,.12); box('oak',(-.33,-.62,.72),(.33,.62,.755),off=o,bev=.008); box('ply',(.28,-.58,.06),(.31,.58,.72),off=o); box('ply',(-.3,-.60,.0),(.31,-.57,.72),off=o); box('ply',(-.3,.57,0),(.31,.60,.72),off=o); collide((-4.4,-6.4,0),(-3.7,-5.1,.9))
    book(-4.05,-6.12,.876,.2,3); book(-4.06,-6.11,.904,-.1,9); paper(-4.0,-5.6,.877,1.4,'note2')
    # benches: 3 columns, 3 rows; the front middle one is the boys' table (built separately as the hero desk)
    for i,x in enumerate((-2.15,-.35,1.45)):
        for j,y in enumerate((-5.75,-3.6,-1.45)):
            if (i,j)!=(2,0): bench_desk(x,y)
    r=random.Random(4)
    for x,y in((-2.2,-5.95),(-.4,-3.35),(1.42,-1.7),(-.35,-1.2),(-2.15,-1.3)): book(x,y,.737,r.uniform(-.6,.6)+1.57,r.randrange(16)); paper(x+.05,y+.33,.737,1.57+r.uniform(-.3,.3),'note%d'%r.choice((2,2,4)))
    # the boys' own table: last row, by the window
    X,Y=2.9,-5.6; o=(X,Y,0); box('oak',(-.30,-1.05,.70),(.30,1.05,.74),off=o,bev=.008); box('oak',(-.27,-1.0,.28),(-.245,1.0,.70),off=o)
    for s in(-1,1): box('steel',(-.26,s*.96-.02,0),(-.22,s*.96+.02,.70),off=o); box('steel',(.22,s*.96-.02,0),(.26,s*.96+.02,.70),off=o); box('steel',(-.26,s*.96-.02,.0),(.26,s*.96+.02,.035),off=o)
    box('oak',(.42,-1.05,.405),(.76,1.05,.44),off=o,bev=.008)
    for s in(-.9,0,.9): box('steel',(.46,s-.02,0),(.49,s+.02,.405),off=o); box('steel',(.69,s-.02,0),(.72,s+.02,.405),off=o)
    for k,s in enumerate((-.80,0,.80)): pillow(('cush_y','cush_r','cush_b')[k],(.40,s-.23,.44),(.79,s+.23,.505),off=o)
    collide((X-.3,Y-1.05,0),(X+.3,Y+1.05,.78)); collide((X+.42,Y-1.05,0),(X+.76,Y+1.05,.5)); book(X+.08,Y-.92,.741,1.5,1); book(X+.07,Y-.91,.769,1.7,4)
    # ... and the corner behind it: posters, speakers, a rug, cushions, a string of lights
    w=5-.004
    for q,yy,zz,ww,tl in(('poster0',-6.42,1.93,.60,-.03),('poster1',-5.72,2.02,.58,.025),('poster2',-5.03,1.90,.60,-.015),('poster3',-4.37,2.0,.56,.04)): poster(q,(w,yy,zz),(0,-1,0),ww,ww*1.397,tl)
    poster('corner',(w,-5.72,2.68),(0,-1,0),.46,.2875,-.03); poster('mag1',(w,-5.38,1.33),(0,-1,0),.17,.23,.09)
    for yy in(-6.62,-4.42): box('dark',(4.60,yy-.19,.0),(4.96,yy+.19,.98),bev=.012); quad('atlas',(4.596,yy+.175,.02),(4.596,yy-.175,.02),(4.596,yy-.175,.96),(4.596,yy+.175,.96),'speaker'); collide((4.58,yy-.2,0),(5,yy+.2,1))
    # a crate with the tape player on it
    for zz in(.02,.16,.30): box('oak',(4.50,-5.98,zz),(4.93,-5.06,zz+.11),bev=.006)
    box('ply',(4.48,-6.0,.42),(4.95,-5.04,.45),bev=.004); collide((4.46,-6.02,0),(5,-5.02,.6))
    box('red',(4.58,-5.86,.45),(4.80,-5.18,.76),bev=.025); box('dark',(4.574,-5.83,.48),(4.582,-5.62,.70),bev=.002); box('dark',(4.574,-5.42,.48),(4.582,-5.21,.70),bev=.002)
    for yy in(-5.725,-5.315): cyl('chrome',(4.576,yy,.59),(4.566,yy,.59),.088,24); cyl('dark',(4.567,yy,.59),(4.562,yy,.59),.078,24); cyl('chrome',(4.563,yy,.59),(4.556,yy,.59),.026,14)
    box('white',(4.572,-5.60,.66),(4.581,-5.44,.70)); box('dark',(4.572,-5.60,.49),(4.581,-5.44,.60)); [cyl('chrome',(4.576,-5.585+k*.043,.63),(4.560,-5.585+k*.043,.63),.012,12) for k in range(4)]; box('chrome',(4.67,-5.80,.80),(4.70,-5.24,.825),bev=.006); [box('chrome',(4.67,yy-.012,.75),(4.70,yy+.012,.815)) for yy in(-5.79,-5.25)]
    box('rug',(3.80,-6.80,.0),(4.55,-4.25,.012)); [box('rug2',(3.80,yy,.0),(4.55,yy+.05,.0135)) for yy in(-6.70,-6.52,-5.60,-5.42,-4.53,-4.35)]
    pillow('cush_b',(-.24,-.24,.0),(.24,.24,.13),.3,(4.18,-6.40,.012)); pillow('cush_y',(-.23,-.23,.0),(.23,.23,.13),-.4,(4.20,-4.72,.012)); 
    n=26; P=[(4.965,-6.93+i*(2.72/(n-1)),2.98-.10*abs(math.sin(i/(n-1)*math.pi*3))) for i in range(n)]
    for i in range(n-1): cyl('dark',P[i],P[i+1],.004,4,cap=False)
    for p in P[1:-1]: box('bulb',(p[0]-.016,p[1]-.012,p[2]-.045),(p[0]+.008,p[1]+.012,p[2]-.008),bev=.008)
    # back wall: map, cupboards
    for y0 in(-2.0,-1.05): box('ply',(4.55,y0,0),(4.98,y0+.92,1.95),bev=.008); box('door',(4.535,y0+.03,.08),(4.55,y0+.45,1.9),bev=.004); box('door',(4.535,y0+.47,.08),(4.55,y0+.89,1.9),bev=.004); box('chrome',(4.51,y0+.42,.95),(4.535,y0+.435,1.10)); box('chrome',(4.51,y0+.485,.95),(4.535,y0+.50,1.10))
    collide((4.5,-2.05,0),(5,-.1,2)); spines(-1.9,-1.2,4.62,1.95,.24,'y',-1,2)
    panel('map',(5,-3.08,1.95),(0,-1,0),1.75,1.01,.015,'door'); panel('periodic',(3.65,0,1.95),(1,0,0),1.5,.857,.015,'dark',.02)
    # north wall (corridor side): cork board with notes, coat hooks
    cx=1.2; box('cork',(cx-.95,-.03,1.35),(cx+.95,0,2.35),skip='n'); 
    for (a0,b0,a1,b1) in((-1.0,1.30,1.0,1.36),(-1.0,2.34,1.0,2.40),(-1.0,1.36,-.94,2.34),(.94,1.36,1.0,2.34)): box('door',(cx+a0,-.045,b0),(cx+a1,0,b1))
    for i,(a,b,t) in enumerate(((-.68,1.98,.06),(-.34,2.02,-.05),(.02,1.95,.03),(.42,2.0,-.08),(.74,1.72,.05),(-.5,1.58,-.04),(.2,1.60,.07))): 
        r_=Vector((-math.cos(t),0,math.sin(t))); u=Vector((math.sin(t),0,math.cos(t))) if 0 else Vector((math.sin(t),0,math.cos(t))); c=Vector((cx+a,-.036,b)); e=lambda p,q: tuple(c+Vector((p*math.cos(t),0,p*math.sin(t)))+Vector((-q*math.sin(t),0,q*math.cos(t)))); quad('atlas',e(-.12,-.15),e(.12,-.15),e(.12,.15),e(-.12,.15),'note%d'%(i%6))
    box('door',(-2.6,-.03,1.60),(-.4,0,1.72),bev=.004)
    for i in range(8): cyl('chrome',(-2.45+i*.28,-.03,1.66),(-2.45+i*.28,-.10,1.69),.008,6)
    cyl('steel',(-4.72,-1.05,.0),(-4.72,-1.05,.34),.12,14,.15); cyl('dark',(-4.72,-1.05,.33),(-4.72,-1.05,.341),.135,14); collide((-4.9,-1.2,0),(-4.55,-.9,.4))
    lamps([(-2.8,-5.3),(-2.8,-1.9),(1.2,-5.3),(1.2,-1.9)])
    # open door leaf against the wall
    box('door',(-4.44,-1.0,.01),(-4.40,-.02,2.1),bev=.006); box('chrome',(-4.40,-.95,1.0),(-4.34,-.80,1.03)); collide((-4.46,-1.0,0),(-4.38,0,2.1))
    wallcol('x',-7.2,-7,-5.2,5.2); wallcol('x',0,.2,-5.2,16.2,[D1]); collide((-5.2,-7,0),(-5,0,H)); collide((5,-7,0),(5.2,0,H))
def hall():
    zone('hall'); room(-14,16,.2,3.2,{'n':HN,'s':[D1,D2],'w':[HW],'e':[HE]}); reveal('y',-14.2,-14,HW,'white'); reveal('y',16,16.2,HE,'white')
    for o in HN: reveal('x',3.2,3.4,o); window(o,3.32); box('white',(o[0]-.06,3.04,.91),(o[1]+.06,3.22,.95),bev=.006); radiator(o[0]+.4,o[1]-.4,3.17,-1)
    lamps([(x,1.7) for x in(-11.5,-6.5,-1.5,3.5,8.5,13)])
    door('x',.2,7.0,8.0,1,'door1'); door('x',.2,12.4,13.4,1,'door3'); door('x',.2,-13.2,-12.2,1,'door5'); panel('door0',(-2.9,.2,2.0),(-1,0,0),.44,.11,.02,'white',.012); panel('door2',(-8.1,.2,2.0),(-1,0,0),.62,.155,.02,'white',.012)
    for u0,u1 in(D1[:2],D2[:2]):
        for a,b in((u0-.09,u0),(u1,u1+.09)): box('white',(a,.2,0),(b,.26,2.21))
        box('white',(u0,.2,2.12),(u1,.26,2.21))
    # lockers, trophy case, notice board, benches, plants
    for i in range(8):
        x=.6+i*.42; box('plastic_blue',(x,.2,.06),(x+.40,.62,1.85),bev=.008); 
        for k in range(4): box('dark',(x+.10,.615,1.55+k*.05),(x+.30,.624,1.565+k*.05))
        box('chrome',(x+.32,.62,1.0),(x+.345,.645,1.12))
    box('dark',(.6,.22,0),(3.96,.58,.06)); collide((.58,.2,0),(3.98,.63,1.9))
    x0=9.0; box('ply',(x0,.2,0),(x0+2.2,.62,.8),bev=.008); box('ply',(x0,.2,2.0),(x0+2.2,.62,2.08),bev=.006); box('ply',(x0,.2,.8),(x0+.04,.62,2.0)); box('ply',(x0+2.16,.2,.8),(x0+2.2,.62,2.0)); box('ply',(x0+.04,.2,.8),(x0+2.16,.22,2.0)); box('white',(x0+.04,.24,1.38),(x0+2.16,.60,1.395)); collide((x0-.02,.2,0),(x0+2.22,.63,2.1))
    gold='paint_y'
    for i,(a,z) in enumerate(((.35,.8),(.9,.8),(1.5,.8),(1.85,.8),(.6,1.395),(1.2,1.395),(1.7,1.395))): s=.8+.35*((i*7)%3)/2; p=(x0+a,.42,z); cyl('dark',p,(p[0],p[1],z+.05*s),.05*s,10); cyl(gold,(p[0],p[1],z+.05*s),(p[0],p[1],z+.14*s),.014*s,8,.02*s); cyl(gold,(p[0],p[1],z+.14*s),(p[0],p[1],z+.30*s),.03*s,12,.075*s)
    cx=-5.9; box('cork',(cx-.9,.2,1.25),(cx+.9,.225,2.3))
    for (a0,b0,a1,b1) in((-.95,1.20,.95,1.26),(-.95,2.29,.95,2.35),(-.95,1.26,-.89,2.29),(.89,1.26,.95,2.29)): box('white',(cx+a0,.2,b0),(cx+a1,.24,b1))
    for i,(a,b) in enumerate(((-.6,1.95),(-.25,1.9),(.12,1.97),(.55,1.92),(-.45,1.52),(0,1.5),(.45,1.53))): panel('note%d'%((i+3)%6),(cx+a,.226,b),(-1,0,0),.25,.31,.006)
    for x in(-11.2,5.5): 
        box('oak',(x-.75,.32,.42),(x+.75,.68,.46),bev=.008); [box('steel',(x+s*.6-.02,.34,0),(x+s*.6+.02,.66,.42)) for s in(-1,1)]; collide((x-.75,.3,0),(x+.75,.7,.5))
    panel('map',(5.5,.2,1.9),(-1,0,0),1.5,.87,.02,'door'); panel('mars',(-11.2,.2,1.9),(-1,0,0),.5,.66,.02,'door')
    wallcol('x',3.2,3.4,-14.2,16.2); wallcol('x',0,.2,-14.2,-5.2,[D2]); wallcol('y',-14.2,-14,.2,3.2,[HW]); wallcol('y',16,16.2,.2,3.2,[HE])
    for x in range(-14,17,5): box('ceil',(x-.12 if x>-14 else x,.2,H-.22),(x+.12 if x<16 else x,3.2,H))
    # teachers' room
    room(-13,-6,-5,0,{'s':TW,'n':[D2]},'floor','wall_low'); reveal('x',0,.2,D2,'door')
    for o in TW: reveal('x',-5.2,-5,o); window(o,-5.12); box('white',(o[0]-.06,-5.02,.91),(o[1]+.06,-4.84,.95),bev=.006); curtain(o[0]-.3,o[0]+.15,-4.88); curtain(o[1]-.15,o[1]+.3,-4.88)
    o=(-9.6,-2.9,0); box('oak',(-1.35,-.55,.72),(1.35,.55,.765),off=o,bev=.01); [box('ply',(a-.03,-.45,0),(a+.03,.45,.72),off=o) for a in(-1.15,1.15)]; box('ply',(-1.15,-.02,.35),(1.15,.02,.72),off=o); collide((-10.95,-3.45,0),(-8.25,-2.35,.8))
    book(-10.5,-3.0,.767,.4,5); book(-10.5,-3.0,.795,.2,11); book(-10.52,-2.99,.823,.5,2); paper(-10.0,-2.75,.768,.1); paper(-9.3,-3.1,.768,-.3)
    for i in range(2):
        y=-1.9+i*1.0 if 0 else -4.6+i*1.5; box('ply',(-12.98,y,0),(-12.6,y+1.4,2.0),skip='e'); [box('ply',(-12.98,y+.03,z),(-12.58,y+1.37,z+.025)) for z in(.05,.5,.95,1.4,1.97)]; box('ply',(-12.98,y,0),(-12.58,y+.03,2.0)); box('ply',(-12.98,y+1.37,0),(-12.58,y+1.4,2.0)); [spines(y+.05,y+1.35-.3*((k+i)%2),-12.63,z,.30,'y',1,k+i*9) for k,z in enumerate((.075,.525,.975,1.425))]
    collide((-13,-4.6,0),(-12.55,-1.7,2)); panel('periodic',(-6,-2.5,1.9),(0,-1,0),1.3,.74,.015,'dark',.02); panel('clockface',(-9.6,-5,2.8),(-1,0,0),.34,.34,.03,'dark',.012); lamps([(-9.6,-2.6)])
    box('white',(-6.5,-4.85,0),(-6.05,-4.0,.85),bev=.01); collide((-6.55,-4.9,0),(-6,-3.95,.9)); cyl('chrome',(-6.28,-4.6,.85),(-6.28,-4.6,1.12),.09,14,.07); cyl('red',(-6.3,-4.25,.85),(-6.3,-4.25,.93),.035,10,.045)
    box('door',(-9.64,-1.0,.01),(-9.60,-.02,2.1),bev=.006); collide((-9.66,-1.0,0),(-9.58,0,2.1))
    collide((-13.2,-5,0),(-13,0,H)); collide((-6,-5,0),(-5.8,0,H)); collide((-13.2,-5.2,0),(-5.8,-5,H))
def kantin():
    zone('kantin'); room(16.2,24,-7,3.2,{'s':[KD]+KW,'w':[HE]},'floor','wall_low')
    reveal('x',-7.2,-7,KD); [ (reveal('x',-7.2,-7,o),window(o,-7.12),box('white',(o[0]-.06,-7.02,.91),(o[1]+.06,-6.84,.95),bev=.006),radiator(o[0]+.3,o[1]-.3,-6.97)) for o in KW ]
    panel('kantin',(24,-.4,2.72),(0,-1,0),2.6,.65,.05,'white',.03)
    # counter along the east wall
    x=22.2; box('ply',(x,-2.9,.0),(x+.55,2.2,1.0),skip='d'); box('oak',(x-.06,-2.96,1.0),(x+.61,2.26,1.05),bev=.01); 
    for i in range(6): box('red' if i%2 else 'white',(x-.012,-2.85+i*.84,.12),(x,-2.85+i*.84+.80,.92),bev=.004)
    collide((x-.06,-3,0),(x+.62,2.3,1.05)); box('ply',(23.62,-3.4,.95),(23.98,2.4,.98)) 
    for z in(1.3,1.7,2.1):
        box('oak',(23.68,-3.4,z),(23.98,1.2,z+.03)); r=random.Random(int(z*10)); y=-3.3
        while y<1.0:
            w=r.uniform(.14,.22); h=r.uniform(.16,.26); i=r.randrange(4); quad('atlas',(23.72,y+w,z+.03),(23.72,y,z+.03),(23.72,y,z+.03+h),(23.72,y+w,z+.03+h),'box%d'%i); X,Y,W_,Hh=AT['box%d'%i]; cur.add('atlas',[(23.72,y,z+.03+h),(23.95,y,z+.03+h),(23.95,y+w,z+.03+h),(23.72,y+w,z+.03+h)],[[0,1,2,3][::-1]],[[(X+.008,Y+.004)]*4]); y+=w+r.uniform(.01,.05)
    panel('menu',(24,2.35,1.85),(0,-1,0),.95,1.19,.03,'door',.05)
    # drinks fridge, tost machine, tea urn
    box('red',(23.2,-6.6,0),(23.96,-5.7,2.0),bev=.015); quad('atlas',(23.19,-5.75,1.62),(23.19,-6.55,1.62),(23.19,-6.55,1.94),(23.19,-5.75,1.94),'cola'); box('window_dark',(23.185,-6.54,.2),(23.2,-5.76,1.58)); collide((23.1,-6.65,0),(24,-5.65,2))
    for k in range(4):
        for j in range(6): yy=-6.46+j*.13; cyl('dark',(23.155,yy,.25+k*.34),(23.155,yy,.43+k*.34),.03,8); cyl('red' if (j+k)%3 else 'paint_y',(23.15,yy,.30+k*.34),(23.15,yy,.38+k*.34),.0325,8)
    box('chrome',(22.30,-2.6,1.05),(22.65,-2.0,1.17),bev=.012); box('steel',(22.30,-2.6,1.19),(22.65,-2.0,1.30),bev=.02); cyl('dark',(22.28,-2.5,1.27),(22.20,-2.5,1.30),.012,6); cyl('chrome',(22.5,1.7,1.05),(22.5,1.7,1.55),.15,18,.14); cyl('chrome',(22.5,1.7,1.55),(22.5,1.7,1.62),.14,18,.05); cyl('dark',(22.34,1.7,1.16),(22.28,1.7,1.16),.014,6)
    for tx,ty in((18.2,-3.6),(20.4,-4.6),(18.6,-.6)):
        cyl('white',(tx,ty,.72),(tx,ty,.75),.42,24); cyl('chrome',(tx,ty,.03),(tx,ty,.72),.035,10); cyl('steel',(tx,ty,0),(tx,ty,.03),.24,18); collide((tx-.36,ty-.36,0),(tx+.36,ty+.36,.76))
        for k in range(4): a=k*math.pi/2+.6+tx; sx,sy=tx+.72*math.cos(a),ty+.72*math.sin(a); cyl('red',(sx,sy,.44),(sx,sy,.48),.17,16); cyl('chrome',(sx,sy,.02),(sx,sy,.44),.022,8); cyl('steel',(sx,sy,0),(sx,sy,.02),.14,14); collide((sx-.12,sy-.12,0),(sx+.12,sy+.12,.5))
    panel('periodic',(16.2,-3.5,1.9),(0,1,0),1.4,.8,.015,'dark',.02) if 0 else [panel('note%d'%i,(16.2,-2.6-i*.62,1.85),(0,1,0),.42,.53,.012,'white',.015) for i in(5,0,3)]
    lamps([(18.2,-4.9),(18.2,-1.2),(20.6,-4.9),(20.6,-1.2),(20.6,1.8)]); collide((16.2,-7.2,0),(17.0,-7,H)); collide((18.8,-7.2,0),(24.2,-7,H)); collide((24,-7,0),(24.2,3.2,H)); collide((16.2,3.2,0),(24.2,3.4,H)); collide((16,-7,0),(16.2,.2,H))
def outside():
    zone('outside'); TOP=6.9
    # facades (sun side), going west -> east, visible from -y
    def up(a,b,y,xs):
        skin((b,y),(a,y),[],'facade',H+.4,TOP); 
        for x in xs: box('window_dark',(x,y-.012,4.35),(x+2.0,y+.05,5.95)); window((x,x+2.0,4.35,5.95),y-.02,mull=2); box('white',(x-.08,y-.12,4.27),(x+2.08,y+.02,4.35))
        box('facade2',(a,y-.03,H+.15),(b,y+.05,H+.42)); box('white',(a-.05,y-.14,TOP),(b+.05,y+.1,TOP+.14))
    def low(a,b,y,ops): skin((b,y),(a,y),[(b-o[1],b-o[0],o[2],o[3]) for o in ops],'facade',-.3,H+.2,low='facade2',lz=.55)
    low(-5.2,16.2,-7.2,CW+[W(6.4,8.6),W(9.6,11.8),W(12.8,15.0)]); low(16.2,24.2,-7.2,[KD]+KW); low(-14.2,-5.2,-5.2,TW)
    for o in(W(6.4,8.6),W(9.6,11.8),W(12.8,15.0)): box('window_dark',(o[0],-7.13,o[2]),(o[1],-7.05,o[3])); window(o,-7.16)
    for o in CW+KW+[W(6.4,8.6),W(9.6,11.8),W(12.8,15.0)]: box('white',(o[0]-.08,-7.34,.87),(o[1]+.08,-7.18,.95))
    for o in TW: box('white',(o[0]-.08,-5.34,.87),(o[1]+.08,-5.18,.95))
    up(-5.2,24.2,-7.2,(-4.1,-1.0,2.1,6.5,9.7,12.9,16.9,20.2)); up(-14.2,-5.2,-5.2,(-13,-9.8)); 
    skin((-14.2,-5.2),(-14.2,3.4),[(5.95,7.65,0,2.3)],'facade',-.3,H+.2,low='facade2',lz=.55); skin((-14.2,-5.2),(-14.2,3.4),[],'facade',H+.2,TOP); skin((-5.2,-7.2),(-5.2,-5.2),[],'facade',-.3,TOP); skin((24.2,3.4),(24.2,-7.2),[],'facade',-.3,TOP); skin((-14.2,3.4),(24.2,3.4),[(o[0]+14.2,o[1]+14.2,o[2],o[3]) for o in HN],'facade',-.3,TOP)
    box('white',(-14.34,-5.3,TOP),(-14.1,3.5,TOP+.14)); quad('ceil',(-14.2,-5.2,TOP),(-5.2,-5.2,TOP),(-5.2,3.4,TOP),(-14.2,3.4,TOP)); quad('ceil',(-5.2,-7.2,TOP),(24.2,-7.2,TOP),(24.2,3.4,TOP),(-5.2,3.4,TOP))
    # entrances
    box('pavers',(16.4,-8.6,-.3),(19.4,-7.2,0),skip='dn'); box('facade2',(16.6,-8.7,2.62),(19.2,-7.2,2.78)); [cyl('white',(x,-8.55,0),(x,-8.55,2.62),.05,10) for x in(16.8,19.0)]
    quad('atlas',(16.75,-8.71,2.78),(19.05,-8.71,2.78),(19.05,-8.71,3.16),(16.75,-8.71,3.16),'kantin'); box('facade2',(16.7,-8.705,2.76),(19.1,-8.62,3.19)); 
    panel('lise',(4.9,-7.24,3.42),(1,0,0),4.2,.52,.06,'facade2',.05); box('pavers',(-15.8,.3,-.3),(-14.2,2.9,0),skip='de'); box('facade2',(-15.9,.4,2.62),(-14.2,2.8,2.78))
    # yard
    quad('asphalt',(-16,-30,-.02),(26,-30,-.02),(26,-9.2,-.02),(-16,-9.2,-.02)); quad('pavers',(-19,-9.2,-.015),(26,-9.2,-.015),(26,-7.2,-.015),(-19,-7.2,-.015)); quad('pavers',(-19,-7.2,-.015),(-5.2,-7.2,-.015),(-5.2,-5.2,-.015),(-19,-5.2,-.015)); quad('pavers',(-19,-5.2,-.015),(-14.2,-5.2,-.015),(-14.2,3.4,-.015),(-19,3.4,-.015))
    def line(m,a,b,w=.08): d=(Vector(b)-Vector(a)).normalized(); n=Vector((-d.y,d.x))*w/2; a,b=Vector(a),Vector(b); quad(m,(*(a-n),-.012),(*(b-n),-.012),(*(b+n),-.012),(*(a+n),-.012))
    X0,X1,Y0,Y1=-10,16,-28,-13; [line('paint',a,b) for a,b in(((X0,Y0),(X1,Y0)),((X1,Y0),(X1,Y1)),((X1,Y1),(X0,Y1)),((X0,Y1),(X0,Y0)),((3,Y0),(3,Y1)))]
    for i in range(40): a,b=i*math.pi/20,(i+1)*math.pi/20; line('paint',(3+2.4*math.cos(a),-20.5+2.4*math.sin(a)),(3+2.4*math.cos(b),-20.5+2.4*math.sin(b)))
    for s,x in((1,X0),(-1,X1)):
        line('paint',(x,-24),(x+s*4,-24)); line('paint',(x+s*4,-24),(x+s*4,-17)); line('paint',(x+s*4,-17),(x,-17))
        for y in(-22,-19): cyl('white',(x-s*.1,y,0),(x-s*.1,y,2.1),.05,10)
        cyl('white',(x-s*.1,-22.03,2.1),(x-s*.1,-18.97,2.1),.05,10); [cyl('white',(x-s*.1,y,2.1),(x-s*1.0,y,0),.025,6) for y in(-22,-19)]; cyl('white',(x-s*1.0,-22,.02),(x-s*1.0,-19,.02),.025,6); collide((min(x-s*.1,x-s*1.05),-22.1,0),(max(x-s*.1,x-s*1.05),-18.9,2))
    # hopscotch
    for i in range(6): 
        for q in((0,) if i%3!=1 else(-.28,.28)): x,y=-13.2+q,-13+i*.56; [line('paint_y',a,b,.04) for a,b in(((x-.27,y),(x+.27,y)),((x+.27,y),(x+.27,y+.54)),((x+.27,y+.54),(x-.27,y+.54)),((x-.27,y+.54),(x-.27,y)))]
    # benches under the trees, planters, flagpole, bin
    for x,y,rot in((-9,-10.6,0),(1.2,-10.6,0),(11,-10.6,0),(20.5,-14,math.pi/2),(20.5,-19,math.pi/2)):
        o=(x,y,0)
        for k in range(4): box('oak',(-.85,-.22+k*.115,.43),(.85,-.12+k*.115,.465),rot,o,.006)
        for k in range(3): box('oak',(-.85,.25+k*.02,.56+k*.13),(.85,.275+k*.02,.66+k*.13),rot,o,.006)
        for s in(-.65,.65): box('steel',(s-.025,-.2,0),(s+.025,-.16,.43),rot,o); box('steel',(s-.025,.2,0),(s+.025,.25,.43),rot,o); box('steel',(s-.025,-.2,.39),(s+.025,.25,.43),rot,o); box('steel',(s-.025,.27,.40),(s+.025,.30,.95),rot,o)
        w=(.9,.35) if rot==0 else(.35,.9); collide((x-w[0],y-w[1],0),(x+w[0],y+w[1],.9))
    for x in(-6.8,-3.0,5.2,8.6,14.8): 
        y=-8.35; box('facade2',(x-.7,y-.35,-.02),(x+.7,y+.35,.42),bev=.02,off=(0,0,0)); box('soil',(x-.62,y-.27,.40),(x+.62,y+.27,.43)); collide((x-.75,y-.4,0),(x+.75,y+.4,.5))
    cyl('pavers',(-13.5,-18,0),(-13.5,-18,.35),.7,20,.62) if 0 else box('pavers',(-14.2,-20.7,0),(-12.8,-19.3,.3),bev=.02); cyl('white',(-13.5,-20,.3),(-13.5,-20,8.2),.05,10,.03); collide((-14.2,-20.7,0),(-12.8,-19.3,2))
    # perimeter wall and fence
    def wall(x0,y0,x1,y1): box('facade',(x0,y0,-.6),(x1,y1,.75)); box('white',(x0-.03,y0-.03,.75),(x1+.03,y1+.03,.82)); collide((x0,y0,0),(x1,y1,2.5)); L=max(x1-x0,y1-y0); n=int(L/.22); hx=x1-x0>y1-y0; cx,cy=(x0+x1)/2,(y0+y1)/2; [cyl('green',(x0+(i+.5)*L/n if hx else cx,cy if hx else y0+(i+.5)*L/n,.82),(x0+(i+.5)*L/n if hx else cx,cy if hx else y0+(i+.5)*L/n,1.75),.011,4,cap=False) for i in range(n)]; [box('green',(x0,cy-.015,z),(x1,cy+.015,z+.03)) if hx else box('green',(cx-.015,y0,z),(cx+.015,y1,z+.03)) for z in(.95,1.65)]
    wall(-19.3,-31.3,26.3,-31.1); wall(-19.3,-31.1,-19.1,3.6); wall(26.1,-31.1,26.3,3.6); collide((-19.3,3.4,0),(-14.2,3.6,3)); collide((24.2,-5,0),(26.3,-4.8,3))
TREES=[(-17.4,-12,1.05,0),(-17.2,-19,1.2,1),(-17.5,-26,1.0,2),(-6.5,-11.6,.92,1),(3.6,-11.4,.86,2),(13.6,-11.5,.95,0),(23.4,-13,1.15,2),(23.8,-20,1.05,1),(23.2,-27,1.2,0),(-10,-33.5,1.2,2),(-2,-34.5,1.35,0),(7,-33.6,1.25,1),(15,-34.8,1.3,2),(-22.5,-8,1.3,1),(-23,-17,1.2,0),(-22,-28,1.35,2),(29,-10,1.25,0),(30,-20,1.3,2),(29,-30,1.2,1),(22,-35,1.2,0),(-16,6,1.2,0),(-5,8,1.35,1),(6,7.4,1.2,2),(14,9,1.3,0),(24,7,1.25,1)]
classroom(); hall(); kantin(); outside()
json.dump({n:dict(tex=v[0],tile=v[1],tint=v[2],rough=v[3],metal=v[4],glow=EM[n][2] if n in EM else 0) for n,v in M.items()},open(R+'/assets/light/materials.json','w'))
json.dump({'colliders':[[round(v,3) for v in c] for c in COL],'trees':TREES},open(R+'/assets/light/school.json','w'))
def weld(z):
    out=[]
    for m,(V,F,U) in z.g.items():
        me=bpy.data.meshes.new(z.n+'_'+m); me.from_pydata(V,[],F); l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.array([c for f in U for c in f],np.float32).ravel()); me.materials.append(mat(m)); me.validate(); me.update(); o=bpy.data.objects.new(me.name,me); S.collection.objects.link(o); out.append(o)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in out]; bpy.context.view_layer.objects.active=out[0]; bpy.ops.object.join(); o=out[0]; o.name=z.n; o.data.name=z.n; return o
OB={k:weld(z) for k,z in Z.items()}
for k,o in OB.items(): print('ZONE',k,'faces',len(o.data.polygons),'tris',sum(len(p.vertices)-2 for p in o.data.polygons),'mats',len(o.data.materials),'area',round(sum(p.area for p in o.data.polygons)))
# ------------------------------------------------------------------ light
s=bpy.data.lights.new('sun','SUN'); s.energy=5.2; s.angle=.012; s.color=(1,.93,.80); so=bpy.data.objects.new('sun',s); so.rotation_euler=SUN.to_track_quat('Z','Y').to_euler(); S.collection.objects.link(so)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.52,.72,1,1); bg.inputs[1].default_value=1.5
g=bpy.data.meshes.new('ground'); g.from_pydata([(-90,-90,-.05),(90,-90,-.05),(90,90,-.05),(-90,90,-.05)],[],[(0,1,2,3)]); g.uv_layers.new(name='UVMap'); g.uv_layers.new(name='LM'); g.materials.append(mat('grass')); go=bpy.data.objects.new('ground',g); S.collection.objects.link(go)
for x,y,k,v in TREES:   # stand-in trees for the shadows
    bm=bmesh.new(); r=random.Random(int(x*7+y))
    for i in range(170): 
        a,b,c=r.uniform(0,6.283),math.acos(r.uniform(-1,1)),r.random()**.4; p=Vector((math.sin(b)*math.cos(a)*1.9*c,math.sin(b)*math.sin(a)*1.9*c,3.9+math.cos(b)*1.45*c))*k; n=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized(); t=n.orthogonal().normalized()*.34*k; q=n.cross(t); bm.faces.new([bm.verts.new(p+t+q),bm.verts.new(p-t+q),bm.verts.new(p-t-q),bm.verts.new(p+t-q)])
    me=bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); me.materials.append(mat('leafy')); o=bpy.data.objects.new('t',me); o.location=(x,y,0); S.collection.objects.link(o)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=.13*k,depth=3*k,location=(x,y,1.5*k)); bpy.context.object.data.materials.append(mat('bark'))
S.render.engine='CYCLES'; P=bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type='METAL'; P.get_devices(); [setattr(d,'use',d.type=='METAL') for d in P.devices]; S.cycles.device='GPU'; S.cycles.samples=SPP; S.cycles.use_denoising=MODE in('preview','pano'); S.cycles.max_bounces=8; S.cycles.diffuse_bounces=6; S.cycles.caustics_reflective=False; S.cycles.sample_clamp_indirect=6
S.view_settings.view_transform='AgX'
def shot(path,loc,tgt,lens=20,res=(1280,720)):
    c=bpy.data.cameras.new('c'); c.lens=lens; co=bpy.data.objects.new('c',c); S.collection.objects.link(co); co.location=loc; co.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.camera=co; S.render.resolution_x,S.render.resolution_y=res; S.render.filepath=path; bpy.ops.render.render(write_still=True)
if MODE=='preview':
    O=A[2]; 
    for n,a,b,l in(('c1',(4.3,-1,2.1),(-5,-4,1.1),18),('c2',(-.3,-3.2,1.75),(5,-5.9,1.25),20),('c3',(1.6,-5.6,1.35),(5,-5.6,1.35),17),('h1',(-13.3,1.9,1.7),(10,1.5,1.2),18),('k1',(16.8,2.6,2.0),(23,-3,1.0),17),('t1',(-6.5,-.4,1.9),(-11.5,-4,.8),18),('y1',(-14,-24,3.2),(8,-7,2.0),22)):
        if len(A)<4 or n in A[3].split(','): shot(f'{O}/{n}.png',a,b,l,(960,540))
def encode(img,w,h,path,scale=4.0):
    """linear light -> sqrt(light/scale) in an 8 bit png"""
    a=np.empty(w*h*4,np.float32); img.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1,:,:3]; return np.sqrt(np.clip(a/scale,0,1))
def write(path,a):
    h,w=a.shape[:2]; q=np.ones((h,w,4),np.float32); q[...,:3]=a[...,:3]; im=bpy.data.images.new('o',w,h,alpha=False); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(q[::-1].ravel()); im.filepath_raw=path; im.file_format='PNG'; im.save()
if MODE in OB or MODE=='all':
    for k,o in OB.items():
        if MODE not in(k,'all'): continue
        n=2048; me=o.data; uv=me.uv_layers.new(name='LM'); me.uv_layers.active=uv; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=0,area_weight=0,scale_to_bounds=False); bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=3/n,shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
        # baked as 2 x 2 tiles so the memory stays small
        S.render.bake.use_pass_direct=True; S.render.bake.use_pass_indirect=True; S.render.bake.use_pass_color=False; h_=n//2; full=np.zeros((n,n,3),np.float32); nl=len(me.loops); lm=np.empty(nl*2,np.float32); me.uv_layers['LM'].data.foreach_get('uv',lm); lm=lm.reshape(-1,2).copy()
        for ty in(0,1):
            for tx in(0,1):
                me.uv_layers['LM'].data.foreach_set('uv',(lm*2-np.array([tx,ty],np.float32)).ravel()); im=bpy.data.images.new('lm',h_,h_,alpha=False,float_buffer=True); im.colorspace_settings.name='Non-Color'
                for m in me.materials: nd=m.node_tree.nodes['BAKE']; nd.image=im; m.node_tree.nodes.active=nd; nd.select=True
                bpy.ops.object.bake(type='DIFFUSE',use_clear=True,margin=6); q=np.empty(h_*h_*4,np.float32); im.pixels.foreach_get(q); full[ty*h_:(ty+1)*h_,tx*h_:(tx+1)*h_]=q.reshape(h_,h_,4)[...,:3]; bpy.data.images.remove(im); print('TILE',k,tx,ty,flush=True)
        me.uv_layers['LM'].data.foreach_set('uv',lm.ravel()); np.save(R+f'/art/tex/lm_{k}.npy',full.astype(np.float16)); write(R+f'/assets/light/lm_{k}.png',np.sqrt(np.clip(full[::-1]/(6.0 if k=='outside' else 4.0),0,1)))
        me.uv_layers.active=me.uv_layers['UVMap']; bpy.ops.export_scene.gltf(filepath=R+f'/assets/models/{k}.glb',use_selection=True,export_format='GLB',export_materials='EXPORT',export_image_format='NONE',export_yup=True,export_normals=True,export_tangents=False); print('BAKED',k,flush=True)
if MODE=='probe':
    # light at chest height over the whole site: direct (sun+lamps) and indirect, for lighting the characters
    X0,Y0,X1,Y1=-24,-36,32,12; n,mh=560,480; g=bpy.data.meshes.new('pr'); g.from_pydata([(X0,Y0,1.0),(X1,Y0,1.0),(X1,Y1,1.0),(X0,Y1,1.0)],[],[(0,1,2,3)]); u=g.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',[0,0,1,0,1,1,0,1]); pm=bpy.data.materials.new('pm'); pm.use_nodes=True; nd=pm.node_tree.nodes.new('ShaderNodeTexImage'); pm.node_tree.nodes.active=nd; g.materials.append(pm); o=bpy.data.objects.new('pr',g); S.collection.objects.link(o)
    for a in('visible_diffuse','visible_glossy','visible_shadow','visible_transmission'): setattr(o,a,False)
    # terrain light map (top down, 180 m)
    for ob,wd,hd,nm,dirs in((o,n,mh,'probe_direct',(1,0)),(o,n,mh,'probe_indirect',(0,1)),(go,1024,1024,'ground',(1,1))):
        im=bpy.data.images.new(nm,wd,hd,alpha=False,float_buffer=True); im.colorspace_settings.name='Non-Color'; m=ob.data.materials[0]; q=nd if ob==o else m.node_tree.nodes['BAKE']; q.image=im; m.node_tree.nodes.active=q
        if ob==go: ob.data.uv_layers['LM'].data.foreach_set('uv',[0,0,1,0,1,1,0,1]); ob.data.uv_layers.active=ob.data.uv_layers['LM']
        S.render.bake.use_pass_direct,S.render.bake.use_pass_indirect=map(bool,dirs); S.render.bake.use_pass_color=False; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob; bpy.ops.object.bake(type='DIFFUSE',use_clear=True,margin=0); write(R+f'/assets/light/{nm}.png',encode(im,wd,hd,None,6.0)); print('PROBE',nm,flush=True)
if MODE=='pano':
    for k,p in(('class',(0,-3.5,1.5)),('hall',(0,1.7,1.5)),('kantin',(19.8,-2,1.5))):
        c=bpy.data.cameras.new('p'); c.type='PANO'; c.panorama_type='EQUIRECTANGULAR'; co=bpy.data.objects.new('p',c); co.location=p; co.rotation_euler=(math.pi/2,0,0); S.collection.objects.link(co); S.camera=co; S.render.resolution_x,S.render.resolution_y=512,256; S.view_settings.view_transform='Standard'; S.render.image_settings.file_format='OPEN_EXR'; S.render.filepath=R+f'/art/tex/pano_{k}.exr'; bpy.ops.render.render(write_still=True); im=bpy.data.images.load(R+f'/art/tex/pano_{k}.exr'); write(R+f'/assets/light/pano_{k}.png',encode(im,512,256,None,4.0)); print('PANO',k,flush=True)
