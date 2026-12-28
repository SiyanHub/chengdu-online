"""Offline GLB and source audit. Optional city overlay check via --city.

The Release can carry a compressed GLB, so the audit checks the source
asset used to prepare it. It does not require any download or tile rebuild.
"""
import argparse
import struct
import subprocess
import zipfile
from nature_site import *
from nature_relief import GRID,NX,NY,STEP

EXPECTED={osm(k) for k in range(24,32)}|{'w1352000124','c4127516','c4127519',
          'c4127521','c4127541','c4127543','c1612744'}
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

def check_targets(game,triangles,labels):
    """Require an unblocked segment from the actual walking eye to the
    centre of each winged model. Use both windings because the GLB uses
    double-sided materials. World coordinates are east, north and elevation.
    """
    eye=np.array(game['start'])+[0,0,1.64]
    assert np.allclose(eye,[*Site().geo(*h(.41,20.3)[:2]),Z+1.64],rtol=0,atol=.0001)
    assert len(game['targets'])==6
    pts=np.concatenate(triangles)
    assert len(pts)==len(labels)
    offset=eye-pts[:,0]
    e1=pts[:,1]-pts[:,0];e2=pts[:,2]-pts[:,0]
    cross=np.cross(offset,e1)
    def dot(a,b):return (a*b).sum(axis=1)
    for i,(x,y,z,span) in enumerate(game['targets'],1):
        delta=np.array([x,y,z])-eye
        yaw=(degrees(atan2(*delta[:2]))+360)%360
        pitch=degrees(atan2(delta[2],hypot(*delta[:2])))
        assert 0<pitch<85 and 3<span<8
        normal=np.cross(delta,e2)
        det=dot(e1,normal)
        det[np.abs(det)<1e-10]=np.nan
        u=dot(offset,normal)/det;v=dot(cross,delta)/det;t=dot(cross,e2)/det
        mask=(u>=0)&(v>=0)&(u+v<=1)&(t>1e-4)&(t<1.0001)
        assert np.any(mask),('missed target',i)
        first=labels[np.where(mask,t,np.inf).argmin()]
        assert first.endswith('翼龙 '+str(i)),(i,first)
        print('visible',i,'yaw',round(yaw,2),'pitch',round(pitch,2),'span',span)

def audit(file,library):
    subprocess.run(['node','--input-type=module','-e',VALIDATOR,str(file)],check=True)
    doc,read=decode(file)
    assert doc['extras']['floorDatum']==Z and doc['extras']['survey'] is False
    masks=[];trees=[];labels=set();materials=set();total=0
    arches=[];lights=[];faces=[];projections=[]
    triangles=[];parts=[]
    game,=[node['extras']['natureGame'] for node in doc['nodes'] if 'natureGame' in node['extras']]
    for node in doc['nodes']:
        info=node['extras'];assert info['detail'] and info['estimate'] and info['sources']
        assert node['translation']==[X,Z,-N] and info['center']==[X,N]
        masks.extend(info.get('replaces',[]));lights.extend(info.get('pools',[]))
        trees.extend(info.get('planting',[]))
        mesh,=doc['meshes'][node['mesh']]['primitives']
        attr=mesh['attributes']
        pos=read(attr['POSITION']).astype('f8')
        indices=read(mesh['indices']).reshape(-1,3)
        assert indices.max()<len(pos) and np.isfinite(pos).all()
        assert all(len(read(v))==len(pos) for v in attr.values())
        assert np.all(read(attr['COLOR_0'])[:,3]==255)
        mat=read(attr['_LUMEN'])[:,3]
        materials.update(np.unique(mat))
        if np.any((mat>=118)&(mat<=121)):
            uv=read(attr['TEXCOORD_0'])
            assert np.ptp(uv,axis=0).min()>100
        total+=len(indices)
        triangles.append((pos[indices][:,:,[0,2,1]]*[1,-1,1])+[X,N,Z])
        finish=0
        for i,label in info['sections']:
            assert finish<i<=len(indices) and label
            parts.extend([label]*(i-finish))
            labels.add(label)
            if '翼龙' in label:
                coords=pos[indices[finish:i]]
                assert coords[:,:,1].min()>5.5
                arches.append(label)
            if '两列踏步' in label:
                # The pairs of yellow lines on the escalator edges can be
                # counted in the exported mesh, without trusting a generator.
                rgb0=read(attr['COLOR_0'])
                reference=(linear([rgb(0xE2AD41)])*255+.5).astype('u1')
                ends=indices[finish:i].ravel()
                centers=pos[ends[np.all(rgb0[ends,:3]==reference,axis=1)]]
                top=centers[:,1].reshape((-1,36)).max(axis=1)
                levels,counts=np.unique(np.round(top,3),return_counts=True)
                assert len(levels)==61 and np.all(counts==2)
                assert np.allclose(levels,np.arange(1,62)*10/61+.005,atol=.00051)
            finish=i
        assert finish==len(indices)
        if 'planOverlap' in info:
            k=int(info['replaces'][0][-2:])
            samples=pos[mat==SKIN]
            envelope=sh.MultiPoint([(X+a,N-b) for a,_,b in samples]).convex_hull
            source=sh.Polygon(OUTLINES[k])
            score=envelope.intersection(source).area/envelope.union(source).area
            assert abs(score-info['planOverlap'])<.001 and score>=.81,(k,score)
            assert abs(samples[:,1].max()-info['peak'])<.001
            projections.append((k,round(score,3)))
        faces.append((node['name'],len(indices)))
    check_targets(game,triangles,parts)
    assert len(arches)==len(set(arches))==6 and len(projections)==6
    assert len(masks)==len(set(masks)) and set(masks)==EXPECTED
    assert len(trees)==164 and len(lights)>=49
    assert all(m in materials for m in [SKIN,ROOF,CASCADE,PAVE,CURTAIN])
    assert len(GRID)==NY and all(len(row)==NX for row in GRID)
    assert min(min(row) for row in GRID)>0 and max(max(row) for row in GRID)*STEP<7000
    assert total<180000 and file.stat().st_size<8000000
    if library:
        with zipfile.ZipFile(library) as z:
            rows=json.loads(z.read('solid/2_1.json'))
            matches=[row for row in rows if row[1] in EXPECTED]
        assert len(matches)==len(EXPECTED) and {row[1] for row in matches}==EXPECTED
        assert all(hypot(row[10]-X,row[11]-N)<202 for row in matches)
        print('checked against',library,'solid/2_1.json',len(matches),'matches')
    print(file,file.stat().st_size,'bytes',total,'triangles',len(faces),'nodes',len(labels),'sections')
    print('trees',len(trees),'lights',len(lights),'masks',len(masks),'gliders',len(arches),
          'rises 2 x 61','samples',NX*NY)
    print('projected convex hull vs OSM',projections)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--city',action='store_true',help='verify masks against the optional full city library')
    audit(Path('city/v2/places/nature.glb'),Path('city/library/solid.zip') if parser.parse_args().city else None)
