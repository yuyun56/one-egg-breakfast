#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast.

Writes /output/entry.png: a plated one-egg breakfast drawn
procedurally with only the Python standard library.
The legendary line: One egg, cold pan, low heat: fold it slow
like a secret, salt it at the very end, and plate it like the
morning owes you a legend.
"""
import math
import os
import struct
import zlib

LINE = ("One egg, cold pan, low heat: fold it slow like a secret, "
        "salt it at the very end, and plate it like the morning "
        "owes you a legend.")
W = 768  # canvas width, within the 1024px gate
H = 768  # canvas height, within the 1024px gate


def render():
    cx, cy = W / 2.0, H * 0.47
    herb = [(cx + dx, cy + dy) for dx, dy in
            [(-90, -60), (-40, 30), (20, -80), (70, 10), (110, -40),
             (-130, 20), (40, 70), (-20, -20), (90, 60), (-70, 90)]]
    rows = []
    for y in range(H):
        row = bytearray()
        row.append(0)
        vy = y / H
        for x in range(W):
            vx = x / W
            # warm linen background with a soft radial glow
            r = 238 - int(28 * vy)
            g = 224 - int(30 * vy)
            b = 198 - int(26 * vy)
            dcen = math.hypot(vx - 0.5, vy - 0.44)
            glow = max(0.0, 1.0 - dcen * 1.6)
            r = min(255, r + int(14 * glow))
            g = min(255, g + int(12 * glow))
            # plate shadow, then plate
            ds = math.hypot(x - (cx + 14), y - (cy + 22))
            if ds < 285:
                r, g, b = r - 38, g - 36, b - 30
            dp = math.hypot(x - cx, y - cy)
            if dp < 278:
                shade = int(18 * (dp / 278.0))
                r, g, b = 252 - shade, 250 - shade, 244 - shade
                if dp > 218:
                    r, g, b = r - 16, g - 16, b - 14
            if dp < 218:
                # toast: rotated rounded slab under the egg
                tx = (x - cx) * 0.985 + (y - cy) * 0.17
                ty = -(x - cx) * 0.17 + (y - cy) * 0.985
                if abs(tx) < 150 and abs(ty) < 96:
                    edge = max(abs(tx) / 150.0, abs(ty) / 96.0)
                    cr = 198 - int(40 * edge)
                    r, g, b = cr, int(cr * 0.72), int(cr * 0.42)
                # avocado fan, left
                for i in range(5):
                    ax = cx - 128 + i * 17
                    ay = cy + 62 - abs(i - 2) * 9
                    da = math.hypot((x - ax) / 26.0, (y - ay) / 52.0)
                    if da < 1.0:
                        if da > 0.78:
                            r, g, b = 74, 122, 52
                        else:
                            r, g, b = 168, 205, 118
                # cherry tomatoes, right
                for tx2, ty2 in [(128, 58), (158, 8), (118, -2)]:
                    dt = math.hypot(x - (cx + tx2), y - (cy + ty2))
                    if dt < 27:
                        r, g, b = 198, 52, 38
                        if math.hypot(x - (cx + tx2 - 8),
                                      y - (cy + ty2 - 9)) < 8:
                            r, g, b = 255, 170, 150
                # folded egg: overlapping golden folds
                folds = [(-52, -28, 96, 62), (28, -44, 104, 66),
                         (-6, 12, 118, 70), (62, 26, 82, 52),
                         (-78, 22, 78, 50)]
                for fi, (fx, fy, frx, fry) in enumerate(folds):
                    de = math.hypot((x - (cx + fx)) / frx,
                                    (y - (cy + fy)) / fry)
                    if de < 1.0:
                        base = 246 - fi * 7 - int(26 * de)
                        r = base
                        g = int(base * 0.82)
                        b = int(base * 0.38)
                # soft egg white rim
                dw = math.hypot((x - cx) / 148.0, (y - cy) / 108.0)
                if 0.94 < dw < 1.04:
                    r, g, b = 253, 248, 232
                # runny yolk, glossy
                dy2 = math.hypot(x - (cx + 6), y - (cy - 14))
                if dy2 < 47:
                    r, g, b = 248, 158, 24
                    if dy2 < 30:
                        r, g, b = 252, 178, 44
                    if math.hypot(x - (cx - 8), y - (cy - 30)) < 13:
                        r, g, b = 255, 226, 150
                # herbs and pepper flecks
                for hx, hy in herb:
                    if math.hypot(x - hx, y - hy) < 4:
                        r, g, b = 52, 128, 54
                # steam: soft white wisps above the plate
            for sx, sy, sr in [(cx - 60, cy - 218, 30),
                               (cx + 6, cy - 248, 36),
                               (cx + 70, cy - 214, 28)]:
                dsteam = math.hypot(x - sx, y - sy)
                if dsteam < sr:
                    a = (1.0 - dsteam / sr) * 0.35
                    r = int(r + (255 - r) * a)
                    g = int(g + (255 - g) * a)
                    b = int(b + (255 - b) * a)
            row.extend((max(0, min(255, r)), max(0, min(255, g)),
                        max(0, min(255, b))))
        rows.append(bytes(row))
    raw = b"".join(rows)
    return png_bytes(raw)


def png_bytes(raw):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 6))
            + chunk(b"IEND", b""))


def main():
    assert len(LINE) <= 200
    print(LINE)
    data = render()
    assert len(data) <= 1048576
    out = "/output"
    try:
        os.makedirs(out, exist_ok=True)
        path = os.path.join(out, "entry.png")
        with open(path, "wb") as fh:
            fh.write(data)
    except OSError:
        os.makedirs("output", exist_ok=True)
        with open(os.path.join("output", "entry.png"), "wb") as fh:
            fh.write(data)
    print(f"wrote entry.png ({len(data)} bytes)")


if __name__ == "__main__":
    main()
