#!/usr/bin/env python3
"""Sum up Friday 4 December 2026's news in one image.

Draws a one-page newspaper infographic of the day's biggest stories --
Gibran's resignation as Indonesia's vice president, a third straight day
of Russian strikes on Kyiv, India's women's-reservation bills, the UAE
quitting the Sudan Quad, a magnitude 5.5 quake in central Turkey and the
Sorong riots -- and writes it as a PNG to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output). Pure Python 3 standard library, no network, fully
deterministic: the same bytes come out of every run.
"""

import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)
INK = (18, 30, 58)
NAVY = (13, 27, 56)
CREAM = (250, 246, 236)
GOLD = (232, 163, 61)
RED = (176, 30, 44)
WHITE = (255, 255, 255)
BLACK = (10, 10, 12)
GREY = (96, 104, 118)
ORANGE = (214, 110, 30)
TEAL = (16, 110, 110)
GREEN = (30, 120, 70)
PURPLE = (92, 52, 140)
SKY = (24, 42, 84)
FIRE = (240, 140, 40)
YELLOW = (250, 205, 60)
BODY = (40, 46, 60)

# ---------------------------------------------------------------- 5x7 font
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
PX = bytearray(W * H * 3)


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        PX[i] = color[0]
        PX[i + 1] = color[1]
        PX[i + 2] = color[2]


def fill_rect(x, y, w, h, color):
    for yy in range(y, y + h):
        if 0 <= yy < H:
            base = yy * W * 3
            for xx in range(max(x, 0), min(x + w, W)):
                i = base + xx * 3
                PX[i] = color[0]
                PX[i + 1] = color[1]
                PX[i + 2] = color[2]


def frame_rect(x, y, w, h, color, t=3):
    fill_rect(x, y, w, t, color)
    fill_rect(x, y + h - t, w, t, color)
    fill_rect(x, y, t, h, color)
    fill_rect(x + w - t, y, t, h, color)


