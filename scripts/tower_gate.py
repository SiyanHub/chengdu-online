"""Test and prepare a reversible, restricted correction for missing residential heights.

This is a one-way residual check. The two spatial models share imagery. Their
scores are useful for screening only, and are not independent probabilities.
Explicit mapped heights, storeys, manual edits and neighbour estimates take
precedence upstream and at installation. The archived prior remains available.
"""
from base import *
from dataclasses import dataclass
import argparse
from tower_fit import estimate_high

@dataclass
class Sample:
 ids: np.ndarray
 xy: np.ndarray
 x: np.ndarray
 shape: np.ndarray
 cover: np.ndarray
 prior: np.ndarray
 kind: np.ndarray
 role: np.ndarray
 zone: np.ndarray
 prediction: np.ndarray
 vision: np.ndarray
 allowed: np.ndarray

def fix(sample):
 a=sample
 X=a.x
 old=a.prior
 primary=np.isin(a.kind,['apartments','residential'])
 secondary=a.kind=='cbResidential'
 inside=a.role=='residential'
 trusted=(primary&(inside|(a.role=='')))|(secondary&inside)
 area,width,nearest,relief=X[:,0],X[:,1],X[:,30],X[:,17]
 short,long,aspect,fill=a.shape[:,:4].T
 p=a.prediction[:,0];q=a.vision[:,6:].sum(1)
 raw=estimate_high(a.prediction)
 # Reject narrow annexes, small ancillary buildings, very long strip malls,
 # large podiums, steep sites and poorly aligned surface classifications.
 scale=(area>=315.)&(area<=2960.)&(width>6.8)&(short>=14.25)&(long<119.)&(aspect<4.6)&(fill>=.36)
 scale&=(relief<17.5)&(nearest>=np.maximum(np.sqrt(area)*.39,13.))
 scale&=(a.cover>=np.where(secondary,.56,.4))
 # CNBH max inside 70 m can be affected by an adjacent block. Use the
 # central median, a footprint height, or positive DSM contrast instead.
 signal=(X[:,10]>=20.5)|(X[:,26]>=32.)|(X[:,20]>=23.)
 eligible=a.allowed&trusted&scale&signal&(old>=11.8)&(old<93.)
 # Moderate support suffices for traced apartments, stronger agreement for
 # inferred uses. Unclassified or explicitly different uses never qualify.
 high=((p>=.73)&(q>=.42))|((p>=.9)&(q>=.24))
 high=np.where(secondary,(p>=.92)&(q>=.60),high)
 high&=(old>=21.)|((p>=.83)&(q>=.59))
 high&=(raw>=52.)
 weight=np.clip(.69+.73*(p-.68)+.063*(q-.58)-.08*secondary,.66,.935)
 # Limit each unverified lift. Low original measurements get substantially
 # smaller corrections. Never increase an already stronger prior.
 step=np.minimum(np.where(secondary,36.,42.),old*1.17+11.)
 value=np.floor(np.minimum.reduce([old+(raw-old)*weight,old+step,np.full(len(p),99.)])*10.)*.1
 selected=eligible&high&(value>=old+6.)
 return np.where(selected,value,old),selected,eligible

def roles(zones):
 book=read('city/v2/precinct/guide.json')
 return np.array([book[z][1] if z else '' for z in zones])

def validation_sets():
 ids,X,xy,t,raw,fold,names=data('shadow_train')
 pairs,Z,meta=data('shadow_paired')
 pred,alt=data('tower_oof')
 ref=data('tower_replay')
 cover,support=data('tower_support')
 vision=np.load('cache/optical/oof.npy')
 zones=ref['zones']
 osm=Sample(ids,xy,X,X[:,37:45],cover,ref['old'],ref['kind'],roles(zones),zones,pred,vision,np.isfinite(ref['old']))
 yield 'osm',osm,t,fold,{}
 # Original boundary membership is reused for the alternative trace only.
 # Its sensor patch and old regressor were replayed at the alternate centre.
 kind=np.where(meta[:,5]>0,'cbResidential','other')
 zone=zones[pairs]
 alt_data=Sample(ids[pairs],ref['points'],Z,Z[:,37:45],support,ref['paired'],kind,roles(zone),zone,alt,ref['scores'],np.isfinite(ref['paired']))
 yield 'alternate_cbmf',alt_data,t[pairs],fold[pairs],dict(iou_at_least_06=meta[:,0]>=.6,offset_under_6m=meta[:,3]<6.,osm_also_home=np.isin(ref['kind'][pairs],['apartments','residential']))

