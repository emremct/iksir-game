"""Small things (cup, bottles, pens, tost...), trees, shrubs and the town. Colours live in the vertices (sqrt of linear), UV.x = material kind.
usage: blender -b -P art/props.py -- [icons]"""
import bpy,math,random,os,sys,json,numpy as np
from mathutils import Vector,Matrix,noise
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); AT=json.load(open(R+'/art/atlas.json')); PO=json.load(open(R+'/art/posters.json')); AT.update(PO); ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
SKIN,CLOTH,HAIR,LEATHER,METAL=.1,.3,.5,.7,.9
def lin(h): return tuple(((c/255+.055)/1.055)**2.4 if c>10 else c/3294.6 for c in bytes.fromhex(h))
class P:
    def __init__(s,name): s.name=name; s.g={}
    def add(s,v,f,col=(1,1,1),kind=LEATHER,mat='v',uv=None,ao=None,smooth=False):
        G=s.g.setdefault(mat,dict(v=[],f=[],c=[],u=[],s=[])); b=len(G['v']); G['v']+=[tuple(p) for p in v]; n=len(v)
        cs=col if isinstance(col,list) else [col]*n; G['c']+=[(*c,1 if ao is None else ao[i]) for i,c in enumerate(cs)]
        for k,q in enumerate(f): G['f'].append([b+i for i in q]); G['u'].append(uv[k] if uv else [(kind,1.)]*len(q)); G['s'].append(smooth)
        return s
    def lathe(s,pr,n=24,off=(0,0,0),M=None,**k):
        """pr = [(r,z,colour)]"""
        v=[];c=[];M=M or Matrix()
        for r,z,col in pr:
            for i in range(n): a=2*math.pi*i/n; v.append(M@Vector((r*math.cos(a),r*math.sin(a),z))+Vector(off)); c.append(col)
        f=[[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(len(pr)-1) for i in range(n)]
        k.setdefault('smooth',True); return s.add(v,f,c,**k)
    def box(s,lo,hi,col,rot=0,off=(0,0,0),bev=.0,**k):
        import bmesh
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=[b-a for a,b in zip(lo,hi)],verts=bm.verts); bmesh.ops.translate(bm,vec=[(a+b)/2 for a,b in zip(lo,hi)],verts=bm.verts)
        if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=2,affect='EDGES')
        bm.verts.index_update(); m=Matrix.Rotation(rot,3,'Z'); v=[m@p.co+Vector(off) for p in bm.verts]; f=[[q.index for q in g.verts] for g in bm.faces]; bm.free(); return s.add(v,f,col,**k)
    def quad(s,a,b,c,d,rect=None,mat='atlas',**k):
        if rect: x,y,w,h=AT[rect]; uv=[[(x,y),(x+w,y),(x+w,y+h),(x,y+h)]]
        else: uv=[[(0,0),(1,0),(1,1),(0,1)]]
        return s.add([a,b,c,d],[[0,1,2,3]],mat='posters' if rect in PO else mat,uv=uv,**k)
    def label(s,r,z0,z1,rect,a0=0,a1=6.283,n=24,mat='atlas'):
        x,y,w,h=AT[rect]; v=[];f=[];u=[]
        for i in range(n+1): a=a0+(a1-a0)*i/n; v+=[(r*math.cos(a),r*math.sin(a),z0),(r*math.cos(a),r*math.sin(a),z1)]
        for i in range(n): f.append([2*i,2*i+2,2*i+3,2*i+1]); t0,t1=i/n,(i+1)/n; u.append([(x+w*t0,y),(x+w*t1,y),(x+w*t1,y+h),(x+w*t0,y+h)])
        return s.add(v,f,mat=mat,uv=u,smooth=True)
    def done(s,loc=(0,0,0)):
        V=[];F=[];C=[];U=[];SM=[];MI=[]
        me=bpy.data.meshes.new(s.name)
        for k,(m,G) in enumerate(s.g.items()): b=len(V); V+=G['v']; C+=G['c']; F+=[[b+i for i in q] for q in G['f']]; U+=G['u']; SM+=G['s']; MI+=[k]*len(G['f']); me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        me.from_pydata(V,[],F); me.polygons.foreach_set('use_smooth',SM); me.polygons.foreach_set('material_index',MI); a=me.color_attributes.new('Color','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([np.sqrt(np.clip(np.array(C)[:,:3],0,1)),np.array(C)[:,3:]],1).astype(np.float32).ravel()); me.color_attributes.active_color=a
        l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.array([q for u in U for q in u],np.float32).ravel()); o=bpy.data.objects.new(s.name,me); S.collection.objects.link(o); return o
