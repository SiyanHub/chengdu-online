//! WebView2 host for the locally rendered 3D scene. No public network listener.
//! The renderer talks only to this window's loopback origin. Opening a citation
//! always hands a separate, user-selected HTTPS URL to the system browser.
use std::{path::Path,time::{Duration,Instant}};
use tao::{dpi::LogicalSize,event::{Event,WindowEvent},event_loop::{EventLoopBuilder,ControlFlow},window::{WindowBuilder,Icon,Theme,Fullscreen}};
use wry::{WebContext,WebViewBuilder,NewWindowResponse,WebViewBuilderExtWindows};
use serde_json::{Value,json};
enum Signal {Fullscreen,Back,Checked(String)}
const START:&str=r#"
window.chengduWindow=true;
document.addEventListener('DOMContentLoaded',()=>{
 document.documentElement.classList.add('windows')
 const full=document.getElementById('full')
 if(full)full.addEventListener('click',e=>{
  e.preventDefault();e.stopImmediatePropagation();window.ipc.postMessage('full')
 },true)
})
document.addEventListener('keydown',e=>{
 if(e.code==='F11'){e.preventDefault();window.ipc.postMessage('full')}
 if(e.code==='Escape')window.ipc.postMessage('back')
})
"#;
// Hidden WebView2 windows suspend animation callbacks. Only the dedicated
// diagnostic session supplies a timer fallback. Production uses native rAF.
const DIAGNOSTIC:&str=r#"
const message=x=>window.ipc.postMessage('result:'+JSON.stringify(x));
window.addEventListener('error',e=>message({ok:false,message:e.message,where:e.filename,at:e.lineno}));
window.addEventListener('unhandledrejection',e=>message({ok:false,message:String(e.reason)}));
const raf=window.requestAnimationFrame.bind(window);
if(document.hidden){
 window.requestAnimationFrame=fn=>setTimeout(()=>fn(performance.now()),22);
 window.cancelAnimationFrame=i=>clearTimeout(i)
}
let step=0;
const report={ok:true,views:[],hidden:document.hidden};
const timer=setInterval(()=>{
 const q=window.cityQA
 if(!q||!q.ready||!q.renderer.info.render.calls)return;
 const engine=document.documentElement.dataset.engine;
 const core=window.cityCore||{};
 report.views.push({engine,ms:Math.round(performance.now()),stats:q.report,core:{...core}});
 const gl=q.renderer.getContext();
 const ext=gl.getExtension('WEBGL_debug_renderer_info');
 report.graphics=ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER);
 const pocket=q.edition==='jinli';
 const invalid=pocket?(!core.dem||q.report.places!==2):(!core.walls||!core.packets)
 if(engine!=='rust-201'||invalid||q.report.errors.length||gl.isContextLost()||q.report.triangles<8500)report.ok=false;
 if(step===0){
  step=1;q.visit(pocket?7:69,0);q.atlasUI.setTime('day');return
 }
 if(step===1){
  step=2;
  const button=document.getElementById('onFoot');button.click();return
 }
 if(step===2&&!q.foot.active){report.ok=false;report.message='No walking view'}
 clearInterval(timer);message(report)
},480)
"#;

pub fn run(root:&Path,home:String,check:bool,scene:usize,pocket:bool)->Result<(),Box<dyn std::error::Error>>{
 let dir=std::env::var_os("LOCALAPPDATA").map(std::path::PathBuf::from).unwrap_or_else(std::env::temp_dir).join("ChengduOnline").join("Profile");
 std::fs::create_dir_all(&dir)?;
 let mut context=WebContext::new(Some(dir));
 let events=EventLoopBuilder::<Signal>::with_user_event().build();
 let proxy=events.create_proxy();
 let rgba=include_bytes!(concat!(env!("OUT_DIR"),"/seal.rgba"));
 let size=if check{(1280.,772.)}else{(1412.,881.)};
 let window=WindowBuilder::new()
  .with_title(if pocket{"成都 Online   ·   灯下锦里"}else{"成都 Online   ·   三维城市模型"})
  .with_theme(Some(Theme::Dark))
  .with_min_inner_size(LogicalSize::new(386.,440.))
  .with_inner_size(LogicalSize::new(size.0,size.1))
  .with_window_icon(Some(Icon::from_rgba(rgba.to_vec(),64,64)?))
  .with_visible(!check).build(&events)?;
 let url=if check{format!("{home}?qa&aa=2&spot=0&hour=gold")}else{format!("{home}?spot={scene}")};
 let origin=home.clone();let select=home.clone();
 let mut builder=WebViewBuilder::new_with_web_context(&mut context)
  .with_url(url).with_background_color((27,32,36,255)).with_autoplay(false)
  .with_navigation_handler(move|u|u.starts_with(&origin)||u=="about:blank"||u.starts_with(&format!("blob:{origin}")))
  .with_new_window_req_handler(move|url,_features|{
   if !check&&(url.starts_with("https://")||url.starts_with(&select)){
    let _=open::that_detached(&url);
   }
   NewWindowResponse::Deny
  })
  .with_devtools(cfg!(debug_assertions)).with_default_context_menus(true)
  .with_initialization_script(START)
  .with_ipc_handler(move|msg|{
    let action=match msg.body().as_str(){
     "full"=>Signal::Fullscreen,
     "back"=>Signal::Back,
     s if check&&s.starts_with("result:")&&s.len()<256_000=>Signal::Checked(s[7..].to_owned()),
     _=>return
    };
    let _=proxy.send_event(action);
  });
 if check{
  builder=builder.with_initialization_script(DIAGNOSTIC).with_additional_browser_args("--disable-background-timer-throttling --disable-renderer-backgrounding --disable-backgrounding-occluded-windows");
 }
 let view=builder.build(&window)?;
 let report_file=root.join("checks/v2/desktop.json");
 if check{std::fs::create_dir_all(root.join("checks/v2"))?;}
 let deadline=Instant::now()+Duration::from_secs(112);
 events.run(move|event,_,flow|{
  let _keep_alive=(&view,&context);
  *flow=if check{ControlFlow::WaitUntil(deadline)}else{ControlFlow::Wait};
  if check&&Instant::now()>deadline{
   let _=std::fs::write(&report_file,json!({"ok":false,"message":"WebView2 startup timeout"}).to_string());
   *flow=ControlFlow::ExitWithCode(2);return
  }
  match event{
   Event::WindowEvent{event:WindowEvent::CloseRequested,..}=>*flow=ControlFlow::Exit,
   Event::UserEvent(Signal::Fullscreen)=>{
    if window.fullscreen().is_some(){window.set_fullscreen(None)}
    else{window.set_fullscreen(Some(Fullscreen::Borderless(None)))}
   },
   Event::UserEvent(Signal::Back)=>{if window.fullscreen().is_some(){window.set_fullscreen(None)}},
   Event::UserEvent(Signal::Checked(s))=>{
    let info=serde_json::from_str::<Value>(&s).unwrap_or_else(|_|json!({"ok":false}));
    let data=serde_json::to_vec_pretty(&info).unwrap();
    let passed=std::fs::write(&report_file,data).is_ok()&&info["ok"]==true;
    *flow=ControlFlow::ExitWithCode(if passed{0}else{1})
   },
   _=>{}
  }
 })
}
