"""50,000 photos on two maps, cropped from VisualTaste's Embedding Map screen.

    python taste.py ../../VisualTaste ../img      visualtaste.jpg, visualtaste-phone.jpg

The points are the app's own pixels; only the type is set again.
"""

import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from look import BONE, MUTED, NIGHT, font

DEPICTS, LOOKS = (250, 178, 700, 706), (838, 178, 1396, 706)  # the two point clouds on the screen
LIKED, DISLIKED = "#4ade80", "#f0566a"


def main():
    screen, out = Image.open(Path(sys.argv[1]) / "docs/images/embedding-map.jpg").convert("RGB"), Path(sys.argv[2])

    def lay(size, maps, words):
        img = Image.new("RGB", size, NIGHT)
        for box, at, k in maps:
            piece = screen.crop(box)
            piece = piece.resize((round(piece.width * k), round(piece.height * k)), Image.Resampling.LANCZOS)
            img.paste(ImageChops.lighter(piece, Image.new("RGB", piece.size, NIGHT)), at)
        d = ImageDraw.Draw(img)
        for text, at, size, weight, fill, anchor in words:
            d.text(at, text, font=font(size, weight), fill=fill, anchor=anchor)
        return img, d

    def key(d, x, y, size):
        r = size * 0.24
        d.ellipse((x, y - r, x + 2 * r, y + r), fill=LIKED)
        d.text((x + size, y), "liked", font=font(size), fill=MUTED, anchor="lm")
        y += size * 1.6
        for sign in (-1, 1):
            d.line((x, y - r * sign, x + 2 * r, y + r * sign), fill=DISLIKED, width=3)
        d.text((x + size, y), "disliked", font=font(size), fill=MUTED, anchor="lm")
        y += size * 1.6
        d.line((x - 2, y, x + 2 * r + 2, y), fill="#ffffff", width=3)
        d.text((x + size, y), "taste over time", font=font(size), fill=MUTED, anchor="lm")

    wide, d = lay((1269, 510), [(DEPICTS, (290, -4), 0.89), (LOOKS, (738, -4), 0.89)], [
        ("50,000", (54, 104), 72, "SemiBold", BONE, "ls"), ("photos, mapped twice", (57, 146), 26, "SemiBold", BONE, "ls"),
        ("by what they show", (424, 490), 21, "Medium", MUTED, "ls"), ("by how they look", (880, 490), 21, "Medium", MUTED, "ls")])
    key(d, 58, 416, 21)
    wide.save(out / "visualtaste.jpg", quality=90, subsampling=0)

    tall, d = lay((660, 760), [(DEPICTS, (24, -4), 1.18)], [
        ("50,000 photos", (36, 690), 50, "SemiBold", BONE, "ls"), ("mapped by what they show", (38, 726), 24, "Medium", MUTED, "ls")])
    key(d, 430, 656, 24)
    tall.save(out / "visualtaste-phone.jpg", quality=88, subsampling=0)


if __name__ == "__main__":
    main()
