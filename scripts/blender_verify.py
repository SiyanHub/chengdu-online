"""Load exported files with Blender's real glTF importer and inspect their metrics.
Optional studio images are re-renderings of the files, never browser snapshots."""
import bpy, sys, math, json, struct, os
from pathlib import Path
from mathutils import Vector
import numpy as np
root=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:]
target=root/'checks/v2'
render=int(os.environ.get('PREVIEW',0))
output=target/(os.environ.get('CHECK_FILE','blender_import')+'.json')
def read_glb(file):
 with open(file,'rb') as b:
  magic,version,size,jlen,jtype=struct.unpack('<5I',b.read(20))
  assert magic==0x46546c67 and version==2 and size==file.stat().st_size and jtype==0x4e4f534a
  return json.loads(b.read(jlen))
def optics(scene):
 scene.render.engine='CYCLES'
 scene.cycles.samples=render
 scene.cycles.use_denoising=True
 scene.cycles.max_bounces=4
 scene.cycles.diffuse_bounces=2
 scene.cycles.glossy_bounces=2
 scene.cycles.transparent_max_bounces=4
 prefs=bpy.context.preferences.addons['cycles'].preferences
 try:
  prefs.compute_device_type='OPTIX'
  prefs.get_devices()
  for d in prefs.devices:d.use=d.type=='OPTIX'
  if any(d.use for d in prefs.devices):scene.cycles.device='GPU'
 except Exception as e:print('CPU',e)
 scene.view_settings.view_transform='AgX'
 scene.view_settings.look='AgX - Medium High Contrast'
 scene.render.resolution_percentage=100
 scene.render.image_settings.file_format='PNG'
 scene.world=bpy.data.worlds.new('柔光棚')
 scene.world.use_nodes=True
 nodes=scene.world.node_tree.nodes
 world=nodes.get('Background')
 world.inputs[0].default_value=(.63,.764,1.,1.)
 world.inputs[1].default_value=.87
 sun=bpy.data.lights.new('前侧光','SUN')
 sun.energy=3.15;sun.angle=.142;sun.color=(1.,.878,.756)
 light=bpy.data.objects.new('前侧光',sun)
 scene.collection.objects.link(light);light.rotation_euler=Vector((.533,.251,-.768)).to_track_quat('-Z','Y').to_euler()
def studio(scene,boxes,file):
 mn=np.minimum.reduce(np.vstack(boxes));mx=np.maximum.reduce(np.vstack(boxes))
 height=mx[2]-mn[2]
 block='512' in file.name or 'square' in file.name
 v=Vector((.66,-1.,.81 if block else .355 if height>60 else .497)).normalized()
 rot=(-v).to_track_quat('-Z','Y')
 a,b=rot@Vector((1.,0.,0.)),rot@Vector((0.,1.,0.))
 q=np.stack([a,b,v])
 cloud=np.vstack(boxes)@q.T
 lo=cloud.min(0);hi=cloud.max(0);size=hi-lo
 middle=Vector(q.T@((lo+hi)*.5))
 width=1232 if size[0]>size[1] else 896
 h=880 if size[0]>size[1] else 1232
 scene.render.resolution_x=width;scene.render.resolution_y=h
 data=bpy.data.cameras.new('正交检查')
 cam=bpy.data.objects.new(data.name,data);scene.collection.objects.link(cam)
 data.type='ORTHO';data.ortho_scale=max(size[0]/width,size[1]/h)*max(width,h)*1.095
 data.clip_end=9000;data.clip_start=.01
 cam.location=middle+v*float(max(size)*3.3)
 cam.rotation_euler=rot.to_euler()
 scene.camera=cam
 opts=bpy.ops.mesh.primitive_plane_add
 opts(size=max(100,max(size)*34),location=(middle.x,middle.y,float(mn[2])-.017))
 floor=bpy.context.object;floor.name='投影台'
 m=bpy.data.materials.new('柔光灰');m.use_nodes=True
 bsdf=m.node_tree.nodes.get('Principled BSDF');bsdf.inputs['Base Color'].default_value=(.41,.45,.49,1.)
 bsdf.inputs['Roughness'].default_value=.87;floor.data.materials.append(m)
 optics(scene)
 scene.render.filepath=str(target/('asset_'+file.stem+'.png'))
 bpy.ops.render.render(write_still=True)
def verify(file):
 doc=read_glb(file);extras=doc['nodes'][0]['extras']
 bpy.ops.wm.read_factory_settings(use_empty=True)
 scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
 result=bpy.ops.import_scene.gltf(filepath=str(file),merge_vertices=False)
 assert 'FINISHED' in result
 bpy.context.view_layer.update()
 meshes=[o for o in scene.objects if o.type=='MESH']
 assert meshes
 cache={};spans=[];boxes=[]
 shell=[];ground=[]
 for ob in meshes:
  data=ob.data
  if data.name not in cache:
   p=np.empty(len(data.vertices)*3,dtype=np.float32)
   data.vertices.foreach_get('co',p);p=p.reshape(-1,3)
   assert np.isfinite(p).all()
   cache[data.name]=p
  p=cache[data.name];m=np.array(ob.matrix_world)
  a=p@m[:3,:3].T+m[:3,3]
  lo=a.min(0);hi=a.max(0)
  spans.extend([lo,hi])
  boxes.append(np.stack([tuple(ob.matrix_world@Vector(v)) for v in ob.bound_box]))
  if ob.name.startswith('建筑体块'):shell.append([float(lo[2]),float(hi[2])])
  if ob.name.startswith('地形与路网'):ground.append([lo.tolist(),hi.tolist()])
  assert ob.data.materials and all(slot.material for slot in ob.material_slots)
 low=np.minimum.reduce(spans);high=np.maximum.reduce(spans)
 visible=sum(len(o.data.polygons) for o in meshes)
 expected=sum(sum(doc['accessors'][p['indices']]['count']//3 for p in doc['meshes'][n['mesh']]['primitives']) for n in doc['nodes'] if 'mesh' in n)
 assert visible==expected,(visible,expected)
 if ground:
  ll,hh=np.min([g[0] for g in ground],0),np.max([g[1] for g in ground],0)
  assert (np.abs([*ll[:2],*hh[:2]])<=256.002).all(),(ll,hh)
  if max(abs(extras['east_m']),abs(extras['north_m']))<16000:
   assert np.linalg.norm((hh-ll)[:2]-512)<.01
 if len(shell)==1 and 'height_m' in extras:
  assert abs(shell[0][1]-extras['height_m'])<.03,(file,shell,extras)
 report=dict(file=file.name,triangles=visible,objects=len(meshes),unique=len(cache),images=len([img for img in bpy.data.images if img.has_data]),low=low.tolist(),high=high.tolist(),heights=shell[:8],ground=ground,units='metre')
 print('IMPORTED',file.name,visible,high-low,'GLB',extras.get('height_m'),flush=True)
 if render:studio(scene,boxes,file)
 return report
log=[]
for s in args:
 log.append(verify(root/s))
 output.write_text(json.dumps(log,ensure_ascii=False,indent=2),encoding='utf-8')
print('VERIFIED',len(log),flush=True)
