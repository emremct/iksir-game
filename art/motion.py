"""Moves the clips of the Universal Animation Library 1 and 2 (Quaternius, CC0) onto the skeleton of the cast.
Every bone of the cast has a zero rest rotation, so a clip is a list of local rotations and the way of the hips.
usage: python art/motion.py <UAL1.glb> <UAL2.glb> ; writes assets/motion/clips.json"""
import sys,os,json,struct,base64,math,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FPS=20
# name in the game: (library, clip, first second, last second, loops)
USE={'idle':(1,'Idle_Loop'),'talk':(1,'Idle_Talking_Loop'),'walk':(1,'Walk_Loop'),'walk_formal':(1,'Walk_Formal_Loop'),'jog':(1,'Jog_Fwd_Loop'),'sit':(1,'Sitting_Idle_Loop'),'sit_talk':(1,'Sitting_Talking_Loop'),'sit_down':(1,'Sitting_Enter'),'stand_up':(1,'Sitting_Exit'),
 'dance':(1,'Dance_Loop'),'interact':(1,'Interact'),'pickup':(1,'PickUp_Table'),'crouch_walk':(1,'Crouch_Fwd_Loop'),'flinch':(1,'Hit_Chest'),'startle':(1,'Hit_Head'),'kneel':(1,'Fixing_Kneeling'),'push':(1,'Push_Loop'),
 'fold':(2,'Idle_FoldArms_Loop'),'no':(2,'Idle_No_Loop'),'yes':(2,'Yes'),'rail':(2,'Idle_Rail_Loop'),'rail_call':(2,'Idle_Rail_Call'),'phone':(2,'Idle_TalkingPhone_Loop'),'consume':(2,'Consume'),'carry':(2,'Walk_Carry_Loop'),'throw':(2,'OverhandThrow')}
B=['hips','spine','chest','neck','head']+[b+s for s in 'LR' for b in('shld','uarm','farm','hand','fing','fing2','thumb','thigh','shin','foot','toe')]
PAR={'hips':None,'spine':'hips','chest':'spine','neck':'chest','head':'neck'}
for s in 'LR': PAR.update({'shld'+s:'chest','uarm'+s:'shld'+s,'farm'+s:'uarm'+s,'hand'+s:'farm'+s,'fing'+s:'hand'+s,'fing2'+s:'fing'+s,'thumb'+s:'hand'+s,'thigh'+s:'hips','shin'+s:'thigh'+s,'foot'+s:'shin'+s,'toe'+s:'foot'+s})
def names(lib):
    m={}
    if lib==1:
        m=dict(hips='DEF-hips',spine='DEF-spine.001',chest='DEF-spine.003',neck='DEF-neck',head='DEF-head')
        for s in 'LR': m.update({'shld'+s:'DEF-shoulder.'+s,'uarm'+s:'DEF-upper_arm.'+s,'farm'+s:'DEF-forearm.'+s,'hand'+s:'DEF-hand.'+s,'fing'+s:'DEF-f_middle.01.'+s,'fing2'+s:'DEF-f_middle.02.'+s,'thumb'+s:'DEF-thumb.02.'+s,'thigh'+s:'DEF-thigh.'+s,'shin'+s:'DEF-shin.'+s,'foot'+s:'DEF-foot.'+s,'toe'+s:'DEF-toe.'+s})
    else:
        m=dict(hips='pelvis',spine='spine_01',chest='spine_03',neck='neck_01',head='Head')
        for s in 'LR':
            q=s.lower(); m.update({'shld'+s:'clavicle_'+q,'uarm'+s:'upperarm_'+q,'farm'+s:'lowerarm_'+q,'hand'+s:'hand_'+q,'fing'+s:'middle_01_'+q,'fing2'+s:'middle_02_'+q,'thumb'+s:'thumb_02_'+q,'thigh'+s:'thigh_'+q,'shin'+s:'calf_'+q,'foot'+s:'foot_'+q,'toe'+s:'ball_'+q})
    return m
def mul(a,b):
    x1,y1,z1,w1=np.moveaxis(np.asarray(a),-1,0); x2,y2,z2,w2=np.moveaxis(np.asarray(b),-1,0)
    return np.stack([w1*x2+x1*w2+y1*z2-z1*y2,w1*y2-x1*z2+y1*w2+z1*x2,w1*z2+x1*y2-y1*x2+z1*w2,w1*w2-x1*x2-y1*y2-z1*z2],-1)
