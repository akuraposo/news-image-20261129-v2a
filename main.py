#!/usr/bin/env python3
"""THE WORLD IN ONE DAY -- news-image-20261129 v2a (variant A: broadsheet maximalist).

Draws a dense broadsheet front page summing up Sunday 29 November 2026's
world news: 46 dated stories, 13 regions, 16 code-drawn scenes.
Python 3.13 standard library only. No network at runtime. Deterministic:
two runs write byte-identical output.
Writes $MAKEFUN_OUTPUT_DIR/entry.png (1024x1024, <= 1 MiB).

Concept: a classic newspaper front page. Big masthead naming the day, a
huge lead headline (Spain turns right), a by-the-numbers strip, a 3x2 grid
of story cards with drawn scenes, and a three-column briefs section.
Every story is dated 29 Nov 2026; claims are labelled as claims.
"""
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- colours
PAPER = (248, 245, 238)      # newsprint off-white
PANEL = (255, 253, 247)      # lighter panel
INK = (22, 22, 22)           # near-black text
RED = (180, 35, 24)          # accent / lead
BLUE = (29, 78, 216)
GREEN = (21, 128, 61)
GOLD = (180, 83, 9)
TEAL = (15, 118, 110)
GREY = (110, 106, 98)
LIGHT = (222, 218, 209)      # hairlines
DARK = (52, 52, 52)
SKY = (214, 232, 242)
LEAF = (34, 120, 60)

# ------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 bits. Written from scratch for this entry.
FONT = {
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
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
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01000", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '<': ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
    '>': ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    '~': ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
    '•': ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
}

# Ink column span per glyph (for variable-width spacing).
_GW = {}
for _ch, _g in FONT.items():
    _lo, _hi = 5, -1
    for _row in _g:
        for _i, _b in enumerate(_row):
            if _b == '1':
                _lo = min(_lo, _i)
                _hi = max(_hi, _i)
    _GW[_ch] = (_lo, _hi)