def deployment():
 keys,ids,xy,_,pred,X,old_rows,vision=data('tower_city')
 ordered,rows,shape=data('tower_inventory')
 assert np.array_equal(ordered,ids)
 prior=np.array([p[0] if p else np.nan for p in rows])
 kind=np.array([p[2] if p else '' for p in rows])
 zones=np.array([p[5] if p else 0 for p in rows])
 # Reject changed footprint joins, parts or later clips. A match to the
 # score by serial number alone is insufficient.
 allowed=np.array([p is not None and p[6] and p[7]<.51 and abs(1-p[8])<.025 for p in rows])
 for i,(p,(before,z)) in enumerate(zip(rows,old_rows)):
  if not allowed[i]:continue
  allowed[i]=bool(before and not before[4] and not before[6] and not before[12] and p[1]==before[5] and abs(p[0]-before[3])<=.02 and p[5]==z)
 exceptions=read('research/towers_exclusions.json')
 allowed&=~np.isin(ids,list(exceptions))
 sample=Sample(ids,xy,X,shape[:,:8],shape[:,9],prior,kind,roles(zones),zones,pred,vision,allowed)
 return sample,keys,rows

def summarize(base,new,y):
 if not len(base):return dict(rows=0)
 e0=np.abs(base-y);e1=np.abs(new-y)
 def summary(pred,err):
  return dict(mean_m=float(pred.mean()),mae_m=float(err.mean()),median_abs_m=float(np.median(err)),
              p90_abs_m=float(np.percentile(err,90)),within_5m_pct=float(100*np.mean(err<=5)),
              mean_relative_pct=float(np.mean(err/np.maximum(y,5))*100),
              abs_over_35m=int(np.sum(err>35)),lower_as_tall=int(np.sum((y<23)&(pred>=50))),tall_as_lower=int(np.sum((y>=50)&(pred<23))))
 return dict(rows=len(base),mean_reference_m=float(y.mean()),prior=summary(base,e0),model=summary(new,e1),closer=int(np.sum(e1<e0)),further=int(np.sum(e1>e0)),worse_by_over_15m=int(np.sum(e1>e0+15)))

def rounded(d,dec=3):
 if isinstance(d,dict):return {k:rounded(v,dec) for k,v in d.items()}
 if isinstance(d,(list,tuple)):return [rounded(x,dec) for x in d]
 if isinstance(d,(float,np.floating)):return round(float(d),dec)
 if isinstance(d,np.integer):return int(d)
 return d

def verification():
 reports={}
 for label,s,t,fold,extra in validation_sets():
  new,selected,eligible=fix(s)
  old=s.prior;y=t[:,0];src=t[:,1]
  urban=s.x[:,8]
  x,n=s.xy.T
  ne=(np.abs(x-20480)<6200)&(np.abs(n-24576)<5400)
  low_prefix=np.char.startswith(s.ids,'w778')|np.char.startswith(s.ids,'w779')
  repeated=np.isin(y,[24.,99.])&(src==2)
  mask={'all':np.ones(len(t),bool),'metres':src==2,'level_derived':src==1,'osm_home':t[:,2]==1,
   'untagged_use':t[:,2]==0,'mapped_residential_area':s.role=='residential',
   'origin_under_14km':urban<14000,'origin_over_30km':urban>=30000,
   'below_23m':y<23,'23m_to_50m':(y>=23)&(y<50),'50m_and_over':y>=50,'over_90m':y>=90,
   'below_25m_prior':old<25,'over_60m_prior':old>=60,'cbmf_in_region':np.isfinite(s.x[:,26]),
   'northeast_window':ne,'prefix_w778_w779':low_prefix,'exact_24_or_99m_tags':repeated,
   'exclude_northeast_and_prefixes':~(ne|low_prefix),
   'exclude_northeast_prefixes_and_repeats':~(ne|low_prefix|repeated),**extra}
  mask.update({'fold_'+str(f):fold==f for f in range(5)})
  def compare(which):
   return {k:summarize(old[q&which],new[q&which],y[q&which]) for k,q in mask.items()}
  known=np.isfinite(old)
  report=dict(rows=len(t),no_prior=int(np.sum(~known)),all=compare(known),screened=compare(eligible),changed=compare(selected))
  reports[label]=report
  for group in ['all','metres','level_derived','below_23m','23m_to_50m','50m_and_over','exclude_northeast_and_prefixes','northeast_window','prefix_w778_w779','fold_0','fold_1','fold_2','fold_3','fold_4']:
   a=report['changed'][group]
   if a['rows']:print(label,group,a['rows'],*[round(a[k]['mae_m'],2)for k in ('prior','model')],a['closer'],a['further'],a['worse_by_over_15m'])
 return reports

