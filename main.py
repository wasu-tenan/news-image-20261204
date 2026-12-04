#!/usr/bin/env python3
"""news-image-20261204 v2 -- "The World, Friday 4 December 2026, in one image".

A magazine-front-page summary of Friday 4 December 2026, drawn entirely
in code with the Python standard library only (no Pillow, no network, no
external assets). Writes a deterministic 1024x1024 PNG to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Layout (top to bottom): navy masthead with the date and deck; three hero
panels with original vector scenes (Kyiv, Kim's train, chess); a
"FRIDAY IN NUMBERS" KPI strip; thirteen featured story cards with
WHY IT MATTERS lines and status badges; a UTC timeline; a schematic
world map with numbered pins 1-13; an "ALSO ON FRIDAY" list; and a
DATE CHECK footer listing stories left out because they were not dated
4 December.

Every story was verified against reporting dated Friday 4 December 2026
(see the story table in this file). Status badges: CONFIRMED (two or
more outlets), OFFICIAL (government or court record), CLAIM (one side,
unverified), TODAY (scheduled for 4 December).
"""

import argparse
import math
import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font ----
# Hand-drawn stroke font. Each glyph is a set of polylines on a grid
# 5 units wide (x 0..4) by 10 units tall (y 0..9): capitals run y 0..7,
# the baseline is y 7, descenders reach y 9. One glyph string is
# strokes separated by "|", points separated by spaces, "x,y" per point.
# A stroke of a single repeated point renders as a dot.
FONT = {
    "A": "0,7 2,0 4,7|1,5 3,5",
    "B": "0,0 0,7 3,7 4,6 4,5 3,4|0,4 3,4|0,0 3,0 4,1 4,3 3,4",
    "C": "4,1 3,0 1,0 0,1 0,6 1,7 3,7 4,6",
    "D": "0,0 0,7 3,7 4,6 4,1 3,0 0,0",
    "E": "4,0 0,0 0,7 4,7|0,3 3,3",
    "F": "4,0 0,0 0,7|0,3 3,3",
    "G": "4,1 3,0 1,0 0,1 0,6 1,7 3,7 4,6 4,4 2,4",
    "H": "0,0 0,7|4,0 4,7|0,3 4,3",
    "I": "1,0 3,0|2,0 2,7|1,7 3,7",
    "J": "1,0 4,0|3,0 3,6 2,7 0,6",
    "K": "0,0 0,7|4,0 0,3 4,7",
    "L": "0,0 0,7 4,7",
    "M": "0,7 0,0 2,3 4,0 4,7",
    "N": "0,7 0,0 4,7 4,0",
    "O": "1,0 3,0 4,1 4,6 3,7 1,7 0,6 0,1 1,0",
    "P": "0,7 0,0 3,0 4,1 4,3 3,4 0,4",
    "Q": "1,0 3,0 4,1 4,6 3,7 1,7 0,6 0,1 1,0|3,5 4,7",
    "R": "0,7 0,0 3,0 4,1 4,3 3,4 0,4|2,4 4,7",
    "S": "4,1 3,0 1,0 0,1 0,3 1,4 3,4 4,5 4,6 3,7 1,7 0,6",
    "T": "0,0 4,0|2,0 2,7",
    "U": "0,0 0,6 1,7 3,7 4,6 4,0",
    "V": "0,0 2,7 4,0",
    "W": "0,0 1,7 2,3 3,7 4,0",
    "X": "0,0 4,7|4,0 0,7",
    "Y": "0,0 2,3 4,0|2,3 2,7",
    "Z": "0,0 4,0 0,7 4,7",
    "a": "0,4 0,6 1,7 3,7 4,6 4,3 3,3 1,3|4,3 4,7",
    "b": "0,0 0,7|0,5 2,3 4,4 4,6 3,7 1,7 0,6",
    "c": "4,4 3,3 1,3 0,4 0,6 1,7 3,7 4,6",
    "d": "4,0 4,7|4,5 2,3 0,4 0,6 1,7 3,7 4,6",
    "e": "4,5 3,3 1,3 0,4 0,6 1,7 3,7 4,6|0,5 4,5",
    "f": "3,1 2,0 1,1 1,7|0,3 3,3",
    "g": "0,4 0,6 1,7 3,7 4,6 4,3 3,3 1,3|4,6 4,9 3,9 1,9 0,8",
    "h": "0,0 0,7|0,4 1,3 3,3 4,4 4,7",
    "i": "2,1 2,1|2,3 2,7",
    "j": "2,1 2,1|3,3 3,7 2,9 1,8",
    "k": "0,0 0,7|3,3 0,5 4,7",
    "l": "2,0 2,7",
    "m": "0,3 0,7|0,4 1,3 2,4 2,7|2,4 3,3 4,4 4,7",
    "n": "0,3 0,7|0,4 1,3 3,3 4,4 4,7",
    "o": "1,3 3,3 4,4 4,6 3,7 1,7 0,6 0,4 1,3",
    "p": "0,3 0,9|0,5 2,3 4,4 4,6 3,7 1,7 0,6",
    "q": "4,3 4,9|4,5 2,3 0,4 0,6 1,7 3,7 4,6",
    "r": "0,3 0,7|0,4 1,3 3,3",
    "s": "4,4 3,3 1,3 0,4 0,5 1,6 3,6 4,7 3,7 1,7",
    "t": "2,1 2,7 3,7|0,3 3,3",
    "u": "0,3 0,6 1,7 3,7 4,6 4,3",
    "v": "0,3 2,7 4,3",
    "w": "0,3 1,7 2,4 3,7 4,3",
    "x": "0,3 4,7|4,3 0,7",
    "y": "0,3 2,6 4,3|2,6 2,9 1,9 0,8",
    "z": "0,3 4,3 0,7 4,7",
    "0": "1,0 3,0 4,1 4,6 3,7 1,7 0,6 0,1 1,0",
    "1": "1,1 2,0 2,7|0,7 4,7",
    "2": "0,1 1,0 3,0 4,1 4,3 0,7 4,7",
    "3": "0,0 3,0 4,1 4,3 3,4|3,4 4,5 4,6 3,7 0,7",
    "4": "3,0 3,7|0,0 0,4 4,4",
    "5": "4,0 0,0 0,3 3,3 4,4 4,6 3,7 0,7",
    "6": "4,1 3,0 1,0 0,1 0,6 1,7 3,7 4,6 4,4 3,3 1,3 0,4",
    "7": "0,0 4,0 2,7",
    "8": "1,0 3,0 4,1 4,3 3,4 1,4 0,3 0,1 1,0|1,4 3,4 4,5 4,6 3,7 1,7 0,6 0,5 1,4",
    "9": "0,6 1,7 3,7 4,6 4,1 3,0 1,0 0,1 0,4 1,5 3,5 4,4",
    ".": "2,7 2,7",
    ",": "2,7 2,8 1,9",
    ":": "2,3 2,3|2,7 2,7",
    ";": "2,3 2,3|2,7 2,8 1,9",
    "!": "2,0 2,5|2,7 2,7",
    "?": "1,1 2,0 3,0 4,1 4,3 3,4 2,4 2,6|2,7 2,7",
    "-": "0,4 4,4",
    "\u2013": "0,4 4,4",
    "\u2014": "0,4 5,4",
    "(": "3,0 2,1 2,6 3,7",
    ")": "1,0 2,1 2,6 1,7",
    "'": "2,0 2,2 1,3",
    '"': "1,0 1,2|3,0 3,2",
    "%": "0,0 0,1 1,1 1,0 0,0|4,6 4,7 3,7 3,6 4,6|0,7 4,0",
    "&": "3,0 1,0 0,1 0,3 1,4 3,4 4,5 4,6 3,7 1,7 0,6|1,4 4,0",
    "+": "2,2 2,6|0,4 4,4",
    "=": "0,2 4,2|0,5 4,5",
    "$": "2,0 2,8|4,1 3,0 1,0 0,1 0,3 1,4 3,4 4,5 4,6 3,7 1,7 0,6",
    "/": "4,0 0,7",
    "\\": "0,0 4,7",
    "[": "3,0 1,0 1,7 3,7",
    "]": "1,0 3,0 3,7 1,7",
    "\u2022": "1,3 3,3|1,4 3,4|1,5 3,5",
    "\u00b7": "2,4 2,4",
    "*": "2,0 2,7|0,2 4,5|4,2 0,5",
    "<": "4,1 0,4 4,7",
    ">": "0,1 4,4 0,7",
    "_": "0,7 4,7",
    "#": "1,0 1,7|3,0 3,7|0,2 4,2|0,5 4,5",
    "\u00b0": "1,0 3,0 4,1 4,2 3,3 1,3 0,2 0,1 1,0",
    "|": "2,0 2,7",
}

