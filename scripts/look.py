"""Colours and type shared by the pictures on the page."""

from PIL import ImageFont

NIGHT, AMBER, BLUE, BONE, MUTED, RED = "#080b12", "#f5a63a", "#4c98ee", "#f0eadc", "#8b93a3", "#ef6a45"
FONTS = "/usr/share/fonts/opentype/inter/"


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def font(size, weight="Medium"):
    family = "InterDisplay" if size > 30 else "Inter"
    return ImageFont.truetype(f"{FONTS}{family}-{weight}.otf", round(size))


def clock(d, xy, text, size, fill=BONE):
    """Text whose digits all take the same room, so a running clock does not shiver."""
    f, (x, y) = font(size, "SemiBold"), xy
    wide = max(f.getlength(c) for c in "0123456789")
    for c in text:
        w = f.getlength(c)
        room = wide if c.isdigit() else w
        d.text((x + (room - w) / 2, y), c, font=f, fill=fill, anchor="ls")
        x += room
    return x
