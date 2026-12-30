"""The name as a street plan with one clap in it, solved by echo-lab.

    python name.py wide ../img      hero.gif, hero-still.png
    python name.py tall ../img      hero-phone.gif, hero-phone-still.png

The letters are buildings seen from above. Amber is higher pressure than still air, blue is lower,
on one scale from the clap to the last echo. The loop opens part way through, so the first frame
already shows something.
"""

import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

import gif
from letters import plan, width

NIGHT, AMBER, BLUE, BONE = "#080b12", "#f5a63a", "#4c98ee", "#f0eadc"
STEPS = 34  # shades on each side of zero
EDGE = 9  # shades between night and a wall
GAP = 1.0
FULL = 0.011  # pressure drawn in full colour

SHAPES = {
    "wide": dict(size=(1269, 480), name="hero", every=18, freq=56, opens=29),
    "tall": dict(size=(660, 560), name="hero-phone", every=9, freq=66, opens=40),
}


def layout(kind, size):
    """The plan and the place where someone claps."""
    w, h = size
    if kind == "wide":
        street, margin = 4.6, 82
        unit = (w - 2 * margin) / (width("ALEN", GAP) + street + width("GEORGE", GAP))
        y = (h - 10 * unit) / 2
        george = margin + (width("ALEN", GAP) + street) * unit
        words = [("ALEN", margin, y), ("GEORGE", george, y)]
        clap = george - street * unit / 2, h / 2
        metres = 0.125 * 1692 / w
    else:
        lead, margin = 3.4, 48
        unit = (w - 2 * margin) / width("GEORGE", GAP)
        y = (h - (20 + lead) * unit) / 2
        words = [("ALEN", margin, y), ("GEORGE", margin, y + (10 + lead) * unit)]
        clap = (margin + width("ALEN", GAP) * unit + w - margin) / 2, y + 5 * unit
        metres = 0.16
    return plan(size, words, unit, GAP), clap, metres


def run(kind, frames):
    """Pressure frames from the wave solver, and the plan they ran through."""
    s = SHAPES[kind]
    walls, (x, y), cell = layout(kind, s["size"])
    tmp = Path(tempfile.mkdtemp())
    walls.save(tmp / "plan.png")
    subprocess.run(["go", "build", "-o", tmp / "waves", "."], cwd=Path(__file__).resolve().parent / "waves", check=True)
    subprocess.run([tmp / "waves", "-cell", str(cell), "-freq", str(s["freq"]), "-sx", str(int(x)), "-sy", str(int(y)),
                    "-every", str(s["every"]), "-frames", str(frames), tmp / "plan.png", tmp / "out.f32"], check=True)
    p = np.memmap(tmp / "out.f32", "<f4", "r").reshape(frames, s["size"][1], s["size"][0])
    return p, np.asarray(walls) / 255


def palette():
    low = gif.blend([(0, NIGHT), (1, BLUE)], STEPS + 1)
    high = gif.blend([(0, NIGHT), (1, AMBER)], STEPS + 1)
    wall = gif.blend([(0, NIGHT), (1, BONE)], EDGE + 1)
    return np.concatenate([low[::-1], high[1:], wall[1:]])


def shade(p, walls):
    """Palette numbers for one frame. The faintest tenth of the scale is drawn as silence."""
    v = np.clip(np.abs(p) / FULL, 0, 1) ** 0.75
    v = np.clip((v - 0.1) / 0.9, 0, 1) * np.sign(p)
    i = STEPS + np.round(v * STEPS).astype(int)
    w = np.round(walls * EDGE).astype(int)
    return np.where(w > 0, 2 * STEPS + w, i).astype(np.uint8)


def main():
    kind, out = sys.argv[1], Path(sys.argv[2])
    s = SHAPES[kind]
    opens, steady, last = s["opens"], 70, 130
    p, walls = run(kind, last)
    # The tail is the same sound played faster, until it has died away.
    picks = list(range(0, steady)) + list(range(steady, last, 3))
    frames = [shade(p[k], walls) for k in picks] + [shade(p[0] * 0, walls)]
    delays = [7] * len(picks) + [70]
    frames, delays = frames[opens:] + frames[:opens], delays[opens:] + delays[:opens]
    pal = palette()
    gif.save(out / f"{s['name']}.gif", frames, pal, delays, loss=36)
    print(f"{sum(delays) / 100:.1f} s, {len(frames)} frames")
    Image.fromarray(pal[frames[0]]).save(out / f"{s['name']}-still.png", optimize=True)


if __name__ == "__main__":
    main()
