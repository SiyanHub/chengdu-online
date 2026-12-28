"""Audit the raw caotang GLB, its game route and the optional city masks."""
import argparse
import subprocess
import zipfile
import struct
from caotang_site import *
from caotang_game import waypoints

EXPECTED={'w'+str(k)for k in BUILDINGS}|{'c'+str(k)for k in STOCK}
VALIDATOR="""
import validator from 'gltf-validator'
import {readFileSync} from 'node:fs'
const {issues}=await validator.validateBytes(readFileSync(process.argv[1]),{maxIssues:100})
const unexpected=issues.messages.filter(e=>e.severity!==2||e.code!=='UNUSED_OBJECT'||!e.pointer.endsWith('TEXCOORD_0'))
console.log('glTF', issues.numErrors, 'errors,', issues.numWarnings, 'warnings,', issues.numInfos, 'shader UV notes')
if(unexpected.length||issues.truncated){console.error(unexpected);process.exit(1)}
"""

def decode(file):
    buf=file.read_bytes()
    magic,ver,total,size,kind=struct.unpack_from('<4sIII4s',buf)
    assert (magic,ver,total,kind)==(b'glTF',2,len(buf),b'JSON')
    doc=json.loads(buf[20:20+size])
    n,btag=struct.unpack_from('<I4s',buf,20+size)
    assert btag==b'BIN\0' and n+size+28==total and doc['buffers']==[{'byteLength':n}]
    assert not doc.get('images') and not doc.get('textures')
    def array(index):
        acc=doc['accessors'][index]
        block=doc['bufferViews'][acc['bufferView']]
        assert block['buffer']==0 and not block.get('byteStride') and not acc.get('sparse')
        count=acc['count']
        width={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[acc['type']]
        dtype=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[acc['componentType']])
        offset=block.get('byteOffset',0)+acc.get('byteOffset',0)
        assert offset+count*width*dtype.itemsize<=n
        return np.frombuffer(buf,dtype,count*width,28+size+offset).reshape((count,width))
    return doc,array

ROOFS={'西门 · 照壁与正门':SHADOW,'草堂正门 · 门枋与开扇':FRONT,
       '大廨 · 筒瓦与挑檐':DAXIE,'诗史堂 · 筒瓦与挑檐':SHI,'工部祠 · 筒瓦与挑檐':GONG,
       '柴门和七通碑刻 · 花墙连接两侧配殿':CHAI,'茅屋 · 层叠茅草与压脊':HUT,
       '少陵草堂碑亭 · 六角圆檐压草':BEI}

# Separate regression bounds for height: a displaced ridge can have a
# perfect plan overlap even when it cuts through the entrance opening.
LOWER={FRONT:6.98,SHADOW:4.25,DAXIE:8.16,SHI:8.78,CHAI:5.55,GONG:8.13,HUT:4.83,BEI:4.61}
def roof_score(tris,key):
    # Project the high eaves and ridge. A height cut removes adjacent wall
    # caps and leaves the actual GLB roof contour, including straw tips.
    z={FRONT:3.71,SHADOW:3.361,CHAI:3.241}.get(key,2.01)+LEVELS[key]+BASE
    v=tris.reshape((-1,3))
    height=v[:,2].max()-LEVELS[key]-BASE
    assert LOWER[key]<=height<LOWER[key]+.377,(key,height)
    pts=v[v[:,2]>z,:2]-[X,N]
    pts=pts@np.array([[CO,-SI],[SI,CO]])
    hull=sh.MultiPoint(pts).convex_hull
    plan=sh.Polygon(BUILDINGS[key][1])
    overlap=hull.intersection(plan).area/hull.union(plan).area
    return round(overlap,4),round(hull.centroid.distance(plan.centroid),3)

def trace(eye,destination,triangles):
    """First intersection, in metres, over a small box around the sight line."""
    step=destination-eye
    mask=np.all((triangles.max(axis=1)>=np.minimum(eye,destination)-.4)&
                (triangles.min(axis=1)<=np.maximum(eye,destination)+.4),axis=1)
    ids=np.flatnonzero(mask)
    p=triangles[ids]
    a=p[:,1]-p[:,0];b=p[:,2]-p[:,0]
    cross=np.cross(step,b)
    dot=lambda r,s:np.sum(r*s,axis=1)
    det=dot(a,cross);det[abs(det)<1e-10]=np.nan
    line=eye-p[:,0]
    q=np.cross(line,a)
    u=dot(line,cross)/det;v=dot(step,q)/det;t=dot(b,q)/det
    first=(u>=0)&(v>=0)&(u+v<=1)&(t>.0001)
    if not first.any():return None,np.inf
    i=np.where(first,t,np.inf).argmin()
    return ids[i],(t[i]-1)*np.linalg.norm(step)

