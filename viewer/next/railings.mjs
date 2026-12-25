// Architectural laminated glass. Renders after the opaque facade. The windows
// behind it, drying racks and vegetation therefore remain visible on approach.
import * as T from 'three'
import {env,envGLSL} from './atmosphere.js'
export function railings(parent,limit){
 const material=new T.MeshBasicMaterial({transparent:true,opacity:.318,depthWrite:false,side:T.FrontSide})
 material.onBeforeCompile=sh=>{
  Object.assign(sh.uniforms,env)
  const fields='varying vec3 worldRail,normalRail;varying vec2 uvRail,extentRail;\n'
  sh.vertexShader=fields+sh.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
    worldRail=(instanceMatrix*vec4(position,1.)).xyz;
    normalRail=normalize(mat3(instanceMatrix)*normal);
    uvRail=uv;extentRail=vec2(length(instanceMatrix[0].xyz),instanceMatrix[1].y);
  `)
  sh.fragmentShader=fields+envGLSL+sh.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
    vec3 eyeDir=normalize(worldRail-cameraPosition);
    vec3 n0=normalize(normalRail);
    vec3 reflected=reflect(eyeDir,n0);
    vec3 panorama=dome(normalize(vec3(reflected.x,max(.09,reflected.y+.018),reflected.z)));
    float light=smoothstep(-.153,.241,reflected.y)*.72+.236;
    float angle=pow(1.-clamp(-dot(eyeDir,n0),0.,1.),3.);
    float phase=fract(.57*uvRail.x+worldRail.y*.297);
    float sheen=.11*(1.-smoothstep(0.,.299,abs(phase-.7)));
    vec2 w=min(uvRail,1.-uvRail)*extentRail;
    float blue=1.-smoothstep(.008,.029,min(w.x,w.y));
    float flash=pow(max(0.,dot(normalize(reflected),normalize(uSun))),378.);
    vec3 body=diffuseColor.rgb*(.182+.158*light)*vec3(.86,.969,1.05);
    vec3 color=body*(1.-.702*uNight)+panorama*light*(.241+angle*.46+sheen);
    color=mix(color,vec3(.019,.113,.103)*(1.-uNight*.76),blue*.637);
    diffuseColor.rgb=color+.672*(1.-uNight)*flash;
    diffuseColor.a=.298+.513*angle+.091*blue;
  `)
 }
 const glass=new T.InstancedMesh(new T.BoxGeometry(),material,limit)
 glass.instanceMatrix.setUsage(T.DynamicDrawUsage)
 glass.instanceColor=new T.InstancedBufferAttribute(new Float32Array(limit*3),3).setUsage(T.DynamicDrawUsage)
 glass.frustumCulled=false;glass.castShadow=false;glass.count=0
 glass.name='住宅阳台 · 夹层玻璃'
 parent.add(glass)
 return glass
}
export function updateGlass(glass){
 glass.visible=!!glass.count
 if(glass.count)for(const a of [glass.instanceMatrix,glass.instanceColor]){
  a.clearUpdateRanges();a.addUpdateRange(0,glass.count*a.itemSize);a.needsUpdate=true
 }
}
