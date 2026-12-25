"""blender -b --factory-startup --python scripts/blender_scene.py"""
from pathlib import Path
import bpy,sys,math,json
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
scene=bpy.context.scene
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1.
scene['origin']='WGS84 104.063299 E 30.659797 N. Local east X, north Y, height Z = EGM2008 minus 500 metres.'
scene['data']='Full data credits and details in SOURCES.md. Blocks and estimates rather than a building survey.'
bpy.ops.import_scene.gltf(filepath=str(root/'Models'/'Chengdu_Centre.glb'),merge_vertices=False)
print('imported',[(o.name,len(o.data.polygons)) for o in scene.objects if o.type=='MESH'],flush=True)
triangles=sum(len(o.data.polygons) for o in scene.objects if o.type=='MESH')
assert triangles==1030232,triangles
# Preserve the source tiles. Geographic references are in the building GPKG.
for ob in scene.objects:
 if ob.type=='MESH':
  if ob.name.startswith('Buildings_'):ob['face_ranges']='city/buildings/'+ob.name[len('Buildings_'):]+'.json'
  ob.select_set(False)
for image in bpy.data.images:
 if image.source=='FILE' and not image.packed_file and image.has_data:image.pack()
world=bpy.data.worlds.new('Daylight');world.use_nodes=True;scene.world=world
bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.60,.76,.91,1.);bg.inputs[1].default_value=.72
sun=bpy.data.lights.new('Daylight',type='SUN');sun.energy=2.75;sun.angle=.045
light=bpy.data.objects.new('Southwest sun',sun);scene.collection.objects.link(light)
light.location=(-1600,-1300,4000);light.rotation_euler=Vector((.9,.46,-1.)).to_track_quat('-Z','Y').to_euler()
for i,(name,x,n,z,d,r,p) in enumerate([('春熙路 IFS',1480,-256,94,1280,-38,23),('天府熊猫塔',2753,543,117,1050,38,24),('安顺廊桥',1926,-1732,-3,143,73,17),('金融城双塔',-100,-8287,63,770,73,26),('环球中心',-277,-9799,16,1280,47,34),('天府广场',0,0,9,1240,18,40)]):
 cam=bpy.data.cameras.new(name);cam.lens=38;cam.clip_start=.2;cam.clip_end=65000
 obj=bpy.data.objects.new(name,cam);scene.collection.objects.link(obj)
 a,b=map(math.radians,(r,p))
 pos=Vector((x,n,z));obj.location=pos+Vector((math.cos(b)*math.sin(a),-math.cos(b)*math.cos(a),math.sin(b)))*d
 obj.rotation_euler=(pos-obj.location).to_track_quat('-Z','Y').to_euler()
 mark=scene.timeline_markers.new(name,frame=i*24+1);mark.camera=obj
 if i==0:scene.camera=obj
scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
scene.frame_end=144;scene.frame_set(1);scene.view_settings.view_transform='Standard'
for screen in bpy.data.screens:
 for a in screen.areas:
  if a.type=='VIEW_3D':
   space=a.spaces.active
   space.clip_start=.2;space.clip_end=80000;space.overlay.show_overlays=False
   space.region_3d.view_distance=1450;space.region_3d.view_location=Vector((1480,-256,90))
   space.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion()
   space.region_3d.view_perspective='CAMERA';space.region_3d.view_camera_zoom=9
   space.shading.type='SOLID';space.shading.color_type='TEXTURE';space.shading.show_cavity=True
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Models'/'Chengdu_Centre.blend'),compress=True)
result=dict(mesh_faces=triangles,cameras=len(scene.timeline_markers),images=len(bpy.data.images),packed=[x.name for x in bpy.data.images if x.packed_file],unit=scene.unit_settings.scale_length)
(root/'checks'/'blender.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print('SUCCESS',result)

