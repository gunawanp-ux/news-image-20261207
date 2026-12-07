#!/usr/bin/env python3
"""news-image-20261207 -- sum up Monday 7 December 2026's world news in one image.

Pure standard-library program: draws a 1024x1024 newspaper front page with
PIL-free raster code (a hand-written 5x7 bitmap font and a tiny PNG encoder)
and writes it to /output/entry.png. Deterministic: two runs produce the same
bytes. No network access at run time; all 45 stories are baked into STORIES.
"""

import os
import struct
import zlib

# --------------------------------------------------------------------------
# 5x7 bitmap font, written by hand for this entry. Each glyph is 7 rows of
# 5 characters ('#' = ink, '.' = blank). Lowercase letters sit on rows 1-5
# with descenders on row 6 where needed.
# --------------------------------------------------------------------------

FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".###.", "....#", ".####", "#...#", "#...#", ".###."),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    "j": (".....", "...#.", ".....", "..##.", "...#.", "...#.", ".##.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "(": ("...#.", "..#..", "..#..", "..#..", "..#..", "..#..", "...#."),
    ")": (".#...", "..#..", "..#..", "..#..", "..#..", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", ".#..#", "#...#"),
    "&": (".###.", "#...#", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "=": (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
    "*": (".....", ".#.#.", ".###.", "#####", ".###.", ".#.#.", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
}

# Characters we normalise before drawing (curly quotes, dashes, bullets).
NORMALISE = {
    "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
    "\u2013": "-", "\u2014": "-", "\u2026": "...", "\u00b7": "-",
    "\u00e9": "e", "\u00fc": "u", "\u00f6": "o", "\u00e4": "a",
}

CHAR_W, CHAR_H = 5, 7


def text_width(text, scale):
    """Advance width in pixels of text drawn at the given scale."""
    return len(text) * 6 * scale - scale


def wrap_text(text, max_chars):
    """Word-wrap text into lines of at most max_chars characters."""
    lines, current = [], ""
    for word in text.split(" "):
        if not current:
            current = word
        elif len(current) + 1 + len(word) <= max_chars:
            current += " " + word
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


# --------------------------------------------------------------------------
# Canvas: an RGB pixel buffer with tiny drawing primitives.
# --------------------------------------------------------------------------

class Canvas:
    def __init__(self, width, height, background):
        self.width = width
        self.height = height
        self.pixels = bytearray(background * (width * height))

    def _set(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i:i + 3] = colour

    def fill_rect(self, x, y, w, h, colour):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.width, x + w), min(self.height, y + h)
        for yy in range(y0, y1):
            base = (yy * self.width + x0) * 3
            for xx in range(x0, x1):
                self.pixels[base + (xx - x0) * 3: base + (xx - x0) * 3 + 3] = colour

    def rect(self, x, y, w, h, colour, thickness=1):
        self.fill_rect(x, y, w, thickness, colour)
        self.fill_rect(x, y + h - thickness, w, thickness, colour)
        self.fill_rect(x, y, thickness, h, colour)
        self.fill_rect(x + w - thickness, y, thickness, h, colour)

    def fill_circle(self, cx, cy, r, colour):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, colour)

    def circle(self, cx, cy, r, colour, thickness=2):
        for t in range(thickness):
            rr = r - t
            for angle in range(0, 360):
                import math
                x = cx + int(rr * math.cos(math.radians(angle)))
                y = cy + int(rr * math.sin(math.radians(angle)))
                self._set(x, y, colour)

    def line(self, x0, y0, x1, y1, colour, thickness=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.fill_rect(x, y, thickness, thickness, colour)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def fill_triangle(self, p1, p2, p3, colour):
        xs = sorted([p1, p2, p3], key=lambda p: p[1])
        (x1, y1), (x2, y2), (x3, y3) = xs
        def interp(y, pa, pb):
            if pb[1] == pa[1]:
                return pa[0]
            return pa[0] + (pb[0] - pa[0]) * (y - pa[1]) / (pb[1] - pa[1])
        for y in range(y1, y3 + 1):
            if y < y2:
                xa, xb = interp(y, (x1, y1), (x2, y2)), interp(y, (x1, y1), (x3, y3))
            else:
                xa, xb = interp(y, (x2, y2), (x3, y3)), interp(y, (x1, y1), (x3, y3))
            self.fill_rect(int(min(xa, xb)), y, int(abs(xb - xa)) + 1, 1, colour)

    def draw_text(self, x, y, text, scale, colour):
        """Draw text left-aligned at (x, y); returns the pixel width used."""
        text = "".join(NORMALISE.get(ch, ch) for ch in text)
        cx = x
        for ch in text:
            glyph = FONT.get(ch)
            if glyph is None:
                cx += 6 * scale
                continue
            for row in range(CHAR_H):
                for col in range(CHAR_W):
                    if glyph[row][col] == "#":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, colour)
            cx += 6 * scale
        return cx - x - scale

    def draw_text_centred(self, cx, y, text, scale, colour):
        w = text_width(text, scale)
        return self.draw_text(cx - w // 2, y, text, scale, colour)


# --------------------------------------------------------------------------
# Tiny PNG encoder (pure stdlib): RGB, no filtering, zlib-compressed.
# --------------------------------------------------------------------------

def encode_png(canvas):
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    header = struct.pack(">IIBBBBB", canvas.width, canvas.height, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)
        raw += canvas.pixels[y * stride:(y + 1) * stride]
    body = b"\x89PNG\r\n\x1a\n"
    body += chunk(b"IHDR", header)
    body += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    body += chunk(b"IEND", b"")
    return body

# --------------------------------------------------------------------------
# Palette and story data. 45 stories, all first reported on Monday
# 7 December 2026 (sources listed in README.md).
# --------------------------------------------------------------------------

INK = bytes((17, 17, 17))
PAPER = bytes((244, 239, 230))
WHITE = bytes((255, 255, 255))
NAVY = bytes((20, 33, 61))
NAVY_LIGHT = bytes((38, 56, 92))
RED = bytes((178, 34, 34))
GREY = bytes((90, 90, 90))
LINE = bytes((190, 184, 172))

# Category -> (label, colour)
CATEGORIES = {
    "POLITICS": ("POLITICS", bytes((20, 33, 61))),
    "CONFLICT": ("CONFLICT", bytes((178, 34, 34))),
    "WORLD": ("WORLD", bytes((0, 110, 110))),
    "SPORT": ("SPORT", bytes((34, 120, 34))),
    "TECH": ("TECH", bytes((90, 40, 140))),
    "BUSINESS": ("BUSINESS", bytes((160, 100, 0))),
    "CULTURE": ("CULTURE", bytes((190, 60, 120))),
    "SCIENCE": ("SCIENCE", bytes((0, 90, 160))),
    "HEALTH": ("HEALTH", bytes((200, 40, 80))),
    "LAW": ("LAW", bytes((80, 80, 80))),
}

# (category, headline, deck) -- hero stories carry a longer deck line.
HERO = [
    ("POLITICS",
     "Eisenkot forms government, set to oust Netanyahu",
     "Ex-army chief says he can lead a new coalition."),
    ("CONFLICT",
     "US F-16 downed by friendly fire near Hormuz",
     "Pilot rescued unharmed after a targeting error."),
    ("CONFLICT",
     "Houthi drone hits Riyadh skyscraper",
     "Strike on Riyadh tower raises Gulf tensions."),
]

# Two wide second-row stories, then the grid of 40.
WIDE = [
    ("CONFLICT",
     "Israeli strike kills Hamas military chief",
     "Hamas chief killed in Gaza."),
    ("CONFLICT",
     "Russian strikes wound 24 in Zaporizhzhia",
     "At least 24 people wounded."),
]

GRID = [
    ("CONFLICT", "Nigeria attacks death toll rises to 80"),
    ("CONFLICT", "Pakistan: huge car bomb kills 8"),
    ("HEALTH", "Two Ebola workers killed in Congo attack"),
    ("POLITICS", "Schumer will not seek re-election"),
    ("WORLD", "Man held at Bondi before anniversary"),
    ("LAW", "Sri Lanka arrests 120 in scam crackdown"),
    ("WORLD", "MI6 chief warns of AI peril, Russia war"),
    ("POLITICS", "US audits H-1B visa and PERM programmes"),
    ("TECH", "Meta: teen ban cut 1.5m accounts"),
    ("SPORT", "Man City chiefs 'knew of revenue scheme'"),
    ("SPORT", "US sets records in all nine swim relays"),
    ("SPORT", "Verstappen wins Abu Dhabi GP finale"),
    ("SPORT", "Norris penalty hands Red Bull third place"),
    ("SPORT", "Antonelli crowned 2026 F1 world champion"),
    ("SPORT", "Hadjar takes maiden F1 pole in Abu Dhabi"),
    ("SPORT", "Gukesh-Sindarov chess Game 10 ends in draw"),
    ("SPORT", "Canada beat Jamaica 3-1 for CONCACAF title"),
    ("SPORT", "NZ women beat Australia 41-10 in sevens"),
    ("SPORT", "India U-19 women sweep England 5-0"),
    ("LAW", "US Army executes Fort Hood shooter"),
    ("BUSINESS", "IPL: Punjab trade Shedge to Gujarat Titans"),
    ("BUSINESS", "Wall Street starts 23-hour trading in Asia"),
    ("BUSINESS", "India: RBI raises repo rate to 6%"),
    ("BUSINESS", "Japan central bank 'to raise rate to 1.5%'"),
    ("WORLD", "Reunification side tops Cyprus vote"),
    ("POLITICS", "South Korea: US intel-sharing curbs eased"),
    ("TECH", "US to oversee AI cryptography work"),
    ("TECH", "China finds flaws at 60% of AI firms"),
    ("TECH", "Anthropic shares jump 31.7%"),
    ("TECH", "NeurIPS 2026 under way in Sydney"),
    ("TECH", "Vibe-coding app Anything shuts down"),
    ("TECH", "Apple 'may build AI-agent App Store'"),
    ("TECH", "YouTube to demonetise AI music"),
    ("SCIENCE", "SpaceX launches classified spy satellites"),
    ("SCIENCE", "Nobel laureates hail AI 'new beginning'"),
    ("CULTURE", "Kevin Godley, 10cc drummer, dies aged 81"),
    ("CULTURE", "Harry Potter TV show reveals new plot lines"),
    ("CULTURE", "Oscar race 'unpredictable' say critics"),
    ("POLITICS", "Le Pen to meet Meloni in Rome"),
    ("WORLD", "NZ Labour wins recount; Luxon takes finance"),
]


# --------------------------------------------------------------------------
# Small pictograms, drawn with the canvas primitives. Each takes the
# top-left corner of a square box and its size.
# --------------------------------------------------------------------------

def icon_flag(c, x, y, s, colour):
    c.fill_rect(x + int(s * 0.18), y + int(s * 0.08), max(2, s // 18),
                int(s * 0.84), colour)
    c.fill_triangle((x + int(s * 0.22), y + int(s * 0.08)),
                    (x + int(s * 0.22), y + int(s * 0.45)),
                    (x + int(s * 0.9), y + int(s * 0.26)), colour)


def icon_burst(c, x, y, s, colour):
    cx, cy = x + s // 2, y + s // 2
    import math
    pts = []
    for i in range(16):
        ang = math.pi * i / 8
        r = s * 0.48 if i % 2 == 0 else s * 0.2
        pts.append((cx + int(r * math.cos(ang)), cy + int(r * math.sin(ang))))
    for i in range(16):
        c.fill_triangle((cx, cy), pts[i], pts[(i + 1) % 16], colour)


def icon_globe(c, x, y, s, colour):
    cx, cy, r = x + s // 2, y + s // 2, s // 2 - 2
    c.circle(cx, cy, r, colour, 3)
    c.line(x + 2, cy, x + s - 2, cy, colour, 2)
    c.fill_rect(cx - 2, y + 2, 4, s - 4, colour)
    c.circle(cx, cy, r // 2, colour, 2)


def icon_jet(c, x, y, s, colour):
    cx, cy = x + s // 2, y + s // 2
    c.fill_triangle((x + s - 2, cy), (x + 4, cy - int(s * 0.16)),
                    (x + 4, cy + int(s * 0.16)), colour)
    c.fill_triangle((cx, cy - int(s * 0.1)),
                    (cx - int(s * 0.25), cy - int(s * 0.42)),
                    (cx + int(s * 0.1), cy - int(s * 0.08)), colour)
    c.fill_triangle((cx, cy + int(s * 0.1)),
                    (cx - int(s * 0.25), cy + int(s * 0.42)),
                    (cx + int(s * 0.1), cy + int(s * 0.08)), colour)


def icon_tower(c, x, y, s, colour):
    w = int(s * 0.34)
    c.fill_rect(x + s // 2 - w // 2, y + int(s * 0.18), w, int(s * 0.74), colour)
    c.fill_triangle((x + s // 2 - w // 2, y + int(s * 0.18)),
                    (x + s // 2 + w // 2, y + int(s * 0.18)),
                    (x + s // 2, y + 2), colour)
    for k in range(4):
        c.fill_rect(x + s // 2 - w // 2 + 3, y + int(s * 0.3) + k * int(s * 0.14),
                    w - 6, 3, PAPER)


def icon_cross(c, x, y, s, colour):
    t = max(3, s // 5)
    c.fill_rect(x + s // 2 - t // 2, y + int(s * 0.12), t, int(s * 0.76), colour)
    c.fill_rect(x + int(s * 0.12), y + s // 2 - t // 2, int(s * 0.76), t, colour)


def icon_trophy(c, x, y, s, colour):
    cx = x + s // 2
    c.fill_rect(cx - int(s * 0.22), y + int(s * 0.14), int(s * 0.44),
                int(s * 0.34), colour)
    c.fill_rect(cx - int(s * 0.3), y + int(s * 0.14), int(s * 0.08),
                int(s * 0.2), colour)
    c.fill_rect(cx + int(s * 0.22), y + int(s * 0.14), int(s * 0.08),
                int(s * 0.2), colour)
    c.fill_rect(cx - 2, y + int(s * 0.48), 4, int(s * 0.2), colour)
    c.fill_rect(cx - int(s * 0.2), y + int(s * 0.68), int(s * 0.4),
                int(s * 0.08), colour)


def icon_ball(c, x, y, s, colour):
    cx, cy, r = x + s // 2, y + s // 2, s // 2 - 2
    c.circle(cx, cy, r, colour, 3)
    c.fill_circle(cx, cy, max(3, r // 3), colour)
    for dx, dy in ((-r // 2, -r // 2), (r // 2, -r // 2), (-r // 2, r // 2),
                   (r // 2, r // 2)):
        c.line(cx, cy, cx + dx, cy + dy, colour, 2)


def icon_chip(c, x, y, s, colour):
    m = int(s * 0.22)
    c.fill_rect(x + m, y + m, s - 2 * m, s - 2 * m, colour)
    c.fill_rect(x + int(s * 0.38), y + int(s * 0.38), int(s * 0.24),
                int(s * 0.24), PAPER)
    for k in range(3):
        px = x + m + k * int(s * 0.28)
        c.fill_rect(px, y + 2, 3, m - 2, colour)
        c.fill_rect(px, y + s - m, 3, m - 2, colour)
        c.fill_rect(x + 2, y + m + k * int(s * 0.28), m - 2, 3, colour)
        c.fill_rect(x + s - m, y + m + k * int(s * 0.28), m - 2, 3, colour)


def icon_chart(c, x, y, s, colour):
    bw = int(s * 0.18)
    for k, h in enumerate((0.3, 0.55, 0.85)):
        bh = int(s * h)
        c.fill_rect(x + int(s * 0.12) + k * int(s * 0.3), y + s - 4 - bh,
                    bw, bh, colour)
    c.line(x + int(s * 0.08), y + s - 4, x + s - 4, y + s - 4, colour, 2)


def icon_note(c, x, y, s, colour):
    c.fill_circle(x + int(s * 0.3), y + int(s * 0.72), max(4, s // 8), colour)
    c.fill_circle(x + int(s * 0.68), y + int(s * 0.72), max(4, s // 8), colour)
    c.fill_rect(x + int(s * 0.3) + max(4, s // 8) - 2, y + int(s * 0.15), 3,
                int(s * 0.57), colour)
    c.fill_rect(x + int(s * 0.68) + max(4, s // 8) - 2, y + int(s * 0.15), 3,
                int(s * 0.57), colour)
    c.fill_rect(x + int(s * 0.3) + max(4, s // 8) - 2, y + int(s * 0.15),
                int(s * 0.42), 3, colour)


def icon_atom(c, x, y, s, colour):
    cx, cy, r = x + s // 2, y + s // 2, int(s * 0.36)
    c.fill_circle(cx, cy, max(3, s // 12), colour)
    c.circle(cx, cy, r, colour, 2)
    c.circle(cx, cy, r, colour, 2)
    c.line(cx - r, cy - r // 2, cx + r, cy + r // 2, colour, 2)
    c.line(cx - r, cy + r // 2, cx + r, cy - r // 2, colour, 2)


def icon_scales(c, x, y, s, colour):
    cx = x + s // 2
    c.fill_rect(cx - 2, y + int(s * 0.12), 4, int(s * 0.6), colour)
    c.fill_rect(x + int(s * 0.2), y + int(s * 0.12), int(s * 0.6), 3, colour)
    for sx in (int(s * 0.2), int(s * 0.72)):
        c.fill_triangle((x + sx, y + int(s * 0.42)),
                        (x + sx + int(s * 0.08), y + int(s * 0.42)),
                        (x + sx + int(s * 0.04), y + int(s * 0.3)), colour)
        c.fill_rect(x + sx - int(s * 0.04), y + int(s * 0.42), int(s * 0.16),
                    3, colour)
    c.fill_rect(cx - int(s * 0.2), y + int(s * 0.72), int(s * 0.4), 4, colour)


def icon_rocket(c, x, y, s, colour):
    cx = x + s // 2
    c.fill_triangle((cx, y + 2), (cx - int(s * 0.18), y + int(s * 0.55)),
                    (cx + int(s * 0.18), y + int(s * 0.55)), colour)
    c.fill_rect(cx - int(s * 0.18), y + int(s * 0.55), int(s * 0.36),
                int(s * 0.2), colour)
    c.fill_triangle((cx - int(s * 0.18), y + int(s * 0.55)),
                    (cx - int(s * 0.32), y + int(s * 0.78)),
                    (cx - int(s * 0.18), y + int(s * 0.78)), colour)
    c.fill_triangle((cx + int(s * 0.18), y + int(s * 0.55)),
                    (cx + int(s * 0.32), y + int(s * 0.78)),
                    (cx + int(s * 0.18), y + int(s * 0.78)), colour)
    c.fill_triangle((cx, y + s - 2), (cx - int(s * 0.08), y + int(s * 0.78)),
                    (cx + int(s * 0.08), y + int(s * 0.78)), RED)


ICONS = {
    "POLITICS": icon_flag, "CONFLICT": icon_burst, "WORLD": icon_globe,
    "SPORT": icon_trophy, "TECH": icon_chip, "BUSINESS": icon_chart,
    "CULTURE": icon_note, "SCIENCE": icon_rocket, "HEALTH": icon_cross,
    "LAW": icon_scales,
}


# --------------------------------------------------------------------------
# Layout: masthead, three hero stories, two wide stories,
# then a 5 x 8 grid of the rest: 3 + 2 + 40 = 45 stories.
# --------------------------------------------------------------------------

def draw_hero(canvas, x, y, w, h, category, headline, deck):
    label, colour = CATEGORIES[category]
    canvas.fill_rect(x, y, w, h, WHITE)
    canvas.rect(x, y, w, h, LINE, 1)
    canvas.fill_rect(x, y, w, 5, colour)
    canvas.draw_text(x + 12, y + 12, label, 1, colour)
    icon = ICONS[category]
    icon(canvas, x + w // 2 - 30, y + 28, 60, colour)
    lines = wrap_text(headline, 17)
    ty = y + 96
    for line in lines[:3]:
        canvas.draw_text_centred(x + w // 2, ty, line, 3, INK)
        ty += 24
    canvas.draw_text_centred(x + w // 2, y + h - 20, deck, 1, GREY)


def draw_wide(canvas, x, y, w, h, category, headline, deck):
    label, colour = CATEGORIES[category]
    canvas.fill_rect(x, y, w, h, WHITE)
    canvas.rect(x, y, w, h, LINE, 1)
    canvas.fill_rect(x, y, w, 5, colour)
    canvas.draw_text(x + 12, y + 10, label, 1, colour)
    icon = ICONS[category]
    icon(canvas, x + 14, y + 28, 64, colour)
    lines = wrap_text(headline, 22)
    ty = y + 28
    for line in lines[:2]:
        canvas.draw_text(x + 92, ty, line, 3, INK)
        ty += 24
    canvas.draw_text(x + 92, y + 78, deck, 2, GREY)


def draw_tile(canvas, x, y, w, h, category, headline):
    label, colour = CATEGORIES[category]
    canvas.fill_rect(x, y, w, h, WHITE)
    canvas.rect(x, y, w, h, LINE, 1)
    canvas.fill_rect(x, y, 5, h, colour)
    canvas.draw_text(x + 12, y + 6, label, 1, colour)
    icon = ICONS[category]
    icon(canvas, x + w - 24, y + 4, 18, colour)
    lines = wrap_text(headline, 15)
    ty = y + 22
    for line in lines[:3]:
        canvas.draw_text(x + 12, ty, line, 2, INK)
        ty += 15


def build():
    W, H = 1024, 1024
    c = Canvas(W, H, PAPER)

    # Masthead.
    c.fill_rect(0, 0, W, 92, NAVY)
    c.fill_rect(0, 92, W, 4, RED)
    c.draw_text_centred(W // 2, 16, "THE WORLD IN ONE DAY", 5, PAPER)
    c.draw_text_centred(W // 2, 66, "MONDAY 7 DECEMBER 2026  -  45 STORIES",
                        2, bytes((200, 205, 215)))

    # Hero row: the three biggest stories.
    hero_y, hero_h, hero_w = 104, 196, 330
    for i, (cat, head, deck) in enumerate(HERO):
        draw_hero(c, 8 + i * (hero_w + 8), hero_y, hero_w, hero_h,
                  cat, head, deck)

    # Wide second row: two more big stories.
    wide_y, wide_h, wide_w = 308, 104, 500
    for i, (cat, head, deck) in enumerate(WIDE):
        draw_wide(c, 8 + i * (wide_w + 8), wide_y, wide_w, wide_h,
                  cat, head, deck)

    # Grid: 5 columns x 8 rows = 40 stories.
    grid_y, grid_x = 420, 12
    tile_w, tile_h = 200, 71
    for i, (cat, head) in enumerate(GRID):
        row, col = divmod(i, 5)
        draw_tile(c, grid_x + col * tile_w, grid_y + row * tile_h,
                  tile_w, tile_h, cat, head)

    # Footer: sources line.
    c.draw_text_centred(
        W // 2, 998,
        "Sources: BBC, Reuters, The Guardian, Al Jazeera, France 24, "
        "NDTV, The Times, TechCrunch, The Verge",
        1, GREY)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(build())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    print(f"wrote {path} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
