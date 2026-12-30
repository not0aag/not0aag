"""The name as a street plan: ten letters with real walls and courtyards, drawn as polygons.

Each letter sits on a 6 by 10 grid with walls 2 thick. The corners are cut at 45 degrees so
sound comes off them at an angle instead of straight back.
"""

from PIL import Image, ImageDraw

LETTERS = {
    "A": (6, [(0, 10), (0, 1.7), (1.7, 0), (4.3, 0), (6, 1.7), (6, 10), (4, 10), (4, 7.2), (2, 7.2), (2, 10)],
          [(2, 5.3), (2, 2.5), (2.5, 2), (3.5, 2), (4, 2.5), (4, 5.3)]),
    "L": (5.3, [(0, 0), (2, 0), (2, 8), (5.3, 8), (5.3, 10), (0, 10)], None),
    "E": (5.6, [(0, 0), (5.6, 0), (5.6, 2), (2, 2), (2, 4), (4.9, 4), (4.9, 6), (2, 6), (2, 8), (5.6, 8), (5.6, 10), (0, 10)], None),
    "N": (6.6, [(0, 0), (2.1, 0), (4.6, 5.6), (4.6, 0), (6.6, 0), (6.6, 10), (4.5, 10), (2, 4.4), (2, 10), (0, 10)], None),
    "G": (6, [(1.7, 0), (4.3, 0), (6, 1.7), (6, 3.3), (4, 3.3), (4, 2.5), (3.5, 2), (2.5, 2), (2, 2.5), (2, 7.5), (2.5, 8),
              (3.5, 8), (4, 7.5), (4, 6.4), (3.1, 6.4), (3.1, 4.6), (6, 4.6), (6, 8.3), (4.3, 10), (1.7, 10), (0, 8.3), (0, 1.7)], None),
    "O": (6, [(1.7, 0), (4.3, 0), (6, 1.7), (6, 8.3), (4.3, 10), (1.7, 10), (0, 8.3), (0, 1.7)],
          [(2.5, 2), (3.5, 2), (4, 2.5), (4, 7.5), (3.5, 8), (2.5, 8), (2, 7.5), (2, 2.5)]),
    "R": (6, [(0, 0), (4.3, 0), (6, 1.7), (6, 4.7), (4.9, 5.8), (6, 10), (3.9, 10), (2.95, 6.3), (2, 6.3), (2, 10), (0, 10)],
          [(2, 2), (3.5, 2), (4, 2.5), (4, 3.9), (3.5, 4.4), (2, 4.4)]),
}


def width(word, gap):
    return sum(LETTERS[c][0] for c in word) + gap * (len(word) - 1)


def draw(d, word, x, y, unit, gap, fill=255, empty=0):
    """Draw one word with its top left corner at (x, y); returns the x where it ends."""
    for c in word:
        w, wall, hole = LETTERS[c]
        d.polygon([(x + a * unit, y + b * unit) for a, b in wall], fill=fill)
        if hole:
            d.polygon([(x + a * unit, y + b * unit) for a, b in hole], fill=empty)
        x += (w + gap) * unit
    return x - gap * unit


def plan(size, words, unit, gap, scale=4):
    """A greyscale plan of `words`, a list of (word, x, y) in pixels, with smooth edges."""
    big = Image.new("L", (size[0] * scale, size[1] * scale))
    d = ImageDraw.Draw(big)
    for word, x, y in words:
        draw(d, word, x * scale, y * scale, unit * scale, gap)
    return big.resize(size, Image.Resampling.LANCZOS)
