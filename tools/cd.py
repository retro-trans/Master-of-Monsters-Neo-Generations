"""CD-ROM Mode 1 sector integrity."""

import struct

edc = []
forward = []
back = [0] * 256
for x in range(256):
    v = x
    for _ in range(8):
        v = (v >> 1) ^ (0xD8018001 if v & 1 else 0)
    edc.append(v)
    v = (x << 1) ^ (0x11D if x & 128 else 0)
    forward.append(v)
    back[x ^ v] = x


def ecc(buf, major, minor, mult, inc):
    out = bytearray(major * 2)
    for i in range(major):
        j = (i // 2) * mult + i % 2
        a = b = 0
        for _ in range(minor):
            x = buf[j]
            j = (j + inc) % (major * minor)
            a = forward[a ^ x]
            b ^= x
        a = back[forward[a] ^ b]
        out[i] = a
        out[i + major] = a ^ b
    return out


def fix(sec):
    assert sec[15] == 1
    v = 0
    for x in sec[:2064]:
        v = (v >> 8) ^ edc[(v ^ x) & 255]
    sec[2064:2076] = struct.pack("<I8x", v)
    sec[2076:2248] = ecc(sec[12:], 86, 24, 2, 86)
    sec[2248:] = ecc(sec[12:], 52, 43, 86, 88)
    return sec
