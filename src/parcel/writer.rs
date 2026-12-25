use super::*;
use serde_json::json;

impl Output{
 pub(super) fn node(&mut self,item:Node)->Result<usize>{
  let id=self.nodes.len();
  let mut node=json!({"name":item.name});
  if item.translation!=[0.;3]{
   if !item.translation.into_iter().all(f64::is_finite){return Err("invalid origin")}
   node["translation"]=json!(item.translation)
  }
  if let Some(k)=item.reuse{
    let mesh=self.nodes.get(k).and_then(|n|n["mesh"].as_u64()).ok_or("missing reusable mesh")?;
    node["mesh"]=json!(mesh)
  }
  if let Some(s)=item.scale{if s<=0.{return Err("invalid scale")}node["scale"]=json!([s,s,s])}
  if let Some(t)=item.stretch{if t.into_iter().any(|s|s<=0.){return Err("invalid scale")}node["scale"]=json!(t)}
  if let Some(yaw)=item.yaw{
   let (sin,cos)=(-0.5*yaw).sin_cos();node["rotation"]=json!([0.,sin,0.,cos])
  }
  if item.extras.is_object(){node["extras"]=item.extras}
  if let Some(p)=item.parent{
    let parent=self.nodes.get_mut(p).ok_or("missing node")?;
    if parent["children"].is_null(){parent["children"]=json!([])}
    parent["children"].as_array_mut().unwrap().push(json!(id))
  }else{self.roots.push(id)}
  self.nodes.push(node);
  Ok(id)
 }
 fn material(&mut self,finish:Finish)->Result<usize>{
  if let Some(i)=self.material_ids.get(&finish){return Ok(*i)}
  use Finish::*;
  let (name,metal,rough)=match finish{
    Plaster=>("墙体与砌筑",0.,0.87),
    Glass=>("外窗及幕墙",0.22,0.24),
    Rail=>("半透玻璃",0.15,0.18),
    Metal=>("金属与收边",0.39,0.43),
    Rock=>("石材与地面",0.,0.91),
    Water=>("水面",0.08,0.22),
    Wood=>("木构",0.,0.79),
    Ground=>("道路与地表",0.,1.),
    Warm=>("暖光灯带",0.,0.42),
    Cool=>("冷光",0.,0.42),
    Red=>("红灯",0.,0.42),Green=>("绿灯",0.,0.42),
    Leaves=>("植被",0.,0.93),Mark=>("道路标线",0.,0.71),
  };
  let mut pbr=json!({"metallicFactor":metal,"roughnessFactor":rough});
  if finish==Ground{
    if self.image.is_none(){return Err("missing street map")}
    pbr["baseColorTexture"]=json!({"index":0})
  }
  if finish==Rail{pbr["baseColorFactor"]=json!([1.,1.,1.,0.48])}
  let mut m=json!({"name":name,"doubleSided":true,"pbrMetallicRoughness":pbr});
  if finish==Rail{m["alphaMode"]=json!("BLEND")}
  let glow=match finish{
    Warm=>Some([0.97,0.52,0.18]),Cool=>Some([0.51,0.75,0.93]),
    Red=>Some([1.,0.043,0.014]),Green=>Some([0.02,0.85,0.24]),_=>None
  };
  if let Some(v)=glow{m["emissiveFactor"]=json!(v)}
  let i=self.materials.len();self.materials.push(m);self.material_ids.insert(finish,i);Ok(i)
 }
 fn view(&mut self,start:usize,target:Option<u32>,stride:Option<usize>)->usize{
  let id=self.views.len();
  let mut view=json!({"buffer":0,"byteOffset":self.written+start,"byteLength":self.fragment.len()-start});
  if let Some(t)=target{view["target"]=json!(t)}
  if let Some(s)=stride{view["byteStride"]=json!(s)}
  self.views.push(view);
  while !self.fragment.len().is_multiple_of(4){self.fragment.push(0)}
  id
 }
 pub(super) fn ground(&mut self,b:&[u8])->Result<()>{
  if self.image.is_some()||!b.starts_with(b"\x89PNG\r\n\x1a\n"){return Err("invalid PNG")}
  self.fragment.extend_from_slice(b);
  self.image=Some(self.view(0,None,None));Ok(())
 }
 fn surface(&mut self,finish:Finish,s:Surface)->Result<Value>{
  let count=s.points.len();
  let mut low=[f32::MAX;3];let mut high=[f32::MIN;3];
  let stride=28+usize::from(s.uv)*8+usize::from(s.light)*4;
  let start=self.fragment.len();
  self.fragment.reserve(count*stride);
  for v in s.points{
   let p=v.p.coords();let n=v.n.unit().coords();
   for k in 0..3{
    low[k]=low[k].min(p[k]);high[k]=high[k].max(p[k]);
   }
   for value in p.into_iter().chain(n){
    if !value.is_finite(){return Err("nonfinite geometry")}
    self.fragment.extend_from_slice(&value.to_le_bytes())
   }
   self.fragment.extend_from_slice(&v.color);
   if s.uv{for val in v.uv{
    if !val.is_finite(){return Err("invalid texcoord")}
    self.fragment.extend_from_slice(&val.to_le_bytes())
   }}
   if s.light{self.fragment.extend_from_slice(&v.lamp)}
  }
  let view=self.view(start,Some(34962),Some(stride));
  let fields=&mut self.fields;
  let mut attr=json!({});
  let mut field=|name:&str,offset:usize,kind:&str,channel:u32|{
    let mut a=json!({"bufferView":view,"count":count,"componentType":channel,"type":kind,"byteOffset":offset});
    if name=="POSITION"{a["min"]=json!(low);a["max"]=json!(high)}
    if name=="COLOR_0"{a["normalized"]=json!(true)}
    attr[name]=json!(fields.len());fields.push(a)
  };
  field("POSITION",0,"VEC3",5126);field("NORMAL",12,"VEC3",5126);
  field("COLOR_0",24,"VEC4",5121);
  if s.uv{field("TEXCOORD_0",28,"VEC2",5126)}
  if s.light{field("_LUMEN",stride-4,"VEC4",5121)}
  let start=self.fragment.len();
  let ct=if count<65536{
    for index in &s.triangles{self.fragment.extend_from_slice(&(*index as u16).to_le_bytes())}5123
  }else{
    for index in &s.triangles{self.fragment.extend_from_slice(&index.to_le_bytes())}5125
  };
  let iv=self.view(start,Some(34963),None);
  let ix=self.fields.len();
  self.fields.push(json!({"bufferView":iv,"count":s.triangles.len(),"componentType":ct,"type":"SCALAR"}));
  let mat=self.material(finish)?;
  Ok(json!({"attributes":attr,"indices":ix,"material":mat}))
 }
 pub(super) fn layer(&mut self,id:usize,title:&str,meshes:Layers)->Result<()>{
  let mut parts=Vec::new();
  for (f,mesh) in meshes{
    if !mesh.triangles.is_empty(){parts.push(self.surface(f,mesh)?)}
  }
  if parts.is_empty(){return Ok(())}
  let i=if title.is_empty(){id}else{
    self.node(Node{name:title.to_owned(),parent:Some(id),..Default::default()})?
  };
  let node=self.nodes.get_mut(i).ok_or("missing root")?;
  if let Some(k)=node["mesh"].as_u64(){
    self.meshes[k as usize]["primitives"].as_array_mut().unwrap().extend(parts)
  }else{
    node["mesh"]=json!(self.meshes.len());
    self.meshes.push(json!({"name":node["name"],"primitives":parts}))
  }
  Ok(())
 }
 pub(super) fn header(&mut self)->Result<()>{
  if self.meshes.is_empty(){return Err("empty model")}
  let bytes=self.written;
  let mut doc=json!({
    "asset":{"version":"2.0","generator":"Chengdu Online / Rust",
     "copyright":"OpenStreetMap contributors · CBMF Zheng et al. · 3D-GloBFP · CNBH · Copernicus DEM · ESA WorldCover. See SOURCES.md"},
    "scene":0,"scenes":[{"name":"成都","nodes":self.roots}],
    "nodes":std::mem::take(&mut self.nodes),"materials":std::mem::take(&mut self.materials),
    "meshes":std::mem::take(&mut self.meshes),"bufferViews":std::mem::take(&mut self.views),
    "accessors":std::mem::take(&mut self.fields),"buffers":[{"byteLength":bytes}]
  });
  if let Some(img)=self.image{
    doc["images"]=json!([{"name":"街区道路","bufferView":img,"mimeType":"image/png"}]);
    doc["textures"]=json!([{"source":0,"sampler":0}]);
    doc["samplers"]=json!([{"magFilter":9729,"minFilter":9987,"wrapS":33071,"wrapT":33071}])
  }
  let mut data=serde_json::to_vec(&doc).map_err(|_|"JSON encoding failed")?;
  while !data.len().is_multiple_of(4){data.push(32)}
  let len=data.len() as u32;
  let file_len=28+len+bytes as u32;
  let header=&mut self.fragment;
  for n in [0x46546c67u32,2,file_len,len,0x4e4f534a]{header.extend_from_slice(&n.to_le_bytes())}
  header.extend_from_slice(&data);
  for n in [bytes as u32,0x004e4942]{header.extend_from_slice(&n.to_le_bytes())}
  Ok(())
 }
}
