import {modelOf,carLengthScale,carWidthScale,paint} from './car.mjs'

export function roadCar(key,x,y,z,t,seed,pitch=0,roll=0){
 const model=modelOf(1,seed),lengthScale=carLengthScale(seed),widthScale=carWidthScale(lengthScale)
 return {key,x,y,z,t,seed,pitch,roll,model,lengthScale,widthScale,
  a:2.244*lengthScale,b:.938*widthScale,height:model===8?1.81:1.53,
  color:paint(model,seed),u:Math.cos(t),v:Math.sin(t)}
}

// Only hold records for nearby, actually drawn cars. Source IDs are stable
// across tile evictions, quality changes and banking between near/far LODs.
export class Garage{
 constructor(){
  this.nearby=new Map()
  this.moved=new Map()
  this.taken=null
 }
 begin(x,z){
  this.nearby.clear()
  this.x=x;this.z=z
 }
 hidden(key){return key===this.taken||this.moved.has(key)}
 observe(key,x,y,z,t,seed,pitch,roll){
  if((x-this.x)**2+(z-this.z)**2<99*99)this.nearby.set(key,roadCar(key,x,y,z,t,seed,pitch,roll))
 }
 take(key){
  const car=this.nearby.get(key)
  if(!car||this.taken!==null)return null
  this.nearby.delete(key)
  this.moved.delete(key)
  this.taken=key
  return {...car}
 }
 park(car){
  this.moved.set(car.key,{...car})
  if(this.taken===car.key)this.taken=null
 }
}
