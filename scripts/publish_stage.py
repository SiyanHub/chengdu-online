"""Validate all secondary layers, then install each tile from a same-volume stage.
No source, raw archive or V1 directory participates in the move.
"""
from pathlib import Path
import json, sys, time, os
repo=Path(__file__).resolve().parent.parent
stage=repo/'cache'/'staged'
city=repo/'city'/'v2'
checks=repo/'checks'/'v2'
def read(p):return json.loads(p.read_bytes())
def qc(s):return read(checks/(s+'.json'))
def require(test,what):
 if not test:raise RuntimeError(str(what))
def publish():
 pending=[]
 def file(p,n=None):
  path=stage/p
  dest=city/p
  require(path.resolve().is_relative_to(stage.resolve()) and dest.resolve().is_relative_to(city.resolve()),p)
  require(path.is_file() and (n==None or path.stat().st_size==n),p)
  pending.append((path,dest))
  return path
 require(repo==Path.cwd() and stage.resolve()==stage and city.resolve()==city,'run from the project root')
 g=read(stage/'geometry.json')
 stats=read(stage/'summary.json')
 old=read(city/'summary.json')
 audit=qc('roof-audit');ctr=audit['counts']
 require(not audit['issues'] and not ctr['height_fail'] and not ctr['failures'],ctr)
 require(set(g)==set(read(city/'geometry.json'))==set(audit['tiles']) and len(g)==stats['tiles']==ctr['blocks']==918,'geometry grid')
 require(stats['entries']==ctr['buildings']==sum(x[0] for x in g.values())==qc('precinct')['count']['total'] and stats['triangles']==ctr['triangles'],'size')
 require(stats==qc('geometry'),'bake stamp')
 require(set(qc('porches')['tiles'])==set(g),'porch grid')
 for k,x in g.items():
  require(x[0]==audit['tiles'][k]['buildings']==sum(x[2].values())==sum(x[3].values()) and x[1]==audit['tiles'][k]['triangles'],k)
  for ext,n in [('glb',None),('json',None),('bin',6*x[0]),('form',x[0]),('tint',4*x[0]),('facts.json',None)]:
   file('solid/'+k+'.'+ext,n)
  file('precinct/'+k+'.bin',x[0]*2)
  file('porches/'+k+'.bin',x[0]*8)
  if x[7]:
   require(len(read(file('review/'+k+'.json')))==x[7],k+' review length')
   file('review/'+k+'.glb')
 require(stats['parked']==sum(x[7] for x in g.values()),'review')
 addr=qc('addresses')
 require(sum(addr['shards'].values())==addr['unique'] and addr['unique']<=stats['entries']<=addr['unique']+addr['special'],'find')
 for k,n in addr['shards'].items():file('find/'+k+'.bin',n*addr['byteSize'])
 for n in ('tags','names'):file('find/'+n+'.json')
 for n in ('guide','numbers'):file('precinct/'+n+'.json')
 b=qc('boundaries')
 require(sum(file('precinct/parts/'+str(i)+'.json').stat().st_size for i in range(b['files']))==b['bytes'],'boundary')
 file('geometry.json');file('summary.json')
 require(len(pending)==len(set(pending)) and {p for p in stage.rglob('*') if p.is_file()}=={p for p,_ in pending},'unexpected/unaccounted files')
 new=dict(total=len(pending),sizes=[old['entries'],stats['entries']],combined=stats['entries']+stats['parked'],parked=stats['parked'],indexed=addr['unique'],triangles=stats['triangles'])
 print('validated',new,flush=True)
 if '--install' not in sys.argv:return
 # Keep a rollback link until the last successfully installed shard.
 backup=repo/'cache'/('swap-'+str(time.time_ns()))
 backup.mkdir()
 writes=[]
 try:
  for i,(p,dest) in enumerate(pending):
   temp=backup/str(i) if dest.exists() else None
   if temp:os.link(dest,temp)
   for attempt in range(10):
    try:
     p.replace(dest)
     break
    except PermissionError:
     if attempt==9:raise
     time.sleep(.15)
   writes.append((p,dest,temp))
 except BaseException:
  for p,dest,temp in reversed(writes):
   dest.replace(p)
   if temp:temp.replace(dest)
  raise
 for _,_,temp in writes:
  if temp:temp.unlink()
 backup.rmdir()
 (checks/'install.json').write_text(json.dumps(new,indent=2))
 print('installed',len(writes))
if __name__=='__main__':publish()