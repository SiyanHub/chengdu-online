"""Lossless numeric storage for terrain and courtyard distance fields.

A sample carries three independent unsigned-byte values, not a colour. Store
them separately; constant blocks need only one bit. No resampling or changes
to the original metres or distances. The packed data is a Zstandard ZIP with
a separate, independently verifiable member for every tile.

Run 'build' with Python 3.14+ to stage both archives in cache/fields. 'verify'
compares every decoded sample and every GLB byte to the existing data.
'restore' materializes lossless PNGs for offline GIS tools in a separate folder.
"""
from pathlib import Path
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
import os
import struct
import time
import zipfile
import zlib
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / 'city/library'
LOOSE = ROOT / 'city/v2'
REPORT = ROOT / 'checks/v2/fields.json'
STAGE = ROOT / 'cache/fields'
CODEC = 'CDF1'
HEADER = struct.Struct('<4sHBBI')


def require(ok, label):
    if not ok:
        raise ValueError(label)


def safe(p, base=ROOT):
    require(p.is_relative_to(base) and p.resolve()==p and p!=base, p)
    return p


def samples(png):
    with Image.open(io.BytesIO(png)) as im:
        require(im.mode == 'RGB' and im.size[0] == im.size[1] and im.size[0] in (512,1024,2048), (im.mode,im.size))
        return np.asarray(im)


