#!/usr/bin/env python3
"""One page of news: Friday, 4 December 2026.

Paints a complete newspaper front page -- masthead, a lead story on
Indonesia, four smaller story cards, a Sorong news strip and a closing
ticker -- into a 1024x1024 pixel buffer, then saves the result as
entry.png inside the directory named by MAKEFUN_OUTPUT_DIR (default
/output). The lead stories: Gibran's resignation as Indonesia's vice
president, a third straight day of Russian strikes on Kyiv, India's
women's-reservation bills, the UAE quitting the Sudan Quad, a magnitude
5.5 earthquake in central Turkey and the Sorong riots.

Only the Python 3 standard library is used. Nothing is read from the
clock, the network or any random source, so the PNG bytes that come out
are identical on every run.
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
WHITE = (255, 255, 255)    # card background
BLACK = (10, 10, 12)       # ticker band
GREY = (96, 104, 118)
ORANGE = (214, 110, 30)
TEAL = (16, 110, 110)
GREEN = (30, 120, 70)
PURPLE = (92, 52, 140)
SKY = (24, 42, 84)
FIRE = (240, 140, 40)
YELLOW = (250, 205, 60)
BODY = (40, 46, 60)        # body copy
TICKER_TEXT = (230, 230, 230)  # text on the black ticker band
MONUMENT = (90, 100, 120)      # Monas spike and its base
WINDOW_LIT = (235, 240, 250)   # lit windows in the lead art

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
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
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
def icon_burst(cx, cy, r, colour):
    paint_disc(cx, cy, r // 3, colour)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1),
                   (1, 1), (1, -1), (-1, 1), (-1, -1)):
        paint_line(cx, cy, cx + dx * r, cy + dy * r, colour, 3)


def icon_drone(x, y, colour):
    paint_rect(x - 10, y - 3, 20, 6, colour)
    for dx, dy in ((-14, -8), (14, -8), (-14, 8), (14, 8)):
        paint_line(x, y, x + dx, y + dy, colour, 2)
        paint_rect(x + dx - 3, y + dy - 3, 6, 6, colour)


def icon_assembly(x, y, colour):
    # parliament benches: two facing rows under a dome arc
    arc = [(66, 34), (64, 24), (60, 15), (53, 9), (45, 5), (36, 4),
           (27, 5), (19, 9), (12, 15), (8, 24), (6, 34)]
    for px, py in arc:
        paint_rect(x + px, y + py, 3, 3, colour)
    for i in range(4):
        paint_rect(x + 4 + i * 6, y + 40, 4, 16, colour)
        paint_rect(x + 52 + i * 6, y + 40, 4, 16, colour)
    paint_rect(x + 2, y + 56, 68, 4, colour)


def icon_globe(x, y, colour):
    cx, cy, r = x + 36, y + 34, 30
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
            if r * r - 2 * r <= d2 <= r * r:
                put_pixel(xx, yy, colour)
    paint_rect(cx - r, cy - 2, 2 * r + 1, 3, colour)
    paint_rect(cx - 2, cy - r, 3, 2 * r + 1, colour)
    for yy in range(cy - r + 4, cy + r, 8):
        paint_rect(cx - 20, yy, 41, 2, colour)


def icon_quake(x, y, colour):
    # jagged seismic trace over a cracked ground line
    trace = [(0, 26), (10, 26), (15, 10), (21, 40), (27, 18), (33, 32),
             (40, 26), (50, 26), (55, 16), (61, 34), (66, 26), (76, 26)]
    for (ax, ay), (bx, by) in zip(trace, trace[1:]):
        paint_line(x + ax, y + ay, x + bx, y + by, colour, 3)
    paint_rect(x, y + 52, 76, 4, colour)
    paint_line(x + 30, y + 56, x + 38, y + 66, colour, 3)
    paint_line(x + 38, y + 66, x + 34, y + 72, colour, 3)


def draw_lead_art(x, y, w, h):
    """Jakarta skyline with a raised red-and-white flag (lead panel art)."""
    paint_rect(x, y, w, h, (216, 228, 240))
    # distant tower blocks, some windows lit by a fixed arithmetic pattern
    for bx, bw, bh in ((6, 30, 96), (42, 24, 128),
                       (150, 30, 110), (186, 26, 84)):
        paint_rect(x + bx, y + h - bh, bw, bh, (120, 138, 165))
        for wy in range(y + h - bh + 8, y + h - 12, 13):
            for wx in range(x + bx + 5, x + bx + bw - 6, 10):
                if (wx * 5 + wy * 11) % 4 < 2:
                    paint_rect(wx, wy, 4, 5, WINDOW_LIT)
    # monument spike (Monas-like) centre-left, gold flame on top
    paint_rect(x + 96, y + h - 150, 10, 150, MONUMENT)
    paint_rect(x + 88, y + h - 158, 26, 10, MONUMENT)
    paint_disc(x + 101, y + h - 166, 7, GOLD)
    paint_rect(x + 60, y + h - 26, 130, 8, MONUMENT)
    # flag pole and red-over-white flag, waving to the right
    paint_rect(x + 128, y + 18, 4, 150, INK)
    for i in range(9):
        lift = (i * i) // 12
        paint_rect(x + 132 + i * 7, y + 18 + lift, 7, 13, RED)
        paint_rect(x + 132 + i * 7, y + 31 + lift, 7, 13, WHITE)
        put_pixel(x + 132 + i * 7, y + 31 + lift, (170, 30, 44))
    # crowd silhouettes along the bottom
    for cx in range(x + 14, x + w - 8, 17):
        paint_disc(cx, y + h - 14, 5, (52, 62, 84))
        paint_rect(cx - 5, y + h - 9, 10, 9, (52, 62, 84))


# ---------------------------------------------------------------- layout
def make_panel(x, y, w, h, band_colour, kicker):
    paint_rect(x, y, w, h, WHITE)
    paint_frame(x, y, w, h, INK, 3)
    paint_rect(x, y, w, 36, band_colour)
    paint_text(x + 14, y + 8, kicker, 3, CREAM, bold=True)


def story_card(x, y, w, band_colour, kicker, headline, body, icon=None):
    make_panel(x, y, w, 196, band_colour, kicker)
    text_x = x + 16
    text_w = w - 32
    if icon:
        icon(x + w - 92, y + 44)
        text_w = w - 124
    headline_bottom = paint_paragraph(text_x, y + 46, headline, 3, INK,
                                      text_w, line_gap=1, bold=True)
    paint_paragraph(text_x, headline_bottom + 4, body, 2, BODY, w - 32,
                    line_gap=1)


def build_page():
    paint_rect(0, 0, PAGE_W, PAGE_H, PAPER)

    # ---- masthead
    paint_rect(0, 0, PAGE_W, 148, NAVY)
    paint_text_centered(PAGE_W // 2, 14, "THE WORLD IN ONE DAY", 3,
                        GOLD, bold=True)
    paint_text_centered(PAGE_W // 2, 48, "FRIDAY, 4 DECEMBER 2026", 5,
                        CREAM, bold=True)
    paint_rect(312, 106, 400, 3, GOLD)
    paint_text_centered(PAGE_W // 2, 118,
                        "THE DAY'S BIGGEST STORIES, ON ONE PAGE", 2,
                        (190, 198, 220))
    paint_rect(0, 148, PAGE_W, 8, RED)

    # ---- lead story: Indonesia
    make_panel(24, 172, 976, 280, RED, "INDONESIA - JAKARTA")
    draw_lead_art(40, 224, 224, 212)
    paint_paragraph(288, 224,
                    "GIBRAN RESIGNS AS VICE PRESIDENT; SUCCESSION VOTE "
                    "SET FOR DEC 11",
                    4, INK, 688, bold=True)
    paint_paragraph(288, 348,
                    "GIBRAN RAKABUMING HANDS HIS RESIGNATION LETTER TO "
                    "THE MPR. SPEAKER AHMAD MUZANI OUTLINES THE NEXT "
                    "STEPS AS LAWMAKERS PREPARE TO CONFIRM PRESIDENT "
                    "PRABOWO'S NOMINEE; PAN BACKS SUGIONO FOR THE POST.",
                    2, BODY, 688)

    # ---- row 2
    story_card(24, 468, 478, ORANGE, "EUROPE - WAR IN UKRAINE",
               "KYIV MOURNS AFTER THIRD STRAIGHT DAY OF RUSSIAN STRIKES",
               "A MALL STRIKE KILLS AT LEAST 5 AS MISSILES POUND THE "
               "CAPITAL; ZELENSKYY SAYS THE PENTAGON IS STILL STALLING "
               "PATRIOT DELIVERIES.",
               icon=lambda ix, iy: (icon_burst(ix + 36, iy + 20, 18, FIRE),
                                    icon_drone(ix + 36, iy + 52, INK)))
    story_card(522, 468, 478, PURPLE, "INDIA - NEW DELHI",
               "PARLIAMENT PASSES WOMEN'S RESERVATION BILLS",
               "BOTH HOUSES PASS THE 132ND AMENDMENT, DELIMITATION AND "
               "UNION TERRITORIES BILLS, UNLOCKING RESERVED SEATS FOR "
               "WOMEN.",
               icon=lambda ix, iy: icon_assembly(ix, iy, INK))

    # ---- row 3
    story_card(24, 680, 478, TEAL, "SUDAN - DIPLOMACY",
               "UAE QUITS SUDAN QUAD AS 20+ NATIONS MEET IN CAIRO",
               "ABU DHABI CITES DIFFERENCES OVER THE PATH TO PEACE; "
               "THE UN SEEKS $2.8 BILLION TO AVERT FAMINE IN THE HORN "
               "OF AFRICA.",
               icon=lambda ix, iy: icon_globe(ix, iy, INK))
    story_card(522, 680, 478, GREEN, "TURKEY - EARTHQUAKE",
               "MAGNITUDE 5.5 QUAKE ROCKS CENTRAL TURKEY",
               "THE TREMOR STRUCK CORUM PROVINCE AND WAS FELT IN "
               "ANKARA, THE NATIONAL DISASTER AUTHORITY REPORTS.",
               icon=lambda ix, iy: icon_quake(ix, iy, INK))

    # ---- Sorong strip
    paint_rect(24, 892, 976, 64, WHITE)
    paint_frame(24, 892, 976, 64, INK, 3)
    paint_rect(24, 892, 10, 64, RED)
    paint_text(52, 902, "SORONG RIOTS - 88 ARRESTED AFTER HOAX-FUELLED "
               "UNREST", 3, INK, bold=True)
    paint_text(52, 936,
               "BUILDINGS SET ABLAZE IN SOUTHWEST PAPUA; RELIGIOUS "
               "LEADERS URGE CALM.",
               2, BODY)

    # ---- ticker
    paint_rect(0, 972, PAGE_W, 52, BLACK)
    paint_text_centered(PAGE_W // 2, 980,
                        "ALSO TODAY - GUKESH DRAWS GAME 7 OF THE WORLD "
                        "CHESS FINAL IN GENEVA",
                        2, TICKER_TEXT)
    paint_text_centered(PAGE_W // 2, 1000,
                        "BITCOIN TUMBLES NEARLY 14 PERCENT - RUPIAH "
                        "CLOSES AT 18,405 PER DOLLAR",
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
