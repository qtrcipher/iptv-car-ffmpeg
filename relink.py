"""Relink the IPTV Car arm64 executable with original or recipient-built FFmpeg archives."""
import argparse
import json
import subprocess
from pathlib import Path

base = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('output', type=Path)
parser.add_argument('--libraries', type=Path, default=base / 'lib')
options = parser.parse_args()
output = options.output.resolve()
output.mkdir(parents=True, exist_ok=True)
if any(output.iterdir()):
    parser.error('Choose an empty output directory.')
libraries = options.libraries.resolve()
for name in ('avformat', 'avcodec', 'avutil'):
    if not (libraries / ('lib' + name + '.a')).is_file():
        parser.error('Missing FFmpeg static archive for ' + name)
objects = json.loads((base / 'objects.json').read_text())
(output / 'link-files').write_text(''.join(str(base / item) + '\n' for item in objects))
def xcrun(*args):
    return subprocess.check_output(['xcrun', '--sdk', 'iphoneos', *args], text=True).strip()
clang = Path(xcrun('--find', 'clang'))
values = dict(BASE=base, OUT=output, LIB=libraries, SDK=xcrun('--show-sdk-path'),
              SWIFT=clang.parent.parent / 'lib/swift')
arguments = [arg.format(**values) for arg in json.loads((base / 'link-options.json').read_text())]
subprocess.run([clang, *arguments], check=True)
