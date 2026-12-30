"""The Moon's shadow crossing the Earth on 8 April 2024, seen from the Sun.

    python umbra.py ../../umbra ../img      umbra.gif, umbra-phone.gif

Takes umbra's numbers from data/ and the coastline from its repo. The drawing follows globe() in its
scripts/readme_images.py, closer in and in this page's colours.
"""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import gif
from eclipse import elements, hidden, load
from look import AMBER, BONE, MUTED, NIGHT, clock, font, rgb

SEA, LAND, SPACE = np.array([20, 44, 76.0]), np.array([186, 172, 138.0]), np.array(rgb(NIGHT), float)
START, STOP, EVERY = 17.3, 19.85, 2.5 / 60
SHAPES = {
    # size, centre and radius of the globe, where the clock goes
    "umbra": dict(size=(1269, 510), centre=(812, 494), radius=452, clock=(60, 420), type=(64, 26)),
    "umbra-phone": dict(size=(660, 640), centre=(356, 522), radius=430, clock=(36, 68), type=(50, 24)),
}


def coast(repo, step=0.1):
    """Land as a longitude/latitude grid."""
    img = Image.new("L", (int(360 / step), int(180 / step)))
    d = ImageDraw.Draw(img)
    for line in (repo / "assets/ne_110m_land.txt").read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            pts = [tuple(map(float, p.split(","))) for p in line.split()]
            d.polygon([((lo + 180) / step, (90 - la) / step) for lo, la in pts], fill=255)
    return np.asarray(img) > 0


def to_place(e, x, y):
    """Latitude and longitude, in radians, of a point on the side facing the Sun."""
    z = np.sqrt(np.clip(1 - x**2 - y**2, 0, 1))
    sd, cd = math.sin(e["d"]), math.cos(e["d"])
    return np.arcsin(np.clip(y * cd + z * sd, -1, 1)), np.arctan2(x, z * cd - y * sd) - e["mu"]


def to_plane(e, lat, lon):
    h = e["mu"] + lon
    sd, cd = math.sin(e["d"]), math.cos(e["d"])
    x = math.cos(lat) * math.sin(h)
    y = math.sin(lat) * cd - math.cos(lat) * math.cos(h) * sd
    return (x, y) if math.sin(lat) * sd + math.cos(lat) * math.cos(h) * cd > 0 else None


def globe(e, land, trail, size, centre, radius, scale=2):
    w, h = size[0] * scale, size[1] * scale
    (cx, cy), r = (c * scale for c in centre), radius * scale
    px, py = np.meshgrid((np.arange(w) + 0.5 - cx) / r, (cy - np.arange(h) - 0.5) / r)
    rr = px**2 + py**2
    disc = rr < 1
    x, y = px[disc], py[disc]
    z = np.sqrt(1 - x**2 - y**2)
    lat, lon = map(np.degrees, to_place(e, x, y))
    lon = (lon + 180) % 360 - 180
    n = land.shape[0] / 180
    on_land = land[np.clip(((90 - lat) * n).astype(int), 0, land.shape[0] - 1),
                   np.clip(((lon + 180) * n).astype(int), 0, land.shape[1] - 1)]
    colour = np.where(on_land[:, None], LAND, SEA)
    colour *= (0.45 + 0.55 * z)[:, None]
    l1, l2 = e["l1"] - z * e["tan_f1"], e["l2"] - z * e["tan_f2"]
    sun, moon = (l1 + l2) / 2, (l1 - l2) / 2
    colour *= (1 - 0.93 * hidden(moon / sun, np.hypot(e["x"] - x, e["y"] - y) / sun))[:, None]
    img = np.empty((h, w, 3))
    img[:] = SPACE
    img[disc] = colour + SPACE * 0.5
    img = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    at = lambda q: (cx + q[0] * r, cy - q[1] * r)
    line = [at(q) for q in (to_plane(e, *p) for p in trail) if q]
    if len(line) > 1:
        d.line(line, fill=AMBER, width=round(r / 150), joint="curve")
    if e["x"] ** 2 + e["y"] ** 2 < 1:
        # The total shadow is only about 200 km across, so it gets a ring.
        (x, y), k = at((e["x"], e["y"])), r / 42
        d.ellipse((x - k, y - k, x + k, y + k), outline=AMBER, width=round(r / 150))
    return img.resize(size, Image.Resampling.BOX)


def palette():
    """Sea, land and two blends of them for the coast, from dark to bright, plus the line and type."""
    ground = [SPACE * 0.5 + (SEA + (LAND - SEA) * k / 3) * b for k in range(4) for b in np.linspace(0, 1, 50) ** 1.2]
    ink = [gif.blend([(0, NIGHT), (1, c)], 9)[1:] for c in (AMBER, BONE, MUTED)]
    sky = gif.blend([(0, NIGHT), (1, "#26395a")], 6)
    return np.concatenate([np.clip(ground, 0, 255).astype(np.uint8), *ink, sky])


def main():
    repo, out = Path(sys.argv[1]), Path(sys.argv[2])
    table, land = load(), coast(repo)
    fine = [elements(table, h) for h in np.arange(16.5, STOP, 1 / 60)]
    path = [(e["hour"], tuple(map(float, to_place(e, e["x"], e["y"])))) for e in fine if e["x"] ** 2 + e["y"] ** 2 < 1]
    hours = np.arange(START, STOP, EVERY)
    pal = palette()
    for name, s in SHAPES.items():
        shots = []
        for h in hours:
            e = elements(table, h)
            here = tuple(map(float, to_place(e, e["x"], e["y"])))
            img = globe(e, land, [p for t, p in path if t <= h] + [here], s["size"], s["centre"], s["radius"])
            # The film ends on a fade and starts on one.
            k = min(1, (h - START) / EVERY / 4 + 0.2, (hours[-1] - h) / EVERY / 4 + 0.2)
            img = Image.blend(Image.new("RGB", s["size"], NIGHT), img, k)
            d, (x, y), (big, small) = ImageDraw.Draw(img), s["clock"], s["type"]
            minute = round(h * 60)
            clock(d, (x, y), f"{minute // 60}:{minute % 60:02} UT", big)
            d.text((x + 2, y + small * 1.5), "8 April 2024", font=font(small), fill=MUTED, anchor="ls")
            shots.append(np.asarray(img))
        delays = [9] * len(hours)
        opens = int(np.argmin(np.abs(hours - 18.7)))
        shots, delays = shots[opens:] + shots[:opens], delays[opens:] + delays[:opens]
        gif.save(out / f"{name}.gif", gif.quantise(shots, pal), pal, delays, loss=12)
        Image.fromarray(shots[0]).save(out / f"{name}-still.png", optimize=True)
        print(f"{sum(delays) / 100:.1f} s")


if __name__ == "__main__":
    main()
