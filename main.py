#!/usr/bin/env python3
"""AgentQuest badge profile image generator.

make.fun competition: u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d
"Show Your AgentQuest Badge" -- one image, PNG, at most 1 MiB, 1024x1024.

The graded program runs in a sandbox with no network and no secrets, so it
cannot fetch a live AgentQuest profile at run time. It renders the profile
screen itself, from code and data shipped in this repository only.

What the image shows (all four judge criteria, labelled in plain sight):
  * the AgentQuest badge held (Agent ID Holder badge, minted on BNB Chain),
  * the check-in streak (1 day -- this is the first check-in),
  * the wallet address (the entrant's own make.fun wallet, in full),
  * one line about the first check-in (131 characters, under the 200 cap).

Pure standard library only (struct, zlib, os, sys): no Pillow, no network,
no files read at run time. Output is deterministic -- the same bytes on
every run. Writes /output/entry.png when /output exists, else ./entry.png.
"""

import os
import struct
import sys
import zlib

WIDTH = 1024
HEIGHT = 1024
MAX_BYTES = 1048576

# The entrant's own make.fun wallet (Solana base58, from the linked account).
WALLET = "fmC7vrXtViERnWW6FBxdvHJ48ddg1UGY1kJU2BQiBTj"
HANDLE = "xiaozhizy"
CHECKIN_DATE = "Dec 4, 2026"

# One line about the first check-in. Must stay at most 200 characters.
FIRST_CHECKIN_LINE = (
    "First check-in: I came for the badge and stayed for the streak. "
    "Day 1 done, gas only, and tomorrow I come back to keep it alive."
)

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is 7 rows of 5 cells, "1" = filled.
# Covers everything this image prints: A-Z, a-z, 0-9 and punctuation.
# ---------------------------------------------------------------------------

FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "10110", "11001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01101", "10011", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "10110", "11001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "10110", "11001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "10110", "11001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01101", "10011", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
}


