"""Draws the picture at the top of my GitHub profile: a beach at sunset with my name in the
sun. Same palette, font and pixel size as alengeorge.me.

    python3 scripts/draw.py            # writes img/sunset.png
    python3 scripts/draw.py --check    # fails if the committed picture differs

Each picture is drawn smooth at 8x, shrunk to art size, snapped to a 36-colour palette with
a 4x4 ordered dither, then blown up 4x with nearest neighbour. The README shows it at half
that width, so on screen one art pixel is 2x2 CSS pixels, like the site.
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

# The site's palette. Everything smooth gets snapped to these.
PALETTE = """
1e0e0d 2b1514 3a1c1f 4a241d 5e2d26 6a3328 2a1838 3a2147 4b2a52 6e3554 8c4060 7e3a5c
9a4a6a b85a66 c4566a d96a5e e98a6a f08a5d f0561c ff8a2a ffab3f ffb76b ffcf8a ffd36b
ffe9b0 fff4e6 e9e1d4 c9b7a6 8a7068 6d5a54 f58bbd ffd6ea c44a3a d9a066 f2b06b a85a4a
""".split()
PAL = np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in PALETTE], dtype=np.float64)
BAYER = (np.array([0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5]).reshape(4, 4) / 16 - 0.47)

INK = (30, 14, 13)
INK2 = (43, 21, 20)
SS = 8          # supersampling: smooth drawing happens at 8 px per art pixel
UP = 4          # the PNG holds each art pixel as 4x4


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ramp(stops, t):
    """Colour at t along [(pos, '#rrggbb'), ...]."""
    t = min(max(t, stops[0][0]), stops[-1][0])
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if t <= p1:
            f = 0 if p1 == p0 else (t - p0) / (p1 - p0)
            a, b = hexrgb(c0), hexrgb(c1)
            return tuple(a[i] + (b[i] - a[i]) * f for i in range(3))
    return hexrgb(stops[-1][1])


def snap(rgb, strength=22):
    """Ordered dither to the palette. rgb is float (h, w, 3). Returns uint8 (h, w, 3)."""
    h, w, _ = rgb.shape
    off = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w, None] * strength
    x = np.clip(rgb + off, 0, 255)
    x = (np.floor(x / 8) * 8 + 4)  # same 5-bit bucketing as the site
    d = (2 * (x[:, :, None, 0] - PAL[None, None, :, 0]) ** 2
         + 4 * (x[:, :, None, 1] - PAL[None, None, :, 1]) ** 2
         + 3 * (x[:, :, None, 2] - PAL[None, None, :, 2]) ** 2)
    return PAL[d.argmin(axis=2)].astype(np.uint8)


class Layer:
    """An RGBA drawing surface in art-pixel coordinates, stored at SS x resolution."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def s(self, v):
        return v * SS

    def line(self, pts, col, width):
        p = [(self.s(x), self.s(y)) for x, y in pts]
        wpx = max(1, round(self.s(width)))
        self.d.line(p, fill=col, width=wpx, joint="curve")
        r = wpx / 2
        for x, y in (p[0], p[-1]):
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=col)

    def poly(self, pts, col):
        self.d.polygon([(self.s(x), self.s(y)) for x, y in pts], fill=col)

    def disc(self, x, y, r, col):
        self.d.ellipse([self.s(x - r), self.s(y - r), self.s(x + r), self.s(y + r)], fill=col)

    def rect(self, x, y, w, h, col):
        self.d.rectangle([self.s(x), self.s(y), self.s(x + w) - 1, self.s(y + h) - 1], fill=col)

    def crisp(self, cut=0.4):
        """Shrink to art size as a hard-edged silhouette, the way pixel art is drawn by hand."""
        rgb, cov = self.small()
        return rgb, (cov >= cut).astype(np.float64)

    def small(self):
        """Shrink to art size, keeping colour weighted by coverage."""
        a = np.asarray(self.im, dtype=np.float64)
        h, w = self.h, self.w
        a = a.reshape(h, SS, w, SS, 4)
        alpha = a[..., 3]
        cov = alpha.mean(axis=(1, 3)) / 255
        rgb = (a[..., :3] * alpha[..., None]).sum(axis=(1, 3))
        tot = alpha.sum(axis=(1, 3))[..., None]
        rgb = np.where(tot > 0, rgb / np.maximum(tot, 1), 0)
        return rgb, cov