def encode(x, log=4):
    """MSB-first sparsity masks, then present blocks in row-major order per channel."""
    n = x.shape[0]
    b = 1 << log
    require(x.shape == (n,n,3) and x.dtype == np.uint8 and n % b == 0, x.shape)
    out = bytearray(HEADER.pack(b'CDF1',n,log,3,zlib.crc32(x)))
    for plane in x.transpose(2,0,1):
        full = plane.copy()
        # First sample, zero or fully saturated are cheap candidates for the default.
        tiles = full.reshape(n//b,b,n//b,b).transpose(0,2,1,3).reshape(-1,b*b)
        first = tiles[:,0]
        same = np.all(tiles == first[:,None],axis=1)
        fill = int(np.bincount(first[same]).argmax()) if same.any() else 0
        active = (~same) | (first != fill)
        out.append(fill)
        out.extend(np.packbits(active).tobytes())
        out.extend(tiles[active].tobytes())
    return bytes(out)


def decode(data):
    tag,n,log,num,crc = HEADER.unpack_from(data)
    require(tag==b'CDF1' and n in (512,1024,2048) and log in (4,5) and num==3, 'unsupported field')
    b = 1 << log
    count = n // b
    size = count*count//8
    x = np.empty((n,n,3),dtype=np.uint8)
    pos = HEADER.size
    for ch in range(3):
        fill = data[pos]
        present = np.unpackbits(np.frombuffer(data, np.uint8, size, pos+1)).astype(bool)
        pos += 1+size
        num = int(present.sum())*b*b
        raw = np.frombuffer(data,np.uint8,num,pos)
        pos += num
        blocks = np.full((count*count,b*b),fill,dtype=np.uint8)
        blocks[present] = raw.reshape(-1,b*b)
        x[:,:,ch] = blocks.reshape(count,count,b,b).transpose(0,2,1,3).reshape(n,n)
    require(pos==len(data) and zlib.crc32(x)==crc,'field integrity')
    return x


def ordered_pool(fn, items, workers):
    # Bounded prefetch prevents the program from retaining a second city in RAM.
    with ThreadPoolExecutor(max_workers=workers) as pool:
        yield from pool.map(fn,items,buffersize=workers+1)


def mapped_inputs(layer, archive):
    if layer=='ground':
        files=archive.namelist()
        require(all(p.startswith('ground/') and p.endswith(('.glb','.png')) for p in files),'unexpected ground archive')
        require({f[:-4] for f in files if f.endswith('.glb')} == {f[:-4] for f in files if f.endswith('.png')},'ground pairs')
        return sorted(files), archive.read
    sheet = json.loads((LOOSE/'courts/summary.json').read_bytes())
    files=['courts/'+k+'.png' for k,v in sheet.items() if v[0]]
    require(set(files)=={p.relative_to(LOOSE).as_posix() for p in (LOOSE/'courts').glob('*.png')},'courtyards changed')
    return sorted(files), lambda k:safe(LOOSE/k,LOOSE).read_bytes()


def convert(layer, jobs, level, part='build'):
    t=time.monotonic()
    out=safe(STAGE/(layer+'.zip'))
    tmp=safe(out.with_suffix('.part'))
    with zipfile.ZipFile(LIB/'ground.zip') as original:
        names, read=mapped_inputs(layer,original)
        def prepare(name):
            raw=read(name)
            if name.endswith('.glb'):
                return name,raw
            x=samples(raw)
            data=encode(x,5 if layer=='ground' else 4)
            return name[:-4]+'.bin',data
        if part=='build':
            require(not tmp.exists(), 'partial staging file already exists: '+str(tmp))
            with zipfile.ZipFile(tmp,'x',allowZip64=False) as target:
                for ix,(name,payload) in enumerate(ordered_pool(prepare,names,jobs)):
                    meta=zipfile.ZipInfo(name,(2026,1,1,0,0,0))
                    meta.compress_type=zipfile.ZIP_ZSTANDARD
                    meta.compress_level=level if name.endswith('.bin') else 13
                    target.writestr(meta, payload)
                    if ix%150==0:print('encoded',layer,ix,len(names),round(time.monotonic()-t,1),flush=True)
        check=tmp if part=='build' else out
        with zipfile.ZipFile(check) as z:
            expected=[s.replace('.png','.bin') for s in names]
            require(len(expected)==len(set(expected)) and expected==z.namelist(),layer+' inventory')
            def verify(name):
                data=z.read(name.replace('.png','.bin'))
                previous=read(name)
                count=0
                if name.endswith('.glb'):
                    require(data==previous, name)
                else:
                    x=decode(data)
                    require(np.array_equal(x,samples(previous)),name)
                    count=x.size
                return len(previous),len(data),count
            stats=list(ordered_pool(verify,names,jobs))
        if part=='build':
            os.replace(tmp,out)
        with out.open('rb') as f:
            digest=hashlib.file_digest(f,'sha256').hexdigest()
        before= (LIB/'ground.zip').stat().st_size if layer=='ground' else sum(row[0] for row in stats)
        row={'files':len(names),'looseBytes':sum(x[1] for x in stats),
             'verifiedComponents':sum(x[2] for x in stats),'previousBytes':before,
             'zipBytes':out.stat().st_size,'sha256':digest}
        require(row['zipBytes'] < row['previousBytes'], 'no gain on '+layer)
        print('verified',layer,row,round(time.monotonic()-t,1),'seconds',flush=True)
        return row


def restore():
    for layer in ['ground','courts']:
        with zipfile.ZipFile(LIB/(layer+'.zip')) as z:
            for k in z.namelist():
                if not k.endswith('.bin'):continue
                dest=safe(ROOT/'cache/restored-fields'/(k[:-4]+'.png'),ROOT/'cache/restored-fields')
                require(k.startswith(layer+'/') and len(Path(k).parts)==2,k)
                x=decode(z.read(k))
                dest.parent.mkdir(parents=True,exist_ok=True)
                if not dest.exists():
                    with dest.open('xb') as f:
                        Image.fromarray(x).save(f,'PNG',compress_level=4)
                require(np.array_equal(x,samples(dest.read_bytes())),k)


def main():
    args=argparse.ArgumentParser()
    args.add_argument('op',choices=['build','verify','restore'])
    args.add_argument('--jobs',type=int,default=3)
    args.add_argument('--level',type=int,default=13)
    args.add_argument('--only',choices=['courts','ground'])
    o=args.parse_args()
    if o.op=='restore':
        restore()
        return
    require(1<=o.jobs<=6 and 3<=o.level<=19,'resource limits')
    safe(STAGE).mkdir(exist_ok=True,parents=True)
    layers=[o.only] if o.only else ['courts','ground']
    status={}
    for k in layers:
        status[k]=convert(k,o.jobs,o.level,o.op)
    path=STAGE/((o.only or 'combined')+'.json')
    safe(path).write_text(json.dumps(status,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    main()