inv=lambda q: np.asarray(q)*np.array([-1,-1,-1,1.])
def rot(q,v): v=np.asarray(v,float); p=np.concatenate([np.broadcast_to(v,q.shape[:-1]+(3,)),np.zeros(q.shape[:-1]+(1,))],-1); return mul(mul(q,p),inv(q))[...,:3]
def between(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); q=np.append(np.cross(a,b),1+a@b); return q/np.linalg.norm(q)
class Glb:
    def __init__(s,p):
        b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; s.j=json.loads(b[20:20+n]); o=20+n; s.bin=b[o+8:]; s.N=s.j['nodes']; s.par={}
        for i,x in enumerate(s.N):
            for c in x.get('children',[]): s.par[c]=i
        s.by={x.get('name'):i for i,x in enumerate(s.N)}
    def acc(s,i):
        a=s.j['accessors'][i]; v=s.j['bufferViews'][a['bufferView']]; k={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); T={5126:'<f4',5122:'<i2',5120:'<i1'}[a['componentType']]
        d=np.frombuffer(s.bin,T,a['count']*k,o).reshape(-1,k).astype(float); return d/ {5126:1,5122:32767,5120:127}[a['componentType']]
    def pose(s,clip,fps):
        """world rotations and places of every node, at fps; clip None = as the file rests"""
        N=len(s.N); q0=np.array([x.get('rotation',[0,0,0,1]) for x in s.N],float); t0=np.array([x.get('translation',[0,0,0]) for x in s.N],float); sc=np.array([x.get('scale',[1,1,1]) for x in s.N],float)
        if clip is None: F=1; Q=q0[None].copy(); T=t0[None].copy(); L=0
        else:
            an=next(a for a in s.j['animations'] if a['name']==clip); L=max(s.acc(x['input']).max() for x in an['samplers']); F=max(2,int(round(L*fps))+1); ts=np.linspace(0,L,F); Q=np.tile(q0,(F,1,1)); T=np.tile(t0,(F,1,1))
            for c in an['channels']:
                sm=an['samplers'][c['sampler']]; k=s.acc(sm['input'])[:,0]; v=s.acc(sm['output']); n=c['target']['node']; p=c['target']['path']
                if p=='scale': continue
                if sm.get('interpolation')=='CUBICSPLINE': v=v.reshape(len(k),3,-1)[:,1]
                if p=='rotation':
                    v=v.copy()
                    for i in range(1,len(v)):
                        if v[i]@v[i-1]<0: v[i]*=-1
                r=np.stack([np.interp(ts,k,v[:,i]) for i in range(v.shape[1])],1)
                if p=='rotation': Q[:,n]=r/np.linalg.norm(r,axis=1,keepdims=True)
                else: T[:,n]=r
        GQ=np.zeros_like(Q); GT=np.zeros_like(T); GS=np.ones((N,)); done=set()
        def go(i):
            if i in done: return
            if i in s.par: p=s.par[i]; go(p); GS[i]=GS[p]*sc[i,0]; GQ[:,i]=mul(GQ[:,p],Q[:,i]); GT[:,i]=GT[:,p]+rot(GQ[:,p],T[:,i]*GS[p])
            else: GQ[:,i]=Q[:,i]; GT[:,i]=T[:,i]; GS[i]=sc[i,0]
            done.add(i)
        for i in range(N): go(i)
        return GQ,GT,L
an=math.radians(38); ARM={s:np.array([k*math.sin(an),-math.cos(an),0]) for s,k in(('L',1),('R',-1))}
G={1:Glb(sys.argv[1]),2:Glb(sys.argv[2])}; out={}; rest={}
for l,g in G.items(): q,t,_=g.pose(None,FPS); m=names(l); rest[l]=(q[0],t[0],{b:g.by[n] for b,n in m.items()})
for l in(1,2): q,t,m=rest[l]; print('library',l,'arm at rest',np.round(t[m['farmL']]-t[m['uarmL']],2),'hips',round(float(t[m['hips']][1]),3),'toe',np.round(t[m['toeL']]-t[m['footL']],2))
blob=b''
for name,(l,clip) in USE.items():
    q0,t0,m=rest[l]; Q,T,L=G[l].pose(clip,FPS); F=len(Q); W={}; leg=t0[m['hips']][1]
    for b,i in m.items():
        D=mul(Q[:,i],inv(q0[i])); A=np.array([0,0,0,1.])
        s=b[-1]
        if b[:-1] in('uarm','farm','hand','fing','fing2'):
            nx={'uarm':'farm','farm':'hand','hand':'fing','fing':'fing2','fing2':'fing2'}[b[:-1]]; a_=t0[m['farm'+s]]-t0[m['uarm'+s]] if nx==b[:-1] else t0[m[nx+s]]-t0[i]
            if b[:-1] in('fing','fing2'): a_=t0[m['fing2'+s]]-t0[m['fing'+s]]
            A=between(ARM[s],a_)
        elif b[:-1]=='thumb': A=between(ARM[s],t0[m['farm'+s]]-t0[m['uarm'+s]])
        W[b]=mul(D,np.broadcast_to(A,D.shape))
    loc=[]
    for b in B:
        q=W[b] if PAR[b] is None else mul(inv(W[PAR[b]]),W[b])
        for i in range(1,F):
            if q[i]@q[i-1]<0: q[i]*=-1
        loc.append(q)
    loc=np.stack(loc,1); hip=(T[:,m['hips']]-t0[m['hips']])/leg
    a=np.concatenate([np.clip(loc,-1,1).reshape(F,-1),np.clip(hip,-1.9,1.9)/2],1); d=(a*32767).round().astype('<i2').tobytes()
    v=0
    if name in('walk','walk_formal','jog','crouch_walk','carry'):   # how fast the ground goes by under the standing foot
        sp=[]
        for k in 'LR': f=T[:,m['foot'+k]]; low=f[:-1,1]<f[:,1].min()+.025; sp+=list(np.abs(np.diff(f[:,2]))[low]*(F-1)/L)
        v=float(np.median(sp)); print('   ground',round(v,2),'m/s')
    out[name]=dict(at=len(blob),n=F,len=round(L,3),loop=clip.endswith('Loop'),v=round(v/leg,4)); blob+=d
    print(f'{name:12s} {F:4d} frames {L:5.2f} s  hips y {hip[:,1].min():+.2f}..{hip[:,1].max():+.2f}  z {hip[:,2].min():+.2f}..{hip[:,2].max():+.2f}')
json.dump(dict(fps=FPS,bones=B,clips=out,data=base64.b64encode(blob).decode()),open(R+'/assets/motion/clips.json','w')); print(len(blob)//1024,'KB')