def local_evidence(c,rows,selected,values,book):
 # Project-level supporting evidence is an independent editorial step,
 # excluded from model validation. Match a reviewed ID inside its mapped
 # boundary, and suppress other, unreviewed polygons in the same zone.
 reviews=read('research/towers_review.json')
 source_ids=np.array([book[z][0] if z else '' for z in c.zone])
 scores=estimate_high(c.prediction)
 result=values.copy()
 notes={}
 records={}
 for key,facts in reviews.items():
  zone=source_ids==key;rule=facts['rule']
  assert rule in ('hold','project','range','cap')
  assert zone.any() and book[c.zone[np.flatnonzero(zone)[0]]][2]==facts['name'],key
  samples=np.isin(c.ids,facts['members'])
  assert not (samples&~zone).any(),(key,c.ids[samples&~zone])
  result[zone]=c.prior[zone]
  allowed=zone&samples&c.allowed&(c.cover>=facts['mincover'])&(c.kind=='apartments')&(c.x[:,0]>=300)&(c.x[:,0]<=1880)
  if rule!='project':allowed&=selected
  corrected=[]
  if rule!='hold':
   low,high=[v*3.05 for v in facts['levels']]
   for i in np.flatnonzero(allowed):
    prior=c.prior[i]
    # Published arms of a project do not supply unit-specific heights.
    # Retain variation from the morphology estimate within the stated band.
    target=np.clip(.48*scores[i]+.26*(low+high),low,high)
    if rule=='cap':target=min(target,values[i])
    elif rule=='range':
     # Individual examples only. Shrink without forcing the floor range on
     # every member. Limit the extra increment vs the screened proposal.
     target=min(.55*scores[i]+.45*target,values[i]+19.,prior+56.,106.)
    if not np.isfinite(target) or target<prior+3.:continue
    result[i]=round(float(target),1)
    notes[i]=facts['note']
    corrected.append(str(c.ids[i]))
  records[key]=dict(name=facts['name'],rule=rule,total=int(zone.sum()),model=int(np.sum(zone&selected)),used=len(corrected),ids=corrected)
 return result,notes,records

def prepare():
 c,k,rows=deployment()
 values,selected,eligible=fix(c)
 book=read('city/v2/precinct/guide.json')
 new,notes,local=local_evidence(c,rows,selected,values,book)
 use=new>c.prior
 assert (c.allowed[use]).all()
 assert np.all(new[use]<=106.) and np.all(new[use]>c.prior[use])
 assert not np.any(use&~np.isin(c.kind,['apartments','residential','cbResidential']))
 assert np.all(c.role[use&(c.kind=='cbResidential')]=='residential')
 out=defaultdict(dict)
 area=Counter();kind=Counter();district=Counter();origin=Counter();reason=Counter()
 info={};vision=c.vision[:,6:].sum(1)
 for i in np.flatnonzero(use):
  oid=str(c.ids[i]);r=rows[i];height=round(float(new[i]),1)
  prior,src,role,title,size,z=r[:6]
  assert src in ('blend','grid','cb','match') and oid not in info
  zone=book[z]
  zoneid=zone[0]if zone else ''
  if zone:area[zoneid]+=1;district[zone[7] or '-']+=1
  policy=local[zoneid]['rule'] if i in notes else 'sensors'
  reason[policy]+=1;kind[role]+=1;origin[src]+=1
  if i in notes:
   note=notes[i]
   if policy=='project':note+=' 高度按约 3.05 米一层折算。'
   else:note+=' 楼层参考按约 3.05 米一层折算。'
  else:
   note='住宅高度缺少楼层和实测资料。结合轮廓尺度、周围楼间距、地表分类与卫星影像推算高层体量。'
  if src=='blend':note+=' 本轮修正前的多源估值为 '+str(prior)+' 米。'
  x,n=[round(float(j),2)for j in c.xy[i]]
  out[k[i]][oid]=[height,prior,src,role,size,x,n,note]
  info[oid]=[k[i],height,prior,src,zoneid,policy,round(float(c.prediction[i,0]),4),round(float(vision[i]),4),round(float(c.cover[i]),4)]
 summary=dict(scored=len(k),post_safety_eligible=int(eligible.sum()),model_selected=int(selected.sum()),final=int(use.sum()),tiles=len(out),
  kinds=kind,prior_sources=origin,policies=reason,compounds=len(area),in_compounds=sum(area.values()),district_with_compound=district,
  prior_mean_m=float(c.prior[use].mean()),new_mean_m=float(new[use].mean()),increment_quantiles_m=np.percentile(new[use]-c.prior[use],[0,10,50,90,100]).tolist(),
  editorial=local)
 return out,info,summary

