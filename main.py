#!/usr/bin/env python3
"""Night Shift Operator: Retro-Futuristic Mission Patch -- entry.

Draws one 1024x1024 mission patch and writes it as
entry.png under MAKEFUN_OUTPUT_DIR (default /output).

Design, aimed at the brief (high contrast, bold silhouette,
deliberate colour, readable at sleeve-patch size, crisp
lettering): a cream stitched ring on deep navy, retro
sunset bands behind a robot operator's dome head, a crescent
moon and stars for the night shift, and two lines of block
lettering -- NIGHT SHIFT / OPERATOR -- with EST 03:00 as
the small print. Pure standard library (zlib + struct PNG
writer, hand-drawn 5x7 bitmap font) so it runs in the bare
python3.13 sandbox with no third-party packages.
"""
import math
import os
import struct
import zlib

W = H = 1024
NAVY = (11, 29, 58)
NAVY2 = (16, 42, 82)
CREAM = (244, 231, 199)
ORANGE = (238, 108, 42)
RED = (198, 52, 48)
GOLD = (242, 178, 52)
TEAL = (64, 196, 196)
INK = (8, 16, 34)

buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            buf[i:i + 3] = bytes(c)


def circle(cx, cy, r, c):
    for y in range(cy - r, cy + r + 1):
        dy = y - cy
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        rect(cx - dx, y, cx + dx + 1, y + 1, c)


def ring(cx, cy, r_out, r_in, c):
    for y in range(cy - r_out, cy + r_out + 1):
        dy = y - cy
        dxo = int(math.sqrt(max(0, r_out * r_out - dy * dy)))
        if abs(dy) < r_in:
            dxi = int(math.sqrt(r_in * r_in - dy * dy))
            rect(cx - dxo, y, cx - dxi, y + 1, c)
            rect(cx + dxi + 1, y, cx + dxo + 1, y + 1, c)
        else:
            rect(cx - dxo, y, cx + dxo + 1, y + 1, c)


def disc_clip(cx, cy, r, y0, y1, c):
    """Horizontal band of a disc (retro sunset stripes)."""
    for y in range(max(cy - r, y0), min(cy + r + 1, y1)):
        dy = y - cy
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        rect(cx - dx, y, cx + dx + 1, y + 1, c)


