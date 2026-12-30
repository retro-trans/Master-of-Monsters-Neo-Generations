from atlas import graphic
from PIL import Image
from pathlib import Path
from PIL import ImageDraw, ImageFont
from catalog import dump
from disc import read


def terrain_headers(put, records):
    # Fifteen 32px icons share a direct-color strip with a 16px caption row.
    name = "CHIIDOM1.B16"
    src = read(name)
    assert len(src) == 480 * 40 * 2
    captions = ("Plain", "Sea", "River", "Forest", "Mt.", "Volc.", "Snow", "Ice Mt",
                "Tower", "Wall", "Keep", "Castle", "Shrine", "Sky", "Under")
    ink = Image.new("1", (480, 16))
    font = ImageFont.truetype("arialbd.ttf", 10)
    for i, caption in enumerate(captions):
        mask = Image.new("L", (64, 16))
        ImageDraw.Draw(mask).text((0, 0), caption, font=font, fill=255, anchor="lt")
        mask = mask.crop(mask.getbbox())
        if mask.width > 28:
            mask = mask.resize((28, mask.height), Image.Resampling.LANCZOS)
        ink.paste(mask.point(lambda x: 255 if x >= 100 else 0, "1"),
                  (32*i + (32-mask.width)//2, (16-mask.height)//2))
        records.append(dict(file=name, x=32*i, y=24, w=32, h=16, text=caption))
    # Reuse the source's transparent, shadow and foreground RGB555 words.
    pixels = bytearray(480 * 16 * 2)
    for y in range(15):
        for x in range(479):
            if ink.getpixel((x, y)):
                a = (480*y+x)*2
                pixels[a:a+2] = bytes.fromhex("7b9a")
                pixels[a+962:a+964] = bytes.fromhex("1cc7")
    put(name, 480*24*2, pixels)


def apply(put):
    Path("work/ui").mkdir(parents=True, exist_ok=True)
    records = []
    sheet = Image.new("RGB", (640, 448))

    def label(x, y, w, h, text, pt=12):
        records.append(dict(file=n + ".256", x=x, y=y, w=w, h=h, text=text))
        # Use palette colors rather than assuming all panels share indices.
        palette = im.getpalette()
        def index(rgb):
            return next(i for i in range(256) if palette[3*i:3*i+3] == rgb)
        color = index([216, 232, 224])
        background = index([0, 40, 48] if n in saves else [24, 48, 64])
        f = ImageFont.truetype("arialbd.ttf", pt)
        mask = Image.new("L", (180, 24))
        ImageDraw.Draw(mask).text((0, 0), text, font=f, fill=255, anchor="lt")
        mask = mask.crop(mask.getbbox())
        if mask.width > w - 1:
            mask = mask.resize((w - 1, mask.height), Image.Resampling.LANCZOS)
        assert mask.height <= h
        im.paste(background, (x, y, x + w, y + h))
        im.paste(
            color,
            (x + (w - mask.width) // 2, y + (h - mask.height) // 2),
            mask.point(lambda p: 255 if p > 100 else 0),
        )

    saves = dict(
        DATASAVE="SAVE GAME",
        DATALOAD="LOAD GAME",
        MAPSAVE="SAVE MAP",
        MAPROAD="LOAD MAP",
        BUTAROAD="LOAD SQUAD",
    )
    tables = dict(
        BUKI01="WEAPONS",
        BUTAI01="SQUAD",
        KIHON01="BASE STATS",
        SHOKAN01="SUMMON",
        HAICI01="DEPLOY",
    )
    for i, (n, s) in enumerate(
        {
            **saves,
            **tables,
            "BUTAIS": "REMOVE UNIT",
            "CHI00": "TERRAIN DEF",
            "IDO00": "MOVEMENT",
        }.items()
    ):
        im = graphic(n, 320 if n in saves or n == "BUTAIS" else 304)
        if n in saves:
            label(98, 18, 122, 12, s, 13)
        elif n in tables:
            label(112, 8, 76, 12, s)
        elif n == "BUTAIS":
            label(120, 16, 76, 12, s, 11)
        else:
            label(105, 6, 94, 11, s)
            label(8, 45, 33, 11, "TYPE", 10)
            im.paste(55, (9, 62, 41, 204))
            for j, v in enumerate(
                [
                    "Master",
                    "G. Mstr",
                    "High",
                    "Low",
                    "Land",
                    "Forest",
                    "Fire",
                    "Ice",
                    "River",
                    "Shoal",
                    "Sea",
                ]
            ):
                label(9, 62 + 13 * j, 32, 12, v, 10)
        put(n + ".256", 0, im.tobytes())
        if n in ("CHI00", "SHOKAN01"):
            sheet.paste(im, (0 if n == "CHI00" else 320, 0))
        if n in ("DATASAVE", "BUTAIS"):
            sheet.paste(im, (0 if n == "DATASAVE" else 320, 224))
    terrain_headers(put, records)
    dump("work/ui/labels.json", records)
    sheet.save("work/ui/tables.png")


if __name__ == "__main__":
    apply(lambda *args: None)
