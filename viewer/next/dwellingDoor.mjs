/* No private routes or interior. The only position available here is the
 * precomputed exterior landing from the city porch layer. */
import {steps} from './level.mjs'
import {allow,regular} from './dwelling.mjs'
const trim=0xbdb39a,brass=0xc3a979,lamp=0xffe5ac,coal=0x313b3b
const paint=[0x31625d,0x365762,0x39525d,0x854b37,0x48504c]
export const enamel=h=>paint[(Math.floor(h.seed/7)+h.seed)%paint.length]
const stone=[0xb2a28c,0xadac9e,0xb1b1a5,0xb1a391],grey=[0x393937,0x3f5055,0x604e43]
export function slimLobby(h,e,at,mark,lod,door,pavement,fd,nameplate,d){
 if(!d||!regular(h)||Math.abs(door.grade)>.196||Math.abs(door.y-pavement)>.221)return
 const p=h.porch,{x,w,clear,cx,cz,ux:u,uz:v}=p
 if(w<1.926||clear<1.06||e.vendors?.length||h.fronts?.some(a=>a[3]==='entry'))return
 const landing=Math.max(pavement+.043,door.y-.024,door.left+.024,door.right+.024)
 const underside=h.base+fd-.121
 const H=underside-landing
 // A porch up against a raised pavement cannot carry the regular canopy.
 // Keep it within the first floor and let the floor slab cover the entry.
 if(H<1.842||H>2.142||landing<h.base-.17||!allow(d.b,46))return
 const bay=Math.min(1.936,w-.701),outer=(w-bay)*.5,body=grey[h.seed%3]
 const cap=stone[h.seed%4],frame=0x514d43
 const y=(underside+landing)*.5
 const low=Math.min(landing-.107,door.left-.17,door.right-.17,pavement-.167)
 const near=lod>2
 at(x,(underside+low)*.5,.058,w+.181,underside-low,.177,cap,67)
 at(x,y,.193,bay,H,.112,0x34464a,36)
 at(x,underside-.038,.324,w+.112,.082,.589,body,62)
 at(x,underside-.079,.511,bay-.033,.024,.044,lamp,1)
 at(x,landing+.079,.25,bay,.159,.107,body,62)
 at(x,y,.273,.056,H,.12,body,62)
 for(const s of [-1,1]){
  const u=x+s*(bay+outer)*.5
  at(u,y,.186,outer+.022,H,.354,cap,67)
  at(x+s*(bay*.5+.018),y,.321,.087,H,.152,body,62)
  at(u,landing+.164,.221,outer+.029,.339,.369,body,61)
  if(!near)continue
  at(x+s*.126,landing+.946,.338,.041,.722,.058,brass,62)
  for(const h of [.663,1.229])at(x+s*.126,landing+h,.288,.041,.049,.122,brass,62)
  at(x+s*(bay*.5-.083),y,.251,.038,H-.042,.092,body,62)
  at(x+s*bay*.25,landing+.601,.27,bay*.5-.058,.032,.052,trim,62)
  at(u,landing+.987,.373,.107,.126,.065,coal,62)
  at(u,landing+.987,.414,.069,.013,.029,lamp,5)
  at(u,underside-.121,.383,outer*.77,.071,.064,frame,62)
  at(u,underside-.121,.421,outer*.63,.029,.024,lamp,1)
 }
 steps(h,e,at,x,landing,w+.126,.01,Math.min(1.02,clear-.052),0x988e79,near)
 if(near&&h.label&&outer>.33)nameplate(h,e,at,mark,x-(bay+outer)*.5,landing+1.421,.374,outer-.023,.316,true)
 if(near&&mark?.lamp)mark.lamp(cx-v*.481,underside-.147,cz+u*.481,w,u,v,1,.216)
}
// Renewed stone liners and replacement metal leaves share the dimensions
// of the selected existing entrance, including the public clearance.
export function portal(a){
 const {d,h,at,x,w,front,hd,depth,base,transom,span,height,elder,trimW}=a
 if(!d||w<2.01||height<2.086||depth<.923||Math.hypot(d.along-x,d.delta)>18.5*d.near||!allow(d.b,23))return
 const s=h.seed,cen=base+height*.5,face=front+.076
 const finish=elder?enamel(h):grey[s%grey.length]
 const course=elder?s%3===0?0xb5c2b1:0xddd2b4:stone[s%4]
 const cap=elder?0xa0997d:0x847961
 const panel=elder?.173:.215
 const lip=depth+.147
 const beam=elder?.123:.071
 // A small sloped drip edge, soffit light and two returns on the wall.
 at(x,hd+.072,lip,trimW+.018,beam,.094,finish,62)
 at(x,hd+.14,lip-.026,trimW+.069,.047,.176,course,61,0,-.013)
 at(x,hd-.112,depth*.783,span*.589,.079,.141,coal,62)
 at(x,hd-.151,depth*.791,span*.553,.031,.117,lamp,1)
 at(x,base+.017,.48,span+.216,.049,.61,cap,61)
 at(x,base+.042,.76,span+.242,.017,.047,brass,62)
 at(x,base+.041,.497,span+.196,.015,.088,finish,62)
 for(const side of [-1,1]){
  const u=x+side*(.5*w+.056)
  at(u,cen,face*.51,panel,height+.025,face+.085,course,67)
  at(u,base+.231,face*.54,panel+.04,.472,face+.103,finish,61)
  at(u,base+.48,face*.51,panel+.029,.051,face+.154,cap,62)
  at(u,hd-.161,face*.583,panel+.048,.259,face+.184,course,67)
  at(u+side*.034,cen+.132,face+.049,.029,height-.632,.051,finish,62)
  // Vertical weather seal and kick panels sit in front of both leaves.
  const leaf=x+side*span*.249
  if(elder){
   at(leaf,base+.437,.352,span*.446,.469,.043,finish,65)
   at(leaf,base+.191,.352,span*.452,.039,.052,0x8e866f,62)
   at(leaf,base+.706,.345,span*.469,.044,.052,finish,62)
  }else{
   at(leaf,base+.156,.316,span*.451,.159,.049,finish,62)
   at(leaf,base+.26,.309,span*.461,.046,.037,brass,62)
   at(leaf,transom-.177,.257,span*.45,.028,.043,trim,62)
  }
 }
}
