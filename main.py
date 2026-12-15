"""Editorial cartoon, drawn pixel by pixel with the stdlib only.

A golden retriever sits proudly in the wreckage of an exploded sofa
cushion, fluff everywhere, calmly denying everything. Output is a
1024x1024 PNG at /output/entry.png, encoded by hand (zlib + struct).
"""

import math
import os
import random
import struct
import zlib

W = H = 1024
INK = (43, 36, 48)
WALL = (246, 226, 196)
FLOOR = (196, 141, 96)
RUG = (168, 74, 74)
SOFA = (38, 112, 116)
SOFA_DARK = (27, 84, 90)
CUSHION = (224, 122, 88)
FLUFF = (255, 252, 246)
FLUFF_SHADE = (226, 218, 205)
GOLD = (232, 168, 76)
GOLD_DARK = (196, 128, 48)
CREAM = (252, 231, 196)
PINK = (240, 140, 150)

px = bytearray(W * H * 3)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            px[i:i + 3] = bytes(color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        rect(int(cx - dx), y, int(cx + dx) + 1, y + 1, color)


def outlined_ellipse(cx, cy, rx, ry, fill, outline=INK, grow=7):
    ellipse(cx, cy, rx + grow, ry + grow, outline)
    ellipse(cx, cy, rx, ry, fill)


def polygon(points, color):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            rect(int(a), y, int(b) + 1, y + 1, color)


def thick_line(x1, y1, x2, y2, width, color):
    steps = max(abs(x2 - x1), abs(y2 - y1), 1)
    for s in range(steps + 1):
        ellipse(x1 + (x2 - x1) * s / steps, y1 + (y2 - y1) * s / steps,
                width / 2, width / 2, color)


def fluff(cx, cy, r):
    """One cloud of cushion stuffing: shaded base, white lobes."""
    ellipse(cx, cy + r * 0.18, r, r * 0.62, FLUFF_SHADE)
    for dx, dy, rr in ((-0.55, 0.05, 0.55), (0.0, -0.28, 0.68),
                       (0.55, 0.05, 0.55), (0.0, 0.12, 0.6)):
        ellipse(cx + dx * r, cy + dy * r, rr * r, rr * r * 0.8, FLUFF)


# 5x7 bitmap glyphs for the speech bubble (only the letters we need).
GLYPHS = {
    " ": ["     "] * 7,
    "A": [" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    "B": ["#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "],
    "C": [" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"],
    "E": ["#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"],
    "F": ["#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "],
    "H": ["#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    "I": ["#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"],
    "N": ["#   #", "##  #", "# # #", "#  ##", "#   #", "#   #", "#   #"],
    "O": [" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "R": ["#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"],
    "S": [" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "],
    "T": ["#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "],
    "U": ["#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "V": ["#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "],
    ".": ["     ", "     ", "     ", "     ", "     ", "     ", "  #  "],
}


def text(cx, cy, line, scale=4, color=INK):
    width = len(line) * 6 * scale - scale
    x = cx - width // 2
    for ch in line:
        for gy, row in enumerate(GLYPHS[ch]):
            for gx, cell in enumerate(row):
                if cell == "#":
                    rect(x + gx * scale, cy + gy * scale,
                         x + (gx + 1) * scale, cy + (gy + 1) * scale, color)
        x += 6 * scale


def draw():
    rect(0, 0, W, 760, WALL)
    rect(0, 760, W, H, FLOOR)
    for x in range(0, W, 128):  # floorboards
        rect(x, 760, x + 4, H, (176, 122, 80))
    ellipse(512, 905, 430, 92, RUG)
    ellipse(512, 905, 380, 72, (186, 92, 86))

    # picture frame, knocked crooked by the blast
    polygon([(96, 120), (300, 96), (318, 252), (112, 278)], INK)
    polygon([(112, 134), (288, 112), (302, 238), (126, 260)], (250, 240, 214))
    ellipse(205, 180, 46, 34, GOLD)          # portrait of a very good boy
    ellipse(168, 168, 16, 30, GOLD_DARK)
    ellipse(242, 168, 16, 30, GOLD_DARK)
    ellipse(190, 174, 5, 6, INK)
    ellipse(220, 174, 5, 6, INK)
    ellipse(205, 192, 12, 9, CREAM)
    ellipse(205, 188, 6, 5, INK)

    # sofa: back, arms, seat
    rect(120, 400, 904, 700, SOFA_DARK)
    outlined_ellipse(512, 470, 392, 120, SOFA, grow=8)
    rect(120, 470, 904, 720, SOFA)
    rect(240, 700, 784, 800, SOFA_DARK)      # seat base, between the arms
    outlined_ellipse(168, 640, 86, 150, SOFA)
    outlined_ellipse(856, 640, 86, 150, SOFA)
    for x in (210, 790):                     # little wooden feet
        rect(x, 800, x + 34, 856, (110, 72, 44))

    # the two torn halves of the cushion, jagged edges facing the dog
    polygon([(250, 560), (420, 520), (398, 590), (430, 640), (392, 700),
             (420, 760), (260, 780), (228, 660)], CUSHION)
    polygon([(774, 560), (604, 520), (626, 590), (594, 640), (632, 700),
             (604, 760), (764, 780), (796, 660)], CUSHION)
    polygon([(250, 560), (420, 520), (398, 590), (430, 640), (392, 700),
             (420, 760), (400, 766), (372, 700), (404, 642), (376, 592),
             (398, 532), (258, 574)], (196, 96, 66))

    # stuffing burst behind and around the dog
    rng = random.Random(15)
    for _ in range(46):
        x = rng.randint(90, 934)
        y = rng.randint(300, 940)
        if 380 < x < 644 and 300 < y < 640:
            continue  # keep the face clear
        fluff(x, y, rng.randint(22, 58))
    for cx, cy, r in ((330, 620, 86), (694, 620, 86), (512, 800, 120),
                      (300, 800, 80), (724, 800, 80)):
        fluff(cx, cy, r)

    # ---- the accused: sitting tall, chest out, utterly unbothered ----
    for t in range(11):  # feathery tail, swept up in a wag
        cx = 640 + t * 19
        cy = 792 - t * 15 - (t * t) // 6
        r = 34 - abs(t - 6) * 3
        ellipse(cx, cy + 5, r + 16, r + 3, INK)
    for t in range(11):
        cx = 640 + t * 19
        cy = 792 - t * 15 - (t * t) // 6
        r = 34 - abs(t - 6) * 3
        ellipse(cx, cy, r + 14, r, GOLD)
    outlined_ellipse(512, 690, 168, 178, GOLD)      # body
    ellipse(512, 724, 104, 132, CREAM)              # chest
    for x in (438, 586):                            # straight front legs
        rect(x - 34, 690, x + 34, 852, GOLD)
        thick_line(x - 34, 700, x - 34, 850, 9, INK)
        thick_line(x + 34, 700, x + 34, 850, 9, INK)
        outlined_ellipse(x, 862, 52, 30, CREAM)     # paws, planted
        for toe in (-18, 0, 18):
            thick_line(x + toe, 846, x + toe, 872, 5, INK)
    outlined_ellipse(512, 452, 158, 146, GOLD)      # head
    outlined_ellipse(372, 470, 52, 118, GOLD_DARK)  # floppy ears
    outlined_ellipse(652, 470, 52, 118, GOLD_DARK)
    ellipse(512, 392, 120, 62, (240, 186, 104))     # forehead light
    outlined_ellipse(512, 536, 86, 62, CREAM)       # muzzle
    outlined_ellipse(512, 500, 34, 24, INK, grow=0)  # nose
    ellipse(500, 492, 10, 7, (120, 112, 128))
    thick_line(512, 524, 512, 552, 7, INK)          # mouth: flat. innocent.
    thick_line(512, 552, 478, 562, 7, INK)
    thick_line(512, 552, 546, 562, 7, INK)
    for x in (448, 576):                            # eyes looking sideways
        outlined_ellipse(x, 448, 30, 34, (255, 255, 255), grow=5)
        ellipse(x + 13, 450, 13, 16, INK)           # pupils: elsewhere
        ellipse(x + 17, 443, 4, 5, (255, 255, 255))
    thick_line(414, 398, 478, 386, 11, GOLD_DARK)   # brows raised high
    thick_line(546, 386, 610, 398, 11, GOLD_DARK)
    ellipse(408, 520, 30, 18, PINK)                 # blush of innocence
    ellipse(616, 520, 30, 18, PINK)
    fluff(512, 306, 54)                             # evidence, worn as a hat
    fluff(452, 588, 30)                             # evidence, on the chin

    # torn fabric scraps on the rug: forensic evidence
    for pts in ([(150, 920), (236, 896), (214, 944)],
                [(820, 936), (906, 912), (884, 958)],
                [(300, 962), (362, 946), (344, 980)]):
        polygon(pts, CUSHION)
        thick_line(pts[0][0] + 14, pts[0][1] + 6, pts[1][0] - 16,
                   pts[1][1] + 8, 4, (196, 96, 66))

    # speech bubble: the denial itself
    polygon([(640, 300), (700, 196), (760, 286)], INK)
    polygon([(648, 292), (702, 210), (748, 282)], FLUFF)
    outlined_ellipse(742, 168, 238, 118, FLUFF, grow=8)
    text(742, 104, "I HAVE NEVER", scale=4)
    text(742, 146, "SEEN THIS", scale=4)
    text(742, 188, "CUSHION BEFORE.", scale=4)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    draw()
    os.makedirs("/output", exist_ok=True)
    size = write_png("/output/entry.png")
    print(f"wrote /output/entry.png {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