def icos(c,r,sub=2,seed=0,amp=0,sc=(1,1,1)):
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1); v=[Vector((p.co.x*sc[0],p.co.y*sc[1],p.co.z*sc[2]))*r*(1+amp*noise.noise(p.co*1.7+Vector((seed*7.1,0,0))))+Vector(c) for p in bm.verts]; bm.verts.index_update(); f=[[q.index for q in g.verts] for g in bm.faces]; bm.free(); return v,f
W=(.86,.86,.83); OB=[]
def small():
    # the cup: thick glass, open at the top
    c=P('cup'); G=(.80,.92,.95); c.lathe([(.0,.0,G),(.031,.0,G),(.034,.004,G),(.0405,.100,G),(.0405,.1025,G),(.0385,.1025,G),(.0385,.100,G),(.0325,.010,G),(0,.009,G)],32,mat='glass'); OB.append(c.done())
    c=P('cup_label'); c.label(.0395,.035,.078,'cup',-2.75,-.39,18); OB.append(c.done())
    # cola: a glass bottle with a crown cap
    D=(.035,.012,.006); c=P('cola'); c.lathe([(0,.002,D),(.024,0,D),(.0295,.006,D),(.030,.055,D),(.0275,.075,D),(.030,.10,D),(.0300,.135,D),(.024,.160,D),(.0135,.190,D),(.0115,.222,D),(.0130,.224,D),(.0130,.232,D),(0,.232,D)],28,kind=METAL); c.label(.0306,.098,.137,'cola',-3.9,.76,26); OB.append(c.done())
    RD=lin('c81e22'); c=P('cap'); c.lathe([(.0165,.2255,RD),(.0168,.230,RD),(.0150,.2365,RD),(0,.2375,RD)],21,kind=METAL,smooth=False); OB.append(c.done())
    B=lin('3a6fb0'); c=P('chalkbox'); c.box((-.055,-.04,0),(.055,.04,.05),B,bev=.002); c.quad((-.05,-.0405,.004),(.05,-.0405,.004),(.05,-.0405,.046),(-.05,-.0405,.046),'chalk'); c.box((-.050,-.035,.045),(.050,.035,.0505),(.1,.12,.16)); 
    for i in range(6): 
        col=[W,W,lin('f3b7c0'),W,lin('f5e08a'),W][i]; M=Matrix.Rotation(math.pi/2,4,'Y'); c.lathe([(0,-.035,col),(.0055,-.035,col),(.0050,.035,col),(0,.035,col)],10,(0,-.026+i*.0105,.054),M)
    OB.append(c.done())
    c=P('chalk'); c.lathe([(0,-.035,W),(.0055,-.035,W),(.0052,.033,W),(.0035,.0355,W),(0,.036,W)],12); OB.append(c.done())
    r=random.Random(3); c=P('crumbs')
    for i in range(34): a=r.uniform(0,6.28); q=r.random()**.6*.055; g=r.uniform(.45,.75); v,f=icos((q*math.cos(a),q*math.sin(a),.003),r.uniform(.003,.006),1,i,.5,(1.6,.7,.6)); c.add(v,f,(g,g*.93,g*.95),kind=CLOTH)
    OB.append(c.done())
    c=P('crumb'); v,f=icos((0,0,0),.0075,2,5,.6,(1.7,.8,.7)); c.add(v,f,(.62,.58,.60),kind=CLOTH,smooth=True); OB.append(c.done())
    c=P('eraser'); c.box((-.024,-.012,0),(.024,.012,.013),(.85,.85,.83),bev=.003,kind=CLOTH); c.box((-.012,-.0125,-.0003),(.026,.0125,.0134),lin('2b5fa8'),bev=.001,kind=LEATHER); OB.append(c.done())
    # pens: tip down, origin at the top end so that pulling one shows its real length
    for nm,L,col in(('pen_short_a',.085,'d0312b'),('pen_short_b',.085,'2f7d4a'),('pen_long',.175,'e8b41c')):
        k=lin(col); w=lin('e8c79a'); g=(.03,.03,.035); m=(.55,.56,.58); pk=lin('e58f96'); c=P(nm); c.lathe([(0,0,pk),(.0040,-.001,pk),(.0042,-.012,pk),(.0045,-.012,m),(.0045,-.020,m),(.0044,-.020,k),(.0044,-L+.018,k),(.0040,-L+.017,w),(.0012,-L+.004,w),(.0012,-L+.004,g),(0,-L,g)],6,smooth=False); OB.append(c.done())
    c=P('exam'); [c.quad((-.105,-.14,z),(.105,-.14,z),(.105,.14,z),(-.105,.14,z),'exam') for z in(.004,)]; c.box((-.105,-.14,0),(.105,.14,.0035),(.82,.82,.79)); OB.append(c.done())
    c=P('plate'); c.lathe([(0,.004,W),(.05,.004,W),(.088,.014,W),(.092,.016,W),(.090,.012,W),(.055,0,W),(0,0,W)],32); OB.append(c.done())
    BR=lin('b9722c'); LB=lin('e3b56a'); CH=lin('f2b838'); c=P('tost'); c.box((-.062,-.045,0),(.062,.045,.013),BR,bev=.006,kind=CLOTH); c.box((-.064,-.047,.012),(.064,.047,.017),CH,bev=.0022); c.box((-.062,-.045,.016),(.062,.045,.030),BR,bev=.006,kind=CLOTH)
    for i in range(5): c.box((-.050+i*.021,-.040,.0296),(-.042+i*.021,.040,.0306),lin('6d3a14'),kind=CLOTH)
    c.box((-.0625,-.0455,-.001),(.0625,-.0445,.030),LB,kind=CLOTH) if 0 else None; OB.append(c.done())
    c=P('ball'); v,f=icos((0,0,.11),.11,3); c.add(v,f,[W if (noise.cell(Vector(p)*22) if 0 else abs(math.sin(p[0]*41+1)*math.sin(p[1]*39)*math.sin((p[2]-.11)*40+.8))<.55) else (.04,.04,.05) for p in v],smooth=True); OB.append(c.done())
    c=P('spoon'); m=(.62,.63,.66); M=Matrix.Rotation(0,4,'X'); c.lathe([(0,0,m),(.0022,.002,m),(.0018,.03,m),(.0020,.15,m),(.0030,.165,m),(0,.170,m)],8,kind=METAL); v,f=icos((0,0,-.008),.011,2,0,0,(1,.35,1.5)); c.add(v,f,m,kind=METAL,smooth=True); OB.append(c.done())
    c=P('duster'); c.box((-.06,-.025,0),(.06,.025,.018),(.12,.12,.14),bev=.003,kind=CLOTH); c.box((-.062,-.026,.017),(.062,.026,.036),lin('b77a3c'),bev=.004); OB.append(c.done())
    c=P('waterdrop'); v,f=icos((0,0,0),.01,2); c.add(v,f,D,smooth=True); OB.append(c.done())
    # ---- the second version's things
    BN=lin('d99a4e'); BC=lin('f4dca8'); SG=lin('a83c22'); c=P('sosisli')      # hot dog, lies along x
    for sd in(-1,1):
        v=[];f=[]; n,m=14,9
        for i in range(n+1):
            t=i/n*2-1; r_=.0265*(max(0,1-abs(t)**3.2))**.5; 
            for j in range(m): a=math.pi*2*j/m; v.append((t*.083,sd*(.0175+.0115*math.cos(a)*(r_/.0265))-0,.020+math.sin(a)*r_*.86*(1 if math.sin(a)>0 else .72)))
        f=[[i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j][::1] for i in range(n) for j in range(m)]; c.add(v,f,[BC if (p[1]*sd<.012 and p[2]>.012) else tuple(q*(.72+.45*min(1,p[2]/.035)) for q in BN) for p in v],kind=CLOTH,smooth=True)
    v,f=[],[]; n,m=18,12
    for i in range(n+1):
        t=i/n*2-1; r_=.0125*(max(0,1-abs(t)**9))**.5
        for j in range(m): a=2*math.pi*j/m; v.append((t*.098,r_*math.cos(a)+.003*math.sin(t*3),.034+r_*math.sin(a)+.004*t*t))
    f=[[i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j] for i in range(n) for j in range(m)]; c.add(v,f,[tuple(q*(1.25 if int((p[0]+.1)/.016)%2 and p[2]>.040 else .95) for q in SG) for p in v],kind=METAL if 0 else LEATHER,smooth=True); OB.append(c.done())
    MY=lin('fbf1cf'); c=P('mayo'); r=random.Random(4)                      # the finished squiggle
    for i in range(120):
        t=i/119*2-1; v,f=icos((t*.080,.0105*math.sin(t*26),.0485+.002*math.cos(t*52)+.004*t*t),.0052,1,i,.12); c.add(v,f,MY,kind=LEATHER,smooth=True)
    OB.append(c.done()); c=P('mayo_drop'); v,f=icos((0,0,0),.0055,2,1,.1); c.add(v,f,MY,kind=LEATHER,smooth=True); OB.append(c.done())
    YL=lin('f7e7a0'); c=P('mayo_bottle'); c.lathe([(0,0,YL),(.026,0,YL),(.029,.004,YL),(.029,.10,YL),(.024,.115,YL),(.012,.122,lin('c8202a')),(.012,.134,lin('c8202a')),(.0045,.160,lin('c8202a')),(.0025,.166,lin('c8202a')),(0,.166,lin('c8202a'))],24); [c.lathe([(.0293,.03,lin('c8202a')),(.0296,.032,lin('c8202a')),(.0296,.078,lin('c8202a')),(.0293,.08,lin('c8202a'))],24)]; OB.append(c.done())
    c=P('tray'); c.box((-.115,-.055,0),(.115,.055,.004),(.86,.85,.80),bev=.0015); [c.box((-.115,sd*.055-.0015,0),(.115,sd*.055+.0015,.020),(.90,.89,.84)) for sd in(-1,1)]; OB.append(c.done())
    CN=lin('d8b45a'); CS=lin('c9ccd0'); c=P('coin'); c.lathe([(0,0,CS),(.0125,0,CS),(.0130,.0006,CS),(.0130,.0016,CS),(.0125,.0022,CS),(.0112,.0018,CS),(0,.0018,CS)],28,kind=METAL,smooth=False); c.lathe([(0,.0019,CN),(.0070,.0019,CN),(.0072,.0016,CN)],20,kind=METAL,smooth=False); OB.append(c.done())
    c=P('mag'); x_,y_,w_,h_=0,0,0,0; c.box((-.10,-.135,0),(.10,.135,.004),(.85,.85,.80)); c.quad((-.10,-.135,.0045),(.10,-.135,.0045),(.10,.135,.0045),(-.10,.135,.0045),'mag0'); OB.append(c.done())
    c=P('mag_open')
    for sd in(-1,1): c.box((-.002 if sd>0 else -.200,-.135,0),(.200 if sd>0 else .002,.135,.004),(.88,.87,.80),bev=.001); [c.box((sd*.10-.082,-.115+k*.080,.004),(sd*.10+.082,-.115+k*.080+.070,.0045),(.62,.66,.70) if (k+sd)%2 else (.78,.66,.50)) for k in range(3)]
    OB.append(c.done())
    c=P('sketch'); c.box((-.15,-.105,0),(.15,.105,.006),(.90,.89,.84),bev=.001); [c.lathe([(.0035,-.0035,(.3,.3,.32)),(.0045,0,(.3,.3,.32)),(.0035,.0035,(.3,.3,.32))],8,(-.14+i*.02,.107,.004),Matrix.Rotation(math.pi/2,4,'X')) for i in range(15)]; OB.append(c.done())
    CW=(.88,.87,.83); FT=lin('cf8a45'); c=P('cig'); M=Matrix.Rotation(math.pi/2,4,'Y'); c.lathe([(0,-.020,FT),(.0039,-.020,FT),(.0039,.006,FT)],10,M=M); OB.append(c.done())      # filter at the origin, the paper is a part of its own that gets shorter
    c=P('cig_paper'); c.lathe([(.0038,0,CW),(.0038,.055,CW),(0,.055,(.25,.24,.23))],10,M=M); OB.append(c.done()); c=P('cig_tip'); v,f=icos((0,0,0),.0042,1,2,.3); c.add(v,f,(1,.30,.05),smooth=True); OB.append(c.done())
    OK=lin('8a5a32'); c=P('podium'); c.box((-.33,-.24,0),(.33,.24,1.05),OK,bev=.012); c.box((-.38,-.30,1.05),(.38,.30,1.10),lin('6d4424'),bev=.01); c.box((-.27,-.246,.35),(.27,-.238,.85),lin('b8202a')); c.lathe([(.0,0,(.08,.08,.09)),(.10,0,(.08,.08,.09)),(.10,.02,(.08,.08,.09)),(.012,.03,(.08,.08,.09)),(.010,.42,(.5,.5,.52))],14,(0,.05,1.10),kind=METAL); v,f=icos((0,.0,1.56),.032,2,0,0,(1,1.5,1)); c.add(v,f,(.10,.10,.11),kind=METAL,smooth=True); OB.append(c.done())
    RD=lin('b3202a'); CR=lin('f1e6cc'); c=P('tram')                         # the little red tram, runs along y
    c.box((-1.05,-3.4,.55),(1.05,3.4,1.55),RD,bev=.05); c.box((-1.05,-3.4,1.55),(1.05,3.4,1.65),CR); c.box((-1.02,-3.35,2.42),(1.02,3.35,2.62),CR,bev=.04); c.box((-.86,-3.1,2.62),(.86,3.1,2.82),lin('8d939a'),bev=.08); c.box((-.95,-3.0,.22),(.95,3.0,.55),(.05,.05,.06))
    for sd in(-1,1):
        for k in range(8): y0=-3.4+k*(6.8/7)-.045; c.box((sd*1.0-.045,max(-3.4,y0),1.65),(sd*1.0+.045,min(3.4,y0+.09),2.42),RD)
        c.box((sd*1.056-.002,-2.6,.85),(sd*1.056+.002,2.6,.92),lin('e3b64a')); [c.box((sd*q-.045,ye-.04,1.65),(sd*q+.045,ye+.04,2.42),RD) for q in(.42,) for ye in(-3.36,3.36)]
        for wy in(-1.7,1.7): c.lathe([(0,-.05,(.1,.1,.11)),(.33,-.05,(.1,.1,.11)),(.33,.05,(.1,.1,.11)),(0,.05,(.1,.1,.11))],16,(sd*.72,wy,.34),Matrix.Rotation(math.pi/2,4,'Y'),kind=METAL)
    c.box((-.94,-3.28,1.60),(.94,3.28,2.44),(1,.80,.45),mat='lamp'); [c.lathe([(0,-.02,(1,.95,.8)),(.12,-.02,(1,.95,.8)),(.10,.05,(1,.95,.8)),(0,.05,(1,.95,.8))],14,(0,ye,1.15),Matrix.Rotation(math.pi/2,4,'X'),mat='lamp') for ye in(-3.44,3.44)]; c.quad((-.64,-3.42,2.66),(.64,-3.42,2.66),(.64,-3.42,3.02),(-.64,-3.42,3.02),'sign1'); c.box((-.67,-3.41,2.62),(.67,-3.36,3.05),(.05,.05,.06)); c.lathe([(.02,2.8,(.2,.2,.2)),(.02,4.4,(.2,.2,.2))],6,kind=METAL); OB.append(c.done())
    WH=lin('f2efe6'); c=P('ferry')                                           # city ferry, runs along x
    hull=[(-11,-2.2),(-9.5,-3),(7,-3),(12.5,0),(7,3),(-9.5,3),(-11,2.2)]; n=len(hull); c.add([(x,y,-.8) for x,y in hull]+[(x*1.02,y*1.05,1.5) for x,y in hull],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]+[list(range(n,2*n))],[lin('23272e')]*n+[lin('2b3038')]*n); c.box((-9,-2.7,1.5),(7,2.7,3.6),WH); c.box((-8,-2.3,3.6),(5,2.3,5.4),WH); c.box((1.5,-1.6,5.4),(4.4,1.6,7.0),WH); c.box((-8.6,-2.8,3.55),(7.2,2.8,3.70),lin('c9a86a')); c.lathe([(.9,5.4,lin('e8b32a')),(.85,8.6,lin('e8b32a')),(.86,8.6,(.05,.05,.05)),(.84,9.3,(.05,.05,.05)),(0,9.3,(.05,.05,.05))],14,(-2.5,0,0))
    for sd in(-1,1):
        for k in range(12): c.box((-8.4+k*1.25,sd*2.70-.02,2.2),(-7.5+k*1.25,sd*2.70+.02,3.05),(1,.75,.38),mat='lamp'); (k<9) and c.box((-7.3+k*1.32,sd*2.30-.02,4.2),(-6.4+k*1.32,sd*2.30+.02,4.95),(1,.75,.38),mat='lamp')
    OB.append(c.done())
    c=P('gull'); GW=(.90,.90,.92); v,f=icos((0,0,0),.11,1,0,0,(.8,2.2,.7)); c.add(v,f,GW,kind=CLOTH,smooth=True); OB.append(c.done())
    for nm,sd in(('gull_l',-1),('gull_r',1)): c=P(nm); c.add([(0,-.10,0),(0,.12,0),(sd*.34,.08,.05),(sd*.34,-.12,.05),(sd*.78,.10,0),(sd*.0,-.10,-.012),(0,.12,-.012),(sd*.34,.08,.038),(sd*.34,-.12,.038)],[[0,3,2,1],[3,4,2],[5,6,7,8],[8,7,4]] if sd<0 else [[0,1,2,3],[3,2,4],[5,8,7,6],[8,4,7]],[GW,GW,GW,GW,(.15,.15,.17),GW,GW,GW,GW],kind=CLOTH); OB.append(c.done())
    WD=lin('8a5a34'); IR=(.035,.04,.045); c=P('bench')
    for k in range(4): c.box((-1.25,-.20+k*.105,.435),(1.25,-.11+k*.105,.465),WD,bev=.006)
    for k in range(3): c.box((-1.25,.225+k*.02,.56+k*.115),(1.25,.250+k*.02,.65+k*.115),WD,bev=.006)
    for x_ in(-1.05,0,1.05): c.box((x_-.03,-.19,0),(x_+.03,-.14,.435),IR,bev=.006); c.box((x_-.03,.20,0),(x_+.03,.245,.88),IR,bev=.006); c.box((x_-.03,-.19,.40),(x_+.03,.24,.435),IR,bev=.006)
    OB.append(c.done()); c=P('bin'); BG=lin('1f4a34'); BK=lin('15181a'); c.lathe([(0,0,BG),(.19,0,BG),(.23,.68,BG),(.255,.68,BG),(.255,.76,BG),(.215,.76,BK),(.195,.55,BK),(0,.55,BK)],24); OB.append(c.done()); c=P('cart'); c.box((-.55,-.35,.75),(.55,.35,.95),lin('c8202a'),bev=.01); c.box((-.57,-.37,.93),(.57,.37,.96),lin('e8c25a')); [c.lathe([(0,-.03,(.1,.1,.1)),(.28,-.03,(.1,.1,.1)),(.28,.03,(.1,.1,.1)),(0,.03,(.1,.1,.1))],18,(sx*.40,.36,.30),Matrix.Rotation(math.pi/2,4,'X'),kind=METAL) for sx in(-1,1)]; [c.box((sx*.5-.02,-.33,0),(sx*.5+.02,-.29,.76),(.3,.3,.32)) for sx in(-1,1)]; r=random.Random(9)
    for i in range(16): x=-.42+(i%4)*.28; y=-.2+(i//8)*.36; zz=.985+(i//4%2)*.045; M=Matrix.Rotation(r.uniform(-.3,.3),4,'X'); v=[M@Vector(((.085+.026*math.cos(b))*math.cos(a),(.085+.026*math.cos(b))*math.sin(a),.024*math.sin(b))) for a in[q*2*math.pi/14 for q in range(14)] for b in[q*2*math.pi/7 for q in range(7)]]; c.add([p+Vector((x,y,zz)) for p in v],[[q*7+w,((q+1)%14)*7+w,((q+1)%14)*7+(w+1)%7,q*7+(w+1)%7] for q in range(14) for w in range(7)],lin('b8722c'),kind=CLOTH,smooth=True)
    [c.lathe([(.015,.95,(.3,.3,.32)),(.015,1.9,(.3,.3,.32))],6,(sx*.5,0,0)) for sx in(-1,1)]; [c.box((-.62+k*.155,-.45,1.9),(-.465+k*.155,.45,1.94),RD if k%2 else CR) for k in range(8)]; OB.append(c.done())
def skyline():
    """the old city across the water, with its domes and minarets, and the bridge"""
    r=random.Random(5); c=P('skyline'); A=[lin(x) for x in('8d6f78','7d6673','99788a','86707c')]
    for i in range(70): x=-190+i*5.5+r.uniform(-2,2); h=r.uniform(5,11)+16*math.exp(-((x+40)/70)**2)+9*math.exp(-((x-80)/40)**2); c.box((x-4,-6,-2),(x+4,6,h),A[i%4],off=(0,-150-r.uniform(0,25),0),kind=CLOTH)
    ST=lin('8a7480'); LD=lin('66627a')
    def mosque(x,y,z,s,ms):
        c.box((-13*s,-10*s,0),(13*s,10*s,10*s),ST,off=(x,y,z),kind=CLOTH)
        def dome(dx,dz,q): c.lathe([(q*math.cos(t*math.pi/16),dz+q*.92*math.sin(t*math.pi/16),LD) for t in range(0,8)]+[(.12*s,dz+q*1.02,LD),(.05*s,dz+q*1.2,lin('d9a540'))],18,(x+dx,y,z),kind=CLOTH)
        c.lathe([(8.4*s,9*s,ST),(8.4*s,12.5*s,ST)],18,(x,y,z)); dome(0,12.5*s,8.6*s); dome(-9.5*s,9.5*s,4.4*s); dome(9.5*s,9.5*s,4.4*s)
        for q,h in ms: c.lathe([(1.0*s,0,ST),(.95*s,h*.62*s,ST),(1.6*s,h*.63*s,ST),(1.6*s,h*.66*s,ST),(.8*s,h*.665*s,ST),(.75*s,h*.86*s,ST),(.95*s,h*.865*s,LD),(.04*s,h*s,LD)],10,(x+q*s,y,z))
    mosque(-46,-152,20,1.15,((-19,38),(-15,33),(15,33),(19,38))); mosque(70,-140,10,.95,((-18,38),(18,38))); mosque(8,-122,2,.7,((-17,34),(17,34))); mosque(150,-160,12,.8,((-17,36),(17,36)))
    BR=lin('77707e'); c.box((-6,-125,3.2),(6,-9,4.2),BR,off=(-52,0,0)); [c.box((-6.4,-118+k*9,-2),(6.4,-116+k*9,3.3),BR,off=(-52,0,0)) for k in range(12)]; [c.box((sx*5.8-.1,-125,4.2),(sx*5.8+.1,-9,5.2),BR,off=(-52,0,0)) for sx in(-1,1)]
    for k in range(4): c.box((-3.2,-78+k*10,4),(3.2,-74+k*10,11 if k in(1,2) else 6),BR,off=(-52+(-7 if k%2 else 7),0,0))
    r2=random.Random(8)
    for i in range(170): x=r2.uniform(-180,190); z=r2.uniform(1,7+12*math.exp(-((x+40)/70)**2)); c.box((x-.35,-143.6,z),(x+.35,-143.4,z+.6),(1,.72,.34),mat='lamp')
    return c.done()
def leafcard(c,p,n,s,shade,up,rr):
    n=Vector(n).normalized(); t=n.cross(Vector((0,0,1))); t=(t if t.length>.01 else Vector((1,0,0))).normalized(); b=n.cross(t); a=rr.uniform(0,6.28); t,b=t*math.cos(a)+b*math.sin(a),b*math.cos(a)-t*math.sin(a); t*=s;b*=s; p=Vector(p); c.add([p-t-b,p+t-b,p+t+b,p-t+b],[[0,1,2,3]],(shade,up,.5),mat='leaf',uv=[[(0,0),(1,0),(1,1),(0,1)]])
def tree(name,seed,h,rx,rz,cards,ls):
    r=random.Random(seed); c=P(name); k=(1,1,1)
    def limb(a,b,r0,r1,n=9,seg=6,bend=.1):
        a,b=Vector(a),Vector(b); d=(b-a); o=Vector((r.uniform(-1,1),r.uniform(-1,1),0))*bend*d.length; v=[];uv=[]; T=d.normalized().orthogonal().normalized(); B=d.normalized().cross(T)
        for j in range(seg+1):
            t=j/seg; q=a.lerp(b,t)+o*math.sin(t*math.pi); rr=r0+(r1-r0)*t
            if r0>.1 and j==0: rr*=1.55
            for i in range(n+1): an=2*math.pi*i/n; v.append(q+(T*math.cos(an)+B*math.sin(an))*rr)
        f=[[j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i] for j in range(seg) for i in range(n)]; L=d.length
        c.add(v,f,[(min(1,.55+.45*p.z/2.5),)*3 for p in v],mat='bark',uv=[[(i/n*2,j/seg*L*1.2),((i+1)/n*2,j/seg*L*1.2),((i+1)/n*2,(j+1)/seg*L*1.2),(i/n*2,(j+1)/seg*L*1.2)] for j in range(seg) for i in range(n)],smooth=True); return b
    top=limb((0,0,-.2),(r.uniform(-.15,.15),r.uniform(-.15,.15),h*.62),.15,.09,10,8,.03); cen=Vector((0,0,h)); blobs=[]
    for i in range(7):
        a=i*2.4+r.uniform(-.3,.3); q=r.uniform(.45,.85); e=cen+Vector((math.cos(a)*rx*q,math.sin(a)*rx*q,r.uniform(-.55,.75)*rz)); limb(top-Vector((0,0,r.uniform(0,.5))),e,.065,.018,6,4,.12); blobs.append((e,r.uniform(.62,.85)*rx*.68))
    blobs.append((cen+Vector((0,0,rz*.5)),rx*.62)); blobs.append((cen,rx*.6))
    for i in range(cards):
        e,q=blobs[i%len(blobs)]; d=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1)*.8+.15)).normalized(); p=e+d*q*r.uniform(.72,1.02); out=(p-cen); w=min(1,Vector((out.x/rx,out.y/rx,out.z/rz)).length/1.25); n=(d+Vector((r.gauss(0,.5),r.gauss(0,.5),r.gauss(0,.5)))).normalized(); leafcard(c,p,n,ls*r.uniform(.75,1.2),max(.12,min(1,.16+.75*w**2+.16*d.z)),max(0,min(1,.5+.5*out.normalized().z)),r)
    return c.done()
