"""Switch the local runtime to verified CDF1 layers. Stop the server first.
The previous archive and original rasters survive until an independent
runtime pass succeeds. Retire them with --retire after the service is live.
"""
from compact_fields import ROOT, STAGE, LOOSE, LIB, REPORT, safe, require, decode, samples
import sys, os, hashlib, json, zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np


def write(path, value):
    tmp=safe(path.with_suffix('.updating'))
    with tmp.open('x',encoding='utf8') as f:
        json.dump(value,f,ensure_ascii=False,indent=2)
        f.write('\n')
    os.replace(tmp,safe(path))


def sha(path):
    with safe(path).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def run():
    active=safe(LIB/'ground.zip')
    near=safe(LIB/'courts.zip')
    old=safe(STAGE/'uncompressed-controls.zip')
    manifest=safe(LOOSE/'summary.json')
    data=json.loads(manifest.read_bytes())
    report=safe(ROOT/'checks/v2/libraries.json')
    logs=json.loads(report.read_bytes())
    specs={k:json.loads((STAGE/(k+'.json')).read_bytes())[k] for k in ('courts','ground')}
    render=json.loads((ROOT/'checks/v2/field-render.json').read_bytes())
    require(len(render)==2 and all(r['matched']>0 for r in render),'render tests incomplete')
    if '--retire' in sys.argv:
        require(data['fieldEncoding']=='CDF1' and json.loads(REPORT.read_bytes())==specs,'not live')
        require(sha(active)==specs['ground']['sha256'] and sha(near)==specs['courts']['sha256'],'post-install digest mismatch')
        # Check every surviving original before removing only its redundant copy.
        with zipfile.ZipFile(near) as z:
            def check(name):
                p=safe(LOOSE/name.replace('.bin','.png'),LOOSE/'courts')
                if not p.exists():return
                require(p.suffix=='.png' and np.array_equal(decode(z.read(name)),samples(p.read_bytes())),p)
                return p,p.stat().st_mtime_ns
            with ThreadPoolExecutor(max_workers=3) as pool:
                sources=list(pool.map(check,z.namelist(),buffersize=5))
        if old.exists():
            require(old.stat().st_size==specs['ground']['previousBytes'] and (STAGE/'original.sha256').read_text()==sha(old),'original changed')
        removed=0
        for item in sources:
            if item is None:continue
            p,t=item
            require(safe(p,LOOSE/'courts').stat().st_mtime_ns==t,p)
            removed+=p.stat().st_size
            p.unlink()
        if old.exists():
            removed+=old.stat().st_size
            old.unlink()
        print('Retired confirmed redundant bytes',removed)
        return
    require(not old.exists() and not near.exists() and 'fieldEncoding' not in data,'already switched')
    require(active.stat().st_size==specs['ground']['previousBytes'],'original size changed')
    for name in specs:
        require(sha(STAGE/(name+'.zip'))==specs[name]['sha256'],name)
    require(b'CDF1' in (ROOT/'viewer/next/app.js').read_bytes(),'update viewer first')
    require(b'cd_unpack_field' in (ROOT/'viewer/next/engine.wasm').read_bytes(),'update core first')
    if '--install' not in sys.argv:
        print('All prerequisite checks passed')
        return
    safe(STAGE/'original.sha256').write_text(sha(active),encoding='ascii')
    os.replace(active,old)
    try:
        os.replace(safe(STAGE/'ground.zip'),active)
        os.replace(safe(STAGE/'courts.zip'),near)
        data['fieldEncoding']='CDF1'
        write(manifest,data)
    except Exception:
        if near.is_file():os.replace(near,STAGE/'courts.zip')
        if active.is_file():os.replace(active,STAGE/'ground.zip')
        os.replace(old,active)
        raise
    logs.update(specs)
    write(report,logs)
    write(REPORT,specs)
    print('Installed',sum(v['previousBytes']-v['zipBytes'] for v in specs.values()),'net bytes saved after retirement')


if __name__=='__main__':
    run()