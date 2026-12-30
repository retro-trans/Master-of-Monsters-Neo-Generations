from disc import files, read
from PIL import Image


def graphic(n, w, pal=None):
    b = read(n + ".256")
    im = Image.frombytes("P", (w, len(b) // w), b)
    p = read((pal or n) + ".PAL")
    im.putpalette(
        bytes(
            ((int.from_bytes(p[i : i + 2], "big") >> j) & 31) * 8
            for i in range(0, 512, 2)
            for j in (0, 5, 10)
        )
    )
    return im


if __name__ == "__main__":
    sheet = Image.new("RGB", (960, 224 * 5))
    for i, n in enumerate(
        "DATASAVE BUTAIS CHI00 BUKI01 KIHON01 SAKU SHOKAN01 MAPROAD KOBE SINKA JIIN JIIN1 MAIN MAIN_M TAISEN".split()
    ):
        w = 304 if files[n + ".256"][1] == 63232 else 320
        im = graphic(n, w, "MAIN" if n == "MAIN_M" else None)
        sheet.paste(im, (320 * (i % 3), 224 * (i // 3)))
    sheet.save("work/source/atlas.png")
