"""Realistic people: MakeHuman bodies (CC0, through the MPFB add-on), dressed, posed and rigged for the game.
usage: (Blender with MPFB) art/real.py -- <name,name>      writes assets/models/real/<name>.glb and assets/textures/real/
Blender units metres, facing -Y. Every bone of the game points up at rest, so rest rotations are identity."""
import bpy,sys,os,math,subprocess,numpy as np
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
from bl_ext.user_default.mpfb.services.locationservice import LocationService
U=LocationService.get_user_data(); A=sys.argv[sys.argv.index('--')+1:]; F4=np.float32
lin=lambda h: np.array([((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in(0,2,4)])
both=lambda d:{k.replace('*',s):v for k,v in d.items() for s in(('l','r') if '*' in k else ('',))}
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
SLIM={'torso/torso-scale-horiz-decr':.55,'torso/torso-vshape-decr':.4,'torso/torso-muscle-dorsi-decr':.5,'torso/torso-muscle-pectoral-decr':.4,'neck/neck-scale-horiz-decr':.55,'neck/neck-scale-depth-decr':.35,'neck/neck-double-decr':.6,'chin/chin-jaw-drop-decr':.15,'head/head-fat-decr':.3}
# clothes that are made of several pieces, told apart by how many faces a piece has; what is not listed is a button
SPLIT={'toigo_male_suit_3':{4121:'jacket',2008:'pants',696:'shirt',616:'tie',72:'shirt'},'toigo_female_double-breasted_suit':{1672:'pants',1601:'jacket',474:'shirt',436:'blouse',104:'shirt',72:'shirt'}}
SPLIT['toigo_female_suit_2']={**SPLIT['toigo_male_suit_3'],4103:'jacket',616:'blouse'}
W_=dict(g=0,h=1.66,shoes='toigo_ballet_flats',adult=1,lips='A83C3C',lid='8A5A4A',size=1024)
GIRL={'torso/torso-scale-horiz-decr':.35,'torso/torso-vshape-decr':.4,'torso/torso-muscle-dorsi-decr':.4,'neck/neck-scale-horiz-decr':.35,'chin/chin-width-decr':.2,'nose/nose-scale-horiz-decr':.25,'mouth/mouth-lowerlip-volume-incr':.2}
UNI=dict(tie='34508C',size=1024)
CAST={
 # every one of them is eighteen or older; the faces are made up
 'onur':dict(h=1.71,body=dict(age=.44,muscle=.47,weight=.36,height=.60,proportions=.6),skin='toigo_light_skin_male_bronze',pale=.25,brow='eyebrow010',hair='3A2B22',style='short',base='short01',suit='male_casualsuit03',shoes='shoes05',shoe='A81C18',rolled=1,tee=1,phones=1,pants='5C606B',tie='34508C',
   face={**SLIM,'head/head-rectangular':.35,'head/head-scale-horiz-decr':.3,'head/head-scale-vert-incr':.12,'chin/chin-width-decr':.25,'chin/chin-height-incr':.35,'chin/chin-prominent-incr':.15,'nose/nose-scale-vert-incr':.45,'nose/nose-width2-decr':.35,'nose/nose-scale-horiz-decr':.2,'nose/nose-point-down':.15,'cheek/*-cheek-volume-decr':.45,'cheek/*-cheek-bones-incr':.3,'mouth/mouth-lowerlip-volume-incr':.25,'eyes/*-eye-push1-in':.2,'eyebrows/eyebrows-trans-down':.35}),
 'omer':dict(h=1.65,body=dict(age=.44,muscle=.44,weight=.38,height=.5,proportions=.55),skin='toigo_light_skin_male_bronze',pale=.55,brow='eyebrow006',hair='3E2F26',style='tousled',base='short02',suit='male_casualsuit03',shoes='shoes02',shoe='',rolled=1,tee=1,glasses=1,watch=1,pants='646975',tie='34508C',
   face={**SLIM,'head/head-oval':.35,'head/head-scale-horiz-decr':.3,'head/head-scale-vert-incr':.2,'nose/nose-hump-incr':.30,'nose/nose-scale-vert-incr':.5,'nose/nose-scale-depth-incr':.25,'nose/nose-width2-decr':.3,'chin/chin-width-decr':.45,'cheek/*-cheek-volume-decr':.35,'mouth/mouth-scale-horiz-incr':.25,'mouth/mouth-lowerlip-volume-incr':.2,'ears/*-ear-wing-incr':.15}),
 'emre':dict(h=1.70,body=dict(age=.44,muscle=.5,weight=.45,height=.5,proportions=.5),skin='toigo_light_skin_male_bronze',tan=.2,brow='eyebrow001',hair='2C221C',style='side',base='short02',suit='male_casualsuit05',shoes='shoes03',shoe='',knit='4A5269',pants='50566A',tie='5A7CB4',
   face={**SLIM,'head/head-fat-decr':.1,'head/head-square':.15,'head/head-oval':.25,'cheek/*-cheek-volume-incr':.12,'cheek/*-cheek-bones-incr':.25,'chin/chin-width-incr':.05,'nose/nose-width3-incr':.15,'nose/nose-scale-vert-incr':.15,'mouth/mouth-scale-horiz-incr':.3,'mouth/mouth-lowerlip-volume-incr':.25,'eyes/*-eye-scale-incr':.1,'eyebrows/eyebrows-angle-up':.2}),
 'cafer':dict(h=1.72,size=1024,body=dict(age=.80,muscle=.45,weight=.56,height=.5,proportions=.45),skin='middleage_caucasian_male',brow='eyebrow005',hair='D8D5CE',browc='4A4038',style='sides',base=None,suit='toigo_male_suit_3',jacket='7C6A54',shirt='DCE4E8',vest='2A2622',tie='9A7A3C',pants='4A4238',shoes='shoes04',shoe='3A2418',glasses=1,rim='B8903E',
   face={'head/head-rectangular':.25,'nose/nose-scale-vert-incr':.2,'nose/nose-width3-incr':.3,'mouth/mouth-scale-horiz-incr':.1,'head/head-age-incr':.3,'neck/neck-double-incr':.2}),
 'sedat':dict(h=1.77,size=1024,body=dict(age=.68,muscle=.45,weight=.42,height=.6,proportions=.5),skin='middleage_caucasian_male',tan=.3,brow='eyebrow010',hair='3A3633',style='side',base='short01',stache='4E4640',suit='male_casualsuit05',knit='6E8272',shirt='DDD6C2',tie='6A4A1E',pants='544B3D',shoes='shoes04',shoe='3A2A1E',
   face={'head/head-rectangular':.3,'head/head-scale-horiz-decr':.3,'nose/nose-hump-incr':.35,'nose/nose-scale-vert-incr':.35,'cheek/*-cheek-volume-decr':.4,'cheek/*-cheek-bones-incr':.3}),
 'kantinci':dict(h=1.70,size=1024,body=dict(age=.64,muscle=.5,weight=.74,height=.45,proportions=.4),skin='middleage_caucasian_male',tan=.25,brow='eyebrow001',hair='241E1B',style='sides',base=None,stache='40362F',hat='F2F0EA',apron='ECE8DD',suit='male_casualsuit03',shirt='8FA9C2',rolled=1,pants='3C4454',shoes='shoes04',shoe='2A2624',
   face={'head/head-round':.35,'head/head-fat-incr':.3,'nose/nose-width3-incr':.4,'nose/nose-scale-horiz-incr':.25}),
 'guzin':dict(g=0,h=1.64,size=1024,body=dict(age=.62,muscle=.4,weight=.5,height=.5,proportions=.5),skin='middleage_caucasian_female',tan=.4,brow='eyebrow006',hair='4A3228',style=None,base=None,scarf='A98FB4',suit='toigo_female_double-breasted_suit',jacket='6E3450',shirt='EFE5D5',pants='3B2F3F',shoes='shoes04',shoe='4A2028',glasses=1,rim='4A2626',lips='A0504C',
   face={'neck/neck-scale-horiz-decr':.3,'head/head-oval':.3,'nose/nose-scale-horiz-decr':.15}),
 'hazal':dict(UNI,g=0,h=1.63,body=dict(age=.42,muscle=.4,weight=.42,height=.5,proportions=.55),skin='young_caucasian_female',tan=.45,brow='eyebrow011',hair='4A3428',style=None,base='long01',suit='male_casualsuit05',knit='4E5870',pants='43464F',shoes='shoes04',shoe='26262A',face={**GIRL,'head/head-oval':.4,'eyes/*-eye-scale-incr':.2}),
 'recep':dict(UNI,h=1.66,body=dict(age=.42,muscle=.45,weight=.46,height=.45,proportions=.5),skin='toigo_light_skin_male_bronze',brow='eyebrow002',hair='4E3B2B',style='short',base='short01',suit='male_casualsuit03',vest='465067',pants='4B505C',shoes='shoes06',shoe='',face={**SLIM,'head/head-round':.4,'cheek/*-cheek-volume-incr':.3,'nose/nose-scale-vert-decr':.25,'chin/chin-height-decr':.2}),
 'burak':dict(UNI,h=1.71,body=dict(age=.43,muscle=.5,weight=.50,height=.5,proportions=.5),skin='toigo_light_skin_male_bronze',tan=.8,brow='eyebrow001',hair='1C1613',style='short',base='short04',glasses=1,rim='5A5E66',suit='male_casualsuit03',vest='465067',pants='43464F',shoes='shoes05',shoe='2F6A44',face={**SLIM,'head/head-square':.35,'nose/nose-width3-incr':.4,'mouth/mouth-lowerlip-volume-incr':.4,'chin/chin-width-incr':.2}),
 'kiz':dict(UNI,g=0,h=1.61,body=dict(age=.42,muscle=.4,weight=.45,height=.45,proportions=.5),skin='young_caucasian_female',tan=.6,brow='eyebrow004',hair='2A1E19',style=None,base='ponytail01',suit='male_casualsuit03',vest='465067',pants='43464F',shoes='shoes04',shoe='3A3A42',face={**GIRL,'head/head-round':.4,'nose/nose-width3-incr':.2}),
 'oglan':dict(UNI,h=1.75,body=dict(age=.43,muscle=.5,weight=.45,height=.6,proportions=.5),skin='toigo_light_skin_male_bronze',pale=.5,brow='eyebrow002',hair='6E5A42',style='tousled',base='short02',suit='male_casualsuit05',knit='4E5870',pants='4B505C',shoes='shoes04',shoe='2A2A30',face={**SLIM,'head/head-oval':.3,'nose/nose-scale-depth-decr':.2}),
 'w1':dict(W_,h=1.70,body=dict(age=.50,muscle=.4,weight=.42,height=.55,proportions=.6),skin='young_caucasian_female',tan=.6,brow='eyebrow011',hair='2E201A',style=None,base='long01',gown='2C6B5A',sash='C9A24C',beads='E0C06A',rings='E0C06A',bag='C9A24C',shoe='C9A24C',lid='2F6B57',lips='B03A34',face={**GIRL,'head/head-oval':.5,'eyes/*-eye-scale-incr':.2}),
 'w2':dict(W_,h=1.65,body=dict(age=.52,muscle=.4,weight=.46,height=.5,proportions=.6),skin='young_caucasian_female',tan=.35,brow='eyebrow006',hair='6A3E2A',style=None,base='toigo_curled_under_bob',glasses=1,rim='B8903E',gown='38487A',jacket_over='D8CEBC',beads='EDE9E0',rings='EDE9E0',bag='C9CCD6',shoe='22284A',lid='8A6A9A',lips='B4584C',face={**GIRL,'head/head-round':.3}),
 'w3':dict(W_,h=1.67,body=dict(age=.52,muscle=.4,weight=.47,height=.5,proportions=.6),skin='young_caucasian_female',tan=.7,brow='eyebrow011',hair='2A1A14',style=None,base=None,scarf='E3CDB8',gown='7C2B49',jacket_over='5E1F38',sash='C9A24C',bag='C9A24C',shoe='7C2B49',lid='A5705E',lips='A84A4C',face={**GIRL,'head/head-oval':.3,'cheek/*-cheek-bones-incr':.2}),
 'w4':dict(W_,h=1.69,body=dict(age=.51,muscle=.45,weight=.42,height=.55,proportions=.6),skin='young_caucasian_female',tan=1.0,brow='eyebrow011',hair='221814',style=None,base='rehmanpolanski_hair_bun_brown',gown='A4303C',sash='1E1A1C',beads='EDE9E0',rings='EDE9E0',bag='1E1A1C',shoe='1E1A1C',lid='6E4A3A',lips='9C1C28',face={**GIRL,'cheek/*-cheek-bones-incr':.4,'head/head-diamond':.2}),
 'w5':dict(W_,h=1.67,body=dict(age=.50,muscle=.4,weight=.43,height=.5,proportions=.6),skin='young_caucasian_female',tan=.3,brow='eyebrow006',hair='9A8058',style=None,base='toigo_blunt_bob',gown='6480AE',sash='C9CCD6',beads='E8ECF4',rings='E8ECF4',bag='C9CCD6',shoe='C9CCD6',lid='7F8FB0',lips='BE5260',face={**GIRL,'head/head-oval':.2,'nose/nose-scale-vert-decr':.2}),
 'w6':dict(W_,h=1.73,body=dict(age=.56,muscle=.45,weight=.43,height=.6,proportions=.6),skin='young_caucasian_female',tan=.7,brow='eyebrow006',hair='3E2C22',style=None,base='ponytail01',suit='toigo_female_suit_2',jacket='7C1E34',shirt='F4EDE0',pants='6E1A2E',beads='E0C06A',rings='E0C06A',shoe='2A1C1A',lid='8A5A4A',lips='A2242C',face={**GIRL,'head/head-rectangular':.2,'cheek/*-cheek-bones-incr':.3}),
}
for _n in('w1','w2','w3','w4','w5'): CAST[_n].setdefault('suit','male_casualsuit02' if 'jacket_over' not in CAST[_n] else 'male_casualsuit05')
def tri(p):
    """triangles of a polygon list"""
    return np.array([(q[0],q[i],q[i+1]) for q in p for i in range(1,len(q)-1)])
class Mesh:
    """points, faces, corner uvs, bone weights {old bone name: array}"""
    def __init__(s,o=None):
        if o is None: return
        me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); M=np.array(o.matrix_world); n=len(me.vertices)
        s.p=np.empty(n*3,F4); me.vertices.foreach_get('co',s.p); s.p=s.p.reshape(-1,3).astype(float)@M[:3,:3].T+M[:3,3]
        s.f=[list(q.vertices) for q in me.polygons]; l=np.empty(len(me.loops)*2,F4); me.uv_layers[0].data.foreach_get('uv',l); l=l.reshape(-1,2); s.uv=[l[q.loop_start:q.loop_start+q.loop_total] for q in me.polygons]
        nm=[g.name for g in o.vertex_groups]; s.w={}
        for v in me.vertices:
            for g in v.groups:
                if g.weight>.001 and g.group<len(nm): s.w.setdefault(nm[g.group],np.zeros(n))[v.index]=g.weight
        bpy.data.meshes.remove(me)
    def keep(s,ok):
        """drops faces; ok says it per face"""
        s.f=[q for q,k in zip(s.f,ok) if k]; s.uv=[q for q,k in zip(s.uv,ok) if k]; return s.tidy()
    def tidy(s):
        us=np.unique([i for q in s.f for i in q]).astype(int); m=np.full(len(s.p),-1); m[us]=np.arange(len(us)); s.p=s.p[us]; s.w={k:v[us] for k,v in s.w.items()}; s.f=[[int(m[i]) for i in q] for q in s.f]; return s
    def part(s,ok): 
        r=Mesh(); r.p=s.p.copy(); r.w=dict(s.w); r.f=s.f; r.uv=s.uv; return r.keep(ok)
    def comps(s):
        """connected pieces, a number per face"""
        pa=list(range(len(s.p)))
        def fd(i):
            while pa[i]!=i: pa[i]=pa[pa[i]]; i=pa[i]
            return i
        for q in s.f:
            a=fd(q[0])
            for i in q[1:]: pa[fd(i)]=a
        return np.array([fd(q[0]) for q in s.f])
    def normals(s):
        t=tri(s.f); n=np.zeros_like(s.p); c=np.cross(s.p[t[:,1]]-s.p[t[:,0]],s.p[t[:,2]]-s.p[t[:,0]])
        for k in range(3): np.add.at(n,t[:,k],c)
        return unit(n)
    def mid(s): return np.array([s.p[q].mean(0) for q in s.f])
def simple(p,f,uv=None,w=None):
    m=Mesh(); m.p=np.asarray(p,float); m.f=[list(map(int,q)) for q in f]; uv=np.zeros((len(p),2)) if uv is None else np.asarray(uv); m.uv=[uv[q] for q in m.f]; m.w=w or {}; return m
def join(ms):
    r=Mesh(); r.p=np.concatenate([m.p for m in ms]); r.f=[];r.uv=[];o=0; ks={k for m in ms for k in m.w}; r.w={k:np.concatenate([m.w.get(k,np.zeros(len(m.p))) for m in ms]) for k in ks}
    for m in ms: r.f+=[[i+o for i in q] for q in m.f]; r.uv+=list(m.uv); o+=len(m.p)
    return r
def tube(path,r,m=6):
    path=np.asarray(path,float); r=np.broadcast_to(r,len(path)); T=unit(np.gradient(path,axis=0)); v=[];ref=np.array([.3,1,.2])
    for p,t,q in zip(path,T,r): a=unit(np.cross(t,ref)); b=np.cross(t,a); v+=[p+q*(math.cos(h)*a+math.sin(h)*b) for h in np.linspace(0,2*np.pi,m+1)[:-1]]
    return np.array(v),[[i*m+k,i*m+(k+1)%m,(i+1)*m+(k+1)%m,(i+1)*m+k] for i in range(len(path)-1) for k in range(m)]
def curve(pts,n):
    p=np.asarray(pts,float); p=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]; m=len(p)-3
    for t in np.linspace(0,m-1e-6,n): i=int(t); u=t-i; a,b,c,d=p[i:i+4]; o.append(.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3))
    return np.array(o)
