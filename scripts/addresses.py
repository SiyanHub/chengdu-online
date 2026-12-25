"""Offline apartment and landmark lookup. Never expose an arbitrary filesystem search.
Demand-loaded 18-byte index by public building identifier. All positions in local metres.
"""
from base import *
import struct
root=BAKE/'find';pack=struct.Struct('<IiiHbbH')
def directory():
 root.mkdir(parents=True,exist_ok=True)
 named={};special={};table=defaultdict(bytearray);seen=defaultdict(set);unique=0
 counts=Counter()
 for key in read('city/v2/geometry.json'):
  i,j=map(int,key.split('_'))
  for rec in read(BAKE/'solid'/(key+'.json')):
   _,oid,title,h,base,src,lvl,kind,area,z,x,n,parent=rec[:13]
   nameinfo=[title,x,n,h,key,round(math.sqrt(area),1)]
   if title and (not parent or h>50):named[oid]=nameinfo
   if not re.fullmatch('[cwr][0-9]+',oid):
    special[oid]=nameinfo;continue
   prefix=oid[:1];number=int(oid[1:]);counts[prefix]+=1
   bucket=prefix+str(number%({'c':256,'w':32,'r':1}[prefix]))
   if number in seen[bucket]:raise ValueError('duplicate '+oid)
   seen[bucket].add(number)
   table[bucket].extend(pack.pack(number,round(x*100),round(n*100),round(h*10),i,j,round(math.sqrt(area)*10)))
   unique+=1
 for k,buffer in table.items():
  p=root/(k+'.bin')
  assert len(buffer)==pack.size*len(seen[k])
  p.write_bytes(buffer)
 # Only the visible, remeshed building belongs in name completions.
 # Raw part IDs stay addressable in the binary index, including hidden ones.
 models={};replaced=set()
 for p in sorted(Path('city/v2/places').glob('*.glb')):
  with p.open('rb') as infile:
   infile.seek(12);length=int.from_bytes(infile.read(4),'little');infile.seek(20)
   assets=json.loads(infile.read(length))
  for item in assets['nodes']:
   e=item['extras']
   if not e.get('oid'):continue
   o=e['oid']
   replaced.update(e.get('replaces',[]))
   models[o]=special[o]=[item['name'],*np.round(e['center'],2).tolist(),round(float(e['extent']),2),e.get('key','0_0'),round(math.sqrt(e.get('area',0)),1)]
 for oid in replaced:named.pop(oid,None)
 named.update(models)
 dump(root/'tags.json',special);dump(root/'names.json',named)
 print('IDs',unique,'files',len(table),'named',len(named),'other',len(special),'size',sum(len(a) for a in table.values()),counts)
 dump('checks/v2/addresses.json',dict(unique=unique,byteSize=pack.size,names=len(named),special=len(special),counts=counts,shards={k:len(a)//pack.size for k,a in table.items()}),True)
if __name__=='__main__':directory()
