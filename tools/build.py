from pathlib import Path
import collections, hashlib
from disc import d, files, read
from catalog import load, dump, rows, u
from cd import fix
from PIL import Image, ImageDraw, ImageFont
import shutil

src = next(Path().glob("*01).bin"))
raw = bytearray(src.read_bytes())
assert hashlib.sha256(raw).hexdigest() == load("docs/source.json")[src.name]
assert d == b"".join(raw[i + 16 : i + 2064] for i in range(0, len(raw), 2352))
out = Path("work/output")
out.mkdir(exist_ok=True, parents=True)
data = bytearray(d)
t = load("work/translation/en/game.en.json")
font = ImageFont.truetype("arialbd.ttf", 14)
used = set()
for r in rows.values():
    if r["group"] not in ("OPEN", "END", "START", "lore"):
        used.update(c.encode("cp932") for c in r["jp"])


def codes():
    for lead in range(0x85, 0xA0):
        for tail in range(64, 253):
            code = bytes([lead, tail])
            if tail != 127 and code not in used:
                yield code


pool = codes()
tiles = {bytes(32): b"\x81\x40"}


def put(n, a, b):
    start, l = files[n]
    assert 0 <= a <= l - len(b)
    data[start + a : start + a + len(b)] = b


def tile(b):
    if b not in tiles:
        code = tiles[b] = next(pool)
        i = (
            (code[0] - (129 if code[0] < 160 else 193)) * 188
            + code[1]
            - 64
            - (code[1] > 127)
        )
        put("KANJI.FON", 32 * i, b)
    return tiles[b]