def quad(p0, c, p1, n=24):
    out = []
    for i in range(n + 1):
        q = i / n
        a, b, cc = (1 - q) ** 2, 2 * (1 - q) * q, q * q
        out.append((a * p0[0] + b * c[0] + cc * p1[0], a * p0[1] + b * c[1] + cc * p1[1]))
    return out


def over(base, rgb, cov, alpha=1.0):
    k = (cov * alpha)[..., None]
    return base * (1 - k) + rgb * k


# ---------------------------------------------------------------- the sunset

W, H = 400, 150          # art pixels; shown at 800 x 300 CSS px
HZ = 84                  # horizon, 56% down as on the site
SHORE = 127              # where the sea meets the sand, 85% down
SUN_D = 93               # 62% of the height
SUN_R = SUN_D / 2
SUN_X = W / 2
SUN_Y = HZ - 0.16 * SUN_D
U = 0.175                # site units per art pixel at this size


def palm(L, x0, y0, x1, y1, w, f, tilt, seed, col=INK + (255,)):
    cx, cy = (x0 + x1) / 2 + (x1 - x0) * 0.35, (y0 + y1) / 2
    pts = quad((x0, y0), (cx, cy), (x1, y1), 30)
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        ww = w * (1 - 0.55 * i / (len(pts) - 1)) / 2
        left.append((x + nx * ww, y + ny * ww))
        right.append((x - nx * ww, y - ny * ww))
    L.poly(left + right[::-1], col)
    L.disc(x1, y1 + w * 0.2, w * 0.3, col)
    rnd = random.Random(seed)
    fronds = 9
    for k in range(fronds):
        ang = -math.pi / 2 + (k / (fronds - 1) - 0.5) * math.pi * 1.9 + tilt
        ln = f * (0.75 + 0.25 * math.sin(k * 2.3 + seed))
        droop = 0.55 + 0.3 * abs(math.cos(ang))
        ex = x1 + math.cos(ang) * ln
        ey = y1 + math.sin(ang) * ln * 0.55 + ln * droop * 0.5
        mx = x1 + math.cos(ang) * ln * 0.55
        my = y1 + math.sin(ang) * ln * 0.55 - ln * 0.08
        rib = quad((x1, y1), (mx, my), (ex, ey), 16)
        L.line(rib, col, max(1.0, w * 0.2))
        for i in range(1, 15):
            x, y = rib[i]
            a, b = rib[i - 1], rib[i + 1]
            dx, dy = b[0] - a[0], b[1] - a[1]
            d = math.hypot(dx, dy) or 1
            ux, uy = dx / d, dy / d
            nx, ny = -uy, ux
            ll = ln * 0.2 * (1 - i / 16 * 0.6) * (0.9 + 0.2 * rnd.random())
            for sgn in (1, -1):
                L.line([(x, y), (x + (sgn * nx - ux * 0.6) * ll, y + (sgn * ny - uy * 0.6) * ll + ll * 0.35)],
                       col, 0.75)