DOWN=math.radians(38); 
def pose(rig):
    """arms and legs to where the movements of the game expect them"""
    B=rig.pose.bones; up=bpy.context.view_layer.update
    def turn(b,q): h=B[b].head.copy(); B[b].matrix=Matrix.Translation(h)@q.to_matrix().to_4x4()@Matrix.Translation(-h)@B[b].matrix; up()
    def aim(b,end,to): turn(b,(B[end].head-B[b].head).rotation_difference(Vector(to)))
    for s,n in((1,'.L'),(-1,'.R')):
        d=Vector((s*math.sin(DOWN),0,-math.cos(DOWN))); aim('upperarm01'+n,'lowerarm01'+n,d); aim('lowerarm01'+n,'wrist'+n,d+Vector((0,-.05,0)))
        # the thumb looks forward, the palm to the thigh
        k=lambda:(B['finger2-1'+n].head-B['finger5-1'+n].head); a=k(); a-=a.dot(d)*d; g=Vector((0,-1,0)); an=a.angle(g)*(1 if a.cross(g).dot(d)>0 else -1); turn('lowerarm02'+n,Quaternion(d,an*.55)); a=k(); a-=a.dot(d)*d; an=a.angle(g)*(1 if a.cross(g).dot(d)>0 else -1); turn('wrist'+n,Quaternion(d,an))
        m=(B['finger3-1'+n].head-B['wrist'+n].head); turn('wrist'+n,Quaternion().slerp(m.rotation_difference(d),.9))
        for f in '2345':
            for j in '12':
                c=B[f'finger{f}-{j}{n}']; t=(B[f'finger{f}-{int(j)+1}{n}'].head-c.head); turn(c.name,Quaternion().slerp(t.rotation_difference(d+Vector((-s*.10,0,0))),.75))
        ft=B['foot'+n].matrix.to_3x3().copy(); hx=B['upperleg01'+n].head.x; aim('upperleg01'+n,'lowerleg01'+n,(-s*.012,-.02,-1)); aim('lowerleg01'+n,'foot'+n,(0,.03,-1)); f=B['foot'+n]; f.matrix=Matrix.Translation(f.head)@(Quaternion((0,0,1),-s*math.radians(2)).to_matrix()@ft).to_4x4(); up()
def ours(b):
    """which bone of the game a MakeHuman bone belongs to"""
    n=b.split('.')[0]; s=b[-1] if b[-2:-1]=='.' else ''
    for k,v in(('pelvis','hips'),('root','hips'),('spine05','hips'),('spine04','spine'),('spine03','spine'),('spine','chest'),('breast','chest'),('clavicle','shld'),('shoulder','shld'),('upperarm','uarm'),('lowerarm','farm'),('wrist','hand'),('metacarpal','hand'),('upperleg','thigh'),('lowerleg','shin'),('foot','foot'),('toe','toe'),('neck','neck'),('finger1','thumb'),('jaw','jaw'),('special04','jaw'),('oris01','jaw'),('oris02','jaw'),('oris07','jaw'),('tongue','jaw'),('levator05','head'),('orbicularis03','lid')):
        if n.startswith(k): return v+s if v in('shld','uarm','farm','hand','thigh','shin','foot','toe','thumb','lid') else v
    if n=='oris06': return 'jaw' if s else 'head'
    if n.startswith('finger'): return ('fing' if n.endswith('-1') else 'fing2')+s
    if n.startswith(('oris','levator','special','orbic','oculi','temporalis','risorius','eye','head')): return 'head'
    return None
