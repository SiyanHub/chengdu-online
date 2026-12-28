"""Check the public static build against a separately packaged Windows release.

Build the desktop release first. Then set DEMO_WASM to
dist/jinli/viewer/next/engine.wasm, run npm run pages and this script.
Only files returned by verify() should be published.
"""
import gzip
import hashlib
import io
import re
import zipfile
from check_pages import SITE, check
from package_demo import BASE, ROOT, DEST, MODELS, IDS, inventory, checked_path


def verify():
    manifest = check()
    names = set(manifest)
    shared = {}
    excludes = {'成都 Online.exe', 'start.py', 'README.md'}
    exact = {'.nojekyll', 'index.html', 'cover.js', 'cover.css'}
    for name in inventory():
        if name in excludes or name.endswith('.glb'):
            continue
        key = name.removeprefix('viewer/next/').removeprefix('viewer/')
        if key == 'index.html':
            key = 'play.html'
        if key in exact:
            raise ValueError(key)
        exact.add(key)
        if not key.endswith(('.css', '.js', '.html')):
            shared[key] = name
    paths = checked_path(DEST)
    if hashlib.sha256(paths.read_bytes()).hexdigest()+'  '+paths.name != paths.with_suffix('.zip.sha256').read_text().strip():
        raise ValueError('Release checksum')
    with zipfile.ZipFile(paths) as archive:
        for key, name in shared.items():
            if (SITE/key).read_bytes() != archive.read(BASE+'/'+name):
                raise ValueError('Not in sync with desktop ' + key)
        with zipfile.ZipFile(io.BytesIO(archive.read(BASE+'/city/library/places.zip'))) as models:
            for key in sorted(MODELS):
                pattern = re.compile(r'scenes/'+key+r'-[a-f0-9]{12}\.bin')
                matched = [k for k in names if pattern.fullmatch(k)]
                if len(matched) != 1:
                    raise ValueError(key)
                file, = matched
                exact.add(file)
                digest = manifest[file]
                if not file.endswith('-'+digest[:12]+'.bin'):
                    raise ValueError(file)
                if gzip.decompress((SITE/file).read_bytes()) != models.read('places/'+key+'.glb'):
                    raise ValueError('Scene differs from ZIP ' + key)
    for key in IDS:
        name = 'covers/'+key+'.jpg'
        if (ROOT/'demo/postcards'/(key+'.jpg')).read_bytes() != (SITE/name).read_bytes():
            raise ValueError(name)
        exact.add(name)
    if names != exact:
        raise ValueError(sorted(names ^ exact))
    pattern = rb'(?i)(?:[a-z]:[\\/]+(?:users|program(?: files)?)[\\/]+|/Users/[^/]+/|/home/[^/]+/|github_pat_|gh[pousr]_[A-Za-z0-9]{24,}|BEGIN[ A-Z]*PRIVATE KEY)'
    total = 0
    for key in sorted(names):
        f = SITE/key
        total += f.stat().st_size
        if not (0 < f.stat().st_size < 100_000_000):
            raise ValueError(key)
        if f.suffix in {'.js','.css','.txt','.md','.html','.json','.svg','.wasm'}:
            data = f.read_bytes()
            if key == 'cover.js':
                # The forest garden's scene ID is literally `home`.
                data = re.sub(rb'\./city/v2/thumb/home/[0-9]+\.jpg"', b'"', data)
            if re.search(pattern, data) or re.search(pattern, data.replace(b'\0', b'')):
                raise ValueError('Path or credential in '+key)
    if (SITE/'.nojekyll').read_text().strip() or total > 1_000_000_000:
        raise ValueError('Check inventory')
    print('Static release verified', len(names), 'files', total, 'bytes,', len(MODELS), 'matching GLBs')
    return manifest


if __name__ == '__main__':
    verify()
