// Procedural vehicle effects only. There is no audio context, device access,
// file request or autoplay until the player explicitly enables sound.
const {min,max,abs}=Math
const drives=[438,298,215,161,126,103]
const shifts=[8.35,12.62,17.8,23.85,29.34]
function wave(ctx,partials){
 const real=new Float32Array(partials.length+1),imag=new Float32Array(real.length)
 for(let i=1;i<real.length;i++)imag[i]=partials[i-1]
 return ctx.createPeriodicWave(real,imag)
}
function noise(ctx){
 const b=ctx.createBuffer(1,Math.round(ctx.sampleRate*1.77),ctx.sampleRate)
 const v=b.getChannelData(0)
 let seed=8531
 for(let i=0;i<v.length;i++){
  seed=(Math.imul(seed,1664525)+1013904223)>>>0
  v[i]=seed/2147483648-1
 }
 return b
}
const ease=(param,value,now,k=.079)=>param.setTargetAtTime(value,now,k)
function layer(ctx,destination,source,type,frequency,q,level){
 const filter=ctx.createBiquadFilter(),gain=ctx.createGain()
 filter.type=type;filter.frequency.value=frequency;filter.Q.value=q
 gain.gain.value=level
 source.connect(filter);filter.connect(gain);gain.connect(destination)
 return {source,frequency:filter.frequency,gain:gain.gain}
}
function burst(graph,frequency,from,duration,level){
 const {ctx,master,air}=graph
 const click=ctx.createBufferSource()
 click.buffer=air
 const tap=layer(ctx,master,click,'bandpass',frequency,.91,0)
 tap.gain.setValueAtTime(0,from)
 tap.gain.linearRampToValueAtTime(level,from+.007)
 tap.gain.exponentialRampToValueAtTime(.0001,from+duration)
 click.start(from,.21);click.stop(from+duration+.01)
}
function latch(graph){
 const t=graph.ctx.currentTime
 burst(graph,1270,t+.028,.081,.33)
 burst(graph,163,t+.071,.284,2.5)
 burst(graph,546,t+.086,.138,.48)
}
function voices(ctx){
 const master=ctx.createGain(),hp=ctx.createBiquadFilter()
 hp.type='highpass';hp.frequency.value=41;hp.Q.value=.46
 master.gain.value=0;master.connect(hp);hp.connect(ctx.destination)
 const motor=ctx.createOscillator()
 // Firing order harmonics are softened by a load-dependent low-pass filter.
 motor.setPeriodicWave(wave(ctx,[.59,1,.37,.67,.23,.294,.177,.213,.097,.041,.065]))
 motor.frequency.value=28
 const engine=layer(ctx,master,motor,'lowpass',365,.31,.102)
 const air=noise(ctx),flow=ctx.createBufferSource()
 flow.buffer=air;flow.loop=true
 const intake=layer(ctx,master,flow,'bandpass',269,.74,0)
 const tyre=layer(ctx,master,flow,'bandpass',549,.48,0)
 const brake=layer(ctx,master,flow,'bandpass',843,1.9,0)
 flow.start();motor.start()
 ease(master.gain,.205,ctx.currentTime,.023)
 return {ctx,master,engine,intake,tyre,brake,air,flow,motor,gear:0,last:-1,lastHorn:-1}
}

export class DriveSound{
 enabled=false
 bus=null
 constructor(failed){
  this.failed=failed
 }
 toggle(){
  if(this.enabled)this.stop(false)
  else{this.enabled=true;this.enter()}
 }
 // Enter from the sound button, or an explicit boarding gesture after opt-in.
 enter(){
  if(!this.enabled||this.bus||document.hidden)return
  try{
   const ctx=new AudioContext({latencyHint:'interactive'})
   const graph=this.bus=voices(ctx)
   ctx.resume().catch(()=>{if(this.bus===graph)this.unavailable()})
   latch(graph)
  }catch{this.unavailable()}
 }
 unavailable(){
  this.stop(false)
  this.failed()
 }
 stop(keep=true){
  if(!keep)this.enabled=false
  const bus=this.bus
  if(!bus)return
  this.bus=null
  const {ctx,master,flow,motor}=bus,t=ctx.currentTime
  if(ctx.state==='closed')return
  master.gain.cancelScheduledValues(t)
  ease(master.gain,0,t,.009)
  flow.stop(t+.057);motor.stop(t+.057)
  // Close only the old graph if the player has already boarded a new car.
  setTimeout(()=>{master.disconnect();ctx.close().catch(()=>{})},78)
 }
 horn(){
  const b=this.bus
  if(!b)return false
  const {ctx,master}=b,t=ctx.currentTime
  if(t-b.lastHorn<.378)return true
  b.lastHorn=t
  const stamp=wave(ctx,[1,.56,.21,.066])
  for(const f of [374,463]){
   const air=ctx.createOscillator(),amp=ctx.createGain()
   air.setPeriodicWave(stamp)
   air.frequency.setValueAtTime(f*.981,t)
   air.frequency.linearRampToValueAtTime(f,t+.023)
   air.frequency.linearRampToValueAtTime(f*.988,t+.218)
   amp.gain.setValueAtTime(0,t)
   amp.gain.linearRampToValueAtTime(.268,t+.023)
   amp.gain.setValueAtTime(.252,t+.148)
   amp.gain.exponentialRampToValueAtTime(.0001,t+.236)
   air.connect(amp);amp.connect(master)
   air.start(t);air.stop(t+.244)
  }
  return true
 }
 update(car,pedal,braking){
  const b=this.bus
  if(!b)return
  const t=b.ctx.currentTime
  if(t-b.last<.026)return
  b.last=t
  const v=abs(car.speed),reverse=car.speed<0
  while(b.gear<5&&v>shifts[b.gear])b.gear++
  while(b.gear>0&&v<shifts[b.gear-1]*.81)b.gear--
  const load=braking?0:max(0,min(1,abs(pedal)+Math.sign(car.speed)*car.pitch*1.5))
  const rpm=795+v*(reverse?409:drives[b.gear])+228*load
  const pace=min(1,v/24)
  ease(b.motor.frequency,rpm/30,t,.088)
  ease(b.engine.frequency,174+rpm*.164+load*415,t)
  if(v<.07&&load<.05)ease(b.engine.gain,.022,t,.91)
  else ease(b.engine.gain,.092+.114*pace+.241*load,t)
  ease(b.intake.frequency,159+rpm*.082,t)
  ease(b.intake.gain,.43*load+.059*pace,t)
  ease(b.tyre.frequency,265+min(421,v*19),t)
  ease(b.tyre.gain,(car.road?.535:.915)*Math.sqrt(pace),t)
  ease(b.brake.frequency,679+min(v*27,481),t)
  ease(b.brake.gain,braking?.443*min(1,v/6):0,t,.038)
 }
}
