"""The eclipse of 8 April 2024 from umbra's numbers.

data/2024-04-08.csv holds the Besselian elements for every minute from 16:00 to 22:00 UT, written
by data/elements.rs, which goes in umbra's examples folder:

    cargo run --release --example elements -- tests/data/de421-2017-2030.bsp > 2024-04-08.csv

Run on its own this file prints the contact times for Montreal and Toronto.
"""

import csv
import math
from pathlib import Path

import numpy as np

TABLE = Path(__file__).parent / "data/2024-04-08.csv"
TORONTO = (43.64, -79.39)
MONTREAL = (45.50, -73.57)


def load():
    with open(TABLE) as f:
        rows = list(csv.DictReader(f))
    return {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}


def elements(table, hour):
    """Besselian elements at `hour` UT, between two rows of the table."""
    return {k: float(np.interp(hour, table["hour"], v)) for k, v in table.items()}


def hidden(r, s):
    """Share of the Sun's area (radius 1) behind a Moon of radius r whose centre is s away."""
    r, s = np.broadcast_arrays(np.asarray(r, float), np.asarray(s, float))
    out = np.array(np.where(r >= 1, 1.0, r**2) * (s <= np.abs(r - 1)))
    part = (s < 1 + r) & (s > np.abs(r - 1))
    sp, rp = s[part], r[part]
    a = np.arccos(np.clip((sp**2 + 1 - rp**2) / (2 * sp), -1, 1))
    b = np.arccos(np.clip((sp**2 + rp**2 - 1) / (2 * sp * rp), -1, 1))
    out[part] = (a - np.sin(a) * np.cos(a) + rp**2 * (b - np.sin(b) * np.cos(b))) / np.pi
    return out


def view(e, place):
    """The Sun from one place. Lengths are in Sun radii, x to the west and y up from the horizon."""
    lat, lon = map(math.radians, place)
    f = 1 / 298.257223563
    c = 1 / math.sqrt(math.cos(lat) ** 2 + (1 - f) ** 2 * math.sin(lat) ** 2)
    rs, rc = (1 - f) ** 2 * c * math.sin(lat), c * math.cos(lat)
    h = e["mu"] + lon
    sd, cd = math.sin(e["d"]), math.cos(e["d"])
    xi, eta = rc * math.sin(h), rs * cd - rc * math.cos(h) * sd
    zeta = rs * sd + rc * math.cos(h) * cd
    u, v = e["x"] - xi, e["y"] - eta
    l1, l2 = e["l1"] - zeta * e["tan_f1"], e["l2"] - zeta * e["tan_f2"]
    sun, moon = (l1 + l2) / 2, (l1 - l2) / 2
    alt = math.asin(math.sin(lat) * sd + math.cos(lat) * cd * math.cos(h))
    az = math.atan2(-cd * math.sin(h), sd * math.cos(lat) - cd * math.cos(h) * math.sin(lat))
    # Turn celestial north to straight up. q > 0 once the Sun is past south.
    q = math.atan2(math.sin(h), math.tan(lat) * cd - sd * math.cos(h))
    west, north = -u / sun, v / sun
    gap = math.hypot(u, v) / sun
    return dict(x=west * math.cos(q) + north * math.sin(q),
                y=north * math.cos(q) - west * math.sin(q),
                gap=gap, moon=moon / sun, magnitude=(l1 - math.hypot(u, v)) / (l1 + l2), delta=math.hypot(u, v) - l1,
                hidden=float(hidden(moon / sun, gap)), alt=math.degrees(alt), az=math.degrees(az) % 360)


def contacts(table, place):
    """Hours UT of first contact, maximum and last contact."""
    t = np.arange(16, 22, 1 / 60)
    d = [view(elements(table, x), place)["delta"] for x in t]
    top = t[int(np.argmin(d))]

    def root(a, b):
        fa = view(elements(table, a), place)["delta"]
        for _ in range(30):
            m = (a + b) / 2
            if (view(elements(table, m), place)["delta"] > 0) == (fa > 0):
                a = m
            else:
                b = m
        return (a + b) / 2

    fine = np.arange(top - 0.02, top + 0.02, 0.5 / 3600)
    best = fine[int(np.argmin([view(elements(table, x), place)["gap"] for x in fine]))]
    return root(16, best), best, root(best, 22)


if __name__ == "__main__":
    table = load()
    for name, place in (("Montreal", MONTREAL), ("Toronto", TORONTO)):
        for what, h in zip(("begins", "maximum", "ends"), contacts(table, place)):
            v = view(elements(table, h), place)
            s = h * 3600
            print(f"{name:9}{what:8} {int(s // 3600)}:{int(s % 3600 // 60):02}:{s % 60:04.1f} UT  alt {v['alt']:.1f}  az {v['az']:.1f}"
                  f"  magnitude {v['magnitude']:.4f}  hidden {100 * v['hidden']:.2f}%  Moon/Sun {v['moon']:.4f}"
                  f"  Moon at ({v['x']:+.3f}, {v['y']:+.3f})")
