#!/usr/bin/env python3
"""One image summing up the world's news of Friday 4 December 2026.

Draws a 1024x1024 newspaper-style poster with Python's standard library
only (zlib + struct for the PNG encoder) and writes it to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Everything the program runs is in this file: the news text, a small
hand-drawn 5x7 bitmap font, the pictograms and the PNG writer. No network,
no clock, no randomness, so two runs write identical bytes.

Entry for make.fun bounty news-image-20261204.
"""

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

# ---------------------------------------------------------------------------
# Colours
# ---------------------------------------------------------------------------
PAPER = (246, 241, 231)
NAVY = (22, 35, 63)
NAVY_DARK = (13, 22, 42)
INK = (43, 43, 43)
GREY = (110, 108, 100)
AMBER = (232, 163, 61)
WHITE = (255, 255, 255)
CARD = (255, 255, 255)
CARD_LINE = (201, 194, 178)
TINT = (239, 231, 216)

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is 7 rows of 5 cells, '1' = filled.
# Uppercase, lowercase, digits and punctuation. All caps text uses the
# uppercase set; body text uses the lowercase set.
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
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01000", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01110", "10001", "10001", "01111", "00001", "11110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00000", "00100", "00000", "01100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "11110", "10000", "10000"),
    "q": ("00000", "01111", "10001", "10001", "01111", "00001", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("00100", "00100", "11110", "00100", "00100", "00100", "00010"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10001", "01111"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "·": ("00000", "00000", "00000", "01100", "01100", "00000", "00000"),
}

# Treat typographic quotes/apostrophes as their plain forms.
ALIASES = {"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "-", "×": "x"}


def text_width(text, scale):
    """Pixel width of text at the given scale."""
    if not text:
        return 0
    return len(text) * 6 * scale - scale


# ---------------------------------------------------------------------------
# Canvas: an RGB bytearray with small drawing helpers.
# ---------------------------------------------------------------------------
class Canvas:
    def __init__(self, width, height, colour):
        self.width = width
        self.height = height
        self.px = bytearray(width * height * 3)
        self.fill_rect(0, 0, width, height, colour)

    def set(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.px[i] = colour[0]
            self.px[i + 1] = colour[1]
            self.px[i + 2] = colour[2]

    def fill_rect(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        row = bytes(colour) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.width + x0) * 3
            self.px[i:i + len(row)] = row

    def rect_outline(self, x, y, w, h, colour, thickness=1):
        self.fill_rect(x, y, w, thickness, colour)
        self.fill_rect(x, y + h - thickness, w, thickness, colour)
        self.fill_rect(x, y, thickness, h, colour)
        self.fill_rect(x + w - thickness, y, thickness, h, colour)

    def fill_circle(self, cx, cy, r, colour):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                    self.set(xx, yy, colour)

    def fill_triangle(self, p1, p2, p3, colour):
        xs = [p1[0], p2[0], p3[0]]
        ys = [p1[1], p2[1], p3[1]]

        def sign(ax, ay, bx, by, cx, cy):
            return (ax - cx) * (by - cy) - (bx - cx) * (ay - cy)

        d = sign(p1[0], p1[1], p2[0], p2[1], p3[0], p3[1])
        if d == 0:
            return
        for yy in range(min(ys), max(ys) + 1):
            for xx in range(min(xs), max(xs) + 1):
                s1 = sign(xx, yy, p1[0], p1[1], p2[0], p2[1])
                s2 = sign(xx, yy, p2[0], p2[1], p3[0], p3[1])
                s3 = sign(xx, yy, p3[0], p3[1], p1[0], p1[1])
                if (d > 0 and s1 >= 0 and s2 >= 0 and s3 >= 0) or (
                    d < 0 and s1 <= 0 and s2 <= 0 and s3 <= 0
                ):
                    self.set(xx, yy, colour)

    def draw_glyph(self, x, y, char, scale, colour):
        glyph = FONT.get(ALIASES.get(char, char))
        if glyph is None:
            return
        for row_i, row in enumerate(glyph):
            for col_i, cell in enumerate(row):
                if cell == "1":
                    self.fill_rect(
                        x + col_i * scale, y + row_i * scale, scale, scale, colour
                    )

    def draw_text(self, x, y, text, scale, colour):
        cx = x
        for char in text:
            self.draw_glyph(cx, y, char, scale, colour)
            cx += 6 * scale
        return cx

    def draw_text_centred(self, cx, y, text, scale, colour):
        self.draw_text(cx - text_width(text, scale) // 2, y, text, scale, colour)

    def wrap(self, text, scale, max_width):
        """Greedy word wrap; returns a list of lines."""
        lines = []
        for paragraph in text.split("\n"):
            words = paragraph.split(" ")
            line = ""
            for word in words:
                trial = word if not line else line + " " + word
                if text_width(trial, scale) <= max_width or not line:
                    line = trial
                else:
                    lines.append(line)
                    line = word
            if line:
                lines.append(line)
        return lines


# ---------------------------------------------------------------------------
# The six stories of Friday 4 December 2026, as reported that day.
# Sources: AP / Reuters / Firstpost / CNA / Reuters markets, 4 Dec 2026.
# ---------------------------------------------------------------------------
STORIES = [
    {
        "tag": "VENEZUELA",
        "colour": (179, 64, 42),
        "headline": ["GONZALEZ RETURNS", "AFTER 2 YEARS AWAY"],
        "body": (
            "Edmundo Gonzalez flew home to Caracas late on Thursday, ending "
            "more than two years in exile in Spain. Machado met him at the "
            "airport."
        ),
        "pic": "plane",
    },
    {
        "tag": "UKRAINE WAR",
        "colour": (46, 94, 140),
        "headline": ["US AND EUROPE TALK", "UKRAINE PEACE DEAL"],
        "body": (
            "Witkoff and Kushner held productive talks in Washington with "
            "British, French and German advisers. They meet Rubio on Friday."
        ),
        "pic": "parliament",
    },
    {
        "tag": "TECH · CHIPS",
        "colour": (47, 107, 79),
        "headline": ["HUANG ADMITS CHIPS", "SMUGGLED TO CHINA"],
        "body": (
            "Nvidia chief Jensen Huang told senators he believes computers "
            "with Nvidia chips are being smuggled to China. Both parties "
            "tore into him."
        ),
        "pic": "chip",
    },
    {
        "tag": "CRYPTO",
        "colour": (201, 122, 31),
        "headline": ["BITCOIN SLIDES TO", "CRYPTO BELOW $2TN"],
        "body": (
            "Bitcoin fell to $52,358 on Friday, extending a plunge after US "
            "agencies and Big Tech warned AI could threaten encryption."
        ),
        "pic": "coin",
    },
    {
        "tag": "NOBEL PRIZE",
        "colour": (107, 78, 158),
        "headline": ["TRUMP CHEERS NOBEL", "CHAIR'S OUSTER"],
        "body": (
            "Trump said the Nobel Peace Prize is highly political after "
            "Norway's Labour Party denied chair Jorgen Watne Frydnes a "
            "second term."
        ),
        "pic": "medal",
    },
    {
        "tag": "INDIA",
        "colour": (31, 122, 107),
        "headline": ["15 DEAD IN ODISHA", "FAKE LIQUOR CASE"],
        "body": (
            "At least 15 people died in Odisha after drinking suspected "
            "fake liquor, officials said on Friday. At least 21 others were "
            "in hospital."
        ),
        "pic": "bottle",
    },
]


# ---------------------------------------------------------------------------
# Pictograms: simple flat shapes, one per story.
# ---------------------------------------------------------------------------
def draw_pic(canvas, kind, ox, oy, w, h, accent):
    canvas.fill_rect(ox, oy, w, h, TINT)
    canvas.rect_outline(ox, oy, w, h, CARD_LINE, 1)
    cx = ox + w // 2
    if kind == "plane":
        # Airliner flying home: fuselage, wings, tail, sun.
        canvas.fill_circle(ox + w - 22, oy + 18, 9, (232, 163, 61))
        canvas.fill_rect(ox + 14, oy + 44, w - 28, 16, NAVY)
        canvas.fill_triangle((ox + w - 14, oy + 44), (ox + w - 2, oy + 52),
                             (ox + w - 14, oy + 60), NAVY)
        canvas.fill_triangle((ox + 18, oy + 44), (ox + 30, oy + 28),
                             (ox + 38, oy + 44), (46, 94, 140))
        canvas.fill_triangle((ox + 52, oy + 60), (ox + 66, oy + 78),
                             (ox + 76, oy + 60), (46, 94, 140))
        canvas.fill_triangle((ox + 14, oy + 44), (ox + 24, oy + 30),
                             (ox + 26, oy + 44), (179, 64, 42))
        for i in range(3):
            canvas.fill_rect(ox + 34 + i * 14, oy + 49, 8, 6, WHITE)
        for i in range(3):
            canvas.fill_rect(ox + 10 + i * 6, oy + h - 20 + i * 5,
                             w - 20 - i * 12, 3, (46, 94, 140))
    elif kind == "parliament":
        # Columns, roof and ballot box.
        canvas.fill_triangle((ox + 12, oy + 34), (cx, oy + 12),
                             (ox + w - 12, oy + 34), NAVY)
        canvas.fill_rect(ox + 12, oy + 34, w - 24, 5, NAVY)
        for i in range(4):
            canvas.fill_rect(ox + 20 + i * 22, oy + 39, 9, h - 62, WHITE)
            canvas.rect_outline(ox + 20 + i * 22, oy + 39, 9, h - 62,
                                (150, 146, 136), 1)
        canvas.fill_rect(ox + 12, oy + h - 26, w - 24, 5, NAVY)
        canvas.fill_rect(ox + w - 34, oy + h - 46, 22, 18, (46, 94, 140))
        canvas.fill_rect(ox + w - 30, oy + h - 50, 14, 4, NAVY_DARK)
    elif kind == "chip":
        # Microchip with pins and traces.
        canvas.fill_rect(ox + 30, oy + 22, 56, 56, NAVY_DARK)
        canvas.fill_rect(ox + 42, oy + 34, 32, 32, (232, 163, 61))
        canvas.fill_rect(ox + 50, oy + 42, 16, 16, NAVY_DARK)
        for i in range(3):
            canvas.fill_rect(ox + 30 + i * 20, oy + 14, 8, 8, (90, 88, 84))
            canvas.fill_rect(ox + 30 + i * 20, oy + 78, 8, 8, (90, 88, 84))
            canvas.fill_rect(ox + 22, oy + 30 + i * 20, 8, 8, (90, 88, 84))
            canvas.fill_rect(ox + 86, oy + 30 + i * 20, 8, 8, (90, 88, 84))
        canvas.fill_rect(ox + 12, oy + 26, 10, 3, (47, 107, 79))
        canvas.fill_rect(ox + 94, oy + 60, 10, 3, (47, 107, 79))
    elif kind == "coin":
        # Falling gold coin with a dollar sign and a down arrow.
        canvas.fill_circle(cx, oy + 44, 30, (232, 163, 61))
        canvas.fill_circle(cx, oy + 44, 30, (232, 163, 61))
        canvas.rect_outline(cx - 30, oy + 14, 60, 60, (201, 122, 31), 2)
        canvas.fill_circle(cx, oy + 44, 24, (246, 200, 90))
        canvas.draw_text(cx - text_width("$", 5) // 2, oy + 26, "$", 5,
                         (120, 70, 10))
        canvas.fill_rect(cx - 3, oy + 78, 6, 14, (179, 64, 42))
        canvas.fill_triangle((cx - 10, oy + 78), (cx + 10, oy + 78),
                             (cx, oy + 94), (179, 64, 42))
    elif kind == "medal":
        # Nobel-style medal on a ribbon, with a laurel branch.
        canvas.fill_triangle((cx - 18, oy + 12), (cx - 6, oy + 12),
                             (cx - 16, oy + 44), (46, 94, 140))
        canvas.fill_triangle((cx + 6, oy + 12), (cx + 18, oy + 12),
                             (cx + 16, oy + 44), (179, 64, 42))
        canvas.fill_circle(cx, oy + 62, 24, (232, 163, 61))
        canvas.fill_circle(cx, oy + 62, 18, (246, 200, 90))
        canvas.draw_text(cx - text_width("N", 4) // 2, oy + 50, "N", 4,
                         (120, 70, 10))
        canvas.fill_rect(ox + 14, oy + h - 18, 26, 4, (47, 107, 79))
        canvas.fill_rect(ox + 18, oy + h - 12, 18, 4, (47, 107, 79))
    elif kind == "bottle":
        # A bottle with a warning label, on a table line.
        canvas.fill_rect(cx - 6, oy + 12, 12, 14, (90, 88, 84))
        canvas.fill_rect(cx - 4, oy + 8, 8, 5, (179, 64, 42))
        canvas.fill_rect(cx - 16, oy + 26, 32, 56, (31, 122, 107))
        canvas.fill_rect(cx - 16, oy + 26, 32, 8, (24, 96, 84))
        canvas.fill_rect(cx - 11, oy + 44, 22, 20, WHITE)
        canvas.rect_outline(cx - 11, oy + 44, 22, 20, (179, 64, 42), 1)
        canvas.draw_text(cx - text_width("!", 3) // 2, oy + 47, "!", 3,
                         (179, 64, 42))
        canvas.fill_rect(ox + 10, oy + h - 14, w - 20, 3, (90, 88, 84))


# ---------------------------------------------------------------------------
# Layout.
# ---------------------------------------------------------------------------
def render():
    canvas = Canvas(WIDTH, HEIGHT, PAPER)

    # Header band.
    canvas.fill_rect(0, 0, WIDTH, 128, NAVY)
    canvas.draw_text_centred(WIDTH // 2, 26, "THE WORLD IN ONE DAY", 7, WHITE)
    canvas.draw_text_centred(WIDTH // 2, 88, "FRIDAY, 4 DECEMBER 2026", 3,
                             AMBER)
    canvas.fill_rect(0, 128, WIDTH, 4, AMBER)

    # Subhead.
    canvas.draw_text_centred(
        WIDTH // 2, 142,
        "Six stories that shaped the day, from Caracas to Kyiv, Washington to Odisha.",
        2, INK)

    # Story grid: 2 columns x 3 rows.
    margin = 16
    gap = 12
    panel_w = (WIDTH - margin * 2 - gap) // 2
    panel_h = 256
    top = 176
    for idx, story in enumerate(STORIES):
        col = idx % 2
        row = idx // 2
        x = margin + col * (panel_w + gap)
        y = top + row * (panel_h + gap)

        canvas.fill_rect(x, y, panel_w, panel_h, CARD)
        canvas.rect_outline(x, y, panel_w, panel_h, CARD_LINE, 2)

        # Tag chip.
        tag = story["tag"]
        chip_w = text_width(tag, 2) + 20
        canvas.fill_rect(x + 14, y + 12, chip_w, 26, story["colour"])
        canvas.draw_text(x + 24, y + 19, tag, 2, WHITE)

        # Story number.
        num = str(idx + 1)
        canvas.fill_circle(x + panel_w - 30, y + 25, 15, NAVY)
        canvas.draw_text(x + panel_w - 30 - text_width(num, 3) // 2, y + 15,
                         num, 3, WHITE)

        # Headline, two lines.
        hy = y + 52
        for line in story["headline"]:
            canvas.draw_text(x + 14, hy, line, 4, NAVY)
            hy += 36
        canvas.fill_rect(x + 14, hy + 2, 64, 3, story["colour"])

        # Pictogram on the left, body text on the right.
        pic_y = y + 140
        pic_h = panel_h - 140 - 14
        draw_pic(canvas, story["pic"], x + 14, pic_y, 116, pic_h,
                 story["colour"])
        body_x = x + 142
        body_w = panel_w - 142 - 14
        lines = canvas.wrap(story["body"], 2, body_w)
        by = pic_y + 2
        for line in lines[:6]:
            canvas.draw_text(body_x, by, line, 2, INK)
            by += 19

    # Footer.
    canvas.draw_text_centred(
        WIDTH // 2, 990,
        "4 DECEMBER 2026 · SIX STORIES · SOURCES: NEWS REPORTS OF THE DAY",
        2, GREY)

    return canvas


# ---------------------------------------------------------------------------
# PNG writer: standard library only.
# ---------------------------------------------------------------------------
def _chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return out


def write_png(path, canvas):
    raw = bytearray()
    row_bytes = canvas.width * 3
    for yy in range(canvas.height):
        raw.append(0)  # filter: none
        start = yy * row_bytes
        raw += canvas.px[start:start + row_bytes]
    ihdr = struct.pack(">IIBBBBB", canvas.width, canvas.height, 8, 2, 0, 0, 0)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + _chunk(b"IHDR", ihdr)
        + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + _chunk(b"IEND", b"")
    )
    with open(path, "wb") as handle:
        handle.write(png)
    os.chmod(path, 0o644)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    canvas = render()
    size = write_png(out_path, canvas)
    print("Wrote %s (%dx%d, %d bytes)" % (out_path, WIDTH, HEIGHT, size))
    assert size <= 1048576, "entry.png over the 1 MiB cap"


if __name__ == "__main__":
    main()
