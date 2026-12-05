#!/usr/bin/env python3
"""One page of news: Friday, 4 December 2026.

Paints a bold newspaper front page -- a navy masthead, a dominant lead
story on Indonesia with an enlarged Jakarta skyline, four story cards
(each with a colour header band, a big illustration or stat numeral,
a headline and short body lines), a Sorong news strip and a closing
ticker -- into a 1024x1024 pixel buffer, then saves the result as
entry.png inside the directory named by MAKEFUN_OUTPUT_DIR (default
/output). The stories: Gibran's resignation as Indonesia's vice
president, a third straight day of Russian strikes on Kyiv, India's
women's-reservation bills, the UAE quitting the Sudan Quad, a magnitude
5.5 earthquake in central Turkey and the Sorong riots.

Type is kept big and lines short so the page stays legible when the
1024px image is viewed at roughly 300px across.

Only the Python 3 standard library is used. Nothing is read from the
clock, the network or any random source, so the PNG bytes that come
out are identical on every run.
"""

import os
import struct
import zlib

PAGE_W = 1024
PAGE_H = 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)    # page background
INK = (18, 30, 58)         # headlines and frames
NAVY = (13, 27, 56)        # masthead band
CREAM = (250, 246, 236)    # light text on dark bands
GOLD = (232, 163, 61)
RED = (176, 30, 44)
WHITE = (255, 255, 255)
BLACK = (10, 10, 12)       # ticker band
ORANGE = (196, 84, 20)
TEAL = (13, 102, 102)
GREEN = (24, 110, 60)
PURPLE = (92, 52, 140)
FIRE = (226, 92, 26)
BODY = (40, 46, 60)        # body copy
TICKER_TEXT = (235, 235, 235)  # text on the black ticker band
MONUMENT = (84, 94, 116)       # Monas spike and its base
WINDOW_LIT = (235, 240, 250)   # lit windows in the lead art
# tinted card backgrounds, one per story
TINT_KYIV = (252, 236, 222)
TINT_INDIA = (238, 231, 248)
TINT_SUDAN = (226, 242, 240)
TINT_TURKEY = (230, 244, 233)