def game_check(game,tris,labels,trees):
    assert game==waypoints()
    ids=['gate','stream','hall','brush','shrine','stone','pine','desk']
    assert [item['id'] for item in game['stops']]==ids
    assert len(game['paths'])==8
    start=game['entry'];length=0.
    for item,path in zip(game['stops'],game['paths']):
        name=item['id'];stand=item['stand']
        assert path[0]==start and path[-1]==stand and item['title'] and item['verse']
        start=stand
        for a,b in pairs(path):
            d=dist(a,b)
            assert .393<d<18 and abs(b[2]-a[2])<.219*d+.258,(name,a,b)
            length+=d
        eye=np.asarray(stand)+[0,0,1.64]
        target=np.asarray(item['point'])
        x,y,z=target-eye
        assert abs(degrees(atan2(x,y))%360-item['yaw'])<.001
        assert abs(degrees(atan2(z,hypot(x,y)))-item['tilt'])<.001
        face,dz=trace(eye,target,tris)
        label='no mesh' if face is None else labels[face]
        if name=='pine':
            # Tree models are instanced by the runtime from the planting
            # metadata and do not contribute triangles to the raw GLB.
            assert min(dist(t,target) for t in trees if t[5]==3)<.01
            assert dz>-.025
        else:
            assert abs(dz)<.186,(name,label,dz)
        if name=='pine':print('sight pine clear to instanced trunk')
        else:print('sight',name,'offset',round(float(dz),3),label)
    assert 244<length<248
    print('route',len(ids),'stops',round(length,3),'metres in plan')

def audit(file,library):
    subprocess.run(['node','--input-type=module','-e',VALIDATOR,str(file)],check=True)
    doc,read=decode(file)
    assert doc['extras']['floorDatum']==BASE and not doc['extras']['survey']
    trees=[];masks=[];lamps=[];parts=[];labels=[];scores={};sections=0
    for node in doc['nodes']:
        info=node['extras']
        assert info['detail'] and info['estimate'] and info['sources']
        assert node['translation']==[X,BASE,-N]
        masks.extend(info.get('replaces',[]))
        lamps.extend(info.get('pools',[]))
        trees.extend(info.get('planting',[]))
        mesh,=doc['meshes'][node['mesh']]['primitives'];attrs=mesh['attributes']
        xyz=read(attrs['POSITION']).astype('f8')
        idx=read(mesh['indices']).reshape((-1,3))
        assert idx.max()<len(xyz) and np.isfinite(xyz).all()
        assert all(len(read(v))==len(xyz)for v in attrs.values())
        assert np.all(read(attrs['COLOR_0'])[:,3]==255)
        pts=xyz[idx][:,:,[0,2,1]]*[1,-1,1]+[X,N,BASE]
        area=np.linalg.norm(np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]),axis=1)*.5
        assert area.min()>1.e-9,(node['name'],area.min())
        parts.append(pts)
        last=0
        for end,label in info['sections']:
            assert label and last<end<=len(idx)
            if label in ROOFS:
                k=ROOFS[label]
                scores[k]=roof_score(pts[last:end],k)
            labels.extend([label]*(end-last));last=end
            sections+=1
        assert last==len(idx)
    assert len(scores)==len(ROOFS)
    for k,score in scores.items():
        print('roof',k,BUILDINGS[k][0],'IoU',score[0],'centroid delta',score[1])
    assert min(v[0] for v in scores.values())>=.90
    assert max(v[1] for v in scores.values())<.11
    assert len(masks)==len(set(masks)) and set(masks)==EXPECTED and len(EXPECTED)==37
    assert len(trees)>=420 and len(lamps)>=30
    game=doc['nodes'][0]['extras']['caotangGame']
    cottage,=[n['extras']for n in doc['nodes'] if 'rooms' in n['extras']]
    assert cottage['rooms']==['孩子卧室','书房','客厅','卧室','厨房']
    assert len(cottage['planting'])==cottage['pines']==4 and cottage['peaches']==5
    stele,=[n['extras']['monument']for n in doc['nodes'] if 'monument' in n['extras']]
    assert stele==[.8,1.75]
    # The two arms of the entry fork reach the original road level.
    # Compare their actual exported facets, including the eastern seam
    # at which a separately resampled terrain used to produce a tall step.
    for name,point in [('east',(-3754.0275,226.0742)),('west',en(-12.146,-95.788))]:
        x,y=Frame(X,N,0,0,A).relative(*point)
        target=np.array([*point,BASE+ground(x,y)])
        i,dz=trace(target+[0,0,2],target,parts[0])
        assert i is not None and .045< -dz<.175,(name,dz)
        print(name,'pavement elevation',round(float(target[2]-dz),4))
    game_check(game,np.concatenate(parts),labels,trees)
    if library:
        with zipfile.ZipFile(library) as z:
            rows=json.loads(z.read('solid/-1_0.json'))
            matches=[v for v in rows if v[1] in EXPECTED]
        assert len(matches)==len(EXPECTED) and {r[1] for r in matches}==EXPECTED
        assert all(hypot(r[10]-X,r[11]-N)<228 for r in matches)
        print('checked against',library,'solid/-1_0.json',len(matches),'matches')
    print(file,file.stat().st_size,'bytes',len(labels),'triangles',len(doc['nodes']),'nodes',sections,'sections')
    print('trees',len(trees),'lights',len(lamps),'masks',len(masks))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--city',action='store_true',help='check the optional city solid library')
    audit(ASSET/'caotang.glb',Path('city/library/solid.zip') if parser.parse_args().city else None)
