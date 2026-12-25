"""Infer a conservative architectural family. Pediments, finishes and styles are not survey facts."""
from buildings import *
import zlib
import edition, grain
from PIL import ImageColor
def pigment(t,k):
 color=t.get(k,'')
 if not color:return
 try:return ImageColor.getrgb(color.replace(' ','').replace('_',''))
 except ValueError:return

RES={'apartments','house','residential','detached','bungalow','semidetached_house','terrace','dormitory','cbResidential'}
FACTORY={'industrial','cbIndustrial','warehouse','hangar','factory','farm_auxiliary','barn','garage','garages'}
GLASS={'cbCommercial','office','commercial','hotel'}
PARKS={'shrine','temple','pagoda','monastery','pavilion','chapel','castle'}
LOW={'detached','house','bungalow','semidetached_house','terrace'}
OPEN={'shed','roof','tent','greenhouse','grandstand','stadium','service','transformer_tower','water_tower','ruins','bunker','carport','bridge','construction'}
IFS={'w653498822','w653498823','w653498824','w653498825'}
TWINS={'w475895964','w475895965'}
GLOBAL={'r9109042','r19265450','r19265451','r19265449'}
special=IFS|TWINS|GLOBAL
# sRGB. Tone variations on related residential blocks are correlated, not recolored by floor.
pal={
 0:((188,186,173),(173,178,171)), # structural parts, sheds
 1:((214,207,179),(224,217,203),(198,186,161),(216,211,200),(208,203,192),(194,181,163)), # house
 2:((185,151,124),(194,182,152),(184,173,161),(171,158,141),(190,189,173),(204,183,165),(178,169,154)), # walkup
 3:((204,190,161),(195,181,166),(188,181,170),(193,191,175),(181,180,176),(210,204,189),(177,177,164)), # apartment
 4:((94,133,154),(100,125,146),(103,142,157),(116,130,140),(80,112,138),(128,147,154)), # offices
 5:((177,185,187),(187,190,187),(193,189,171),(155,170,177)),
 6:((151,67,42),(167,95,64),(193,178,157),(192,184,167)),
 7:((197,184,166),(184,171,153),(178,138,112),(200,201,191),(182,185,176)),
 8:((191,180,163),(189,178,170),(198,199,189),(172,159,145)),
 9:((128,156,170),),10:((89,130,153),),11:((106,149,168),)
}
ceramic=((84,87,86),(104,104,99),(117,117,107),(124,101,86),(127,99,84),(96,101,100))
sheet=((100,135,153),(92,129,159),(158,170,166),(157,176,187),(116,140,153))
flat=((159,157,141),(152,149,139),(145,145,138),(163,161,152),(174,173,158),(161,156,145))
def family(oid,title,h,mn,kind,level,attr,area,epoch,usage,centre,x,n,traditional):
 if oid in TWINS:return 9
 if oid in IFS:return 10
 if oid in GLOBAL:return 11
 if h-mn<=2.9 or kind in OPEN or attr.get('_parent')=='w1346091164':return 0
 if kind in PARKS or traditional:return 6
 if kind in FACTORY:return 5
 resident=kind in RES or (kind=='yes' and usage=='Residence')
 if resident:
  if h>25 or level>8:return 3
  if (kind in LOW and h<15) or (h<12.8 and (area<250 or not centre)):return 1
  return 2
 if attr.get('building:material')=='glass':return 4
 if kind in GLASS and h>26:return 4
 if kind in ('yes','civic','public','retail') and h>72 and ('住宅' not in title and '公寓' not in title):return 4
 if kind in ('yes','retail') and (('酒店' in title or '大厦' in title or '写字楼' in title or usage in ('Office','Business')) and h>36):return 4
 if kind=='yes' and (level>=10 or h>32 or '幢' in title or '公寓' in title):return 3 if h>25 else 2
 if kind in GLASS or kind=='retail' or '商场' in title:return 8
 if kind=='yes' and area<400:return 1 if h<12 else 2
 return 7