def publish(out):
 import zlib
 dest=Path('research/overrides');dest.mkdir(exist_ok=True,parents=True)
 # A single portable document persists when the training caches are cleared.
 # Publish the counts and their corresponding rows together.
 checksum=zlib.crc32(json.dumps(out,sort_keys=True,ensure_ascii=False).encode('utf8'))
 version=f'v1-{checksum:08x}'
 tmp=dest/'highert.json.incoming'
 dump(tmp,dict(version=version,files={k:len(a) for k,a in out.items()},
  columns=['estimated_m','prior_m','prior_source','kind','area_sqm','east_m','north_m','reason'],tiles=out))
 tmp.replace(dest/'highert.json')
 return version

def run(install=False):
 validation=verification()
 out,info,totals=prepare()
 version=publish(out) if install else None
 result=dict(version=version,method='Five spatially grouped folds of 2 km cells. OSM heights or floor counts converted to metres are proxy labels, never ground truth. Only previously missing heights in the live city can be updated. The paired CBMF sample is a subset of these same buildings with alternative traces, not independent new buildings.',
 prior='Replay of calibration in calibrate.propose on the exact matched CBMF value or interior CNBH samples. Frozen pre-tower state. No floor, direct height, or peer-reference modifications are in this baseline.',
 folds='All traces for a building stay together. Parameters and cutoffs are exploratory, chosen after inspecting held-out errors. The 5-fold metrics are descriptive and not an independent deployment guarantee. No observed neighbour storeys/heights feed the predictors.',
 caveats='Alternate trace references use the original parcel assignment. Coverage differs by imagery vintage, buildings and district. Prefix and northeast groups are reported as sensitivity subsets, never excluded from the headline. Counts of newly changed estimates are not counts of validated corrections. Project-specific documentation adjustments are excluded from held-out errors.',
 northeast='abs(E-20480 m)<6200 m and abs(N-24576 m)<5400 m relative to the city origin. Not an administrative boundary.',
 errors='Errors in metres. Mean relative absolute error uses max(reference,5 m) in the denominator. Lower means reference under 23 m. Tall means at least 50 m.',
 test=validation,deployment=totals)
 suffix='' if install else '_preview'
 dump('checks/v2/tower_gate'+suffix+'.json',rounded(result),True)
 digest=dict(version=version,columns=['tile','estimated_m','previous_m','previous_source','precinct_id','rule','shape_screen','patch_screen','surface_support'],
  note='The two correlated scores are screening outputs, not confidence limits. Source-list records in research/towers_review.json use the same precinct IDs.',
  buildings=info)
 dump('checks/v2/tower_ids'+suffix+'.json',digest)
 print('Totals',version,rounded({k:v for k,v in totals.items()if k not in ('editorial','district_with_compound')}))
 for k,v in totals['editorial'].items():print(k,v['name'],v['rule'],v['model'],v['used'])

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--install',action='store_true',help='Publish a reversible overlay in research/overrides/highert.json. No public tiles are rewritten.')
 run(parser.parse_args().install)
