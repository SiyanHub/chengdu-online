"""Assemble compact index pages per group of 128. No private unit numbers.
Use exact relief lines in metres. A row represents a primary footprint only.
Display a mapped gate when within 3.6 m of a tagged boundary, as a label,
not access instructions. Do not invent gates or public access.
"""
from base import *
from precinct import dest
def decode(key):
 p=BAKE/'solid'/(key+'.json')
 area=data('precinct/'+key)
 if not area:return {}
 rows=read(p)
 results=defaultdict(list)
 for z,bunch in area.items():
  for j,oid,*rest in bunch.values():
   b=rows[j];assert b[1]==oid,(key,j,oid,b[1])
   if b[12]:continue
   results[z].append([oid,b[2],b[3],b[5],round(b[8]),round(b[10],1),round(b[11],1),key])
 return results
def gates(G):
 out=defaultdict(list)
 idx=s.STRtree(G)
 for x,n,f,t,oid in data('street_nodes'):
  if f not in ('lift_gate','gate') or not t.get('barrier') or t.get('access') in ('private','no') or t.get('locked')=='yes':continue
  point=s.Point(x,n);d=idx.query(point.buffer(3.65))
  if not len(d):continue
  r,z=min((G[i].boundary.distance(point),i+1) for i in d if G[i].geom_type in ('MultiPolygon','Polygon')) if any(G[i].geom_type in ('MultiPolygon','Polygon') for i in d) else (100,-1)
  if r>3.6:continue
  title=label(t)
  if re.search(r'\d{5,}|微信|电话|https?:|@',title) or len(title)>20:title=''
  out[z].append([oid,title,round(x,1),round(n,1),f,round(r,1)])
 return out
def main():
 G,table=data('precinct');atlas=read(dest/'guide.json');nums=read(dest/'numbers.json')
 assert len(G)==len(table)==len(atlas)-1
 byzone=defaultdict(list);groups=defaultdict(dict)
 for key in read('city/v2/geometry.json'):
  for z,rows in decode(key).items():byzone[z].extend(rows)
 print('principal',sum(len(b)for b in byzone.values()))
 nodes=gates(G);save('zone_gates',nodes)
 total=0;count=Counter()
 for z,rows in byzone.items():
  desc=atlas[z]
  assert desc[:8]==table[z-1] and len(rows)==desc[8],(z,len(rows),desc)
  ring=[]
  for poly in parts(G[z-1].simplify(.13,preserve_topology=True)):
   for path in (poly.exterior,*poly.interiors):
    ring.append(np.round(np.asarray(path.coords)[:,:2].ravel(),2).tolist())
  rows.sort(key=lambda r:(not bool(nums.get(r[0])),not bool(r[1]),-r[2],-r[4],r[0]))
  groups[z%128][z]=[ring,rows,nodes.get(z,[])]
  count['scopes']+=1;count['records']+=len(rows);count['gates']+=len(nodes.get(z,[]))
  if desc[1]=='residential':
   count['resGates']+=len(nodes.get(z,[]))
   count['numberLabels']+=sum(r[0] in nums for r in rows)
   count['numberedAreas']+=any(r[0] in nums for r in rows)
 if not (dest/'parts').exists():(dest/'parts').mkdir()
 for key,item in groups.items():
  path=dest/'parts'/f'{key}.json'
  dump(path,item)
  total+=path.stat().st_size
 print('pages',len(groups),total,count)
 dump('checks/v2/boundaries.json',dict(bytes=total,files=len(groups),count=count),True)
if __name__=='__main__':main()