PAR={'hips':None,'spine':'hips','chest':'spine','neck':'chest','head':'neck','jaw':'head'}
for n in 'LR': PAR.update({'shld'+n:'chest','uarm'+n:'shld'+n,'farm'+n:'uarm'+n,'hand'+n:'farm'+n,'fing'+n:'hand'+n,'fing2'+n:'fing'+n,'thumb'+n:'hand'+n,'thigh'+n:'hips','shin'+n:'thigh'+n,'foot'+n:'shin'+n,'toe'+n:'foot'+n,'lid'+n:'head','brow'+n:'head','mc'+n:'head'})
BONES=list(PAR); BI={b:i for i,b in enumerate(BONES)}
def pix(path,size=None):
    im=bpy.data.images.load(path,check_existing=False); 
    if size: im.scale(size,size)
    a=np.empty(im.size[0]*im.size[1]*4,F4); im.pixels.foreach_get(a); a=a.reshape(im.size[1],im.size[0],4)[::-1]; bpy.data.images.remove(im); return a
def save(a,path,q=3):
    a=(np.clip(a,0,1)*255+.5).astype(np.uint8); h,w,c=a.shape; os.makedirs(os.path.dirname(path),exist_ok=True)
    subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt',{3:'rgb24',4:'rgba'}[c],'-s',f'{w}x{h}','-i','-']+(['-q:v',str(q)] if path.endswith('jpg') else [])+[path],input=a.tobytes(),check=True)
T=R+'/assets/textures/real/'
# ------------------------------------------------------------------ hair
def hair_atlas():
    """six locks of strands side by side: r = light and dark of the strands, g = which strand, a = cover"""
    rng=np.random.default_rng(4); W,H,K=1024,512,6; im=np.zeros((H,W,4),F4); cw=W/K; y=np.linspace(0,1,H)
    for k in range(K):
        n=[46,40,34,26,18,10][k]; 
        for j in range(n):
            x0=rng.normal(.5,.20 if k<4 else .15); x0=np.clip(x0,.10,.90); bend=rng.normal(0,.05); wob=rng.uniform(0,6.3); end=rng.uniform(.72,1.0) if k<4 else rng.uniform(.6,1.0); th=rng.uniform(1.1,2.4); sh=rng.uniform(.35,1.0)
            x=(x0+(0.5-x0)*.55*y**2.2+bend*y*y+.012*np.sin(y*7+wob))*cw+k*cw; hw=th*np.clip((end-y)/.35,0,1)**.6*np.clip(y/.02+.4,0,1)
            for i in np.nonzero(hw>.05)[0]:
                a=max(int(x[i]-hw[i]-1),int(k*cw)+1); b=min(int(x[i]+hw[i]+2),int((k+1)*cw)-1); c=np.arange(a,b); d=np.clip(hw[i]+.5-np.abs(c-x[i]),0,1); s=sh*(1-.35*(np.abs(c-x[i])/(hw[i]+.01))**2)
                im[i,a:b,0]=im[i,a:b,0]*(1-d)+s*d; im[i,a:b,1]=im[i,a:b,1]*(1-d)+(j/n)*d; im[i,a:b,3]=np.maximum(im[i,a:b,3],d)
    m=im[...,3:]>.02; im[...,:3]=np.where(m,im[...,:3],.5); save(im,T+'hair.png')
def hair(c,body,cap,joints,scale):
    if not c['style']: cp=joints['cap']; hc=np.array([0,joints['headc'][1],joints['eye'][2]+.035*scale]); return cp,np.tile((1.,.5,.8),(len(cp.p),1)),hc,0
    """locks grown from the scalp, falling over the head"""
    rng=np.random.default_rng(sum(map(ord,c['style']))); st_=c['style']; bt=tri(body.f); bv=BVHTree.FromPolygons(body.p.tolist(),bt.tolist()); eye=joints['eye']; top=body.p[:,2].max(); hc=np.array([0,joints['headc'][1],eye[2]+.035*scale]); s=scale
    t=body.p[bt]; ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1); mw=cap[bt].min(1); pr=ar*(mw>.5); pr/=pr.sum(); N=620
    # evenly spread roots
    ii=rng.choice(len(bt),N*9,p=pr); r1,r2=np.sqrt(rng.random(N*9)),rng.random(N*9); cand=t[ii,0]*(1-r1)[:,None]+t[ii,1]*(r1*(1-r2))[:,None]+t[ii,2]*(r1*r2)[:,None]; keep=[0]; d=np.linalg.norm(cand-cand[0],axis=1)
    while len(keep)<N: j=int(d.argmax()); keep.append(j); d=np.minimum(d,np.linalg.norm(cand-cand[j],axis=1))
    P=cand[keep]; order=np.argsort(-P[:,2]); V=[];F=[];UV=[];C=[]; SEG=4
    for rank,j in enumerate(order):
        p=P[j].copy(); q=(p-hc)/s; n=unit(p-hc); front=st(.02,-.07,q[1]); hi=st(.02,.085,q[2]); sd=np.sign(q[0]) or 1.; back=st(.0,.06,q[1])
        if st_=='short':   # cut for school: close at the sides, a little longer on top, pushed forward
            flow=np.array([.3*sd+.35*front*hi,-.75*front*hi-.1+.5*back,-.12*hi-.8*(1-hi)]); L=(.016+.026*hi+.016*front*hi)*rng.uniform(.75,1.2); lift=.003+.007*hi; grav=.30; mess=.22
        elif st_=='sides':   # what is left round the ears and at the back
            flow=np.array([.15*sd,.75,-.55]); L=.024*rng.uniform(.75,1.2); lift=.004; grav=.25; mess=.18
        elif st_=='tousled': # the same with more life in it
            flow=np.array([.35*sd+.25*math.sin(q[1]*60+q[0]*40),-.70*hi*front-.12+.5*back,.18*hi-.7*(1-hi)]); L=(.018+.026*hi+.016*front*hi)*rng.uniform(.75,1.25); lift=.004+.009*hi; grav=.30; mess=.30
        else:              # thick, combed over from his right
            pt=-.034; over=st(pt-.006,pt+.006,q[0]); flow=np.array([(1. if over>.5 else -.9)*hi+.2*sd*(1-hi),-.55*front*hi+.45*back,-.20-.55*(1-hi)]); L=(.024+.034*hi*over+.012*front*hi+.008*back)*rng.uniform(.85,1.1); lift=.005+.010*hi*over; grav=.34; mess=.16
        L*=s; flow=flow+rng.normal(0,mess,3); flow=unit(flow-n*np.dot(flow,n)*.8); layer=rng.random(); jit=rng.uniform(-.006,.026)*s*rng.random(); d0=unit(flow+n*(.35+.12*hi*(st_=='tousled')))
        for _ in range(9):
            pts=[p-n*.002]; nn=[n]; dr=d0; bad=False
            for i in range(SEG):
                t_=(i+1)/SEG; dr=unit(dr*.62+flow*.38+np.array([0,0,-1])*grav*.38*t_); x=pts[-1]+dr*L/SEG; loc,no,_i,ds=bv.find_nearest(Vector(x)); loc=np.array(loc); no=np.array(no); want=(lift*(.30+.70*layer)*math.sin(math.pi*min(1,.12+.62*t_))+.0025)*s; h=np.dot(x-loc,no)
                if h<want: x=x+no*(want-h)
                pts.append(x); nn.append(unit(x-hc)); f_=x[1]<eye[1]+.045*s; side=abs(x[0])>.055*s
                lim=(eye[2]+(.022 if st_=='tousled' else .012+.026*st(.030,-.045,x[0]/s) if st_=='side' else .027+.010*st(.035,-.045,x[0]/s))*s) if f_ and not side else eye[2]-(.004 if x[1]<hc[1] else .022 if side else .058)*s
                if x[2]<lim+jit: bad=True
            if not bad: break
            L*=.84
        pts=np.array(pts); T_=unit(np.gradient(pts,axis=0)); w=(rng.uniform(.0045,.0085) if layer<.72 else rng.uniform(.0022,.0042))*s; k=int(rng.integers(0,4)) if layer<.72 else int(rng.integers(3,6)); tone=rng.uniform(.75,1.3); roll=rng.normal(0,.22); b0=len(V)
        for i in range(SEG+1):
            sdv=unit(np.cross(T_[i],nn[i])); sdv=unit(sdv+nn[i]*roll); u=i/SEG; ww=w*(.75+.5*math.sin(math.pi*min(1,u+.15)))
            for e in(-1,0,1): V.append(pts[i]+sdv*e*ww+nn[i]*(.0018*s if e==0 else 0)); UV.append(((k+.5+e*.47)/6,1-u)); C.append((tone,layer,.45+.55*min(1,u*1.6)*(.55+.45*layer)))
        F+=[[b0+i*3+e,b0+i*3+e+1,b0+(i+1)*3+e+1,b0+(i+1)*3+e] for i in range(SEG) for e in(0,1)]
    # the ready-made cut below the locks, so that no scalp shows between them
    cp=joints['cap']; b0=len(V); own=len(V)
    if cp is None: return simple(V,F,UV),np.array(C),hc,own
    V=list(V)+cp.p.tolist(); F+=[[i+b0 for i in f] for f in cp.f]; uv=np.zeros((len(cp.p),2)); 
    for f,u in zip(cp.f,cp.uv): uv[f]=u
    UV+=[tuple(u) for u in uv]; C+=[(1.,.5,.8)]*len(cp.p)
    return simple(V,F,UV),np.array(C),hc,own