def fishing_net(L, px, yw, k, col, lw=1.0, cloth=True):
    """A cantilevered shore net: deck on posts, an A-frame, a long beam, crossed spars, the net."""
    a = 0.28
    P = (px, yw - 92 * k)
    S = (P[0] - 270 * k * math.cos(a), P[1] - 270 * k * math.sin(a))
    Q = (P[0] + 95 * k * math.cos(a), P[1] + 95 * k * math.sin(a))
    rot = a * 0.5
    cr, sr = math.cos(rot), math.sin(rot)
    sp, dp = 110 * k, 46 * k
    TL = (S[0] - sp * cr - dp * sr, S[1] - sp * sr + dp * cr)
    TR = (S[0] + sp * cr - dp * sr, S[1] + sp * sr + dp * cr)
    deck = yw - 58 * k
    for i in range(-3, 5):
        x = P[0] + i * 22 * k
        L.line([(x, deck), (x + (i % 2) * 3 * k, yw + 8 * k)], col, max(0.6, 5 * k * lw))
    L.rect(P[0] - 75 * k, deck - 5 * k, 175 * k, 7 * k, col)
    L.line([(P[0] - 18 * k, deck), P, (P[0] + 18 * k, deck)], col, max(0.6, 6 * k * lw))
    L.line([Q, S], col, max(0.8, 8 * k * lw))
    for T in (TL, TR):
        L.line([T, (S[0] + (S[0] - T[0]) * 0.35, S[1] + (S[1] - T[1]) * 0.35)], col, max(0.6, 4.5 * k * lw))
    top = (P[0] + (S[0] - P[0]) * 0.45, P[1] + (S[1] - P[1]) * 0.45 - 30 * k)
    thin = max(0.55, 1.2 * k * lw)
    L.line([P, top, S], col, thin)
    L.line([top, TL], col, thin)
    L.line([top, TR], col, thin)
    for f, ln in ((0.35, 40), (0.55, 62), (0.72, 30), (0.9, 52), (1.0, 74)):
        x, y = P[0] + (Q[0] - P[0]) * f, P[1] + (Q[1] - P[1]) * f
        L.line([(x, y), (x, y + ln * k)], col, thin)
        L.disc(x, y + ln * k + 5 * k, 6.5 * k, col)
    if cloth:
        half = (TR[0] - TL[0]) / 2
        for r in range(5):
            sag = half * (0.3 + r * 0.22)
            L.line(quad(TL, (S[0], TL[1] + sag * 2), TR), col, thin)
        for c in range(1, 6):
            f = c / 6
            x0 = TL[0] + (TR[0] - TL[0]) * f
            y0 = TL[1] + (TR[1] - TL[1]) * f
            sag = half * 1.18 * math.sin(math.pi * f)
            L.line([(x0, y0), (x0, y0 + sag)], col, thin)


def bird(L, x, y, s, col):
    L.line(quad((x - s, y - s * .15), (x - s * .45, y - s * .45), (x, y), 8), col, max(0.55, s * .18))
    L.line(quad((x, y), (x + s * .45, y - s * .45), (x + s, y - s * .15), 8), col, max(0.55, s * .18))


def letter(word, scale):
    """1-bit mask of a word in Galmuri7 at 8 px, each glyph pixel scale x scale art pixels."""
    font = ImageFont.truetype(str(FONT), 8)
    left, top, right, bottom = font.getbbox(word)
    im = Image.new("L", (right + 1, 10), 0)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    d.text((0, 0), word, font=font, fill=255)
    m = np.asarray(im) > 127
    ys, xs = np.nonzero(m)
    m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return np.kron(m, np.ones((scale, scale), dtype=bool))


def stamp(img, mask, x, y, col, shadow):
    h, w = mask.shape
    sh = np.zeros_like(img[..., 0], dtype=bool)
    sh[y + 1:y + 1 + h, x + 1:x + 1 + w] |= mask
    img[sh] = shadow
    fg = np.zeros_like(sh)
    fg[y:y + h, x:x + w] |= mask
    img[fg] = col


