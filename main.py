#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M. — final entry (candidate A2, chosen).

A program that draws one PNG of a fridge's secret 3 a.m. night life: the
pickles are playing poker around a table on the middle shelf, the milk
carton stands guard with a flashlight, the leftovers hold a meeting on the
top shelf under a pie-chart whiteboard, and the cake — one slice already
gone — hides behind a lettuce leaf, pretending it was never touched. A wall
clock reads 3:00 and the fridge bulb glows against the dark.

Procedural drawing, standard library only (zlib + struct PNG writer), so the
grading sandbox needs no third-party package. Fully deterministic: fixed
coordinates, no time, no randomness. Writes $MAKEFUN_OUTPUT_DIR/entry.png
(960x960, well under the 1 MiB gate). No text anywhere in the image: the
joke is told by the food itself.
"""
import math
import os
import struct
import zlib

W = H = 960
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
OUT = os.path.join(OUT_DIR, "entry.png")

buf = bytearray(W * H * 3)


def _span(y, x0, x1, c):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    row = y * W * 3
    buf[row + x0 * 3: row + (x1 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1 + 1)):
        _span(y, x0, x1, c)


def circle(cx, cy, r, c):
    r = int(r)
    for y in range(max(0, cy - r), min(H, cy + r + 1)):
        dy = y - cy
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        _span(y, cx - dx, cx + dx, c)


def ellipse(cx, cy, rx, ry, c):
    rx = int(rx)
    ry = int(ry)
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        dy = (y - cy) / ry
        dx = int(rx * math.sqrt(max(0.0, 1.0 - dy * dy)))
        _span(y, cx - dx, cx + dx, c)


def poly(pts, c):
    n = len(pts)
    ys = [int(p[1]) for p in pts]
    for y in range(max(0, min(ys)), min(H - 1, max(ys)) + 1):
        xs = []
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(y, int(math.ceil(xs[i])), int(math.floor(xs[i + 1])), c)


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    circle(x0 + r, y0 + r, r, c)
    circle(x1 - r, y0 + r, r, c)
    circle(x0 + r, y1 - r, r, c)
    circle(x1 - r, y1 - r, r, c)


def thick_line(x0, y0, x1, y1, w, c):
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
          (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], c)
    circle(x0, y0, int(w / 2), c)
    circle(x1, y1, int(w / 2), c)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def eyes(cx, cy, dx, r=8, pr=3, look=(0, 0)):
    white = (245, 246, 240)
    black = (20, 20, 22)
    circle(cx - dx, cy, r, white)
    circle(cx + dx, cy, r, white)
    circle(cx - dx + look[0], cy + look[1], pr, black)
    circle(cx + dx + look[0], cy + look[1], pr, black)


def pickle(cx, cy, rx, ry, green, dark, eye_y, eye_dx, shades=False):
    """A pickle character: capsule body, bumps, eyes."""
    ellipse(cx, cy, rx, ry, green)
    # darker outline at the bottom edge
    ellipse(cx, cy + ry - 6, rx - 2, 10, dark)
    ellipse(cx, cy, rx, ry, green)  # repaint body over the outline top
    for bx, by, br in ((-rx // 2, -ry // 3, 6), (rx // 3, ry // 4, 7),
                       (-rx // 4, ry // 2, 5), (rx // 2, -ry // 5, 5)):
        circle(cx + bx, cy + by, br, dark)
    eyes(cx, eye_y, eye_dx)
    if shades:
        rrect(cx - eye_dx - 14, eye_y - 11, cx + eye_dx + 14, eye_y + 9, 6,
              (18, 18, 20))
        thick_line(cx - eye_dx - 14, eye_y - 4, cx - eye_dx - 24, eye_y - 10,
                   4, (18, 18, 20))
        thick_line(cx + eye_dx + 14, eye_y - 4, cx + eye_dx + 24, eye_y - 10,
                   4, (18, 18, 20))
        # lens glints so the shades read as sunglasses, not a hat
        circle(cx - eye_dx - 4, eye_y - 4, 2, (240, 240, 235))
        circle(cx + eye_dx - 4, eye_y - 4, 2, (240, 240, 235))


def chip(cx, cy, col):
    circle(cx, cy, 14, col)
    circle(cx, cy, 9, (240, 240, 235))
    circle(cx, cy, 5, col)
    for ang in (45, 135, 225, 315):
        a = math.radians(ang)
        thick_line(cx + int(11 * math.cos(a)), cy + int(11 * math.sin(a)),
                   cx + int(14 * math.cos(a)), cy + int(14 * math.sin(a)),
                   3, (240, 240, 235))


def card(pts, pip):
    poly(pts, (248, 248, 244))
    cx = sum(p[0] for p in pts) // 4
    cy = sum(p[1] for p in pts) // 4
    if pip == "diamond":
        poly([(cx, cy - 9), (cx + 6, cy), (cx, cy + 9), (cx - 6, cy)],
             (205, 45, 45))
    else:  # spade
        circle(cx, cy - 2, 6, (25, 25, 28))
        poly([(cx - 7, cy + 3), (cx + 7, cy + 3), (cx, cy + 12)], (25, 25, 28))


# ---------------------------------------------------------------- scene
# 1. back wall: vertical gradient, deep night blue
TOP = (10, 20, 38)
BOT = (28, 50, 74)
for y in range(H):
    t = y / (H - 1)
    rect(0, y, W - 1, y, lerp(TOP, BOT, t))

# 2. fridge-bulb glow: concentric warm rings over the back wall
for i in range(160, 0, -1):
    t = i / 160.0
    r = int(430 * t)
    circle(480, 70, r, lerp((16, 32, 54), (255, 214, 130), 1.0 - t))

# 3. dark fridge walls framing the scene
rect(0, 0, 54, H - 1, (5, 11, 20))
rect(W - 55, 0, W - 1, H - 1, (5, 11, 20))
rect(0, 0, W - 1, 26, (5, 11, 20))

# 4. wall clock showing 3:00 (no words, just hands)
circle(150, 150, 54, (30, 40, 55))
circle(150, 150, 50, (240, 243, 246))
thick_line(150, 150, 150, 112, 6, (25, 25, 28))   # minute hand: 12
thick_line(150, 150, 180, 150, 6, (25, 25, 28))   # hour hand: 3
circle(150, 150, 5, (25, 25, 28))

# 5. whiteboard with a pie chart (the leftovers' meeting agenda)
rrect(600, 150, 812, 272, 10, (232, 236, 238))
circle(706, 211, 36, (30, 40, 55))
circle(706, 211, 33, (232, 134, 46))
poly([(706, 211), (706, 178), (734, 189)], (232, 134, 46))
poly([(706, 211), (734, 189), (722, 238)], (46, 158, 143))
poly([(706, 211), (722, 238), (706, 178)], (217, 79, 61))
rect(640, 272, 772, 280, (90, 100, 110))

# 6. glass shelves: pale band + bright front edge
for sy in (300, 560, 800):
    rect(55, sy - 12, W - 56, sy - 2, (38, 62, 88))
    rect(55, sy - 2, W - 56, sy + 2, (205, 225, 240))

# 7. TOP SHELF — the leftovers' meeting (three containers, middle one speaking)
def container(cx, base_y, w, h, body, lid, lift=0):
    y1 = base_y - lift
    rect(cx - w // 2 - 4, y1 - h - 10, cx + w // 2 + 4, y1 - h, lid)
    rrect(cx - w // 2, y1 - h, cx + w // 2, y1, 8, body)
    eyes(cx, y1 - h + 18, 13, r=7, pr=3)

container(205, 300, 66, 56, (232, 134, 46), (245, 170, 90))
container(325, 300, 66, 56, (46, 158, 143), (90, 190, 175), lift=22)
rect(292, 300, 358, 300, (90, 100, 110))  # little box the speaker stands on
container(445, 300, 66, 56, (217, 79, 61), (235, 120, 100))
# speech dots above the speaker
ellipse(325, 196, 26, 14, (240, 243, 246))
for dx in (-12, 0, 12):
    circle(325 + dx, 196, 3, (25, 25, 28))

# 8. MIDDLE SHELF — the pickles' poker game (the focal joke)
# table
ellipse(480, 614, 272, 58, (74, 47, 24))
ellipse(480, 600, 272, 58, (122, 80, 42))
ellipse(480, 598, 238, 46, (46, 122, 78))
# back pickles (smaller, darker = further away)
pickle(385, 468, 32, 58, (66, 138, 50), (48, 105, 36), 432, 11)
pickle(575, 468, 32, 58, (66, 138, 50), (48, 105, 36), 432, 11)
# front pickles
pickle(285, 500, 38, 66, (87, 168, 62), (58, 122, 44), 458, 13)
pickle(675, 500, 38, 66, (87, 168, 62), (58, 122, 44), 458, 13, shades=True)
# arms reaching for the table
thick_line(318, 522, 356, 556, 9, (87, 168, 62))
thick_line(642, 522, 604, 556, 9, (87, 168, 62))
# cards on the table
card([(424, 580), (464, 571), (474, 614), (434, 623)], "diamond")
card([(506, 570), (548, 577), (541, 620), (501, 613)], "spade")
card([(560, 594), (596, 589), (601, 626), (565, 631)], "diamond")
# poker chips
for cx, cy, col in ((382, 612, (212, 61, 47)), (382, 600, (47, 111, 212)),
                    (382, 588, (240, 240, 235)), (602, 616, (47, 111, 212)),
                    (602, 604, (212, 61, 47)), (520, 624, (240, 240, 235)),
                    (520, 612, (212, 61, 47))):
    chip(cx, cy, col)

# 9. MILK CARTON standing guard, flashlight trained on the game
# beam (nested triangles, widest first) + landing spot on the table
poly([(250, 486), (382, 576), (382, 600)], (96, 84, 52))
poly([(250, 486), (374, 580), (374, 594)], (150, 132, 78))
ellipse(388, 590, 26, 8, (222, 202, 122))
# carton body + gable top
poly([(115, 462), (150, 424), (185, 462)], (242, 245, 239))
rect(115, 462, 185, 560, (242, 245, 239))
rect(115, 518, 185, 534, (58, 123, 213))
rect(142, 414, 158, 426, (58, 123, 213))
eyes(150, 492, 14, r=8, pr=3, look=(2, 0))
# determined brows
thick_line(128, 476, 142, 481, 4, (25, 25, 28))
thick_line(172, 476, 158, 481, 4, (25, 25, 28))
# arm + flashlight
thick_line(185, 502, 224, 488, 9, (242, 245, 239))
rect(222, 478, 250, 494, (40, 42, 46))
circle(250, 486, 8, (255, 240, 180))

# 10. CAKE pretending it was never touched (slice missing, hiding leaf)
ellipse(805, 552, 82, 15, (232, 232, 226))          # plate
rect(759, 500, 851, 544, (240, 163, 184))           # cake body
ellipse(805, 500, 46, 16, (248, 190, 205))          # cake top
ellipse(805, 544, 46, 10, (228, 140, 165))          # cake base
for dx in (-34, -17, 0, 17, 34):                     # frosting drips
    circle(805 + dx, 512, 7, (250, 220, 228))
circle(805, 478, 8, (200, 40, 40))                  # cherry
thick_line(805, 478, 812, 466, 3, (60, 90, 50))
# the missing slice: a notch cut out of the cake's front-right
poly([(805, 522), (851, 522), (851, 544), (828, 544)], (28, 50, 74))
poly([(805, 522), (851, 522), (828, 544)], (190, 110, 135))
# the stolen slice, sitting on the plate beside the cake
poly([(866, 530), (894, 542), (880, 552), (864, 546)], (240, 163, 184))
poly([(866, 530), (894, 542), (880, 552)], (248, 190, 205))
# lettuce leaf the cake hides behind + peeking eyes
poly([(748, 518), (772, 492), (796, 512), (776, 536)], (78, 158, 74))
thick_line(752, 518, 790, 506, 3, (52, 120, 52))
eyes(805, 494, 13, r=7, pr=3, look=(0, 2))

# 11. BOTTOM SHELF — jars and a yogurt cup asleep on its side
rrect(180, 730, 260, 800, 10, (150, 45, 40))        # jam jar
rect(192, 718, 248, 732, (200, 200, 195))
rect(196, 748, 244, 778, (240, 240, 235))
rrect(300, 724, 350, 800, 8, (178, 52, 44))         # ketchup
rect(314, 706, 336, 726, (178, 52, 44))
# tipped-over yogurt cup, eyes closed
ellipse(610, 782, 52, 20, (240, 240, 235))
ellipse(566, 782, 12, 20, (58, 123, 213))
thick_line(596, 772, 608, 772, 3, (25, 25, 28))
thick_line(622, 772, 634, 772, 3, (25, 25, 28))
# dark bottles at the back right
rrect(760, 720, 800, 800, 8, (24, 38, 56))
rrect(820, 710, 862, 800, 8, (24, 38, 56))
rect(772, 706, 788, 722, (24, 38, 56))
rect(832, 696, 848, 712, (24, 38, 56))

# 12. the bulb itself, bright on top of everything
rect(464, 28, 496, 56, (60, 64, 70))
circle(480, 74, 26, (255, 247, 214))
circle(480, 74, 13, (255, 255, 240))

# ---------------------------------------------------------------- PNG out
def _chunk(kind, data):
    c = struct.pack(">I", len(data)) + kind + data
    return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    png = (b"\x89PNG\r\n\x1a\n"
           + _chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + _chunk(b"IEND", b""))
    with open(OUT, "wb") as f:
        f.write(png)
    print("wrote", OUT, len(png), "bytes")


if __name__ == "__main__":
    main()
