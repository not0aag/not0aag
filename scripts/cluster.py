"""The second leader: seed 54159 with the forget-vote bug, recut from everything-is-fine.

    python cluster.py ../../everything-is-fine ../img      cluster.gif, cluster-phone.gif

The run is the one in that repo's docs/img/cluster.gif. Every message is found in its frames, so
each dot is where the simulator put it; the nodes, clock and log lines are set again, larger.
"""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import gif
from look import AMBER, BLUE, BONE, MUTED, NIGHT, RED, clock, font

PANEL, LINE, DIM = "#161c28", "#3a4356", "#5c6472"
CX, CY, RING = 300, 310, 190  # the cluster's place in the source frames
INKS = {(63, 155, 208): BLUE, (229, 96, 58): RED, (0, 158, 115): "#3fb8a0", (92, 94, 101): DIM}

# What each node says it is, from the frame where it changes: role, term, and its vote.
STATES = [
    [(0, "follower", 1, ""), (225, "candidate", 2, ""), (245, "leader", 2, "")],
    [(0, "follower", 1, ""), (51, "candidate", 2, ""), (81, "leader", 2, "")],
    [(0, "follower", 1, ""), (63, "follower", 2, "voted n1")],
    [(0, "follower", 1, ""), (63, "follower", 2, "voted n1"), (147, "down", 2, "forgot its vote"),
     (218, "follower", 2, "forgot its vote"), (233, "follower", 2, "voted n0")],
    [(0, "leader", 1, ""), (106, "follower", 2, ""), (232, "follower", 2, "voted n0")],
]
# Gaps in the ring that the partition runs through.
WALLS = [(0, (0, 3)), (88, (0, 1))]
LOG = [
    (0, "The network has split n0 and n4 from the rest."),
    (51, "n1 asks for votes in term 2."),
    (81, "n1 wins term 2."),
    (88, "A bad route cuts n1 off. It still thinks it leads."),
    (147, "n3 is restarted by an over-eager deploy script."),
    (218, "n3 comes back with no memory of its vote."),
    (225, "n0 asks for votes in term 2."),
    (245, "Two leaders in term 2:\nn1 and n0."),
]
CUT = [(46, 20)] + [(i, 8) for i in range(48, 81, 2)] + [(i, 9) for i in range(81, 88)] + [(i, 14) for i in range(88, 105, 2)]
CUT += [(106, 60), (147, 160), (218, 130)] + [(i, 11) for i in range(219, 245)] + [(245, 280)]

SHAPES = {
    "cluster": dict(size=(1269, 510), centre=(296, 262), scale=0.86, node=48, text=(630, 212, 590), foot=462, type=(78, 46, 21)),
    "cluster-phone": dict(size=(660, 840), centre=(330, 326), scale=1.12, node=60, text=(36, 690, 600), foot=812, type=(50, 32, 24)),
}


def seconds(i):
    """Simulated time of a source frame, from timeline_frames() in the repo."""
    for first, start, step in ((139, 1.578, 0.0006), (111, 1.44, 0.005), (41, 1.405, 0.0005), (0, 1.2, 0.005)):
        if i >= first:
            return min(start + (i - first) * step, 1.6411)


def ring(cx, cy, r, turn=0.0):
    return [(cx + r * math.cos(math.radians(72 * (k + turn) - 90)), cy + r * math.sin(math.radians(72 * (k + turn) - 90)))
            for k in range(5)]


def now(rows, i):
    return [r for r in rows if r[0] <= i][-1][1:]


def dashes(i, cx, cy, r):
    out = []
    for g in now(WALLS, i)[0]:
        a = math.radians(-90 + 72 * (g + 0.5))
        for k in range(0, 14, 2):
            p, q = (0.3 + 1.05 * k / 14) * r, (0.3 + 1.05 * (k + 1) / 14) * r
            out.append((cx + p * math.cos(a), cy + p * math.sin(a), cx + q * math.cos(a), cy + q * math.sin(a)))
    return out


def dots(frame, i):
    """Messages in a source frame: (x, y, radius, colour), x and y from the cluster's centre."""
    rough = frame.astype(int)
    skip = Image.new("1", (frame.shape[1], frame.shape[0]), 1)
    d = ImageDraw.Draw(skip)
    d.ellipse((CX - 250, CY - 250, CX + 250, CY + 250), fill=0)
    for x, y in ring(CX, CY, RING):
        d.ellipse((x - 48, y - 48, x + 48, y + 48), fill=1)
        d.rectangle((x - 62, y + 48, x + 62, y + 94) if y >= CY - 1 else (x - 62, y - 94, x + 62, y - 48), fill=1)
    for line in dashes(i, CX, CY, RING):
        d.line(line, fill=1, width=5)
    skip, found = np.asarray(skip), []
    for ink, colour in INKS.items():
        hit = (np.abs(rough - ink).sum(-1) < 60) & ~skip
        while hit.any():
            y, x = np.argwhere(hit)[0]
            near = np.zeros_like(hit)
            near[max(0, y - 2):y + 15, max(0, x - 14):x + 15] = True
            ys, xs = np.nonzero(hit & near)
            hit &= ~near
            if len(ys) >= 12:
                size = 6 if len(ys) > 70 else 4 if len(ys) > 32 else 3
                found.append((xs.mean() - CX, ys.mean() - CY, size, colour))
    return found


