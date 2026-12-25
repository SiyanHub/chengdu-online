"""Common functions for writing reviewed object notes and additive parts."""
from urban import *
from base import dump,read
import json
ROOT=Path('research')
def revise(values):
 dest=ROOT/'revisions.json'
 merged=read(dest) if dest.is_file() else {}
 merged.update(values)
 dump(dest,merged,True)
def component(k,oid,parent,p,g,title,top,bottom,source,kind,note,floors=0,tags=None):
 dest=ROOT/'volumes.json';more=read(dest) if dest.is_file() else []
 volume=dict(id=oid,name=title,key=k,parent=parent,ring=np.round(np.asarray(outside(g,p).exterior.coords),4).tolist(),anchor=list(p.xy),height=top,min=bottom,floors=floors,source=source,kind=kind,note=note,tags=tags or {})
 dump(dest,[v for v in more if v['id']!=oid]+[volume],True)
def proof(key,source,name,h,levels,reason,**kw):
 item=dict(key=key,source=source,title=name,height=h,levels=levels,reason=reason)
 return dict(item,**kw)
