"""Open the actual in-browser block export in Blender and organise the residential sample."""
from pathlib import Path
import bpy, math, json, shutil
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
filename='Chengdu_E-1088_N-160_512m.glb'
model=root/'Models'/filename
shutil.copyfile(root/'checks'/filename,model)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(model),merge_vertices=False)
s=bpy.context.scene
s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
s['source']='See SOURCES.md. Heights include remote sensing estimates. Windows are illustrative.'
s['grid_origin']='Local coordinates. Add (-1088, -160, 0.01) m in Blender to align with Chengdu_Centre.'
groups={}
for key,name in zip(['main','res','other','ground','camera'],['01  长城园 · 1 至 12 幢','02  周边住宅 · 含推测用途','03  其他建筑与分部','04  道路与地表','05  镜头与光照']):
 c=bpy.data.collections.new(name);s.collection.children.link(c);groups[key]=c
meshes=[ob for ob in s.objects if ob.type=='MESH']
for ob in meshes:
 key='main' if '长城园' in ob.name else 'ground' if not ob.get('source_id') else 'res' if ob.get('class') in {'apartments','residential','house','dormitory','cbResidential','terrace','detached','bungalow','semidetached_house'} else 'other'
 groups[key].objects.link(ob)
 for c in list(ob.users_collection):
  if c!=groups[key]:c.objects.unlink(ob)
 ob.select_set(False)
 if ob.get('source_id'):
  assert abs(ob.location.x-(ob['east_m']+1088))<.01 and abs(ob.location.y-(ob['north_m']+160))<.01
  assert abs(ob.location.z-(ob['base_m']-500.01))<.01
  assert abs(max(v.co.z for v in ob.data.vertices)-ob['height_m'])<.02
 if ob.get('source_id')=='w462704901':target=ob
assert len(groups['main'].objects)==12 and len(meshes)==144
assert round(target['height_m'],1)==67.1 and target['floors_tag']==22
assert abs(groups['ground'].objects[0].dimensions.x-512)<.01 and abs(groups['ground'].objects[0].dimensions.y-512)<.01
for im in bpy.data.images:
 if not im.packed_file:im.pack()
world=bpy.data.worlds.new('Chengdu');s.world=world;world.use_nodes=True
bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.69,.79,.91,1.);bg.inputs[1].default_value=.7
sun=bpy.data.lights.new('Sun','SUN');sun.energy=2.65;sun.angle=math.radians(3)
o=bpy.data.objects.new('西南日光',sun);groups['camera'].objects.link(o)
o.location=(-300,-250,380);o.rotation_euler=Vector((.9,.42,-1.1)).to_track_quat('-Z','Y').to_euler()
for i,(label,aim,d,b,pitch,lens) in enumerate([('长城园',(-60,0,24),590,40,41,49),('10 幢',(-15.5,3.26,32),181,46,16,42),('街区全景',(0,0,0),1220,0,89.99,42)]):
 cam=bpy.data.cameras.new(label);cam.lens=lens;cam.clip_end=4000;cam.clip_start=.05
 obj=bpy.data.objects.new(label,cam);groups['camera'].objects.link(obj)
 a,b=map(math.radians,[b,pitch]);point=Vector(aim)
 obj.location=point+Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)))*d
 obj.rotation_euler=(point-obj.location).to_track_quat('-Z','Y').to_euler()
 mark=s.timeline_markers.new(label,frame=1+24*i);mark.camera=obj
 if i==0:s.camera=obj
s.frame_end=72;s.frame_set(1)
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.view_settings.view_transform='Standard'
bpy.context.view_layer.objects.active=target;target.select_set(True)
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type!='VIEW_3D':continue
  v=area.spaces.active;v.clip_start=.05;v.clip_end=6500;v.overlay.show_overlays=False
  v.region_3d.view_distance=590;v.region_3d.view_location=Vector((-60,0,24));v.region_3d.view_rotation=s.camera.rotation_euler.to_quaternion()
  v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=12
  v.shading.type='SOLID';v.shading.color_type='TEXTURE';v.shading.show_cavity=True
report=dict(meshes=len(meshes),groups={k:len(t.objects) for k,t in groups.items()},packed=len([im for im in bpy.data.images if im.packed_file]),storeys=target['floors_tag'],source_id=target['source_id'],top_m=max(v.co.z for v in target.data.vertices))
s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=True;s.cycles.max_bounces=3
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95;s.render.filepath='//../checks/housing.jpg'
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Models'/'Chengdu_Housing.blend'),compress=True)
(root/'checks'/'housing.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print(report,flush=True)
bpy.ops.render.render(write_still=True)
