"""Sculpts and rigs the cast. Blender units metres, facing -Y, feet at z=0.
usage: blender -b -P art/people.py -- <name,name|all> [preview dir]"""
import bpy,sys,os,math,numpy as np
from mathutils import Vector,Matrix
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/art'); from sdf import *
A=sys.argv[sys.argv.index('--')+1:]
C=lambda h: np.array([((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in(0,2,4)])
SKIN,CLOTH,HAIR,LEATHER,METAL=.1,.3,.5,.7,.9
CAST={
 'omer':dict(leg=1.0,tor=1.0,w=.96,skin='F3C6A2',hair='33211A',style='wavy',glasses=1,shirt='F2F0EA',tie='2E4F96',pants='565C6C',shoe='3A2A22',eye='5A3A22'),
 'onur':dict(leg=1.09,tor=1.06,w=1.0,skin='E8B084',hair='1E1512',style='crop',shirt='F2F0EA',tie='2E4F96',pants='454B5A',shoe='C2271F',sneaker=1,eye='3A2416'),
 'emre':dict(leg=1.03,tor=1.02,w=1.04,skin='DFA377',hair='241914',style='thick',shirt='F2F0EA',tie='2E4F96',pants='3A3F4E',shoe='2A2A30',cardigan='26325C',eye='4A2C18'),
 'cafer':dict(leg=1.10,tor=1.10,w=1.06,skin='E6AF88',hair='EDEBE6',brow='40362E',style='bald',glasses=1,rim='D8B45A',shirt='EAF2F6',tie='8C5A24',pants='4A4238',shoe='3A2418',jacket='8C7A64',tweed=1,vest='2A2622',eye='3A2A1C',belly=.012),
 'kantinci':dict(leg=1.02,tor=1.08,w=1.22,skin='E2A67C',hair='2A2320',style='cap',stache=1,shirt='A8C4DC',pants='3C4454',shoe='2A2624',apron='F4F2EC',eye='3A2A1C',belly=.06),
 'hazal':dict(seed='elif',leg=.97,tor=.96,w=.90,skin='F1C4A0',hair='5A3420',style='long',shirt='F2F0EA',tie='2E4F96',pants='454B5A',shoe='2A2A30',cardigan='26325C',eye='3E5A34'),
 'recep':dict(seed='mert',leg=.95,tor=.96,w=1.0,skin='E9B48C',hair='6A4526',style='crop',shirt='F2F0EA',tie='2E4F96',pants='565C6C',shoe='26406A',sneaker=1,eye='4A3220'),
 'guzin':dict(leg=1.02,tor=1.0,w=.95,skin='EFC2A0',hair='4A2A20',style='scarf',scarf='C7A2B8',glasses=1,shirt='F4EBDD',pants='3B2F3F',shoe='4A2028',jacket='7A3352',eye='4A3A22'),
 'sedat':dict(leg=1.12,tor=1.06,w=1.0,skin='D9A078',hair='2B2624',style='thick',stache=1,shirt='E8E2D0',tie='6A4A1E',pants='5A5040',shoe='3A2A1E',cardigan='3F5A46',eye='3A2A1C'),
 'kiz':dict(seed='zeynep',leg=.96,tor=.95,w=.90,skin='E2AE86',hair='17120F',style='long',shirt='F2F0EA',tie='2E4F96',pants='454B5A',shoe='8A8A92',eye='2E1E14'),
 'oglan':dict(seed='can',leg=1.06,tor=1.03,w=1.10,skin='F0C29C',hair='A8763C',style='wavy',shirt='F2F0EA',tie='2E4F96',pants='565C6C',shoe='2A2A30',cardigan='26325C',eye='3A5A6A'),
 'burak':dict(leg=1.0,tor=1.0,w=1.05,skin='C98F68',hair='15100E',style='crop',glasses=1,shirt='F2F0EA',tie='2E4F96',pants='454B5A',shoe='2F6A44',sneaker=1,eye='2A1A10'),
 # grown women who walk by on the avenue
 'w1':dict(leg=1.08,tor=1.0,w=.92,skin='EDBE98',hair='1C1410',style='long',waves=1,rings=1,shirt='0E5B49',gown=1,sash='D9B45C',beads='E6C46A',bag='D9B45C',pants='241C1C',shoe='C9A24C',eye='3A2416',lid='2F6B57'),
 'w2':dict(leg=1.03,tor=1.0,w=.95,skin='F3CBAA',hair='7E3A1C',style='curly',glasses=1,rim='D8B45A',rings=1,shirt='22336B',gown=1,glit=1,beads='F2EEE6',bag='C9CCD6',pants='1C1C28',shoe='22284A',jacket='EFE6D6',eye='3E5A34',lid='8A6A9A'),
 'w3':dict(leg=1.06,tor=1.02,w=.95,skin='E8B690',hair='2A1A14',style='scarf',scarf='E3CDB8',shirt='7C2B49',gown=1,sash='D9B45C',bag='D9B45C',pants='2A1A22',shoe='7C2B49',jacket='5E1F38',eye='3A2A1A',lid='A5705E'),
 'w4':dict(leg=1.07,tor=1.0,w=.92,skin='DDA67C',hair='15110F',style='bun',rings=1,shirt='B01C2E',gown=1,sash='1E1A1C',beads='F2EEE6',bag='1E1A1C',pants='1C1718',shoe='1E1A1C',eye='2A1C12',lid='6E4A3A'),
 'w5':dict(leg=1.05,tor=1.0,w=.92,skin='F4CDB0',hair='BE8C4C',style='bob',waves=1,rings=1,shirt='3F66B4',gown=1,glit=1,sash='C9CCD6',beads='E8ECF4',bag='C9CCD6',pants='26304A',shoe='C9CCD6',eye='3A5A78',lid='6F8FC0'),
 'w6':dict(leg=1.12,tor=1.02,w=.94,skin='E6B48E',hair='3A2016',style='pony',rings=1,shirt='F4EDE0',beads='E6C46A',pants='6E1A2E',shoe='2A1C1A',jacket='7C1E34',bag='2A1C1A',eye='3A2A1C',lid='8A5A4A'),
}
WOMEN=('w1','w2','w3','w4','w5','w6')
OLD=('cafer','kantinci','sedat'); GIRLS=('hazal','kiz','guzin')+WOMEN
SKIRT=['hips','shinL','shinR','thighL','thighR']
def st(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
class Part:
    def __init__(s): s.V=[];s.F=[];s.C=[];s.K=[];s.B=[];s.n=0
    def add(s,v,f,col,kind,bones,ao=None):
        v=np.asarray(v,float); col=np.broadcast_to(col,(len(v),3)); s.V.append(v); s.F+=[[i+s.n for i in q] for q in f]; s.C.append(np.concatenate([col,(np.ones(len(v)) if ao is None else ao)[:,None]],1)); s.K+=[kind]*len(v); s.B+=[bones]*len(v); s.n+=len(v)
def mesh_of(vol,tris):
    p,f=vol.mesh(); 
    if len(p)==0: return np.zeros((0,3)),[]
    me=bpy.data.meshes.new('t'); me.from_pydata(p.tolist(),[],f); o=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o; n=sum(len(q)-2 for q in f); md=o.modifiers.new('d','DECIMATE'); md.ratio=min(1,tris/n); bpy.ops.object.modifier_apply(modifier='d'); v=np.array([q.co[:] for q in o.data.vertices]); f=[list(q.vertices) for q in o.data.polygons]; bpy.data.objects.remove(o); return v,f
def build(name):
    c=CAST[name]; L=c['leg']; T_=c['tor']; w=c['w']; rng=np.random.default_rng(sum(map(ord,c.get('seed',name))))
    zh=.80*L; zk=.44*L; za=.085; zc=zh+.29*T_; zn=zh+.455*T_; HC=np.array([0,-.005,zn+.205]); sh=np.array([.150*w,.005,zh+.405*T_]); an=math.radians(38); dr=np.array([math.sin(an),0,-math.cos(an)]); el=sh+dr*.235*T_; wr=el+dr*.215*T_; ha=wr+dr*.09; hx=.082*w
    J={'hips':((0,0,zh),(0,0,zh+.10)),'spine':((0,0,zh+.10),(0,0,zh+.25*T_)),'chest':((0,0,zh+.25*T_),(0,0,zn)),'neck':((0,.005,zn),(0,0,zn+.075)),'head':((0,0,zn+.075),(0,0,zn+.34))}
    for s,n in((1,'L'),(-1,'R')):
        m=lambda p:(s*p[0],p[1],p[2]); J['uarm'+n]=(m(sh),m(el)); J['farm'+n]=(m(el),m(wr)); J['hand'+n]=(m(wr),m(wr+dr*.07)); J['fing'+n]=(m(wr+dr*.075),m(wr+dr*.15)); J['thigh'+n]=((s*hx,0,zh-.02),(s*hx,-.005,zk)); J['shin'+n]=((s*hx,-.005,zk),(s*hx,.015,za)); J['foot'+n]=((s*hx,.015,za),(s*hx,-.10,.03))
        J['lid'+n]=((s*.053,HC[1]-.082,HC[2]-.004),(s*.053,HC[1]-.112,HC[2]-.004)); J['brow'+n]=((s*.054,HC[1]-.115,HC[2]+.055),(s*.054,HC[1]-.145,HC[2]+.055))
    par={'hips':None,'spine':'hips','chest':'spine','neck':'chest','head':'neck'}
    for n in 'LR': par.update({'uarm'+n:'chest','farm'+n:'uarm'+n,'hand'+n:'farm'+n,'fing'+n:'hand'+n,'thigh'+n:'hips','shin'+n:'thigh'+n,'foot'+n:'shin'+n,'lid'+n:'head','brow'+n:'head'})
    P_=Part(); skin=C(c['skin']); hairc=C(c['hair'])
    # ================= body volumes (shared grid so shells can be cut from each other)
    lo=(-.62,-.26,-.01); hi=(.62,.26,zn+.09); h=.0075; g=lambda:Vol(lo,hi,h); v=g(); P=v.P; X,Y,Z=P; AX=np.abs(X); M=(AX,Y,Z); b=c.get('belly',0)
    fold=lambda k,a: a*(fbm(X*k+3,Y*k,Z*k*1.7+5,2)-.47)
    torso=ecap(P,(0,.0,zh-.035),(0,.0,zc+.02),.128*w,.142*w,.74); torso=smin(torso,ell(P,(0,.0,zc+.035),(.168*w,.108,.12)),.05); torso=smin(torso,cap(M,(.03,.005,zn-.045),sh+np.array([-.012,0,-.004]),.052,.056),.045)
    if b: torso=smin(torso,ell(P,(0,-.045,zh+.115),(.125*w,.085+b,.135)),.06)
    torso=np.maximum(torso,-(Z-(zh-.045))); arm=cap(M,sh,el,.057,.047); arm=smin(arm,cap(M,el,wr-dr*.012,.047,.038),.012)
    wr_t=np.clip(((AX-sh[0])*dr[0]+(Z-sh[2])*dr[2])/(.45*T_),0,1.2); arm=arm+.0045*np.sin(wr_t*46+3*Y/.05)*np.exp(-((wr_t-.52)/.12)**2)
    neckhole=cap(P,(0,-.004,zn-.02),(0,-.006,zn+.10),.050,.052); base=smin(torso,arm,.035)+fold(16,.012)*np.clip((zn-.06-Z)/.1,0,1)
    top=c.get('cardigan') or c.get('jacket'); vz=zh+.17 if c.get('cardigan') else zh+.13; vee=(AX-np.clip((Z-vz)*.27,0,.085)); front=(Y<0)
    shirt=-smin(-base,neckhole,.004); tb=['hips','spine','chest','uarmL','farmL','uarmR','farmR']
    allb=smin(base,cap(P,(0,.0,zn-.06),(0,-.0,zn+.2),.05),.01)
    legs=smin(cap(M,(hx,0,zh-.02),(hx,-.005,zk),.083*w**.5,.064),cap(M,(hx,-.005,zk),(hx,.015,za-.02),.064,.060),.02); pel=ell(P,(0,.0,zh-.0),(.142*w,.105,.10)); pants=smin(legs,pel,.04)
    if b: pants=smin(pants,ell(P,(0,-.03,zh+.04),(.12*w,.08+b*.8,.10)),.05)
    beltv=np.maximum(np.maximum(smin(pants,torso,.01)-.0065,-(Z-(zh-.014))),Z-(zh+.020))
    pants=np.maximum(pants+.004*np.sin(Z*70+X*30)*np.exp(-((Z-zk)/.07)**2)+.0045*np.sin(Z*95+1)*np.exp(-((Z-za-.03)/.05)**2)+fold(14,.008),np.maximum(-(Z-(za-.028)),Z-(zh+(.02 if not (c.get("cardigan") or c.get("jacket")) else -.032))))
    pants=np.maximum(pants,-(AX-.006*np.clip((zh-.09-Z)/.03,0,1)))
    whole=smin(allb,pants,.01)
    aov=g(); aov.d=np.broadcast_to(np.minimum(whole,cap(P,(0,0,zn+.10),(0,0,zn+.30),.10)),aov.shape).astype(np.float32)
    def emit(d,col,kind,bones,tris,extra=None,under=None,deep=.016):
        q=g(); q.d=np.broadcast_to(d,q.shape).astype(np.float32); p,f=mesh_of(q,tris)
        if under is not None and len(p):
            # what the jacket hides for good is left out: it could only poke through when an arm bends
            u=g(); u.d=np.broadcast_to(under,u.shape).astype(np.float32); hid=u.sample(p)<-deep; f=[q for q in f if not all(hid[k] for k in q)]; used=sorted({int(k) for q in f for k in q}); at={k:i for i,k in enumerate(used)}; p=p[used]; f=[[at[int(k)] for k in q] for q in f]
        if not len(p): return
        n=np.stack([q.sample(p+np.eye(3)[a]*h)-q.sample(p-np.eye(3)[a]*h) for a in range(3)],1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); ao=np.ones(len(p))
        for e in(.02,.05,.10): ao*=np.clip(aov.sample(p+n*e)/e*.6+.45,.25,1)**.6
        col=np.tile(col,(len(p),1)); 
        if extra: col=extra(p,col)
        P_.add(p,f,col,kind,bones,ao)
    sh_c=C(c['shirt'])
    def shirtcol(p,col):
        k=(np.abs(p[:,0])<.0045)&(p[:,1]<0)&(p[:,2]>zh-.03); return col
    glit=(lambda p,col: col*(1+.7*(np.random.default_rng(4).random(len(p))**6))[:,None]) if c.get('glit') else None
    if not top: emit(shirt,sh_c,CLOTH,tb,2600,glit or shirtcol)
    if c.get('gown'):
        emit(np.maximum(cap(M,(hx,-.005,zk),(hx,.015,za-.02),.046,.036),Z-zk),C(c['pants']),CLOTH,['hips','thighL','shinL','thighR','shinR'],500)
        t=np.clip((zh+.06-Z)/(zh-.02),0,1); rx=.134*w+.074*t**1.15; ry=.104*w+.066*t**1.1; A_=np.arctan2(X/rx,Y/ry); e=(np.sqrt((X/rx)**2+(Y/ry)**2)-1)*np.minimum(rx,ry)+.0075*t*np.sin(A_*11+Z*3); sk=np.maximum(np.maximum(e,Z-zh-.055),.060-Z); sk=smin(sk,np.maximum(torso,Z-zh-.06),.02)
        emit(sk,sh_c,CLOTH,SKIRT,1700,glit)
    else: emit(pants,C(c['pants']),CLOTH,['hips','thighL','shinL','thighR','shinR'],2000)
    band=lambda d,a,b2: np.maximum(np.maximum(d,-(Z-a)),Z-b2)
    emit(beltv,C('2A2020'),LEATHER,['hips'],360) if not top and not c.get('gown') else None
    if not top and not c.get('gown'): P_.add([(a*.021,-.105*max(w,1)-.02-b*.9+(.012 if k else 0),zh+.003+q*.016) for k in(0,1) for a,q in((-1,-1),(1,-1),(1,1),(-1,1))],[[0,1,2,3],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]],C('C8B070'),METAL,['hips'])
    if top:
        tc=C(top); sh2=base-.0105; cut=np.where(Y<.02,vee,1.) ; cut=np.maximum(cut,-(Z-vz)) if c.get('cardigan') else np.maximum(cut,-(Z-vz)); jac=np.maximum(sh2,-(np.where(front,-cut,-1.)*-1)) if 0 else -smin(-sh2,np.where(Y<.02,np.maximum(vee,-(Z-vz)),1.).astype(np.float32),.002); jac=-smin(-jac,neckhole-.006,.004)
        hem=zh-(.05 if c.get('cardigan') else .10); jac=smin(jac,np.maximum(ecap(P,(0,0,zh-.12),(0,0,zh+.05),.140*w+b*.4,.139*w+b*.5,.80),-(Z-hem)),.02) if c.get('jacket') else jac; jac=np.maximum(jac,-(Z-hem)); slit=np.maximum(AX-.0018,Y); jac=-smin(-jac,np.maximum(slit,Z-vz-.02),.002)
        def tcol(p,col):
            col=col.copy(); a=np.abs(p[:,0]); z=p[:,2]; e=np.abs(a-np.clip((z-vz)*.27,0,.085)); rib=(p[:,1]<0)&(e<.014)&(z>vz-.01); rib|=(p[:,1]<0)&(a<.014)&(z<=vz); rib|=z<hem+.03; t=((a-sh[0])*dr[0]+(z-sh[2])*dr[2])/(.45*T_); rib|=t>.90; col[rib]*=(.62 if c.get('cardigan') else .8)
            if c.get('tweed'): col*=(.72+.56*np.random.default_rng(4).random(len(p)))[:,None]
            return col
        emit(jac,tc,CLOTH,tb,2800,tcol)
        emit(shirt+.013*np.clip((-.001-jac)/.008,0,1),sh_c,CLOTH,tb,1500,shirtcol,under=jac) # pulled in under the jacket, so nothing pokes through
        if c.get('vest'):
            # a V-neck pullover between the shirt and the jacket
            zv=vz+.125; vee2=np.where(Y<.02,AX-np.clip((Z-zv)*.40,0,.085),1.); vest=np.maximum(np.maximum(base-.0060,-vee2),np.maximum(-neckhole,-(Z-zh+.03))); emit(vest+.010*np.clip((-.001-jac)/.008,0,1),C(c['vest']),CLOTH,tb,1300,under=jac,deep=.006)
        for i in range(3 if c.get('cardigan') else 2): zb=vz-.03-i*.055; by=-(np.sqrt(max(0,1))*0) ; 
    if c.get('apron'):
        ap=np.maximum(np.minimum(base,pants)-.012,np.maximum(np.maximum(AX-.115-.02*np.clip((zh+.1-Z)/.1,0,1),Y+.01),np.maximum(-(Z-(zk+.03)),Z-(zc+.045)))); emit(ap,C(c['apron']),CLOTH,['hips','spine','chest','thighL','thighR'],900)
    # collar + tie, cut from shells round the shirt
    cz=zn+.030-.16*np.clip(-Y,0,.08); colr=np.maximum(cap(P,(0,-.006,zn-.06),(0,-.006,zn+.05),.071,.0585),-cap(P,(0,-.004,zn-.07),(0,-.006,zn+.06),.0535,.0515)); colr=np.maximum(colr,np.maximum(Z-cz,-(Z-(zn-.012-.42*np.clip(-Y-.01,0,.07)+.45*np.clip(AX-.02,0,.05))))); colr=np.maximum(colr,np.where(Y<0,(-(AX-.0035-.42*np.clip(zn+.012-Z,0,.1))),-1.)); emit(colr,sh_c*.97,CLOTH,['chest'],700) if not c.get('gown') else None
    if c.get('sash') and not top: zs=zh+.115; emit(np.maximum(np.maximum(base-.007,np.abs(Z-zs)-.014),AX-.17),C(c['sash']),METAL if c['sash']!='1E1A1C' else CLOTH,['hips','spine','chest'],420)
    if c.get('beads') and c['style']!='scarf':
        bv=g(); bv.d=np.broadcast_to(smin(base,cap(P,(0,0,zn-.05),(0,-.004,zn+.06),.052,.048),.02),bv.shape).astype(np.float32); ring=[]
        for a in np.linspace(0,2*np.pi,61):
            fr_=max(0,math.cos(a)); o=np.array([.070*math.sin(a),-(.062+.022*fr_)*math.cos(a),zn+.06])
            for _ in range(80): o[2]-=max(-.01,min(.01,(float(bv.sample(o[None])[0])-.004)*.7))
            ring.append(o)
        for k in range(0,60,2):
            u=np.linspace(0,2*np.pi,7)[:-1]; pr=ring[k]; q_=[pr+np.array([0,0,.0066])]+[pr+.0066*np.array([math.cos(t)*math.sin(h_),math.sin(t)*math.sin(h_),math.cos(h_)]) for h_ in(1.05,2.1) for t in u]+[pr-np.array([0,0,.0066])]; P_.add(q_,[[0,1+i,1+(i+1)%6] for i in range(6)]+[[1+i,7+i,7+(i+1)%6,1+(i+1)%6] for i in range(6)]+[[13,7+(i+1)%6,7+i] for i in range(6)],C(c['beads']),METAL,['chest'])
    if c.get('bag'):
        o=wr+dr*.150; bg=Vol(o-[.09,.12,.09],o+[.09,.12,.09],.005); a_=(bg.X-o[0])*dr[0]+(bg.Z-o[2])*dr[2]; n_=(bg.X-o[0])*math.cos(an)+(bg.Z-o[2])*math.sin(an); y_=bg.Y-o[1]; bx=np.maximum(np.maximum(np.abs(a_)-.038,np.abs(y_)-.082),np.abs(n_)-.012)-.008; bg.d=np.broadcast_to(bx,bg.shape).astype(np.float32); p,f=mesh_of(bg,260); P_.add(p,f,C(c['bag']),LEATHER if c['bag'] in('1E1A1C','2A1C1A') else METAL,['handL'])
    if c.get('scarf'):
        low=zn-.075-np.where(Y<0,.115,.075)*np.clip(1-AX/.13,0,1); dp=smin(base-.021,cap(P,(0,.006,zn-.05),(0,.004,zn+.085),.092,.086),.045)+.0035*np.sin(np.arctan2(X,zn+.06-Z)*17); dp=np.maximum(np.maximum(dp,low-Z),AX-.112*w)
        emit(dp,C(c['scarf']),CLOTH,['chest'],1100,lambda p,col: np.where((p[:,2]<zn-.075-np.where(p[:,1]<0,.115,.075)*np.clip(1-np.abs(p[:,0])/.13,0,1)+.012)[:,None],col*.72,col))
    if c.get('tie'):
        zk_=zn+.012; t=np.clip((zk_-Z)/.30,0,1); wd=np.where(Z>zk_-.034,.0175-.16*np.clip(zk_-Z,0,.05),.0105+.023*t); tip=np.clip((Z-(zk_-.345*T_))/.03,0,1); tb2=smin(base,cap(P,(0,-.012,zn-.05),(0,-.012,zn+.04),.056,.052),.02); shell=(np.maximum(tb2-.0125-.007*(Z>zk_-.034),-(tb2-.002)) if not top else np.maximum(tb2-.0095-.007*(Z>zk_-.034),-(tb2-.002))); tie=np.maximum(np.maximum(shell,AX-wd*tip),np.maximum(Y,np.maximum(Z-zk_-.004,-(Z-(zk_-.345*T_))))) ; tie=np.maximum(tie,vee2) if c.get('vest') else tie; t1=C(c['tie']); t2=np.clip(t1*2.3+.05,0,1)
        emit(tie,t1,CLOTH,['spine','chest'],420,lambda p,col: np.where((np.floor((p[:,2]+p[:,0]*.9)/.022)%3==0)[:,None],t2,t1))
    # cuffs of the shirt, hands
    for s,n in((1,'L'),(-1,'R')):
        hv=Vol((min(s*(wr[0]-.05),s*(wr[0]+.17)),-.075,wr[2]-.20),(max(s*(wr[0]-.05),s*(wr[0]+.17)),.075,wr[2]+.05),.0042); q=(s*hv.X,hv.Y,hv.Z); U=dr; N=np.array([math.cos(an),0,math.sin(an)]); at=lambda a,y,o: wr+U*a+np.array([0,y,0])+N*o
        hv.add(cap(q,at(-.03,0,0),at(.02,0,0),.024,.026)); hv.add(ell(((q[0]-wr[0])*U[0]+(q[2]-wr[2])*U[2],q[1],(q[0]-wr[0])*N[0]+(q[2]-wr[2])*N[2]),(.052,-.001,0),(.044,.040,.021)),.018)
        for i,(y,l) in enumerate(((-.029,.052),(-.010,.060),(.010,.057),(.029,.045))): hv.add(poly(q,np.array([at(.078,y,0),at(.078+l*.55,y*1.02,-.004),at(.078+l,y*1.0,-.014)]),[.0118,.0112,.0098],.002),.005)
        hv.add(poly(q,np.array([at(.022,-.028,-.004),at(.052,-.050,-.012),at(.080,-.056,-.018)]),[.0145,.0125,.0105],.004),.010)
        p,f=mesh_of(hv,900); al=(np.abs(p[:,0])-wr[0])*U[0]+(p[:,2]-wr[2])*U[2]; sk=np.tile(skin,(len(p),1)); sk=sk*(1-.10*st(.08,.13,al))[:,None]; sk[:,0]*=1+.06*st(.06,.13,al); P_.add(p,f,sk,SKIN,['farm'+n,'hand'+n,'fing'+n])
        cf= Vol(hv.lo-.01,hv.lo+np.array(hv.shape)*hv.h+.01,.0045); q=(s*cf.X,cf.Y,cf.Z); cf.d=np.broadcast_to(np.maximum(cap(q,wr-U*.040,wr+U*.004,.0405,.0405),-cap(q,wr-U*.06,wr+U*.03,.0335,.0335)),cf.shape).astype(np.float32); al=(q[0]-wr[0])*U[0]+(q[2]-wr[2])*U[2]; cf.d=np.maximum(cf.d,np.maximum(al-.004,-(al+.036))).astype(np.float32); p,f=mesh_of(cf,260); P_.add(p,f,sh_c*.98,CLOTH,['farm'+n],np.full(len(p),.95))
    # ================= shoes
    for s,n in((1,'L'),(-1,'R')):
        sv=Vol((s*hx-.075,-.19,-.005),(s*hx+.075,.105,.175),.0045); X2,Y2,Z2=sv.X-s*hx,sv.Y,sv.Z; q=(X2,Y2,Z2); sn=c.get('sneaker')
        foot=smin(ell(q,(s*.004,-.095,.030),(.046,.070,.040)),ell(q,(0,.015,.045),(.040,.062,.052)),.035); foot=smin(foot,cap(q,(0,.022,.055),(0,.022,.125 if sn else .10),.045,.047),.025); foot=smin(foot,cap(q,(0,-.07,.045),(0,-.005,.075),.030,.034),.03); foot=np.maximum(foot,-(Z2-.018)); topz=.140 if sn else .098; foot=np.maximum(foot,Z2-topz); inner=cap(q,(0,.022,.075),(0,.022,.20),.036,.041); up=-smin(-foot,inner,.003); sole=smin(ell((X2,Y2,Z2*0),(s*.004,-.092,0),(.050,.077,1)),ell((X2,Y2,Z2*0),(0,.018,0),(.044,.068,1)),.03); sole=np.maximum(sole,np.maximum(Z2-(.028 if sn else .022),-(Z2-.001))); sole=np.maximum(sole,np.abs(X2)-.05)
        tris=1500 if sn else 800; sc=C(c['shoe']); bn=['foot'+n]
        sv.d=np.broadcast_to(up,sv.shape).astype(np.float32); p,f=mesh_of(sv,tris); col=np.tile(sc,(len(p),1)); ins=np.asarray(inner.shape) is None; rr=np.hypot(p[:,0]-s*hx,p[:,1]-.022); inn=(rr<.043)&(p[:,2]>.06)&(np.abs(sv.sample(p))<1)&(np.array([float(np.hypot(a-s*hx,b_-.022)) for a,b_ in p[:,:2]])<.0415); col[inn]*=.25
        if sn: cap_=(p[:,1]<-.118)&(p[:,2]<.062); col[cap_]=C('F1EDE2'); ton=(np.abs(p[:,0]-s*hx)<.013)&(p[:,1]<-.02)&(p[:,1]>-.105)&(p[:,2]>.055); col[ton]=C('E9E2D2')
        P_.add(p,f,col,CLOTH if sn else LEATHER,bn,np.clip(.55+p[:,2]*5,0,1)); sv.d=np.broadcast_to(sole,sv.shape).astype(np.float32); p,f=mesh_of(sv,420); col=np.tile(C('F1EDE2') if sn else C('1A1614'),(len(p),1)); 
        if sn: col[(p[:,2]>.0115)&(p[:,2]<.0165)]=C('B02A22') if name=='onur' else C('26406A')
        P_.add(p,f,col,LEATHER,bn,np.clip(.6+p[:,2]*12,0,1))
        sv.d=np.full(sv.shape,1.,np.float32)
        for i in range(5 if sn else 3):
            y=-.088+i*.019; z0=.0625+i*.0135+(.012 if i==4 else 0) if sn else .066+i*.010
            for k in((1,-1) if sn else(1,)): sv.d=np.minimum(sv.d,poly(q,np.array([(-.021*k,y,z0-.004),(0,y+.005,z0+.0085),(.021*k,y+.011,z0-.001)]),[.0036,.0036,.0036],.001)).astype(np.float32)
        if sn:
            for k in(1,-1): sv.d=np.minimum(sv.d,poly(q,np.array([(0,-.004,.128),(k*.020,-.022,.135),(k*.026,-.034,.118),(k*.008,-.022,.120)]),[.0032]*4,.001)).astype(np.float32); sv.d=np.minimum(sv.d,poly(q,np.array([(0,-.006,.126),(k*.014,-.040,.104),(k*.020,-.052,.088)]),[.0030]*3,.001)).astype(np.float32)
        p,f=mesh_of(sv,520 if sn else 160); P_.add(p,f,C('F4F0E6') if sn else sc*1.4,CLOTH,bn)
        if sn: # ankle disc
            a=np.linspace(0,2*np.pi,17)[:-1]; 
            for side in(1,-1): cx=s*hx+side*.0475; ring=[(cx+side*.0035*(k==0),.024+rr*math.cos(t)*1.,.098+rr*math.sin(t)) for k,rr in enumerate((.0,.019)) for t in(a if k else [0])]; fs=[[0,1+i,1+(i+1)%16] if side>0 else [0,1+(i+1)%16,1+i] for i in range(16)]; P_.add(ring,fs,C('F1EDE2'),LEATHER,bn)
    # socks / ankles are hidden by the trousers
    # ================= head
    hh=.0042; H=Vol(HC+[-.185,-.19,-.24],HC+[.185,.21,.22],hh); q=(H.X-HC[0],H.Y-HC[1],H.Z-HC[2]); ax=np.abs(q[0]); mq=(ax,q[1],q[2]); EY=np.array([.053,-.082,-.004]); er=.0345; fw=1.04 if name in OLD else 1.0
    skull=ell(q,(0,.012,.030),(.118*fw,.130,.125)); jaw=ell(q,(0,-.030,-.058),(.092*fw,.088,.080+.006*(name in('cafer','onur','sedat')))); hd=smin(skull,jaw,.055); hd=smin(hd,ell(mq,(.052,-.072,-.040),(.040,.036,.034)),.030)      # cheeks
    hd=smin(hd,ell(q,(0,-.098,-.112),(.030,.022,.020)),.030); hd=smin(hd,cap(mq,(.016,-.112,.046),(.082,-.092,.042),.012,.010),.022)                  # chin, brow ridge
    hd=-smin(-hd,ell(mq,(EY[0],EY[1]-.030,EY[2]+.002),(.036,.024,.027)),.016)                                                   # eye sockets
    nz=1.25 if name in OLD+('onur',) else 1.0; hd=smin(hd,poly(q,np.array([(0,-.112,.020),(0,-.128*1.0,-.012),(0,-.136-.006*(nz-1)*4,-.030)]),[.009,.0125*nz**.5,.0165*nz],.008),.012); hd=smin(hd,ell(mq,(.0135*nz,-.124,-.034),(.0095,.012,.0085)),.007)
    ear=ell((ax-.119*fw-.25*(q[1]-.02),q[1]-.022,q[2]+.012),(0,0,0),(.0125,.029,.040)); ear=-smin(-ear,ell((ax-.130*fw-.25*(q[1]-.02),q[1]-.018,q[2]+.010),(0,0,0),(.010,.018,.027)),.006); hd=smin(hd,ear,.010)
    hd=smin(hd,cap(q,(0,.018,-.06),(0,.012,zn-HC[2]-.05),.048*fw,.054*fw),.022); ey3=(ax-EY[0],q[1]-EY[1],q[2]-EY[2]); hd=-smin(-hd,sph(ey3,(0,0,0),er+.0012),.0025)
    H.d=np.broadcast_to(hd,H.shape).astype(np.float32); p,f=mesh_of(H,4600); l=p-HC; a=np.abs(l[:,0]); fr=st(-.04,-.09,l[:,1]); col=np.tile(skin,(len(p),1)); G=lambda cx,cz,sx,sz: np.exp(-((a-cx)/sx)**2-((l[:,2]-cz)/sz)**2)*fr
    red=np.array([.86,.36,.28]); k=((.46 if name in WOMEN else .34)*G(.066,-.042,.030,.022)+.30*G(0,-.030,.020,.016)+.30*(a>.112)*np.exp(-((l[:,2]+.01)/.05)**2))[:,None]; col=col*(1-k)+red*k; k=(.35*G(.053,.012,.036,.030)*(name in OLD)+.10*G(.053,.0,.034,.028))[:,None]; col=col*(1-k)+skin*np.array([.55,.42,.42])*k
    if name in OLD+('onur',): k=((.30 if name!='onur' else .10)*np.exp(-((l[:,2]+.085)/.032)**2)*(l[:,1]<.03)*(a<.10))[:,None]; col=col*(1-k)+np.array([.20,.17,.16])*k     # shaved beard
    n=np.stack([H.sample(p+np.eye(3)[i]*hh)-H.sample(p-np.eye(3)[i]*hh) for i in range(3)],1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); ao=np.ones(len(p))
    for e in(.008,.02,.04): ao*=np.clip(H.sample(p+n*e)/e*.6+.45,.3,1)**.55
    ao*=np.clip(.45+(l[:,2]+.20)*5.5,.45,1); P_.add(p,f,col,SKIN,['neck','head'],ao); headd=H.d.copy()
    # hair
    HV=Vol(HC+[-.20,-.21,-.22],HC+[.20,.24,.235],.0052); q=(HV.X-HC[0],HV.Y-HC[1],HV.Z-HC[2]); ax=np.abs(q[0]); X3,Y3,Z3=q; style=c['style']; cr=lambda e:ell(q,(0,.014,.032),(.120*fw+e,.132+e,.127+e)); hs=None; d=None
    line=np.where(Y3<-.02,.070-.35*np.clip(ax-.055,0,1),.0)
    cut=np.maximum(-(Z3-np.interp(Y3,[-.15,-.085,-.045,-.015,.02,.06,.12],[.082,.074,.040,-.022,-.012,-.075,-.095])),-1)
    ear_c=ell((ax-.125,Y3-.020,Z3+.012),(0,0,0),(.03,.031,.042))
    def locks(pts,rs,k=.006):
        nonlocal d
        for i in range(len(pts)): d=smin(d,poly(q,np.array(pts[i]),rs[i],.004),k)
    if style in('crop','wavy','thick','cap'):
        th={'crop':.010,'wavy':.020,'thick':.022,'cap':.008}[style]; d=-smin(-cr(th),-cut,.008); d=-smin(-d,ear_c,.006)
    if style=='crop':
        d=d-.0035*(np.sin(X3*160+Z3*40)*np.sin(Y3*150)); pts=[];rs=[]
        for i in range(26): x=-.080+.16*i/25; pts.append([(x*.95,-.088+abs(x)*.35,.108-abs(x)*.25),(x*1.02,-.120+abs(x)*.42,.112-abs(x)*.32),(x*1.05+.004,-.128+abs(x)*.42,.128-abs(x)*.33+rng.uniform(-.005,.007))]); rs.append([.014,.011,.004])
        for i in range(70): t=rng.uniform(-1.2,1.2); u=rng.uniform(-.7,1.7); dv=np.array([math.sin(t)*math.cos(u*.8),-math.cos(u)*math.cos(t)*.9+.1,math.cos(t)*abs(math.sin(u))+.45]); dv/=np.linalg.norm(dv); p0=np.array([0,.014,.032])+dv*np.array([.126,.138,.134]); pts.append([p0,p0+dv*.010+np.array([0,-.012,.004])]); rs.append([.012,.003])
        locks(pts,rs,.007)
    if style=='wavy':
        pts=[];rs=[]
        for i in range(150):
            z=rng.uniform(-.25,1); t=rng.uniform(0,6.283); rr=math.sqrt(max(0,1-z*z)); dv=np.array([rr*math.cos(t),rr*math.sin(t),z]); p0=np.array([0,.014,.032])+dv*np.array([.135,.147,.144])
            if p0[1]<-.03 and p0[2]<.078: continue
            if p0[2]<-.05 or(p0[1]<.05 and p0[2]<-.0): continue
            s1=np.cross(dv,rng.normal(size=3)); s1/=np.linalg.norm(s1); s2=np.cross(dv,s1); r0=rng.uniform(.013,.021); k=[p0+dv*.004*math.sin(j*1.1)+s1*r0*math.cos(j*1.25)*1.0+s2*r0*math.sin(j*1.25) for j in range(4)]; pts.append(k); rs.append([.0105,.0115,.0095,.005])
        for i in range(9): x=-.072+.018*i; pts.append([(x,-.098+abs(x)*.3,.110),(x+rng.uniform(-.012,.012),-.128+abs(x)*.35,.100-abs(x)*.2),(x+rng.uniform(-.018,.018),-.126+abs(x)*.35,.080-abs(x)*.22)]); rs.append([.016,.0135,.005])
        locks(pts,rs,.004)
    if style=='thick':
        pts=[];rs=[]
        for i in range(13): u=i/12; x0=.055-.05*u; pts.append([(x0,-.060-.0*u,.150-.01*u),(x0-.045-.030*u,-.128+.02*u,.128-.012*u),(x0-.080-.045*u,-.128+.055*u,.090-.028*u),(x0-.092-.045*u,-.112+.075*u,.066-.040*u)]); rs.append([.016,.0165,.0125,.004])
        for i in range(8): u=i/7; pts.append([(.050+.01*u,-.055+.03*u,.150-.01*u),(.088+.012*u,-.088+.05*u,.112-.012*u),(.108+.008*u,-.062+.06*u,.060-.035*u)]); rs.append([.016,.015,.005])
        for i in range(40): t=rng.uniform(-1.4,1.4); y=rng.uniform(-.02,.13); p0=np.array([.13*math.sin(t),y,.032+.140*math.cos(t)*math.sqrt(max(.05,1-((y-.014)/.16)**2))]); pts.append([p0,p0+np.array([-.02+.01*math.sin(t),.022,-.006]),p0+np.array([.0,.05,-.028])]); rs.append([.014,.014,.005])
        locks(pts,rs,.005)
    if style=='bald':
        d=-smin(-cr(.012),-cut,.006); d=-smin(-d,ear_c,.006); d=np.maximum(d,Z3-.078-.20*np.clip(Y3-.05,0,1)); d=d-.002*np.sin(Z3*300+Y3*60); pts=[];rs=[]
        for i in range(7): y=-.03+i*.022; pts.append([(.118,y+.02,.070),(.07,y+.0,.140),(-.02,y+.004,.160-.1*abs(y-.02)),(-.09,y+.012,.125)]); rs.append([.0045,.0042,.0038,.002])
        locks(pts,rs,.002)
    if style in('bun','pony'):
        # combed back, with a bun or a tail
        d=-smin(-cr(.012),-cut,.008); d=-smin(-d,ear_c,.006); d=d-.0016*np.sin(np.arctan2(X3,Z3+.02)*46)
        if style=='bun': d=smin(d,ell(q,(0,.060,.185),(.058,.054,.046))+.002*np.sin(np.arctan2(Y3-.06,X3)*9+Z3*90),.010)
        else:
            d=smin(d,cap(q,(.03,.120,.040),(.075,.125,.0),.034),.012); locks([[(.085,.115,-.010),(.128+o_,.075,-.070),(.128+o_*1.2,.000,-.135),(.104+o_,-.066,-.190)] for o_ in(-.020,-.004,.012)]+[[(.070,.120,-.02),(.112,.090,-.085),(.120,.020,-.150),(.098,-.045,-.205)]],[[.024,.027,.024,.006]]*4,.010)
        # parted at the side, with a strand in front of each ear
        locks([[(.030+.02*k,-.075+.02*k,.128-.006*k),(-.030-.01*k,-.112+.022*k,.112-.010*k),(-.088-.006*k,-.080+.026*k,.070-.012*k),(-.120,-.030+.018*k,.018-.01*k)] for k in range(4)]+[[(.030+.01*k,-.078+.03*k,.128),(.078+.006*k,-.096+.03*k,.092-.01*k),(.112,-.052+.02*k,.040),(.122,-.026+.012*k,.0)] for k in range(3)]+[[(s*.110,-.050,.040),(s*.124,-.046,-.010),(s*.120,-.050,-.062),(s*.108,-.058,-.098)] for s in(1,-1)],[[.015,.017,.015,.008]]*4+[[.014,.016,.014,.008]]*3+[[.011,.011,.009,.003]]*2,.007)
    if style=='curly':
        d=-smin(-cr(.022),-np.maximum(-(Z3-np.interp(Y3,[-.15,-.085,-.045,-.012,.02],[.086,.078,.040,-.06,-.12])),-1),.010); pts=[];rs=[]
        for i in range(230):
            z=rng.uniform(-1,1); t=rng.uniform(0,6.283); rr=math.sqrt(max(0,1-z*z)); p0=np.array([0,.022,.0])+np.array([rr*math.cos(t),rr*math.sin(t),z])*np.array([.156,.146,.176])
            if p0[1]<-.03 and p0[2]<.092 and abs(p0[0])<.112: continue
            if p0[1]<-.075 and p0[2]<.05: continue
            a_=rng.uniform(0,6.283); o=np.array([math.cos(a_),math.sin(a_),.4])*.014; pts.append([p0-o,p0*1.03,p0+o]); rs.append([.017,.021,.016])
        locks(pts,rs,.006)
    if style=='scarf':
        # a headscarf: over the ears, under the chin and into the cloth on the shoulders
        d=smin(cr(.021),ell(q,(0,-.030,-.100),(.100,.094,.078)),.035); d=smin(d,ell((ax,Y3,Z3),(.112,.024,-.014),(.030,.046,.056)),.020); d=smin(d,cap(q,(0,.012,-.07),(0,.008,-.24),.078,.092),.045)
        d=d+.0030*np.sin(np.arctan2(X3,-(Y3-.03))*13+Z3*38)*np.clip((-.045-Z3)/.05,0,1)+.0022*np.sin(Z3*70+Y3*55)*np.clip((Y3+.02)/.06,0,1)
        scop=lambda x,z:(np.sqrt((x/.088)**2+((z+.023)/.108)**2)-1)*.088; d=-smin(-d,np.maximum(scop(X3,Z3),Y3+.005),.005)
    if style in('long','bob'):
        sh_=1. if style=='long' else .50; cut2=np.maximum(-(Z3-np.interp(Y3,[-.15,-.085,-.045,-.012,.02],[.086,.078,.040,-.10*sh_,-.20*sh_])),-1); d=-smin(-cr(.018),-cut2,.010); pts=[];rs=[]
        for s in(-1,1):
            for i in range(9): u=i/8; pts.append([(s*.012,-.070+.02*u,.152),(s*(.075+.01*u),-.108+.075*u,.112-.02*u),(s*(.118+.010*u),-.075+.095*u,.030),(s*(.126+.006*u),-.040+.095*u,-.070*sh_),(s*(.110+.002*u),-.030+.10*u,(-.165-.02*u)*sh_)]); rs.append([.015,.017,.017,.017,.006])
        for i in range(13): x=-.10+.2*i/12; pts.append([(x*.9,.10,.110),(x*1.1,.150-abs(x)*.3,.0),(x*1.15,.140-abs(x)*.25,-.10*sh_),(x*1.0,.115-abs(x)*.2,(-.185-.02*math.cos(i))*sh_)]); rs.append([.022,.022,.020,.006])
        if c.get('waves'):
            for s in(-1,1):
                for i in range(7): u=i/6; z1=-.235*sh_-.02*(i%2); pts.append([(s*(.124+.012*math.sin(k*1.9+i*.8)+.010*min(k,3)/3),-.052+.150*u+.012*math.cos(k*1.9+i),.03+(z1-.03)*k/7) for k in range(8)]); rs.append([.014,.018,.020,.021,.021,.020,.017,.006])
            for i in range(6): x=-.02+.018*i; pts.append([(.045-.012*i,-.070,.148),(.02-.028*i,-.116+.006*i,.134-.006*i),(-.050-.014*i,-.112+.014*i,.092-.010*i),(-.112-.004*i,-.070+.016*i,.036-.012*i)]); rs.append([.014,.017,.016,.008])
        locks(pts,rs,.006)
    HV.d=np.broadcast_to(d,HV.shape).astype(np.float32); p,f=mesh_of(HV,3600 if style in('wavy','long','thick','bob','scarf','curly','bun','pony') else 2200); l=p-HC; n=np.stack([HV.sample(p+np.eye(3)[i]*.006)-HV.sample(p-np.eye(3)[i]*.006) for i in range(3)],1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); ao=np.ones(len(p))
    for e in(.010,.022): ao*=np.clip(HV.sample(p+n*e)/e*.75+.35,.25,1)
    hv=hairc*((1.05 if style=='bald' else .8)+.5*fbm(l[:,0]*60,l[:,1]*60,l[:,2]*22,2))[:,None]; 
    if style=='scarf': sc_=C(c['scarf']); hv=sc_*(.92+.16*fbm(l[:,0]*20,l[:,1]*20,l[:,2]*20,2))[:,None]; hv[(np.abs(scop(l[:,0],l[:,2]))<.013)&(l[:,1]<0)]*=.72
    P_.add(p,f,hv,CLOTH if style=='scarf' else HAIR,['neck','head'] if style=='scarf' else ['head'],ao)
    if style=='cap':
        cv=Vol(HC+[-.19,-.25,.02],HC+[.19,.21,.235],.0055); q=(cv.X-HC[0],cv.Y-HC[1],cv.Z-HC[2]); d=np.maximum(ell(q,(0,.014,.050),(.142,.152,.135)),-(q[2]-.068)); d=-smin(-d,ell(q,(0,.014,.045),(.130,.140,.125)),.003); d=np.minimum(d,np.maximum(ell((q[0],q[1],q[2]-.074+.12*np.clip(-q[1]-.12,0,1)),(0,-.085,0),(.105,.125,.007)),q[1]+.03)); cv.d=np.broadcast_to(d,cv.shape).astype(np.float32); p,f=mesh_of(cv,900); P_.add(p,f,C('F4F2EC'),CLOTH,['head'])
    if name in WOMEN:
        for s,n in((1,'L'),(-1,'R')):     # lashes at the outer corners
            lv_=Vol(HC+[min(s*.070,s*.118),-.13,-.02],HC+[max(s*.070,s*.118),-.06,.045],.0026); q=(s*(lv_.X-HC[0]),lv_.Y-HC[1],lv_.Z-HC[2]); d=None
            for a_,e_ in(((.0745,-.1085,.0165),(.0930,-.1075,.0300)),((.0815,-.1010,.0100),(.1010,-.0975,.0200))): k_=poly(q,np.array([a_,e_]),[.0030,.0010],.001); d=k_ if d is None else np.minimum(d,k_)
            lv_.d=np.broadcast_to(d,lv_.shape).astype(np.float32); p,f=mesh_of(lv_,120); P_.add(p,f,C('17110F'),HAIR,['head'])
    if c.get('rings'):
        for s in(1,-1): ev_=Vol(HC+[s*.128-.02,-.02,-.108],HC+[s*.128+.02,.04,-.035],.003); ev_.d=np.broadcast_to(sph((ev_.X-HC[0],ev_.Y-HC[1],ev_.Z-HC[2]),(s*.128,.014,-.060),.0095) if name not in WOMEN else np.minimum(sph((ev_.X-HC[0],ev_.Y-HC[1],ev_.Z-HC[2]),(s*.129,.012,-.052),.0075),ell((ev_.X-HC[0],ev_.Y-HC[1],ev_.Z-HC[2]),(s*.130,.010,-.080),(.0075,.0075,.018))),ev_.shape).astype(np.float32); p,f=mesh_of(ev_,120); P_.add(p,f,C('E2B84E'),METAL,['head'])
    if c.get('stache'):
        mv=Vol(HC+[-.07,-.17,-.09],HC+[.07,-.08,-.02],.0036); q=(np.abs(mv.X-HC[0]),mv.Y-HC[1],mv.Z-HC[2]); mv.d=np.broadcast_to(poly(q,np.array([(0,-.128,-.051),(.018,-.126,-.054),(.036,-.115,-.062),(.047,-.104,-.072)]),[.0105,.0125,.0095,.003],.004)-.0012*np.sin(q[0]*700),mv.shape).astype(np.float32); p,f=mesh_of(mv,420); P_.add(p,f,hairc,HAIR,['head'])
    # brows
    for s,n in((1,'L'),(-1,'R')):
        bv=Vol(HC+[min(s*.012,s*.105),-.16,.02],HC+[max(s*.012,s*.105),-.05,.09],.0036); q=(s*(bv.X-HC[0]),bv.Y-HC[1],bv.Z-HC[2]); tk=1.25 if name in OLD+('emre',) else(.75 if name in GIRLS else 1); zz=.0 if not c.get('glasses') else .010; bv.d=np.broadcast_to(poly(q,np.array([(.022,-.1235,.048+zz),(.045,-.1215,.056+zz),(.068,-.112,.056+zz),(.088,-.098,.046+zz)]),np.array([.0068,.0080,.0062,.0025])*tk,.003),bv.shape).astype(np.float32); p,f=mesh_of(bv,240); P_.add(p,f,C(c.get('brow',c['hair']))*.9,HAIR,['brow'+n])
    # upper lids: shell caps that rotate over the eye
    for s,n in((1,'L'),(-1,'R')):
        o=HC+np.array([s*EY[0],EY[1],EY[2]]); rl=er+.0016; nu,nv=18,9; v_=[];f=[]
        for i in range(nv+1):
            th=math.radians((30 if name!='kantinci' else 24)+i*95/nv)          # from the front edge backwards over the top
            for k in range(nu+1): ph=math.radians(-88+176*k/nu); y=-math.cos(ph)*rl; x=math.sin(ph)*rl; v_.append(o+np.array([x,y*math.cos(th),-y*math.sin(th)]))
        for i in range(nv): f+=[[i*(nu+1)+k,(i+1)*(nu+1)+k,(i+1)*(nu+1)+k+1,i*(nu+1)+k+1][::-1] for k in range(nu)]
        edge=np.repeat(np.arange(nv+1),nu+1); lc=np.where((edge==0)[:,None],hairc*.6+.0,(C(c['lid'])*.55+skin*.45 if c.get('lid') else skin*np.array([.88,.78,.76]))); P_.add(v_,f,lc,SKIN,['lid'+n])
    if c.get('glasses'):
        gv=Vol(HC+[-.16,-.17,-.06],HC+[.16,.06,.07],.0040 if not c.get('rim') else .0030); q=(np.abs(gv.X-HC[0]),gv.Y-HC[1],gv.Z-HC[2]); d=None; cy=lambda x:-.141+.75*np.maximum(x-.02,0)**1.55; a=np.linspace(0,2*np.pi,25); rim=[(.0565+.0425*np.sign(np.cos(t))*abs(np.cos(t))**.62,0,-.004+.0325*np.sign(np.sin(t))*abs(np.sin(t))**.62) for t in a]; rim=[(x,cy(x),z) for x,_,z in rim]; th=.68 if c.get('rim') else 1.; d=poly(q,np.array(rim),.0042*th); d=np.minimum(d,cap(q,(0,-.142,.008),(.016,-.140,.004),.0042*th)); d=np.minimum(d,poly(q,np.array([(.099,cy(.099),.006),(.121,-.075,.008),(.131,.012,.006)]),np.array([.0045,.0038,.0036])*th)); gv.d=np.broadcast_to(d,gv.shape).astype(np.float32); p,f=mesh_of(gv,1100); P_.add(p,f,C(c.get('rim','1C1C22')),METAL,['head'])
    # ================= assemble: body mesh, eyes, mouth
    HK=1.20 if name not in OLD+WOMEN else 1.14; pv=np.array([0,.004,HC[2]-.150])
    grow=lambda p,k=None: pv+(np.asarray(p,float)-pv)*(1+(HK-1)*(st(-.03,.05,np.asarray(p,float)[:,2]-pv[2])[:,None] if k is None else k))
    for i,b in enumerate([q[0] for q in [P_.B[sum(len(x) for x in P_.V[:j])] and [P_.B[sum(len(x) for x in P_.V[:j])]] for j in range(len(P_.V))]]):
        if b[-1]=='head': P_.V[i]=grow(P_.V[i])
        elif b[0][:3] in('lid','bro'): P_.V[i]=grow(P_.V[i],1.)
    for b in list(J):
        if b[:3] in('lid','bro'): J[b]=tuple(map(tuple,grow(np.array(J[b]),1.)))
    V=np.concatenate(P_.V); col=np.concatenate(P_.C); K=np.array(P_.K); bones=list(J); seg={b:(np.array(J[b][0]),np.array(J[b][1])) for b in bones}
    def dist(p,b): a,e=seg[b]; ba=e-a; t=np.clip(((p-a)@ba)/(ba@ba),0,1); return np.linalg.norm(p-a-t[:,None]*ba,axis=1)
    W=np.zeros((len(V),len(bones))); keys=[tuple(b) for b in P_.B]; 
    for ks in set(keys):
        ix=np.array([i for i,k in enumerate(keys) if k==ks]); p=V[ix]
        if len(ks)==1: W[ix,bones.index(ks[0])]=1; continue
        D=np.stack([dist(p,b) for b in ks],1)
        if 'uarmL' in ks:      # torso: spine chain by height, arms by distance past the shoulder
            z=p[:,2]; a1=st(zh+.04,zh+.17*T_,z); a2=st(zh+.17*T_,zh+.33*T_,z); w_={'hips':1-a1,'spine':a1*(1-a2),'chest':a1*a2}
            for s,n in((1,'L'),(-1,'R')): t=((s*p[:,0]-sh[0])*dr[0]+(z-sh[2])*dr[2]); lat=st(-.045,.050,t)*(s*p[:,0]>.06); fo=st(.235*T_-.035,.235*T_+.035,t); 
            for s,n in((1,'L'),(-1,'R')):
                t=((s*p[:,0]-sh[0])*dr[0]+(z-sh[2])*dr[2]); perp=np.abs((s*p[:,0]-sh[0])*math.cos(an)+(z-sh[2])*math.sin(an)); lat=st(-.040,.055,t)*(s*p[:,0]>sh[0]*.45)*np.where((s*p[:,0]<sh[0]+.02)&(perp>.075),0,1)*st(.10,.065,perp); fo=st(.235*T_-.035,.235*T_+.035,t)
                for b in('hips','spine','chest'): w_[b]=w_[b]*(1-lat)
                w_['uarm'+n]=lat*(1-fo); w_['farm'+n]=lat*fo
            for b in ks: W[ix,bones.index(b)]=w_[b]
        elif list(ks)==SKIRT:
            z=p[:,2]; up_=st(zh-.16,zh+.03,z); l_=st(-.13,.13,p[:,0]); k_=.8*st(zk+.12,zk-.16,z); W[ix,bones.index('hips')]=up_
            for n,q in(('L',l_),('R',1-l_)): W[ix,bones.index('thigh'+n)]=q*(1-up_)*(1-k_); W[ix,bones.index('shin'+n)]=q*(1-up_)*k_
        elif 'thighL' in ks and 'shinL' in ks:
            z=p[:,2]; up_=st(zh-.13,zh-.01,z)
            for s,n in((1,'L'),(-1,'R')): on=(s*p[:,0]>=0); k_=st(zk+.05,zk-.05,z); W[ix,bones.index('thigh'+n)]=on*(1-up_)*(1-k_); W[ix,bones.index('shin'+n)]=on*(1-up_)*k_
            W[ix,bones.index('hips')]=up_
        elif 'neck' in ks: k_=st(HC[2]-.17,HC[2]-.10,p[:,2]); W[ix,bones.index('head')]=k_; W[ix,bones.index('neck')]=1-k_
        elif 'handL' in ks or 'handR' in ks:
            n=ks[1][-1]; t=((np.abs(p[:,0])-wr[0])*dr[0]+(p[:,2]-wr[2])*dr[2]); k1=st(-.015,.02,t); k2=st(.065,.090,t)*(p[:,1]>-.044); W[ix,bones.index('farm'+n)]=1-k1; W[ix,bones.index('hand'+n)]=k1*(1-k2); W[ix,bones.index('fing'+n)]=k1*k2
        else: E=np.exp(-(D-D.min(1,keepdims=True))/.02); W[ix[:,None],[bones.index(b) for b in ks]]=E/E.sum(1,keepdims=True)
    W/=np.maximum(W.sum(1,keepdims=True),1e-6)
    def mk(nm,V,F,W,col=None,uv=None,flat=False):
        me=bpy.data.meshes.new(nm); me.from_pydata(np.asarray(V).tolist(),[],F); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); 
        if col is not None: a=me.color_attributes.new('Color','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.sqrt(np.clip(col,0,1)).astype(np.float32).ravel()); me.color_attributes.active_color=a
        l=me.uv_layers.new(name='UVMap'); li=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',li); l.data.foreach_set('uv',np.asarray(uv,np.float32)[li].ravel()); o=bpy.data.objects.new(nm,me); bpy.context.scene.collection.objects.link(o); me.materials.append(bpy.data.materials.new(nm))
        for i,b in enumerate(bones):
            ix=np.nonzero(W[:,i]>.004)[0]
            if len(ix): g_=o.vertex_groups.new(name=b); [g_.add([int(j)],float(W[j,i]),'REPLACE') for j in ix]
        return o
    objs=[mk('body',V,P_.F,W,col,np.stack([K,V[:,2]/2],1))]
    ev=[];ef=[];eu=[]
    for s in(1,-1):
        o=HC+np.array([s*EY[0],EY[1],EY[2]]); b0=len(ev); nu,nv=20,12
        for i in range(nv+1):
            for k in range(nu): th=math.radians(100)*i/nv; ph=2*np.pi*k/nu; dv=np.array([math.sin(th)*math.cos(ph),-math.cos(th),math.sin(th)*math.sin(ph)]); ev.append(o+dv*er); eu.append((.5+.5*dv[0],.5+.5*dv[2]))
        ef+=[[b0+i*nu+k,b0+i*nu+(k+1)%nu,b0+(i+1)*nu+(k+1)%nu,b0+(i+1)*nu+k][::-1] for i in range(nv) for k in range(nu)]
    hw=np.zeros((len(ev),len(bones))); hw[:,bones.index('head')]=1; ev=grow(np.array(ev),1.); objs.append(mk('eyes',ev,ef,hw,uv=eu))
    mv=[];mu=[]; nx,nz_=22,14; HS=Vol(HC+[-.185,-.19,-.24],HC+[.185,.21,.22],hh); HS.d=headd
    for j in range(nz_+1):
        for i in range(nx+1):
            u,v2=i/nx,j/nz_; x=(u-.5)*.118; z=-.079+(v2-.5)*.066; y=-.19
            for _ in range(60): dd=HS.sample(np.array([[x,HC[1]+y,HC[2]+z]]))[0]; y+=min(max(dd*.8,0),.02)
            mv.append(HC+np.array([x,y-.0016,z])); mu.append((u,v2))
    mf=[[j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i] for j in range(nz_) for i in range(nx)]; hw=np.zeros((len(mv),len(bones))); hw[:,bones.index('head')]=1; mv=grow(np.array(mv),1.); objs.append(mk('mouth',mv,mf,hw,uv=mu))
    if c.get('glasses'):
        lv=[];lf=[];lu=[]
        for s in(1,-1):
            b0=len(lv); a=np.linspace(0,2*np.pi,25)[:-1]; lv.append(HC+[s*.0565,cy(.0565)-.004,-.004]); lu.append((.5,.5))
            for t in a: x=.0565+.0415*np.sign(np.cos(t))*abs(np.cos(t))**.62; z=-.004+.0315*np.sign(np.sin(t))*abs(np.sin(t))**.62; lv.append(HC+[s*x,cy(x),z]); lu.append((.5+.5*np.cos(t),.5+.5*np.sin(t)))
            lf+=[[b0,b0+1+i,b0+1+(i+1)%24][::s] for i in range(24)]
        hw=np.zeros((len(lv),len(bones))); hw[:,bones.index('head')]=1; lv=grow(np.array(lv),1.); objs.append(mk('lens',lv,lf,hw,uv=lu))
    ar=bpy.data.armatures.new('rig'); ao_=bpy.data.objects.new(name,ar); bpy.context.scene.collection.objects.link(ao_); bpy.context.view_layer.objects.active=ao_; bpy.ops.object.mode_set(mode='EDIT')
    for b in bones: e=ar.edit_bones.new(b); e.head=J[b][0]; e.tail=Vector(J[b][0])+Vector((0,0,.06)); e.roll=0      # every bone points up: rest rotations are identity
    for b in bones:
        if par[b]: ar.edit_bones[b].parent=ar.edit_bones[par[b]]
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in objs: o.parent=ao_; m=o.modifiers.new('rig','ARMATURE'); m.object=ao_
    print('CAST',name,'tris',sum(len(q)-2 for o in objs for q in [p.vertices for p in o.data.polygons]),'height',round(float(V[:,2].max()),3),flush=True); return ao_,objs
def preview(path,name,objs):
    S=bpy.context.scene; HZ=max(v.co.z for v in objs[0].data.vertices)-.22
    for o in objs:
        m=o.data.materials[0]; m.use_nodes=True; nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=.55
        if o.name.startswith('body'): v=nt.nodes.new('ShaderNodeVertexColor'); v.layer_name='Color'; g=nt.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value=2; nt.links.new(v.outputs[0],g.inputs[0]); nt.links.new(g.outputs[0],b.inputs['Base Color'])
        elif o.name.startswith('eyes'):
            u=nt.nodes.new('ShaderNodeUVMap'); vm=nt.nodes.new('ShaderNodeVectorMath'); vm.operation='DISTANCE'; vm.inputs[1].default_value=(.5,.5,0); nt.links.new(u.outputs[0],vm.inputs[0]); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; e=r.color_ramp.elements; e[0].color=(.01,.01,.01,1); e[1].position=.13; e[1].color=(.09,.04,.02,1); q=e.new(.25); q.color=(.9,.9,.88,1); nt.links.new(vm.outputs['Value'],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.08
        elif o.name.startswith('lens'): o.hide_render=True
        else: o.hide_render=True
    S.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [i.identifier for i in S.render.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7; l=bpy.data.lights.new('s','SUN'); l.energy=3.2; l.angle=.2; lo=bpy.data.objects.new('s',l); lo.rotation_euler=(.9,0,-.6); S.collection.objects.link(lo)
    for i,(loc,tg,ln) in enumerate((((.9,-4.2,1.25),(0,0,.86),62),((.3,-1.6,HZ+.08),(0,0,HZ),62))):
        ca=bpy.data.cameras.new('c'); ca.lens=ln; co=bpy.data.objects.new('c',ca); S.collection.objects.link(co); co.location=loc; co.rotation_euler=(Vector(tg)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.camera=co; S.render.resolution_x,S.render.resolution_y=420,560; S.view_settings.view_transform='Standard'; S.render.filepath=f'{path}/{name}_{i}.png'; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    for nm in(list(CAST) if A[0]=='all' else A[0].split(',')):
        bpy.ops.wm.read_factory_settings(use_empty=True); rig,objs=build(nm); bpy.ops.export_scene.gltf(filepath=R+(f'/art/extras/{nm}.glb' if nm in('kiz','oglan') else f'/assets/models/{nm}.glb'),export_format='GLB',export_yup=True,export_materials='EXPORT',export_image_format='NONE',export_vertex_color='ACTIVE',export_skins=True,export_animations=False,export_normals=True,export_all_influences=False)
        if len(A)>1: preview(A[1],nm,objs)
