from base import *
import pyogrio,sys
def run():
 db=next(Path('raw').rglob('*.gdb'))
 region,districts=bounds();s.prepare(region)
 layers=pyogrio.list_layers(db)
 print('layers',layers)
 root=Path('cache/cbraw');root.mkdir(exist_ok=True)
 for path in root.glob('*.pkl'):path.unlink()
 n=0;report=Counter();examples=[]
 for layer,ty in layers:
  if not ty or 'Polygon' not in ty:continue
  inf=pyogrio.read_info(db,layer=layer)
  cs=inf['crs'] or 'EPSG:4326'
  trans=pj.Transformer.from_crs(cs,CRS,always_xy=True)
  area=pj.Transformer.from_crs('EPSG:4326',cs,always_xy=True).transform_bounds(102.96,30.06,104.92,31.46)
  columns={nm.lower():nm for nm in inf['fields']}
  print(layer,cs[:92],inf['total_bounds'],columns)
  key=next((v for k,v in columns.items() if k in ('height','h','building_height') or ('height' in k)),None)
  kind=next((v for k,v in columns.items() if 'class' in k or 'pred' in k),None)
  assert key
  with pyogrio.raw.open_arrow(db,layer=layer,columns=[f for f in (key,kind,'ID' if 'ID' in inf['fields'] else None) if f],return_fids=True,bbox=area,batch_size=50000,use_pyarrow=True) as (meta,reader):
   for b in reader:
    if n==0:print('batch0',b.schema,meta['geometry_name'],meta['fid_column'])
    geob=b.column(meta['geometry_name'] or 'wkb_geometry')
    v=s.from_wkb(geob.to_numpy(zero_copy_only=False))
    v=s.transform(v,trans.transform,interleaved=False)
    cent=s.centroid(v)
    keep=s.contains(region,cent)&(s.area(v)>1)
    center=s.get_coordinates(cent[keep])
    record=b.column('ID' if 'ID' in b.schema.names else meta['fid_column']).to_numpy(zero_copy_only=False)[keep]
    top=b.column(key).to_numpy(zero_copy_only=False)[keep].astype('f4')
    cls=b.column(kind).to_numpy(zero_copy_only=False)[keep] if kind else np.zeros(len(top),'i1')
    if not keep.any():continue
    if len(examples)<5:examples.append((record[:3],top[:3],cls[:3],center[:3]))
    v=v[keep]
    fix=~s.is_valid(v)
    if fix.any():v[fix]=s.make_valid(v[fix])
    report['bad']+=int(fix.sum())
    report['missing']+=int((~np.isfinite(top)|(top<=0)).sum())
    ij=tile_of(center)
    pair=(ij[:,0]+100)*1000+(ij[:,1]+100)
    perm=np.argsort(pair,kind='stable')
    for seq in np.split(perm,np.nonzero(np.diff(pair[perm]))[0]+1):
     i,j=ij[seq[0]]
     with (root/(tid(i,j)+'.pkl')).open('ab') as f:pickle.dump((v[seq],record[seq],top[seq],cls[seq]),f,protocol=5)
    n+=len(v)
    print('in bounds',n,'mean h',np.nanmean(top),'classes',Counter(cls.tolist()).most_common(8),flush=True)
 print('total',n,'examples',examples,'report',report)
 dump('checks/cbmf.json',dict(records=n,stats=report,database=str(db),layers=layers.tolist()),True)
def batch(p):
 a=[]
 with p.open('rb') as f:
  while True:
   try:a.append(pickle.load(f))
   except EOFError:break
 return tuple(np.concatenate(list(b)) for b in zip(*a))
if __name__=='__main__':run()

