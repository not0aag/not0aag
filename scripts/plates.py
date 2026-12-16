"""Draws the six project plates on my GitHub profile, one picture per project, all the same size,
in the palette and pixel font of alengeorge.me.

    python3 scripts/plates.py              # writes img/plate-<repo>.png
    python3 scripts/plates.py --check      # fails if a committed plate's pixels differ
    python3 scripts/plates.py --font PATH  # use a Galmuri7 file somewhere else

Every plate is drawn pixel by pixel at 132 x 88 art pixels with no anti-aliasing, then blown up
4x with nearest neighbour. The README shows each one at width 264, so one art pixel is 2x2 CSS
pixels on screen, the same as the sunset. Gradients are ordered dithers between two palette
colours, never blends, so every pixel is a palette colour.

Where a plate shows something a project computes, the plate computes it too, in miniature:
the echo-lab paths come from image sources and are dropped if a bounce lands in a gap between
buildings, and the caustics rays are sent to the heights a 1D optimal transport map gives them.
Needs Pillow and numpy.
"""

import argparse
import io
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / "fonts" / "galmuri7-latin.woff2"

W, H = 132, 88       # art pixels per plate; shown at 264 x 176 CSS px
BAND = 13            # the name strip along the bottom
SH = H - BAND        # scene height
UP = 4               # the PNG holds each art pixel as 4x4

# The site's palette, plus the in-between shades the sunset uses.
C = {
    "sun": "ff8a2a", "sundeep": "f0561c", "ink": "2a1009", "sand": "2b1712", "plum": "3b1d33",
    "dusk": "1b1f3d", "night": "0f1328", "gold": "d9a066", "text": "fff4e6", "muted": "e8d4c8",
    "ink0": "1e0e0d", "ink2": "3a1c1f", "brown": "4a241d", "brown2": "6a3328", "rust": "a85a4a",
    "plum2": "4b2a52", "plum3": "6e3554", "rose": "8c4060", "rose2": "b85a66", "coral": "d96a5e",
    "peach": "f08a5d", "amber": "ffab3f", "apricot": "ffb76b", "cream": "ffcf8a", "yellow": "ffd36b",
    "pale": "ffe9b0", "stone": "c9b7a6", "grey": "8a7068", "grey2": "6d5a54", "pink": "f58bbd",
    "red": "c44a3a", "violet": "3a2147", "mauve": "7e3a5c", "dusk2": "2a2c55",
}
RGB = {k: tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) for k, v in C.items()}
BAYER = np.array([0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5]).reshape(4, 4) / 16 + 1 / 32


class Plate:
    """A 132 x 88 RGB canvas in art pixels. Everything is drawn without anti-aliasing."""

    def __init__(self):
        self.im = Image.new("RGB", (W, H), RGB["ink0"])
        self.d = ImageDraw.Draw(self.im)

    # --- primitives
    def px(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            self.im.putpixel((int(x), int(y)), RGB[c])

    def rect(self, x, y, w, h, c):
        self.d.rectangle([x, y, x + w - 1, y + h - 1], fill=RGB[c])

    def frame(self, x, y, w, h, c):
        self.d.rectangle([x, y, x + w - 1, y + h - 1], outline=RGB[c])

    def line(self, a, b, c):
        self.d.line([tuple(map(round, a)), tuple(map(round, b))], fill=RGB[c], width=1)

    def dotted(self, a, b, c, on=1, off=1):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])))
        for i in range(n + 1):
            if i % (on + off) < on:
                t = i / max(n, 1)
                self.px(round(a[0] + (b[0] - a[0]) * t), round(a[1] + (b[1] - a[1]) * t), c)

    def disc(self, cx, cy, r, c):
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                if (x + .5 - cx) ** 2 + (y + .5 - cy) ** 2 <= r * r:
                    self.px(x, y, c)

    def vgrad(self, y0, y1, stops, x0=0, x1=W):
        """Vertical gradient through palette colours, dithered between neighbours."""
        for y in range(y0, y1):
            t = (y - y0 + .5) / (y1 - y0) * (len(stops) - 1)
            i = min(int(t), len(stops) - 2)
            f = t - i
            for x in range(x0, x1):
                self.px(x, y, stops[i + 1] if f > BAYER[y % 4, x % 4] else stops[i])

    def text(self, s, x, y, c):
        font = ImageFont.truetype(str(FONT), 8)
        m = Image.new("L", (W, 12), 0)
        md = ImageDraw.Draw(m)
        md.fontmode = "1"
        md.text((0, 0), s, font=font, fill=255)
        a = np.asarray(m) > 127
        for yy, xx in zip(*np.nonzero(a)):
            self.px(x + xx, y + yy, c)

    # --- the parts every plate shares
    def finish(self, name):
        self.rect(0, SH, W, BAND, "ink0")
        self.line((1, SH), (W - 2, SH), "brown")
        self.rect(4, SH + 5, 3, 3, "sun")
        self.text(name, 10, SH + 1, "text")
        self.frame(0, 0, W, H, "ink0")
        return np.asarray(self.im).copy()