# ---------------------------------------------------------------- 5x7 font
# Each glyph is five columns by seven rows; "#" marks a lit pixel.
GLYPHS = {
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
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "2": (".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#.##."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "...#.", "..#..", "##..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "*": (".....", "#.#.#", ".###.", "#.#.#", ".....", ".....", "....."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
}

# ---------------------------------------------------------------- canvas
# The whole page is painted into this RGB buffer, three bytes per pixel.
PIXELS = bytearray(PAGE_W * PAGE_H * 3)


def put_pixel(x, y, colour):
    if 0 <= x < PAGE_W and 0 <= y < PAGE_H:
        i = (y * PAGE_W + x) * 3
        PIXELS[i] = colour[0]
        PIXELS[i + 1] = colour[1]
        PIXELS[i + 2] = colour[2]


def paint_rect(x, y, w, h, colour):
    red, green, blue = colour
    for yy in range(y, y + h):
        if 0 <= yy < PAGE_H:
            row_base = yy * PAGE_W * 3
            for xx in range(max(x, 0), min(x + w, PAGE_W)):
                i = row_base + xx * 3
                PIXELS[i] = red
                PIXELS[i + 1] = green
                PIXELS[i + 2] = blue


def paint_frame(x, y, w, h, colour, t=3):
    paint_rect(x, y, w, t, colour)
    paint_rect(x, y + h - t, w, t, colour)
    paint_rect(x, y, t, h, colour)
    paint_rect(x + w - t, y, t, h, colour)


def paint_disc(cx, cy, r, colour):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                put_pixel(xx, yy, colour)


def paint_line(x0, y0, x1, y1, colour, t=2):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        x = x0 + (x1 - x0) * i // steps
        y = y0 + (y1 - y0) * i // steps
        paint_rect(x - t // 2, y - t // 2, t, t, colour)


# ---------------------------------------------------------------- text
def text_advance(s, scale):
    """Width in pixels of a string: six columns per glyph cell."""
    return len(s) * 6 * scale


def paint_text(x, y, s, scale, colour, bold=False):
    cursor = x
    for ch in s.upper():
        glyph = GLYPHS.get(ch, GLYPHS[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "#":
                    paint_rect(cursor + col * scale, y + row * scale,
                               scale, scale, colour)
                    if bold:
                        # a second, shifted copy fattens the stroke
                        paint_rect(cursor + col * scale + max(1, scale // 3),
                                   y + row * scale, scale, scale, colour)
        cursor += 6 * scale
    return cursor


def paint_text_centered(cx, y, s, scale, colour, bold=False):
    return paint_text(cx - text_advance(s, scale) // 2, y, s, scale,
                      colour, bold)


def split_lines(s, scale, max_width):
    """Greedy word wrap: pack words until the next one would overflow."""
    lines = []
    current = ""
    for word in s.split():
        trial = word if not current else current + " " + word
        if text_advance(trial, scale) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def paint_paragraph(x, y, s, scale, colour, max_width, line_gap=2,
                    bold=False):
    for ln in split_lines(s, scale, max_width):
        paint_text(x, y, ln, scale, colour, bold)
        y += (7 + line_gap) * scale
    return y

# ---------------------------------------------------------------- icons
# Card art boxes are about 124px wide and 116px tall; icons are drawn
# large inside them so they still read at small display sizes.

def icon_burst(cx, cy, r, colour):
    paint_disc(cx, cy, r // 3, colour)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1),
                   (1, 1), (1, -1), (-1, 1), (-1, -1)):
        paint_line(cx, cy, cx + dx * r, cy + dy * r, colour, 5)


def icon_drone(cx, cy, colour):
    # quadcopter: central body, four short arms, flat rotor bars
    paint_rect(cx - 18, cy - 5, 36, 10, colour)
    for dx, dy in ((-26, -13), (26, -13), (-26, 13), (26, 13)):
        paint_line(cx, cy, cx + dx, cy + dy, colour, 3)
        paint_rect(cx + dx - 8, cy + dy - 2, 16, 4, colour)


def icon_assembly(x, y, colour):
    # parliament dome over two facing bench rows; box is 124x116
    cx, cy, r = x + 62, y + 52, 46
    for yy in range(cy - r, cy + 1):
        for xx in range(cx - r, cx + r + 1):
            d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
            if r * r - 3 * r <= d2 <= r * r:
                put_pixel(xx, yy, colour)
    paint_disc(cx, y + 4, 5, colour)
    paint_rect(cx - 2, y + 8, 4, 10, colour)
    for i in range(4):
        paint_rect(x + 8 + i * 13, y + 62, 9, 34, colour)
        paint_rect(x + 68 + i * 13, y + 62, 9, 34, colour)
    paint_rect(x + 4, y + 100, 116, 6, colour)


def icon_globe(x, y, colour):
    cx, cy, r = x + 62, y + 56, 50
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
            if r * r - 3 * r <= d2 <= r * r:
                put_pixel(xx, yy, colour)
    paint_rect(cx - r, cy - 2, 2 * r + 1, 4, colour)
    paint_rect(cx - 2, cy - r, 4, 2 * r + 1, colour)
    for yy in range(cy - r + 10, cy + r - 4, 13):
        paint_rect(cx - 32, yy, 65, 3, colour)


def icon_quake(x, y, colour):
    # jagged seismic trace over a cracked ground line; box is 124x116
    trace = [(0, 42), (16, 42), (24, 14), (34, 74), (44, 28), (54, 56),
             (66, 42), (82, 42), (90, 24), (100, 58), (108, 42), (124, 42)]
    for (ax, ay), (bx, by) in zip(trace, trace[1:]):
        paint_line(x + ax, y + ay, x + bx, y + by, colour, 5)
    paint_rect(x, y + 88, 124, 6, colour)
    paint_line(x + 48, y + 94, x + 60, y + 108, colour, 4)
    paint_line(x + 60, y + 108, x + 54, y + 116, colour, 4)


def draw_lead_art(x, y, w, h):
    """Jakarta skyline with Monas and a raised flag (lead panel art).

    Drawn for a box of about 300x200 pixels.
    """
    paint_rect(x, y, w, h, (206, 222, 238))
    # distant tower blocks, some windows lit by a fixed arithmetic pattern
    for bx, bw, bh in ((8, 38, 148), (52, 30, 178),
                       (214, 36, 138), (256, 32, 112)):
        paint_rect(x + bx, y + h - bh, bw, bh, (118, 136, 164))
        for wy in range(y + h - bh + 10, y + h - 14, 16):
            for wx in range(x + bx + 6, x + bx + bw - 7, 12):
                if (wx * 5 + wy * 11) % 4 < 2:
                    paint_rect(wx, wy, 5, 6, WINDOW_LIT)
    # monument spike (Monas-like) centre, gold flame on top
    paint_rect(x + 128, y + h - 172, 13, 172, MONUMENT)
    paint_rect(x + 118, y + h - 182, 33, 12, MONUMENT)
    paint_disc(x + 134, y + h - 192, 9, GOLD)
    paint_rect(x + 84, y + h - 30, 150, 10, MONUMENT)
    # flag pole and red-over-white flag, waving to the right
    paint_rect(x + 168, y + 14, 5, 168, INK)
    for i in range(11):
        lift = (i * i) // 10
        paint_rect(x + 173 + i * 8, y + 14 + lift, 8, 16, RED)
        paint_rect(x + 173 + i * 8, y + 30 + lift, 8, 16, WHITE)
    # crowd silhouettes along the bottom
    for cx in range(x + 16, x + w - 10, 21):
        paint_disc(cx, y + h - 15, 6, (52, 62, 84))
        paint_rect(cx - 6, y + h - 10, 12, 10, (52, 62, 84))

# ---------------------------------------------------------------- layout
def make_panel(x, y, w, h, band_colour, kicker, tint=WHITE):
    paint_rect(x, y, w, h, tint)
    paint_frame(x, y, w, h, band_colour, 4)
    paint_frame(x + 4, y + 4, w - 8, h - 8, INK, 2)
    paint_rect(x, y, w, 44, band_colour)
    paint_text(x + 16, y + 11, kicker, 3, CREAM, bold=True)


def story_card(x, y, w, band_colour, tint, kicker, headline, body,
               art=None, stat=None, stat_label=None):
    """One story card: colour band, art/stat column, headline, body."""
    make_panel(x, y, w, 184, band_colour, kicker, tint)
    if stat is not None:
        # a big numeral carries the story: quake magnitude, headcount...
        paint_text_centered(x + 72, y + 66, stat, 6, band_colour,
                            bold=True)
        if stat_label:
            label_y = y + 114
            for ln in split_lines(stat_label, 2, 124):
                paint_text_centered(x + 72, label_y, ln, 2, INK,
                                    bold=True)
                label_y += 16
    elif art is not None:
        art(x + 10, y + 50)
    text_x = x + 146
    text_w = w - 146 - 14
    headline_bottom = paint_paragraph(text_x, y + 52, headline, 3, INK,
                                      text_w, line_gap=1, bold=True)
    paint_paragraph(text_x, headline_bottom + 6, body, 3, BODY, text_w,
                    line_gap=1)


def build_page():
    paint_rect(0, 0, PAGE_W, PAGE_H, PAPER)

    # ---- masthead
    paint_rect(0, 0, PAGE_W, 148, NAVY)
    paint_text_centered(PAGE_W // 2, 10, "THE WORLD IN ONE DAY", 4,
                        GOLD, bold=True)
    paint_text_centered(PAGE_W // 2, 46, "FRIDAY, 4 DECEMBER 2026", 6,
                        CREAM, bold=True)
    paint_rect(262, 98, 500, 4, GOLD)
    paint_text_centered(PAGE_W // 2, 110,
                        "THE DAY'S BIGGEST STORIES, ON ONE PAGE", 2,
                        (190, 198, 220))
    paint_rect(0, 140, PAGE_W, 8, RED)

    # ---- lead story: Indonesia
    make_panel(24, 156, 976, 280, RED, "INDONESIA - JAKARTA")
    draw_lead_art(40, 212, 300, 200)
    paint_paragraph(356, 206,
                    "GIBRAN RESIGNS AS VICE PRESIDENT",
                    5, INK, 628, line_gap=1, bold=True)
    paint_rect(356, 292, 628, 4, RED)
    paint_paragraph(356, 304,
                    "HANDS RESIGNATION LETTER TO THE MPR. MUZANI "
                    "OUTLINES NEXT STEPS. LAWMAKERS CONFIRM PRABOWO'S "
                    "NOMINEE; SUCCESSION VOTE DEC 11. PAN BACKS "
                    "SUGIONO.",
                    3, BODY, 628, line_gap=1)

    # ---- row 2
    story_card(24, 444, 478, ORANGE, TINT_KYIV, "UKRAINE - KYIV",
               "KYIV STRUCK FOR THIRD DAY",
               "AT LEAST 5 DEAD IN MALL STRIKE. PATRIOTS STALLED.",
               art=lambda ax, ay: (icon_burst(ax + 62, ay + 34, 30, FIRE),
                                   icon_drone(ax + 62, ay + 92, INK)))
    story_card(522, 444, 478, PURPLE, TINT_INDIA, "INDIA - NEW DELHI",
               "WOMEN'S SEATS RESERVED",
               "BOTH HOUSES PASS THE 132ND AMENDMENT BILLS.",
               art=lambda ax, ay: icon_assembly(ax, ay, INK))

    # ---- row 3
    story_card(24, 636, 478, TEAL, TINT_SUDAN, "SUDAN - DIPLOMACY",
               "UAE QUITS SUDAN QUAD",
               "CITES PEACE-PATH SPLIT. UN SEEKS $2.8BN AID.",
               stat="20+", stat_label="NATIONS IN CAIRO")
    story_card(522, 636, 478, GREEN, TINT_TURKEY, "TURKEY - EARTHQUAKE",
               "QUAKE ROCKS CENTRAL TURKEY",
               "HIT CORUM PROVINCE AND WAS FELT IN ANKARA.",
               stat="5.5", stat_label="MAGNITUDE")

    # ---- Sorong strip: big red stat block, then two text lines
    paint_rect(24, 828, 976, 70, WHITE)
    paint_frame(24, 828, 976, 70, INK, 3)
    paint_rect(24, 828, 128, 70, RED)
    paint_text_centered(24 + 64, 834, "88", 6, CREAM, bold=True)
    paint_text_centered(24 + 64, 878, "ARRESTED", 2, CREAM, bold=True)
    paint_text(166, 838, "SORONG RIOTS - HOAX-FUELLED SOUTHWEST PAPUA",
               3, INK, bold=True)
    paint_text(166, 868, "BUILDINGS ABLAZE; LEADERS URGE CALM.",
               3, BODY)

    # ---- ticker: three short lines on black
    paint_rect(0, 906, PAGE_W, 98, BLACK)
    paint_rect(0, 906, PAGE_W, 4, GOLD)
    paint_text_centered(PAGE_W // 2, 918,
                        "ALSO TODAY - GUKESH DRAWS GAME 7 OF THE WORLD "
                        "CHESS FINAL IN GENEVA",
                        2, TICKER_TEXT)
    paint_text_centered(PAGE_W // 2, 944,
                        "BITCOIN TUMBLES NEARLY 14 PERCENT",
                        2, GOLD, bold=True)
    paint_text_centered(PAGE_W // 2, 970,
                        "RUPIAH CLOSES AT 18,405 PER DOLLAR",
                        2, TICKER_TEXT)


# ---------------------------------------------------------------- PNG out
def encode_png():
    """Serialise the pixel buffer as a PNG with filter-0 scanlines."""
    scanlines = bytearray()
    for yy in range(PAGE_H):
        scanlines.append(0)
        start = yy * PAGE_W * 3
        scanlines += PIXELS[start:start + PAGE_W * 3]

    def chunk(tag, payload):
        frame = struct.pack(">I", len(payload)) + tag + payload
        crc = zlib.crc32(tag + payload) & 0xFFFFFFFF
        return frame + struct.pack(">I", crc)

    header = struct.pack(">IIBBBBB", PAGE_W, PAGE_H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(bytes(scanlines), 9))
            + chunk(b"IEND", b""))


def main():
    build_page()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(encode_png())


if __name__ == "__main__":
    main()
