"""Lossless libraries for the offline city. Python 3.14+, standard ZIP Zstandard.
Pack from loose files, compare *all* expanded members, then switch the service
before retiring those loose files. --unpack is for GIS tools and never overwrites
changed files. Builders can publish a replacement library with --replace.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse, json, os, sys, zipfile, time, uuid
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'city'/'v2'
OUT=ROOT/'city'/'library'
GROUPS={'ground','solid','streets','places','wood','porches','sport','precinct','review','field','courts','sky'}
TYPES={'.bin','.tint','.form','.json','.glb','.png','.jpg','.webp','.hdr'}
def check(test,reason):
 if not test:raise ValueError(reason)
def safe(p,base=BASE):
 root=base.resolve(strict=True)
 check(root==base and base.is_relative_to(ROOT),'unexpected base: '+str(base))
 check(p.resolve()==p and p.is_relative_to(root) and p!=root,'unsafe path: '+str(p))
 return p
def files(g):
 check(g in GROUPS,g)
 source=safe(BASE/g)
 data={}
 for p in sorted(source.rglob('*')):
  safe(p)
  if not p.is_file():continue
  check(p.suffix in TYPES,'unknown asset '+str(p))
  rel=p.relative_to(BASE).as_posix()
  data[rel]=p
 return data
def compare(name,group,original=None,unpack=False):
 before=0
 with zipfile.ZipFile(name,'r') as z:
  ls=z.namelist()
  check(len(ls)>0 and len(set(ls))==len(ls),str(name)+' empty/dup')
  if original is not None:check(set(ls)==set(original),group+' inventory changed')
  for key in ls:
   p=safe(BASE/key)
   check(key.startswith(group+'/') and p.suffix in TYPES and key==p.relative_to(BASE).as_posix(),key)
   item=z.getinfo(key)
   check(0<=item.file_size<=192*1024*1024,key)
   payload=z.read(item)
   before+=len(payload)
   if original is not None or p.is_file():
    check(p.read_bytes()==payload,'byte mismatch: '+key)
   elif unpack:
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(payload)
 return dict(files=len(ls),looseBytes=before,zipBytes=Path(name).stat().st_size)
def process(g,opt):
 t=time.time()
 name=safe(OUT/(g+'.zip'),OUT)
 if opt.unpack or opt.check:
  d=compare(name,g,None,opt.unpack)
 else:
  data=files(g)
  check(len(data)>0,g+' has no loose assets')
  if opt.retire:
   # The zip is a verified lossless copy. Abort if the source tree changed.
   d=compare(name,g,data)
   signatures={p:(p.stat().st_size,p.stat().st_mtime_ns) for p in data.values()}
   check(files(g)==data,'inventory changed')
   for p,(expected,stamp) in signatures.items():
    safe(p)
    st=p.stat()
    check((st.st_size,st.st_mtime_ns)==(expected,stamp),str(p))
    p.unlink()
   for p in sorted({p.parent for p in data.values()},key=lambda p:-len(p.parts)):
    safe(p)
    if not any(p.iterdir()):p.rmdir()
  else:
   if name.exists() and not opt.replace:
    d=compare(name,g,data)
   else:
    temp=safe(OUT/(g+'.'+uuid.uuid4().hex+'.part'),OUT)
    try:
     with zipfile.ZipFile(temp,'x',compression=zipfile.ZIP_ZSTANDARD,compresslevel=opt.level,allowZip64=False) as z:
      for key,p in data.items():
       codec=zipfile.ZIP_STORED if p.suffix in {'.png','.jpg','.webp'} else zipfile.ZIP_ZSTANDARD
       info=zipfile.ZipInfo(key,(2026,1,1,0,0,0));info.compress_type=codec;info.compress_level=opt.level
       # One independent frame per file. Each read needs a single seek.
       z.writestr(info,p.read_bytes())
     d=compare(temp,g,data)
     os.replace(temp,name)
    finally:
     if temp.exists():safe(temp,OUT).unlink()
 print(g,d,round(time.time()-t,1),'seconds',flush=True)
 return g,d
if __name__=='__main__':
 p=argparse.ArgumentParser()
 a=p.add_mutually_exclusive_group()
 for flag in ('check','retire','unpack','replace'):a.add_argument('--'+flag,action='store_true')
 p.add_argument('--level',type=int,default=17)
 p.add_argument('--jobs',type=int,default=3)
 p.add_argument('groups',nargs='+')
 opt=p.parse_args()
 check(hasattr(zipfile,'ZIP_ZSTANDARD'),'Python 3.14 with zstd support is needed')
 check(set(opt.groups)<=GROUPS and len(opt.groups)==len(set(opt.groups)),'unknown or repeated group')
 OUT.mkdir(exist_ok=True)
 with ThreadPoolExecutor(max_workers=max(1,min(6,opt.jobs))) as pool:
  results=dict(pool.map(lambda g:process(g,opt),opt.groups))
 if not opt.unpack and not opt.retire:
  dest=ROOT/'checks'/'v2'/'libraries.json'
  dest.parent.mkdir(parents=True,exist_ok=True)
  allgroups=json.loads(dest.read_bytes()) if dest.exists() else {}
  allgroups.update(results)
  dest.write_text(json.dumps(allgroups,indent=2,sort_keys=True)+'\n',encoding='utf-8')
 print('Total',sum(o['looseBytes'] for o in results.values()),'->',sum(o['zipBytes'] for o in results.values()))
