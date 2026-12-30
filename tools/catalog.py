from pathlib import Path
import collections, re
from disc import files, read
from msg import messages
import json, hashlib


def dump(path, data):
    Path(path).write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )


def load(path):
    return json.loads(Path(path).read_text(encoding="utf8"))


rows = {}


def add(n, a, l, s, group):
    raw = read(n)[a : a + l]
    rows[f"{n}:{a:05x}"] = dict(
        file=n, offset=a, size=l, jp=s, group=group, sha=hashlib.sha256(raw).hexdigest()
    )


for n in files:
    if n.endswith(".MES"):
        for a, l, s in messages(n):
            if read(n)[a - 1] != 6:
                add(n, a, l, s, n[:-4])
b = read("A.BIN")
for a in range(0x5D3F0, 0x5EED0, 20):
    add("A.BIN", a, 16, b[a : a + 16].decode("cp932"), "attacks")
for start, end, g in [
    (0x5C5B8, 0x5CF54, "system"),
    (0x5CF54, 0x5D3C0, "items"),
    (0x5EEEC, 0x5F9F0, "units"),
    (0x5FDDC, 0x601E0, "menu"),
]:
    for m in re.finditer(rb"(?:[\x81-\x9f\xe0-\xef][\x40-\xfc])+(?=\0)", b[start:end]):
        add("A.BIN", start + m.start(), len(m.group()), m.group().decode("cp932"), g)
for lo, hi in [(0x5FA40, 0x5FB3C), (0x60B64, 0x60F58)]:
    for m in re.finditer(rb"[\x20-\x7e\xa1-\xdf]+\0", b[lo:hi]):
        if any(0xA6 <= v <= 0xDD and v != 0xB0 for v in m.group()):
            add(
                "A.BIN",
                lo + m.start(),
                len(m.group()) - 1,
                m.group()[:-1].decode("cp932"),
                "compact",
            )
# Original English spelling error in the editor.
add("A.BIN", 0x5FB3C, 6, b[0x5FB3C:0x5FB42].decode("ascii"), "compact")
a = 0x5C3FC
add("A.BIN", a, 24, b[a : a + 24].decode("cp932"), "system")
for m in re.finditer(rb'(?m)^(\d{3}),"([^"]{16})"', read("MONST.TBL")):
    add("MONST.TBL", m.start(2), 16, m[2].decode("cp932"), "hud")
u = read("UNTIKU.TBL")
for m in re.finditer(rb"(?ms)^\x81\x99.*?(?=^\x81\x99|\x1a)", u):
    s = m[0].decode("cp932")
    add("UNTIKU.TBL", m.start(), len(m[0]), s, "lore")
    rows[next(reversed(rows))]["unit"] = int(s.split("【")[0][-3:])
if __name__ == "__main__":
    dump("work/source/records.json", rows)
    dump("docs/files.json", files)
    print(collections.Counter(r["group"] for r in rows.values()))