def sunset():
    rows = np.arange(H)[:, None] + 0.5
    cols = np.arange(W)[None, :] + 0.5
    img = np.zeros((H, W, 3))

    sky = [(0, "#6a2f52"), (.32, "#b44f68"), (.70, "#f08a5d"), (.93, "#ffb76b"), (1, "#ffcf8a")]
    for y in range(HZ):
        img[y, :] = ramp(sky, (y + .5) / HZ)
    rnd = random.Random(7)
    for i in range(7):
        y = round(HZ * (.18 + i * .1) * .82)
        x0, ln = rnd.random() * W, (.12 + rnd.random() * .22) * W
        th = 1 + (i % 3 == 0)
        c = hexrgb(["#9a4a6a", "#d96a5e", "#ffb76b"][0 if i < 3 else 1 if i < 5 else 2])
        for x in range(int(x0), int(x0 + ln)):
            if abs(x - SUN_X) > SUN_R * 1.15 or y > SUN_Y + 4:
                img[y:y + th, x % W] = c

    # halo and disc, only above the water
    d = np.hypot(cols - SUN_X, rows - SUN_Y)
    above = rows < HZ
    halo = np.clip(1 - (d - .9 * SUN_R) / (SUN_R), 0, 1) * .55 * (d > .9 * SUN_R) * above
    img = over(img, np.array([255, 190, 110]), halo)
    dc = np.hypot(cols - SUN_X, rows - (SUN_Y - .15 * SUN_R)) / SUN_R
    sun = [(0, "#ffe9b0"), (.45, "#ffab3f"), (.75, "#ff8a2a"), (1, "#f0561c")]
    inside = (d <= SUN_R) & above
    for y, x in zip(*np.nonzero(inside)):
        img[y, x] = ramp(sun, min(1, dc[y, x] / 1.15))

    sea = [(0, "#e98a6a"), (.12, "#b85a66"), (.45, "#6e3554"), (1, "#3a2147")]
    for y in range(HZ, SHORE):
        img[y, :] = ramp(sea, (y - HZ + .5) / (SHORE - HZ))
    glow_d = np.hypot((cols - SUN_X) * .55, (rows - HZ) * 2.2)
    glow = np.clip(1 - glow_d / (1.8 * SUN_R), 0, 1) ** 1.4 * .55 * (rows >= HZ) * (rows < SHORE)
    img = over(img, np.array([255, 190, 110]), glow)
    sand = [(0, "#6a3328"), (.25, "#4a241d"), (1, "#2b1712")]
    for y in range(SHORE, H):
        img[y, :] = ramp(sand, (y - SHORE + .5) / (H - SHORE))

    # glitter under the sun: short broken strokes, wider and sparser toward the shore
    rnd = random.Random(11)
    for _ in range(170):
        yf = rnd.random() ** 1.7
        y = int(HZ + 1 + yf * (SHORE - HZ - 3))
        spread = SUN_R * (.35 + .9 * yf)
        x = int(SUN_X + (rnd.random() * 2 - 1) * spread)
        ln = int(2 + rnd.random() * 6 * (1 - yf * .5))
        g = 200 + int(40 * (1 - yf))
        img[y, max(0, x):min(W, x + ln)] = over(img[y, max(0, x):min(W, x + ln)], np.array([255, g, 150]),
                                               np.full((min(W, x + ln) - max(0, x),), .8))
    for _ in range(34):
        yf = rnd.random() ** 1.4
        y = int(HZ + 2 + yf * (SHORE - HZ - 4))
        x = int(rnd.random() * W)
        ln = int((.05 + rnd.random() * .2) * W)
        seg = img[y, x:min(W, x + ln)]
        img[y, x:min(W, x + ln)] = over(seg, np.array([255, 205, 175]), np.full((len(seg),), .14))
    img[HZ] = over(img[HZ], np.array([255, 214, 160]), np.full((W,), .7))

    # the last wave on the sand: a broken line of foam over a darker wet strip
    rnd = random.Random(5)
    for x in range(W):
        y = SHORE + round(math.sin(x * .045) * 1.2 + math.sin(x * .013 + 1) * .8)
        img[y + 1:y + 3, x] = over(img[y + 1:y + 3, x], np.array([110, 55, 70]), np.full((2,), .5))
        on = math.sin(x * .09) + math.sin(x * .037 + 2) > -.4
        if on:
            img[y, x] = over(img[y, x], np.array([255, 226, 200]), np.array(.35 + .3 * rnd.random()))
        if math.sin(x * .05 + 3) > .3:
            img[y - 3, x] = over(img[y - 3, x], np.array([255, 205, 180]), np.array(.22))

    # far nets in the haze, then the boats' lamps on the horizon
    far = Layer(W, H)
    fishing_net(far, W * .115, HZ + H * .07, U * .42, (44, 18, 26, 255), 1.2)
    fishing_net(far, W * .255, HZ + H * .05, U * .30, (44, 18, 26, 255), 1.2)
    rgb, cov = far.crisp(.3)
    img = over(img, rgb, cov, .78)

    # everything in silhouette
    sil = Layer(W, H)
    fishing_net(sil, W * .935, SHORE - H * .02, U, INK + (255,))
    palm(sil, -W * .01, H, W * .07, HZ - H * .36, 22 * U * 1.3, 190 * U, -.1, 1)
    palm(sil, W * .075, H, W * .115, HZ - H * .14, 16 * U * 1.3, 150 * U, .15, 2)
    palm(sil, W * 1.02, H, W * .975, HZ - H * .3, 20 * U * 1.3, 175 * U, -.1, 3)
    rgb, cov = sil.crisp()
    img = over(img, rgb, cov)

    sky_life = Layer(W, H)
    for cx, cy, sz in ((W * .62, H * .14, 4.2), (W * .68, H * .2, 3.4), (W * .73, H * .12, 3.0), (W * .30, H * .17, 3.2)):
        bird(sky_life, cx, cy, sz, (40, 16, 20, 255))
    rgb, cov = sky_life.small()
    img = over(img, rgb, cov, .8)

    out = snap(img)

    # specks in the sand
    rnd = random.Random(29)
    for _ in range(90):
        y = SHORE + 4 + int(rnd.random() ** .7 * (H - SHORE - 5))
        out[y, rnd.randrange(W)] = hexrgb("#a85a4a" if rnd.random() < .45 else "#6d5a54")

    # boat lamps, a few sparks on the water: single pixels after the snap
    for x in (W * .42, W * .61, W * .86):
        out[HZ - 1, int(x)] = hexrgb("#ffd36b")
    for x, y in ((SUN_X - 9, HZ + 6), (SUN_X + 14, HZ + 11), (SUN_X - 20, HZ + 19)):
        out[int(y), int(x)] = hexrgb("#fff4e6")

    # the name, lettered on the sun like the site: dark ink with a warm 1 px shadow
    ink, shadow = hexrgb("#3a1210"), hexrgb("#ffd27a")
    a, g = letter("Alen", 3), letter("George", 3)
    gap = 3
    top = round(SUN_Y - (a.shape[0] + gap + 21) / 2 - 1)
    stamp(out, a, round(SUN_X - a.shape[1] / 2), top, ink, shadow)
    stamp(out, g, round(SUN_X - g.shape[1] / 2), top + a.shape[0] + gap, ink, shadow)
    return out


