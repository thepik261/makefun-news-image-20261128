#!/usr/bin/env python3
"""World News in One Image -- Saturday 28 November 2026.

Draws a 1024x1024 newspaper front page summing up the world news of
Saturday 28 November 2026 and writes it to $MAKEFUN_OUTPUT_DIR/entry.png.

Pure Python standard library only (struct, zlib, os). Deterministic:
no clock, no randomness, no network. The picture is drawn from code
with a hand-built 5x7 bitmap font and simple vector pictograms.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font ----
# 5x7 bitmap font, uppercase only (newspaper style). Each glyph is 7 rows
# of 5 characters; '#' is ink, '.' is blank.
FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#..##", "#...#", "#...#", ".###."),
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
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".....", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".....", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '%': ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '&': (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '[': (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    ']': (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    '*': (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    '<': ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    '>': (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
}

# ------------------------------------------------------------- canvas -----
PAPER = (251, 243, 220)
INK = (26, 26, 26)
RED = (176, 32, 32)
BLUE = (31, 78, 121)
TEAL = (15, 106, 96)
GOLD = (176, 124, 18)
GREEN = (46, 110, 46)
PURPLE = (96, 56, 120)
BROWN = (122, 74, 32)
GREY = (90, 90, 90)
WHITE = (255, 255, 255)
SKY = (214, 232, 240)


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill and d <= r * r:
                    self.set(xx, yy, c)
                elif not fill and abs(d - r * r) <= r * 2:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        # filled polygon by scanline
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) // (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(xs[i], xs[i + 1] + 1):
                    self.set(x, y, c)

    def text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[' '])
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == '#':
                        self.rect(cx + col * scale, y + r * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def text_center(self, y, s, scale, c, x0=0, x1=None):
        if x1 is None:
            x1 = self.w
        w = self.text_w(s, scale)
        self.text(x0 + (x1 - x0 - w) // 2, y, s, scale, c)

    def wrap(self, s, max_chars):
        words = s.upper().split(' ')
        lines = []
        cur = ''
        for wd in words:
            if cur and len(cur) + 1 + len(wd) > max_chars:
                lines.append(cur)
                cur = wd
            elif cur:
                cur = cur + ' ' + wd
            else:
                cur = wd
        if cur:
            lines.append(cur)
        return lines


def draw_panel(cv, x, y, w, h, tag, tag_bg, headline, body, stat, icon):
    cv.rect(x, y, w, h, INK)  # border
    cv.rect(x + 1, y + 1, w - 2, h - 2, WHITE)
    cv.rect(x, y, w, 30, tag_bg)
    cv.text(x + 10, y + 8, tag, 2, WHITE)
    icon(cv, x + 10, y + 40, w - 20, 150)
    hy = y + 200
    for i, ln in enumerate(cv.wrap(headline, (w - 20) // 12)):
        cv.text(x + 10, hy + i * 17, ln, 2, INK)
    by = hy + 17 * len(cv.wrap(headline, (w - 20) // 12)) + 8
    for i, ln in enumerate(cv.wrap(body, (w - 20) // 6)):
        cv.text(x + 10, by + i * 10, ln, 1, (60, 60, 60))
    # key number, anchored at the bottom of the panel
    slines = cv.wrap(stat, (w - 20) // 12)
    sy = y + h - 14 - 17 * len(slines)
    cv.hline(x + 10, sy - 8, w - 20, tag_bg, 2)
    for i, ln in enumerate(slines):
        cv.text(x + 10, sy + i * 17, ln, 2, tag_bg)

# -------------------------------------------------------------- icons -----
def icon_blast(cv, x, y, w, h):
    cv.rect(x, y, w, h, (255, 228, 196))
    cx, cy = x + w // 2, y + h // 2 + 8
    # school building
    cv.rect(x + 28, cy + 6, w - 56, 34, (120, 90, 60))
    cv.poly([(x + 20, cy + 6), (x + w // 2, cy - 18), (x + w - 20, cy + 6)],
            (150, 60, 50))
    for i in range(4):
        cv.rect(x + 40 + i * 40, cy + 16, 18, 16, (255, 240, 200))
    # explosion starburst above the roof
    for ang in range(0, 360, 30):
        r1, r2 = 12, 34
        a = math.radians(ang)
        cv.line(cx, cy - 22, int(cx + r2 * math.cos(a)),
                int(cy - 22 + r2 * math.sin(a)), (200, 40, 20))
    cv.circle(cx, cy - 22, 12, (240, 160, 40))
    cv.circle(cx, cy - 22, 6, (255, 220, 90))


def icon_drones(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    # three drones in a night sky
    for (dx, dy, s) in [(40, 34, 1), (120, 62, 1), (185, 30, 1)]:
        cx, cy = x + dx, y + dy
        cv.rect(cx - 14, cy - 5, 28, 10, INK)
        cv.rect(cx - 4, cy - 12, 8, 24, INK)
        cv.hline(cx - 22, cy - 14, 16, INK, 2)
        cv.hline(cx + 6, cy - 14, 16, INK, 2)
        cv.hline(cx - 22, cy + 12, 16, INK, 2)
        cv.hline(cx + 6, cy + 12, 16, INK, 2)
    # ground line and searchlight
    cv.hline(x + 8, y + h - 14, w - 16, (60, 60, 60), 3)
    cv.poly([(x + 20, y + h - 14), (x + 60, y + h - 14),
             (x + 130, y + 10), (x + 90, y + 10)], (255, 240, 160))


def icon_ballot(cv, x, y, w, h):
    cv.rect(x, y, w, h, (226, 238, 226))
    cx, cy = x + w // 2, y + h // 2
    # ballot box
    cv.rect(cx - 55, cy - 6, 110, 52, BLUE)
    cv.rect(cx - 62, cy - 18, 124, 14, (20, 55, 90))
    cv.rect(cx - 8, cy - 15, 16, 8, INK)
    # ballot paper going in, with a big check
    cv.poly([(cx - 30, cy - 52), (cx + 30, cy - 58), (cx + 34, cy - 8),
             (cx - 26, cy - 2)], WHITE)
    cv.line(cx - 18, cy - 34, cx - 6, cy - 20, RED)
    cv.line(cx - 6, cy - 20, cx + 22, cy - 52, RED)


def icon_parliament(cv, x, y, w, h):
    cv.rect(x, y, w, h, (232, 222, 200))
    cx, cy = x + w // 2, y + h // 2
    cv.poly([(cx - 88, cy - 8), (cx, cy - 52), (cx + 88, cy - 8)], TEAL)
    cv.circle(cx, cy - 30, 10, GOLD)
    for i in range(5):
        cv.rect(cx - 80 + i * 36, cy - 6, 12, 56, (90, 70, 50))
    cv.rect(cx - 92, cy + 50, 184, 8, (90, 70, 50))
    cv.rect(cx - 92, cy + 58, 184, 6, TEAL)


def icon_medical(cv, x, y, w, h):
    cv.rect(x, y, w, h, (240, 226, 226))
    cx, cy = x + w // 2, y + h // 2
    cv.circle(cx, cy, 46, WHITE)
    cv.circle(cx, cy, 46, RED, fill=False)
    cv.rect(cx - 10, cy - 30, 20, 60, RED)
    cv.rect(cx - 30, cy - 10, 60, 20, RED)
    cv.text(x + 12, y + h - 18, "MSF", 2, RED)


def icon_missile(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cx, cy = x + w // 2, y + h // 2 - 10
    # missile streaking up-right
    cv.poly([(cx - 6, cy + 30), (cx + 6, cy + 30), (cx + 14, cy - 6),
             (cx, cy - 34), (cx - 14, cy - 6)], (120, 30, 30))
    cv.poly([(cx - 14, cy + 18), (cx - 30, cy + 34), (cx - 12, cy + 26)],
            (120, 30, 30))
    cv.poly([(cx + 14, cy + 18), (cx + 30, cy + 34), (cx + 12, cy + 26)],
            (120, 30, 30))
    for i in range(3):
        cv.circle(cx - 4 - i * 4, cy + 38 + i * 6, 4 - i, (255, 180, 60))
    # sea below
    for i in range(4):
        yy = y + h - 26 + i * 6
        cv.hline(x + 10 + (i % 2) * 14, yy, w - 40, BLUE, 2)


def icon_gavel(cv, x, y, w, h):
    cv.rect(x, y, w, h, (238, 230, 214))
    cx, cy = x + w // 2, y + h // 2
    # gavel head and handle
    cv.line(cx - 40, cy - 30, cx + 30, cy + 40, (90, 60, 30))
    cv.rect(cx - 58, cy - 44, 44, 20, BROWN)
    cv.rect(cx - 52, cy - 50, 32, 6, BROWN)
    cv.rect(cx - 52, cy - 18, 32, 6, BROWN)
    # sounding block
    cv.rect(cx - 30, cy + 34, 90, 12, (140, 100, 60))
    cv.rect(cx - 36, cy + 46, 102, 6, (90, 60, 30))
    # bars behind
    cv.vline(cx + 78, cy - 44, 80, GREY, 4)
    cv.vline(cx + 90, cy - 44, 80, GREY, 4)


def icon_markets(cv, x, y, w, h):
    cv.rect(x, y, w, h, (224, 238, 224))
    # grid
    for i in range(1, 5):
        cv.hline(x + 8, y + i * (h // 5), w - 16, (200, 210, 200), 1)
    pts = [(x + 14, y + h - 24), (x + 52, y + h - 44), (x + 90, y + h - 36),
           (x + 128, y + h - 62), (x + 166, y + h - 52), (x + 204, y + 18)]
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], GREEN)
        cv.line(pts[i][0], pts[i][1] + 1, pts[i + 1][0], pts[i + 1][1] + 1,
                GREEN)
    for (px, py) in pts:
        cv.circle(px, py, 4, GREEN)
    # arrowhead
    ex, ey = pts[-1]
    cv.poly([(ex, ey), (ex - 16, ey + 2), (ex - 2, ey + 16)], GREEN)
    cv.text(x + 12, y + 8, "+1.6%", 3, GREEN)


# -------------------------------------------------------------- picture ----
PANELS = [
    ("AFGHANISTAN", RED, "SCHOOL BLAST KILLS 7 PUPILS",
     "Explosion at a depot beside a school in Kunar kills seven students and injures about 100.",
     "7 DEAD - ABOUT 100 HURT",
     icon_blast),
    ("UKRAINE WAR", BLUE, "RECORD DRONE NIGHT",
     "Russia says it downed 1,246 Ukrainian drones overnight; Kyiv offers a Black Sea ceasefire.",
     "1,246 DRONES CLAIMED DOWN",
     icon_drones),
    ("TAIWAN", TEAL, "TAIWAN VOTES UNDER PRESSURE",
     "Local elections held as China sends 33 warplanes around the island; KMT holds Taipei.",
     "33 WARPLANES SENT BY CHINA",
     icon_ballot),
    ("AUSTRALIA", PURPLE, "VICTORIA TURNS AFTER 12 YEARS",
     "Labor loses the Victoria state election; Jess Wilson to become its first elected woman premier.",
     "12 YEARS OF LABOR END",
     icon_parliament),
    ("GAZA", RED, "TWO MSF STAFF KILLED",
     "An Israeli strike kills two Doctors Without Borders staff outside a clinic in Gaza City.",
     "17 MSF STAFF DEAD IN GAZA",
     icon_medical),
    ("THE GULF", BROWN, "MISSILE OVER RIYADH",
     "Saudi defences stop a Houthi cruise missile; US forces disable a ship in the Gulf of Oman.",
     "3RD WEAPON IN 72 HOURS",
     icon_missile),
    ("KENYA", GOLD, "CULT LEADER CONVICTED",
     "Paul Mackenzie found guilty of the manslaughter of 123 followers told to fast to death.",
     "123 FOLLOWERS DEAD",
     icon_gavel),
    ("MARKETS", GREEN, "STOCKS REBOUND",
     "S and P 500 up 1.6 percent as AI fears ease; oil holds near 91 dollars a barrel.",
     "S AND P 500 UP 1.6 PCT",
     icon_markets),
]


def draw():
    cv = Canvas(W, H, PAPER)
    # frame
    cv.rect(0, 0, W, 6, INK)
    cv.rect(0, H - 6, W, 6, INK)
    cv.rect(0, 0, 6, H, INK)
    cv.rect(W - 6, 0, 6, H, INK)
    # masthead
    cv.text_center(26, "THE WORLD IN ONE PAGE", 5, INK)
    cv.hline(24, 96, W - 48, INK, 3)
    cv.hline(24, 102, W - 48, INK, 1)
    cv.rect(24, 112, W - 48, 44, INK)
    cv.text_center(124, "SATURDAY, 28 NOVEMBER 2026", 3, WHITE)
    cv.text_center(164, "EIGHT STORIES THAT DEFINED THE DAY - FROM KUNAR TO TAIPEI",
                   1, (80, 80, 80))
    # panels: 4 columns x 2 rows
    gx, gy = 24, 190
    pw, ph = 236, 386
    gap = 8
    for i, (tag, bg, head, body, stat, icon) in enumerate(PANELS):
        px = gx + (i % 4) * (pw + gap)
        py = gy + (i // 4) * (ph + gap)
        draw_panel(cv, px, py, pw, ph, tag, bg, head, body, stat, icon)
    # footer
    fy = gy + 2 * ph + gap + 6
    cv.hline(24, fy, W - 48, INK, 2)
    cv.text_center(fy + 10,
                   "SOURCES: AP, REUTERS, BBC, AFP - EVENTS OF 28 NOVEMBER 2026",
                   1, (80, 80, 80))
    return cv


# -------------------------------------------------------------- png out -----
def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)
    return len(png)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    cv = draw()
    path = os.path.join(outdir, "entry.png")
    size = write_png(cv, path)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, cv.w, cv.h))


if __name__ == "__main__":
    main()