# ------------------------------------------------------------------ one person
def build(name):
    c=CAST[name]; m=TargetService.get_default_macro_info_dict(); m.update(gender=float(c.get('g',1)),**c['body']); m['race']=dict(asian=.04,caucasian=.92,african=.04)
    b=HumanService.create_human(macro_detail_dict=m,scale=.1); b.name=name
    for k,v in both(c['face']).items():
        if v: TargetService.load_target(b,TargetService.target_full_path(k.split('/')[1]),weight=v)
    rig=HumanService.add_builtin_rig(b,'default')
    add=lambda k,f,t,**a:HumanService.add_mhclo_asset(f'{U}/{k}/{f}/{f}.mhclo',b,asset_type=t,subdiv_levels=0,material_type='MAKESKIN',import_subrig=False,**a)
    O=dict(brow=add('eyebrows',c['brow'],'Eyebrows'),lash=add('eyelashes','eyelashes01','Eyelashes'),eyes=add('eyes','high-poly','Eyes'),teeth=add('teeth','teeth_base','Teeth'),suit=add('clothes',c['suit'],'Clothes'),shoes=add('clothes',c['shoes'],'Clothes'))
    if c['base']: O['cap']=add('hair',c['base'],'Hair')
    for q in list(b.modifiers):
        if q.type=='MASK' and q.name.startswith('Delete'): b.modifiers.remove(q)
    pose(rig); bpy.context.view_layer.update(); M={k:Mesh(o) for k,o in O.items()}; M['body']=Mesh(b)
    J0={x.name:np.array(x.head) for x in rig.pose.bones}; J1={x.name:np.array(x.tail) for x in rig.pose.bones}
    lo=M['shoes'].p[:,2].min(); s=c['h']/(M['body'].p[:,2].max()-lo); cy=J0['upperleg01.L'][1]; mv=lambda p:(p-np.array([0,cy,lo]))*s
    for q in M.values(): q.p=mv(q.p)
    J0={k:mv(v) for k,v in J0.items()}; J1={k:mv(v) for k,v in J1.items()}; av=lambda *k:np.mean([J0[i] for i in k],0)
    zt=J0['upperleg01.L'][2]; J={'hips':np.array([0,0,zt+.02]),'spine':J0['spine04'],'chest':J0['spine02'],'neck':J0['neck01'],'head':J0['head'],'jaw':J0['jaw']}
    lp=M['body'].w['lips']>.5; lips=M['body'].p[lp]; 
    for n in 'LR':
        sg=1 if n=='L' else -1; e='.'+n; J.update({'shld'+n:J0['clavicle'+e],'uarm'+n:J0['upperarm01'+e],'farm'+n:J0['lowerarm01'+e],'hand'+n:J0['wrist'+e],'fing'+n:av(*[f'finger{i}-1{e}' for i in '2345']),'fing2'+n:av(*[f'finger{i}-2{e}' for i in '2345']),'thumb'+n:J0['finger1-1'+e],'thigh'+n:J0['upperleg01'+e],'shin'+n:J0['lowerleg01'+e],'foot'+n:J0['foot'+e],'toe'+n:av(*[f'toe{i}-1{e}' for i in '1234'])})
        J['lid'+n]=J0['eye'+e]; ex=J0['eye'+e]; J['brow'+n]=M['brow'].p[M['brow'].p[:,0]*sg>0].mean(0); J['mc'+n]=lips[(lips[:,0]*sg).argmax()]
    J={k:np.asarray(v,float) for k,v in J.items()}
    def weights(q,force=None):
        W=np.zeros((len(q.p),len(BONES)))
        if force: W[:,BI[force]]=1; return W
        for k,v in q.w.items():
            o=ours(k)
            if o in BI and not k.startswith(('helper','joint')): W[:,BI[o]]+=v
        W/=np.maximum(W.sum(1,keepdims=True),1e-6)
        for n in 'LR': # the corners of the mouth and the brows pull the skin around them
            for bn,r,a in(('mc'+n,.0135*s,.85),('brow'+n,.017*s,.9)):
                d=(q.p-J[bn])/(np.array([1.25,1.6,.62]) if bn[0]=='b' else np.array([1,1.4,1])); k=np.exp(-(np.linalg.norm(d,axis=1)/r)**2)*a*(W[:,BI['head']]+W[:,BI['jaw']]); W*=(1-k)[:,None]; W[:,BI[bn]]+=k
        W[(W.sum(1)<.5)]=0; W[W.sum(1)<.5,BI['head']]=1; ix=np.argsort(-W,1)[:,4:]; np.put_along_axis(W,ix,0,1); return W/W.sum(1,keepdims=True)
    body=M['body']; suit=M['suit']; parts=[]   # (material, mesh, rgb, ao or None, uv2, weights)
    along={n:(lambda p,n=n:((p-J['uarm'+n])@unit(J['hand'+n]-J['uarm'+n]))) for n in 'LR'}; La=np.linalg.norm(J['handL']-J['uarmL']); cut=La*.72 if c.get('rolled') else 9
    def arm(p,q=None): # how far down the arm a point is, 0 for everything that is not arm
        d=unit(J['handL']-J['uarmL']); x=p*np.array([1,1,1.]); x[:,0]=np.abs(x[:,0]); t=(x-J['uarmL'])@d; off=np.linalg.norm(x-J['uarmL']-t[:,None]*d,axis=1); return np.where((off<(.115 if q is None else q))&(t>0),t,0)
    # -------- clothes
    cp=suit.comps(); md=suit.mid(); pcs=[(k,cp==k) for k in np.unique(cp)]; jeans=np.zeros(len(suit.f),bool); jacket=np.zeros(len(suit.f),bool); drop=np.zeros(len(suit.f),bool); info=[]
    for k,q in pcs:
        v=np.unique([i for f,g in zip(suit.f,q) if g for i in f]); lo_,hi_=suit.p[v].min(0),suit.p[v].max(0); n_f=int(q.sum()); info.append((n_f,lo_.round(2).tolist(),hi_.round(2).tolist()))
        if hi_[2]<zt+.17*s and lo_[2]<.4: jeans|=q
        elif c['suit']=='male_casualsuit05':
            if hi_[2]-lo_[2]<.25 and hi_[2]<J['neck'][2]-.08: drop|=q           # the pockets of the jacket
            elif n_f==234 or hi_[0]-lo_[0]>.7 or (lo_[2]>1.1*s and hi_[2]>J['neck'][2]-.05*s and lo_[1]<suit.p[:,1].min()+.03 ): jacket|=q
    SP=SPLIT.get(c['suit']); more=[]
    if SP:
        kd=np.array([SP.get(int((cp==k).sum()),'button') for k in cp]); jeans=kd=='pants'; jacket=kd=='jacket'; shirt=suit.part(kd=='shirt'); knit=suit.part(jacket); pants=suit.part(jeans)
        for k,mt,col in(('tie','tie',c.get('tie')),('blouse','silk',c.get('shirt')),('button','thing','1C1714')):
            if (kd==k).any(): more.append((mt,suit.part(kd==k),col))
    else:
        drop|=(c['suit']=='male_casualsuit05')&~jeans&~jacket&(md[:,2]<zt+.05*s) # the hem of the shirt is inside the trousers
        pants=suit.part(jeans); shirt=suit.part(~jeans&~jacket&~drop); knit=suit.part(jacket) if jacket.any() else None
    if c['suit']=='male_casualsuit03': # the hem a little higher, so that it does not hang between the knees when sitting
        z=shirt.p[:,2]; hi=zt+.16*s; lo=z.min(); q=z<hi; z[q]+=.05*s*((hi-z[q])/(hi-lo))
    dl=[k for k in body.w if k.startswith('Delete')]; print('SUIT',name,info[:4],dl); nz=np.zeros(len(body.p)); sk=[k for k in dl if 'hoe' in k or 'lat' in k or c['shoes'] in k]; hide=np.max([body.w[k] for k in dl if k not in sk]+[nz],0)>.5; hs=np.max([body.w[k] for k in sk]+[nz],0)>.5
    if c.get('rolled'):
        a=arm(shirt.p); shirt.keep([a[q].mean()<cut for q in shirt.f]); bare=arm(body.p)>cut-.05; hide&=~bare
        from collections import Counter
        ed=Counter(tuple(sorted((q[i],q[(i+1)%len(q)]))) for q in shirt.f for i in range(len(q))); a=arm(shirt.p); rim=[e for e,k in ed.items() if k==1 and a[list(e)].min()>cut-.06]
        nx={}; [nx.setdefault(x,[]).append(y) for e in rim for x,y in(e,e[::-1])]
        for n,sg in(('L',1),('R',-1)):
            ring=[i for i in nx if shirt.p[i,0]*sg>0]; lp_=[ring[0]]
            while True:
                z=[i for i in nx[lp_[-1]] if i not in lp_]
                if not z: break
                lp_.append(z[0])
            d=unit(J['hand'+n]-J['farm'+n]); P=shirt.p[lp_]; ce=P.mean(0); P=P-((P-ce)@d)[:,None]*d; shirt.p[lp_]=P; out=unit(P-ce); rings=[P,P+out*.0045,P+out*.0075-d*.006,P+out*.0085-d*.022,P+out*.0080-d*.038,P+out*.0045-d*.043,P+out*.0005-d*.042]; m_=len(P); k=len(rings)
            V=np.concatenate(rings); fc=[[i*m_+j,i*m_+(j+1)%m_,(i+1)*m_+(j+1)%m_,(i+1)*m_+j] for i in range(k-1) for j in range(m_)]; cf=simple(V,fc,np.full((len(V),2),.02)); cn=cf.normals()
            if ((cn*np.tile(out,(k,1))).sum(1)).mean()<0: cf.f=[q[::-1] for q in cf.f]
            cf.w={'lowerarm01.'+n:np.ones(len(V))}; shirt=join([shirt,cf])
    under=(body.p[:,1]>J['neck'][1]-.012*s)&(body.p[:,2]<J['neck'][2]-.012*s)&(np.abs(body.p[:,0])<.22*s)&(body.p[:,2]>zt); hide|=under # the back is always covered
    fv=np.array([hide[q].all() or hs[q].all() for q in body.f]); body.keep(~fv)
    cap=M.get('cap'); cv=BVHTree.FromPolygons(cap.p.tolist(),tri(cap.f).tolist()) if cap else None; hcz=J0['eye.L'][2]+.03*s; hcen=np.array([0,J0['head'][1]*.6,hcz]); bn=body.normals(); capm=np.zeros(len(body.p))
    for i in(np.nonzero(body.p[:,2]>J0['head'][2])[0] if cap else ()):
        h=cv.ray_cast(Vector(body.p[i]-bn[i]*.004),Vector(bn[i]),.05); capm[i]=1. if h[0] is not None else 0.
    ear=body.w.get('ears',np.zeros(len(body.p)))
    if c['style']=='sides': q=body.p; ez=J0['eye.L'][2]; ey=q[ear>.5][:,1].mean(); capm=((q[:,2]<ez+(.052+.012*np.clip((q[:,1]-ey)/(.05*s),-1,0))*s)&(q[:,2]>ez-(.008 if False else .012+.045*st(ey,ey+.04*s,q[:,1]))*s)&(q[:,1]>ey-.030*s)).astype(float)
    capm*=ear<.3
    E=body.edges() if hasattr(body,'edges') else np.array([(q[i],q[(i+1)%len(q)]) for q in body.f for i in range(len(q))]); sm=capm.copy(); dg=np.maximum(np.bincount(E.ravel(),minlength=len(sm)),1)
    for _ in range(2): a=np.zeros(len(sm)); np.add.at(a,E[:,0],sm[E[:,1]]); np.add.at(a,E[:,1],sm[E[:,0]]); sm=.5*sm+.5*a/dg
    # -------- eyes: balls whose pupil is drawn by the shader
    ev=[];ef=[];eu=[]; er=[]
    for n,sg in(('L',1),('R',-1)):
        q=M['eyes'].p[M['eyes'].p[:,0]*sg>0]; o=(q.min(0)+q.max(0))/2; r=(q[:,0].max()-q[:,0].min())/2; er.append(r); o=np.array([o[0],q[:,1].min()+r*1.045,o[2]]); print('EYE',n,(q.max(0)-q.min(0)).round(4),o.round(4)); b0=len(ev); nu,nv=24,12; J['lid'+n]=o.copy()
        for i in range(nv+1):
            for k in range(nu): th=math.radians(84)*i/nv; ph=2*np.pi*k/nu; dv=np.array([math.sin(th)*math.cos(ph),-math.cos(th),math.sin(th)*math.sin(ph)]); ev.append(o+dv*r*(1+.045*max(0,1-(th/.52)**2))); eu.append((.5+.5*dv[0],.5+.5*dv[2]))
        ef+=[[b0+i*nu+k,b0+i*nu+(k+1)%nu,b0+(i+1)*nu+(k+1)%nu,b0+(i+1)*nu+k][::-1] for i in range(nv) for k in range(nu)]
    def hang(W,p): # long hair rests on the shoulders
        k=st(J['neck'][2]+.05*s,J['neck'][2]-.07*s,p[:,2])[:,None]; X=np.zeros_like(W); X[:,BI['chest']]=1; return W*(1-k)+X*k
    eyes=simple(ev,ef,eu); eye=(J['lidL']+J['lidR'])/2
    # -------- the light that reaches every point, from the things around it
    shoe_=simple_deci(M['shoes'],1500) if not c.get('watch') and not c.get('phones') else M['shoes']; solid=[body,shirt,pants,M['shoes']]+([knit] if knit else []); al=join(solid); tr=BVHTree.FromPolygons(al.p.tolist(),tri(al.f).tolist()); g=np.random.default_rng(1).normal(size=(40,3)); g=unit(g)
    def ao(q,far=.22,k=1.,n=None):
        if not len(q.f): return np.zeros(len(q.p))
        n=q.normals() if n is None else n; o=np.zeros(len(q.p))
        for i,(p,v) in enumerate(zip(q.p,n)):
            d=unit(g+v*1.02); a=0
            for x in d:
                h=tr.ray_cast(Vector(p+v*.0025+x*.001),Vector(x),far)
                if h[0] is not None: a+=1-h[3]/far*.8
            o[i]=1-a/len(d)
        return np.clip(o,0,1)**k
    skirt=None
    if c.get('gown'):
        top=zt+.12*s; hv=join([pants,shirt]).tidy(); a=arm(hv.p,.14); hv.keep([a[q].max()<.06 and np.abs(hv.p[q][:,0]).max()<.215*s for q in hv.f]); hb=BVHTree.FromPolygons(hv.p.tolist(),tri(hv.f).tolist()); cy_=pants.p[pants.p[:,2]>zt][:,1].mean(); K=72; an=np.linspace(0,2*np.pi,K+1)[:-1]; Zs=np.concatenate([np.linspace(top,zt-.10*s,9),np.linspace(zt-.10*s,.045,16)[1:]]); R_=np.zeros((len(Zs),K))
        for i,z in enumerate(Zs):
            for k,a in enumerate(an):
                dv=np.array([math.sin(a),-math.cos(a),0]); o=np.array([0,cy_,z])
                if z>zt-.11*s: h=hb.ray_cast(Vector(o+dv*.6),Vector(-dv),.6); R_[i,k]=.6-h[3] if h[0] is not None else 0
        for i in range(9): x=R_[i]; x[x==0]=np.median(x[x>0]); R_[i]=np.maximum(x,.5*(np.roll(x,1)+np.roll(x,-1)))+.005
        for i in range(1,9): R_[i]=np.maximum(R_[i],R_[i-1]*(1.0 if Zs[i]>zt else .995))
        for _ in range(3): R_[:9]=np.maximum(R_[:9],(R_[:9]+np.roll(R_[:9],1,1)+np.roll(R_[:9],-1,1))/3)
        ph=np.random.default_rng(sum(map(ord,name))).uniform(0,6.3,3)
        for i in range(9,len(Zs)):
            t=(i-8)/(len(Zs)-9); rd=.6*R_[8]+.4*R_[8].mean(); R_[i]=rd*(1+.30*t)+.020*t+(.011*np.sin(an*9+ph[0])+.006*np.sin(an*17+ph[1]+2*t)+.004*np.sin(an*5+ph[2]))*t*1.3
        V=np.stack([np.sin(an)[None]*R_,cy_-np.cos(an)[None]*R_-.0*R_,np.repeat(Zs[:,None],K,1)],2).reshape(-1,3); fc=[[i*K+k,(i+1)*K+k,(i+1)*K+(k+1)%K,i*K+(k+1)%K][::-1] for i in range(len(Zs)-1) for k in range(K)]; skirt=simple(V,fc)
        if (skirt.normals()*(V-np.array([0,cy_,0]))*[1,1,0]).sum(1).mean()<0: skirt.f=[q[::-1] for q in skirt.f]
        shirt.keep([shirt.p[q][:,2].max()>top-.05*s for q in shirt.f]); pants.keep([pants.p[q][:,2].max()<.16 for q in pants.f]); 
        sW=np.zeros((len(V),len(BONES))); dn=st(top-.05*s,zt-.25*s,V[:,2]); lf=st(-.09*s,.09*s,V[:,0]); low=st(J['shinL'][2]+.12*s,J['shinL'][2]-.20*s,V[:,2])*.45; sW[:,BI['hips']]=1-.8*dn
        for n,x in(('L',lf),('R',1-lf)): sW[:,BI['thigh'+n]]=.8*dn*x*(1-low); sW[:,BI['shin'+n]]=.8*dn*x*low
        solid.append(skirt); al=join(solid); tr=BVHTree.FromPolygons(al.p.tolist(),tri(al.f).tolist())
    white=lambda q,h:np.tile(lin(h),(len(q.p),1)); zero=lambda q:np.zeros((len(q.p),2))
    parts.append(('skin',body,np.stack([sm,ear,(st(J['neck'][2]-.018*s,J['neck'][2]-.024*s,body.p[:,2]+.10*(body.p[:,1]-J['neck'][1]))*(np.abs(body.p[:,0])<.16*s) if c.get('tee') else np.zeros(len(sm)))],1),ao(body,.10,.9),zero(body),weights(body)))
    def cloth_uv(q):
        """metres on the cloth: round the body or the arm, and down from the band of the pattern"""
        a=arm(q.p); u=np.zeros((len(q.p),2)); zb=J['uarmL'][2]-.165*s; tr_=a<=.02; r=.17*s; an=np.arctan2(q.p[:,0],-q.p[:,1]); u[:,0]=np.where(np.abs(an)<1.0,q.p[:,0]*1.05,an*r); u[:,1]=q.p[:,2]-zb
        for n,sg in(('L',1),('R',-1)):
            k=(a>.02)&(q.p[:,0]*sg>0); d=unit(J['handL' if sg>0 else 'handR']-J['uarm'+n]); e=np.array([d[2],0,-d[0]])*sg; o=q.p-J['uarm'+n]; u[k,0]=np.arctan2(o[k,1],o[k]@e)*.055*s; u[k,1]=(.165*s*.92-a[k])
        return u
    sn=shirt.normals(); back=(sn[:,1]>.15)&(shirt.p[:,1]>J['neck'][1]-.01)&(shirt.p[:,2]<J['neck'][2]+.012*s); sx=shirt.p[:,0]+back*.6*np.sign(shirt.p[:,0]+1e-6); a_=arm(shirt.p); sx=np.where((a_>La*.93)&bool(c.get('vest')),0,sx); sz=shirt.p[:,2]-(J['neck'][2]-.31*s); sz=np.where((a_>La*.93)&bool(c.get('vest')),.31*s,sz)
    col_=white(shirt,c.get('gown') or c.get('shirt','F3F2EE'))
    if c.get('vest'): col_=np.array(col_,float); col_[(shirt.p[:,1]>J['neck'][1]-.01*s)&(shirt.p[:,2]<J['neck'][2]+.01*s)]=(.2,.2,.2) # only the front has a neckline
    parts.append(('silk' if c.get('gown') and not knit else 'vee' if c.get('vest') else 'shirt',shirt,col_,ao(shirt),np.stack([sx,sz],1),weights(shirt)))
    if skirt:
        parts.append(('silk',skirt,white(skirt,c['gown']),np.clip(ao(skirt,.18)*1.15,0,1),zero(skirt),sW))
        if c.get('sash'):
            P=[]; tp=np.stack([V[8*0:K,0],V[:K,1],V[:K,2]],1); ce=np.array([0,cy_,0]); ot_=unit((tp-ce)*[1,1,0]); P=np.concatenate([tp+ot_*o+np.array([0,0,z*s]) for z,o in((-.026,.001),(-.026,.005),(.0,.007),(.022,.005),(.022,-.004))]); sa=simple(P,[[i*K+k,i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k] for i in range(4) for k in range(K)]); parts.append(('silk',sa,white(sa,c['sash']),np.full(len(P),.95),zero(sa),np.tile(sW[0],(len(P),1))))
    if len(pants.f):
        pw=weights(pants); z=pants.p[:,2]; k=np.clip((zt+.01*s-z)/(.09*s),0,1); k=k*k*(3-2*k)*np.clip((.075*s-np.abs(pants.p[:,0]))/(.03*s),0,1); move=pw[:,BI['hips']]*k; lf=np.clip(pants.p[:,0]/(.03*s)*.5+.5,0,1) # the cloth between the legs goes with the thighs
        pw[:,BI['hips']]-=move; pw[:,BI['thighL']]+=move*lf; pw[:,BI['thighR']]+=move*(1-lf)
        parts.append(('pants',pants,white(pants,c.get('pants','202020')),ao(pants),pants.p[:,[0,2]]*1.0+pants.p[:,[1,1]]*np.array([.9,0]),pw))
    if knit: ku=cloth_uv(knit); ku[:,1]+=0 if name=='emre' else 5; parts.append(('knit' if c.get('knit') else 'pants',knit,white(knit,c.get('knit') or c.get('jacket') or c['jacket_over']),ao(knit),ku,weights(knit)))
    for mt,q,col in more: parts.append((mt,q,white(q,col),ao(q,.08),np.stack([q.p[:,0],q.p[:,2]],1),weights(q)))
    sh=shoe_; parts.append(('shoe',sh,white(sh,'FFFFFF'),ao(sh,.12),zero(sh),weights(sh)))
    t=M['teeth']; o=simple_deci(t,900); parts.append(('tooth',o,white(o,'FFFFFF'),np.full(len(o.p),.8)*st(eye[1]+.05*s,eye[1]-.005*s,o.p[:,1]),zero(o),weights(o)))
    br=M['brow']; la=M['lash']; parts.append(('brow',br,white(br,c.get('browc',c['hair'])),np.ones(len(br.p)),zero(br),weights(br))); parts.append(('lash',la,white(la,'0B0706'),np.ones(len(la.p)),zero(la),weights(la)))
    parts.append(('eyes',eyes,None,None,None,weights(eyes,'head')))
    if c['style'] or cap: hr,hcol,hc,own=hair(c,body,(sm>.6)*1.,dict(cap=cap,eye=eye,headc=np.array([0,(body.p[body.p[:,2]>eye[2]].min(0)[1]+body.p[body.p[:,2]>eye[2]].max(0)[1])/2,0])),s*1.0); parts.append(('hair',hr,lin(c['hair'])[None]*hcol[:,:1],hcol[:,2],np.stack([hcol[:,1],hr.p[:,2]],1),hang(weights(hr,'head'),hr.p),unit(hr.p-hc),np.arange(len(hr.p))>=own))
    # -------- the tie lies on the shirt
    _a=join([shirt,pants,body]); sb=BVHTree.FromPolygons(_a.p.tolist(),tri(_a.f).tolist()); lo_=0; ze=zt+.075*s; ot=BVHTree.FromPolygons(shirt.p.tolist(),tri(shirt.f).tolist()); nk=BVHTree.FromPolygons(body.p.tolist(),tri(body.f).tolist()); zk=J['neck'][2]-.02*s
    def front(x,z,sb=sb):
        h=sb.ray_cast(Vector((x,-.6,z)),Vector((0,1,0)),1.0); return h[0].y if h[0] is not None else None
    if c.get('tie') and not SP:
        while zk>J['neck'][2]-.16*s: # down to where the two sides of the shirt meet
            h=ot.ray_cast(Vector((0,-.6,zk)),Vector((0,1,0)),1.0); g_=nk.ray_cast(Vector((0,-.6,zk)),Vector((0,1,0)),1.0)
            if h[0] is not None and (g_[0] is None or h[0].y<g_[0].y): break
            zk-=.003*s
        zk+=.012*s; print('KNOT',name,round((J['neck'][2]-zk)/s,3))
        Z=np.linspace(zk-.02*s,ze,22); V=[];UV=[]; yp=None
        for i,z in enumerate(Z):
            t_=i/21; hw=(.0165+.0225*t_)*s if t_<.93 else .039*s; x0=.0045*math.sin(t_*3+lo_*40)
            ys=[front(x0+e*hw,z) for e in(-1.15,-.8,-.4,0,.4,.8,1.15)]+[front(x0+e*hw,z-.012) for e in(-1,0,1)]; yy=min([y for y in ys if y is not None],default=yp)-.0065; yp=yy if yp is None else min(yy,.6*yp+.4*yy)
            for k,e in enumerate((-1,-.5,0,.5,1)): V.append((x0+e*hw,yp+.0030*e*e-.0008,z-(.030*s*(1-abs(e)) if i==21 else 0))); UV.append((e*hw,z-zk))
        n5=5; F=[[i*n5+k,i*n5+k+1,(i+1)*n5+k+1,(i+1)*n5+k] for i in range(21) for k in range(4)]; tb=len(V)
        ky=min(y for y in(front(0,zk),front(.01,zk),front(-.01,zk),V[2][1]) if y is not None)-.006
        for i in range(7): # the knot
            a=i/6; hw=(.0215-.0085*a)*s*(1-.25*(a==0)); z=zk+.016*s-.040*s*a; dp=(.010+.004*math.sin(a*3.1))*s
            for k in range(12): h=2*np.pi*k/12; V.append((hw*math.copysign(abs(math.cos(h))**.7,math.cos(h)),ky+.004-dp*math.copysign(abs(math.sin(h))**.8,math.sin(h)),z)); UV.append((hw*math.cos(h)*1.1+.011,z*1.0+math.cos(h)*.01))
        F+=[[tb+i*12+k,tb+i*12+(k+1)%12,tb+(i+1)*12+(k+1)%12,tb+(i+1)*12+k] for i in range(6) for k in range(12)]+[[tb+k for k in range(12)],[tb+72+k for k in range(12)][::-1]]
        ax=np.array([0,J['neck'][1]+.004*s,0]); zc=J['neck'][2]+.026*s
        for sg in(1,-1): # the band: from the knot over the skin, then under the collar to the back of the neck
            b0=len(V); K=11
            for i in range(K):
                a=i/(K-1); ph=a*2.0; z=zk+.010*s+(zc-zk)*st(0,.62,a)
                for k,e in enumerate((-1,0,1)):
                    zz=z+e*.0085*s; dv=np.array([sg*math.sin(ph),-math.cos(ph),0]); o=ax+np.array([0,0,zz])+dv*.3; best=None
                    h=nk.ray_cast(Vector(o),Vector(-dv),.3); best=.3-h[3] if h[0] is not None else .055*s
                    if a<.12: best=max(best,-(ky+.004)+ax[1]) # behind the knot
                    V.append(ax+np.array([0,0,zz])+dv*(min(best,.115*s)+.0035*s+.001*(k==1))); UV.append((e*.0085,ph*.06))
            F+=[[b0+i*3+k,b0+i*3+k+1,b0+(i+1)*3+k+1,b0+(i+1)*3+k][::-sg] for i in range(K-1) for k in(0,1)]
        tie=simple(V,F,UV); tw=weights(tie,'chest'); k=st(J['chest'][2]+.06,J['spine'][2],tie.p[:,2]); tw[:,BI['chest']]=1-k; tw[:,BI['spine']]=k; parts.append(('tie',tie,white(tie,c['tie']),np.clip(ao(tie,.05,.6),.45,1),np.array(UV),tw))
    # -------- small things: glasses, wires, the watch
    sm_=[];sc=[];sw=[]
    def put(vf,col,bone): sm_.append(simple(*vf)); sc.append(np.tile(col,(len(vf[0]),1))); W=np.zeros((len(vf[0]),len(BONES))); W[:,BI[bone]]=1; sw.append(W)
    eb=BVHTree.FromPolygons(body.p.tolist(),tri(body.f).tolist()); black=lin(c.get('rim','121214')); ears={n:body.p[(ear>.5)&(body.p[:,0]*sg>0)] for n,sg in(('L',1),('R',-1))}
    if c.get('stache'):
        rg=np.random.default_rng(3); V=[];F=[];UV=[];lt=lips[lips[:,2]>np.median(lips[:,2])]; mw=np.abs(lips[:,0]).max()*1.02; zu=lips[:,2].max(); hb=eb=BVHTree.FromPolygons(body.p.tolist(),tri(body.f).tolist())
        for _ in range(150):
            x=rg.uniform(-1,1); z=zu+(.0135-.0095*abs(x)**1.5)*s*rg.uniform(.35,1); h=eb.ray_cast(Vector((x*mw,-.6,z)),Vector((0,1,0)),1.); 
            if h[0] is None: continue
            p=np.array(h[0]); n=np.array(h[1]); fl=unit(np.array([x*1.1+rg.normal(0,.18),-.25,-1.])); sd=unit(np.cross(fl,n)); L=rg.uniform(.010,.015)*s; b0=len(V); k=int(rg.integers(0,4)); 
            for i_ in range(4):
                u=i_/3; q=p+n*(.0012+.0030*math.sin(math.pi*min(1,.2+.7*u)))*s+fl*L*u
                for e in(-1,1): V.append(q+sd*e*.0030*s*(1-.45*u)); UV.append(((k+.5+e*.45)/6,1-u))
            F+=[[b0+i_*2,b0+i_*2+1,b0+i_*2+3,b0+i_*2+2] for i_ in range(3)]
        q=simple(V,F,UV); parts.append(('hair',q,white(q,c['stache'])*1.2,np.full(len(V),.85),np.full((len(V),2),.5),weights(q,'head'),np.tile(unit(np.array([0,-1,.35])),(len(V),1)),np.zeros(len(V))))
    hy=(body.p[body.p[:,2]>eye[2]].min(0)[1]+body.p[body.p[:,2]>eye[2]].max(0)[1])/2; a=arm(al.p,.14); trunk=al.part([a[q].max()<.07 for q in al.f]); ob=BVHTree.FromPolygons(trunk.p.tolist(),tri(trunk.f).tolist())
    if c.get('scarf'):
        fb=BVHTree.FromPolygons(body.p.tolist(),tri(body.f).tolist()); C_=np.array([0,hy-.004*s,eye[2]-.005*s]); K=56; NR=18; an=np.linspace(0,2*np.pi,K+1)[:-1]; Rr=np.zeros((NR,K)); D=np.zeros((NR,K,3)); up=np.cos(an)
        f0=np.radians(np.where(up>0,68-20*up,68+14*(-up)))
        for i in range(NR):
            ph=f0+(np.pi-f0)*(i/(NR-1))**.9; D[i]=np.stack([np.sin(ph)*np.sin(an),-np.cos(ph),np.sin(ph)*np.cos(an)],1)
            for k in range(K): h=fb.ray_cast(Vector(C_+D[i,k]*.5),Vector(-D[i,k]),.5); x=.5-h[3] if h[0] is not None else 0; Rr[i,k]=min(x,(.108 if D[i,k,2]<-.3 else .16)*s)
        Rr[Rr==0]=.09*s; Rr[0]=np.minimum(Rr[0],np.median(Rr[0])*1.2)
        for _ in range(8): Rr=np.maximum(Rr,(np.roll(Rr,1,1)+np.roll(Rr,-1,1)+np.vstack([Rr[:1],Rr[:-1]])+np.vstack([Rr[1:],Rr[-1:]]))/4)
        Rr+=.0065*s+.0014*s*np.sin(an*13)[None]*np.linspace(1,0,NR)[:,None]; Rr[0]-=.0045*s; V=(C_+D*Rr[...,None]).reshape(-1,3); fc=[[i*K+k,i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k] for i in range(NR-1) for k in range(K)]; hd=simple(V,fc)
        if (hd.normals()*(V-C_)).sum(1).mean()<0: hd.f=[q[::-1] for q in hd.f]
        parts.append(('silk',hd,white(hd,c['scarf']),np.clip(np.repeat(np.linspace(.75,1.3,NR),K),0,1),zero(hd),weights(hd,'head')))
        NR=16; V=[]; zn=J['neck'][2]; cz=body.p[weights(body)[:,BI['jaw']]>.6][:,2].min(); print('CHIN',cz-zn)

        Rr=np.zeros((NR,K)); Zr=np.zeros((NR,K)); ax_=np.array([0,J['neck'][1]-.004*s,0])
        for i in range(NR):
            t=i/(NR-1)
            for k,a in enumerate(an):
                fr_=max(0,math.cos(a)); dv=np.array([math.sin(a),-math.cos(a),0]); z=zn+((cz-zn+.004*s)*fr_+.085*s*(1-fr_))-((.105+.080*fr_**2+.02*max(0,-math.cos(a)))*s)*t; Zr[i,k]=z
                h=ob.ray_cast(Vector(ax_+np.array([0,0,z])+dv*.5),Vector(-dv),.5); x=.5-h[3] if h[0] is not None else 0
                if z>cz-.025*s and fr_>.2: x=0 # the chin is not part of the neck
                cl=(.135+.02*abs(math.sin(a)))*s
                if x>cl: # over the shoulder
                    q=ax_+dv*(cl+.010*s); h=ob.ray_cast(Vector((q[0],q[1],zn+.12*s)),Vector((0,0,-1)),.6); Zr[i,k]=max(z,h[0].z+.015*s) if h[0] is not None and h[0].z<zn+.045*s else z
                Rr[i,k]=max(min(x,cl)+.010*s,(.060+.045*t)*s)
        for _ in range(4): Rr=np.maximum(Rr,(np.roll(Rr,1,1)+np.roll(Rr,-1,1)+np.vstack([Rr[:1],Rr[:-1]])+np.vstack([Rr[1:],Rr[-1:]]))/4)
        Rr+=np.sin(an*9+np.linspace(0,2.5,NR)[:,None])*.0025*s*np.linspace(0,1,NR)[:,None]; V=np.stack([np.sin(an)*Rr,ax_[1]-np.cos(an)*Rr,Zr],2)
        V=V.reshape(-1,3); dr=simple(V,fc[:(NR-1)*K]); 
        if (dr.normals()*(V-np.array([0,J['neck'][1],zn]))*[1,1,.3]).sum(1).mean()<0: dr.f=[q[::-1] for q in dr.f]
        k=st(zn+.0*s,zn+.08*s,V[:,2]); from mathutils.kdtree import KDTree
        kt=KDTree(len(trunk.p)); [kt.insert(Vector(p_),i_) for i_,p_ in enumerate(trunk.p.tolist())]; kt.balance(); tw_=weights(trunk); W=np.array([np.mean([tw_[i_] for _,i_,_2 in kt.find_n(Vector(p_),4)],0) for p_ in V.tolist()]); W[:,[BI[b_] for b_ in('head','jaw','lidL','lidR','browL','browR','mcL','mcR')]]=0; W/=np.maximum(W.sum(1,keepdims=True),1e-6); N_=np.zeros_like(W); N_[:,BI['neck']]=1; W=W*(1-k)[:,None]+N_*k[:,None]; ix=np.argsort(-W,1)[:,4:]; np.put_along_axis(W,ix,0,1); W/=W.sum(1,keepdims=True)
        parts.append(('silk',dr,white(dr,c['scarf']),np.clip(np.repeat(np.linspace(.5,1.2,NR),K),0,1),zero(dr),W))
    if c.get('hat'):
        K=40; an=np.linspace(0,2*np.pi,K+1)[:-1]; o=np.array([0,hy+.004*s,eye[2]+.048*s]); fb=BVHTree.FromPolygons(body.p.tolist(),tri(body.f).tolist()); rr=np.array([max(.06,.5-(lambda h:h[3] if h[0] is not None else .42)(fb.ray_cast(Vector(o+np.array([math.sin(a),-math.cos(a),0])*.5),Vector((-math.sin(a),math.cos(a),0)),.5))) for a in an])+.007*s
        for _ in range(6): rr=np.maximum(rr,(np.roll(rr,1)+np.roll(rr,-1))/2)
        V=np.concatenate([np.stack([np.sin(an)*rr*g_,-np.cos(an)*rr*g_,np.full(K,z*s)],1)+o for z,g_ in((-.004,.97),(-.004,1.0),(.026,1.015),(.028,.995),(.046,1.05),(.060,1.0),(.066,.80),(.067,.02))]); q=simple(V,[[i*K+k,i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k] for i in range(7) for k in range(K)]); parts.append(('cloth',q,white(q,c['hat']),np.clip(st(-.02,.02,V[:,2]-o[2])*.4+.6,0,1),zero(q),weights(q,'head')))
    if c.get('apron'):
        Z=np.linspace(J['chest'][2]+.10*s,zt-.36*s,26); V=[]; yp=-1.; N7=15
        rows=[]
        for z in Z:
            hw=(.115+.10*st(J['chest'][2]-.02*s,zt+.12*s,z))*s; X=np.linspace(-hw,hw,N7); rows.append([(x,(lambda y:y if y is not None else 9.)(front(x,z,ob))) for x in X])
        Y=np.array([[q[1] for q in r_] for r_ in rows]); Y=np.where(Y>5,np.nan,Y); med=np.nanmin(Y); Y=np.where(np.isnan(Y),med+.09,Y)
        for _ in range(12): Y=np.minimum(Y,.5*Y+.125*(np.hstack([Y[:,:1],Y[:,:-1]])+np.hstack([Y[:,1:],Y[:,-1:]])+np.vstack([Y[:1],Y[:-1]])+np.vstack([Y[1:],Y[-1:]])))
        for i in range(1,26):
            if Z[i]<zt+.05*s: Y[i]=np.minimum(Y[i],Y[i-1]+.004)
        V=[(rows[i][k][0],Y[i,k]-.014*s-.003*s*math.sin(k*1.7)*(i/25),Z[i]) for i in range(26) for k in range(N7)]; q=simple(V,[[i*N7+k,i*N7+k+1,(i+1)*N7+k+1,(i+1)*N7+k] for i in range(25) for k in range(N7-1)]); z=q.p[:,2]; a=st(J['chest'][2]-.02*s,J['spine'][2],z); b_=st(zt+.10*s,zt,z); d_=st(zt,zt-.25*s,z)*.6; lf=st(-.08*s,.08*s,q.p[:,0]); W=np.zeros((len(V),len(BONES))); W[:,BI['chest']]=1-a; W[:,BI['spine']]=a*(1-b_); W[:,BI['hips']]=a*b_*(1-d_); W[:,BI['thighL']]=a*b_*d_*lf; W[:,BI['thighR']]=a*b_*d_*(1-lf); parts.append(('cloth',q,white(q,c['apron']),np.clip(ao(q,.05)+.45,0,1),zero(q),W))
    if c.get('beads'):
        nb=BVHTree.FromPolygons(body.p.tolist(),tri(body.f).tolist()); o=np.array([0,J['neck'][1]+.004*s,0])
        for a in np.linspace(0,2*np.pi,46)[:-1]:
            dv=np.array([math.sin(a),-math.cos(a),0]); z=J['neck'][2]+(.010-.030*(.5+.5*math.cos(a)))*s; h=nb.ray_cast(Vector(o+np.array([0,0,z])+dv*.3),Vector(-dv),.3)
            if h[0] is None: continue
            q=np.array(h[0])+np.array(h[1])*.003*s; u,v=np.meshgrid(np.linspace(0,2*np.pi,7)[:-1],np.linspace(0,np.pi,4)); put((q+np.stack([np.sin(v)*np.cos(u),np.sin(v)*np.sin(u),np.cos(v)],2).reshape(-1,3)*.0042*s,[[i*6+k,i*6+(k+1)%6,(i+1)*6+(k+1)%6,(i+1)*6+k] for i in range(3) for k in range(6)]),lin(c['beads']),'chest')
    if c.get('rings') and not c.get('scarf'):
        for n,sg in(('L',1),('R',-1)):
            e=ears[n]; q=e[e[:,2].argmin()]; a=np.linspace(0,2*np.pi,17); put(tube(np.stack([np.full(17,q[0]+sg*.002),q[1]+np.sin(a)*.009*s,q[2]-.007*s+np.cos(a)*.010*s],1),.0011*s,5),lin(c['rings']),'head')
    if c.get('bag'):
        h_=J['fingR']; o=h_+np.array([0,0,-.075])*s; X,Y_,Z_=.012*s,.085*s,.045*s; P=[]
        for f_,g_ in((-1,.92),(-.8,1),(.8,1),(1,.92)): a=np.linspace(0,2*np.pi,25)[:-1]; P.append(np.stack([np.full(24,f_*X),np.sign(np.sin(a))*np.abs(np.sin(a))**.35*Y_*g_,np.sign(np.cos(a))*np.abs(np.cos(a))**.35*Z_*g_],1)+o)
        put((np.concatenate(P),[[i*24+k,i*24+(k+1)%24,(i+1)*24+(k+1)%24,(i+1)*24+k] for i in range(3) for k in range(24)]+[list(range(24))[::-1],list(range(72,96))]),lin(c['bag']),'handR')
    if c.get('glasses'):
        fy=min(la.p[:,1].min(),br.p[:,1].min())-.004*s; gw,gh=.0250*s,.0155*s; lv=[];lf=[];lu=[]
        for n,sg in(('L',1),('R',-1)):
            o=np.array([J['lid'+n][0]+sg*.0015,0,J['lid'+n][2]-.0025*s]); a=np.linspace(0,2*np.pi,33); X=gw*np.sign(np.cos(a))*np.abs(np.cos(a))**.45; Z_=gh*np.sign(np.sin(a))*np.abs(np.sin(a))**.5; bow=lambda x:fy+ (abs(x)/(.065*s))**2*.010*s; P=np.stack([o[0]+X,[bow(o[0]+x) for x in X],o[2]+Z_],1); put(tube(P,.0012*s,6),black,'head')
            e=ears[n]; et=np.array([sg*np.abs(e[:,0]).mean(),e[:,1].mean(),e[:,2].max()-.006*s]); a0=np.array([o[0]+sg*gw,bow(o[0]+sg*gw),o[2]+gh*.55]); put(tube(curve([a0,a0+np.array([sg*.006,.008,0])*s,(a0+et)/2+np.array([sg*.004*s,0,.001]),et+np.array([sg*.002,0,.001])*s,et+np.array([-sg*.002,.022,-.022])*s],16),.0010*s,5),black,'head')
            b0=len(lv); lv.append((o[0],bow(o[0])-.0005,o[2])); lu.append((.5,.5)); [ (lv.append(tuple(P[i])),lu.append((.5+.5*np.cos(a[i]),.5+.5*np.sin(a[i])))) for i in range(32)]; lf+=[[b0,b0+1+i,b0+1+(i+1)%32][::sg*0+1] for i in range(32)]
        x=J['lidL'][0]-gw; put(tube(curve([(-x,fy+.001,eye[2]+.004*s),(0,fy-.002*s,eye[2]+.007*s),(x,fy+.001,eye[2]+.004*s)],9),.0011*s,6),black,'head')
        lens=simple(lv,lf,lu); parts.append(('lens',lens,None,None,None,weights(lens,'head')))
    if c.get('phones'):
        for n,sg in(('L',1),('R',-1)):
            e=ears[n]; o=np.array([sg*(np.abs(e[:,0]).mean()+.002*s),e[:,1].mean()-.008*s,e[:,2].mean()-.002*s]); u,v=np.meshgrid(np.linspace(0,2*np.pi,9)[:-1],np.linspace(0,np.pi,6)); q=o+np.stack([np.cos(v).ravel()*.0045,(np.sin(v)*np.cos(u)).ravel()*.0065,(np.sin(v)*np.sin(u)).ravel()*.0065],1)*s; put((q,[[i*8+k,i*8+(k+1)%8,(i+1)*8+(k+1)%8,(i+1)*8+k] for i in range(5) for k in range(8)]),lin('DDDDDA'),'head')
            z1=J['neck'][2]; pt=[o+np.array([sg*.004,-.002,-.010])*s,np.array([sg*.066*s,o[1]-.005*s,z1+.075*s])]
            for x,z in((.060,z1-.035*s),(.045,z1-.11*s),(.022,z1-.19*s),(.012,z1-.24*s)): y=front(sg*x*s,z); pt.append(np.array([sg*x*s,(y if y is not None else -.1)-.004,z]))
            w=tube(curve(pt,26),.0011*s,5); put(w,lin('E4E4E0'),'chest'); k=st(z1+.02*s,o[2]-.01*s,sm_[-1].p[:,2]); sw[-1][:,BI['chest']]=1-k; sw[-1][:,BI['head']]=k
    if c.get('watch'):
        d=unit(J['handL']-J['farmL']); o=J['handL']-d*.030*s; e1=np.array([d[2],0,-d[0]]); q=body.p[(np.abs((body.p-o)@d)<.014)&(np.linalg.norm(body.p-o,axis=1)<.07)]; e2=np.array([0,1.,0]); a=(q-o)@e1; b_=(q-o)@e2; ce=o+e1*(a.max()+a.min())/2+e2*(b_.max()+b_.min())/2; ra,rb=(a.max()-a.min())/2+.002,(b_.max()-b_.min())/2+.002; h=np.linspace(0,2*np.pi,25)
        V=np.concatenate([ce+d*z*s+(np.cos(h)[:-1,None]*e1*(ra+t)+np.sin(h)[:-1,None]*e2*(rb+t)) for z,t in((-.010,0),(-.010,.0025),(.010,.0025),(.010,0))]); put((V,[[i*24+k,i*24+(k+1)%24,(i+1)*24+(k+1)%24,(i+1)*24+k] for i in range(3) for k in range(24)]),lin('17181B'),'handL')
        f0=ce+e1*(ra+.004)*(1 if e1[0]*1>0 else -1); nn=e1*(1 if e1[0]>0 else -1); V=np.concatenate([f0+nn*z*s+(np.cos(h)[:-1,None]*d+np.sin(h)[:-1,None]*e2)*r_*s for z,r_ in((-.004,.018),(.004,.018),(.005,.016),(.004,.0155),(.004,.0001))]); put((V,[[i*24+k,i*24+(k+1)%24,(i+1)*24+(k+1)%24,(i+1)*24+k] for i in range(4) for k in range(24)]),lin('8C9096'),'handL'); sc[-1][72:]=lin('101317')
    if sm_: q=join(sm_); parts.append(('thing',q,np.concatenate(sc),np.ones(len(q.p)),zero(q),np.concatenate(sw)))
    textures(name,c,body,weights(body)[:,[BI['lidL'],BI['lidR']]].sum(1))
    return export(name,parts,J)
