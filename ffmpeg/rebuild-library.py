"""Rebuild one FFmpeg slice from the supplied source and recorded configure flags."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tarfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("slice", choices=["iphoneos-arm64", "iphonesimulator-arm64"])
parser.add_argument("output", type=Path)
args = parser.parse_args()
base = Path(__file__).resolve().parent
record = json.loads((base / "ffmpeg-build.json").read_text())
archive = base / "ffmpeg-9.0.2.tar.xz"
if hashlib.sha256(archive.read_bytes()).hexdigest() != record["archive_sha256"]:
    parser.error("source archive checksum differs from the approved record")
root = args.output.resolve()
root.mkdir(parents=True, exist_ok=True)
if any(root.iterdir()):
    parser.error("choose an empty output directory")
with tarfile.open(archive) as source:
    source.extractall(root, filter="data")
sdk = args.slice.split("-")[0]
options = next(s["options"] for s in record["slices"] if s["name"] == args.slice)
def xcrun(*arguments):
    return subprocess.check_output(["xcrun", "--sdk", sdk, *arguments], text=True).strip()
paths = {name: xcrun("--find", tool) for name, tool in
         [("--cc", "clang"), ("--ar", "ar"), ("--ranlib", "ranlib")]}
paths.update({"--sysroot": xcrun("--show-sdk-path"), "--prefix": str(root / "install")})
flags = []
for option in options:
    key = option.split("=", 1)[0]
    flags.append(f"{key}={paths[key]}" if key in paths else option)
work = root / args.slice
work.mkdir()
(work / "src").symlink_to("../ffmpeg-9.0.2", target_is_directory=True)
subprocess.run(["./src/configure", *flags], cwd=work, check=True)
subprocess.run(["make", "-j4"], cwd=work, check=True)
subprocess.run(["make", "install"], cwd=work, check=True)