# Parsed glyphs: char -> list of strokes, each stroke a list of (x, y).
GLYPHS = {}
for _ch, _spec in FONT.items():
    _strokes = []
    for _stroke in _spec.split("|"):
        _pts = []
        for _tok in _stroke.split():
            _a, _b = _tok.split(",")
            _pts.append((int(_a), int(_b)))
        _strokes.append(_pts)
    GLYPHS[_ch] = _strokes


def _char_advance(scale):
    return 6.0 * scale


def text_width(text, scale):
    """Pixel width of text at the given scale."""
    return sum(_char_advance(scale) if ch != " " else _char_advance(scale)
               for ch in text)


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    # Break any single word still too wide, character by character.
    out = []
    for line in lines:
        while text_width(line, scale) > max_width and len(line) > 1:
            cut = int(max_width / _char_advance(scale))
            out.append(line[:max(cut, 1)])
            line = line[max(cut, 1):]
        out.append(line)
    return out


# --------------------------------------------------------------- canvas ----
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def _idx(self, x, y):
        return (y * self.w + x) * 3

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = self._idx(x, y)
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def rect(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def hline(self, x, y, w, color, t=1):
        self.fill_rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.fill_rect(x, y, t, h, color)

    def fill_circle(self, cx, cy, r, color):
        if r <= 0:
            self.px(cx, cy, color)
            return
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def circle(self, cx, cy, r, color, t=1):
        for k in range(t):
            rr = r - k
            if rr <= 0:
                break
            for deg in range(0, 360):
                a = math.radians(deg)
                self.px(cx + int(rr * math.cos(a)), cy + int(rr * math.sin(a)), color)

    def line(self, x0, y0, x1, y1, color, width=1):
        """Thick line via discs along a Bresenham walk."""
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        r = max(0, width // 2)
        while True:
            self.fill_circle(x, y, r, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def poly(self, pts, color):
        """Filled polygon, scanline even-odd rule."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[k]), y, max(1, int(xs[k + 1]) - int(xs[k])), 1, color)

    # -- text -------------------------------------------------------------
    def _draw_glyph(self, ch, x, y, scale, color):
        strokes = GLYPHS.get(ch)
        if strokes is None:
            return
        width = max(1, int(round(scale * 0.55)))
        for stroke in strokes:
            if len(stroke) == 1:
                px, py = stroke[0]
                self.fill_circle(int(round(x + px * scale)),
                                 int(round(y + py * scale)),
                                 max(1, width // 2), color)
                continue
            for (ax, ay), (bx, by) in zip(stroke, stroke[1:]):
                self.line(int(round(x + ax * scale)), int(round(y + ay * scale)),
                          int(round(x + bx * scale)), int(round(y + by * scale)),
                          color, width)

    def text(self, x, y, s, scale, color):
        """Draw text; x, y is the top-left of the cap line. Returns width."""
        cx = float(x)
        for ch in s:
            if ch != " ":
                self._draw_glyph(ch, cx, y, scale, color)
            cx += _char_advance(scale)
        return cx - x

    def text_center(self, cx, y, s, scale, color):
        w = text_width(s, scale)
        return self.text(cx - w / 2, y, s, scale, color)

    def text_right(self, x, y, s, scale, color):
        return self.text(x - text_width(s, scale), y, s, scale, color)

    def para(self, x, y, s, scale, color, max_width, line_h):
        """Wrapped paragraph; returns the y just below the last line."""
        for line in wrap_text(s, scale, max_width):
            self.text(x, y, line, scale, color)
            y += line_h
        return y


# ------------------------------------------------------------------ png ----
def encode_png(canvas):
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.buf[y * stride:(y + 1) * stride]
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
           + chunk(b"IEND", b""))
    return png

# --------------------------------------------------------------- palette ---
PAPER = (246, 241, 230)
INK = (26, 26, 26)
NAVY = (14, 42, 74)
NAVY_LT = (28, 66, 108)
RED = (179, 39, 30)
GOLD = (200, 155, 60)
TEAL = (15, 107, 107)
GREEN = (30, 122, 52)
AMBER = (178, 106, 0)
MUTED = (90, 90, 82)
CARD = (255, 255, 255)
BORDER = (216, 210, 194)
SKY_NIGHT = (18, 32, 58)
SKY_DUSK = (58, 74, 110)
TRAIN_GREEN = (28, 92, 66)
CREAM = (250, 244, 224)

BADGE_COLORS = {
    "CONFIRMED": GREEN,
    "OFFICIAL": NAVY,
    "CLAIM": AMBER,
    "TODAY": RED,
}

# --------------------------------------------------------- hero scenes -----
def scene_kyiv(cv, x, y, w, h):
    """Night skyline at half-mast, candles in front. Original vector art."""
    cv.fill_rect(x, y, w, h, SKY_NIGHT)
    # stars
    for sx, sy in ((12, 8), (44, 16), (90, 6), (150, 12), (210, 7), (260, 15),
                   (300, 9), (70, 22), (180, 20), (235, 24), (30, 26)):
        cv.fill_circle(x + sx, y + sy, 1, GOLD)
    # moon
    cv.fill_circle(x + w - 34, y + 16, 9, CREAM)
    cv.fill_circle(x + w - 31, y + 13, 8, SKY_NIGHT)
    # skyline silhouettes, back row
    base = y + h
    for bx, bw, bh in ((0, 34, 22), (30, 26, 34), (54, 40, 26), (92, 24, 40),
                       (114, 36, 30), (148, 28, 44), (174, 42, 28), (214, 30, 38),
                       (242, 34, 24), (274, 30, 32), (302, 26, 22)):
        cv.fill_rect(x + bx, base - bh - 12, bw, bh + 12, (30, 48, 80))
    # lit windows
    for wx, wy in ((8, 30), (20, 24), (38, 20), (62, 32), (70, 24), (100, 18),
                   (122, 26), (156, 16), (182, 30), (222, 20), (250, 28),
                   (282, 22), (310, 26)):
        cv.fill_rect(x + wx, base - 12 - wy, 3, 4, GOLD)
    # flagpole at half-mast, centre-left
    fx = x + 150
    cv.vline(fx, y + 6, 34, (200, 200, 200), 2)
    # flag hangs halfway down the pole: blue over yellow, drooped
    cv.poly([(fx + 2, y + 16), (fx + 34, y + 16), (fx + 30, y + 24),
             (fx + 2, y + 24)], (41, 98, 168))
    cv.poly([(fx + 2, y + 24), (fx + 30, y + 24), (fx + 27, y + 31),
             (fx + 2, y + 31)], (244, 208, 63))
    # candles along the bottom
    for cx in (24, 52, 232, 262, 292):
        cv.fill_rect(x + cx, base - 10, 4, 10, CREAM)
        cv.fill_circle(x + cx + 2, base - 13, 3, GOLD)
        cv.fill_circle(x + cx + 2, base - 12, 1, (255, 240, 180))


def scene_train(cv, x, y, w, h):
    """Armoured train crossing a bridge at dusk, flags behind. Original art."""
    cv.fill_rect(x, y, w, h, (232, 196, 138))
    cv.fill_rect(x, y, w, 26, (244, 214, 160))
    # sun
    cv.fill_circle(x + w - 40, y + 14, 10, (240, 130, 60))
    # distant hills
    cv.poly([(x, y + 34), (x + 90, y + 18), (x + 180, y + 34), (x + w, y + 22),
             (x + w, y + 40), (x, y + 40)], (168, 140, 96))
    cv.poly([(x, y + 40), (x + 120, y + 26), (x + 240, y + 40), (x + w, y + 30),
             (x + w, y + 46), (x, y + 46)], (140, 118, 80))
    # bridge deck and piers
    base = y + h
    cv.fill_rect(x, base - 18, w, 6, (90, 70, 55))
    for px in (30, 120, 210, 300):
        cv.fill_rect(x + px, base - 12, 10, 12, (110, 88, 66))
    # train body
    ty = base - 44
    cv.fill_rect(x + 8, ty, w - 16, 26, TRAIN_GREEN)
    cv.fill_rect(x + 8, ty, w - 16, 4, (40, 120, 88))
    cv.fill_rect(x + 8, ty + 22, w - 16, 4, GOLD)
    # windows
    for wx in range(20, w - 30, 26):
        cv.fill_rect(x + wx, ty + 8, 16, 10, (250, 236, 180))
    # engine front and headlight
    cv.fill_rect(x + w - 26, ty + 4, 18, 22, (20, 70, 50))
    cv.fill_circle(x + w - 8, ty + 16, 4, (255, 240, 150))
    # wheels
    for wx in (26, 62, 98, 134, 170, 206, 242, 278, 306):
        cv.fill_circle(x + wx, base - 18, 4, (30, 30, 30))
    # two flags on the roof
    for fx, col in ((x + 60, (200, 40, 40)), (x + 250, (41, 98, 168))):
        cv.vline(fx, ty - 12, 12, (240, 240, 240), 1)
        cv.fill_rect(fx + 1, ty - 12, 18, 8, col)


def scene_chess(cv, x, y, w, h):
    """A chessboard mid-game: king and queen face off. Original vector art."""
    cv.fill_rect(x, y, w, h, (34, 52, 84))
    # board, 8x8, centred
    bs = min(w, h) - 16
    bx, by = x + (w - bs) // 2, y + (h - bs) // 2
    sq = bs // 8
    for r in range(8):
        for c in range(8):
            col = (240, 230, 210) if (r + c) % 2 == 0 else (52, 74, 110)
            cv.fill_rect(bx + c * sq, by + r * sq, sq, sq, col)
    cv.rect(bx - 2, by - 2, bs + 4, bs + 4, GOLD, 2)
    # white king on e1 (col 4, row 7), black queen on d8 (col 3, row 0)
    kx, ky = bx + 4 * sq + sq // 2, by + 7 * sq + sq // 2
    qx, qy = bx + 3 * sq + sq // 2, by + 0 * sq + sq // 2
    u = sq  # piece unit, tied to the square size
    # queen: crown spikes + body
    cv.poly([(qx - int(.8 * u), qy - int(.5 * u)), (qx - int(.9 * u), qy - int(1.4 * u)),
             (qx - int(.45 * u), qy - int(.8 * u)), (qx, qy - int(1.5 * u)),
             (qx + int(.45 * u), qy - int(.8 * u)), (qx + int(.9 * u), qy - int(1.4 * u)),
             (qx + int(.8 * u), qy - int(.5 * u))], (20, 20, 20))
    cv.fill_rect(qx - int(.7 * u), qy - int(.5 * u), int(1.4 * u), int(1.2 * u), (20, 20, 20))
    cv.fill_rect(qx - int(.9 * u), qy + int(.7 * u), int(1.8 * u), max(1, int(.35 * u)), (20, 20, 20))
    # king: cross + body
    cv.fill_rect(kx - 1, ky - int(1.6 * u), 3, int(.8 * u), (250, 244, 224))
    cv.fill_rect(kx - int(.5 * u), ky - int(1.4 * u), int(1.0 * u), 3, (250, 244, 224))
    cv.fill_circle(kx, ky - int(.7 * u), max(2, int(.55 * u)), (250, 244, 224))
    cv.poly([(kx - int(.7 * u), ky + int(.9 * u)), (kx - int(.45 * u), ky - int(.2 * u)),
             (kx + int(.45 * u), ky - int(.2 * u)), (kx + int(.7 * u), ky + int(.9 * u))],
            (250, 244, 224))
    cv.fill_rect(kx - int(.9 * u), ky + int(.9 * u), int(1.8 * u), max(1, int(.35 * u)),
                 (250, 244, 224))
    # score ribbon across the bottom of the scene, when there is room
    if h >= 64:
        cv.fill_rect(x, y + h - 16, w, 16, (14, 42, 74))
        cv.text(x + 8, y + h - 13, "SINDAROV 5 - 3 GUKESH", 1.15, (255, 255, 255))


# ------------------------------------------------------------ world map ----
# Rough schematic continent outlines in (lon, lat). Deliberately simplified.
CONTINENTS = [
    [(-168, 65), (-150, 70), (-130, 71), (-120, 72), (-105, 68), (-90, 69),
     (-82, 66), (-75, 62), (-65, 60), (-55, 52), (-60, 45), (-70, 42),
     (-75, 35), (-80, 32), (-85, 29), (-90, 21), (-95, 19), (-100, 16),
     (-105, 20), (-110, 23), (-115, 30), (-125, 40), (-125, 49), (-135, 58),
     (-155, 58), (-165, 60)],
    [(-80, 10), (-75, 11), (-70, 12), (-62, 10), (-55, 6), (-50, 0),
     (-45, -5), (-40, -10), (-35, -15), (-40, -22), (-48, -28), (-55, -35),
     (-62, -40), (-68, -52), (-70, -55), (-73, -45), (-73, -35), (-72, -20),
     (-78, -8), (-80, 0), (-81, 6)],
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (3, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 59), (28, 60), (30, 62), (28, 65),
     (25, 70), (18, 70), (12, 65), (5, 60), (5, 58), (8, 55), (10, 54),
     (15, 54), (19, 54), (23, 54), (28, 45), (23, 40), (20, 39), (15, 38),
     (12, 42), (8, 44), (3, 42), (-2, 37), (-6, 36)],
    [(-6, 35), (-10, 31), (-15, 27), (-17, 20), (-15, 12), (-12, 8), (-8, 5),
     (0, 6), (6, 4), (9, 4), (12, 0), (13, -5), (12, -12), (13, -18),
     (16, -25), (20, -30), (26, -34), (32, -28), (35, -22), (40, -15),
     (42, -10), (46, -2), (51, 2), (51, 10), (48, 11), (43, 12), (40, 15),
     (38, 18), (37, 22), (35, 28), (32, 31), (25, 32), (19, 33), (11, 34),
     (10, 37)],
    [(30, 62), (35, 68), (45, 68), (60, 69), (70, 72), (80, 73), (90, 75),
     (100, 76), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70),
     (160, 66), (170, 66), (178, 65), (170, 60), (162, 56), (158, 52),
     (150, 59), (142, 55), (140, 50), (135, 43), (130, 42), (127, 40),
     (122, 38), (120, 32), (115, 23), (110, 20), (105, 10), (103, 5),
     (100, 8), (98, 12), (95, 16), (92, 20), (90, 22), (86, 20), (80, 15),
     (76, 10), (72, 20), (68, 23), (62, 25), (58, 25), (56, 26), (52, 28),
     (50, 30), (48, 29), (44, 29), (42, 20), (40, 15), (38, 20), (35, 28),
     (34, 31), (36, 36), (30, 36), (28, 41), (30, 46), (28, 50), (30, 55)],
    [(114, -22), (114, -30), (115, -35), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (137, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -23), (146, -19), (142, -15), (142, -11),
     (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17),
     (118, -20)],
]

# (number, lon, lat) for the 13 featured stories, in story order.
PINS = [
    (1, 30.5, 50.4), (2, 125.8, 39.0), (3, 6.1, 46.2), (4, 77.2, 28.6),
    (5, -77.0, 38.9), (6, 56.5, 26.5), (7, 12.5, 41.9), (8, 145.0, -37.8),
    (9, -76.9, 39.0), (10, 35.2, 31.8), (11, 114.2, 22.3), (12, 45.0, 2.0),
    (13, -175.0, 52.0),
]


def draw_map(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (214, 230, 238))
    lon0, lon1, lat0, lat1 = -180.0, 180.0, -58.0, 84.0

    def proj(lon, lat):
        px = x + (lon - lon0) / (lon1 - lon0) * w
        py = y + (lat1 - lat) / (lat1 - lat0) * h
        return int(px), int(py)

    for cont in CONTINENTS:
        cv.poly([proj(lon, lat) for lon, lat in cont], (158, 178, 160))
    # graticule
    for lon in (-120, -60, 0, 60, 120):
        px, _ = proj(lon, 0)
        cv.vline(px, y, h, (255, 255, 255), 1)
    for lat in (-30, 0, 30, 60):
        _, py = proj(0, lat)
        cv.hline(x, py, w, (255, 255, 255), 1)
    # pins; pin 9 (Greenbelt) sits almost on pin 5 (Washington) and pin 7
    # (Rome) almost on pin 3 (Geneva), so their discs are shifted with a
    # leader line to the true point. Discs are clamped inside the map.
    for num, lon, lat in PINS:
        px, py = proj(lon, lat)
        if num == 9:
            cv.line(px, py, px, py - 14, RED, 1)
            py -= 14
        if num == 7:
            cv.line(px, py, px + 16, py + 10, RED, 1)
            px += 16
            py += 10
        px = max(x + 10, min(x + w - 10, px))
        py = max(y + 10, min(y + h - 10, py))
        cv.fill_circle(px, py, 8, RED)
        cv.circle(px, py, 8, (255, 255, 255), 1)
        label = str(num)
        tw = text_width(label, 1.0)
        cv.text(px - tw / 2, py - 4, label, 1.0, (255, 255, 255))

# ------------------------------------------------------------- content -----
# (number, region, badge, headline, body, why-it-matters, lon, lat)
# Every item happened or was first reported on Friday 4 December 2026.
FEATURED = [
    (1, "UKRAINE", "OFFICIAL",
     "Kyiv mourns 13 killed in strikes",
     "Day of mourning for 13 civilians killed in Russian attacks on 2-3 Dec.",
     "Daylight strikes, three days running."),
    (2, "ASIA", "CONFIRMED",
     "Kim returns home after China visit",
     "Kim ends the first state visit to China by a North Korean leader in 44 years.",
     "Pyongyang leans closer to Beijing."),
    (3, "SPORT", "TODAY",
     "Chess title on the line in Game 9",
     "Sindarov leads champion Gukesh 5-3 as Game 9 starts at 14:00 UTC in Geneva.",
     "The challenger nears the crown."),
    (4, "INDIA", "OFFICIAL",
     "India hikes rates to 6.00%",
     "India's central bank lifts its repo rate 50 points to 6.00% as inflation tops 6%.",
     "Borrowing costs rise for 1.4bn people."),
    (5, "USA", "TODAY",
     "US jobs report lands at 13:30 UTC",
     "Payrolls seen up about 90,000 after October's 165,000 surge. Jobless rate seen at 4.1%.",
     "The last clue before the Fed meets."),
    (6, "MIDDLE EAST", "CLAIM",
     "Iran claims another Hormuz mine hit",
     "Tehran says a tanker hit a mine east of the strait. No ship named, none confirmed.",
     "Oil at $95 as the claim is unproven."),
    (7, "EUROPE", "CONFIRMED",
     "Italy stops for a 24-hour strike",
     "Trains, flights and buses halt as grassroots unions walk out. Some 70,000 flyers hit.",
     "Travel chaos on a holiday weekend."),
    (8, "AUSTRALIA", "OFFICIAL",
     "Woolworths discounts ruled a sham",
     "A court finds the grocer misled shoppers with Prices Dropped deals on 266 products.",
     "A win for shoppers over fake savings."),
    (9, "USA", "TODAY",
     "Bolton faces sentence at 14:30 UTC",
     "Trump's ex-adviser is sentenced for keeping classified files. Prosecutors want 5 years.",
     "A plea deal caps the term at 5 years."),
    (10, "CULTURE", "TODAY",
     "Hanukkah begins at sundown",
     "Jewish families light the first candle tonight, opening eight nights to 12 December.",
     "Light returns on the longest nights."),
    (11, "ASIA", "CONFIRMED",
     "Hong Kong's hottest December day",
     "The city logs its warmest December day in over a century, capping its warmest autumn.",
     "Heat records keep falling in Asia."),
    (12, "AFRICA", "CONFIRMED",
     "UN seeks $2.8bn to fight hunger",
     "The UN appeals for $2.8 billion as famine risk deepens across the Horn of Africa.",
     "Aid money is short as needs grow."),
    (13, "WORLD", "CONFIRMED",
     "M7.5 quake shakes the Aleutians",
     "A magnitude 7.5 quake off Alaska triggers a tsunami warning for the Aleutian Islands.",
     "A big quake in a remote island chain."),
]

HEROES = [
    (1, "KYIV FALLS SILENT FOR ITS DEAD",
     "Day of mourning for 13 civilians killed in Russian strikes on 2-3 Dec. Flags at half-mast.",
     "REUTERS / BBC", scene_kyiv),
    (2, "KIM HEADS HOME FROM CHINA",
     "Kim Jong Un returns home on 4 Dec, ending the first state visit to China by a North Korean leader in 44 years.",
     "KCNA / XINHUA", scene_train),
    (3, "TITLE ON THE LINE IN GAME 9",
     "Sindarov leads Gukesh 5-3 as Game 9 starts at 14:00 UTC in Geneva. The champion must win to stay alive.",
     "FIDE / CHESS.COM", scene_chess),
]

KPIS = [
    ("13", "Kyiv dead mourned"),
    ("6.00%", "India repo rate"),
    ("13:30", "UTC: US jobs due"),
    ("5-3", "Gukesh trails 5-3"),
    ("181,000", "US jobless claims"),
    ("70,000", "Italy strike flyers"),
]

TIMELINE = [
    ("ALL DAY", "Italy strike"),
    ("MORNING", "Kyiv silent"),
    ("03:52", "Hormuz claim"),
    ("04:30", "RBI hikes 6.00%"),
    ("13:30", "US jobs report due"),
    ("14:00", "Game 9 starts"),
    ("14:30", "Bolton sentencing"),
    ("SUNSET", "Hanukkah candle"),
]

ALSO = [
    "US jobless claims fall to 181,000, lowest since 1969",
    "M6.8 quake shakes southern Mexico, felt in the capital",
    "Bus crash in Myanmar kills at least 24, mostly students",
    "India's parliament passes three landmark bills",
    "IMF clears $340m for Sri Lanka after review",
    "China extends Nordic visa-free travel to 2028",
    "Russia summons French and British envoys",
    "Rubio warns NATO the Ukraine war could widen",
    "EU27 agree tighter visa rules for Russians",
    "Arctic cold grips Europe, down to -20C",
    "US population may shrink in 2026, a first",
    "Brazil's GDP shrinks for first time in five years",
    "Bad Bunny tops Spotify Wrapped with 19.5bn streams",
]

EXCLUDED = ("Bitcoin's 14% plunge (3 Dec) - Darfur drone strike (3 Dec) - "
            "Taekwondo's UNESCO listing (3 Dec) - Chess Game 8 draw (3 Dec) - "
            "Kim's Beijing arrival (1 Dec)")

# -------------------------------------------------------------- layout -----
MARGIN = 12
COL_W = 328
GAP = 8


def section_label(cv, x, y, text):
    cv.fill_rect(x, y, 4, 14, RED)
    cv.text(x + 8, y + 1, text, 1.5, NAVY)
    return y + 18


def draw_masthead(cv):
    cv.fill_rect(0, 0, W, 102, NAVY)
    cv.hline(0, 102, W, GOLD, 3)
    cv.text(MARGIN, 11, "THE WORLD IN ONE PAGE", 1.3, (180, 200, 220))
    cv.text_right(W - MARGIN, 11, "FRIDAY EDITION", 1.3, (180, 200, 220))
    cv.text_center(W // 2, 30, "FRIDAY 4 DECEMBER 2026", 3.6, (255, 255, 255))
    cv.text_center(W // 2, 67,
                   "Kyiv mourns its dead - India hikes rates - Chess title on the line",
                   1.45, (220, 225, 235))
    cv.text_center(W // 2, 85, "EVERY STORY DATED FRIDAY - ALL TIMES UTC",
                   1.15, GOLD)


def draw_heroes(cv, y):
    h = 154
    for i, (num, headline, body, source, scene) in enumerate(HEROES):
        x = MARGIN + i * (COL_W + GAP)
        cv.fill_rect(x, y, COL_W, h, CARD)
        cv.rect(x, y, COL_W, h, BORDER, 1)
        scene(cv, x + 1, y + 1, COL_W - 2, 56)
        cv.text(x + 8, y + 60, "TOP STORY " + str(num), 1.2, RED)
        cv.text_right(x + COL_W - 8, y + 60, source, 1.1, MUTED)
        cv.para(x + 8, y + 76, headline, 1.7, INK, COL_W - 16, 16)
        cv.para(x + 8, y + 110, body, 1.3, (50, 50, 50), COL_W - 16, 12)
    return y + h


def draw_kpis(cv, y):
    h = 44
    cv.fill_rect(MARGIN, y, W - 2 * MARGIN, h, (232, 228, 214))
    cv.rect(MARGIN, y, W - 2 * MARGIN, h, BORDER, 1)
    cv.text(MARGIN + 10, y + 14, "FRIDAY IN", 1.4, NAVY)
    cv.text(MARGIN + 10, y + 28, "NUMBERS", 1.4, NAVY)
    cell = (W - 2 * MARGIN - 150) // 6
    for i, (big, label) in enumerate(KPIS):
        x = MARGIN + 150 + i * cell
        cv.vline(x - 6, y + 8, h - 16, BORDER, 1)
        cv.text(x, y + 5, big, 2.2, RED if i % 2 == 0 else NAVY)
        cv.text(x, y + 30, label, 1.15, (70, 70, 66))
    return y + h


def draw_featured_card(cv, x, y, w, h, story):
    num, region, badge, headline, body, why = story
    cv.fill_rect(x, y, w, h, CARD)
    cv.rect(x, y, w, h, BORDER, 1)
    # number disc + region kicker
    cv.fill_circle(x + 13, y + 9, 7, NAVY)
    _nw = text_width(str(num), 1.0)
    cv.text(x + 13 - _nw / 2, y + 5, str(num), 1.0, (255, 255, 255))
    cv.text(x + 28, y + 3, region, 1.15, NAVY)
    # status badge, right-aligned
    bw = int(text_width(badge, 1.1)) + 10
    cv.fill_rect(x + w - bw - 6, y + 3, bw, 13, BADGE_COLORS[badge])
    cv.text(x + w - bw - 1, y + 5, badge, 1.1, (255, 255, 255))
    # headline, body, why-it-matters
    cv.para(x + 8, y + 17, headline, 1.45, INK, w - 16, 13)
    cv.para(x + 8, y + 45, body, 1.1, (60, 60, 58), w - 16, 10)
    cv.text(x + 8, y + h - 9, "WHY:", 1.15, RED)
    cv.text(x + 8 + int(text_width("WHY: ", 1.15)), y + h - 9, why, 1.15, (70, 70, 66))


def draw_featured(cv, y):
    y = section_label(cv, MARGIN, y, "THE DAY'S 13 BIGGEST STORIES")
    card_h, row_gap = 74, 4
    for row in range(5):
        for col in range(3):
            idx = row * 3 + col
            x = MARGIN + col * (COL_W + GAP)
            if idx < len(FEATURED):
                draw_featured_card(cv, x, y, COL_W, card_h, FEATURED[idx])
            elif idx == 13:
                # last row, first leftover cell: badge key
                cv.fill_rect(x, y, COL_W, card_h, (232, 228, 214))
                cv.rect(x, y, COL_W, card_h, BORDER, 1)
                cv.text(x + 8, y + 8, "HOW TO READ THE BADGES", 1.3, NAVY)
                cv.text(x + 8, y + 26, "CONFIRMED = 2+ outlets", 1.2, (60, 60, 58))
                cv.text(x + 8, y + 40, "OFFICIAL = govt or court record", 1.2, (60, 60, 58))
                cv.text(x + 8, y + 54, "CLAIM = one side, unverified", 1.2, (60, 60, 58))
            else:
                # last row, second leftover cell: about this page
                cv.fill_rect(x, y, COL_W, card_h, (232, 228, 214))
                cv.rect(x, y, COL_W, card_h, BORDER, 1)
                cv.text(x + 8, y + 8, "ABOUT THIS PAGE", 1.3, NAVY)
                cv.text(x + 8, y + 26, "26 stories: 13 featured, 13 also.", 1.2, (60, 60, 58))
                cv.text(x + 8, y + 40, "Pins 1-13 match the map below.", 1.2, (60, 60, 58))
                cv.text(x + 8, y + 54, "Every story dated Friday 4 Dec.", 1.2, (60, 60, 58))
        y += card_h + row_gap
    return y - row_gap


def draw_timeline(cv, y):
    h = 42
    y = section_label(cv, MARGIN, y, "THE DAY IN UTC")
    cv.fill_rect(MARGIN, y, W - 2 * MARGIN, h, CARD)
    cv.rect(MARGIN, y, W - 2 * MARGIN, h, BORDER, 1)
    cv.hline(MARGIN + 10, y + 11, W - 2 * MARGIN - 20, (200, 194, 176), 2)
    cell = (W - 2 * MARGIN) // len(TIMELINE)
    for i, (when, what) in enumerate(TIMELINE):
        x = MARGIN + i * cell
        cv.fill_circle(x + cell // 2, y + 11, 4, RED)
        cv.text_center(x + cell // 2, y + 18, when, 1.2, NAVY)
        cv.text_center(x + cell // 2, y + 30, what, 1.05, (70, 70, 66))
    return y + h


def draw_map_and_also(cv, y):
    h = 156
    y = section_label(cv, MARGIN, y, "WHERE IT HAPPENED - PINS 1-13 MATCH THE STORIES")
    map_w = 340
    draw_map(cv, MARGIN, y, map_w, h)
    cv.rect(MARGIN, y, map_w, h, BORDER, 1)
    ax = MARGIN + map_w + GAP
    aw = W - MARGIN - ax
    cv.text(ax, y - 1, "ALSO ON FRIDAY 4 DECEMBER", 1.4, NAVY)
    yy = y + 13
    for i, item in enumerate(ALSO):
        cv.text(ax, yy, str(i + 14) + ".", 1.2, RED)
        cv.text(ax + 24, yy, item, 1.2, (50, 50, 50))
        yy += 11
    return y + h


def draw_footer(cv, y):
    h = 54
    cv.fill_rect(MARGIN, y, W - 2 * MARGIN, h, NAVY)
    cv.text(MARGIN + 8, y + 5, "DATE CHECK - LEFT OUT ON PURPOSE:", 1.3, GOLD)
    cv.para(MARGIN + 8, y + 19, EXCLUDED, 1.2, (225, 228, 235),
            W - 2 * MARGIN - 16, 11)
    cv.text(MARGIN + 8, y + h - 12,
            "Every story above happened or was first reported on Friday 4 December 2026.",
            1.25, (255, 255, 255))
    return y + h


def check_fit():
    """Self-check: every text block must fit its box. Prints warnings."""
    bad = 0
    for num, region, badge, headline, body, why in FEATURED:
        if len(wrap_text(headline, 1.45, COL_W - 16)) > 2:
            print("FIT: card %d headline wraps to 3+ lines" % num); bad += 1
        if len(wrap_text(body, 1.1, COL_W - 16)) > 2:
            print("FIT: card %d body wraps to 3+ lines" % num); bad += 1
        if text_width("WHY: " + why, 1.15) > COL_W - 16:
            print("FIT: card %d WHY line too wide" % num); bad += 1
    for num, headline, body, source, scene in HEROES:
        if len(wrap_text(headline, 1.7, COL_W - 16)) > 2:
            print("FIT: hero %d headline wraps to 3+ lines" % num); bad += 1
        if len(wrap_text(body, 1.3, COL_W - 16)) > 3:
            print("FIT: hero %d body wraps to 4+ lines" % num); bad += 1
    for i, item in enumerate(ALSO):
        if text_width(str(i + 14) + ". " + item, 1.2) > 640:
            print("FIT: also-on %d too wide" % (i + 14)); bad += 1
    if text_width(EXCLUDED, 1.2) > 2 * (W - 2 * MARGIN - 16):
        print("FIT: exclusions wrap to 3+ lines"); bad += 1
    return bad


def render():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    y = 108
    y = draw_heroes(cv, y) + 5
    y = draw_kpis(cv, y) + 5
    y = draw_featured(cv, y) + 5
    y = draw_timeline(cv, y) + 5
    y = draw_map_and_also(cv, y) + 5
    y = draw_footer(cv, y)
    if y > H:
        print("WARNING: layout overflows by %d px" % (y - H), file=sys.stderr)
    return cv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", default=None)
    args = ap.parse_args()
    out = args.output
    if not out:
        out = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"),
                           "entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    if check_fit():
        print("text-fit warnings above", file=sys.stderr)
    png = encode_png(render())
    with open(out, "wb") as fh:
        fh.write(png)
    print("wrote %s (%d bytes)" % (out, len(png)))


if __name__ == "__main__":
    main()