def wrap(text, f, room):
    lines = []
    for part in text.split("\n"):
        lines += fill_lines(part, f, room)
    return lines


def fill_lines(text, f, room):
    lines = [""]
    for word in text.split():
        longer = f"{lines[-1]} {word}".strip()
        if f.getlength(longer) > room:
            lines.append(word)
        else:
            lines[-1] = longer
    return lines


def draw(i, messages, s, up=2):
    w, h = s["size"]
    img = Image.new("RGB", (w * up, h * up), NIGHT)
    d = ImageDraw.Draw(img)
    (cx, cy), k = (c * up for c in s["centre"]), s["scale"] * up
    r, node, small = RING * k, s["node"] * up, s["type"][2] * up
    for x0, y0, x1, y1 in dashes(i, cx, cy, r):
        d.line((x0, y0, x1, y1), fill=RED, width=round(3.4 * k))
    for x, y, size, colour in messages:
        q = (size + 1.5) * k
        d.ellipse((cx + x * k - q, cy + y * k - q, cx + x * k + q, cy + y * k + q), fill=colour)
    for n, (x, y) in enumerate(ring(cx, cy, r)):
        role, term, vote = now(STATES[n], i)
        fill = {"leader": AMBER, "candidate": BLUE, "down": NIGHT}.get(role, PANEL)
        edge = {"leader": AMBER, "candidate": BLUE}.get(role, LINE)
        old = role == "leader" and term < max(now(s, i)[1] for s in STATES)
        if old:  # still says it leads, but the others have moved on to a newer term
            fill = NIGHT
        d.ellipse((x - node, y - node, x + node, y + node), fill=fill, outline=edge, width=2 * up)
        if role == "down":
            c = node * 0.4
            for sign in (-1, 1):
                d.line((x - c, y - c * sign, x + c, y + c * sign), fill=DIM, width=3 * up)
        else:
            dark = role in ("leader", "candidate") and not old
            d.text((x, y - node * 0.18), f"n{n}", font=font(node * 0.62, "Bold"), fill=NIGHT if dark else BONE, anchor="mm")
            d.text((x, y + node * 0.40), f"term {term}", font=font(small * 0.88, "SemiBold"), fill=NIGHT if dark else MUTED, anchor="mm")
        side = 1 if y >= cy - 1 else -1
        at = y + side * (node + small * 0.8)
        d.text((x, at), role, font=font(small), fill=DIM if role == "down" else BONE, anchor="mm")
        if vote:
            d.text((x, at + side * small * 1.15), vote, font=font(small), fill=RED if "forgot" in vote else MUTED, anchor="mm")
    x, y, room = (v * up for v in s["text"])
    big, mid = s["type"][0] * up, s["type"][1] * up
    clock(d, (x, y), f"{seconds(i):.4f} s", big)
    last = i == 245
    f = font(mid, "SemiBold")
    for n, line in enumerate(wrap(now(LOG, i)[0], f, room)):
        d.text((x, y + mid * (1.55 + 1.22 * n)), line, font=f, fill=AMBER if last else BONE, anchor="ls")
    d.text((x + 2 * up, s["foot"] * up), "seed 54159, bug forget-vote", font=font(small), fill=MUTED, anchor="ls")
    return img.resize((w, h), Image.Resampling.LANCZOS)


def main():
    source, out = Image.open(Path(sys.argv[1]) / "docs/img/cluster.gif"), Path(sys.argv[2])
    messages = {}
    for i, _ in CUT:
        source.seek(i)
        messages[i] = dots(np.asarray(source.convert("RGB")), i)
    # Open on the failure, then show how it happened.
    cut = CUT[-1:] + CUT[:-1]
    inks = [gif.blend([(0, a), (1, b)], 8) for a, b in (
        (NIGHT, BONE), (NIGHT, AMBER), (NIGHT, BLUE), (NIGHT, RED), (NIGHT, MUTED), (NIGHT, DIM), (NIGHT, LINE), (PANEL, BONE),
        (PANEL, MUTED), (PANEL, LINE), (BLUE, NIGHT), (AMBER, NIGHT), (NIGHT, "#3fb8a0"), (BLUE, PANEL), (RED, AMBER))]
    pal = np.unique(np.concatenate(inks), axis=0)
    for name, s in SHAPES.items():
        shots = [np.asarray(draw(i, messages[i], s)) for i, _ in cut]
        gif.save(out / f"{name}.gif", gif.quantise(shots, pal), pal, [t for _, t in cut])
        Image.fromarray(shots[0]).save(out / f"{name}-still.png", optimize=True)
    print(f"{sum(t for _, t in cut) / 100:.1f} s")


if __name__ == "__main__":
    main()
