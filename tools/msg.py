import re
from disc import read


def messages(n):
    b = read(n)
    h = int.from_bytes(b[:2], "little")
    table = b[2:h].decode("cp932")
    for m in re.finditer(rb"[\x61-\xff][\x40-\xff]*", b[h:]):
        p = h + m.start()
        s = ""
        try:
            while p < h + m.end():
                v = b[p]
                p += 1
                if v >= 128:
                    s += table[v - 128]
                else:
                    s += bytes([v + 32, b[p]]).decode("cp932")
                    p += 1
            if len(s) > 1 and p == h + m.end():
                yield h + m.start(), len(m.group()), s
        except (IndexError, UnicodeError):
            pass


if __name__ == "__main__":
    for n in ("RESET", "START", "OPEN", "END", "STAFF"):
        r = list(messages(n + ".MES"))
        print(n, len(r))
        for a, l, s in r[: 15 if n in ("RESET", "START") else 1]:
            print(hex(a), l, s.strip()[:80])
