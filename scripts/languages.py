"""Draw img/languages.svg: what my public repositories are written in.

Reads the GitHub REST API (public data only) and writes a small bar chart.
Run with GITHUB_TOKEN set, or pass --from FILE with a saved
{"repo": {"Language": bytes}} map to draw without the network.
"""

import argparse
import json
import os
import sys
import urllib.request
from html import escape

OWNER = "not0aag"
API = "https://api.github.com"

# Notebook output, markup and styling are counted by size like code, and one
# notebook full of plots would outweigh everything else, so leave them out.
SKIP = {"Jupyter Notebook", "HTML", "CSS", "SCSS", "Less", "Procfile", "Batchfile"}
SHOWN = 6


def get(path, token):
    req = urllib.request.Request(API + path)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def fetch(token):
    repos, page = [], 1
    while True:
        batch = get(f"/users/{OWNER}/repos?type=owner&per_page=100&page={page}", token)
        repos += batch
        if len(batch) < 100:
            break
        page += 1
    out = {}
    for r in sorted(repos, key=lambda r: r["name"].lower()):
        if r["fork"] or r["private"] or r["name"] == OWNER:
            continue
        out[r["name"]] = get(f"/repos/{OWNER}/{r['name']}/languages", token)
    return out


def tally(by_repo):
    total, used_in = {}, {}
    for langs in by_repo.values():
        for lang, size in langs.items():
            if lang in SKIP:
                continue
            total[lang] = total.get(lang, 0) + size
            used_in[lang] = used_in.get(lang, 0) + 1
    ranked = sorted(total.items(), key=lambda kv: (-kv[1], kv[0]))
    rows = [(lang, size, used_in[lang]) for lang, size in ranked[:SHOWN]]
    rest = ranked[SHOWN:]
    if rest:
        rows.append((f"{len(rest)} others", sum(s for _, s in rest), None))
    return rows, sum(total.values())


def svg(rows, grand, repos):
    width, top, row_h = 900, 92, 34
    bar_x = 170
    bar_max = width - bar_x - 230
    height = top + row_h * len(rows) + 22
    biggest = max(s for _, s, _ in rows)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="t d">',
        f'<title id="t">What my public repositories are written in</title>',
        '<desc id="d">'
        + escape(", ".join(f"{l} {100 * s / grand:.0f}%" for l, s, _ in rows))
        + "</desc>",
        "<style>text{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif}"
        ".h{font-size:20px;font-weight:600;fill:#e6edf3}.s{font-size:13px;fill:#8b949e}"
        ".l{font-size:15px;fill:#e6edf3}.v{font-size:14px;fill:#8b949e}</style>",
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="10" fill="#0d1117" stroke="#30363d"/>',
        '<text class="h" x="28" y="42">What my public repos are written in</text>',
        f'<text class="s" x="28" y="66">{repos} repositories, by size of code. Notebooks, markup and styles not counted.</text>',
    ]
    for i, (lang, size, n) in enumerate(rows):
        y = top + i * row_h
        w = max(4, bar_max * size / biggest)
        share = 100 * size / grand
        note = f"{share:.0f}%" if share >= 1 else "<1%"
        if n is not None:
            note += f" · {n} repo" + ("" if n == 1 else "s")
        colour = "#3f8ae0" if n is not None else "#6e7681"
        parts += [
            f'<text class="l" x="{bar_x - 12}" y="{y + 17}" text-anchor="end">{escape(lang)}</text>',
            f'<rect x="{bar_x}" y="{y + 4}" width="{w:.1f}" height="18" rx="4" fill="{colour}"/>',
            f'<text class="v" x="{bar_x + w + 10:.1f}" y="{y + 18}">{escape(note)}</text>',
        ]
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="src", help="saved languages JSON instead of the API")
    ap.add_argument("--save", help="also write the fetched languages JSON here")
    ap.add_argument("--out", default="img/languages.svg")
    args = ap.parse_args()
    if args.src:
        with open(args.src) as f:
            by_repo = json.load(f)
    else:
        by_repo = fetch(os.environ.get("GITHUB_TOKEN"))
        if args.save:
            with open(args.save, "w") as f:
                json.dump(by_repo, f, indent=1, sort_keys=True)
    rows, grand = tally(by_repo)
    if not rows:
        sys.exit("no languages found")
    with open(args.out, "w") as f:
        f.write(svg(rows, grand, len(by_repo)))
    for lang, size, _ in rows:
        print(f"{lang:20} {100 * size / grand:5.1f}%")


if __name__ == "__main__":
    main()