def simple_deci(q,n):
    me=bpy.data.meshes.new('d'); me.from_pydata(q.p.tolist(),[],q.f); l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.concatenate(q.uv).astype(F4).ravel()); o=bpy.data.objects.new('d',me); bpy.context.scene.collection.objects.link(o)
    for k,v in q.w.items():
        g=o.vertex_groups.new(name=k); [g.add([int(i)],float(v[i]),'REPLACE') for i in np.nonzero(v>.01)[0]]
    m=o.modifiers.new('d','DECIMATE'); m.ratio=n/max(1,len(tri(q.f))); bpy.context.view_layer.update(); return Mesh(o)
def textures(name,c,body,lid=None):
    a=pix(f"{U}/skins/{c['skin']}/"+[f for f in os.listdir(f"{U}/skins/{c['skin']}") if f.endswith('.png')][0],2048)[...,:3]; H=2048; used=np.zeros((256,256),bool)
    for q in body.uv: # only what can be seen of the skin is kept
        lo,hi=np.floor(q.min(0)*256).astype(int),np.ceil(q.max(0)*256).astype(int)
        if (hi-lo).max()<40: used[np.clip(256-hi[1]-2,0,255):np.clip(256-lo[1]+2,0,256),np.clip(lo[0]-2,0,255):np.clip(hi[0]+2,0,256)]=True
    big=np.repeat(np.repeat(used,8,0),8,1)[...,None]; flat=a[big[...,0]].mean(0); a=np.where(big,a,flat)
    tn=c.get('tan',0); a=a*(1-tn)+a*np.array([.86,.80,.74],F4)*tn; p=c.get('pale',0); g=a@np.array([.3,.59,.11],F4); a=a*(1-p)+(a*.75+g[...,None]*.25)*np.array([1.09,1.06,1.06],F4)*p; 
    for key,grp,k_ in(('lips',body.w.get('lips'),.5),('lid',lid,.38)): # make-up
        if not c.get(key) or grp is None: continue
        m_=np.zeros((1024,1024),F4)
        for q,u in zip(body.f,body.uv):
            w=grp[q].mean()
            if w>.72: lo,hi=np.floor(u.min(0)*1024).astype(int),np.ceil(u.max(0)*1024).astype(int); m_[1024-hi[1]:1024-lo[1]+1,lo[0]:hi[0]+1]=w
        for _ in range(2): m_=(m_+np.roll(m_,1,0)+np.roll(m_,-1,0)+np.roll(m_,1,1)+np.roll(m_,-1,1))/5
        m_=np.repeat(np.repeat(m_,2,0),2,1)[...,None]*k_; col=np.array([int(c[key][i:i+2],16)/255 for i in(0,2,4)],F4); g=a@np.array([.3,.59,.11],F4); g0=max(.05,float((g[...,None]*m_).sum()/max(m_.sum(),1e-6))); a=a*(1-m_)+col*(.35+.65*g/g0)[...,None]*m_
    if c.get('size',2048)<2048: a=a.reshape(1024,2,1024,2,3).mean((1,3))
    save(a,T+f'{name}_skin.jpg',3)
    fs=lambda d,ok:[f'{U}/{d}/'+f for f in sorted(os.listdir(f'{U}/{d}')) if f.lower().endswith(('png','jpg')) and ok(f.lower())]; plain=lambda f:not any(k in f for k in('norm','spec','bump','_ao','nrm','thumb'))
    x=c['suit']; f=T+x+'_n.jpg'
    if not os.path.exists(f): save(pix(fs('clothes/'+x,lambda f:'norm' in f)[0],1024)[...,:3],f,3)
    x=c['shoes']; f=T+x+'.jpg'
    if not os.path.exists(f): save(pix(fs('clothes/'+x,plain)[0],512)[...,:3],f,3)
    x=c['base']; f=T+f'cut_{x}.png'
    if x and not os.path.exists(f): # only light and dark is kept, the colour comes from the person
        h=pix(fs('hair/'+x,plain)[0],512); g=h[...,:3]@np.array([.3,.59,.11],F4); k=h[...,3]>.5; m_,d_=g[k].mean(),g[k].std()+1e-4; g=np.clip(.52+(g-m_)/d_*.17,0,1); g=np.where(h[...,3]>.02,g,.5); save(np.concatenate([np.repeat(g[...,None],3,2),h[...,3:]],2),f)
    for k,d in((c['brow'],'eyebrows'),('eyelashes01','eyelashes')):
        f=T+k+'.png'
        if not os.path.exists(f): fs=[i for i in os.listdir(f'{U}/{d}/{k}') if i.endswith('.png')]; save(pix(f'{U}/{d}/{k}/{fs[0]}',512),f)
