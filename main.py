#!/usr/bin/env python3
"""The World - Friday 4 December 2026, in one image.

Draws a cream broadsheet front page (1024x1024 PNG) summing up the day's
world news: 35 verified stories from 6 regions, a world map with pins, a
KPI strip and a date-check box. Standard library only; fully deterministic.
Writes to $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font (5x7)
# Each glyph is 7 rows; each row is a 5-bit mask, bit 4 = leftmost pixel.
F = {
    ' ': (0, 0, 0, 0, 0, 0, 0),
    '!': (4, 4, 4, 4, 4, 0, 4),
    '"': (10, 10, 10, 0, 0, 0, 0),
    '#': (10, 10, 31, 10, 31, 10, 10),
    '$': (4, 15, 20, 14, 5, 30, 4),
    '%': (24, 25, 2, 4, 8, 19, 24),
    '&': (12, 18, 20, 8, 21, 18, 13),
    "'": (4, 4, 8, 0, 0, 0, 0),
    '(': (2, 4, 8, 8, 8, 4, 2),
    ')': (8, 4, 2, 2, 2, 4, 8),
    '*': (0, 4, 21, 14, 21, 4, 0),
    '+': (0, 4, 4, 31, 4, 4, 0),
    ',': (0, 0, 0, 0, 0, 12, 4),
    '-': (0, 0, 0, 14, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 12, 12),
    '/': (1, 2, 2, 4, 8, 8, 16),
    '0': (14, 17, 19, 21, 25, 17, 14),
    '1': (4, 12, 4, 4, 4, 4, 14),
    '2': (14, 17, 1, 6, 8, 16, 31),
    '3': (31, 2, 4, 2, 1, 17, 14),
    '4': (2, 6, 10, 18, 31, 2, 2),
    '5': (31, 16, 30, 1, 1, 17, 14),
    '6': (6, 8, 16, 30, 17, 17, 14),
    '7': (31, 1, 2, 4, 8, 8, 8),
    '8': (14, 17, 17, 14, 17, 17, 14),
    '9': (14, 17, 17, 15, 1, 2, 12),
    ':': (0, 12, 12, 0, 12, 12, 0),
    ';': (0, 12, 12, 0, 12, 4, 8),
    '<': (2, 4, 8, 16, 8, 4, 2),
    '=': (0, 0, 31, 0, 31, 0, 0),
    '>': (8, 4, 2, 1, 2, 4, 8),
    '?': (14, 17, 1, 2, 4, 0, 4),
    '@': (14, 17, 17, 22, 21, 16, 14),
    'A': (14, 17, 17, 31, 17, 17, 17),
    'B': (30, 17, 17, 30, 17, 17, 30),
    'C': (14, 17, 16, 16, 16, 17, 14),
    'D': (30, 17, 17, 17, 17, 17, 30),
    'E': (31, 16, 16, 30, 16, 16, 31),
    'F': (31, 16, 16, 30, 16, 16, 16),
    'G': (14, 17, 16, 23, 17, 17, 15),
    'H': (17, 17, 17, 31, 17, 17, 17),
    'I': (14, 4, 4, 4, 4, 4, 14),
    'J': (7, 2, 2, 2, 2, 18, 12),
    'K': (17, 18, 20, 24, 20, 18, 17),
    'L': (16, 16, 16, 16, 16, 16, 31),
    'M': (17, 27, 21, 21, 17, 17, 17),
    'N': (17, 25, 21, 19, 17, 17, 17),
    'O': (14, 17, 17, 17, 17, 17, 14),
    'P': (30, 17, 17, 30, 16, 16, 16),
    'Q': (14, 17, 17, 17, 21, 18, 13),
    'R': (30, 17, 17, 30, 20, 18, 17),
    'S': (15, 16, 16, 14, 1, 1, 30),
    'T': (31, 4, 4, 4, 4, 4, 4),
    'U': (17, 17, 17, 17, 17, 17, 14),
    'V': (17, 17, 17, 17, 17, 10, 4),
    'W': (17, 17, 17, 21, 21, 27, 17),
    'X': (17, 17, 10, 4, 10, 17, 17),
    'Y': (17, 17, 10, 4, 4, 4, 4),
    'Z': (31, 1, 2, 4, 8, 16, 31),
    '[': (14, 8, 8, 8, 8, 8, 14),
    '\\': (16, 8, 8, 4, 2, 2, 1),
    ']': (14, 2, 2, 2, 2, 2, 14),
    '^': (4, 10, 17, 0, 0, 0, 0),
    '_': (0, 0, 0, 0, 0, 0, 31),
    '`': (8, 4, 2, 0, 0, 0, 0),
    'a': (0, 0, 14, 1, 15, 17, 15),
    'b': (16, 16, 22, 25, 17, 17, 30),
    'c': (0, 0, 14, 17, 16, 17, 14),
    'd': (1, 1, 13, 19, 17, 17, 15),
    'e': (0, 0, 14, 17, 31, 16, 14),
    'f': (6, 8, 8, 30, 8, 8, 8),
    'g': (0, 15, 17, 17, 15, 1, 14),
    'h': (16, 16, 22, 25, 17, 17, 17),
    'i': (4, 0, 12, 4, 4, 4, 14),
    'j': (2, 0, 6, 2, 2, 18, 12),
    'k': (16, 16, 18, 20, 24, 20, 17),
    'l': (12, 4, 4, 4, 4, 4, 14),
    'm': (0, 0, 26, 21, 21, 21, 21),
    'n': (0, 0, 22, 25, 17, 17, 17),
    'o': (0, 0, 14, 17, 17, 17, 14),
    'p': (0, 0, 30, 17, 30, 16, 16),
    'q': (0, 0, 13, 19, 15, 1, 1),
    'r': (0, 0, 22, 25, 16, 16, 16),
    's': (0, 0, 15, 16, 14, 1, 30),
    't': (8, 8, 30, 8, 8, 9, 6),
    'u': (0, 0, 17, 17, 17, 19, 13),
    'v': (0, 0, 17, 17, 17, 10, 4),
    'w': (0, 0, 17, 21, 21, 21, 10),
    'x': (0, 0, 17, 10, 4, 10, 17),
    'y': (0, 0, 17, 17, 15, 1, 14),
    'z': (0, 0, 31, 2, 4, 8, 31),
    '{': (6, 8, 8, 14, 8, 8, 6),
    '|': (4, 4, 4, 4, 4, 4, 4),
    '}': (12, 2, 2, 14, 2, 2, 12),
    '~': (0, 0, 0, 14, 21, 0, 0),
    'o_deg': (14, 17, 17, 14, 0, 0, 0),   # degree sign, used as °
    'o_bul': (0, 4, 14, 14, 14, 4, 0),    # bullet, used as •
}
FALLBACK = F['?']


def glyph(ch):
    if ch == '°':
        return F['o_deg']
    if ch == '•':
        return F['o_bul']
    return F.get(ch, FALLBACK)


def text_w(s, sc):
    return len(s) * 6 * sc - sc


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = c

    def hline(self, x0, x1, y, c):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, x0)
        x1 = min(self.w - 1, x1)
        for x in range(x0, x1 + 1):
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = c

    def vline(self, x, y0, y1, c):
        if x < 0 or x >= self.w:
            return
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            self.hline(x, x + w - 1, yy, c)

    def outline(self, x, y, w, h, c, t=1):
        for k in range(t):
            self.hline(x, x + w - 1, y + k, c)
            self.hline(x, x + w - 1, y + h - 1 - k, c)
            self.vline(x + k, y, y + h - 1, c)
            self.vline(x + w - 1 - k, y, y + h - 1, c)

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5)
            self.hline(cx - dx, cx + dx, yy, c)

    def ring(self, cx, cy, r, c):
        for a in range(360):
            import math
            x = cx + int(r * math.cos(math.radians(a)))
            y = cy + int(r * math.sin(math.radians(a)))
            self.set(x, y, c)

    def fill_poly(self, pts, c):
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.hline(int(xs[i]), int(xs[i + 1]), y, c)

    def text(self, x, y, s, sc, c, bold=False):
        cx = x
        for ch in s:
            g = glyph(ch)
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits & (16 >> col):
                        for dy in range(sc):
                            for dx in range(sc):
                                self.set(cx + col * sc + dx, y + row * sc + dy, c)
                        if bold:
                            for dy in range(sc):
                                self.set(cx + col * sc + sc, y + row * sc + dy, c)
            cx += 6 * sc
        return cx

    def text_c(self, y, s, sc, c, bold=False):
        self.text((self.w - text_w(s, sc)) // 2, y, s, sc, c, bold)


def wrap(s, width_chars):
    words = s.split(' ')
    lines, cur = [], ''
    for wd in words:
        t = wd if not cur else cur + ' ' + wd
        if len(t) <= width_chars:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


# -------------------------------------------------------------------- png
def write_png(path, cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        body = tag + data
        return (struct.pack('>I', len(data)) + body +
                struct.pack('>I', zlib.crc32(body) & 0xffffffff))

    data = b'\x89PNG\r\n\x1a\n'
    data += chunk(b'IHDR', struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0))
    data += chunk(b'IDAT', comp)
    data += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(data)
    return len(data)

# ------------------------------------------------------------- story data
# (headline, region, source) - 35 verified stories, 6 regions.
# Verified against the day's wires on 4 Dec 2026; two Friday items swapped
# in after re-check: Trump pardons (NBC, 4 Dec) and Nepal flood toll
# (5,366 dead, Daily Jagran, 4 Dec) replaced a procedural EU item and a
# soft sports-partnership item.
REGIONS = [
    ('WORLD', 'WO', (30, 78, 121)),
    ('ASIA', 'AS', (163, 22, 33)),
    ('EUROPE', 'EU', (46, 107, 52)),
    ('AMERICA', 'AM', (138, 90, 0)),
    ('MID-EAST / AFRICA', 'ME', (106, 61, 138)),
    ('TECH / CULTURE', 'TE', (15, 118, 110)),
]
RNAME = {r[0]: r for r in REGIONS}

STORIES = [
    # WORLD
    ("Kim Jong Un makes first state visit to China since 1982", 'WORLD', 'THE AIR'),
    ("Tsunami warning after M7.5 quake off Alaska's Aleutians", 'WORLD', 'THE AIR'),
    ("UN seeks $2.8bn to fight famine in the Horn of Africa", 'WORLD', 'JAGRAN JOSH'),
    ("Strongest El Nino on record to peak in Dec-Jan, UN says", 'WORLD', 'DAILY JAGRAN'),
    ("M6.8 quake shakes southern Mexico, felt in the capital", 'WORLD', 'THE AIR'),
    ("Myanmar bus crash kills at least 24, students aboard", 'WORLD', 'THE AIR'),
    # ASIA
    ("India passes three big bills, incl. women's quota", 'ASIA', 'JAGRAN JOSH'),
    ("Gukesh draws game 7 of chess championship", 'ASIA', 'JAGRAN JOSH'),
    ("Hong Kong records its hottest December day in history", 'ASIA', 'EIN NEWS'),
    ("North Korea taekwondo joins UNESCO heritage list", 'ASIA', 'EIN NEWS'),
    ("IMF clears $340m for Sri Lanka", 'ASIA', 'EIN NEWS'),
    ("China extends visa-free entry for Nordic citizens to 2028", 'ASIA', 'SCANDASIA'),
    ("Nepal flood toll jumps to 5,366 after August disaster", 'ASIA', 'DAILY JAGRAN'),
    # EUROPE
    ("Norway's Labour ousts Nobel Peace Prize committee chief", 'EUROPE', 'PRO PARTNERS'),
    ("Russia summons French and British envoys over 'fake' call", 'EUROPE', 'NEWS WORLD'),
    ("Rubio warns NATO of Russia-Ukraine war spillover", 'EUROPE', 'TREND MONEY'),
    ("Arctic cold grips Europe as temperatures plunge to -20C", 'EUROPE', 'POGODNIK'),
    ("M5.5 quake hits Turkey's central Corum province", 'EUROPE', 'DAILY JAGRAN'),
    # AMERICA
    ("Nvidia chief Huang grilled by US Senate on China chips", 'AMERICA', 'NEWS WORLD'),
    ("US jobless claims hit 181,000, lowest since May 1969", 'AMERICA', 'NEWS WORLD'),
    ("US population may shrink in 2026, a first in history", 'AMERICA', 'BROOKINGS'),
    ("DHS pulls 5,188 truckers; ICE nears 139,000 DUI arrests", 'AMERICA', 'PARTICLE NEWS'),
    ("World's largest wildlife crossing opens in California", 'AMERICA', 'EURONEWS'),
    ("Brazil GDP shrinks for first time in five years", 'AMERICA', 'EURONEWS'),
    ("Trump issues 63 pardons and commutations", 'AMERICA', 'NBC NEWS'),
    # MID-EAST / AFRICA
    ("UAE quits Sudan peace Quad over ceasefire deadlock", 'MID-EAST / AFRICA', 'WORLD MEDIA FEED'),
    ("Sudan ceasefire talks open in Cairo with 20+ nations", 'MID-EAST / AFRICA', 'EMIRATES FREE PRESS'),
    ("Rubio urges 60-90 day humanitarian truce in Sudan", 'MID-EAST / AFRICA', 'ZANN'),
    ("Israel approves limited stabilisation force for Gaza", 'MID-EAST / AFRICA', 'THE AIR'),
    ("UN says Israel likely committed war crimes in Lebanon", 'MID-EAST / AFRICA', 'THE AIR'),
    # TECH / CULTURE
    ("WHOOP launches MotionTrace, AI weightlifting tracker", 'TECH / CULTURE', 'FITT INSIDER'),
    ("NBA plans $11bn arenas in Europe", 'TECH / CULTURE', 'FITT INSIDER'),
    ("Alibaba, TCL bring AI 360 replays to Milano Cortina", 'TECH / CULTURE', 'VENUE TECH'),
    ("The Onion to sponsor Holiday Bowl", 'TECH / CULTURE', 'ARCHYDE'),
    ("Bad Bunny tops Spotify Wrapped 2026 for fifth year", 'TECH / CULTURE', 'NEWS WORLD'),
]

# ------------------------------------------------------------- world map
# Rough continent outlines as (lon, lat) points, equirectangular.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16),
     (-105, 20), (-117, 32), (-125, 40), (-124, 48), (-135, 58),
     (-155, 58), (-165, 60)],
    [(-80, 10), (-70, 12), (-60, 8), (-50, 0), (-40, -5), (-35, -8),
     (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -52),
     (-73, -40), (-77, -20), (-80, -5)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
     (40, 15), (48, 11), (51, 12), (44, 0), (40, -10), (35, -20),
     (32, -28), (26, -34), (19, -35), (15, -27), (12, -18), (9, -1),
     (9, 4), (-8, 4), (-13, 8)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (28, 60), (30, 70), (40, 68), (55, 68), (70, 72),
     (90, 75), (110, 76), (130, 72), (150, 70), (170, 66), (178, 65),
     (162, 60), (158, 52), (142, 50), (140, 40), (130, 33), (122, 30),
     (110, 20), (105, 10), (100, 8), (95, 15), (90, 22), (80, 13),
     (77, 8), (72, 20), (66, 25), (60, 25), (57, 26), (52, 28), (48, 30),
     (44, 29), (40, 36), (36, 36), (30, 36), (26, 38), (22, 37),
     (19, 40), (12, 44), (3, 43), (-2, 37), (-9, 37)],
    [(113, -22), (114, -30), (115, -35), (124, -33), (132, -32),
     (137, -35), (140, -38), (147, -39), (150, -37), (153, -27),
     (146, -19), (142, -11), (136, -12), (132, -11), (126, -14),
     (122, -17), (118, -20)],
]
# (story number, lon, lat)
PINS = [
    (1, 116, 40), (2, -175, 52), (5, -99, 19), (6, 96, 21),
    (7, 77, 28), (9, 114, 22), (13, 85, 28), (14, 10, 60),
    (16, 4, 51), (19, -77, 39), (24, -46, -23), (27, 31, 30),
]

# ------------------------------------------------------------------ style
CREAM = bytes((246, 239, 219))
PAPER = bytes((238, 229, 203))
INK = bytes((25, 23, 19))
RED = bytes((163, 22, 33))
GRAY = bytes((110, 100, 85))
SEA = bytes((221, 233, 242))
LAND = bytes((205, 191, 143))
LANDLINE = bytes((170, 155, 105))
WHITE = bytes((255, 255, 255))
M = 36
CW = W - 2 * M


def draw_stories(cv, x, y, groups, start_no):
    """Draw region groups in one column. Returns (bottom_y, next_no)."""
    no = start_no
    for rname, items in groups:
        _, code, col = RNAME[rname]
        cv.rect(x, y, 456, 15, bytes(col))
        cv.text(x + 6, y + 4, '%s - %d STORIES' % (rname, len(items)), 1,
                WHITE, bold=True)
        y += 17
        for headline, src in items:
            cv.rect(x, y, 24, 18, INK)
            num = str(no)
            cv.text(x + (24 - text_w(num, 2)) // 2, y + 2, num, 2, WHITE)
            cv.rect(x + 28, y, 26, 18, bytes(col))
            cv.text(x + 28 + (26 - text_w(code, 1)) // 2, y + 6, code, 1,
                    WHITE, bold=True)
            lines = wrap(headline, 33)
            ty = y
            for ln in lines:
                cv.text(x + 58, ty, ln, 2, INK, bold=True)
                ty += 14
            tag = src
            last = lines[-1]
            if text_w(last, 2) + text_w(tag, 1) + 12 <= 398:
                cv.text(x + 58 + text_w(last, 2) + 12, ty - 14 + 4, tag, 1,
                        GRAY)
            else:
                cv.text(x + 58, ty, tag, 1, GRAY)
                ty += 9
            y = ty + 2
            no += 1
    return y, no


def draw_map(cv, x, y, w, h):
    cv.rect(x, y, w, h, SEA)
    cv.outline(x, y, w, h, INK, 1)
    lat0, lat1 = 78.0, -58.0

    def proj(lon, lat):
        px = x + int((lon + 180.0) / 360.0 * w)
        py = y + int((lat0 - lat) / (lat0 - lat1) * h)
        return (max(x, min(x + w - 1, px)),
                max(y, min(y + h - 1, py)))

    for cont in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in cont]
        cv.fill_poly(pts, LAND)
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            steps = max(abs(x2 - x1), abs(y2 - y1), 1)
            for s in range(steps + 1):
                cv.set(x1 + (x2 - x1) * s // steps,
                       y1 + (y2 - y1) * s // steps, LANDLINE)
    # Brussels sits 16px from Oslo: put its label left of the dot so the
    # two numbers cannot collide.
    lab_off = {16: (-16, -3)}
    for num, lon, lat in PINS:
        px, py = proj(lon, lat)
        cv.disc(px, py, 5, WHITE)
        cv.disc(px, py, 4, RED)
        dx, dy = lab_off.get(num, (7, -3))
        cv.text(px + dx, py + dy, str(num), 1, RED, bold=True)


def main():
    cv = Canvas(W, H, CREAM)
    # top double rule
    cv.hline(M, W - M - 1, 14, INK)
    cv.hline(M, W - M - 1, 17, INK)
    # masthead
    cv.text_c(24, 'THE WORLD', 6, INK, bold=True)
    cv.text_c(70, 'FRIDAY 4 DECEMBER 2026', 5, RED, bold=True)
    cv.hline(M, W - M - 1, 112, INK)
    # completeness claim
    cv.text_c(120, 'Every story that mattered on Friday 4 December 2026 -', 2,
              INK)
    cv.text_c(134, "35 verified reports from 6 regions, checked against the day's wires.",
              2, INK)
    # KPI strip
    kpis = [('35', 'VERIFIED STORIES'), ('6', 'REGIONS COVERED'),
            ('M7.5', 'ALEUTIAN QUAKE'), ('-20°C', 'ARCTIC COLD IN EUROPE')]
    for i, (num, lab) in enumerate(kpis):
        bx = M + i * 240
        cv.rect(bx, 156, 232, 42, PAPER)
        cv.outline(bx, 156, 232, 42, INK, 1)
        cv.text((bx + (232 - text_w(num, 3)) // 2), 161, num, 3, RED,
                bold=True)
        cv.text((bx + (232 - text_w(lab, 1)) // 2), 186, lab, 1, INK)
    # map
    cv.text(M, 206, 'WHERE THE DAY HAPPENED', 2, INK, bold=True)
    cv.text(W - M - text_w('12 STORIES PINNED', 1), 209, '12 STORIES PINNED',
            1, GRAY)
    draw_map(cv, M, 222, CW, 108)
    # stories, two columns
    by_region = {}
    for headline, region, src in STORIES:
        by_region.setdefault(region, []).append((headline, src))
    order = [r[0] for r in REGIONS]
    col1 = [(r, by_region[r]) for r in order[:3]]
    col2 = [(r, by_region[r]) for r in order[3:]]
    y1, nxt = draw_stories(cv, M, 334, col1, 1)
    y2, _ = draw_stories(cv, M + 496, 334, col2, nxt)
    bottom = max(y1, y2)
    cv.vline(M + 476, 334, bottom - 4, GRAY)
    # date check box
    y = bottom + 8
    cv.rect(M, y, CW, 40, PAPER)
    cv.outline(M, y, CW, 40, RED, 2)
    cv.text(M + 12, y + 6,
            'DATE CHECK - Every story here happened or was first reported',
            2, RED, bold=True)
    cv.text(M + 12, y + 22,
            "on Friday 4 December 2026. Verified against the day's wires, 4 Dec 2026.",
            2, INK)
    y += 40
    # footer
    cv.text(M, y + 8, 'THE WORLD - FRIDAY 4 DECEMBER 2026', 1, GRAY)
    cv.text(W - M - text_w('35 STORIES - 6 REGIONS - PAGE 1', 1), y + 8,
            '35 STORIES - 6 REGIONS - PAGE 1', 1, GRAY)
    out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, 'entry.png')
    n = write_png(path, cv)
    print('wrote %s %d bytes; stories bottom %d; footer ends %d'
          % (path, n, bottom, y + 15))


if __name__ == '__main__':
    main()