def render(s, w, center=False):
    if not s:
        return b"\x81\x40" * w
    assert w > 0 and s.isascii(), s
    x = round(font.getlength(s)) + 2
    im = Image.new("L", (x, 16))
    ImageDraw.Draw(im).text((1, 12), s, font=font, anchor="ls", fill=255)
    if x > w * 16:
        assert x < w * 32, (s, w, x)
        im = im.resize((w * 16, 16), Image.Resampling.LANCZOS)
    buf = Image.new("L", (w * 16, 16))
    buf.paste(im, ((w * 16 - im.width) // 2 if center else 0, 0))
    buf = buf.point(lambda v: 255 if v >= 98 else 0, "1")
    return b"".join(
        tile(buf.crop((i, 0, i + 16, 16)).tobytes()) for i in range(0, w * 16, 16)
    )


def field(r, s):
    jp = r["jp"]
    w = len(jp)
    if r["group"] in ("attacks", "compact", "hud"):
        # Spaces terminate names even inside a fixed-length HUD field.
        assert s and " " not in s, s
        return s.upper().ljust(w).encode("ascii")
    if "~" in s:
        q, y, n = s.split("~")
        return render(q, 8) + render(y, 3) + render("", 2) + render(n, 3)
    if "#" in s:
        a, b = s.split("#")
        p = jp.index("０")
        z = jp.count("０")
        return render(a, p, True) + "０".encode("cp932") * z + render(b[z:], w - p - z)
    assert jp.count("％") == s.count("%"), s
    return b"\x81\x93".join(
        render(y, len(x), r["group"] == "system" and not y.startswith(" "))
        for x, y in zip(jp.split("％"), s.split("%"))
    )


import math


def encode_mes(r, s):
    g = r["group"]
    count = r["jp"].count("％")
    if g in ("OPEN", "END"):
        # Two tiles on the left are outside the scroll window.
        for scale in range(83, 54, -1):
            lines = []
            for para in s.split("|"):
                line = ""
                for word in para.split():
                    new = (line + " " + word).strip()
                    if (font.getlength(new) + 2) * scale > 25600:
                        lines.append(line)
                        line = word
                    else:
                        line = new
                lines.append(line)
            widths = [math.ceil((font.getlength(x) + 2) * scale / 1600) for x in lines]
            if (
                len(lines) <= count
                and sum(widths) * 2 + count + 2 * len(lines) <= r["size"]
            ):
                break
        else:
            raise ValueError(s)
        head = max(0, (count - len(lines)) // 2)
        return (
            [b""] * head
            + [space * 2 + render(x, w) for x, w in zip(lines, widths)]
            + [b""] * (count + 1 - head - len(lines))
        )
    if g == "STAFF":
        lines = r["jp"].split("％")
        if s.endswith("FIN"):
            return [
                b"",
                b"",
                render("Master of Monsters", 16, True),
                render("Neo Generations", 16, True),
                b"",
                render("FIN", 14, True),
            ]
        i = next(i for i, l in enumerate(lines) if l.strip())
        lines = [l.rstrip().encode("cp932") for l in lines]
        lines[i] = render(s, 14, True)
        return lines
    if g == "START":
        assert s.count("%") == count
        if s == "Starting":
            return [render(s, 5)]
        lines = []
        for p in s.split("%"):
            if p in ("Yes", "No"):
                lines.append(space * 5 + render(p, 3))
                continue
            line = ""
            buf = b""
            for word in p.split():
                candidate = (line + " " + word).strip()
                if (font.getlength(candidate) + 2) * 0.79 > 256:
                    w = math.ceil((font.getlength(line) + 2) * 0.79 / 16)
                    buf += render(line, w) + space * (16 - w)
                    line = word
                else:
                    line = candidate
            if line:
                buf += render(line, math.ceil((font.getlength(line) + 2) * 0.79 / 16))
            lines.append(buf)
        return lines
    return [render(s, r["size"] // 2, True)]


def pairs(b):
    return [b[i : i + 2] for i in range(0, len(b), 2)]


space = b"\x81\x40"
br = b"\x81\x93"


def pack(n, group):
    h = int.from_bytes(read(n)[:2], "little")
    table = pairs(read(n)[2:h])
    if n in ("OPEN.MES", "END.MES", "START.MES", "STAFF.MES"):
        freq = collections.Counter(
            v
            for ls in group.values()
            for line in ls
            for v in pairs(line)
            if v not in (space, br)
        )
        table = (
            [space, br] + [v for v, c in freq.most_common(len(table) - 2)] + table
        )[: len(table)]
        assert len(table) * 2 == h - 2
        put(n, 2, b"".join(table))

    def enc(v):
        return bytes([128 + table.index(v)]) if v in table else bytes([v[0] - 32, v[1]])

    for k, ls in group.items():
        r = rows[k]
        lines = [b"".join(enc(v) for v in pairs(line)) for line in ls]
        gap = r["size"] - sum(map(len, lines)) - len(lines) + 1
        if gap < 0:
            print("long", k, -gap, t[k]["en"][:35])
            continue
        widths = [len(x) // 2 for x in ls]
        for _ in range(gap):
            i = min(range(len(lines)), key=lambda i: widths[i])
            lines[i] += enc(space)
            widths[i] += 1
        b = enc(br).join(lines)
        assert len(b) == r["size"], (k, len(b), r["size"])
        put(n, r["offset"], b)
        expected[k] = b


space = b"\x81\x40"
expected = {}
groups = collections.defaultdict(dict)
for k, v in t.items():
    r = rows[k]
    assert v["sha"] == r["sha"]
    if r["group"] == "lore":
        continue
    if r["file"].endswith(".MES"):
        groups[r["file"]][k] = encode_mes(r, v["en"])
        continue
    if r["group"] in ("hud", "attacks"):
        assert len(v.get("short", v["en"])) <= 8, k
    b = field(r, v.get("short", v["en"]))
    assert len(b) == r["size"], (k, v, len(b), r["size"])
    put(r["file"], r["offset"], b)
    expected[k] = b
for n, group in groups.items():
    pack(n, group)

# The game searches the file for a three-digit ID, then skips to CRLF.
# Relocate each profile and rebuild the whole stream, retaining its file size.
import textwrap
from functools import lru_cache


@lru_cache(None)
def half(c):
    im = Image.new("L", (16, 16))
    ImageDraw.Draw(im).text((0, 12), c, font=font, anchor="ls", fill=255)
    w = math.ceil(font.getlength(c))
    im = im.crop((0, 0, w, 16))
    if w > 7:
        im = im.resize((7, 16), Image.Resampling.LANCZOS)
    buf = Image.new("L", (8, 16))
    buf.paste(im, ((8 - im.width) // 2, 0))
    return buf.point(lambda p: 255 if p > 98 else 0, "1").tobytes()


lore = bytearray()
locations = {}
pool = iter(
    bytes((a, c))
    for a in range(0xE0, 0xEA)
    for c in range(64, 253)
    if c != 127 and bytes((a, c)) not in used
)
for k, r in rows.items():
    if r["group"] != "lore":
        continue
    s = t[k]["en"]
    idx = r["unit"]
    name = t[f"MONST.TBL:{182 + 177 * idx:05x}"]["en"]
    header = ("☆No.%03d【%s】" % (idx, name)).encode("cp932")
    lines = textwrap.wrap(s, 36, break_long_words=False, break_on_hyphens=False)
    assert len(lines) <= 6, (idx, lines)

    def pairline(line):
        assert len(line) <= 36
        line = line.ljust(len(line) + len(line) % 2)
        return b"".join(
            tile(bytes(x for z in zip(half(line[i]), half(line[i + 1])) for x in z))
            for i in range(0, len(line), 2)
        )

    record = b"\r\n".join([header] + [pairline(x) for x in lines]) + b"\r\n" * 3
    locations[k] = [len(lore), len(record)]
    expected[k] = record
    lore.extend(record)
assert len(lore) < len(u), (len(lore), len(u))
print("Profiles", len(lore), "bytes")
put("UNTIKU.TBL", 0, lore.ljust(len(u) - 1, b" ") + b"\x1a")


assert len(expected) == len(t)
print(len(t), "records", len(tiles), "tiles")
import labels

labels.apply(put)
if __import__("sys").argv[1:] == ["--dry-run"]:
    if Path("docs/build.json").exists():
        print(
            "Changed sectors relative to source",
            sum(data[i : i + 2048] != d[i : i + 2048] for i in range(0, len(d), 2048)),
        )
    raise SystemExit
dump("work/source/locations.json", locations)
changed = []
for i in range(0, len(data), 2048):
    if d[i : i + 2048] == data[i : i + 2048]:
        continue
    a = i // 2048 * 2352
    sec = raw[a : a + 2352]
    assert fix(sec[:]) == sec
    sec[16:2064] = data[i : i + 2048]
    raw[a : a + 2352] = fix(sec)
    changed.append(i // 2048)
name = "Monsters-0.8.0"
track = out / (name + ".bin")
track.write_bytes(raw)
cue = next(Path().glob("*.cue")).read_text().replace(src.name, track.name)
for p in Path().glob("*.bin"):
    if p != src and not (out / p.name).exists():
        shutil.copyfile(p, out / p.name)
(out / (name + ".cue")).write_text(cue)
check = track.read_bytes()
iso = b"".join(check[i + 16 : i + 2064] for i in range(0, len(check), 2352))
assert iso == data
for k, b in expected.items():
    r = rows[k]
    a = files[r["file"]][0] + locations.get(k, [r["offset"]])[0]
    assert iso[a : a + len(b)] == b
dump(
    "docs/build.json",
    dict(
        version="0.8.0",
        sha256=hashlib.sha256(check).hexdigest(),
        sectors=changed,
        tiles=len(tiles),
        counts=collections.Counter(rows[k]["group"] for k in t),
    ),
)
