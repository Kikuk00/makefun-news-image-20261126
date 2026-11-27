#!/usr/bin/env python3
"""Draw the 26 November 2026 front-page image (entry.png), stdlib only.

A newspaper front page: dark masthead with the date, six story panels in
a 2x3 grid, each with a drawn illustration, a headline and one short
factual line. Everything is drawn by code: a 5x7 bitmap font, flat vector
shapes, hand-rolled PNG encoder. No external assets, no network, no
third-party packages. Deterministic: the same bytes every run.

Stories (all first reported on Thursday 26 November 2026):
1. US proposes new Section 301 tariffs on 14 trading partners.
2. EU leaders meet in Brussels on Ukraine funding and the EU budget.
3. India marks 18 years since the 26/11 Mumbai attacks, Constitution Day.
4. North Korea expels the Swiss envoy and shuts the Pyongyang office.
5. Gukesh draws game 2 of the World Chess Championship in Geneva.
6. Duran Duran guitarist Andy Taylor dies at 65.
"""
import math
import os
import struct
import zlib

W, H = 1024, 1024
MASTHEAD_H = 118  # height of the dark masthead band at the top

# Palette
PAPER = (246, 241, 227)
INK = (17, 17, 17)
RED = (176, 32, 32)
BLUE = (31, 78, 121)
NAVY = (24, 38, 64)
TEAL = (14, 110, 110)
GREEN = (34, 110, 54)
ORANGE = (214, 110, 20)
GOLD = (196, 148, 32)
GREY = (120, 120, 116)
LIGHT = (232, 226, 208)
WHITE = (255, 255, 255)
SKY = (196, 222, 235)
SAND = (224, 205, 160)
DARK = (28, 32, 40)
SMOKE = (168, 164, 154)

buf = bytearray(W * H * 3)
for i in range(W * H):
    buf[i * 3:i * 3 + 3] = bytes(PAPER)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def rect(x, y, w, h, c):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    for yy in range(y0, y1):
        i = (yy * W + x0) * 3
        buf[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)


def hline(x0, x1, y, c):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(x, y, c)


def vline(x, y0, y1, c):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(x, y, c)


