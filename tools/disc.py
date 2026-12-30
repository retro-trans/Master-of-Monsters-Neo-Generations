from pathlib import Path
import re, collections

d = Path("work/source/disc.iso").read_bytes()


def num(i):
    return int.from_bytes(d[i : i + 4], "little")


def directory(i):
    p = num(i + 2) * 2048
    end = p + num(i + 10)
    while p < end:
        if not d[p]:
            p += 2048 - p % 2048
            continue
        n = d[p + 33 : p + 33 + d[p + 32]].decode().split(";")[0]
        if n not in ("\0", "\1"):
            if d[p + 25] & 2:
                yield from directory(p)
            else:
                yield n, (num(p + 2) * 2048, num(p + 10))
        p += d[p]


files = dict(directory(16 * 2048 + 156))


def read(n):
    a, b = files[n]
    return d[a : a + b]


if __name__ == "__main__":
    print(collections.Counter(n.split(".")[-1] for n in files))
    for n, (a, b) in files.items():
        if not re.match(r"M\d|.*\.(PAL|256|B16|TBL)$", n):
            print(n, b, end=" ")
