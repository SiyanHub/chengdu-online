//! Small dependency-free ABI. A single input byte buffer and owned outputs avoid
//! allocations per dwelling. Keep no JS views alive across a call into Wasm.
use crate::geo::{self,Relief};
use crate::grid::{self,Address,Tile};
use crate::shell::{Input,Surfaces};
use std::cell::RefCell;

#[derive(Default)]
struct Engine{
 input:Vec<u8>,
 mask:Vec<u8>,
 grid:Vec<Tile>,
 relief:Relief,
 coords:[f64;2],
 flight:[f64;8],
 selected:Vec<i32>,
 parcel:crate::parcel::Output,
 shell:Surfaces
}
thread_local! { static STATE: RefCell<Engine> = RefCell::new(Engine::default()); }

#[unsafe(no_mangle)]
pub extern "C" fn cd_version()->u32{201}

#[unsafe(no_mangle)]
pub extern "C" fn cd_alloc(n:usize)->*mut u8{
 if n>260_000_000{return std::ptr::null_mut()}
 STATE.with_borrow_mut(|s|{
   s.input.resize(n,0);
   s.input.as_mut_ptr()
 })
}
#[unsafe(no_mangle)]
pub extern "C" fn cd_unpack_field()->*const u8{
 STATE.with_borrow_mut(|s|{
   if crate::fields::unpack(&s.input,&mut s.mask).is_some(){s.mask.as_ptr()}
   else{std::ptr::null()}
 })
}
#[unsafe(no_mangle)]
pub extern "C" fn cd_project(inverse:bool,a:f64,b:f64,x:f64,y:f64)->*const f64{
 STATE.with_borrow_mut(|s|{
  s.coords=if inverse{geo::inverse(a,b,[x,y])}else{geo::forward(a,b,[x,y])};
  s.coords.as_ptr()
 })
}
#[unsafe(no_mangle)]
pub extern "C" fn cd_relief(l:f64,n:f64,step:f64,w:usize,h:usize,scale:f64)->bool{
 STATE.with_borrow_mut(|s|{
  if let Some(map)=Relief::new(l,n,step,w,h,scale,&s.input){
   s.relief=map;true
  }else{false}
 })
}
#[unsafe(no_mangle)]
pub extern "C" fn cd_height(x:f64,n:f64)->f64{STATE.with_borrow(|s|s.relief.at(x,n))}
#[unsafe(no_mangle)]
pub extern "C" fn cd_set_tiles()->usize{
 STATE.with_borrow_mut(|s|{
  if !s.input.len().is_multiple_of(4)||s.input.len()>4*100_000{return 0}
  s.grid=s.input.chunks_exact(4).map(|b|Tile(i16::from_le_bytes([b[0],b[1]]),i16::from_le_bytes([b[2],b[3]]))).collect();
  s.grid.len()
 })
}
#[unsafe(no_mangle)]
pub extern "C" fn cd_select(x:f64,n:f64,d:f64,cx:f64,cn:f64)->*const i32{
 STATE.with_borrow_mut(|s|{
  let near=grid::select(x,n,d,cx,cn,&s.grid);
  s.selected.clear();s.selected.push(near.len() as i32);
  for it in near{s.selected.push(it.0.into());s.selected.push(it.1.into())}
  s.selected.as_ptr()
 })
}
#[unsafe(no_mangle)]
pub extern "C" fn cd_lookup(id:u32)->i32{
 STATE.with_borrow(|s|Address::find_offset(&s.input,id).map_or(-1,|v|v as i32))
}
#[unsafe(no_mangle)]
pub extern "C" fn cd_surface()->*const u8{
 STATE.with_borrow_mut(|s|{
  if let Ok(input)=Input::from_packet(&s.input){
   if input.derive(&mut s.shell).is_ok(){return s.shell.streams.as_ptr()}
  }
  std::ptr::null()
 })
}
#[unsafe(no_mangle)]
pub extern "C" fn cd_edges()->*const u32{STATE.with_borrow(|s|s.shell.edges.as_ptr())}
#[unsafe(no_mangle)]
pub extern "C" fn cd_edge_len()->usize{STATE.with_borrow(|s|s.shell.edges.len())}

#[unsafe(no_mangle)]
pub extern "C" fn cd_write(op:u32,id:usize)->usize{
 STATE.with_borrow_mut(|s|s.parcel.send(op,id,&s.input))
}
#[unsafe(no_mangle)]
pub extern "C" fn cd_fragment()->*const u8{
 STATE.with_borrow(|s|s.parcel.fragment.as_ptr())
}
#[unsafe(no_mangle)]
pub extern "C" fn cd_fragment_len()->usize{
 STATE.with_borrow(|s|s.parcel.fragment.len())
}
#[unsafe(no_mangle)]
pub extern "C" fn cd_error()->*const u8{
 STATE.with_borrow(|s|s.parcel.error.unwrap_or_default().as_ptr())
}
#[unsafe(no_mangle)]
pub extern "C" fn cd_error_len()->usize{
 STATE.with_borrow(|s|s.parcel.error.unwrap_or_default().len())
}

#[unsafe(no_mangle)]
pub extern "C" fn cd_paving(size:usize,x:f32,z:f32)->bool{
 STATE.with_borrow_mut(|s|crate::paving::paint(&mut s.input,size,x,z))
}

#[unsafe(no_mangle)]
pub extern "C" fn cd_fly(dt:f64,azimuth:f64,pitch:f64,clearance:f64,depth:f64,x:f64,y:f64,z:f64,forward:f64,strafe:f64,rise:f64,factor:f64)->*const f64{
 use crate::flight::{Travel,Controls,integrate};
 STATE.with_borrow_mut(|s|{
  let result=integrate(&Travel{azimuth,pitch,clearance,velocity:[x,y,z],depth}, &Controls{forward,strafe,rise,factor},dt);
  s.flight[..3].copy_from_slice(&result.offset);
  s.flight[3..6].copy_from_slice(&result.velocity);
  s.flight[6]=result.depth;
  s.flight[7]=result.speed;
  s.flight.as_ptr()
 })
}

#[unsafe(no_mangle)]
pub extern "C" fn cd_boxes()->*const f32{
 STATE.with_borrow(|s|s.shell.boxes.as_ptr().cast())
}

