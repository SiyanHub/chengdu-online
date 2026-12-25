// Submit the common city variants while the first tiles are arriving.
// Match vertex alpha, fog, target color space and directional shadows exactly.
import * as T from 'three'
import {mkFacade} from './facade.js'
import {applyLand} from './land.js'
import {config} from './render.js'
import {routeMaterial} from './pavement.js'

export function precache(renderer,scene,camera,pass,arch){
 const prev=renderer.getRenderTarget()
 const set=new T.Group(),geo=new T.BufferGeometry()
 geo.setAttribute('position',new T.Float32BufferAttribute(9,3))
 geo.setAttribute('uv',new T.Float32BufferAttribute(6,2))
 try{
  renderer.setRenderTarget(pass.enabled?pass.sceneRT:null)
  const land=new T.Mesh(geo,new T.MeshLambertMaterial({map:new T.Texture()}))
  set.add(land)
  applyLand(set,new T.Texture())
  const tinted=geo.clone()
  tinted.setAttribute('color',new T.Uint8BufferAttribute(12,4,true))
  const buildings=new T.Mesh(tinted,mkFacade(config,null))
  set.add(buildings)
  const road=new T.Mesh(tinted,new T.MeshLambertMaterial())
  routeMaterial(road)
  set.add(road)
  return Promise.all([renderer.compileAsync(set,camera,scene),renderer.compileAsync(arch.forms.object,camera,scene)]).catch(e=>console.warn('延后加载材质',e))
 }finally{renderer.setRenderTarget(prev)}
}