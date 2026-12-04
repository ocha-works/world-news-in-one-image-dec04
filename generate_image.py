#!/usr/bin/env python3
"""Draw the front page for Friday 4 December 2026 and write entry.png.

Pure standard library: the image is rasterised into an RGB buffer and
encoded as PNG with zlib + struct (no PIL, no network).
"""

import struct
import zlib

W, H = 1024, 1024

PAPER = (253, 252, 247)
INK = (18, 18, 18)
RED = (176, 32, 32)
GREY = (110, 110, 105)
LIGHT = (232, 230, 222)
BLUE = (28, 68, 140)
GOLD = (214, 164, 32)

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 cells; '#' is a set pixel.
FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    'a': (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
    'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'c': (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    'f': ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
    'g': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    'j': ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", ".##.."),
    'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    't': (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    'u': (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'y': (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
    'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", "..#..", ".#..."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", "..#..", ".#..."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '%': ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    '&': (".###.", "#...#", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    '+': (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    '=': (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '@': (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".....", ".....", ".....", ".....", "....."),
    '*': (".....", ".#.#.", ".###.", "#####", ".###.", ".#.#.", "....."),
    '[': (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    ']': (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    '|': ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    '\\': ("#....", "#....", ".#...", "..#..", "...#.", "....#", "....#"),
    'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
}

BULLET = (".....", ".....", "..#..", ".###.", "..#..", ".....", ".....")


def text_width(text, scale):
    return len(text) * 6 * scale


def wrap(text, max_width_px, scale):
    """Greedy word wrap; returns a list of lines fitting max_width_px."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width_px:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, fill=False):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self.set(xx, yy, color)
                elif abs(d2 - r * r) <= r * 2:
                    self.set(xx, yy, color)

    def glyph(self, ch, x, y, scale, color):
        rows = FONT.get(ch)
        if rows is None:
            rows = FONT['?']
        for ry, row in enumerate(rows):
            for rx, cell in enumerate(row):
                if cell == '#':
                    self.rect(x + rx * scale, y + ry * scale, scale, scale, color)

    def text(self, s, x, y, scale, color):
        cx = x
        for ch in s:
            if ch == '\u2022':  # bullet
                for ry, row in enumerate(BULLET):
                    for rx, cell in enumerate(row):
                        if cell == '#':
                            self.rect(cx + rx * scale, y + ry * scale, scale, scale, color)
            else:
                self.glyph(ch, cx, y, scale, color)
            cx += 6 * scale
        return cx

    def text_centred(self, s, cx, y, scale, color):
        self.text(s, cx - text_width(s, scale) // 2, y, scale, color)

    def para(self, s, x, y, max_w, scale, color, leading=None):
        if leading is None:
            leading = 9 * scale
        lines = wrap(s, max_w, scale)
        for i, line in enumerate(lines):
            self.text(line, x, y + i * leading, scale, color)
        return y + len(lines) * leading


def png_bytes(canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.buf[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# ------------------------------------------------------------------ icons
def draw_tanker(cv, x, y, w, h):
    # Sea
    for i in range(3):
        yy = y + h - 26 + i * 8
        for xx in range(x, x + w, 16):
            cv.line(xx, yy, xx + 8, yy - 3, BLUE)
            cv.line(xx + 8, yy - 3, xx + 16, yy, BLUE)
    # Hull
    cv.rect(x + 8, y + h - 62, w - 16, 34, INK)
    cv.line(x + 8, y + h - 62, x + 26, y + h - 44, INK)
    cv.line(x + w - 8, y + h - 62, x + w - 26, y + h - 44, INK)
    cv.rect(x + 8, y + h - 62, w - 16, 6, RED)
    # Deck + bridge tower + funnel
    cv.rect(x + w - 62, y + h - 96, 34, 34, INK)
    cv.rect(x + w - 58, y + h - 92, 26, 5, PAPER)
    cv.rect(x + 30, y + h - 84, 16, 22, RED)
    # Smoke puffs
    for cx, cy, r in ((x + 38, y + 18, 9), (x + 54, y + 8, 11), (x + 74, y + 16, 8)):
        cv.circle(cx, cy, r, GREY, fill=True)
    # Blast star above the hull
    bx, by = x + w // 2 - 20, y + h - 118
    for dx, dy in ((0, -14), (10, -10), (14, 0), (10, 10), (0, 14),
                   (-10, 10), (-14, 0), (-10, -10)):
        cv.line(bx, by, bx + dx, by + dy, RED)
    cv.circle(bx, by, 5, RED, fill=True)


def draw_flag_ve(cv, x, y, w, h):
    cv.rect(x, y, w, h // 3, GOLD)
    cv.rect(x, y + h // 3, w, h // 3, BLUE)
    cv.rect(x, y + 2 * h // 3, w, h - 2 * h // 3, RED)
    # arc of stars on the blue band
    for i in range(5):
        sx = x + 12 + i * 12
        sy = y + h // 3 + 8 + (0 if i in (0, 4) else -4 if i in (1, 3) else -6)
        cv.rect(sx, sy, 3, 3, PAPER)


def draw_waves(cv, x, y, w):
    for row in range(3):
        yy = y + row * 14
        for xx in range(x, x + w, 18):
            cv.line(xx, yy, xx + 9, yy - 5, BLUE)
            cv.line(xx + 9, yy - 5, xx + 18, yy, BLUE)


def draw_bitcoin(cv, x, y, r):
    cv.circle(x, y, r, GOLD, fill=True)
    cv.circle(x, y, r, INK)
    cv.text("B", x - 12, y - 14, 4, INK)
    # falling arrow
    cv.line(x + r + 8, y - r, x + r + 8, y + r - 6, RED)
    cv.line(x + r + 8, y + r - 6, x + r + 2, y + r - 14, RED)
    cv.line(x + r + 8, y + r - 6, x + r + 14, y + r - 14, RED)


def draw_chart(cv, x, y, w, h):
    bars = [10, 14, 13, 18, 22, 28]
    bw = w // len(bars)
    for i, v in enumerate(bars):
        cv.rect(x + i * bw + 2, y + h - v, bw - 4, v, BLUE if i < 5 else RED)
    cv.line(x, y, x + w, y - 14, RED)


# ------------------------------------------------------------------ page
def build():
    cv = Canvas(W, H, PAPER)
    # double outer border
    cv.rect(0, 0, W, 4, INK)
    cv.rect(0, H - 4, W, 4, INK)
    cv.rect(0, 0, 4, H, INK)
    cv.rect(W - 4, 0, 4, H, INK)
    cv.rect(12, 12, W - 24, 2, INK)
    cv.rect(12, H - 14, W - 24, 2, INK)

    # ---- masthead
    cv.text_centred("THE WORLD TODAY", W // 2, 26, 7, INK)
    cv.hline(28, 84, W - 56, INK, 3)
    cv.hline(28, 90, W - 56, INK, 1)
    cv.text_centred("FRIDAY 4 DECEMBER 2026", W // 2, 100, 5, RED)
    cv.text_centred("The world's news of Friday 4 December 2026 - in one image",
                    W // 2, 138, 2, GREY)
    cv.hline(28, 158, W - 56, INK, 3)

    # ---- lead story: Hormuz
    cv.text("MIDDLE EAST  -  LEAD STORY", 28, 172, 2, RED)
    cv.text("TANKERS HIT IN THE", 28, 192, 6, INK)
    cv.text("STRAIT OF HORMUZ", 28, 240, 6, INK)
    lead = ("Three tankers were hit by explosions and fires after striking "
            "naval mines in the Strait of Hormuz, Iran's Revolutionary Guard "
            "navy said on Friday. Two more tankers turned back. Saudi air "
            "defences intercepted a Houthi cruise missile aimed at Riyadh, "
            "and the US said 163 commercial vessels had turned back under "
            "its blockade of Iran.")
    cv.para(lead, 28, 296, 660, 2, INK)
    draw_tanker(cv, 716, 196, 280, 190)

    cv.hline(28, 424, W - 56, INK, 2)

    # ---- row 1: Venezuela | Papua
    cv.text("LATIN AMERICA", 28, 440, 2, RED)
    cv.text("GONZALEZ RETURNS", 28, 460, 4, INK)
    cv.text("FROM EXILE", 28, 492, 4, INK)
    draw_flag_ve(cv, 28, 528, 80, 40)
    ven = ("Edmundo Gonzalez, widely seen as the winner of Venezuela's 2024 "
           "election, flew home after two years in exile in Spain. Maria "
           "Corina Machado greeted him at Caracas airport.")
    cv.para(ven, 124, 528, 372, 2, INK)

    cv.vline(512, 440, 184, LIGHT, 2)
    cv.text("ASIA-PACIFIC", 536, 440, 2, RED)
    cv.text("62 KILLED IN", 536, 460, 4, INK)
    cv.text("PAPUA UNREST", 536, 492, 4, INK)
    pap = ("At least 62 people have been killed and 69 injured in riots "
           "across Indonesia's Papua region since Tuesday, police said on "
           "Friday. More than 11,000 residents have been evacuated.")
    cv.para(pap, 536, 528, 460, 2, INK)

    cv.hline(28, 644, W - 56, INK, 2)

    # ---- row 2: Senegal | Bitcoin
    cv.text("AFRICA", 28, 660, 2, RED)
    cv.text("200+ FEARED DEAD", 28, 680, 4, INK)
    cv.text("IN SENEGAL BOAT", 28, 712, 4, INK)
    draw_waves(cv, 28, 756, 120)
    sen = ("More than 200 people are feared dead after a migrant boat that "
           "left Bargny, Senegal, for Europe failed to arrive. Of 395 on "
           "board, 171 survived.")
    cv.para(sen, 164, 748, 332, 2, INK)

    cv.vline(512, 660, 184, LIGHT, 2)
    cv.text("MARKETS", 536, 660, 2, RED)
    cv.text("BITCOIN HITS", 536, 680, 4, INK)
    cv.text("TWO-YEAR LOW", 536, 712, 4, INK)
    draw_bitcoin(cv, 580, 786, 34)
    bit = ("Bitcoin fell to its lowest in two years, down about 14% after "
           "the US National Security Agency and big tech firms warned AI "
           "advances threaten crypto encryption.")
    cv.para(bit, 640, 748, 356, 2, INK)

    cv.hline(28, 864, W - 56, INK, 2)

    # ---- OECD band
    cv.text("ECONOMY", 28, 880, 2, RED)
    cv.text("OECD lifts 2026 growth forecast to 3.2%", 140, 878, 3, INK)
    draw_chart(cv, 884, 892, 104, 32)

    # ---- ticker
    cv.rect(28, 926, W - 56, 72, INK)
    cv.text("ALSO TODAY:", 44, 936, 2, GOLD)
    cv.text("Trump: Israel may resume strikes on Iran  -  India raises rates to 6%",
            44, 956, 2, PAPER)
    cv.text("Kim Jong Un back after China trip  -  Abby Choi murder: ex-husband convicted",
            44, 976, 2, PAPER)
    cv.text_centred("Sources: BBC, Reuters, AP, AFP, Gulf News, OECD - all reported 4 December 2026",
                    W // 2, 1004, 1, GREY)
    return cv


def main():
    cv = build()
    data = png_bytes(cv)
    with open("entry.png", "wb") as f:
        f.write(data)
    print(f"wrote entry.png: {len(data)} bytes, {W}x{H}")


if __name__ == "__main__":
    main()
