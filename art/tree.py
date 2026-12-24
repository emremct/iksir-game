"""A light tree for the school yard from a scanned one (tree_small_02, Poly Haven, CC0): the crown becomes flat pictures of its own leaves.
usage: blender -b -P art/tree.py -- <folder with tree.gltf and alpha.png> [preview]"""
import bpy,sys,os,math,subprocess,numpy as np
from mathutils import Matrix,Vector
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=sys.argv[sys.argv.index('--')+1]; F4=np.float32; T=R+'/assets/textures/real/'
bpy.ops.wm.read_homefile(use_empty=True); sc=bpy.context.scene; bpy.ops.import_scene.gltf(filepath=D+'/tree.gltf'); obs=[o for o in sc.objects if o.type=='MESH']
P=[];I=[];U=[];M=[];off=0; names=[]
for o in obs:
    me=o.data; me.calc_loop_triangles(); n=len(me.vertices); p=np.empty(n*3,F4); me.vertices.foreach_get('co',p); W=np.array(o.matrix_world); p=p.reshape(-1,3)@W[:3,:3].T+W[:3,3]; t=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',t); l=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('loops',l); uv=np.empty(len(me.loops)*2,F4); me.uv_layers[0].data.foreach_get('uv',uv); m=np.empty(len(me.loop_triangles),int); me.loop_triangles.foreach_get('material_index',m); nm=[s.material.name for s in o.material_slots]; print(o.name,n,len(m),nm)
    P.append(p); I.append(t.reshape(-1,3)+off); U.append(uv.reshape(-1,2)[l].reshape(-1,3,2)); M+= [nm[i] for i in m]; off+=n
P=np.concatenate(P);I=np.concatenate(I);U=np.concatenate(U);M=np.array(M); leaf=np.char.find(M.astype(str),'lea')>=0; twig=np.char.find(M.astype(str),'branch')>=0; print('leaf',leaf.sum(),'twig',twig.sum(),'trunk',(~leaf&~twig).sum(),P.min(0),P.max(0))
for o in obs: bpy.data.objects.remove(o)
# groups of leaves
c=P[I].mean(1); lc=c[leaf]; rng=np.random.default_rng(5); K=72; q=lc[rng.choice(len(lc),9000)]; ce=q[rng.choice(9000,K,replace=False)]
for _ in range(25):
    a=((q[:,None]-ce[None])**2).sum(2).argmin(1); ce=np.array([q[a==k].mean(0) if (a==k).any() else ce[k] for k in range(K)])
soft=np.nonzero(leaf|twig)[0]; own=np.concatenate([((x[:,None]-ce[None])**2).sum(2).argmin(1) for x in np.array_split(c[soft],60)])
def mat(n,tex,alpha=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree; N.nodes.clear(); out=N.nodes.new('ShaderNodeOutputMaterial'); e=N.nodes.new('ShaderNodeEmission'); t=N.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(tex); g=N.nodes.new('ShaderNodeNewGeometry'); s=N.nodes.new('ShaderNodeSeparateXYZ'); N.links.new(g.outputs['Normal'],s.inputs[0]); mm=N.nodes.new('ShaderNodeMapRange'); mm.inputs[1].default_value=-1; mm.inputs[3].default_value=.72; mm.inputs[4].default_value=1.12; N.links.new(s.outputs[2],mm.inputs[0]); N.links.new(mm.outputs[0],e.inputs[1]); N.links.new(t.outputs[0],e.inputs[0])
    if alpha: al=N.nodes.new('ShaderNodeTexImage'); al.image=bpy.data.images.load(alpha); al.image.colorspace_settings.name='Non-Color'; tr=N.nodes.new('ShaderNodeBsdfTransparent'); mx=N.nodes.new('ShaderNodeMixShader'); th=N.nodes.new('ShaderNodeMath'); th.operation='GREATER_THAN'; th.inputs[1].default_value=.4; N.links.new(al.outputs[0],th.inputs[0]); N.links.new(th.outputs[0],mx.inputs[0]); N.links.new(tr.outputs[0],mx.inputs[1]); N.links.new(e.outputs[0],mx.inputs[2]); N.links.new(mx.outputs[0],out.inputs[0])
    else: N.links.new(e.outputs[0],out.inputs[0])
    return m
X=D+'/textures/tree_small_02_'; ml=mat('l',X+'leaves_diff_1k.jpg',D+'/alpha.png'); mb=mat('b',X+'branch_diff_1k.jpg')
def obj(n,tri,mats,mi):
    us,iv=np.unique(tri,return_inverse=True); return us,iv.reshape(-1,3)
sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'; sc.render.resolution_x=sc.render.resolution_y=340; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
try: sc.eevee.taa_render_samples=8
except Exception as e: print(e)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); cam.data.type='ORTHO'; sc.collection.objects.link(cam); sc.camera=cam; mid=lc.mean(0); C=170; NC=12; at=np.zeros((NC*C,NC*C,4),F4); quads=[]; cell=0; os.makedirs(D+'/r',exist_ok=True)
for k in range(K):
    f=soft[own==k]
    if len(f)<50: continue
    us,tr=obj('k',I[f],0,0); me=bpy.data.meshes.new('k'); me.from_pydata(P[us].tolist(),[],tr.tolist()); me.uv_layers.new().data.foreach_set('uv',U[f].astype(F4).ravel()); me.materials.append(ml); me.materials.append(mb); me.polygons.foreach_set('material_index',twig[f].astype(int)); o=bpy.data.objects.new('k',me); sc.collection.objects.link(o); w=np.percentile(np.abs(P[us]-ce[k]),97,axis=0).max()*1.12
    d0=ce[k]-mid; a0=math.atan2(d0[1],d0[0])
    for j in range(2):
        a=a0+j*math.pi/2+rng.normal(0,.25); el=.35+.25*j; d=np.array([math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)]); r=np.array([-math.sin(a),math.cos(a),0]); u=np.cross(d,r); M4=Matrix(((r[0],u[0],d[0],ce[k][0]+d[0]*6),(r[1],u[1],d[1],ce[k][1]+d[1]*6),(r[2],u[2],d[2],ce[k][2]+d[2]*6),(0,0,0,1))); cam.matrix_world=M4; cam.data.ortho_scale=2*w; sc.render.filepath=D+'/r/x.png'; bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(D+'/r/x.png'); px=np.empty(340*340*4,F4); im.pixels.foreach_get(px); bpy.data.images.remove(im); px=px.reshape(340,340,4)[::-1]; al=px[...,3:]; pre=(px[...,:3]*al).reshape(C,2,C,2,3).mean((1,3)); al=al.reshape(C,2,C,2,1).mean((1,3)); x,y=cell%NC,cell//NC; at[y*C:(y+1)*C,x*C:(x+1)*C]=np.concatenate([pre/np.maximum(al,1e-3),al],2); quads.append((ce[k],r*w,u*w,x,y)); cell+=1
    bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
