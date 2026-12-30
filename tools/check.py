"""Inspect records from the built raw disc and verify untouched sectors."""

from pathlib import Path
import hashlib
from disc import d, files, read
from catalog import load, dump, rows, u
from cd import fix
from PIL import Image
import sys

out = Path("work/output")
info = load("docs/build.json")
raw = (out / ("Monsters-" + info["version"] + ".bin")).read_bytes()
assert hashlib.sha256(raw).hexdigest() == info["sha256"]
iso = b"".join(raw[i + 16 : i + 2064] for i in range(0, len(raw), 2352))


def patched(n):
    a, l = files[n]
    return iso[a : a + l]


t = load("work/translation/en/game.en.json")


def unpack(r):
    n = r["file"]
    a = r["offset"]
    b = patched(n)
    end = a + r["size"]
    if not n.endswith(".MES"):
        return b[a:end]
    h = int.from_bytes(b[:2], "little")
    assert h == int.from_bytes(read(n)[:2], "little")
    z = bytearray()
    while a < end:
        c = b[a]
        a += 1
        if c >= 128:
            i = (c - 128) * 2 + 2
            assert i < h
            z += b[i : i + 2]
        else:
            assert 97 <= c <= 127 and a < end
            z += bytes((c + 32, b[a]))
            a += 1
    return bytes(z)


def decode(k):
    r = rows[k]
    b = unpack(r)
    if r["group"] in ("attacks", "compact", "hud"):
        assert b.rstrip().decode("ascii") == t[k].get("short", t[k]["en"]).upper()
        return []
    if r["group"] == "lore":
        a, l = locations[k]
        rec = patched("UNTIKU.TBL")[a : a + l]
        head, body = rec.split(b"\r\n", 1)
        assert ("%03d" % r["unit"]).encode() in head and body.endswith(b"\r\n" * 3)
        content = body[:-6].split(b"\r\n")
        assert len(content) <= 6 and all(
            len(line) <= 36 and not len(line) % 2 for line in content
        )
        b = b"\x81\x93".join(content)
    lines = [[]]
    for i in range(0, len(b), 2):
        a, c = b[i : i + 2]
        if (a, c) == (129, 147):
            lines.append([])
            continue
        assert (129 <= a <= 159 or 224 <= a <= 233) and 64 <= c <= 252 and c != 127, (
            k,
            a,
            c,
        )
        j = ((a - (129 if a < 160 else 193)) * 188 + c - 64 - (c > 127)) * 32
        glyph = patched_font[j : j + 32]
        assert len(glyph) == 32
        assert any(glyph) or (a, c) == (129, 64), k
        lines[-1].append(glyph)
    if r["group"] != "lore":
        assert len(lines) == r["jp"].count("％") + 1, k
    return lines


locations = load("work/source/locations.json")
patched_font = patched("KANJI.FON")


def preview(k):
    lines = decode(k)
    if not lines:
        return
    im = Image.new("1", (max(20, max(map(len, lines))) * 16, 16 * len(lines)))
    for y, line in enumerate(lines):
        for x, g in enumerate(line):
            im.paste(Image.frombytes("1", (16, 16), g), (x * 16, y * 16))
    im.save("work/source/" + k.replace(":", "-") + ".png")


if len(sys.argv) > 1:
    for k, r in rows.items():
        if (
            sys.argv[1].lower()
            in (
                k
                + " "
                + r["jp"]
                + " "
                + t.get(k, {}).get("en", "")
                + " "
                + t.get(k, {}).get("short", "")
            ).lower()
        ):
            print(k, r["group"], t.get(k, {}).get("en", "retained"))
            preview(k)
else:
    clean = next(Path(".").glob("*01).bin")).read_bytes()
    assert len(clean) == len(raw)
    assert (
        hashlib.sha256(clean).hexdigest()
        == load("docs/source.json")[next(Path().glob("*01).bin")).name]
    )
    changes = []
    for a in range(0, len(raw), 2352):
        sec = raw[a : a + 2352]
        if sec == clean[a : a + 2352]:
            continue
        assert sec[:16] == clean[a : a + 16] and fix(bytearray(sec)) == sec
        changes.append(a // 2352)
    assert info["sectors"] == changes
    allowed = bytearray(len(d))

    def mark(n, a, l):
        i = files[n][0] + a
        allowed[i : i + l] = bytes([1]) * l

    mark("UNTIKU.TBL", 0, len(u))
    mark("KANJI.FON", 0, len(patched_font))
    for n in ["STAFF.MES", "OPEN.MES", "END.MES", "START.MES"]:
        mark(n, 2, int.from_bytes(read(n)[:2], "little") - 2)
    for item in load("work/ui/labels.json"):
        n = item["file"]
        mark(n, 0, len(read(n)))
    for k, r in rows.items():
        lines = decode(k)
        if k in t:
            mark(r["file"], r["offset"], r["size"])
            assert r["sha"] == t[k]["sha"]
            if r["group"] in ("END", "OPEN"):
                assert all(len(x) <= 18 and not any(b"".join(x[:2])) for x in lines), k
        else:
            assert not r["jp"].replace("％", "").strip() or "ＬＯＡＤ" in r["jp"]
    for i in changes:
        a = i * 2048
        assert all(allowed[j] or iso[j] == d[j] for j in range(a, a + 2048))
    for name, h in load("docs/source.json").items():
        if name.endswith(".bin") and "01).bin" not in name:
            assert hashlib.sha256((out / name).read_bytes()).hexdigest() == h
    audit = {}
    for k, r in rows.items():
        a, l = locations.get(k, (r["offset"], r["size"]))
        stored = patched(r["file"])[a : a + l]
        status = "translated"
        if k not in t:
            status = "already English" if r["group"] == "RESET" else "spacing only"
            assert stored == read(r["file"])[a : a + l]
        audit[k] = dict(
            category=r["group"],
            source=r["sha"],
            output=hashlib.sha256(stored).hexdigest(),
            offset=a,
            size=l,
            status=status,
        )
    dump("docs/records.json", audit)
    print(
        len(t),
        "translated,",
        len(rows) - len(t),
        "retained,",
        len(changes),
        "changed sectors",
    )