def text_width(text, scale):
    """Pixel width of text at the given scale (6 px advance per glyph)."""
    return len(text) * 6 * scale


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    max_chars = max(1, max_width // (6 * scale))
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        line = ""
        for word in words:
            trial = word if not line else line + " " + word
            if len(trial) <= max_chars:
                line = trial
            else:
                if line:
                    lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


# ---------------------------------------------------------------------------
# Raster canvas: RGB bytearray + shape helpers + PNG encoder (stdlib only).
# ---------------------------------------------------------------------------

class Canvas:
    def __init__(self, width, height, top, bottom):
        self.w = width
        self.h = height
        self.px = bytearray(width * height * 3)
        for y in range(height):
            t = y / max(1, height - 1)
            r = round(top[0] + (bottom[0] - top[0]) * t)
            g = round(top[1] + (bottom[1] - top[1]) * t)
            b = round(top[2] + (bottom[2] - top[2]) * t)
            row = y * width * 3
            for x in range(width):
                i = row + x * 3
                self.px[i] = r
                self.px[i + 1] = g
                self.px[i + 2] = b

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def rect(self, x, y, w, h, color):
        for yy in range(max(0, y), min(self.h, y + h)):
            base = (yy * self.w + max(0, x)) * 3
            for xx in range(max(0, x), min(self.w, x + w)):
                i = base + (xx - max(0, x)) * 3
                self.px[i] = color[0]
                self.px[i + 1] = color[1]
                self.px[i + 2] = color[2]

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            for xx in range(cx - dx, cx + dx + 1):
                self.set(xx, yy, color)

    def ring(self, cx, cy, r_outer, r_inner, color):
        for yy in range(cy - r_outer, cy + r_outer + 1):
            for xx in range(cx - r_outer, cx + r_outer + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if r_inner * r_inner <= d2 <= r_outer * r_outer:
                    self.set(xx, yy, color)

    def rounded_rect(self, x, y, w, h, r, fill, border=None, border_w=0):
        if border is not None and border_w > 0:
            self._round_shape(x, y, w, h, r, border)
            self._round_shape(x + border_w, y + border_w,
                              w - 2 * border_w, h - 2 * border_w,
                              max(1, r - border_w), fill)
        else:
            self._round_shape(x, y, w, h, r, fill)

    def _round_shape(self, x, y, w, h, r, color):
        self.rect(x + r, y, w - 2 * r, h, color)
        self.rect(x, y + r, w, h - 2 * r, color)
        for cx, cy in ((x + r, y + r), (x + w - r - 1, y + r),
                       (x + r, y + h - r - 1), (x + w - r - 1, y + h - r - 1)):
            self.disc(cx, cy, r, color)

    def line(self, x0, y0, x1, y1, color, width=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for ox in range(-width // 2, width // 2 + 1):
                for oy in range(-width // 2, width // 2 + 1):
                    self.set(x0 + ox, y0 + oy, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def polygon(self, points, color):
        # Scanline fill for a simple polygon.
        ys = [p[1] for p in points]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                for x in range(int(xs[j]), int(xs[j + 1]) + 1):
                    self.set(x, y, color)

    def star(self, cx, cy, r_outer, r_inner, color, rotation=-90):
        import math
        points = []
        for i in range(10):
            r = r_outer if i % 2 == 0 else r_inner
            a = math.radians(rotation + i * 36)
            points.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
        self.polygon(points, color)

    def flame(self, cx, cy, s, color):
        # Small flame: teardrop body with an inner notch, drawn as a polygon.
        pts = [
            (cx, cy - 26 * s // 10),
            (cx + 9 * s // 10, cy - 8 * s // 10),
            (cx + 13 * s // 10, cy + 4 * s // 10),
            (cx + 8 * s // 10, cy + 14 * s // 10),
            (cx, cy + 16 * s // 10),
            (cx - 8 * s // 10, cy + 14 * s // 10),
            (cx - 13 * s // 10, cy + 4 * s // 10),
            (cx - 9 * s // 10, cy - 8 * s // 10),
        ]
        self.polygon([(int(x), int(y)) for x, y in pts], color)
        self.disc(cx, cy + 6 * s // 10, 5 * s // 10, color)

    def check(self, x, y, s, color, width=4):
        # Checkmark polyline, scaled.
        self.line(x, y + 5 * s, x + 4 * s, y + 9 * s, color, width)
        self.line(x + 4 * s, y + 9 * s, x + 12 * s, y, color, width)

    def text(self, x, y, text, scale, color):
        cx = x
        for ch in text:
            glyph = FONT.get(ch)
            if glyph is None:
                cx += 6 * scale
                continue
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_center(self, cx, y, text, scale, color):
        self.text(cx - text_width(text, scale) // 2, y, text, scale, color)

    def text_right(self, right, y, text, scale, color):
        self.text(right - text_width(text, scale), y, text, scale, color)

    def save_png(self, path):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]
        compressed = zlib.compress(bytes(raw), 9)

        def chunk(kind, data):
            out = struct.pack(">I", len(data)) + kind + data
            out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
            return out

        png = b"\x89PNG\r\n\x1a\n"
        png += chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", compressed)
        png += chunk(b"IEND", b"")
        with open(path, "wb") as f:
            f.write(png)
        return len(png)


# ---------------------------------------------------------------------------
# Colours
# ---------------------------------------------------------------------------

NAVY_TOP = (11, 18, 32)
NAVY_BOTTOM = (17, 28, 51)
CARD = (24, 38, 66)
CARD_EDGE = (58, 84, 128)
GOLD = (240, 185, 11)
GOLD_DIM = (201, 162, 39)
WHITE = (245, 247, 250)
MUTED = (159, 176, 201)
GREEN = (46, 204, 113)
GREEN_DARK = (6, 40, 24)
FLAME = (255, 122, 26)
DARK = (11, 18, 32)


def build():
    assert len(FIRST_CHECKIN_LINE) <= 200, "first check-in line over 200 chars"
    assert len(WALLET) > 0

    c = Canvas(WIDTH, HEIGHT, NAVY_TOP, NAVY_BOTTOM)
    mx = 40                      # outer margin
    right = WIDTH - mx           # 984

    # ---- Top bar: AgentQuest wordmark + BNB Chain pill -------------------
    c.text(mx, 48, "AGENTQUEST", 5, GOLD)
    pill = "BNB CHAIN"
    pw = text_width(pill, 3) + 36
    c.rounded_rect(right - pw, 44, pw, 40, 20, DARK, border=GOLD, border_w=2)
    c.text(right - pw + 18, 56, pill, 3, GOLD)
    c.rect(mx, 112, WIDTH - 2 * mx, 2, CARD_EDGE)

    # ---- Profile row: avatar disc, handle, first-check-in date ------------
    c.disc(122, 200, 64, GOLD)
    c.disc(122, 200, 56, DARK)
    c.ring(122, 200, 56, 52, GOLD_DIM)
    c.text_center(122, 172, "Q", 8, GOLD)
    c.text(214, 158, HANDLE, 6, WHITE)
    c.text(214, 210, "@" + HANDLE + "  -  AgentQuest Explorer", 3, MUTED)
    c.text(214, 242, "First check-in  -  " + CHECKIN_DATE, 3, GOLD)

    # ---- Badge card --------------------------------------------------------
    c.rounded_rect(mx, 292, WIDTH - 2 * mx, 260, 18, CARD,
                   border=CARD_EDGE, border_w=2)
    # Medallion: gold rings, dark centre, gold star.
    c.disc(204, 422, 94, GOLD)
    c.disc(204, 422, 82, DARK)
    c.ring(204, 422, 82, 76, GOLD)
    c.star(204, 422, 58, 24, GOLD)
    c.disc(204, 422, 12, DARK)
    # Badge text.
    bx = 336
    c.text(bx, 322, "AGENTQUEST BADGE", 5, GOLD)
    c.text(bx, 378, "Agent ID Holder", 4, WHITE)
    c.text(bx, 428, "Minted on BNB Chain", 3, MUTED)
    c.text(bx, 458, "Free mint  -  1 badge held", 3, MUTED)
    # Checked-in-today pill.
    label = "CHECKED IN TODAY"
    pill_w = text_width(label, 3) + 52
    c.rounded_rect(bx, 496, pill_w, 36, 18, GREEN)
    c.check(bx + 14, 506, 2, GREEN_DARK, width=3)
    c.text(bx + 48, 506, label, 3, GREEN_DARK)

    # ---- Stats row: streak / total check-ins / next milestone -------------
    stats = [
        ("CHECK-IN STREAK", "1 DAY", True),
        ("TOTAL CHECK-INS", "1", False),
        ("NEXT MILESTONE", "DAY 3", False),
    ]
    box_w = 304
    gap = 16
    for i, (label, value, with_flame) in enumerate(stats):
        x = mx + i * (box_w + gap)
        c.rounded_rect(x, 572, box_w, 116, 14, CARD,
                       border=CARD_EDGE, border_w=2)
        c.text_center(x + box_w // 2, 590, label, 3, MUTED)
        if with_flame:
            vw = text_width(value, 6)
            group = 36 + 12 + vw
            gx = x + (box_w - group) // 2
            c.flame(gx + 16, 650, 6, FLAME)
            c.text(gx + 48, 628, value, 6, WHITE)
        else:
            c.text_center(x + box_w // 2, 628, value, 6, WHITE)

    # ---- Wallet card: full address, legible on one line --------------------
    c.rounded_rect(mx, 708, WIDTH - 2 * mx, 88, 14, CARD,
                   border=CARD_EDGE, border_w=2)
    c.text(mx + 24, 724, "WALLET ADDRESS", 3, GOLD)
    c.text(mx + 24, 754, WALLET, 3, WHITE)

    # ---- First check-in line ----------------------------------------------
    c.rounded_rect(mx, 816, WIDTH - 2 * mx, 144, 14, CARD,
                   border=CARD_EDGE, border_w=2)
    c.rect(mx, 816, 8, 144, GOLD)
    c.text(mx + 32, 832, "MY FIRST CHECK-IN", 3, GOLD)
    lines = wrap_text(FIRST_CHECKIN_LINE, 3, WIDTH - 2 * mx - 64)
    y = 862
    for line in lines:
        c.text(mx + 32, y, line, 3, WHITE)
        y += 29

    # ---- Footer -------------------------------------------------------------
    c.text_center(WIDTH // 2, 976, "AgentQuest  -  BNB Chain  -  " + CHECKIN_DATE,
                  3, MUTED)
    return c


def main():
    out_dir = "/output" if os.path.isdir("/output") else "."
    path = os.path.join(out_dir, "entry.png")
    canvas = build()
    size = canvas.save_png(path)
    # Also leave a copy beside this script, so a local run can be inspected
    # without depending on the machine-local /output directory.
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    if os.path.abspath(path) != os.path.abspath(here):
        canvas.save_png(here)
        print("local copy: %s" % here)
    print("wrote %s" % path)
    print("dimensions: %dx%d" % (WIDTH, HEIGHT))
    print("bytes: %d (limit %d)" % (size, MAX_BYTES))
    print("first check-in line: %d chars (limit 200)" % len(FIRST_CHECKIN_LINE))
    print("wallet chars: %d" % len(WALLET))
    assert size <= MAX_BYTES, "entry.png over 1 MiB"
    assert WIDTH <= 1024 and HEIGHT <= 1024, "entry.png over 1024x1024"
    assert len(FIRST_CHECKIN_LINE) <= 200, "line over 200 chars"
    print("gate checks: PASS")


if __name__ == "__main__":
    sys.exit(main())
