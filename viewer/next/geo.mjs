import {project} from './engine.mjs'
// Local Transverse Mercator on WGS84. Series evaluated only within Chengdu.
const r=Math.PI/180,a=6378137,f=1/298.257223563,e=f*(2-f),e2=e*e,e3=e2*e,ep=e/(1-e);
const meridian=t=>a*((1-e/4-3*e2/64-5*e3/256)*t-(3*e/8+3*e2/32+45*e3/1024)*Math.sin(2*t)
 +(15*e2/256+45*e3/1024)*Math.sin(4*t)-35*e3/3072*Math.sin(6*t));
export function local(lon,lat,[lo,la]){
 const answer=project(false,lon,lat,[lo,la]);if(answer)return answer
 const p=lat*r,A=(lon-lo)*r*Math.cos(p),N=a/Math.sqrt(1-e*Math.sin(p)**2);
 const T=Math.tan(p)**2,C=ep*Math.cos(p)**2;
 return [N*(A+(1-T+C)*A**3/6+(5-18*T+T*T+72*C-58*ep)*A**5/120),
  meridian(p)-meridian(la*r)+N*Math.tan(p)*(A*A/2+(5-T+9*C+4*C*C)*A**4/24+(61-58*T+T*T+600*C-330*ep)*A**6/720)]
}
export function wgs(x,y,origin){
 const answer=project(true,x,y,origin);if(answer)return answer
 let lon=origin[0],lat=origin[1];
 for(let i=0;i<6;i++){
  const [u,v]=local(lon,lat,origin);
  lon+=(x-u)/(111320*Math.cos(lat*r));lat+=(y-v)/110900
 }
 return [lon,lat]
}