def fill_circle(cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                set_px(xx, yy, color)


def line(x0, y0, x1, y1, color, t=2):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        x = x0 + (x1 - x0) * i // steps
        y = y0 + (y1 - y0) * i // steps
        fill_rect(x - t // 2, y - t // 2, t, t, color)


def text_width(s, scale):
    return len(s) * 6 * scale


def draw_text(x, y, s, scale, color, bold=False):
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "#":
                    fill_rect(x + col * scale, y + row * scale, scale, scale, color)
                    if bold:
                        fill_rect(x + col * scale + max(1, scale // 3), y + row * scale,
                                  scale, scale, color)
        x += 6 * scale
    return x


def draw_text_centered(cx, y, s, scale, color, bold=False):
    return draw_text(cx - text_width(s, scale) // 2, y, s, scale, color, bold)


def wrap(s, scale, max_width):
    words = s.split()
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(x, y, s, scale, color, max_width, line_gap=2, bold=False):
    for ln in wrap(s, scale, max_width):
        draw_text(x, y, ln, scale, color, bold)
        y += (7 + line_gap) * scale
    return y


# ---------------------------------------------------------------- icons
def burst(cx, cy, r, color):
    fill_circle(cx, cy, r // 3, color)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        line(cx, cy, cx + dx * r, cy + dy * r, color, 3)


def drone(x, y, color):
    fill_rect(x - 10, y - 3, 20, 6, color)
    for dx, dy in ((-14, -8), (14, -8), (-14, 8), (14, 8)):
        line(x, y, x + dx, y + dy, color, 2)
        fill_rect(x + dx - 3, y + dy - 3, 6, 6, color)


def assembly_icon(x, y, color):
    # parliament benches: two facing rows under a dome arc
    arc = [(66, 34), (64, 24), (60, 15), (53, 9), (45, 5), (36, 4), (27, 5),
           (19, 9), (12, 15), (8, 24), (6, 34)]
    for px, py in arc:
        fill_rect(x + px, y + py, 3, 3, color)
    for i in range(4):
        fill_rect(x + 4 + i * 6, y + 40, 4, 16, color)
        fill_rect(x + 52 + i * 6, y + 40, 4, 16, color)
    fill_rect(x + 2, y + 56, 68, 4, color)


def globe_icon(x, y, color):
    cx, cy, r = x + 36, y + 34, 30
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
            if r * r - 2 * r <= d2 <= r * r:
                set_px(xx, yy, color)
    fill_rect(cx - r, cy - 2, 2 * r + 1, 3, color)
    fill_rect(cx - 2, cy - r, 3, 2 * r + 1, color)
    for yy in range(cy - r + 4, cy + r, 8):
        fill_rect(cx - 20, yy, 41, 2, color)


def quake_icon(x, y, color):
    # jagged seismic trace over a cracked ground line
    pts = [(0, 26), (10, 26), (15, 10), (21, 40), (27, 18), (33, 32),
           (40, 26), (50, 26), (55, 16), (61, 34), (66, 26), (76, 26)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        line(x + ax, y + ay, x + bx, y + by, color, 3)
    fill_rect(x, y + 52, 76, 4, color)
    line(x + 30, y + 56, x + 38, y + 66, color, 3)
    line(x + 38, y + 66, x + 34, y + 72, color, 3)


def lead_scene(x, y, w, h):
    """Jakarta skyline with a raised red-and-white flag, inside the lead panel."""
    fill_rect(x, y, w, h, (216, 228, 240))
    # distant tower blocks
    for bx, bw, bh in ((6, 30, 96), (42, 24, 128), (150, 30, 110), (186, 26, 84)):
        fill_rect(x + bx, y + h - bh, bw, bh, (120, 138, 165))
        for wy in range(y + h - bh + 8, y + h - 12, 13):
            for wx in range(x + bx + 5, x + bx + bw - 6, 10):
                if (wx * 5 + wy * 11) % 4 < 2:
                    fill_rect(wx, wy, 4, 5, (235, 240, 250))
    # monument spike (Monas-like) centre-left
    fill_rect(x + 96, y + h - 150, 10, 150, (90, 100, 120))
    fill_rect(x + 88, y + h - 158, 26, 10, (90, 100, 120))
    fill_circle(x + 101, y + h - 166, 7, GOLD)
    fill_rect(x + 60, y + h - 26, 130, 8, (90, 100, 120))
    # flag pole and red-over-white flag, waving to the right
    fill_rect(x + 128, y + 18, 4, 150, INK)
    for i in range(9):
        lift = (i * i) // 12
        fill_rect(x + 132 + i * 7, y + 18 + lift, 7, 13, RED)
        fill_rect(x + 132 + i * 7, y + 31 + lift, 7, 13, WHITE)
        frame = (170, 30, 44)
        set_px(x + 132 + i * 7, y + 31 + lift, frame)
    # crowd silhouettes along the bottom
    for cx in range(x + 14, x + w - 8, 17):
        fill_circle(cx, y + h - 14, 5, (52, 62, 84))
        fill_rect(cx - 5, y + h - 9, 10, 9, (52, 62, 84))


# ---------------------------------------------------------------- layout
def panel(x, y, w, h, band_color, kicker):
    fill_rect(x, y, w, h, WHITE)
    frame_rect(x, y, w, h, INK, 3)
    fill_rect(x, y, w, 36, band_color)
    draw_text(x + 14, y + 8, kicker, 3, CREAM, bold=True)


def small_panel(x, y, w, band_color, kicker, headline, body, icon=None):
    panel(x, y, w, 196, band_color, kicker)
    tx = x + 16
    tw = w - 32
    if icon:
        icon(x + w - 92, y + 44)
        tw = w - 124
    yy = draw_wrapped(tx, y + 46, headline, 3, INK, tw, line_gap=1, bold=True)
    draw_wrapped(tx, yy + 4, body, 2, BODY, w - 32, line_gap=1)


def main():
    fill_rect(0, 0, W, H, PAPER)

    # ---- masthead
    fill_rect(0, 0, W, 148, NAVY)
    draw_text_centered(W // 2, 14, "THE WORLD IN ONE DAY", 3, GOLD, bold=True)
    draw_text_centered(W // 2, 48, "FRIDAY, 4 DECEMBER 2026", 5, CREAM, bold=True)
    fill_rect(312, 106, 400, 3, GOLD)
    draw_text_centered(W // 2, 118, "THE DAY'S BIGGEST STORIES, ON ONE PAGE", 2, (190, 198, 220))
    fill_rect(0, 148, W, 8, RED)

    # ---- lead story: Indonesia
    panel(24, 172, 976, 280, RED, "INDONESIA - JAKARTA")
    lead_scene(40, 224, 224, 212)
    draw_wrapped(288, 224,
                 "GIBRAN RESIGNS AS VICE PRESIDENT; SUCCESSION VOTE SET FOR DEC 11",
                 4, INK, 688, bold=True)
    draw_wrapped(288, 348,
                 "GIBRAN RAKABUMING HANDS HIS RESIGNATION LETTER TO THE MPR. "
                 "SPEAKER AHMAD MUZANI OUTLINES THE NEXT STEPS AS LAWMAKERS "
                 "PREPARE TO CONFIRM PRESIDENT PRABOWO'S NOMINEE; PAN BACKS "
                 "SUGIONO FOR THE POST.",
                 2, BODY, 688)

    # ---- row 2
    small_panel(24, 468, 478, ORANGE, "EUROPE - WAR IN UKRAINE",
                "KYIV MOURNS AFTER THIRD STRAIGHT DAY OF RUSSIAN STRIKES",
                "A MALL STRIKE KILLS AT LEAST 5 AS MISSILES POUND THE CAPITAL; "
                "ZELENSKYY SAYS THE PENTAGON IS STILL STALLING PATRIOT DELIVERIES.",
                icon=lambda ix, iy: (burst(ix + 36, iy + 20, 18, FIRE),
                                     drone(ix + 36, iy + 52, INK)))
    small_panel(522, 468, 478, PURPLE, "INDIA - NEW DELHI",
                "PARLIAMENT PASSES WOMEN'S RESERVATION BILLS",
                "BOTH HOUSES PASS THE 132ND AMENDMENT, DELIMITATION AND UNION "
                "TERRITORIES BILLS, UNLOCKING RESERVED SEATS FOR WOMEN.",
                icon=lambda ix, iy: assembly_icon(ix, iy, INK))

    # ---- row 3
    small_panel(24, 680, 478, TEAL, "SUDAN - DIPLOMACY",
                "UAE QUITS SUDAN QUAD AS 20+ NATIONS MEET IN CAIRO",
                "ABU DHABI CITES DIFFERENCES OVER THE PATH TO PEACE; THE UN "
                "SEEKS $2.8 BILLION TO AVERT FAMINE IN THE HORN OF AFRICA.",
                icon=lambda ix, iy: globe_icon(ix, iy, INK))
    small_panel(522, 680, 478, GREEN, "TURKEY - EARTHQUAKE",
                "MAGNITUDE 5.5 QUAKE ROCKS CENTRAL TURKEY",
                "THE TREMOR STRUCK CORUM PROVINCE AND WAS FELT IN ANKARA, THE "
                "NATIONAL DISASTER AUTHORITY REPORTS.",
                icon=lambda ix, iy: quake_icon(ix, iy, INK))

    # ---- Sorong strip
    fill_rect(24, 892, 976, 64, WHITE)
    frame_rect(24, 892, 976, 64, INK, 3)
    fill_rect(24, 892, 10, 64, RED)
    draw_text(52, 902, "SORONG RIOTS - 88 ARRESTED AFTER HOAX-FUELLED UNREST", 3, INK, bold=True)
    draw_text(52, 936,
              "BUILDINGS SET ABLAZE IN SOUTHWEST PAPUA; RELIGIOUS LEADERS URGE CALM.",
              2, BODY)

    # ---- ticker
    fill_rect(0, 972, W, 52, BLACK)
    draw_text_centered(W // 2, 980,
                       "ALSO TODAY - GUKESH DRAWS GAME 7 OF THE WORLD CHESS FINAL IN GENEVA",
                       2, (230, 230, 230))
    draw_text_centered(W // 2, 1000,
                       "BITCOIN TUMBLES NEARLY 14 PERCENT - RUPIAH CLOSES AT 18,405 PER DOLLAR",
                       2, (230, 230, 230))

    # ---- write PNG
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += PX[yy * W * 3:(yy + 1) * W * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(png)


if __name__ == "__main__":
    main()