def shrub():
    r=random.Random(8); c=P('shrub')
    for i in range(70): x=r.uniform(-.55,.55); d=Vector((r.gauss(0,1),r.gauss(0,1),abs(r.gauss(0,1)))).normalized(); p=Vector((x+d.x*.10,d.y*.20,.42+d.z*.26*(1+.25*math.sin(x*9)))); leafcard(c,p,d+Vector((r.gauss(0,.4),r.gauss(0,.4),.3)),r.uniform(.10,.16),.25+.7*d.z,.5+.5*d.z,r)
    cols=[lin('e8465a'),lin('f7d23c'),lin('f4f0ea')]
    for i in range(16): x,y=r.uniform(-.5,.5),r.uniform(-.17,.17); v,f=icos((x,y,.66+.05*math.sin(x*9)-abs(y)*.4),.028,1,i,.3); c.add(v,f,cols[i%3],kind=CLOTH,smooth=True)
    OB.append(c.done())
def town():
    """a ring of flat blocks and one mosque, seen far away"""
    r=random.Random(21); c=P('town'); pal=[lin(x) for x in('e8d3b0','e3b78f','d9d4c6','c9dbe0','e6c1a8','d7c79a','efe6d4')]
    for i in range(74):
        a=2*math.pi*i/74+r.uniform(-.03,.03); q=r.uniform(96,150); x,y=q*math.cos(a),q*math.sin(a)-8; w,d=r.uniform(8,15),r.uniform(8,12); fl=r.randint(3,7); h=fl*3; g=4.5+max(0,(q-96))*.10; col=pal[r.randrange(7)]; m=Matrix.Rotation(a,3,'Z'); o=Vector((x,y,g-6))
        c.box((-d/2,-w/2,0),(d/2,w/2,h+6),col,a,o,kind=CLOTH); c.box((-d/2-.3,-w/2-.3,h+6),(d/2+.3,w/2+.3,h+6.5),lin('b5573a') if r.random()<.55 else W,a,o,kind=CLOTH)
        for f in range(fl):
            for k in range(int(w/3)):
                yy=-w/2+1.5+k*(w-3)/max(1,int(w/3)-1); lit=.10+.1*r.random(); c.add([m@Vector((-d/2-.05,yy+.7,7.0+f*3))+o,m@Vector((-d/2-.05,yy-.7,7.0+f*3))+o,m@Vector((-d/2-.05,yy-.7,8.5+f*3))+o,m@Vector((-d/2-.05,yy+.7,8.5+f*3))+o],[[0,1,2,3]],(lit*.7,lit*.9,lit*1.2),kind=METAL)
            if f and r.random()<.6: c.box((-d/2-1.0,-w*.3,6.2+f*3),(-d/2,-w*.05,7.1+f*3),tuple(v*.85 for v in col),a,o,kind=CLOTH)
    mx,my=62,-104; o=(mx,my,5); ST=lin('dcd6c6'); LD=lin('8fa3a0'); c.box((-9,-9,-3),(9,9,8),ST,.3,o,kind=CLOTH); c.lathe([(7.6,8,ST),(7.6,9.6,ST),(7.9,9.7,LD)]+[(7.9*math.cos(t*math.pi/16),9.7+7*math.sin(t*math.pi/16),LD) for t in range(1,8)]+[(.15,16.8,LD),(.1,19,lin('d9a520'))],24,o,kind=CLOTH)
    for sx in(-11,11): c.lathe([(1.2,-3,ST),(1.05,17,ST),(1.7,17.6,ST),(1.7,18.4,ST),(.9,18.5,ST),(.85,23,ST),(1.1,23.2,LD),(.05,29,LD)],12,(mx+sx,my+3,5),kind=CLOTH)
    OB.append(c.done())
