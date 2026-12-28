"""Rebuild portable Windows ZIP from an explicit file list, then verify its contents."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import io
import zipfile
import re
import hashlib
import json
from third_party import ROOT, collect

SOURCE = ROOT / 'dist/jinli'
BASE = 'Chengdu-Online-Roam'
VERSION = re.search(r'^version\s*=\s*"([^"]+)"', (ROOT/'Cargo.toml').read_text(), re.M)[1]
DEST = SOURCE.parent / f'{BASE}-{VERSION}-win-x64.zip'
DISTRICTS = json.loads((ROOT / 'demo/destinations.json').read_bytes())
IDS = {d['id'] for d in DISTRICTS}
if len(IDS) != len(DISTRICTS) or 'jinli' not in IDS or not all(re.fullmatch(r'[a-z0-9]+', k) for k in IDS):
    raise ValueError('Invalid district list')
MODELS = (IDS - {'jinli'}) | {'wuhou', 'anshun'}


def inventory():
    yield from ['成都 Online.exe', 'README.md', 'SOURCES.md', 'start.py', 'THIRD-PARTY.txt']
    for name in ('THREE', 'LUCIDE'):
        yield f'viewer/{name}-LICENSE.txt'
    for f in sorted((ROOT/'viewer/fonts').rglob('*')):
        if f.suffix in {'.woff2','.css','.txt'} and f.is_file():
            yield f.relative_to(ROOT).as_posix()
    for name in ('app.js', 'index.html', 'engine.wasm', 'seal.svg'):
        yield 'viewer/next/' + name
    for name in 'drive eastRide flight journal life panels play stage teaTable ui walk wingWatch poems'.split():
        yield f'viewer/next/{name}.css'
    for name in ('geometry','summary','roadboards'):
        yield f'city/v2/{name}.json'
    assets = json.loads((ROOT/'demo/art/manifest.json').read_bytes())
    for name in sorted(assets):
        if name in {k+'.glb.br' for k in MODELS}:
            yield 'city/v2/places/' + name[:-3]
        elif re.fullmatch(r'(?:material|sky)/[A-Za-z0-9_]+\.(?:hdr|jpg|json)', name):
            yield 'city/v2/' + name
        else:
            raise ValueError(name)
    for district in DISTRICTS:
        key = district['id']
        folder = '' if key == 'jinli' else key + '/'
        if not 0 <= district['spot'] < district['views'] < 100:
            raise ValueError('Invalid album ' + key)
        for i in range(district['views']):
            yield f'city/v2/thumb/{folder}{i}.jpg'
    for name in 'drive tea hoop lamp bench photo poems'.split():
        yield f'city/v2/journal/{name}.jpg'


def checked_path(path):
    if path.resolve() != path or not path.is_relative_to(ROOT/'dist'):
        raise ValueError('Invalid path ' + str(path))
    return path


def bundles(names):
    """Use the desktop runtime's seekable, CRC-checked library with Python 3.14+.

    The source-only web build keeps the loose files so earlier Python versions
    can serve it, and package builds on older Python use the original inventory.
    """
    if not hasattr(zipfile, 'ZIP_ZSTANDARD'):
        return {}
    models = [n for n in names if n.startswith('city/v2/places/')]
    if set(models) != {f'city/v2/places/{key}.glb' for key in MODELS}:
        raise ValueError('District assets do not match destinations')
    stream = io.BytesIO()
    with ZipFile(stream, 'w', allowZip64=False) as inner:
        for path in models:
            data = checked_path(SOURCE / path).read_bytes()
            if data[:4] != b'glTF' or not 0 < len(data) <= 192 * 1024**2:
                raise ValueError(path)
            item = ZipInfo(path[len('city/v2/'):], date_time=(2026,1,1,0,0,0))
            item.create_system = 0
            item.external_attr = 0x20
            item.compress_type = zipfile.ZIP_ZSTANDARD
            item.compress_level = 18
            inner.writestr(item, data)
    with ZipFile(stream, 'r') as z:
        if z.namelist() != [p[len('city/v2/'):] for p in models]:
            raise ValueError('Incorrect library members')
        for name in z.namelist():
            if z.read(name) != checked_path(SOURCE / 'city/v2' / name).read_bytes():
                raise ValueError('Failed lossless verification ' + name)
    for p in models:
        names.remove(p)
    return {'city/library/places.zip':stream.getvalue()}


def package():
    names = sorted(inventory())
    extras = bundles(names)
    names = sorted(names + list(extras))
    def read(name):
        return extras[name] if name in extras else checked_path(SOURCE / name).read_bytes()
    if len(names) != len(set(names)):
        raise ValueError('Repeated input')
    checked_path(SOURCE / 'THIRD-PARTY.txt').write_bytes(collect().encode())
    temporary = checked_path(DEST.with_suffix('.zip.part'))
    checked_path(DEST)
    total = 0
    with ZipFile(temporary, 'w') as zip:
        for name in names:
            p = checked_path(SOURCE / name)
            data = read(name)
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
            if name in extras:
                zip.writestr(item, data, zipfile.ZIP_STORED)
            else:
                zip.writestr(item, data, ZIP_DEFLATED, compresslevel=8)
            total += len(data)
    with ZipFile(temporary) as zip:
        if zip.namelist() != [BASE+'/'+n for n in names]:
            raise ValueError('ZIP inventory mismatch')
        for n in names:
            if zip.read(BASE+'/'+n) != read(n):
                raise ValueError(n)
    digest = hashlib.sha256(temporary.read_bytes()).hexdigest()
    temporary.replace(DEST)
    checked_path(DEST.with_suffix('.zip.sha256')).write_text(digest+'  '+DEST.name+'\n', encoding='utf-8')
    print(DEST.name, len(names), 'files,', total, '->', DEST.stat().st_size, 'bytes')
    print('SHA256', digest)


if __name__ == '__main__':
    package()