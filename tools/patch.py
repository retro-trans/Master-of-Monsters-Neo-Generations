"""Create a Track 01 xdelta and verify a clean application."""

from pathlib import Path
import hashlib, json, subprocess, sys, tempfile

tool = sys.argv[1] if len(sys.argv) > 1 else "xdelta3"
source = next(Path(".").glob("*01).bin"))
out = Path("work/output")
track = out / ("Monsters-" + json.loads(Path("docs/build.json").read_text())["version"] + ".bin")
patch = track.with_suffix(".xdelta")


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


assert digest(source) == json.loads(Path("docs/source.json").read_text())[source.name]
assert digest(track) == json.loads(Path("docs/build.json").read_text())["sha256"]
subprocess.run([tool, "-e", "-f", "-s", source, track, patch], check=True)
with tempfile.TemporaryDirectory(dir="work/source") as tmp:
    rebuilt = Path(tmp) / "track.bin"
    subprocess.run([tool, "-d", "-s", source, patch, rebuilt], check=True)
    assert rebuilt.read_bytes() == track.read_bytes()
print("Verified", patch, digest(patch))
