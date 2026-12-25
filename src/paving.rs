//! Bake the land-cover and garden distance fields into a portable sRGB map.
//! The source street mosaic and all masks have already been resampled to
//! the exact same 512 m GLB frame. An absent court layer uses a zero alpha.
fn smooth(a:f32,b:f32,x:f32)->f32{
 let t=((x-a)/(b-a)).clamp(0.,1.);
 t*t*(3.-2.*t)
}
fn speck(x:i32,z:i32)->f32{
 let mut i=(x as u32).wrapping_mul(0x6c8e9cf5)^(z as u32).wrapping_mul(0xb5297a4d);
 i=(i^(i>>17)).wrapping_mul(0xd168aaad);
 ((i^(i>>16))&65535)as f32/65535.-0.5
}
fn mix(a:[f32;3],b:[f32;3],t:f32)->[f32;3]{
 std::array::from_fn(|i|a[i]+(b[i]-a[i])*t)
}
pub fn paint(b:&mut[u8],n:usize,e:f32,s:f32)->bool{
 if !(128..=4096).contains(&n)||b.len()!=n*n*12{return false}
 let step=512./n as f32;
 let (out,fields)=b.split_at_mut(n*n*4);
 let (control,mask)=fields.split_at(n*n*4);
 for j in 0..n{
  let z=s-256.+(j as f32+0.5)*step;
  for i in 0..n{
   let p=(j*n+i)*4;
   let x=e-256.+(i as f32+0.5)*step;
   let mut c=[out[p]as f32,out[p+1]as f32,out[p+2]as f32];
   let red=control[p]as f32;
   let water=smooth(72.,181.,red);
   let cover=control[p+1]as f32;
   let field=smooth(179.,243.,cover);
   let patch=speck((x/2.5).floor()as i32,(z/2.5).floor()as i32);
   let sand=speck(i as i32,j as i32);
   let furrow=(x*5.23-z*2.38).cos();
   let mut grain=14.*sand+3.*patch+field*(13.*patch+6.*furrow);
   c=mix(c,[108.,128.,77.],0.41*smooth(34.,170.,cover));
   if mask[p+3]>0&&red<37.{
    let wall=(mask[p]as f32-49.)/11.;
    let path=(mask[p+2]as f32-105.)/29.;
    let wide=mask[p+1]as f32;
    let apron=2.417-0.744*smooth(101.,174.,wide)-0.196*smooth(91.,183.,cover);
    let bed=smooth(101.,136.,wide+9.*patch+11.*sand)*(1.-smooth(159.,245.,mask[p]as f32))*(1.-smooth(151.,221.,cover));
    let yard=1.-smooth(apron-0.14,apron+0.14,wall);
    let curb=1.-smooth(0.028,0.218,(wall-apron).abs());
    let trail=1.-smooth(-0.083,0.144,path);
    let lip=1.-smooth(0.03,0.23,(path-0.162).abs());
    let shadow=1.-smooth(-0.4,2.42,wall);
    let block=speck(((0.871*x+0.491*z)/0.72).floor()as i32,((-0.491*x+0.871*z)/0.63).floor()as i32);
    c=mix(c,[79.,105.,63.],0.931*bed);
    c=mix(c,[137.,136.,128.],0.903*yard);
    c=mix(c,[188.,184.,164.],0.779*curb);
    c=mix(c,[166.,158.,142.],0.929*trail);
    c=mix(c,[194.,187.,162.],0.692*lip);
    grain+=bed*(patch*22.+sand*16.)+(yard+trail).min(1.)*block*16.-shadow*27.;
   }
   c=mix(c,[52.,98.,103.],water);
   grain=grain*(1.-0.76*water)-22.*(1.-smooth(16.,83.,(red-76.).abs()));
   for k in 0..3{out[p+k]=(c[k]+grain).round()as u8}
  }
 }
 true
}
#[cfg(test)]
mod tests{
 use super::*;
 #[test]fn layering(){
  let n=128;let plane=n*n*4;
  let mut data=vec![0;plane*3];
  data[..plane].fill(123);
  data[plane]=255;
  data[2*plane+7]=255;
  assert!(paint(&mut data,n,0.,0.));
  assert!(data[0]<data[2]&&data[4]>data[0]&&data[3]==123);
  assert!(!paint(&mut data,n+1,0.,0.))
 }
}
