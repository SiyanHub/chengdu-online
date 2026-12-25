//! Decode architectural envelopes. Indexed geometry is in GLB tile coordinates.
//! Vertical wall runs define the glazing grid, façade orientation and roof basis.
//! Output is a set of tightly packed attribute arrays, ready to upload to WebGL.
//! All little-endian reads are checked against a validated typed section first.

pub const ROW_BYTES:usize=8;
pub const VERTEX_BYTES:usize=15;

pub fn appearance(form:u8,kind:u8,seed:u8,period:u8)->u8{
 if !(2..=3).contains(&kind) || !matches!(form,0|17){return form}
 let s=seed as usize;
 if form==17{return [17,17,24,25,26][(s/3+2*s)%5]}
 if kind==2{return 0}
 let i=(s/9+s)%8;
 match period{
  1=>if i%3==0{21}else{0},
  2=>[20,0,20,21,0,21,0,20][i],
  3=>[22,23,23,22,20,0,22,23][i],
  _=>[0,20,21,22,0,23,0,20][i]
 }
}
pub fn evidence(source:&str,identifier:&str)->u8{
 if matches!(identifier,"w475895964"|"w475895965"){return 0}
 match source{
  "doc"|"osm"=>1,"cb"|"match"|"grid"=>2,"floor"=>3,
  "blend"|"narrow"|"thin"|"near"|"sky"=>5,_=>4
 }
}
pub fn housing(kind:&str)->u8{
 match kind{"cbResidential"=>1,
 "apartments"|"house"|"residential"|"detached"|"bungalow"|"semidetached_house"|"terrace"|"dormitory"=>2,
 _=>0}
}
pub fn unit_seed(east:f64,north:f64)->u8{
 let a=(east*3.7+0.5).floor() as i32; let b=(north*2.8+0.5).floor() as i32;
 (a.wrapping_mul(569)^b.wrapping_mul(737)) as u8
}
#[inline] fn u32le(buf:&[u8],start:usize)->u32{u32::from_le_bytes(buf[start..start+4].try_into().unwrap())}
#[inline] fn scalar(buf:&[u8],i:usize)->f64{f32::from_bits(u32le(buf,4*i)) as f64}
#[derive(Debug,Default)]
pub struct Surfaces{
 pub streams:Vec<u8>,
 pub edges:Vec<u32>,
 pub boxes:Vec<[f32;6]>,
 pub walls:u64,
 pub longest:f64
}
impl Surfaces{
 pub fn new()->Self{Self::default()}
}
pub struct Input<'a>{
 pub rows:&'a[u8],pub style:&'a[u8],pub tint:&'a[u8],pub pos:&'a[u8],
 pub normals:&'a[u8],pub uv:&'a[u8],pub index:&'a[u8],pub index_width:usize
}
impl<'a> Input<'a>{
 pub fn from_packet(packet:&'a [u8])->Result<Self,&'static str>{
  if packet.len()<16{return Err("short header")}
  let v=u32le(packet,0) as usize;let j=u32le(packet,4) as usize;
  let n=u32le(packet,8) as usize;let w=u32le(packet,12) as usize;
  if !matches!(w,2|4)||v>6_000_000||n>500_000||j>24_000_000||packet.len()!=16+v*32+n*18+j*w{return Err("invalid shell header")}
  let mut at=16;
  let mut take=|len|{let s=at;at+=len;&packet[s..at]};
  Ok(Self{pos:take(v*12),normals:take(v*12),uv:take(v*8),style:take(n*6),tint:take(n*4),rows:take(n*8),index:take(j*w),index_width:w})
 }
 pub fn derive(&self,out:&mut Surfaces)->Result<(),&'static str>{
  let n=self.rows.len()/ROW_BYTES;
  let v=self.pos.len()/12;
  if !(self.index_width==2||self.index_width==4)||v==0||n==0||n>500_000||v>6_000_000||
   self.pos.len()!=v*12||self.normals.len()!=v*12||self.uv.len()!=v*8||
   self.tint.len()!=n*4||self.style.len()!=n*6||self.rows.len()!=n*ROW_BYTES||
   !self.index.len().is_multiple_of(3*self.index_width){return Err("inconsistent geometry buffers")}
  let index=|i:usize| ->usize{
   if self.index_width==4{u32le(self.index,i*4) as usize}
   else{let a=i*2;u16::from_le_bytes([self.index[a],self.index[a+1]]) as usize}
  };
  let ix_count=self.index.len()/self.index_width;
  out.streams.clear();out.streams.resize(v*VERTEX_BYTES,0);
  out.edges.clear();out.edges.resize(n+1,0);out.edges.reserve(v/6);
  out.walls=0;out.longest=0.;
  out.boxes.clear(); out.boxes.reserve(n);
  // Layout of the 15 bytes per vertex: four architecture, four opening parameters,
  // four roof colors, one source index, one appearance, one residential class.
  let (arch,tail)=out.streams.split_at_mut(v*4);
  let (units,tail)=tail.split_at_mut(v*4);
  let (roof,tail)=tail.split_at_mut(v*4);
  let (source,tail)=tail.split_at_mut(v);
  let (form,usage)=tail.split_at_mut(v);
  let mut start=0;
  for (id,row) in self.rows.chunks_exact(ROW_BYTES).enumerate(){
   let count=u32le(row,0) as usize;
   if count>ix_count/3||count*3<=start{return Err("invalid triangle boundary")}
   let end=count*3;
   let code=&self.style[id*6..id*6+6];
   let tone=&self.tint[id*4..id*4+4];
   let skin=appearance(row[6],code[0],code[3],code[1]);
   let mut len2:f64=0.;let mut tx:f64=1.;let mut tz:f64=0.;
   let mut j=start;
   while j+6<=end{
    let q=index(j);j+=3;
    if q>=v || q%6!=2 || q+3>=v ||index(j-2)!=q+1||index(j-1)!=q+2||
      index(j)!=q||index(j+1)!=q+2||index(j+2)!=q+3{continue}
    let a=q*3;let p=self.pos;
    // A similarly indexed roof trapezoid must never be accepted as an extra wall.
    if scalar(p,a)!=scalar(p,a+9)||scalar(p,a+2)!=scalar(p,a+11)||
       scalar(p,a+3)!=scalar(p,a+6)||scalar(p,a+5)!=scalar(p,a+8){continue}
    let dx=scalar(p,a+3)-scalar(p,a);
    let dz=scalar(p,a+5)-scalar(p,a+2);
    let l=dx*dx+dz*dz;
    if l>len2{len2=l;tx=dx;tz=dz}
    out.edges.push(q as u32);j+=3;
   }
   out.edges[id+1]=(out.edges.len()-(n+1)) as u32;
   let angle=(((tz.atan2(tx)/std::f64::consts::PI+2.).fract())*255.).round() as u8;
   let length=len2.sqrt();
   out.longest=out.longest.max(length);
   let span=(length/2.65).round().max(1.);
   let mut bounds = [f32::INFINITY, f32::INFINITY, f32::INFINITY, f32::NEG_INFINITY, f32::NEG_INFINITY, f32::NEG_INFINITY];
   for a in start..end{
    let i=index(a);
    if i>=v{return Err("vertex out of range")}
    for axis in 0..3 {
     let value=f32::from_bits(u32le(self.pos,(3*i+axis)*4));
     if value<bounds[axis] {bounds[axis]=value}
     if value>bounds[axis+3] {bounds[axis+3]=value}
    }
    let y=scalar(self.normals,3*i+1);
    let col=i*4;
    let sid=(i-i%6+3)*2;
    let bays=if y.abs()<0.01&&i%6>=2&&sid<v*2{scalar(self.uv,sid).round() as u8}else{0};
    let light=if bays==0{[code[4],code[5],angle]}else{[code[4],row[7],(255.*bays as f64/span).round() as u8]};
    arch[col..col+4].copy_from_slice(&code[..4]);
    units[col]=bays;units[col+1..col+4].copy_from_slice(&light);
    source[i]=row[4];usage[i]=row[5];form[i]=skin;
    if y>0.4&&tone[3]!=0{roof[col..col+4].copy_from_slice(tone)}
   }
   out.boxes.push(bounds);
   start=end;
  }
  if start!=ix_count{return Err("unassigned triangles")}
  out.walls=out.edges[n] as u64;Ok(())
 }
}
#[cfg(test)]
mod tests{
 use super::*;
 #[test]fn synthetic_face(){
  let mut p=vec![0u8;72];
  for i in [3,4]{p[12*i..12*i+4].copy_from_slice(&3.4f32.to_le_bytes())}
  let n=vec![0;72];let uv=vec![0;48];
  let indices=[2u16,3,4,2,4,5].iter().flat_map(|a|a.to_le_bytes()).collect::<Vec<_>>();
  let rows=[2,0,0,0,3,1,21,0];
  let mut ret=Surfaces::new();
  for expected in [1,0]{
   let input=Input{rows:&rows,pos:&p,uv:&uv,normals:&n,index:&indices,index_width:2,tint:&[0;4],style:&[3,2,0,19,6,0]};
   input.derive(&mut ret).unwrap();
   assert_eq!(ret.walls,expected);
   assert_eq!(ret.streams[6*13+3],21);
   p[4*12..4*12+4].copy_from_slice(&3.401f32.to_le_bytes())
  }
 }
 #[test]fn invalid(){assert!(Input::from_packet(&[255;16]).is_err());}
}