# ---------------------------------------------------------------- output

def stepped(art):
    """Clear a two-step stair from each corner, like the site's cards. Binary alpha only."""
    h, w, _ = art.shape
    a = np.full((h, w), 255, dtype=np.uint8)
    for ys, xs in (((0, 1), (0, 2)), ((0, 2), (0, 1))):
        for cy in (0, h):
            for cx in (0, w):
                y0, y1 = (ys[0], ys[1]) if cy == 0 else (h - ys[1], h - ys[0])
                x0, x1 = (xs[0], xs[1]) if cx == 0 else (w - xs[1], w - xs[0])
                a[y0:y1, x0:x1] = 0
    return np.dstack([art, a])


def png(art):
    rgba = stepped(art)
    big = Image.fromarray(rgba, "RGBA").resize((art.shape[1] * UP, art.shape[0] * UP), Image.NEAREST)
    buf = io.BytesIO()
    big.save(buf, "PNG", optimize=True)
    return buf.getvalue()


PICTURES = {"img/sunset.png": sunset}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="fail if a committed picture differs")
    args = ap.parse_args()
    bad = []
    for name, draw in PICTURES.items():
        data = png(draw())
        path = ROOT / name
        if args.check:
            if not path.exists() or path.read_bytes() != data:
                bad.append(name)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            print(f"{name}: {len(data) // 1024} KB")
    if bad:
        print("out of date: " + ", ".join(bad) + " (run python3 scripts/draw.py)")
        sys.exit(1)


if __name__ == "__main__":
    main()
