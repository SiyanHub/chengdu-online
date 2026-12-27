"""Mount a temporary test root containing immutable file links to the current assets.
Only the manifest is changed within the test directory, never the live index.
Temporary links and the local test process are scoped to this run.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]


def stage(folder, apps):
    def link(p, name):
        if not p.is_file() or p.resolve()!=p or not p.is_relative_to(ROOT):
            raise ValueError('Invalid input '+str(p))
        dst=folder/name
        if not dst.is_relative_to(folder) or dst.resolve()!=dst:
            raise ValueError(dst)
        dst.parent.mkdir(exist_ok=True,parents=True)
        os.link(p,dst)
    for source in ('viewer','city'):
        for p in (ROOT/source).rglob('*'):
            rel = p.relative_to(ROOT)
            if not p.is_file():continue
            s=rel.as_posix()
            if s=='city/v2/summary.json':
                meta=json.loads(p.read_bytes())
                meta['fieldEncoding']='CDF1'
                (folder/rel).parent.mkdir(exist_ok=True,parents=True)
                (folder/rel).write_text(json.dumps(meta,ensure_ascii=False),encoding='utf8')
            elif s=='city/library/ground.zip' or s.startswith('city/v2/courts/') and p.suffix=='.png':
                continue
            elif not s.startswith(('city/roof/','city/buildings/')):
                link(p,rel)
    for name in ('ground.zip','courts.zip'):
        link(ROOT/'cache/fields'/name,'city/library/'+name)
    app='Chengdu.exe'
    link(ROOT/'成都 Online.exe',app)
    link(ROOT/'SOURCES.md','SOURCES.md')
    server=subprocess.Popen([folder/app,'--serve','--port','0'],stdout=subprocess.PIPE,cwd=folder,encoding='utf8',creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    try:
        url=server.stdout.readline().strip()
        assert urlsplit(url).hostname=='127.0.0.1',url
        print('Testing',url,flush=True)
        env={**os.environ,'VIEWER':url}
        for args in apps:
            subprocess.run(['node',*args],env=env,check=True,cwd=ROOT,timeout=1500)
    finally:
        server.terminate()
        server.wait(timeout=8)


if __name__=='__main__':
    apps=[]
    if '--render-only' not in sys.argv:
        cmd=['scripts/field-check.mjs']
        if '--all' in sys.argv:cmd.append('--all')
        apps.append(cmd)
    if '--render' in sys.argv or '--render-only' in sys.argv:apps.append(['scripts/field-render.mjs'])
    with tempfile.TemporaryDirectory(dir=ROOT/'cache',prefix='pixel-qa-') as root:
        stage(Path(root),apps)