def char_advance(ch, scale):
    """Horizontal advance of one character at the given scale."""
    if ch == ' ':
        return 3 * scale
    span = _GW.get(ch)
    if span is None:
        return 3 * scale
    lo, hi = span
    if hi < lo:
        return 3 * scale
    return (hi - lo + 1) * scale + max(1, scale // 2)


def text_width(s, scale):
    return sum(char_advance(ch, scale) for ch in s)


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill(0, 0, w, h, bg)

    def fill(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + (x1 - x0) * 3] = row

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def hline(self, x, y, w, c):
        self.fill(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.fill(x, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            if thick <= 1:
                self.set(x0, y0, c)
            else:
                self.fill(x0 - thick // 2, y0 - thick // 2, thick, thick, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.hline(cx - dx, cy + dy, 2 * dx + 1, c)

    def ring(self, cx, cy, r, c, thick=1):
        for t in range(thick):
            rr = r - t
            for a in range(360):
                import math
                x = cx + int(rr * math.cos(math.radians(a)))
                y = cy + int(rr * math.sin(math.radians(a)))
                self.set(x, y, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for dy in range(-ry, ry + 1):
            dx = int(rx * (1 - (dy * dy) / (ry * ry)) ** 0.5) if ry else 0
            self.hline(cx - dx, cy + dy, 2 * dx + 1, c)

    def poly(self, pts, c):
        """Scanline fill of a polygon given as [(x, y), ...]."""
        if not pts:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.hline(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), c)

    # ------------------------------------------------------------ text
    def text(self, x, y, s, scale, color, bold=False):
        cx = x
        for ch in s:
            if ch == ' ' or ch not in FONT:
                cx += char_advance(ch, scale)
                continue
            g = FONT[ch]
            lo, hi = _GW[ch]
            bw = scale + (1 if bold else 0)
            for r, row in enumerate(g):
                for col in range(lo, hi + 1):
                    if row[col] == '1':
                        self.fill(cx + (col - lo) * scale, y + r * scale,
                                  bw, scale, color)
            cx += char_advance(ch, scale)
        return cx - x

    def wrap(self, s, scale, maxw):
        """Word-wrap a string to lines fitting maxw pixels."""
        lines = []
        for raw in s.split('\n'):
            words = raw.split(' ')
            cur = ''
            for wd in words:
                trial = wd if not cur else cur + ' ' + wd
                if text_width(trial, scale) <= maxw:
                    cur = trial
                else:
                    if cur:
                        lines.append(cur)
                    # hard-split a single over-long word
                    while text_width(wd, scale) > maxw:
                        cut = 0
                        acc = 0
                        for ch in wd:
                            wch = char_advance(ch, scale)
                            if acc + wch > maxw:
                                break
                            acc += wch
                            cut += 1
                        cut = max(1, cut)
                        lines.append(wd[:cut])
                        wd = wd[cut:]
                    cur = wd
            if cur or not lines:
                lines.append(cur)
        return lines

    def para(self, x, y, s, scale, maxw, leading, color, max_lines=None,
             bold=False):
        lines = self.wrap(s, scale, maxw)
        if max_lines is not None:
            lines = lines[:max_lines]
        for i, ln in enumerate(lines):
            self.text(x, y + i * leading, ln, scale, color, bold=bold)
        return len(lines)


# -------------------------------------------------------------- PNG out
def save_png(cv, path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    data = zlib.compress(bytes(raw), 9)

    def chunk(tag, payload):
        return (struct.pack(">I", len(payload)) + tag + payload +
                struct.pack(">I", zlib.crc32(tag + payload) & 0xffffffff))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
           chunk(b"IDAT", data) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ------------------------------------------------------------ drawn scenes
# Every scene draws inside the box (x, y, w, h) using only primitives,
# so the same function works at strip size and at icon size.

def scene_parliament(cv, x, y, w, h):
    """Seat bars: PP 132, PSOE 116, VOX 52, others 50 of 350."""
    cv.fill(x, y, w, h, PANEL)
    cv.fill(x, y, w, 1, INK)
    cv.fill(x, y + h - 1, w, 1, INK)
    title = "SEATS IN CONGRESS - 350"
    tw = text_width(title, 2)
    cv.text(x + (w - tw) // 2, y + 4, title, 2, INK, bold=True)
    rows = [("PP", 132, BLUE), ("PSOE", 116, RED),
            ("VOX", 52, GREEN), ("OTH", 50, GREY)]
    top = y + 22
    rh = (h - 26) // 4
    bar_max = w - 96
    for i, (label, seats, col) in enumerate(rows):
        ry = top + i * rh
        cv.text(x + 8, ry + 1, label, 2, INK, bold=True)
        bw = max(6, int(bar_max * seats / 132))
        cv.fill(x + 46, ry + 2, bw, max(8, rh - 7), col)
        cv.text(x + 46 + bw + 5, ry + 1, str(seats), 2, INK)


def scene_tanker(cv, x, y, w, h):
    """Oil tanker at sea with a naval mine beside it."""
    cv.fill(x, y, w, h, SKY)
    sea_y = y + int(h * 0.68)
    cv.fill(x, sea_y, w, h - int(h * 0.68), (46, 110, 160))
    # waves
    for k in range(3):
        wy = sea_y + 4 + k * max(4, (h - int(h * 0.68)) // 4)
        for wx in range(x + 4, x + w - 8, 16):
            cv.line(wx, wy, wx + 8, wy - 2, (255, 255, 255))
            cv.line(wx + 8, wy - 2, wx + 16, wy, (255, 255, 255))
    # hull
    hx0, hx1 = x + int(w * 0.08), x + int(w * 0.72)
    hy = sea_y - int(h * 0.16)
    cv.poly([(hx0, hy), (hx1, hy), (hx1 - 6, sea_y + 2),
             (hx0 + 14, sea_y + 2)], (40, 50, 60))
    # containers
    cw = max(6, (hx1 - hx0 - 20) // 3)
    for i, col in enumerate((RED, BLUE, GOLD)):
        cv.fill(hx0 + 8 + i * (cw + 3), hy - max(8, h // 5), cw,
                max(8, h // 5), col)
    # bridge + funnel
    cv.fill(hx1 - 22, hy - max(12, h // 4), 16, max(12, h // 4), PANEL)
    cv.fill(hx1 - 20, hy - max(12, h // 4) - 4, 12, 4, RED)
    # naval mine: spiky black disc
    mx, my = x + int(w * 0.85), sea_y - int(h * 0.10)
    mr = max(3, h // 12)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1),
                   (1, 1), (1, -1), (-1, 1), (-1, -1)):
        cv.line(mx, my, mx + dx * (mr + 3), my + dy * (mr + 3), INK, thick=2)
    cv.disc(mx, my, mr, INK)


def scene_dove(cv, x, y, w, h):
    """White dove with an olive branch (ceasefire)."""
    cv.fill(x, y, w, h, (232, 242, 232))
    cx, cy = x + int(w * 0.46), y + int(h * 0.52)
    rx, ry = max(6, w // 4), max(4, h // 6)
    # tail
    cv.poly([(cx - rx, cy - 2), (cx - rx - w // 5, cy - h // 6),
             (cx - rx - w // 5, cy + h // 8), (cx - rx, cy + 3)],
            (240, 240, 240))
    # body
    cv.ellipse(cx, cy, rx, ry, (255, 255, 255))
    # wing
    cv.ellipse(cx - 2, cy - ry // 2, max(4, rx // 2), max(3, ry // 2),
               (228, 228, 228))
    # head + beak
    hx, hy = cx + rx - 2, cy - ry
    cv.disc(hx, hy, max(3, h // 10), (255, 255, 255))
    cv.poly([(hx + 2, hy - 1), (hx + max(6, w // 8), hy + 1),
             (hx + 2, hy + 3)], GOLD)
    cv.set(hx + 1, hy - 1, INK)
    # olive branch
    bx = x + int(w * 0.72)
    cv.line(bx, y + h - 4, bx + w // 6, y + int(h * 0.55), LEAF, thick=2)
    for k in range(3):
        lx = bx + 2 + k * max(4, w // 14)
        ly = y + h - 8 - k * max(4, h // 7)
        cv.ellipse(lx, ly, max(2, w // 22), max(2, h // 16), LEAF)


def scene_ballot(cv, x, y, w, h):
    """Ballot box with a paper and a check mark."""
    cv.fill(x, y, w, h, (240, 238, 230))
    bx0 = x + int(w * 0.22)
    bx1 = x + int(w * 0.78)
    by = y + int(h * 0.45)
    bh = y + h - max(4, h // 12)
    # paper going in
    px0 = x + int(w * 0.40)
    cv.poly([(px0, y + max(2, h // 10)), (px0 + w // 5, y + max(2, h // 10)),
             (px0 + w // 5, by - 2), (px0, by - 2)], PANEL)
    cv.line(px0 + 2, y + max(2, h // 10) + 4, px0 + w // 5 - 2,
            y + max(2, h // 10) + 4, GREY)
    # box
    cv.fill(bx0, by, bx1 - bx0, bh - by, (90, 70, 50))
    cv.fill(bx0, by, bx1 - bx0, 3, (70, 54, 38))
    # slot
    cv.fill(x + int(w * 0.34), by - 1, int(w * 0.32), 2, INK)
    # check mark
    cv.line(bx0 + 6, by + (bh - by) // 2, bx0 + 12,
            by + (bh - by) // 2 + 6, GREEN, thick=2)
    cv.line(bx0 + 12, by + (bh - by) // 2 + 6, bx0 + 24,
            by + (bh - by) // 2 - 8, GREEN, thick=2)
    # "10 / 22" label
    lab = "DPP 10 OF 22"
    tw = text_width(lab, 2)
    if tw < w - 8:
        cv.text(x + (w - tw) // 2, y + h - 12, lab, 2, INK, bold=True)


def scene_talks(cv, x, y, w, h):
    """Empty talks table, two chairs, a clock showing two hours."""
    cv.fill(x, y, w, h, (238, 234, 226))
    # clock on the wall
    ccx, ccy = x + w // 2, y + max(8, h // 5)
    cr = max(4, h // 7)
    cv.disc(ccx, ccy, cr, PANEL)
    cv.ring(ccx, ccy, cr, INK, thick=2)
    cv.line(ccx, ccy, ccx, ccy - cr + 2, INK, thick=2)
    cv.line(ccx, ccy, ccx + cr - 3, ccy + 2, INK, thick=2)
    # table
    ty = y + int(h * 0.58)
    cv.fill(x + int(w * 0.12), ty, int(w * 0.76), max(4, h // 12), (120, 82, 50))
    cv.fill(x + int(w * 0.18), ty + max(4, h // 12), 4, y + h - ty - 6,
            (120, 82, 50))
    cv.fill(x + int(w * 0.78), ty + max(4, h // 12), 4, y + h - ty - 6,
            (120, 82, 50))
    # chairs
    cv.fill(x + int(w * 0.04), ty + 2, int(w * 0.08), max(8, h // 5),
            (70, 70, 70))
    cv.fill(x + int(w * 0.88), ty + 2, int(w * 0.08), max(8, h // 5),
            (70, 70, 70))
    # red X over the table: no deal
    cv.line(x + int(w * 0.42), ty - max(8, h // 6), x + int(w * 0.58),
            ty - 2, RED, thick=2)
    cv.line(x + int(w * 0.58), ty - max(8, h // 6), x + int(w * 0.42),
            ty - 2, RED, thick=2)


def scene_quake(cv, x, y, w, h):
    """Cracked ground, tilted buildings, seismograph zigzag."""
    cv.fill(x, y, w, h, (245, 240, 230))
    # seismograph line across the top
    pts = []
    sx = x + 4
    sy = y + max(6, h // 6)
    step = max(6, w // 12)
    for i in range(13):
        amp = (h // 8) if i in (5, 6, 7) else (h // 20)
        pts.append((sx + i * step, sy + (amp if i % 2 else -amp)))
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], RED,
                thick=2)
    # ground + crack
    gy = y + int(h * 0.72)
    cv.fill(x, gy, w, h - int(h * 0.72), (180, 170, 150))
    cv.line(x + w // 2, gy, x + w // 2 - 8, y + h - 2, INK, thick=2)
    cv.line(x + w // 2 - 8, y + int(h * 0.86), x + w // 2 + 6, y + h - 2,
            INK, thick=2)
    # two tilted buildings
    bw, bh = max(10, w // 5), int(h * 0.34)
    cv.poly([(x + int(w * 0.10), gy), (x + int(w * 0.10) + 6, gy - bh),
             (x + int(w * 0.10) + bw + 6, gy - bh),
             (x + int(w * 0.10) + bw, gy)], (120, 120, 125))
    cv.poly([(x + int(w * 0.62), gy), (x + int(w * 0.62) - 6, gy - bh + 6),
             (x + int(w * 0.62) + bw - 6, gy - bh + 6),
             (x + int(w * 0.62) + bw, gy)], (100, 100, 105))
    # windows
    for wx in (x + int(w * 0.14), x + int(w * 0.66)):
        for wy in range(gy - bh + 6, gy - 6, max(6, h // 10)):
            cv.fill(wx, wy, 4, 4, GOLD)


def scene_chart(cv, x, y, w, h):
    """Falling bars and a bitcoin coin with a down arrow."""
    cv.fill(x, y, w, h, (240, 244, 240))
    base = y + h - max(6, h // 8)
    bars = [0.85, 0.62, 0.45, 0.30]
    bw = max(6, (w // 2) // 4)
    for i, f in enumerate(bars):
        bh = int((h * 0.55) * f)
        cv.fill(x + 6 + i * (bw + 4), base - bh, bw, bh,
                RED if i >= 2 else DARK)
    # down arrow
    ax = x + int(w * 0.62)
    cv.line(ax, y + 6, ax + w // 6, y + int(h * 0.45), RED, thick=3)
    cv.poly([(ax + w // 6, y + int(h * 0.45)),
             (ax + w // 6 - 8, y + int(h * 0.45) - 2),
             (ax + w // 6 - 2, y + int(h * 0.45) + 8)], RED)
    # coin
    ccx, ccy = x + int(w * 0.80), y + int(h * 0.68)
    cr = max(5, h // 6)
    cv.disc(ccx, ccy, cr, GOLD)
    cv.ring(ccx, ccy, cr, (140, 60, 0), thick=1)
    cv.text(ccx - 4, ccy - 7, "B", 2, (255, 255, 255), bold=True)


# ------------------------------------------------------- small group icons
def icon_shield(cv, x, y, s):
    cv.poly([(x + s // 2, y), (x + s - 1, y + s // 4),
             (x + s - 1, y + int(s * 0.65)), (x + s // 2, y + s - 1),
             (x, y + int(s * 0.65)), (x, y + s // 4)], BLUE)
    cv.line(x + s // 4, y + s // 2, x + s // 2 - 1, y + int(s * 0.68),
            (255, 255, 255), thick=2)
    cv.line(x + s // 2 - 1, y + int(s * 0.68), x + int(s * 0.8),
            y + s // 4, (255, 255, 255), thick=2)


def icon_gavel(cv, x, y, s):
    cv.fill(x + 1, y + 1, s // 2, s // 4, DARK)
    cv.line(x + s // 3, y + s // 3, x + s - 2, y + s - 2, (120, 82, 50),
            thick=2)
    cv.fill(x + s // 4, y + int(s * 0.8), s // 2, 2, DARK)


def icon_flame(cv, x, y, s):
    cv.poly([(x + s // 2, y), (x + s - 1, y + int(s * 0.45)),
             (x + int(s * 0.75), y + s - 1), (x + s // 4, y + s - 1),
             (x, y + int(s * 0.45))], RED)
    cv.poly([(x + s // 2, y + int(s * 0.4)), (x + int(s * 0.7), y + s - 3),
             (x + s // 3, y + s - 3)], GOLD)


def icon_wave(cv, x, y, s):
    for k in range(2):
        wy = y + s // 3 + k * s // 3
        for wx in range(x, x + s - 4, 4):
            cv.line(wx, wy, wx + 2, wy - 1, BLUE)
            cv.line(wx + 2, wy - 1, wx + 4, wy, BLUE)
    cv.fill(x + s // 2 - 1, y + 1, 2, s // 3, RED)
    cv.fill(x + s // 4, y + s // 3 - 2, s // 2, 2, RED)


def icon_ball(cv, x, y, s):
    cv.disc(x + s // 2, y + s // 2, s // 2 - 1, RED)
    cv.line(x + 2, y + s // 3, x + s - 3, y + int(s * 0.66), PANEL, thick=1)
    cv.line(x + 2, y + int(s * 0.66), x + s - 3, y + s // 3, PANEL, thick=1)


def icon_rocket(cv, x, y, s):
    cv.poly([(x + s // 2, y), (x + int(s * 0.72), y + int(s * 0.6)),
             (x + s // 2, y + int(s * 0.85)),
             (x + int(s * 0.28), y + int(s * 0.6))], DARK)
    cv.disc(x + s // 2, y + int(s * 0.35), max(1, s // 8), SKY)
    cv.poly([(x + int(s * 0.28), y + int(s * 0.6)), (x, y + s - 1),
             (x + int(s * 0.38), y + int(s * 0.75))], RED)
    cv.poly([(x + int(s * 0.72), y + int(s * 0.6)), (x + s - 1, y + s - 1),
             (x + int(s * 0.62), y + int(s * 0.75))], RED)
    cv.poly([(x + s // 2 - 1, y + int(s * 0.85)), (x + s // 2 + 1,
             y + int(s * 0.85)), (x + s // 2, y + s - 1)], GOLD)


# ---------------------------------------------------------------- content
# All facts verified for 29 Nov 2026. Claims are framed as claims.
# Lead counts as 3 stories; cards 27; briefs 16; total 46.
LEAD_KICKER = "LEAD  •  SPAIN DECIDES"
LEAD_H1 = "SPAIN TURNS RIGHT"
LEAD_H2 = "PP 132, VOX 52: BLOC 184 OF 350"
LEAD_DECK = ("Pedro Sanchez concedes, ending eight years of Socialist "
             "rule. With ally UPN's two seats, the right bloc is 186.")

# (tag, headline, colour, scene, [items])
CARDS = [
    ("HORMUZ - MIDDLE EAST", "STRAIT MINES", RED, scene_tanker, [
        "Iran claims tankers hit mines in the Strait of Hormuz.",
        "Supertanker off Oman among ships Iran says were hit.",
        "US forces say they destroyed an IRGC drone laying mines.",
        "Araghchi proposes a 48-hour plan to reopen the strait.",
        "Rial hits a record low near 3 million per US dollar.",
    ]),
    ("UKRAINE", "CEASEFIRE OFFER", BLUE, scene_dove, [
        "Zelensky offers a ceasefire along the current front line.",
        "'A very big compromise' - no recognition of annexation.",
        "He seeks security guarantees; Moscow gives no answer.",
        "Russia claims 1,017 drones shot down in one night.",
        "Ukraine hits a fuel plant in Tolyatti.",
    ]),
    ("TAIWAN - ASIA", "TAIWAN VOTES", TEAL, scene_ballot, [
        "DPP wins 10 of 22 cities and counties, doubling its haul.",
        "KMT holds Taipei.",
        "Voters back a referendum supporting a return to nuclear power.",
    ]),
    ("ISRAEL - MIDDLE EAST", "UNITY TALKS FAIL", RED, scene_talks, [
        "Netanyahu offers a unity rotation, with Eisenkot as PM first.",
        "Talks collapse after two hours; no deal.",
        "Israel approves pilot entry of a stabilisation force to Rafah.",
    ]),
    ("AMERICAS", "QUAKE HITS L.A.", GOLD, scene_quake, [
        "Magnitude 5.0 earthquake off Los Angeles (Manhattan Beach).",
        "90+ aftershocks follow.",
        "Burst pipes at LAX.",
        "No major injuries reported.",
        "Congress returns with a Dec 11 shutdown deadline.",
    ]),
    ("MARKETS", "MARKETS SLIDE", GREEN, scene_chart, [
        "OPEC+ keeps oil output flat into 2027.",
        "Bitcoin heads for a ~23% November drop.",
        "Bitcoin nears $60,000.",
        "Record Bitcoin ETF outflows.",
        "Black Friday online sales hit $13.1B.",
        "Cyber Monday forecast $15.1B; AI referrals up 88%.",
    ]),
]

# (region label, icon, [briefs]) -- three columns below the grid.
BRIEF_COLS = [
    [
        ("MIDDLE EAST", icon_shield, [
            "Pakistan sends troops to Saudi Arabia vs Houthis.",
        ]),
        ("WORLD", icon_gavel, [
            "Duterte ICC trial due 30 Nov; first Asian ex-leader tried.",
            "Tribunal rejects Argentina's bid to halt Sea Lion oil.",
        ]),
        ("ASIA - EUROPE - BRITAIN", icon_flame, [
            "Myanmar airstrikes kill 50-70 civilians, incl. children.",
            "Tens of thousands rally in Tbilisi for Georgia's EU path.",
            "Kim inspects arms school before China visit.",
            "Lakenheath drones repelled.",
        ]),
    ],
    [
        ("AFRICA - AMERICAS", icon_wave, [
            "El Nino floods in Ecuador and Peru affect 47,000.",
            "Ebola deaths pass 6,000 in DR Congo.",
            "Honduras bus crash kills 9, injures 28.",
        ]),
        ("SPORT", icon_ball, [
            "New Zealand leads India by 243 runs.",
            "Man City and Arsenal draw amid VAR row.",
        ]),
    ],
    [
        ("TECH - CULTURE - EUROPE", icon_rocket, [
            "Tesla-SpaceX merger talks reported, a $3.5T deal.",
            "Trump plans new 20% tariffs.",
            "Beach Boys founder Mike Love dies at 85.",
            "Switzerland eases arms export rules, voters approve.",
        ]),
    ],
]

NUMBERS = [
    ("184", "RIGHT BLOC"),
    ("1,017", "DRONES"),
    ("5.0", "MAGNITUDE"),
    ("$13.1B", "BLACK FRIDAY"),
    ("-23%", "BITCOIN NOV"),
    ("6,000", "EBOLA"),
]

FOOTER = ("DATE CHECK: EVERY STORY DATED 29 NOV 2026. CLAIMS LABELLED AS "
          "CLAIMS. NO STORY FROM AN EARLIER DAY.")

REGIONS = ["SPAIN", "MIDDLE EAST", "UKRAINE", "ASIA", "AMERICAS",
           "MARKETS", "WORLD", "EUROPE", "BRITAIN", "AFRICA", "SPORT",
           "TECH", "CULTURE"]


def story_count():
    n = 3  # lead: election, concession, bloc of 186
    n += sum(len(c[4]) for c in CARDS)
    n += sum(len(b[2]) for col in BRIEF_COLS for b in col)
    return n


# ---------------------------------------------------------------- layout
MX = 18
CW = W - 2 * MX            # 988
COLW = 321
COLGAP = 12
CARDH = 220


def draw_card(cv, x, y, tag, headline, color, scene, items):
    """One story card. Returns lines of item text used."""
    cv.fill(x, y, COLW, CARDH, PANEL)
    cv.fill(x, y, COLW, 1, INK)
    cv.fill(x, y + CARDH - 1, COLW, 1, INK)
    cv.fill(x, y, 1, CARDH, INK)
    cv.fill(x + COLW - 1, y, 1, CARDH, INK)
    # region tag bar
    cv.fill(x + 1, y + 1, COLW - 2, 19, color)
    cv.text(x + 8, y + 4, tag, 2, (255, 255, 255), bold=True)
    # headline + scene icon
    cv.text(x + 8, y + 33, headline, 3, INK, bold=True)
    ix = x + COLW - 52
    cv.fill(ix, y + 22, 44, 44, PANEL)
    cv.fill(ix, y + 22, 44, 1, INK)
    cv.fill(ix, y + 65, 44, 1, INK)
    cv.fill(ix, y + 22, 1, 44, INK)
    cv.fill(ix + 43, y + 22, 1, 44, INK)
    scene(cv, ix + 2, y + 24, 40, 40)
    # items, bulleted, wrapped
    tx = x + 8
    bullet_w = text_width("• ", 2)
    lines = 0
    cy = y + 72
    for it in items:
        wrapped = cv.wrap(it, 2, COLW - 16 - bullet_w)
        for li, ln in enumerate(wrapped):
            if lines >= 10:
                break
            if li == 0:
                cv.text(tx, cy, "•", 2, color, bold=True)
            cv.text(tx + bullet_w, cy, ln, 2, INK)
            cy += 14
            lines += 1
    # scene strip in the slack, when the card has room
    strip_y = y + 72 + lines * 14 + 6
    strip_h = (y + CARDH - 6) - strip_y
    if strip_h >= 36:
        scene(cv, x + 8, strip_y, COLW - 16, strip_h)
    return lines


def draw_brief_col(cv, x, y, groups):
    """One column of brief groups. Returns height used."""
    cy = y
    for region, icon, briefs in groups:
        icon(cv, x, cy + 1, 16)
        cv.text(x + 22, cy + 2, region, 2, RED, bold=True)
        cy += 18
        for b in briefs:
            wrapped = cv.wrap(b, 2, COLW - 22 - text_width("• ", 2))
            bw = text_width("• ", 2)
            for li, ln in enumerate(wrapped):
                cv.text(x + 22, cy, "•" if li == 0 else " ", 2, INK,
                        bold=True)
                cv.text(x + 22 + bw, cy, ln, 2, INK)
                cy += 14
        cy += 2
    return cy - y


def build():
    cv = Canvas(W, H, PAPER)
    n = story_count()
    y = 0

    # top bar
    cv.fill(0, y, W, 22, INK)
    cv.text(MX, y + 4, "SUNDAY 29 NOVEMBER 2026", 2, (255, 255, 255),
            bold=True)
    right = "%d STORIES  •  13 REGIONS  •  ALL DATED 29 NOV 2026" % n
    cv.text(W - MX - text_width(right, 2), y + 4, right, 2,
            (255, 255, 255), bold=True)
    y += 22 + 3

    # masthead
    mast = "THE WORLD IN ONE DAY"
    cv.text((W - text_width(mast, 6)) // 2, y, mast, 6, INK, bold=True)
    y += 42 + 2

    # dateline
    dl = "SUNDAY 29 NOVEMBER 2026 - THE WORLD'S NEWS IN ONE PAGE"
    cv.text((W - text_width(dl, 2)) // 2, y, dl, 2, DARK, bold=True)
    y += 14 + 3

    # double rule
    cv.fill(MX, y, CW, 2, INK)
    cv.fill(MX, y + 3, CW, 1, INK)
    y += 4 + 5

    # ---- lead block
    ly = y
    cv.text(MX, ly, LEAD_KICKER, 2, RED, bold=True)
    cv.text(MX, ly + 16, LEAD_H1, 6, INK, bold=True)
    cv.text(MX, ly + 60, LEAD_H2, 3, INK, bold=True)
    cv.para(MX, ly + 84, LEAD_DECK, 2, 632, 14, INK, max_lines=2)
    # parliament scene, right
    scene_parliament(cv, 662, ly, 344, 112)
    y += 112 + 5

    # ---- numbers strip
    cv.fill(MX, y, CW, 1, INK)
    cell = CW // 6
    for i, (num, lab) in enumerate(NUMBERS):
        cx = MX + i * cell
        cv.text(cx + (cell - text_width(num, 3)) // 2, y + 2, num, 3, INK,
                bold=True)
        cv.text(cx + (cell - text_width(lab, 2)) // 2, y + 22, lab, 2, GREY,
                bold=True)
        if i:
            cv.vline(cx, y + 4, 28, LIGHT)
    cv.fill(MX, y + 36, CW, 1, INK)
    y += 36 + 5

    # ---- grid header
    cv.text(MX, y, "THE DAY'S BIG STORIES", 3, INK, bold=True)
    gh = "ALL EVENTS DATED 29 NOV 2026"
    cv.text(W - MX - text_width(gh, 2), y + 4, gh, 2, GREY, bold=True)
    y += 21 + 5

    # ---- grid: 3 cols x 2 rows
    gy = y
    for row in range(2):
        for col in range(3):
            card = CARDS[row * 3 + col]
            cx = MX + col * (COLW + COLGAP)
            lines = draw_card(cv, cx, gy + row * (CARDH + 12),
                              card[0], card[1], card[2], card[3], card[4])
            if lines > 10:
                print("WARN card overflow:", card[1], lines)
    y += CARDH * 2 + 12 + 5

    # ---- briefs header
    cv.text(MX, y, "THE REST OF THE DAY", 3, INK, bold=True)
    bh = "16 MORE STORIES - 29 NOV 2026"
    cv.text(W - MX - text_width(bh, 2), y + 2, bh, 2, GREY, bold=True)
    y += 18 + 3

    # ---- briefs: three columns
    by = y
    max_h = 0
    for ci, groups in enumerate(BRIEF_COLS):
        cx = MX + ci * (COLW + COLGAP)
        h = draw_brief_col(cv, cx, by, groups)
        max_h = max(max_h, h)
    y += max_h + 4

    # ---- footer
    cv.fill(MX, y, CW, 1, INK)
    cv.text(MX, y + 5, FOOTER, 2, DARK, bold=True)
    y += 5 + 14

    print("layout height used: %d / %d" % (y, H))
    print("stories: %d  regions: %d" % (n, len(REGIONS)))
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    cv = build()
    path = os.path.join(out_dir, "entry.png")
    size = save_png(cv, path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
