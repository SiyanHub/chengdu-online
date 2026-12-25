"""Collect dependency notices for a Windows distribution. No absolute build paths."""
from pathlib import Path
from collections import defaultdict
import json
import subprocess
import hashlib

ROOT = Path(__file__).resolve().parents[1]
NOTICES = ROOT / 'demo/notices'
TARGET = 'x86_64-pc-windows-msvc'


def load_metadata(platform, desktop=False):
    args = ['cargo', 'metadata', '--format-version', '1', '--locked', '--filter-platform', platform]
    if desktop:
        args.extend(['--features', 'desktop'])
    return json.loads(subprocess.check_output(args, cwd=ROOT))['packages']


def license_files(p):
    base = Path(p['manifest_path']).parent
    paths = [f for f in base.iterdir() if f.is_file()
             and f.name.upper().startswith(('LICENSE', 'COPY', 'NOTICE', 'UNLICENSE'))
             and f.suffix != '.spdx']
    if p.get('license_file'):
        paths.append(base / p['license_file'])
    if p['name'] == 'zstd-sys':
        paths.append(base / 'zstd/LICENSE')
    if p['name'].startswith('webview2-com'):
        paths.append(NOTICES / 'webview2-rs-MIT.txt')
    if not paths:
        raise ValueError('Missing licensing information for ' + p['name'])
    return sorted(set(paths), key=lambda f: f.name)


def collect():
    packages = {p['id']: p for p in load_metadata(TARGET, True) + load_metadata('wasm32-unknown-unknown')
                if p['source'] is not None}
    out = ['Chengdu Online | Windows and WebAssembly', '',
           'Notices for dependencies, including build-time tools. Each component retains its own terms.',
           'The exact dependency sources, versions and checksums are recorded in Cargo.lock.',
           'WebView2 bindings: https://github.com/wravery/webview2-rs/tree/edc2caf886175ccaebe86078c9cfe1ae2a187328',
           'WebView2 loader: https://www.nuget.org/packages/Microsoft.Web.WebView2/1.0.3800.47',
           'The separately installed WebView2 Runtime is not bundled.', '']
    texts = defaultdict(list)
    for p in sorted(packages.values(), key=lambda q:(q['name'], q['version'])):
        label = p['name'] + ' ' + p['version']
        out.append('  ' + label + '  |  ' + (p['license'] or 'see below'))
        for file in license_files(p):
            data = file.read_text(encoding='utf-8-sig').strip()
            if label not in texts[data]:
                texts[data].append(label)
    for path in sorted(NOTICES.glob('WebView2-1.0.3800.47-*.txt')):
        texts[path.read_text(encoding='utf-8-sig').strip()].append('Microsoft.Web.WebView2 1.0.3800.47')
    for body, names in texts.items():
        out.extend(['', '-'*75, ', '.join(names), '', body])
    return '\n'.join(out)+'\n'


if __name__ == '__main__':
    data = collect().encode()
    target = ROOT / 'dist/jinli/THIRD-PARTY.txt'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    print('Notices', len(data), hashlib.sha256(data).hexdigest())