"""Tạo public/icon-192.png và icon-512.png (nền #FAF8F4, vòng tròn xanh trời). Chỉ dùng stdlib.
Chạy: python3 dev/tao_icon.py"""
import math, struct, zlib, pathlib

def png(n):
    bg, ring, dot = (0xFA, 0xF8, 0xF4), (0x38, 0xBD, 0xF8), (0x7D, 0xD3, 0xFC)
    c, rows = n / 2, []
    for y in range(n):
        row = bytearray([0])
        for x in range(n):
            d = math.hypot(x + .5 - c, y + .5 - c) / n
            col = bg
            if 0.22 <= d <= 0.34: col = ring
            elif d < 0.12: col = dot
            row += bytes(col)
        rows.append(bytes(row))
    def chunk(t, b):
        return struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', n, n, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(b''.join(rows), 9)) + chunk(b'IEND', b''))

out = pathlib.Path(__file__).resolve().parent.parent / 'public'
for n in (192, 512):
    (out / f'icon-{n}.png').write_bytes(png(n))
