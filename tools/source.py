from pathlib import Path
import hashlib, json


def hashfile(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


root = Path(".")
paths = sorted(root.glob("*.bin")) + list(root.glob("*.cue"))
assert len(paths) == 15
hashes = {p.name: hashfile(p) for p in paths}
manifest = Path("docs/source.json")
if manifest.exists():
    assert hashes == json.loads(manifest.read_text())
else:
    manifest.write_text(json.dumps(hashes, indent=2))
raw = paths[0].read_bytes()
assert raw[16:32] == b"SEGA SEGASATURN " and raw[48:64] == b"T-6301G   V1.003"
Path("work/source").mkdir(parents=True, exist_ok=True)
Path("work/source/disc.iso").write_bytes(
    b"".join(raw[i + 16 : i + 2064] for i in range(0, len(raw), 2352))
)
