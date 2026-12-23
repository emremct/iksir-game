"""The rows in the school yard: the students once more, standing to attention, light enough to have thirty of them on a phone.
usage: blender -b -P art/crowd.py"""
import bpy,os,math
from mathutils import Euler,Matrix
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; out=[]
for n in('hazal','recep','kiz','oglan','burak'):
    bpy.ops.import_scene.gltf(filepath=R+(f'/art/extras/{n}.glb' if n in('kiz','oglan') else f'/assets/models/{n}.glb')); new=[o for o in bpy.context.selected_objects]; rig=next(o for o in new if o.type=='ARMATURE')
    # Godot turns about its own axes (x, y up, z front); in Blender that is x, z, -y
    for b,(x,y,z) in dict(uarmL=(2,0,-36),uarmR=(2,0,36),farmL=(-8,0,0),farmR=(-8,0,0)).items():
        q=rig.pose.bones[b]; q.rotation_mode='QUATERNION'; g=Euler((math.radians(x),math.radians(y),math.radians(z)),'YXZ').to_matrix(); C=Matrix(((1,0,0),(0,0,-1),(0,1,0))); m=C@g@C.transposed(); rest=q.bone.matrix_local.to_3x3(); q.rotation_quaternion=(rest.transposed()@m@rest).to_quaternion()
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); parts=[]
    for o in new:
        if o.type!='MESH': continue
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); q=bpy.data.objects.new(n+'_p',me); q.matrix_world=o.matrix_world; S.collection.objects.link(q); k=len(me.polygons)
        if o.data.materials[0].name.split('.')[0]=='lens': bpy.data.objects.remove(q); continue
        d=q.modifiers.new('d','DECIMATE'); d.ratio=min(1,2300/k) if k>5000 else .34; parts.append(q)
    bpy.ops.object.select_all(action='DESELECT'); [p.select_set(True) for p in parts]; bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); o=bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); o.name='crowd_'+n; o.data.name=o.name; out.append(o)
    for o_ in new: bpy.data.objects.remove(o_)
    for m in o.data.materials: m.name=m.name.split('.')[0]
    print('CROWD',n,sum(len(p.vertices)-2 for p in o.data.polygons),[m.name for m in o.data.materials],[c.name for c in o.data.color_attributes],[u.name for u in o.data.uv_layers])
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in out]
bpy.ops.export_scene.gltf(filepath=R+'/assets/models/crowd.glb',export_format='GLB',use_selection=True,export_yup=True,export_materials='EXPORT',export_image_format='NONE',export_vertex_color='ACTIVE',export_animations=False,export_skins=False,export_normals=True)
