"""Write palette frames to a GIF through gifpack (Go), and turn RGB frames into palette frames."""

import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent


def blend(stops, n):
    """n colours along a list of (position, "#rrggbb") stops."""
    at = np.linspace(0, 1, n)
    where = [p for p, _ in stops]
    rgb = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for _, c in stops], float)
    return np.stack([np.interp(at, where, rgb[:, k]) for k in range(3)], 1).round().astype(np.uint8)


def quantise(frames, palette):
    """RGB frames as numbers into a given palette, nearest colour, no dithering."""
    n = len(palette)
    assert n <= 255, "one slot is kept for transparency"
    # Unused slots repeat the first colour, so a hit on one of them can be sent back to it.
    full = np.concatenate([palette, np.repeat(palette[:1], 256 - n, 0)]).astype(np.uint8)
    holder = Image.new("P", (1, 1))
    holder.putpalette(full.tobytes())
    out = [np.array(Image.fromarray(f).quantize(palette=holder, dither=Image.Dither.NONE)) for f in frames]
    for a in out:
        a[a >= n] = 0
    return out


def save(path, frames, palette, delays, loss=0):
    """frames: 2D uint8 arrays; palette: up to 255 RGB rows; delays: hundredths of a second."""
    h, w = frames[0].shape
    exe = Path(tempfile.gettempdir()) / "gifpack"
    subprocess.run(["go", "build", "-o", exe, "."], cwd=HERE / "gifpack", check=True)
    with tempfile.TemporaryDirectory() as tmp:
        raw, pal = Path(tmp) / "frames", Path(tmp) / "palette"
        with open(raw, "wb") as f:
            for a in frames:
                f.write(a.astype(np.uint8).tobytes())
        pal.write_bytes(palette[:255].astype(np.uint8).tobytes())
        subprocess.run([exe, "-w", str(w), "-h", str(h), "-loss", str(loss), "-delays",
                        ",".join(str(round(d)) for d in delays), raw, pal, path], check=True)
