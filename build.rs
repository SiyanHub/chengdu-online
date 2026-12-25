//! Compile the same Noto Serif SC seal used by the viewer into Windows icons.
#[cfg(windows)]
mod icons{
 use std::{path::PathBuf,fs};
 fn build_image(dim:usize,contours:&[Vec<(f32,f32)>])->Vec<u8>{
  let mut data=Vec::with_capacity(dim*dim*4);
  let aa=if dim<=48{6}else{3};
  let side=dim*aa;
  let mut line=vec![[0u32;4];dim];
  let mut stops=Vec::new();
  for row in 0..side{
   let y=(row as f32+0.5)*100./side as f32;
   stops.clear();
   for c in contours{
    let (mut a,mut b)=c[c.len()-1];
    for &(x,h) in c{
     if (h<=y)!=(b<=y){stops.push(x+(y-h)*(a-x)/(b-h))}
     a=x;b=h;
    }
   }
   stops.sort_by(f32::total_cmp);
   let mut k=0;
   for col in 0..side{
    let x=(col as f32+0.5)*100./side as f32;
    while k<stops.len()&&x>stops[k]{k+=1}
    let d=((x-50.).abs()-27.).max(0.).hypot(((y-50.).abs()-27.).max(0.));
    if d>23.{continue}
    let pix=if k%2==1{[255,244,226]}
     else if (16.0..=18.0).contains(&d)&&dim>=48{[255,216,179]}else{[214,70,47]};
    let cell=&mut line[col/aa];cell[3]+=1;
    for i in 0..3{cell[i]+=pix[i]}
   }
   if row%aa==aa-1 {
    for cell in &mut line{
     let samples=cell[3];
     for i in &cell[..3]{data.push((i/samples.max(1)) as u8)}
     data.push(((samples*255)/(aa*aa)as u32)as u8);
     *cell=[0;4]
    }
   }
  }
  data
 }
 fn make_ico(all:&[(usize,Vec<u8>)])->Vec<u8>{
  let mut file=Vec::from([0u8,0,1,0,all.len()as u8,0]);
  let mut images=vec![];
  for (d,rgba) in all{
   let mut data=vec![];
   let size=*d as u32;
   for k in [40,size,size*2,1+32*65536,0,size*size*4,0,0,0,0]{data.extend(k.to_le_bytes())}
   for row in rgba.chunks_exact(4*d).rev(){for pix in row.chunks_exact(4){data.extend([pix[2],pix[1],pix[0],pix[3]])}}
   data.resize(data.len()+4*d*d.div_ceil(32),0);
   file.extend([size as u8,size as u8,0,0,1,0,32,0]);
   file.extend((data.len()as u32).to_le_bytes());
   file.extend(((6+16*all.len()+images.len()) as u32).to_le_bytes());
   images.extend(data);
  }
  file.extend(images);file
 }
 pub fn run(){
  let out=PathBuf::from(std::env::var_os("OUT_DIR").unwrap());
  let paths:Vec<Vec<(f32,f32)>>=include_str!("src/seal.path").lines().map(|line|line.split_whitespace().map(|xy|{
   let (x,y)=xy.split_once(',').unwrap();(x.parse().unwrap(),y.parse().unwrap())
  }).collect()).collect();
  let all:Vec<_>=[16,24,32,48,64,96,128,256].into_iter().map(|d|(d,build_image(d,&paths))).collect();
  let icon=out.join("Chengdu.ico");
  fs::write(out.join("seal.rgba"),&all[4].1).unwrap();
  fs::write(&icon,make_ico(&all)).unwrap();
  let mut r=tauri_winres::WindowsResource::new();
  r.set_icon(icon.to_str().unwrap()).set("ProductName","成都 Online").set("FileDescription","成都 Online · 市域三维模型").set("OriginalFilename","Chengdu.exe");
  r.compile().expect("Windows Application Icon");
 }
}
fn main(){
 println!("cargo:rerun-if-changed=src/seal.path");
 #[cfg(windows)]
 if std::env::var_os("CARGO_FEATURE_DESKTOP").is_some()&&std::env::var("CARGO_CFG_TARGET_OS").as_deref()==Ok("windows"){icons::run()}
}