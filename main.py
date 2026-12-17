#!/usr/bin/env python3
"""Night Shift Operator mission patch: 1024x1024 entry.png, pure stdlib."""
import math, os, struct, zlib
W = 1024
NAVY, NAVY2, CREAM = (11,29,58), (16,42,82), (244,231,199)
ORANGE, RED, GOLD = (238,108,42), (198,52,48), (242,178,52)
TEAL, INK = (64,196,196), (8,16,34)
buf = bytearray(W * W * 3)
def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, x0), min(W, x1)
    if x1 <= x0: return
    row = bytes(c) * (x1 - x0)
    for y in range(max(0, y0), min(W, y1)):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row
def disc(cx, cy, r, c, y0=None, y1=None):
    for y in range(max(cy - r, y0 or 0), min(cy + r + 1, y1 or W)):
        dx = int(math.sqrt(max(0, r * r - (y - cy) ** 2)))
        rect(cx - dx, y, cx + dx + 1, y + 1, c)
def line(x0, y0, x1, y1, w, c):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(n + 1):
        disc(x0 + (x1 - x0) * s // n, y0 + (y1 - y0) * s // n, w, c)
def star(cx, cy, r, c):
    for dy in range(-r, r + 1):
        w = r - abs(dy)
        rect(cx - w, cy + dy, cx + w + 1, cy + dy + 1, c)
    rect(cx - r, cy - 2, cx + r + 1, cy + 3, c)
# 5x7 glyphs packed as 35-bit ints, row-major, MSB first.
FONT = {'N':'8s4nmlt','I':'6ywdqq6','G':'76byipb','H':'8nmknjl',
'T':'fcs3z44','S':'7nj2num','F':'fjnugi8','O':'76cgs32',
'P':'f2h63v4','E':'fjnugin','R':'f2h672p','A':'76cqm29',
'0':'76dsppq','3':'etb7xha',':':'2aeqo0',' ':'0'}
def glyph(ch, x, y, s, c):
    v = int(FONT[ch], 36)
    for i in range(35):
        if v >> (34 - i) & 1:
            rect(x + i % 5 * s, y + i // 5 * s,
                 x + (i % 5 + 1) * s, y + (i // 5 + 1) * s, c)
def text(s, cx, y, scale, c):
    x = cx - (len(s) * 6 * scale - scale) // 2
    for ch in s:
        glyph(ch, x, y, scale, c)
        x += 6 * scale
def arc_text(s, cx, cy, radius, scale, c):
    for i, ch in enumerate(s):
        a = math.radians((i - (len(s) - 1) / 2) * 9.5)
        glyph(ch, int(cx + radius * math.sin(a)) - 5 * scale // 2,
              int(cy - radius * math.cos(a)) - 7 * scale // 2, scale, c)
def draw():
    cx = cy = 512
    rect(0, 0, W, W, NAVY)
    disc(cx, cy, 486, CREAM)
    disc(cx, cy, 452, ORANGE)
    disc(cx, cy, 440, NAVY2)
    for deg in range(0, 360, 6):
        a = math.radians(deg)
        disc(int(cx + 468 * math.cos(a)), int(cy + 468 * math.sin(a)), 5, NAVY)
    for y0, y1, c in [(170,300,GOLD),(300,395,ORANGE),
                      (395,470,RED),(470,540,(150,44,66))]:
        disc(cx, 470, 300, c, y0, y1)
    seed = 1234567
    for _ in range(90):
        seed = (seed * 1103515245 + 12345) % 2**31
        x = 90 + seed % 844
        seed = (seed * 1103515245 + 12345) % 2**31
        y = 90 + seed % 700
        if (x-cx)**2 + (y-cy)**2 <= 425**2 and (x-cx)**2 + (y-470)**2 >= 315**2:
            star(x, y, 3 + seed % 4, CREAM)
    disc(738, 272, 48, CREAM)
    disc(764, 256, 42, NAVY2)
    arc_text("NIGHT SHIFT", cx, cy, 382, 8, CREAM)
    for ex in (338, 686):
        disc(ex, 460, 42, ORANGE)
        disc(ex, 460, 20, CREAM)
    rect(356, 360, 668, 580, CREAM)
    disc(cx, 360, 156, CREAM, 204, 420)
    rect(386, 392, 638, 552, INK)
    disc(cx, 392, 126, INK, 266, 450)
    for ex in (462, 562):
        disc(ex, 452, 30, TEAL)
        disc(ex, 452, 12, CREAM)
    rect(466, 516, 558, 528, TEAL)
    rect(466, 504, 478, 528, TEAL)
    rect(546, 504, 558, 528, TEAL)
    line(690, 496, 600, 542, 7, CREAM)
    disc(594, 544, 13, ORANGE)
    rect(472, 580, 552, 616, CREAM)
    for y in range(616, 716):
        half = 150 + (y - 616) * 110 // 100
        rect(cx - half, y, cx + half, y + 1, INK)
    line(cx - 70, 620, cx, 676, 9, ORANGE)
    line(cx + 70, 620, cx, 676, 9, ORANGE)
    star(cx, 692, 14, GOLD)
    for i, c in enumerate([TEAL, GOLD, ORANGE, TEAL]):
        disc(406 + i * 70, 700, 11, c)
    text("OPERATOR", cx, 738, 10, CREAM)
    text("EST 03:00", cx, 842, 7, GOLD)
    rect(256, 862, 324, 870, ORANGE)
    rect(700, 862, 768, 870, ORANGE)
def main():
    draw()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    raw = b"".join(b"\0" + bytes(buf[y*W*3:(y+1)*W*3]) for y in range(W))
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    assert len(png) <= 1024 * 1024
    with open(os.path.join(out, "entry.png"), "wb") as f:
        f.write(png)
    print(f"entry.png {W}x{W} {len(png)} bytes")
if __name__ == "__main__":
    main()