# what a point is made of, told to the shader through a third set of texture coordinates
KIND={'skin':0,'shirt':1,'silk':8,'vee':9,'cloth':8,'pants':2,'knit':3,'tie':4,'shoe':5,'tooth':6,'thing':7,'lash':0,'brow':1,'lens':2}
SURF={'hair':'hair','lash':'lash','brow':'lash','lens':'lash','eyes':'eyes'}
def export(name,parts,J):
    objs=[]; n_=0
    for q in parts:
        k,m,rgb,a,u2,W=q[:6]; nr=q[6] if len(q)>6 else None; me=bpy.data.meshes.new(k); me.from_pydata(m.p.tolist(),[],m.f); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.concatenate(m.uv).astype(F4).ravel()); li=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',li)
        u2=np.zeros((len(m.p),2)) if u2 is None else u2; rgb,a=(np.ones((len(m.p),3)),np.ones(len(m.p))) if rgb is None else (rgb,a)
        if u2 is not None: l=me.uv_layers.new(name='UV2'); l.data.foreach_set('uv',np.asarray(u2,F4)[li].ravel())
        l=me.uv_layers.new(name='Kind'); l.data.foreach_set('uv',(np.tile(np.array([KIND.get(k,0),0],F4),len(li)) if len(q)<8 else np.stack([q[7][li],q[7][li]*0],1).astype(F4).ravel()))
        if rgb is not None: at=me.color_attributes.new('Color','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.concatenate([np.sqrt(np.clip(rgb,0,1)),np.asarray(a)[:,None]],1).astype(F4).ravel()); me.color_attributes.active_color=at
        me.normals_split_custom_set_from_vertices(nr.tolist() if nr is not None else [tuple(v.normal) for v in me.vertices])
        o=bpy.data.objects.new(k,me); bpy.context.scene.collection.objects.link(o); g_=SURF.get(k,'body'); me.materials.append(bpy.data.materials.get(g_) or bpy.data.materials.new(g_)); n_+=len(m.p)
        for i,b in enumerate(BONES):
            ix=np.nonzero(W[:,i]>.004)[0]
            if len(ix): g=o.vertex_groups.new(name=b); [g.add([int(j)],float(W[j,i]),'REPLACE') for j in ix]
        objs.append(o); print('PART',name,k,len(m.p),len(tri(m.f)))
    # few surfaces: bending each one costs the graphics card a pass of its own (0.27 ms here), and 12 per person halved the frame rate
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.join(); objs=[objs[0]]; objs[0].name='body'
    ar=bpy.data.armatures.new('rig'); r=bpy.data.objects.new(name,ar); bpy.context.scene.collection.objects.link(r); bpy.context.view_layer.objects.active=r; bpy.ops.object.mode_set(mode='EDIT')
    for b in BONES: e=ar.edit_bones.new(b); e.head=J[b]; e.tail=Vector(J[b])+Vector((0,0,.06)); e.roll=0
    for b in BONES:
        if PAR[b]: ar.edit_bones[b].parent=ar.edit_bones[PAR[b]]
    bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.parent=r; m=o.modifiers.new('rig','ARMATURE'); m.object=r; o.select_set(True)
    r.select_set(True); os.makedirs(R+'/assets/models/real',exist_ok=True); bpy.ops.export_scene.gltf(filepath=R+f'/assets/models/real/{name}.glb',use_selection=True,export_format='GLB',export_yup=True,export_materials='EXPORT',export_image_format='NONE',export_vertex_color='ACTIVE',export_skins=True,export_animations=False,export_normals=True,export_all_influences=False)
    print('REAL',name,'points',n_,{k:v.round(3).tolist() for k,v in J.items() if k in('hips','head','lidL','uarmL','farmL','handL','fingL','shinL','footL','mcL')},flush=True)
if __name__=='__main__':
    if A[0]=='atlas': hair_atlas()
    elif A[0]=='list': # what the game has to know about everyone
        for n,c in CAST.items(): print('LIST \t"%s": {%s},'%(n,', '.join('"%s": "%s"'%(a,b) for a,b in(('brow',c['brow']),('hair',c['hair']),('cut','cut_%s'%c['base'] if c['base'] else ''),('suit',c['suit']),('shoes',c['shoes']),('shoe',c['shoe']),('vest',c.get('vest',''))) if b)))
    else:
        for n in A[0].split(','):
            bpy.ops.wm.read_homefile(use_empty=True) if False else (bpy.ops.object.select_all(action='SELECT'),bpy.ops.object.delete()); build(n)
