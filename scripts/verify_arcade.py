"""Test the freshly built, local release in a new directory, outside its build tree."""
from pathlib import Path
from zipfile import ZipFile, ZIP_STORED, ZIP_DEFLATED
import hashlib
import json
import os
import subprocess
import sys

from package_demo import BASE, DEST, ROOT, SOURCE, checked_path, inventory


def unpack():
    digest = hashlib.sha256(checked_path(DEST).read_bytes()).hexdigest()
    if checked_path(DEST.with_suffix('.zip.sha256')).read_text('utf-8').strip() != digest + '  ' + DEST.name:
        raise ValueError('Checksum file mismatch')
    parent = ROOT / 'cache' / ('verify-' + digest[:12])
    if parent.resolve() != parent:
        raise ValueError('Unexpected verification path')
    parent.mkdir(parents=True, exist_ok=False)
    root = parent / BASE
    names = sorted(inventory())
    path = 'city/library/places.zip'
    with ZipFile(DEST) as archive:
        compact = BASE + '/' + path in archive.namelist()
        if compact:
            models = [name for name in names if name.startswith('city/v2/places/')]
            names = sorted([n for n in names if n not in models] + [path])
        if archive.namelist() != [BASE + '/' + x for x in names]:
            raise ValueError('Unexpected download contents')
        for name in names:
            out = root / name
            if out.resolve() != out or not out.is_relative_to(root):
                raise ValueError(name)
            info = archive.getinfo(BASE + '/' + name)
            if not (0 < info.file_size <= 192 * 1024**2 and info.compress_type in (ZIP_STORED, ZIP_DEFLATED)):
                raise ValueError(name)
            data = archive.read(info)
            if name != path and data != checked_path(SOURCE / name).read_bytes():
                raise ValueError('Does not match local build ' + name)
            out.parent.mkdir(parents=True, exist_ok=True)
            with out.open('xb') as f:
                f.write(data)
        if compact:
            with ZipFile(root / path) as contents:
                if contents.namelist() != [n[len('city/v2/'):] for n in models]:
                    raise ValueError('Unexpected model list')
                for model in models:
                    name = model[len('city/v2/'):]
                    staged = checked_path(SOURCE / model)
                    if contents.getinfo(name).file_size != staged.stat().st_size or contents.read(name) != staged.read_bytes():
                        raise ValueError('Model changed ' + model)
    print('Verified', len(names), 'files under', root.relative_to(ROOT), 'sha256', digest, flush=True)
    return root


def smoke(root):
    exe = root / '成都 Online.exe'
    for action in ('--verify-library', '--self-test'):
        p = subprocess.run([str(exe), action, '--port', '0'], cwd=root,
                           creationflags=subprocess.CREATE_NO_WINDOW, timeout=144, check=False)
        if p.returncode:
            raise RuntimeError(f'{action} failed with {p.returncode}')
    result = json.loads((root / 'checks/v2/desktop.json').read_bytes())
    views = result['views']
    if not result['ok'] or len(views) != 3 or not all(v['engine'].startswith('rust-') for v in views):
        raise ValueError(result.get('message', 'Expected three Rust views'))
    print('WebView2', result['graphics'], [v['ms'] for v in views])


if __name__ == '__main__':
    directory = unpack()
    if os.name == 'nt' and '--unpack-only' not in sys.argv:
        smoke(directory)