# ---------------------------------------------------------------- echo-lab

def echo_lab():
    """A street seen from above. Sound from a busker reaches a listener directly and by bouncing
    between the two building fronts. Paths are found with image sources, as echo-lab does, and a
    path is kept only if every bounce lands on a wall rather than in an alley."""
    p = Plate()
    top, bot = 22, 54                       # the two building fronts (y of the wall line)
    p.rect(0, 0, W, SH, "sand")
    p.rect(0, top + 1, W, bot - top - 1, "ink")
    for x in range(0, W, 8):                # lane markings
        p.rect(x + 2, (top + bot) // 2, 4, 1, "brown")
    rnd = random.Random(3)

    def row(y0, y1, face, gaps):
        walls = []
        x = 1
        for g in gaps + [W - 1]:
            if g > x:
                walls.append((x, g))
                shade = rnd.choice(["plum", "plum2", "violet"])
                p.rect(x, y0, g - x, y1 - y0 + 1, shade)
                p.line((x, face), (g - 1, face), "rose")
                for _ in range(max(1, (g - x) // 12)):   # things on the roofs
                    rx = rnd.randrange(x + 2, max(x + 3, g - 5))
                    ry = rnd.randrange(min(y0, y1) + 3, max(y0, y1) - 3)
                    p.rect(rx, ry, 3, 2, "mauve")
            x = g + 3
        return walls

    walls_top = row(1, top, top, [30, 58, 97])
    walls_bot = row(bot, SH - 1, bot, [20, 47, 80, 106])

    def on_wall(x, walls):
        return any(a + .5 <= x <= b - 1.5 for a, b in walls)

    S, L = (16.5, 44.5), (114.5, 31.5)
    lines = {"top": (top + .5, walls_top), "bot": (bot - .5, walls_bot)}

    def mirror(pt, wall):
        y = lines[wall][0]
        return (pt[0], 2 * y - pt[1])

    def path(seq):
        imgs = [S]
        for w in seq:
            imgs.append(mirror(imgs[-1], w))
        pts = [L]
        for k in range(len(seq), 0, -1):
            a, b = pts[-1], imgs[k]
            y = lines[seq[k - 1]][0]
            t = (y - a[1]) / (b[1] - a[1])
            hit = (a[0] + (b[0] - a[0]) * t, y)
            if not on_wall(hit[0], lines[seq[k - 1]][1]):
                return None
            pts.append(hit)
        pts.append(S)
        return pts[::-1]

    colour = {3: "sundeep", 2: "sun", 1: "yellow", 0: "text"}
    seqs = [["top", "bot", "top"], ["bot", "top", "bot"], ["top", "bot"], ["bot", "top"],
            ["top"], ["bot"], []]
    for seq in seqs:
        pts = path(seq)
        if pts:
            for a, b in zip(pts, pts[1:]):
                p.line(a, b, colour[len(seq)])
            for q in pts[1:-1]:
                p.px(round(q[0]), round(q[1]), "pale")
    # busker and listener
    p.disc(S[0], S[1], 3.2, "ink0")
    p.disc(S[0], S[1], 2.2, "sun")
    p.px(int(S[0]), int(S[1]), "pale")
    p.disc(L[0], L[1], 3.2, "ink0")
    p.disc(L[0], L[1], 2.2, "text")
    return p.finish("echo-lab")


# ---------------------------------------------------------------- umbra

def umbra():
    """The sun climbing a dusk sky, five times, with the moon sliding across it: a bite, a
    crescent, totality with its corona, then the same on the other side."""
    p = Plate()
    p.vgrad(0, SH, ["night", "dusk", "plum", "rose", "coral"])
    r, rm = 9.0, 9.6
    sun_ramp = [(.35, "pale"), (.6, "amber"), (.85, "sun"), (9, "sundeep")]
    xs = [22, 44, 66, 88, 110]
    for i, cx in enumerate(xs):
        cy = 52 - i * 9 + (2 if i in (0, 4) else 0) - (0 if i != 2 else 1)
        off = (2 - i) * 5.5                  # moon position relative to the sun
        mx, my = cx - off, cy - off * .3
        for y in range(int(cy - r - 12), int(cy + r + 13)):
            for x in range(int(cx - r - 13), int(cx + r + 14)):
                d = math.hypot(x + .5 - cx, y + .5 - cy)
                dm = math.hypot(x + .5 - mx, y + .5 - my)
                if i == 2:
                    if dm <= rm:
                        p.px(x, y, "ink0")
                    elif dm <= rm + 1:
                        p.px(x, y, "pale")
                    elif dm <= rm + 4.5:
                        k = 1 - (dm - rm - 1) / 3.5
                        ang = math.atan2(y + .5 - my, x + .5 - mx)
                        k *= .75 + .25 * math.cos(4 * ang)
                        if k * .9 > BAYER[y % 4, x % 4]:
                            p.px(x, y, "text" if k > .55 else "cream")
                elif dm <= rm:
                    p.px(x, y, "ink0" if dm <= rm - 1 else "ink2")
                elif d <= r:
                    for edge, c in sun_ramp:
                        if d / r <= edge:
                            p.px(x, y, c)
                            break
    # hills
    for x in range(W):
        h = 6 + 2.2 * math.sin(x * .07 + 1) + 1.4 * math.sin(x * .19)
        p.rect(x, SH - round(h), 1, round(h), "ink0")
    for x, y in ((8, 6), (29, 12), (55, 4), (78, 9), (101, 5), (47, 17), (88, 3), (17, 24)):
        p.px(x, y, "muted")
    return p.finish("umbra")


# ---------------------------------------------------------------- everything-is-fine

def everything_is_fine():
    """Five Raft nodes in a ring, talking. One has crashed and is crossed out; the leader wears
    a crown; heartbeats travel along the links that still work."""
    p = Plate()
    p.rect(0, 0, W, SH, "night")
    for y in range(3, SH, 6):
        for x in range(3, W, 6):
            p.px(x, y, "dusk2")
    cx, cy = 66, 39
    nodes = []
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5
        nodes.append((round(cx + 40 * math.cos(a)), round(cy + 26 * math.sin(a))))
    dead, leader = 3, 0
    for i in range(5):
        for j in range(i + 1, 5):
            a, b = nodes[i], nodes[j]
            if dead in (i, j):
                # a cut link: only the stub nearest the live node
                live, gone = (a, b) if j == dead else (b, a)
                end = (live[0] + (gone[0] - live[0]) * .35, live[1] + (gone[1] - live[1]) * .35)
                p.dotted(live, end, "plum3", 1, 2)
            else:
                p.dotted(a, b, "gold" if leader in (i, j) else "plum3", 2, 1)
    # heartbeats on the leader's links
    for j, t in ((1, .55), (2, .4), (4, .62)):
        a, b = nodes[leader], nodes[j]
        p.rect(round(a[0] + (b[0] - a[0]) * t) - 1, round(a[1] + (b[1] - a[1]) * t) - 1, 2, 2, "yellow")
    for k, (x, y) in enumerate(nodes):
        x0, y0 = x - 7, y - 6
        if k == dead:
            p.rect(x0, y0, 14, 12, "ink0")
            p.frame(x0, y0, 14, 12, "grey2")
            for s in range(-1, 1):
                p.line((x0 - 2, y0 - 2 + s + 1), (x0 + 15, y0 + 13 + s + 1), "red")
                p.line((x0 + 15, y0 - 2 + s + 1), (x0 - 2, y0 + 13 + s + 1), "red")
            continue
        p.rect(x0, y0, 14, 12, "plum2")
        p.frame(x0, y0, 14, 12, "gold" if k == leader else "rose")
        for r in range(3):
            p.rect(x0 + 3, y0 + 3 + r * 2, 6, 1, "plum3")
            p.px(x0 + 10, y0 + 3 + r * 2, "yellow" if (k + r) % 2 == 0 else "rust")
        # the corners of each box are stepped like the plates
        for qx, qy in ((x0, y0), (x0 + 13, y0), (x0, y0 + 11), (x0 + 13, y0 + 11)):
            p.px(qx, qy, "night")
    # the leader's crown
    x, y = nodes[leader]
    for dx, h in ((-4, 3), (-2, 2), (0, 4), (2, 2), (4, 3)):
        p.rect(x + dx, y - 8 - h, 1, h, "yellow")
    p.rect(x - 4, y - 9, 9, 2, "yellow")
    return p.finish("everything-is-fine")


# ---------------------------------------------------------------- missed-it

def missed_it():
    """A rider at the stop under the station clock, a minute too late. The bus is already
    pulling away."""
    p = Plate()
    p.vgrad(0, 50, ["plum", "rose", "coral", "peach", "apricot"])
    rnd = random.Random(9)
    x = 0
    while x < W:                          # a far block of buildings
        w, h = rnd.randrange(8, 18), rnd.randrange(8, 22)
        p.rect(x, 50 - h, w, h, rnd.choice(["violet", "plum2"]))
        for wy in range(50 - h + 3, 48, 4):
            for wx in range(x + 2, x + w - 2, 4):
                if rnd.random() < .3:
                    p.px(wx, wy, "yellow")
        x += w
    p.rect(0, 50, W, 4, "grey2")          # kerb and pavement
    p.rect(0, 50, W, 1, "stone")
    p.rect(0, 54, W, SH - 54, "ink")      # road
    for x in range(4, W, 12):
        p.rect(x, 64, 6, 1, "gold")
    # the bus, leaving to the right
    bx, by = 74, 37
    p.rect(bx, by + 1, 52, 19, "sun")
    p.rect(bx + 1, by, 50, 1, "sun")
    p.rect(bx, by + 15, 52, 2, "sundeep")
    p.rect(bx + 1, by + 1, 50, 1, "amber")
    for k in range(6):
        p.rect(bx + 4 + k * 8, by + 4, 6, 7, "dusk")
        p.px(bx + 4 + k * 8, by + 4, "dusk2")
    p.rect(bx + 46, by + 4, 5, 10, "dusk")    # front door/windscreen
    p.rect(bx + 50, by + 13, 2, 2, "pale")    # headlight
    p.rect(bx, by + 12, 1, 3, "red")          # tail light
    for wx in (bx + 10, bx + 41):
        p.disc(wx, by + 20, 3.6, "ink0")
        p.disc(wx, by + 20, 1.5, "grey")
    for y, x0, ln in ((by + 5, 52, 14), (by + 10, 46, 20), (by + 15, 56, 12)):
        p.line((x0, y), (x0 + ln, y), "muted")
    # the stop and the rider
    p.rect(20, 18, 1, 33, "stone")
    p.rect(16, 18, 9, 7, "gold")
    p.rect(17, 19, 7, 5, "ink2")
    p.rect(18, 20, 5, 3, "gold")
    p.rect(19, 21, 3, 1, "ink2")
    rx, ry = 29, 38                     # rider, arms up
    p.disc(rx + 1.5, ry + 1.5, 2, "ink0")
    p.rect(rx, ry + 4, 4, 6, "ink0")
    p.rect(rx, ry + 10, 1, 3, "ink0")
    p.rect(rx + 3, ry + 10, 1, 3, "ink0")
    p.line((rx - 1, ry + 4), (rx - 3, ry), "ink0")
    p.line((rx + 4, ry + 4), (rx + 6, ry), "ink0")
    # the clock: 10:17
    cx, cy, r = 45.5, 16.5, 11
    p.disc(cx, cy, r + 1, "ink0")
    p.disc(cx, cy, r, "gold")
    p.disc(cx, cy, r - 1.5, "text")
    for k in range(12):
        a = k * math.pi / 6
        ln = 2 if k % 3 == 0 else 1
        for s in range(ln):
            p.px(round(cx - .5 + (r - 2.5 - s) * math.sin(a)), round(cy - .5 - (r - 2.5 - s) * math.cos(a)), "ink")
    hour = (10 + 17 / 60) * math.pi / 6
    minute = 17 * math.pi / 30
    p.line((cx - .5, cy - .5), (cx - .5 + 5 * math.sin(hour), cy - .5 - 5 * math.cos(hour)), "ink")
    p.line((cx - .5, cy - .5), (cx - .5 + 8 * math.sin(minute), cy - .5 - 8 * math.cos(minute)), "sundeep")
    p.px(int(cx), int(cy), "ink")
    p.rect(int(cx), int(cy + r + 1), 1, 50 - int(cy + r + 1), "grey2")
    return p.finish("missed-it")


# ---------------------------------------------------------------- caustics

def saturn_mask(w, h):
    """The picture the slab is designed for: a little Saturn, as brightness 0..1."""
    m = np.zeros((h, w))
    cx, cy = w / 2, h / 2
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - cx, y + .5 - cy
            if dx * dx + dy * dy <= 7.2 ** 2:
                m[y, x] = .85 if dx + dy < 2 else .6
            u = dx * math.cos(.35) + dy * math.sin(.35)
            v = -dx * math.sin(.35) + dy * math.cos(.35)
            e = (u / 11.5) ** 2 + (v / 3.4) ** 2
            if 0.62 <= e <= 1.0 and not (v < 0 and dx * dx + dy * dy <= 7.2 ** 2):
                m[y, x] = 1.0
    return m


def caustics():
    """Parallel sunlight goes through a clear slab with a wavy back face and lands on a wall as
    a picture. Each ray's landing height comes from matching the cumulative brightness of the
    even light leaving the slab to that of the picture's rows (optimal transport in 1D)."""
    p = Plate()
    p.vgrad(0, SH, ["night", "dusk", "violet", "plum"])
    # the wall with the picture
    wx, wy, ww, wh = 98, 6, 30, 62
    p.rect(wx, wy, ww, wh, "ink")
    pic = saturn_mask(ww - 4, wh - 30)
    py0 = wy + 15
    # 1D transport: rows of the picture, weighted by brightness
    rows = pic.sum(axis=1)
    cdf = np.concatenate([[0], np.cumsum(rows)]) / rows.sum()
    n = 15
    y_in = [9 + i * 4 for i in range(n)]
    targets = []
    for i in range(n):
        q = (i + .5) / n
        k = int(np.searchsorted(cdf, q)) - 1
        f = (q - cdf[k]) / max(cdf[k + 1] - cdf[k], 1e-9)
        targets.append(py0 + k + f)
    # the slab
    sx = 34
    for y in range(4, 70):
        bump = round(1.6 * math.sin((y - 4) * .45) + .8 * math.sin((y - 4) * .17 + 1))
        p.rect(sx, y, 6 + bump, 1, "plum3")
        p.px(sx, y, "stone")
        p.px(sx + 5 + bump, y, "muted")
    p.rect(sx, 4, 6, 1, "muted")
    p.rect(sx, 69, 6, 1, "muted")
    # the rays: in level from the left, bent by the slab, ending where they light the picture
    for yi, yt in zip(y_in, targets):
        p.line((2, yi), (sx - 1, yi), "yellow")
        p.line((sx + 1, yi), (sx + 4, yi), "pale")
        row = pic[min(int(yt - py0), pic.shape[0] - 1)]
        lit = np.nonzero(row)[0]
        p.line((sx + 8, yi), (wx + 2 + lit[0], yt), "amber")
    for y in range(pic.shape[0]):
        for x in range(pic.shape[1]):
            v = pic[y, x]
            if v > 0:
                p.px(wx + 2 + x, py0 + y, "pale" if v >= 1 else "yellow" if v > .7 else "amber")
    return p.finish("caustics")


# ---------------------------------------------------------------- deja-view

def tiny_photo():
    """A 50 x 38 holiday photo: sun over the sea and a palm."""
    q = Plate()
    q.vgrad(0, 24, ["plum", "rose2", "peach", "apricot"], 0, 50)
    q.disc(30, 19, 7, "amber")
    q.disc(30, 18, 5, "pale")
    q.rect(0, 24, 50, 14, "violet")
    q.rect(0, 24, 50, 1, "cream")
    for y, x0, ln in ((26, 26, 8), (28, 24, 11), (31, 27, 6), (34, 25, 9)):
        q.rect(x0, y, ln, 1, "apricot")
    q.rect(0, 35, 50, 3, "brown")
    # palm
    for i in range(20):
        q.px(11 + i // 5, 35 - i, "ink0")
        q.px(12 + i // 5, 35 - i, "ink0")
    tx, ty = 15, 15
    for dx, dy in ((-9, 4), (-7, 1), (-4, -2), (4, -2), (7, 1), (9, 4), (0, -4)):
        q.line((tx, ty), (tx + dx, ty + dy), "ink0")
        q.line((tx, ty + 1), (tx + dx, ty + dy + 1), "ink0")
    return np.asarray(q.im)[:38, :50].copy()


def deja_view():
    """One photo, and a crop of it blown up. The crop is outlined on the original and the
    matching corners are joined, the way deja-view draws a match."""
    p = Plate()
    p.rect(0, 0, W, SH, "sand")
    rnd = random.Random(4)
    for _ in range(60):
        p.px(rnd.randrange(W), rnd.randrange(SH), "brown")
    photo = tiny_photo()
    ox, oy = 8, 20
    cx0, cy0, cw, chh = 10, 7, 22, 16    # the crop, in photo pixels
    k = 2
    tx, ty = 78, 21
    # shadows and white borders
    for (x, y, w, h) in ((ox, oy, 50, 38), (tx, ty, cw * k, chh * k)):
        p.rect(x - 1, y - 1, w + 2, h + 2, "text")
        p.rect(x + w + 1, y + 1, 2, h + 1, "ink0")
        p.rect(x + 1, y + h + 1, w + 2, 2, "ink0")
    # matched corners, joined behind both pictures
    a = [(ox + cx0, oy + cy0), (ox + cx0 + cw - 1, oy + cy0), (ox + cx0, oy + cy0 + chh - 1),
         (ox + cx0 + cw - 1, oy + cy0 + chh - 1)]
    b = [(tx, ty), (tx + cw * k - 1, ty), (tx, ty + chh * k - 1), (tx + cw * k - 1, ty + chh * k - 1)]
    for (x0, y0), (x1, y1) in zip(a, b):
        p.dotted((x0, y0), (x1, y1), "pink", 2, 2)
    for y in range(38):
        for x in range(50):
            p.im.putpixel((ox + x, oy + y), tuple(int(v) for v in photo[y, x]))
    crop = photo[cy0:cy0 + chh, cx0:cx0 + cw]
    for y in range(chh * k):
        for x in range(cw * k):
            p.im.putpixel((tx + x, ty + y), tuple(int(v) for v in crop[y // k, x // k]))
    # dashed outline of the crop on the original
    x0, y0, x1, y1 = a[0][0] - 1, a[0][1] - 1, a[3][0] + 1, a[3][1] + 1
    border = ([(x, y0) for x in range(x0, x1 + 1)] + [(x1, y) for y in range(y0 + 1, y1 + 1)]
              + [(x, y1) for x in range(x1 - 1, x0 - 1, -1)] + [(x0, y) for y in range(y1 - 1, y0, -1)])
    for i, (x, y) in enumerate(border):
        p.px(x, y, "sun" if i % 4 < 3 else "ink0")
    for x, y in ((tx - 1, ty - 1), (tx + cw * k, ty - 1), (tx - 1, ty + chh * k), (tx + cw * k, ty + chh * k)):
        p.px(x, y, "sun")
    return p.finish("deja-view")


# ---------------------------------------------------------------- output

def stepped(art):
    """Clear a two-step stair from each corner, like the site's cards. Binary alpha only."""
    h, w, _ = art.shape
    a = np.full((h, w), 255, dtype=np.uint8)
    for cy in (0, h - 1):
        for cx in (0, w - 1):
            sy, sx = (1 if cy == 0 else -1), (1 if cx == 0 else -1)
            a[cy, cx] = a[cy, cx + sx] = a[cy + sy, cx] = 0
    return np.dstack([art, a])


def png(art):
    rgba = stepped(art.astype(np.uint8))
    big = Image.fromarray(rgba, "RGBA").resize((W * UP, H * UP), Image.NEAREST)
    buf = io.BytesIO()
    big.save(buf, "PNG", optimize=True)
    return buf.getvalue()


def same_pixels(a, b):
    x = np.asarray(Image.open(io.BytesIO(a)).convert("RGBA"))
    y = np.asarray(Image.open(io.BytesIO(b)).convert("RGBA"))
    return x.shape == y.shape and bool((x == y).all())


PLATES = {
    "img/plate-echo-lab.png": echo_lab,
    "img/plate-umbra.png": umbra,
    "img/plate-everything-is-fine.png": everything_is_fine,
    "img/plate-missed-it.png": missed_it,
    "img/plate-caustics.png": caustics,
    "img/plate-deja-view.png": deja_view,
}


def main():
    global FONT
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="fail if a committed plate differs")
    ap.add_argument("--font", type=Path, help="path to galmuri7-latin.woff2")
    ap.add_argument("--sheet", type=Path, help="also write all plates on one sheet, for looking at")
    args = ap.parse_args()
    if args.font:
        FONT = args.font
    bad, arts = [], []
    for name, draw in PLATES.items():
        art = draw()
        arts.append(art)
        data = png(art)
        path = ROOT / name
        if args.check:
            # compare pixels, not bytes, so metadata added on the way (or a different zlib)
            # doesn't count as a change
            if not path.exists() or not same_pixels(path.read_bytes(), data):
                bad.append(name)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            print(f"{name}: {len(data) // 1024} KB")
    if args.sheet:
        sheet = np.full((H * 2 + 6, W * 3 + 8, 3), 13, dtype=np.uint8)
        for i, art in enumerate(arts):
            y, x = (i // 3) * (H + 2) + 2, (i % 3) * (W + 2) + 2
            sheet[y:y + H, x:x + W] = art
        Image.fromarray(sheet).resize((sheet.shape[1] * 3, sheet.shape[0] * 3), Image.NEAREST).save(args.sheet)
    if bad:
        print("out of date: " + ", ".join(bad) + " (run python3 scripts/plates.py)")
        sys.exit(1)


if __name__ == "__main__":
    main()
