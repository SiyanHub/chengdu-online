"""Tsinghua/Beijing City Lab CMAB. Retain projected features and provenance for overlap matching."""
from buildings import *
import pyogrio,struct,zipfile,shutil
from collections import Counter
folder=Path('cache/cmab');raw=Path('raw/CMAB_sichuan.zip')
to=pj.Transformer.from_crs('EPSG:3857',CRS,always_xy=True)
def unpack():
 folder.mkdir(exist_ok=True)
 g=bounds()[0];s.prepare(g)
 tallies=Counter();records=[];out=defaultdict(list)
 with zipfile.ZipFile(raw) as z:
  for i in z.infolist():
   name=i.filename
   if not name.endswith('.shp'):continue
   with z.open(i) as f:
    box=struct.unpack_from('<4d',f.read(100),36)
   field=s.transform(s.box(*box),to.transform,interleaved=False)
   if not g.intersects(field):continue
   stem=Path(name).stem
   for ext in ('shp','shx','prj','cpg','dbf'):
    p=folder/(stem+'.'+ext)
    if p.exists() and p.stat().st_size==z.getinfo(name[:-3]+ext).file_size:continue
    with z.open(name[:-3]+ext) as a,p.open('wb') as f:shutil.copyfileobj(a,f)
   path=folder/Path(name).name
   meta,_,wkb,cols=pyogrio.raw.read(path)
   if not records:print(meta['fields'],[v[:4].tolist() for v in cols])
   assert pj.CRS(meta['crs']).to_epsg()==3857,meta['crs']
   assert meta['fields'].tolist()==['merged_id','Height','Function','Age','Quality','Structure','Style']
   for k in range(0,len(wkb),24000):
    gs=s.transform(s.from_wkb(wkb[k:k+24000],on_invalid='fix'),to.transform,interleaved=False)
    keep=(s.area(gs)>8)&s.covers(g,s.centroid(gs))
    gs=gs[keep]
    if len(gs)==0:continue
    gs=s.simplify(gs,.28,preserve_topology=True)
    bad=~s.is_valid(gs)
    if np.any(bad):gs[bad]=s.make_valid(gs[bad])
    ij=tile_of(s.get_coordinates(s.centroid(gs)))
    vals=[v[k:k+24000][keep].tolist() for v in cols]
    for n,(a,(ix,jy),r) in enumerate(zip(gs,ij,zip(*vals))):
     if not a.is_empty:
      out[tid(ix,jy)].append((a,len(records),*r))
      for c in [2,3,5,6]:tallies[(c,r[c])]+=1
   records.append([stem,len(wkb)])
   print(stem,len(wkb),flush=True)
 for k,r in out.items():save('cmab/'+k,r)
 counts={str(i):[(v,c) for (a,v),c in tallies.most_common() if a==i][:25] for i in (2,3,5,6)}
 dump('checks/cmab.json',dict(inputs=records,counts=counts,tiles={k:len(r) for k,r in out.items()},n=sum(map(len,out.values()))),True)
 print(len(out),sum(map(len,out.values())),counts)
if __name__=='__main__':unpack()