def export(obs,path): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active=obs[0]; bpy.ops.export_scene.gltf(filepath=path,use_selection=True,export_format='GLB',export_materials='EXPORT',export_image_format='NONE',export_yup=True,export_normals=True,export_vertex_color='ACTIVE',export_tangents=False); print(path,sum(len(p.vertices)-2 for o in obs for p in o.data.polygons),'tris')
small(); shrub(); export(OB,R+'/assets/models/props.glb'); n=len(OB); town(); OB.append(skyline()); tr=[tree('tree0',2,4.0,1.95,1.5,620,.34),tree('tree1',7,4.3,1.75,1.8,620,.33),tree('tree2',12,3.8,2.1,1.35,620,.35)]; export(OB[n:]+tr,R+'/assets/models/far.glb')
if 'icons' in ARGS:
    # little pictures for the list of ingredients
    os.makedirs(R+'/assets/ui',exist_ok=True); S.render.engine='CYCLES'; S.cycles.samples=48; S.cycles.use_denoising=True; S.render.film_transparent=True; S.render.resolution_x=S.render.resolution_y=256; w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; next(n for n in w.node_tree.nodes if n.type=='BACKGROUND').inputs[0].default_value=(1,1,1,1)
    l=bpy.data.lights.new('l','SUN'); l.energy=3; lo=bpy.data.objects.new('l',l); lo.rotation_euler=(.7,.2,.6); S.collection.objects.link(lo); at=bpy.data.images.load(R+'/assets/textures/atlas.png')
    for m in bpy.data.materials:
        m.use_nodes=True; nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=.35
        if m.name in('atlas','posters'): t=nt.nodes.new('ShaderNodeTexImage'); t.image=at if m.name=='atlas' else bpy.data.images.load(R+'/assets/textures/posters.jpg'); nt.links.new(t.outputs[0],b.inputs['Base Color'])
        elif m.name=='glass': b.inputs['Base Color'].default_value=(.75,.9,.95,1); b.inputs['Alpha'].default_value=.45; b.inputs['Roughness'].default_value=.05
        elif m.name=='v': v=nt.nodes.new('ShaderNodeVertexColor'); v.layer_name='Color'; g=nt.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value=2; nt.links.new(v.outputs[0],g.inputs[0]); nt.links.new(g.outputs[0],b.inputs['Base Color'])
    D={o.name:o for o in bpy.data.objects if o.type=='MESH'}
    for nm,obs,z,sz,rx in(('chalk',['chalkbox'],.03,.15,1.0),('crumbs',['crumbs','eraser'],.006,.135,.9),('cup',['cup','cup_label'],.05,.135,1.35),('cola',['cola','cap'],.119,.27,1.45),('exam',['exam'],.0,.32,.35),('sosisli',['sosisli','mayo','tray'],.022,.30,.75),('coin',['coin'],.001,.034,.55),('mag',['mag'],.0,.31,.35),('sketch',['sketch'],.0,.34,.4)):
        for o in D.values(): o.hide_render=o.name not in obs
        c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=sz; co=bpy.data.objects.new('c',c); S.collection.objects.link(co); a=-.45 if nm!='exam' else -.2; d=Vector((math.sin(a)*math.sin(rx),-math.cos(a)*math.sin(rx),math.cos(rx))); co.location=Vector((0,0,z))+d; co.rotation_euler=d.to_track_quat('Z','Y').to_euler(); S.camera=co; S.render.filepath=R+f'/assets/ui/{nm}.png'; bpy.ops.render.render(write_still=True)
