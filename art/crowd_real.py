"""The rows in the school yard, from the realistic students: standing to attention, light enough to have thirty of them on a phone.
usage: blender -b -P art/crowd_real.py"""
import bpy,os,math
from mathutils import Euler,Matrix
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; out=[]
for n in('hazal','recep','kiz','oglan','burak'):
    bpy.ops.import_scene.gltf(filepath=R+f'/assets/models/real/{n}.glb'); new=list(bpy.context.selected_objects); rig=next(o for o in new if o.type=='ARMATURE')
    for b,(x,y,z) in dict(uarmL=(2,0,-36),uarmR=(2,0,36),farmL=(-8,0,0),farmR=(-8,0,0)).items():
        q=rig.pose.bones[b]; q.rotation_mode='QUATERNION'; g=Euler((math.radians(x),math.radians(y),math.radians(z)),'YXZ').to_matrix(); C=Matrix(((1,0,0),(0,0,-1),(0,1,0))); m=C@g@C.transposed(); rest=q.bone.matrix_local.to_3x3(); q.rotation_quaternion=(rest.transposed()@m@rest).to_quaternion()
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); parts=[]
    for o in new:
        if o.type!='MESH' or not o.data.materials or o.name.startswith('Ico'): continue
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); q=bpy.data.objects.new(n+'_p',me); q.matrix_world=o.matrix_world; S.collection.objects.link(q)
        bpy.ops.object.select_all(action='DESELECT'); q.select_set(True); bpy.context.view_layer.objects.active=q; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='MATERIAL'); bpy.ops.object.mode_set(mode='OBJECT'); parts+=list(bpy.context.selected_objects)
    for q in parts:
        k=q.data.materials[q.data.polygons[0].material_index].name.split('.')[0]; f=len(q.data.polygons)
        if k=='body': w=q.modifiers.new('w','WELD'); w.merge_threshold=1e-5
        d=q.modifiers.new('d','DECIMATE'); d.ratio={'body':min(1,4600/f),'hair':min(1,1300/f),'eyes':.3}.get(k,1.0)
    bpy.ops.object.select_all(action='DESELECT'); [p.select_set(True) for p in parts]; bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); o=bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); o.name='rcrowd_'+n; o.data.name=o.name; bpy.ops.object.material_slot_remove_unused(); out.append(o)
    for o_ in new: bpy.data.objects.remove(o_)
    for m in o.data.materials: m.name=m.name.split('.')[0]
    print('CROWD',n,len(o.data.polygons),[m.name for m in o.data.materials],[c.name for c in o.data.color_attributes],[u.name for u in o.data.uv_layers])
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in out]
bpy.ops.export_scene.gltf(filepath=R+'/assets/models/real/crowd.glb',export_format='GLB',use_selection=True,export_yup=True,export_materials='EXPORT',export_image_format='NONE',export_vertex_color='ACTIVE',export_animations=False,export_skins=False,export_normals=True)