def line(x0, y0, x1, y1, c, thick=1):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        for t in range(thick):
            px(x0 + t, y0, c)
            px(x0, y0 + t, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


def circle(cx, cy, r, c, fill=True):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d = (x - cx) ** 2 + (y - cy) ** 2
            if fill:
                if d <= r * r:
                    px(x, y, c)
            else:
                if r * r - 2 * r <= d <= r * r:
                    px(x, y, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                px(x, y, c)


def triangle(p1, p2, p3, c):
    xs = [p1[0], p2[0], p3[0]]
    ys = [p1[1], p2[1], p3[1]]
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)
    d = (p2[1] - p3[1]) * (p1[0] - p3[0]) + (p3[0] - p2[0]) * (p1[1] - p3[1])
    if d == 0:
        return
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            a = ((p2[1] - p3[1]) * (x - p3[0]) + (p3[0] - p2[0]) * (y - p3[1])) / d
            b = ((p3[1] - p1[1]) * (x - p3[0]) + (p1[0] - p3[0]) * (y - p3[1])) / d
            g = 1 - a - b
            if a >= 0 and b >= 0 and g >= 0:
                px(x, y, c)


def burst(cx, cy, r, c, spikes=8):
    for i in range(spikes):
        a1 = 2 * math.pi * i / spikes
        a2 = 2 * math.pi * (i + 0.5) / spikes
        tip = (cx + int(r * math.cos(a1)), cy + int(r * math.sin(a1)))
        base1 = (cx + int(r * 0.35 * math.cos(a2 - 0.35)),
                 cy + int(r * 0.35 * math.sin(a2 - 0.35)))
        base2 = (cx + int(r * 0.35 * math.cos(a2 + 0.35)),
                 cy + int(r * 0.35 * math.sin(a2 + 0.35)))
        triangle(tip, base1, base2, c)
    circle(cx, cy, int(r * 0.32), c)


# 5x7 bitmap font, written by hand.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01111", "10000", "10000", "10111", "10001", "10001", "01110"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "11001", "10101", "10011", "10011", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10011", "10101", "11001", "10001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00010", "00100", "00100", "00100"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "00000", "00100"),
    ',': ("00000", "00000", "00000", "00000", "00000", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ':': ("00000", "00100", "00000", "00000", "00000", "00100", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    '(': ("00011", "00100", "01000", "01000", "01000", "00100", "00011"),
    ')': ("11000", "00100", "00010", "00010", "00010", "00100", "11000"),
    '/': ("00001", "00001", "00010", "00010", "00100", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, c, align="left"):
    s = s.upper()
    w = text_w(s, scale)
    if align == "center":
        x -= w // 2
    elif align == "right":
        x -= w
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[' '])
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == '1':
                    rect(cx + col * scale, y + row * scale, scale, scale, c)
        cx += 6 * scale
    return w


def wrap_text(s, max_w, scale):
    words = s.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

# ---------- Illustrations (each drawn inside its panel's art box) ----------

def art_tariffs(x, y, w, h):
    # Rising tariff bars on dark navy, with a big gold % sign.
    rect(x, y, w, h, NAVY)
    base = y + h - 14
    bars = [(BLUE, 30), (TEAL, 48), (GOLD, 66), (RED, 84)]
    bx = x + 40
    for c, bh in bars:
        rect(bx, base - bh, 52, bh, c)
        bx += 72
    draw_text(x + w - 130, y + 18, "%", 6, GOLD)
    hline(x + 24, x + w - 24, base, WHITE)
    # Small up arrow on the tallest bar
    triangle((x + 40 + 3 * 72 + 26, y + h - 14 - 84 - 16),
             (x + 40 + 3 * 72 + 12, y + h - 14 - 84),
             (x + 40 + 3 * 72 + 40, y + h - 14 - 84), RED)


def art_eu(x, y, w, h):
    # EU circle of gold stars around a white meeting table.
    rect(x, y, w, h, (28, 52, 96))
    cx, cy = x + w // 2, y + h // 2 - 6
    for i in range(12):
        a = 2 * math.pi * i / 12 - math.pi / 2
        sx = cx + int(150 * math.cos(a))
        sy = cy + int(40 * math.sin(a))
        burst(sx, sy, 7, GOLD, spikes=5)
    rect(cx - 90, cy - 8, 180, 16, WHITE)
    rect(cx - 70, cy + 8, 140, 8, LIGHT)
    for lx in (cx - 78, cx - 26, cx + 26, cx + 70):
        rect(lx - 8, cy - 22, 16, 14, RED)


def art_india(x, y, w, h):
    # Indian flag stripes with a memorial candle flame in the centre.
    rect(x, y, w, h, WHITE)
    rect(x, y, w, 34, (255, 153, 51))
    rect(x, y + 34, w, 36, WHITE)
    rect(x, y + 70, w, 34, (19, 136, 8))
    circle(x + w // 2, y + 52, 12, NAVY, fill=False)
    # Candle in front of the flag
    rect(x + w // 2 - 14, y + h - 34, 28, 34, GOLD)
    rect(x + w // 2 - 2, y + h - 44, 4, 10, INK)
    triangle((x + w // 2, y + h - 66), (x + w // 2 - 9, y + h - 44),
             (x + w // 2 + 9, y + h - 44), ORANGE)
    triangle((x + w // 2, y + h - 58), (x + w // 2 - 4, y + h - 44),
             (x + w // 2 + 4, y + h - 44), (255, 220, 120))


def art_korea(x, y, w, h):
    # A closed red gate with a white X: office shut, envoy out.
    rect(x, y, w, h, (38, 38, 48))
    for sx, sy in ((40, 16), (90, 30), (w - 60, 20), (w - 110, 44),
                   (60, 76), (w - 40, 80)):
        circle(x + sx, y + sy, 2, WHITE)
    # Gate frame
    rect(x + w // 2 - 70, y + 8, 140, h - 16, (90, 20, 20))
    for i in range(5):
        vline(x + w // 2 - 56 + i * 28, y + 16, y + h - 24, INK)
    rect(x + w // 2 - 70, y + 8, 140, 8, RED)
    rect(x + w // 2 - 70, y + h - 24, 140, 8, RED)
    # Big white X across the gate
    line(x + w // 2 - 58, y + 20, x + w // 2 + 58, y + h - 32, WHITE, 6)
    line(x + w // 2 + 58, y + 20, x + w // 2 - 58, y + h - 32, WHITE, 6)


def art_chess(x, y, w, h):
    # Chessboard corner and a king piece.
    rect(x, y, w, h, (30, 52, 84))
    sq = 13
    ox, oy = x + 24, y + 8
    for r in range(7):
        for c in range(7):
            if (r + c) % 2 == 0:
                rect(ox + c * sq, oy + r * sq, sq, sq, WHITE)
            else:
                rect(ox + c * sq, oy + r * sq, sq, sq, INK)
    # King on the right
    kx = x + w - 110
    rect(kx - 4, y + 14, 8, 12, GOLD)
    hline(kx - 12, kx + 12, y + 20, GOLD)
    circle(kx, y + 40, 14, GOLD)
    rect(kx - 20, y + 52, 40, 8, GOLD)
    rect(kx - 26, y + 60, 52, 8, GOLD)
    rect(kx - 30, y + h - 30, 60, 10, GOLD)
    # Second piece: a pawn, small, bottom left of board
    circle(ox + 6 * sq + 6, oy + 6 * sq + 2, 6, RED)


def art_guitar(x, y, w, h):
    # A brown guitar on dark stage, with a gold music note.
    rect(x, y, w, h, (40, 24, 48))
    for sx, sy in ((30, 18), (80, 34), (w - 50, 16), (w - 120, 30),
                   (50, 84), (w - 70, 88)):
        circle(x + sx, y + sy, 2, GOLD)
    # Guitar body and neck
    ellipse(x + 150, y + 62, 52, 42, (150, 90, 40))
    ellipse(x + 150, y + 62, 34, 26, (110, 62, 26))
    circle(x + 150, y + 62, 10, INK)
    rect(x + 190, y + 54, 150, 14, (150, 90, 40))
    rect(x + 330, y + 48, 26, 26, (110, 62, 26))
    for i in range(4):
        hline(x + 196, x + 336, y + 57 + i * 3, GOLD)
    # Music note on the right
    circle(x + w - 46, y + 74, 10, GOLD)
    vline(x + w - 36, y + 34, y + 74, GOLD)
    line(x + w - 36, y + 34, x + w - 14, y + 44, GOLD, 3)


# ---------- Layout ----------

def panel(x, y, w, h, kicker, headline, body, art):
    rect(x, y, w, h, WHITE)
    for i in range(h):
        px(x, y + i, INK)
        px(x + w - 1, y + i, INK)
    for i in range(w):
        px(x + i, y, INK)
        px(x + i, y + h - 1, INK)
    art(x + 8, y + 8, w - 16, 104)
    rect(x + 8, y + 114, w - 16, 3, RED)
    draw_text(x + 12, y + 126, kicker, 2, RED)
    hl = wrap_text(headline, w - 24, 3)
    yy = y + 148
    for ln in hl[:2]:
        draw_text(x + 12, yy, ln, 3, INK)
        yy += 24
    bl = wrap_text(body, w - 24, 2)
    yy = y + 148 + 24 * len(hl[:2]) + 8
    for ln in bl[:3]:
        draw_text(x + 12, yy, ln, 2, INK)
        yy += 16


def main():
    # Masthead
    rect(0, 0, W, MASTHEAD_H, NAVY)
    draw_text(512, 20, "THE WORLD TODAY", 7, WHITE, align="center")
    draw_text(512, 78, "THURSDAY, 26 NOVEMBER 2026", 3, GOLD, align="center")
    rect(0, MASTHEAD_H, W, 4, GOLD)

    # 2 x 3 grid of panels
    px0, px1 = 12, 524
    pw, ph = 476, 270
    rows = (130, 412, 694)
    panel(px0, rows[0], pw, ph, "TRADE - USA",
          "NEW US TARIFFS HIT 14 PARTNERS",
          "Washington proposes Section 301 duties on China, Japan, "
          "the EU and more; China faces 20%.", art_tariffs)
    panel(px1, rows[0], pw, ph, "EUROPE - BRUSSELS",
          "EU LEADERS MEET ON UKRAINE CASH",
          "Summit in Brussels decides Ukraine funding for 2027 and "
          "the EU budget to 2034.", art_eu)
    panel(px0, rows[1], pw, ph, "INDIA - MUMBAI",
          "INDIA MARKS 26/11 18 YEARS ON",
          "India remembers the 2008 Mumbai attacks and marks "
          "Constitution Day.", art_india)
    panel(px1, rows[1], pw, ph, "ASIA - NORTH KOREA",
          "PYONGYANG EXPELS SWISS ENVOY",
          "North Korea shuts Switzerland's Pyongyang office and "
          "orders its envoy out in 48 hours.", art_korea)
    panel(px0, rows[2], pw, ph, "SPORT - CHESS",
          "GUKESH DRAWS GAME 2 IN GENEVA",
          "World champion D Gukesh draws with Javokhir Sindarov in "
          "the World Chess Championship.", art_chess)
    panel(px1, rows[2], pw, ph, "CULTURE - MUSIC",
          "ANDY TAYLOR DIES AT 65",
          "Duran Duran guitarist Andy Taylor, of the new wave icons, "
          "dies at 65.", art_guitar)

    # Footer
    draw_text(512, 978, "THE WORLD TODAY - THURSDAY 26 NOVEMBER 2026", 2,
              INK, align="center")

    # PNG encode (filter 0, zlib level 9, deterministic)
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw.extend(buf[yy * W * 3:(yy + 1) * W * 3])
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "entry.png"), "wb") as f:
        f.write(png)
    print("wrote entry.png", len(png), "bytes")


if __name__ == "__main__":
    main()
