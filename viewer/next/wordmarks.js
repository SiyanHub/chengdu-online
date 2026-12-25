import * as T from 'three'
import {env} from './atmosphere.js'
import {readType,Lettering} from './letters.mjs'
import {get} from './render.js'
export const fontFiles=async()=>Promise.all(['type','ink'].map(name=>get('/city/v2/'+name+'.bin').then(r=>r.arrayBuffer()).then(readType)))
export class Wordmarks extends Lettering{
 constructor(scene,fonts,limit,name){
  super(...fonts,limit)
  const mat=new T.MeshLambertMaterial({vertexColors:true})
  mat.onBeforeCompile=sh=>{
   Object.assign(sh.uniforms,env)
   sh.vertexShader='attribute float power;varying float vPower;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n vPower=power;')
   sh.fragmentShader='varying float vPower;uniform float uNight,uGold;\n'+sh.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
    totalEmissiveRadiance+=diffuseColor.rgb*vPower*(uNight*1.77+uGold*.32+.083);`)
  }
  this.mesh=new T.Mesh(this.geometry,mat)
  this.mesh.visible=false;this.mesh.frustumCulled=false;this.mesh.name=name
  this.mesh.castShadow=false;this.mesh.receiveShadow=true
  scene.add(this.mesh)
  this.write=this.add.bind(this)
 }
 flush(eye){this.mesh.visible=!!this.finish(eye)}
}