g=at[at[...,3]>.6][:,:3].mean(0); print('green',g); at[...,:3]=np.where(at[...,3:]>.02,at[...,:3],g); H=NC*C; b=(np.clip(at,0,1)*255+.5).astype(np.uint8); subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{H}x{H}','-i','-',T+'crown.png'],input=b.tobytes(),check=True)
# the new crown
V=[];F=[];UV=[];CO=[]; zr=(lc[:,2].min(),lc[:,2].max()); ex=np.percentile(np.linalg.norm(lc-mid,axis=1),97)
for o_,r,u,x,y in quads:
    b0=len(V)
    for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1)):
        p=o_+r*sx+u*sy; V.append(p); UV.append(((x+.5+sx*.49)/NC,1-(y+.5-sy*.49)/NC)); t=np.clip((p[2]-zr[0])/(zr[1]-zr[0]),0,1); dd=np.clip(np.linalg.norm(p-mid)/ex,0,1); CO.append((np.sqrt(.30+.7*dd**1.5),np.sqrt(.25+.75*t),0,1))
    F.append((b0,b0+1,b0+2,b0+3))
n0=len(V); h=math.radians(104); rot=np.array([[math.cos(h),-math.sin(h),0],[math.sin(h),math.cos(h),0],[0,0,1]]); V+=[mid*[.6,.6,1]+rot@((p-mid)*.93) for p in V]; UV+=UV; CO+=CO; F+=[tuple(i+n0 for i in f) for f in F] # twice as thick
def make(n,V,F,UV,CO,mn):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(map(float,v)) for v in V],[],F); l=me.uv_layers.new(name='UVMap'); li=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',li); l.data.foreach_set('uv',np.asarray(UV,F4)[li].ravel()); at_=me.color_attributes.new('Color','FLOAT_COLOR','POINT'); at_.data.foreach_set('color',np.asarray(CO,F4).ravel()); me.color_attributes.active_color=at_; me.materials.append(bpy.data.materials.new(mn)); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return o
crown=make('crown',V,F,UV,CO,'leaf')
wood=~leaf&~twig; us,tr=obj('w',I[wood],0,0); me=bpy.data.meshes.new('w'); me.from_pydata(P[us].tolist(),[],tr.tolist()); me.uv_layers.new(name='UVMap').data.foreach_set('uv',U[wood].astype(F4).ravel()); o=bpy.data.objects.new('w',me); sc.collection.objects.link(o); bm=o.modifiers.new('w','WELD'); m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,2600/wood.sum()); me2=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); print('wood',len(me2.polygons)); bpy.data.objects.remove(o); me2.materials.clear(); me2.materials.append(bpy.data.materials.new('bark')); me2.polygons.foreach_set('material_index',[0]*len(me2.polygons)); me2.polygons.foreach_set('use_smooth',[True]*len(me2.polygons)); a=me2.color_attributes.new('Color','FLOAT_COLOR','POINT'); z=np.array([v.co.z for v in me2.vertices]); s=np.sqrt(np.clip(1.0-.55*np.clip((z-1.6)/2,0,1),0,1)); a.data.foreach_set('color',np.stack([s,s,s,s*0+1],1).astype(F4).ravel()); me2.color_attributes.active_color=a; trunk=bpy.data.objects.new('trunk',me2); sc.collection.objects.link(trunk)
bpy.ops.object.select_all(action='DESELECT'); trunk.select_set(True); crown.select_set(True); bpy.context.view_layer.objects.active=trunk; bpy.ops.object.join(); trunk.name='tree'
bpy.ops.export_scene.gltf(filepath=R+'/assets/models/real/tree.glb',use_selection=True,export_format='GLB',export_yup=True,export_materials='EXPORT',export_image_format='NONE',export_vertex_color='ACTIVE',export_normals=True)
im=bpy.data.images.load(X+'diff_1k.jpg'); im.scale(512,512); im.filepath_raw=T+'bark.jpg'; im.file_format='JPEG'; im.save(); print('TREE done',cell)
