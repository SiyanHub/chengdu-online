"""Rebuild portable Windows ZIP from an explicit file list, then verify its contents."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import re
import hashlib
import json
from third_party import ROOT, collect

SOURCE = ROOT / 'dist/jinli'
BASE = 'Chengdu-Online-Jinli'
VERSION = re.search(r'^version\s*=\s*"([^"]+)"', (ROOT/'Cargo.toml').read_text(), re.M)[1]
DEST = SOURCE.parent / f'{BASE}-{VERSION}-win-x64.zip'


def inventory():
    yield from ['成都 Online.exe', 'README.md', 'SOURCES.md', 'start.py', 'THIRD-PARTY.txt']
    for name in ('THREE', 'LUCIDE'):
        yield f'viewer/{name}-LICENSE.txt'
    for f in sorted((ROOT/'viewer/fonts').rglob('*')):
        if f.suffix in {'.woff2','.css','.txt'} and f.is_file():
            yield f.relative_to(ROOT).as_posix()
    for name in ('app.js', 'index.html', 'engine.wasm', 'seal.svg'):
        yield 'viewer/next/' + name
    for name in 'drive flight journal life panels play stage ui walk'.split():
        yield f'viewer/next/{name}.css'
    for name in ('geometry','summary','roadboards'):
        yield f'city/v2/{name}.json'
    assets = json.loads((ROOT/'demo/art/manifest.json').read_bytes())
    for name in sorted(assets):
        if name in {'wuhou.glb.br','anshun.glb.br'}:
            yield 'city/v2/places/' + name[:-3]
        elif re.fullmatch(r'(?:material|sky)/[A-Za-z0-9_]+\.(?:hdr|jpg|json)', name):
            yield 'city/v2/' + name
        else:
            raise ValueError(name)
    for i in range(10):
        yield f'city/v2/thumb/{i}.jpg'
    for name in 'drive tea hoop lamp bench photo'.split():
        yield f'city/v2/journal/{name}.jpg'


def checked_path(path):
    if path.resolve() != path or not path.is_relative_to(ROOT/'dist'):
        raise ValueError('Invalid path ' + str(path))
    return path


def package():
    names = sorted(inventory())
    if len(names) != len(set(names)):
        raise ValueError('Repeated input')
    checked_path(SOURCE / 'THIRD-PARTY.txt').write_bytes(collect().encode())
    temporary = checked_path(DEST.with_suffix('.zip.part'))
    checked_path(DEST)
    total = 0
    with ZipFile(temporary, 'w') as zip:
        for name in names:
            p = checked_path(SOURCE / name)
            data = p.read_bytes()
            if not data:
                raise ValueError('Empty asset ' + name)
            if p.suffix in {'.exe', '.wasm', '.js','.css','.txt','.md','.html','.json','.py','.svg'}:
                # Panic locations and PDB names can otherwise include a local account.
                pattern = rb'(?i)(?:[a-z]:[\\/]+(?:users|program(?: files)?)[\\/]+|/Users/[^/]+/|/home/[^/]+/|github_pat_|ghp_[A-Za-z0-9]{24,})'
                if any(re.search(pattern, b) for b in (data, data.replace(b'\0', b''))):
                    raise ValueError(f'Local path or token found in {name}. Build with --remap-path-prefix.')
            if name.endswith('.glb') and data[:4] != b'glTF':
                raise ValueError(name)
            if name.endswith('.wasm') and data[:4] != b'\0asm':
                raise ValueError(name)
            item = ZipInfo(f'{BASE}/{name}', date_time=(2026,1,1,0,0,0))
            item.create_system = 0
            item.external_attr = 0x20
            zip.writestr(item, data, ZIP_DEFLATED, compresslevel=7)
            total += len(data)
    with ZipFile(temporary) as zip:
        if zip.namelist() != [BASE+'/'+n for n in names]:
            raise ValueError('ZIP inventory mismatch')
        for n in names:
            if zip.read(BASE+'/'+n) != (SOURCE/n).read_bytes():
                raise ValueError(n)
    digest = hashlib.sha256(temporary.read_bytes()).hexdigest()
    temporary.replace(DEST)
    checked_path(DEST.with_suffix('.zip.sha256')).write_text(digest+'  '+DEST.name+'\n', encoding='utf-8')
    print(DEST.name, len(names), 'files,', total, '->', DEST.stat().st_size, 'bytes')
    print('SHA256', digest)


if __name__ == '__main__':
    package()