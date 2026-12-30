"""Saturn coming into focus on a wall, from caustics' own frames.

    python saturn.py FRAMES ../img      caustics.gif, caustics-phone.gif, and a still of each

FRAMES is the folder that caustics' focus example writes:

    cargo run --release --example saturn -- saturn.png 256
    cargo run --release --example focus -- saturn.png FRAMES

Only the colour is new: dark, amber, then white, by brightness.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import gif
from look import AMBER, BONE, MUTED, NIGHT, clock, font

LIGHT = [(0, NIGHT), (0.2, "#1c1410"), (0.42, "#74461c"), (0.62, "#cf8a38"), (0.78, "#f6c877"), (0.9, "#fdebc8"), (1, "#fffaf0")]
SHADES, FOCUS, LAST = 100, 32, 48
SHAPES = {
    # size, side of each panel, where they go, where the distance goes
    "caustics": dict(size=(1269, 510), side=510, panels=((0, 0), (516, 0)), text=(1054, 442), type=(92, 22), loss=14),
    "caustics-phone": dict(size=(660, 800), side=660, panels=((0, 0),), text=(36, 744), type=(56, 24), loss=12),
}


def wall(img, side, soft):
    """A panel as brightness from 0 to 1, enlarged."""
    img = img.filter(ImageFilter.GaussianBlur(soft)).resize((side, side), Image.Resampling.BICUBIC)
    return np.asarray(img) / 255


def main():
    frames, out = Path(sys.argv[1]), Path(sys.argv[2])
    pairs = [[Image.open(frames / light / f"frame-{k:03}.png").convert("L") for light in ("parallel", "sun")] for k in range(LAST + 1)]
    ramp = gif.blend(LIGHT, SHADES)
    ink = [gif.blend([(0, NIGHT), (1, c)], 9)[1:] for c in (BONE, MUTED, AMBER)] + [gif.blend([(0, "#2a1c12"), (1, "#c8a878")], 6)]
    pal = np.concatenate([ramp, *ink])
    # Close to the block there is little to see yet, so that part goes by twice as fast.
    order = [*range(FOCUS, LAST + 1), *range(6, 20, 2), *range(20, FOCUS)]
    delays = [{FOCUS: 220, LAST: 70, 6: 30}.get(k, 8) for k in order]
    for name, s in SHAPES.items():
        shots = []
        for k in order:
            img = Image.new("RGB", s["size"], NIGHT)
            for light, at, soft in zip(pairs[k], s["panels"], (0.5, 1.2)):  # takes the grain off
                v = np.round(wall(light, s["side"], soft) * (SHADES - 1)).astype(int)
                img.paste(Image.fromarray(ramp[v]), at)
            d = ImageDraw.Draw(img)
            big, small = s["type"]
            for label, (x, y) in zip(("a point of light", "the Sun, half a degree wide"), s["panels"]):
                d.text((x + 28, y + s["side"] - 28), label, font=font(small), fill="#c8a878", anchor="ls")
            x, y = s["text"]
            z = max(1.5, 150 * k / LAST)
            clock(d, (x, y), f"{z:.0f}", big, AMBER if k == FOCUS else BONE)
            d.text((x + 2, y + small * 1.6), "cm from the block", font=font(small), fill=MUTED, anchor="ls")
            shots.append(np.asarray(img))
        gif.save(out / f"{name}.gif", gif.quantise(shots, pal), pal, delays, loss=s["loss"])
        Image.fromarray(shots[0]).save(out / f"{name}-still.png", optimize=True)
    print(f"{sum(delays) / 100:.1f} s")


if __name__ == "__main__":
    main()