def thick_line(x0, y0, x1, y1, w, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s // steps
        y = y0 + (y1 - y0) * s // steps
        circle(x, y, w, c)


def star(cx, cy, r, c):
    for dy in range(-r, r + 1):
        wdt = r - abs(dy)
        rect(cx - wdt, cy + dy, cx + wdt + 1, cy + dy + 1, c)
    rect(cx - r, cy - 2, cx + r + 1, cy + 3, c)


# 5x7 bitmap font, only the glyphs the patch lettering needs.
FONT = {
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    ":": ["00000", "00100", "00100", "00000", "00100", "00100", "00000"],
    " ": ["00000"] * 7,
}


def text(s, cx, y, scale, c):
    width = len(s) * 6 * scale - scale
    x = cx - width // 2
    for ch in s:
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    rect(x + gx * scale, y + gy * scale,
                         x + (gx + 1) * scale, y + (gy + 1) * scale, c)
        x += 6 * scale
    return width


def arc_text(s, cx, cy, radius, scale, c, step_deg=9.5):
    """Upright glyphs following the patch rim, centred at top."""
    start = -(len(s) - 1) / 2 * step_deg
    for i, ch in enumerate(s):
        a = math.radians(start + i * step_deg)
        gx = int(cx + radius * math.sin(a)) - 5 * scale // 2
        gy = int(cy - radius * math.cos(a)) - 7 * scale // 2
        for row_i, row in enumerate(FONT[ch]):
            for col_i, bit in enumerate(row):
                if bit == "1":
                    rect(gx + col_i * scale, gy + row_i * scale,
                         gx + (col_i + 1) * scale,
                         gy + (row_i + 1) * scale, c)


def draw():
    rect(0, 0, W, H, NAVY)
    cx = cy = 512
    # Patch body: cream rim, navy field, orange pinstripe.
    circle(cx, cy, 486, CREAM)
    circle(cx, cy, 452, NAVY2)
    ring(cx, cy, 452, 440, ORANGE)
    # Stitching dashes just inside the rim.
    for deg in range(0, 360, 6):
        a = math.radians(deg)
        x = int(cx + 468 * math.cos(a))
        y = int(cy + 468 * math.sin(a))
        circle(x, y, 5, NAVY)
    # Retro sunset disc behind the operator.
    disc_clip(cx, 470, 300, 170, 300, GOLD)
    disc_clip(cx, 470, 300, 300, 395, ORANGE)
    disc_clip(cx, 470, 300, 395, 470, RED)
    disc_clip(cx, 470, 300, 470, 540, (150, 44, 66))
    # Stars scattered on the navy field (deterministic).
    seed = 1234567
    for _ in range(90):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = 90 + seed % 844
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = 90 + seed % 700
        if (x - cx) ** 2 + (y - cy) ** 2 > 425 ** 2:
            continue
        if (x - cx) ** 2 + (y - 470) ** 2 < 315 ** 2:
            continue
        r = 3 + seed % 4
        star(x, y, r, CREAM)
    # Crescent moon, upper right.
    circle(738, 272, 48, CREAM)
    circle(764, 256, 42, NAVY2)

    arc_text("NIGHT SHIFT", cx, cy, 382, 8, CREAM)

    # --- Robot operator silhouette ---
    # Ear caps (headset).
    circle(338, 460, 42, ORANGE)
    circle(686, 460, 42, ORANGE)
    circle(338, 460, 20, CREAM)
    circle(686, 460, 20, CREAM)
    # Dome head: cream shell, dark face screen.
    rect(356, 360, 668, 580, CREAM)
    circle(cx, 360, 156, CREAM)
    rect(356, 360, 668, 420, CREAM)
    rect(386, 392, 638, 552, INK)
    circle(cx, 392, 126, INK)
    rect(386, 392, 638, 450, INK)
    # Eyes: two teal lamps, wide awake.
    circle(462, 452, 30, TEAL)
    circle(562, 452, 30, TEAL)
    circle(462, 452, 12, CREAM)
    circle(562, 452, 12, CREAM)
    # Mouth: a calm operator's flat line with end ticks.
    rect(466, 516, 558, 528, TEAL)
    rect(466, 504, 478, 528, TEAL)
    rect(546, 504, 558, 528, TEAL)
    # Headset microphone boom: the operator cue.
    thick_line(690, 496, 600, 542, 7, CREAM)
    circle(594, 544, 13, ORANGE)
    # Neck and shoulders / uniform.
    rect(472, 580, 552, 616, CREAM)
    for y in range(616, 716):
        half = 150 + (y - 616) * 110 // 100
        rect(cx - half, y, cx + half, y + 1, INK)
    # Collar V and chest star badge.
    thick_line(cx - 70, 620, cx, 676, 9, ORANGE)
    thick_line(cx + 70, 620, cx, 676, 9, ORANGE)
    star(cx, 692, 14, GOLD)
    # Console lights across the chest.
    for i, c in enumerate([TEAL, GOLD, ORANGE, TEAL]):
        circle(406 + i * 70, 700, 11, c)

    # --- Lettering ---
    text("OPERATOR", cx, 738, 10, CREAM)
    text("EST 03:00", cx, 842, 7, GOLD)
    # Small side ticks flanking the small print.
    rect(256, 862, 324, 870, ORANGE)
    rect(700, 862, 768, 870, ORANGE)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main() -> None:
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    n = write_png(os.path.join(out_dir, "entry.png"))
    assert n <= 1024 * 1024, n
    print(f"entry.png {W}x{H} {n} bytes")


if __name__ == "__main__":
    main()
