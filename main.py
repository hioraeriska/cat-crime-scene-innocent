#!/usr/bin/env python3
"""Wordless cat crime scene: proud cat, overturned flowerpot, no text.

Pure standard library procedural renderer. Writes /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png), 1024x1024, deterministic.
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2  # supersample factor, downscaled for smooth edges
SW, SH = W * SS, H * SS
buf = bytearray(SW * SH * 3)


def put(x, y, c):
    if 0 <= x < SW and 0 <= y < SH:
        i = (y * SW + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def blend(x, y, c, a):
    if 0 <= x < SW and 0 <= y < SH:
        i = (y * SW + x) * 3
        buf[i] = int(buf[i] * (1 - a) + c[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + c[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + c[2] * a)


def S(v):
    return v * SS


def rect(x0, y0, x1, y1, c):
    for y in range(S(y0), S(y1)):
        for x in range(S(x0), S(x1)):
            put(x, y, c)


def ellipse(cx, cy, rx, ry, c, a=1.0):
    cx, cy, rx, ry = S(cx), S(cy), S(rx), S(ry)
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                if a >= 1.0:
                    put(x, y, c)
                else:
                    blend(x, y, c, a)


def ring(cx, cy, rx, ry, thick, c):
    cx, cy, rx, ry, thick = S(cx), S(cy), S(rx), S(ry), S(thick)
    for y in range(int(cy - ry - thick), int(cy + ry + thick) + 1):
        for x in range(int(cx - rx - thick), int(cx + rx + thick) + 1):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if 1.0 - thick / max(rx, ry) <= d <= 1.0 + thick / max(rx, ry):
                put(x, y, c)


def poly(points, c, a=1.0):
    pts = [(S(x), S(y)) for x, y in points]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        for x in range(int(min(xs)), int(max(xs)) + 1):
            inside = False
            j = len(pts) - 1
            for i in range(len(pts)):
                xi, yi = pts[i]
                xj, yj = pts[j]
                if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                if a >= 1.0:
                    put(x, y, c)
                else:
                    blend(x, y, c, a)


def capsule(x0, y0, x1, y1, r, c, a=1.0):
    x0, y0, x1, y1, r = S(x0), S(y0), S(x1), S(y1), S(r)
    dx, dy = x1 - x0, y1 - y0
    length2 = dx * dx + dy * dy or 1
    for y in range(int(min(y0, y1) - r), int(max(y0, y1) + r) + 1):
        for x in range(int(min(x0, x1) - r), int(max(x0, x1) + r) + 1):
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / length2))
            px, py = x0 + t * dx, y0 + t * dy
            if (x - px) ** 2 + (y - py) ** 2 <= r * r:
                if a >= 1.0:
                    put(x, y, c)
                else:
                    blend(x, y, c, a)


def arc(cx, cy, r, a0, a1, thick, c):
    steps = 90
    prev = None
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        p = (cx + r * math.cos(t), cy + r * math.sin(t))
        if prev:
            capsule(prev[0], prev[1], p[0], p[1], thick, c)
        prev = p


# palette
WALL_TOP = (250, 231, 196)
WALL_BOT = (243, 205, 158)
FLOOR = (176, 116, 72)
FLOOR_D = (150, 94, 56)
RUG = (38, 122, 128)
RUG_D = (27, 94, 102)
CREAM = (255, 244, 222)
FUR = (238, 146, 58)
FUR_D = (196, 102, 34)
FUR_L = (250, 190, 110)
WHITE = (255, 250, 240)
INK = (58, 38, 30)
PINK = (238, 130, 140)
TERRA = (196, 84, 52)
TERRA_D = (158, 60, 38)
TERRA_L = (222, 122, 80)
SOIL = (84, 54, 36)
SOIL_D = (60, 38, 24)
LEAF = (62, 148, 74)
LEAF_D = (40, 110, 54)
LEAF_L = (112, 190, 96)
SUN = (255, 205, 84)
SKY = (168, 216, 232)


def background():
    for y in range(0, 700):
        t = y / 700
        c = tuple(int(WALL_TOP[i] * (1 - t) + WALL_BOT[i] * t) for i in range(3))
        rect(0, y, W, y + 1, c)
    rect(0, 700, W, H, FLOOR)
    for i, y in enumerate(range(724, H, 52)):
        rect(0, y, W, y + 5, FLOOR_D)
    for x in range(90, W, 210):
        rect(x, 700, x + 5, H, FLOOR_D)
    rect(0, 688, W, 704, (214, 164, 112))
    # window, top right, sunbeams
    rect(742, 62, 958, 330, (120, 82, 54))
    rect(758, 78, 942, 314, SKY)
    ellipse(884, 140, 44, 44, SUN)
    ellipse(812, 150, 52, 22, WHITE)
    ellipse(852, 138, 40, 20, WHITE)
    rect(842, 78, 858, 314, (120, 82, 54))
    rect(758, 188, 942, 204, (120, 82, 54))
    poly([(758, 314), (942, 314), (1024, 700), (700, 700)], (255, 226, 150), a=0.20)
    # tilted picture frame, top left (collateral damage)
    poly([(92, 96), (300, 66), (330, 262), (122, 292)], (120, 82, 54))
    poly([(112, 112), (288, 86), (314, 246), (138, 272)], (196, 226, 214))
    ellipse(214, 168, 34, 30, FUR_L)
    poly([(188, 148), (196, 116), (216, 140)], FUR)
    poly([(240, 148), (232, 116), (212, 140)], FUR)
    ellipse(202, 166, 5, 7, INK)
    ellipse(228, 166, 5, 7, INK)
    # rug
    ellipse(512, 884, 470, 128, RUG_D)
    ellipse(512, 878, 448, 116, RUG)
    ellipse(512, 878, 368, 88, (48, 140, 146))
    ring(512, 878, 408, 102, 7, (232, 178, 92))


def soil_and_pot():
    # spilled soil fan spreading from pot toward the cat
    ellipse(700, 880, 240, 66, SOIL)
    ellipse(610, 896, 180, 48, SOIL_D)
    ellipse(790, 862, 170, 52, SOIL)
    for cx, cy, r in [(540, 880, 26), (600, 850, 20), (660, 910, 30),
                      (760, 912, 24), (850, 884, 28), (500, 912, 16),
                      (900, 852, 18), (700, 838, 16)]:
        ellipse(cx, cy, r, r * 0.55, SOIL_D)
    # overturned pot on its side, mouth facing left toward cat (big!)
    poly([(700, 668), (940, 716), (914, 892), (678, 848)], TERRA)
    poly([(700, 668), (940, 716), (928, 782), (690, 756)], TERRA_L)
    poly([(716, 842), (914, 892), (904, 852), (726, 806)], TERRA_D)
    ellipse(688, 760, 42, 94, TERRA_D)          # rim
    ellipse(680, 760, 30, 78, SOIL_D)           # dark mouth + soil
    ellipse(670, 782, 22, 50, SOIL)
    ring(688, 760, 42, 94, 9, TERRA_L)
    # cracks + shards
    capsule(790, 738, 836, 796, 5, TERRA_D)
    capsule(836, 796, 818, 850, 5, TERRA_D)
    poly([(640, 930), (700, 918), (688, 952)], TERRA)
    poly([(920, 922), (972, 940), (930, 962)], TERRA_D)
    poly([(566, 946), (612, 936), (600, 966)], TERRA_L)
    # sprawled plant: stems and leaves escaping the pot
    for x1, y1 in [(560, 800), (600, 748), (648, 716), (700, 700)]:
        capsule(682, 766, x1, y1, 7, LEAF_D)
    leaves = [(548, 786, -0.7), (592, 730, -0.4), (642, 700, -0.15),
              (700, 684, 0.25), (618, 788, -0.9), (668, 752, -0.5),
              (574, 842, -1.1), (884, 690, 0.8), (940, 742, 1.1)]
    for cx, cy, ang in leaves:
        dx, dy = math.cos(ang), math.sin(ang)
        px, py = -dy, dx
        poly([(cx - 52 * dx, cy - 52 * dy),
              (cx + 26 * px, cy + 26 * py),
              (cx + 58 * dx, cy + 58 * dy),
              (cx - 26 * px, cy - 26 * py)], LEAF)
        capsule(cx - 44 * dx, cy - 44 * dy, cx + 50 * dx, cy + 50 * dy, 4, LEAF_L)
    # scattered leaves on floor
    for cx, cy in [(470, 940), (820, 958), (380, 968), (950, 880)]:
        ellipse(cx, cy, 34, 14, LEAF)
        capsule(cx - 28, cy, cx + 28, cy, 3, LEAF_D)


def paw_print(cx, cy, s, ang):
    dx, dy = math.cos(ang), math.sin(ang)
    px, py = -dy, dx
    ellipse(cx, cy, 15 * s, 12 * s, SOIL_D)
    for ox, oy in [(-16, -14), (0, -20), (16, -14)]:
        ellipse(cx + (ox * dx + oy * px) * s, cy + (ox * dy + oy * py) * s,
                7 * s, 9 * s, SOIL_D)


def cat():
    # tail curling around front, tip raised smugly at right
    arc(392, 812, 196, math.radians(150), math.radians(392), 34, FUR)
    arc(392, 812, 196, math.radians(330), math.radians(392), 34, FUR_D)
    ellipse(576, 700, 36, 52, FUR_D)
    # haunches + proud upright body
    ellipse(300, 800, 128, 118, FUR)
    ellipse(492, 800, 118, 118, FUR)
    ellipse(396, 690, 168, 232, FUR)
    ellipse(396, 716, 104, 178, WHITE)          # puffed white chest
    # stripes on haunches
    for i in range(3):
        arc(292, 796, 92 - i * 26, math.radians(120), math.radians(230), 10, FUR_D)
        arc(500, 796, 86 - i * 26, math.radians(-50), math.radians(60), 10, FUR_D)
    # front legs straight and regal; right paw rests ON the evidence trail
    capsule(338, 760, 330, 918, 34, FUR)
    capsule(452, 760, 470, 900, 34, FUR)
    ellipse(328, 928, 52, 26, WHITE)
    ellipse(486, 912, 54, 27, WHITE)
    for x in (306, 330, 354):
        capsule(x, 912, x, 940, 4, (214, 178, 150))
    for x in (464, 488, 512):
        capsule(x, 896, x, 924, 4, (214, 178, 150))
    # soil on the incriminating paw
    ellipse(500, 900, 22, 12, SOIL)
    ellipse(476, 922, 16, 9, SOIL_D)
    # head held high
    poly([(268, 356), (292, 196), (384, 292)], FUR)     # left ear
    poly([(524, 356), (500, 196), (408, 292)], FUR)     # right ear
    poly([(292, 330), (306, 238), (360, 300)], PINK)
    poly([(500, 330), (486, 238), (432, 300)], PINK)
    ellipse(396, 404, 168, 148, FUR)
    ellipse(396, 478, 104, 76, WHITE)                   # muzzle/chin up
    # forehead stripes
    for x in (340, 396, 452):
        capsule(x, 272, x, 326, 11, FUR_D)
    capsule(252, 420, 306, 436, 10, FUR_D)
    capsule(540, 420, 486, 436, 10, FUR_D)
    # innocent stare: huge eyes glancing up-left, away from the mess
    ellipse(322, 404, 42, 50, WHITE)
    ellipse(470, 404, 42, 50, WHITE)
    ellipse(306, 388, 21, 27, (52, 120, 84))
    ellipse(454, 388, 21, 27, (52, 120, 84))
    ellipse(304, 386, 11, 17, INK)
    ellipse(452, 386, 11, 17, INK)
    ellipse(298, 374, 7, 7, WHITE)
    ellipse(446, 374, 7, 7, WHITE)
    # raised brows = who, me?
    arc(322, 372, 52, math.radians(200), math.radians(320), 8, FUR_D)
    arc(470, 372, 52, math.radians(220), math.radians(340), 8, FUR_D)
    # nose + tiny smug mouth, chin lifted
    poly([(378, 462), (414, 462), (396, 484)], PINK)
    arc(378, 486, 20, math.radians(10), math.radians(120), 6, INK)
    arc(414, 486, 20, math.radians(60), math.radians(170), 6, INK)
    # whiskers
    for dy in (-16, 2, 20):
        capsule(300, 470 + dy, 176, 452 + dy * 2, 4, (255, 255, 255))
        capsule(492, 470 + dy, 616, 452 + dy * 2, 4, (255, 255, 255))
    # dirt smudge on cheek + leaf from the victim plant stuck on head
    ellipse(512, 486, 26, 15, SOIL, a=0.75)
    ellipse(530, 464, 14, 9, SOIL_D, a=0.7)
    poly([(372, 262), (438, 216), (492, 262), (430, 292)], LEAF)
    capsule(382, 264, 482, 260, 5, LEAF_L)
    # tilted golden halo: a perfect angel, obviously
    for dy in range(-7, 8, 2):
        ring(396, 168 + dy, 118, 30, 6, SUN)
    ring(396, 164, 118, 30, 4, (255, 232, 150))
    # muddy paw print stamped on the white chest
    paw_print(448, 664, 0.85, 0.3)


def foreground():
    # soil paw-print trail: pot -> cat's dirty paw (the smoking gun)
    paw_print(668, 902, 1.0, -0.4)
    paw_print(604, 928, 0.95, -0.2)
    paw_print(548, 906, 0.9, 0.1)
    # a few soil specks near cat
    for cx, cy, r in [(250, 946, 12), (590, 956, 10), (700, 956, 13)]:
        ellipse(cx, cy, r, r * 0.6, SOIL)


def downscale():
    out = bytearray(W * H * 3)
    n = SS * SS
    for y in range(H):
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * SW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]
                    g += buf[i + 1]
                    b += buf[i + 2]
            j = (y * W + x) * 3
            out[j], out[j + 1], out[j + 2] = r // n, g // n, b // n
    return out


def write_png(path, pixels):
    raw = b"".join(b"\x00" + bytes(pixels[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    background()
    soil_and_pot()
    cat()
    foreground()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), downscale())


if __name__ == "__main__":
    main()
