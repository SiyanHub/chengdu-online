import {LinearFilter} from 'three'
import {sampleField} from './field-loader.mjs'
/* Fine ground materials, sampled only for the tiles near the observer. These
   distance fields are presentation layers. They never modify a source way. */
export class Grounds {
 constructor(tiles,sheet){this.tiles=tiles;this.sheet=sheet;this.cache=new Map;this.failed=new Set;this.waiting=new Set}
 get busy(){return this.waiting.size}
 update(aim,eye,range,on,moving){
  const {tiles,cache}=this
  const near=new Set()
  for(const [k,t] of tiles.tiles){
   if(!t.land||!this.sheet[k]?.[0])continue
   const u=t.land.userData.court, [x,n]=k.split('_').map(Number)
   const off=p=>Math.hypot(Math.max(0,Math.abs(p.x-x*4096)-2048),Math.max(0,Math.abs(p.z+n*4096)-2048))
   const show=on&&range<3200&&Math.min(off(aim),off(eye))<1710
   if(show){
    near.add(k)
    if(!cache.has(k)&&!this.waiting.has(k)&&!this.failed.has(k)&&!moving){
     this.waiting.add(k)
     sampleField('/city/v2/courts/'+k,tiles.cfg.fieldEncoding).then(tex=>{
      tex.minFilter=tex.magFilter=LinearFilter;tex.needsUpdate=true
      cache.set(k,tex)
     }).catch(e=>{console.warn(e);this.failed.add(k);this.tiles.errors.push('courts/'+k)})
      .finally(()=>{this.waiting.delete(k);this.tiles.update()})
    }
   }
   u.uCourt.value=show?cache.get(k)||null:null
   u.uCourtOn.value=show&&cache.has(k)?1:0
  }
  if(!moving)for(const [k,tex] of cache)if(!near.has(k)){
   tex.dispose();tex.image?.close?.();cache.delete(k)
  }
 }
}
export const greens=`
 uniform sampler2D uCourt;
 uniform float uCourtOn;
 float stepEdge(float r,float t,float fw){
  return 1.-smoothstep(t-fw,t+fw,r);
 }
 vec3 garden(vec3 base,vec2 q,vec2 coord,vec3 paint,vec3 paving,vec3 turf,float d){
  if(uCourtOn<.5||d>1640.)return base;
  vec3 v=texture2D(uCourt,coord).rgb;
  float groundLayer=(1.-smoothstep(1120.,1640.,d))*(1.-smoothstep(.006,.135,paint.r));
  float wall=(255.*v.r-49.)/11.;
  float path=(255.*v.b-105.)/29.;
  float w=max(.045,min(1.32,.52*fwidth(wall)));
  float s=max(.054,min(1.,.54*fwidth(path)));
  float fade=smoothstep(.64,1.,v.r);
  float fill=smoothstep(.68,.96,paint.g);
  float slabArea=1.-smoothstep(1.42,2.18,wall);
  float road=stepEdge(path,0.,s);
  // Around hardstanding the apron reaches the planted border. Preserve
  // mapped open space and paths close to their original dimensions.
  float apron=2.417-.744*smoothstep(.394,.684,v.g)-.196*smoothstep(.36,.72,paint.g);
  float court=stepEdge(wall,apron,w);
  float lip=stepEdge(wall,apron+.108,w)-stepEdge(wall,apron-.043,w);
  float wet=stepEdge(wall,.214,w);
  float gap=stepEdge(wall,.47,w)-stepEdge(wall,.33,w);
  float wgrain=grain2(q*.103)*.6+grain2(q*.601)*.21+grain2(q*.0175)*.19;
  float almost=stepEdge(path,.12,s);
  float shade=smoothstep(.012,.5,paving.g);
  float rough=smoothstep(.041,.33,turf.g);
  vec2 brick=mat2(.871,.491,-.491,.871)*q;
  vec2 bsize=brick/vec2(.472,.31);
  bsize.x+=mod(floor(bsize.y),2.)*.5;
  vec2 rep=abs(fract(bsize+.5)-.5);
  float slots=1.-smoothstep(.009,.026+min(.134,.52*length(fwidth(q))),min(rep.x,rep.y));
  slots*=1.-smoothstep(.09,.58,length(fwidth(q)));
  float tile=grain2(floor(bsize)*3.77);
  vec3 stone=mix(vec3(.222,.218,.197),vec3(.398,.392,.363),shade);
  stone*=.73+.34*wgrain+.16*tile;
  stone*=1.-.33*slots;
  vec3 grass=mix(vec3(.052,.092,.041),vec3(.127,.183,.079),rough);
  grass*=.72+.53*wgrain+.26*grain2(q*.33);
  // Distinct planting edges from crown coverage and the second ground class.
  float greenery=max(v.g-.464+.16*(wgrain-.5),-.9);
  float eps=min(.17,.047+.65*fwidth(greenery));
  float bed=smoothstep(-eps,eps,greenery)*(1.-fade);
  bed*=1.-smoothstep(.59,.87,paint.g);
  float soil=1.-smoothstep(.061,.21,abs(greenery));
  vec3 edgeC=mix(grass*vec3(.64,.61,.59),grass,1.-soil);
  vec3 c=mix(base,edgeC,bed);
  float moss=1.-smoothstep(.0,.25,abs(path-.36));
  c*=1.-.14*moss*(1.-road);
  vec3 warm=stone*vec3(.905,.913,.941);
  c=mix(c,warm,(.94-.23*fill)*court);
  c=mix(c,vec3(.47,.458,.42),.78*lip);
  c*=1.-.45*gap;
  c=mix(c,stone*vec3(1.02,1.,.96),.956*almost);
  c=mix(c,vec3(.435,.415,.368),.714*max(0.,stepEdge(path,.21,s)-road));
  float occ=1.-smoothstep(-.4,3.53,wall);
  c*=1.-.197*occ-.19*wet;
  return mix(base,c,groundLayer);
 }`
