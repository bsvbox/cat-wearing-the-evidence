#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

A perfectly composed cat sits with its eyes closed and its front paws
together. It is also wearing three loops of Christmas lights, and the
small tree those lights came from is lying on its side next to it.
Pure standard library: a tiny rasterizer plus a PNG encoder.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def span(y, x0, x1, c):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0), int(y1) + 1):
        span(y, x0, x1, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], c)


def line(x1, y1, x2, y2, width, c):
    dist = max(abs(x2 - x1), abs(y2 - y1), 1)
    steps = int(dist / 3) + 1
    r = width / 2
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, r, c)


def curve(points, width, c):
    for a, b in zip(points, points[1:]):
        line(a[0], a[1], b[0], b[1], width, c)


def arc(cx, cy, rx, ry, a0, a1, width, c):
    pts = []
    steps = 40
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    curve(pts, width, c)


# palette
CREAM = (250, 238, 214)
CREAM2 = (244, 222, 182)
FLOOR = (222, 184, 138)
RUG = (176, 74, 62)
RUG2 = (198, 96, 78)
INK = (58, 40, 30)
ORANGE = (238, 150, 66)
ORANGE_D = (205, 108, 40)
ORANGE_L = (250, 190, 110)
BELLY = (255, 236, 205)
PINK = (244, 150, 160)
GREEN = (46, 125, 82)
GREEN_D = (32, 96, 62)
GOLD = (245, 190, 60)
WIRE = (44, 66, 54)
BULBS = [(226, 62, 66), (38, 170, 180), (245, 190, 60),
         (240, 120, 180), (90, 130, 235), (120, 205, 110)]


def background():
    for y in range(H):
        t = y / H
        c = tuple(int(CREAM[i] + (CREAM2[i] - CREAM[i]) * t) for i in range(3))
        span(y, 0, W - 1, c)
    rect(0, 820, W - 1, H - 1, FLOOR)
    line(0, 820, W, 820, 6, (196, 152, 104))
    ellipse(500, 905, 470, 95, RUG)
    ellipse(500, 900, 410, 76, RUG2)
    ellipse(500, 896, 340, 58, RUG)


def fallen_tree():
    # tree lying on its side, tip pointing right, trunk toward the cat
    poly([(685, 655), (725, 835), (985, 748)], GREEN_D)
    poly([(730, 615), (775, 850), (990, 745)], GREEN)
    poly([(795, 600), (835, 845), (995, 742)], GREEN_D)
    poly([(855, 600), (890, 840), (1000, 740)], GREEN)
    rect(648, 705, 712, 782, (120, 78, 46))
    rect(630, 692, 662, 796, (150, 100, 58))
    # a few ornaments still on it, one rolled away
    for (x, y, c) in [(790, 720, BULBS[0]), (865, 700, GOLD),
                      (905, 770, BULBS[1]), (740, 775, BULBS[3]),
                      (950, 860, BULBS[0]), (880, 895, GOLD)]:
        ellipse(x, y, 20, 20, c)
        ellipse(x - 6, y - 7, 6, 6, (255, 255, 255))
    # the star, on the floor, nowhere near the top of anything
    cx, cy, r = 238, 938, 40
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    poly(pts, GOLD)