def design(key,rows):
 m=len(rows)
 colors=np.empty((m,2,3),'u1');profiles=np.zeros((m,4),'u1')
 levels=np.empty(m,'f4');top=np.empty(m,'f4');rise=np.zeros(m,'f4')
 links=data('links/'+key) if Path('cache/links/'+key+'.pkl').is_file() else {}
 areas=s.area([r[0] for r in rows])
 context=edition.contents(key,rows)
 density,groupFields=grain.context([r[8] for r in rows])
 stylist=np.zeros(m,'u1')
 ids={}
 for j,(g,oid,title,h,mn,src,lvl,kind,anchor,t) in enumerate(rows):
  a=areas[j];x,n=anchor
  cm=links.get(oid)
  era=(int(cm[4]) if cm and cm[4] and cm[4].isdigit() else 2020 if cm and cm[4]=='AF2018' else 0)
  area_tag=cm[3] if cm and cm[5]>=.55 else ''
  centre=x*x+(n+1800)**2 < 156000000
  # Low-rise historic fabric around alley and temple courtyards; footprints are retained.
  heritage=mn==0 and h<16.5 and a<1250 and (
   (-1427<x<-850 and 533<n<865) or (-1860<x<-1390 and -1490<n<-1020) or
   (1730<x<2020 and -476<n<-210 and h<14) or ('寺' in title and h<=13.5))
  mode=family(oid,title,h,mn,kind,lvl,t,a,era,area_tag,centre,x,n,heritage)
  estate=context[j]
  mode=edition.revise(mode,oid,title,t,kind,h,mn,a,lvl,estate,area_tag,heritage,era)
  mode=t.get('_mode',mode)
  stylist[j]=t.get('_form',edition.category(h,mode,kind,t,title,estate,a))
  group=edition.grouping(estate,n,x,mode,h,t)
  block=zlib.crc32(f'{math.floor(x/154)}:{math.floor(n/154)}:{mode}'.encode())
  seed=zlib.crc32(oid.encode())
  if group is not None:block=group
  if '长城园' in title:block=5
  if not cm and mode==2 and h<17 and centre and (seed>>6)%10<3:epoch=1
  else:epoch=0 if not era else 1 if era<1999 else 2 if era<2010 else 3
  # No claim of known roof shape where not tagged. Only infer on short, simple footprints.
  epoch=t.get('_epoch',epoch)
  stylist[j]=edition.lowrise(mode,stylist[j],t,kind,title,estate,h,a,x,n,block,seed,era,epoch,density[j],groupFields)
  stylist[j]=edition.compound(stylist[j],oid,mode,estate,h)
  tag=t.get('roof:shape','')
  if tag in ('hipped','pyramidal','half-hipped'):pitch=1
  elif tag in ('gabled','gable'):pitch=2
  elif tag or mn or t.get('_parent') or h<3.5 or a<22:pitch=0
  elif stylist[j]==18:pitch=2
  elif mode==6:pitch=1
  elif mode==1 and a<680 and h<14 and (not centre or epoch==1 or seed%5<2):pitch=1 if (block>>3)%3!=1 else 2
  elif mode==2 and h<=20 and (epoch==1 and (block%3==0 or not centre)):pitch=1
  elif mode==5 and h<19 and a>102 and a<12000:pitch=3
  else:pitch=0
  palette=pal.get(mode,pal[7])
  wall=palette[(block+(1 if seed%9==0 else 0))%len(palette)]
  roof=flat[(seed>>7)%len(flat)]
  if mode==5:roof=sheet[(block>>8)%len(sheet)]
  if pitch and pitch!=3:roof=ceramic[(block>>7)%len(ceramic)]
  if mode==6:roof=(76,79,78)
  if mode==4 or mode>8:roof=(144,151,152)
  if oid=='w430060724':wall=(196,186,175);roof=(135,147,133)
  if oid in IFS:wall=(92,129,149)
  if oid=='w653498822':wall=(108,125,136)
  if oid in GLOBAL:roof=(169,189,198) if oid!='r9109042' else (221,224,219)
  if t.get('_parent')=='w1346091164':
   wall=roof=(234,228,210)
   if t.get('building:colour')=='red' or (h>245 and int(h//13)%2):wall=roof=(193,58,35)
   elif 204<h<230:wall=(109,150,165)
  wall,roof=edition.palette(stylist[j],block,seed,wall,roof,pitch)
  if t.get('building:material')=='brick':wall=(172,122,91)
  if t.get('building:material') in ('mirror','glass'):wall=(97,138,151)
  if mode==2 and a>500 and era and era<=2000 and seed%5==0:wall=(170,115,89)
  if mode==2 and centre and seed%13==0:roof=(125,100,85)
  # Map tokens such as "yellow" are nominal hues. Temper saturated web
  # primaries to a plausible architectural palette, not monitor primaries.
  def named_colour(key,base):
   value=pigment(t,key)
   if not value:return base
   color=value[:3]
   sat=(max(color)-min(color))/255.
   amount=(.821 if str(t[key]).startswith('#') else .654)-.264*sat
   return tuple(round(v*amount+(1-amount)*b) for v,b in zip(color,base))
  wall=named_colour('building:colour',wall)
  roof=named_colour('roof:colour',roof)
  if t.get('_sample'):
   wall=pigment(t,'building:colour') or wall
   roof=pigment(t,'roof:colour') or roof
  colors[j,0]=wall;colors[j,1]=roof
  storey=3.05 if mode in (1,2,3) else 4.05 if mode in (4,8,9,10,11) else 5.2 if mode==5 else 3.45
  f=lvl if lvl and 2.4<=h/lvl<=6.5 else max(1,round((h-(1.6 if pitch else 0))/storey))
  if stylist[j]==18 and not lvl and 6.44<=h<11.56:f=2
  if oid=='w430060724':f=7
  levels[j]=f;top[j]=h
  profiles[j]=(mode,epoch,pitch,(block if group is not None else block^((seed&7)<<4))&255)
  if cm:ids[oid]=cm
 return dict(color=colors,levels=levels,height=top,rise=rise,attrs=profiles,pitch=profiles[:,2],facts=ids,forms=stylist)