def cat():
    # tail curling around the right side, tip up, very dignified
    pts = [(640, 820), (720, 800), (745, 720), (720, 640), (745, 575)]
    curve(pts, 64, ORANGE_D)
    curve(pts, 50, ORANGE)
    ellipse(745, 565, 30, 34, BELLY)
    # body and head, ink outline first
    ellipse(430, 655, 272, 302, INK)
    ellipse(430, 655, 258, 288, ORANGE)
    ellipse(430, 720, 165, 205, BELLY)
    # ears
    poly([(255, 255), (285, 70), (420, 165)], INK)
    poly([(605, 255), (575, 70), (440, 165)], INK)
    poly([(275, 240), (298, 105), (405, 175)], ORANGE)
    poly([(585, 240), (562, 105), (455, 175)], ORANGE)
    poly([(300, 215), (312, 140), (375, 185)], PINK)
    poly([(560, 215), (548, 140), (485, 185)], PINK)
    ellipse(430, 335, 222, 205, INK)
    ellipse(430, 335, 210, 193, ORANGE)
    # forehead stripes
    for dx in (-70, 0, 70):
        line(430 + dx, 165, 430 + dx, 215, 17, ORANGE_D)
    # muzzle, closed serene eyes, tiny nose, smug little mouth
    ellipse(430, 425, 118, 82, BELLY)
    arc(335, 330, 52, 34, math.radians(15), math.radians(165), 13, INK)
    arc(525, 330, 52, 34, math.radians(15), math.radians(165), 13, INK)
    poly([(408, 398), (452, 398), (430, 424)], (220, 96, 110))
    arc(408, 424, 24, 18, math.radians(0), math.radians(140), 8, INK)
    arc(452, 424, 24, 18, math.radians(40), math.radians(180), 8, INK)
    # whiskers, perfectly level, as if nothing happened
    for s in (-1, 1):
        for dy, tilt in [(-18, -14), (4, 0), (26, 14)]:
            line(430 + s * 95, 415 + dy, 430 + s * 235, 415 + dy + tilt, 6, INK)
    # front legs straight down, paws together like a choir singer
    ellipse(382, 790, 52, 130, INK)
    ellipse(478, 790, 52, 130, INK)
    ellipse(382, 790, 42, 120, ORANGE_L)
    ellipse(478, 790, 42, 120, ORANGE_L)
    ellipse(382, 918, 58, 34, INK)
    ellipse(478, 918, 58, 34, INK)
    ellipse(382, 915, 50, 27, BELLY)
    ellipse(478, 915, 50, 27, BELLY)
    for x in (382, 478):
        line(x - 18, 900, x - 18, 925, 6, INK)
        line(x + 18, 900, x + 18, 925, 6, INK)
    # side haunches
    ellipse(205, 845, 95, 80, ORANGE_D)
    ellipse(655, 845, 95, 80, ORANGE_D)


def lights():
    # three loops of string lights worn like a sash, wire trailing
    # off toward the fallen tree: the evidence, still plugged in
    loops = [(560, 300, 55), (665, 330, 62), (775, 345, 58)]
    bulb_i = 0
    for cy, amp, sag in loops:
        pts = []
        for i in range(61):
            t = i / 60
            x = 430 - amp + 2 * amp * t
            y = cy + sag * math.sin(math.pi * t)
            pts.append((x, y))
        curve(pts, 9, WIRE)
        for i in range(3, 60, 6):
            x, y = pts[i]
            c = BULBS[bulb_i % len(BULBS)]
            bulb_i += 1
            glow = tuple(min(255, v + 90) for v in c)
            ellipse(x, y + 16, 30, 30, glow)
            ellipse(x, y + 16, 19, 23, c)
            ellipse(x - 6, y + 8, 6, 8, (255, 255, 255))
            rect(x - 6, y - 8, x + 6, y + 2, WIRE)
    # one strand around the neck, and the loose end trailing to the tree
    pts = []
    for i in range(61):
        t = i / 60
        x = 430 - 215 + 430 * t
        y = 500 + 42 * math.sin(math.pi * t)
        pts.append((x, y))
    curve(pts, 9, WIRE)
    for i in range(4, 60, 7):
        x, y = pts[i]
        c = BULBS[bulb_i % len(BULBS)]
        bulb_i += 1
        glow = tuple(min(255, v + 90) for v in c)
        ellipse(x, y + 15, 28, 28, glow)
        ellipse(x, y + 15, 18, 22, c)
        ellipse(x - 5, y + 7, 5, 7, (255, 255, 255))
    trail = [(700, 800), (760, 845), (700, 880), (790, 900), (860, 865)]
    curve(trail, 8, WIRE)
    for (x, y) in [(745, 838), (715, 888), (815, 892)]:
        c = BULBS[bulb_i % len(BULBS)]
        bulb_i += 1
        ellipse(x, y, 26, 26, tuple(min(255, v + 90) for v in c))
        ellipse(x, y, 16, 20, c)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    background()
    fallen_tree()
    cat()
    lights()
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        out = "entry.png"
    size = write_png(out)
    print(f"wrote {out} {size} bytes")


if __name__ == "__main__":
    main()
