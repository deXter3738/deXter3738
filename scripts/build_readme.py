"""Build the README's images: every section as an SVG with its text set as
outlines, in a dark and a light version for GitHub's two themes.

GitHub strips CSS from READMEs, so anything with its own type, colour or
layout has to arrive as a picture. Outlined text looks the same everywhere,
with no font to load.

    python scripts/fetch_fonts.py     # once
    python scripts/build_readme.py

Writes into assets/. The banner, the tagline and the sprites are bitmaps made
elsewhere and are not rebuilt here (see scripts/README.md).
"""
import base64, html, os

from textpath import text_path

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("OUT_DIR") or os.path.join(REPO_ROOT, "assets")
os.makedirs(OUT, exist_ok=True)

# Content width of the design. Images can't hang outside the README's text
# column, so the "+" marks at the rule ends sit just inside it.
W = 860
VB_X, VB_W = 0, W
P_GAP = 16  # GitHub's margin under each paragraph, already between images

THEMES = {
    "dark": dict(
        page="#0d1117", border="#3d444d", line="#262c36", text="#f0f6fc",
        muted="#9198a1", link="#4493f8", heart="#f2a7c3",
        plan=("#3fb950", "rgba(46,160,67,0.15)", "rgba(63,185,80,0.4)"),
        build=("#d29922", "rgba(187,128,9,0.15)", "rgba(187,128,9,0.4)"),
        test=("#4493f8", "rgba(56,139,253,0.15)", "rgba(56,139,253,0.4)"),
    ),
    "light": dict(
        page="#ffffff", border="#d1d9e0", line="#e4e8ec", text="#1f2328",
        muted="#59636e", link="#0969da", heart="#b03a72",
        plan=("#1a7f37", "#dafbe1", "rgba(74,194,107,0.5)"),
        build=("#9a6700", "#fff8c5", "rgba(212,167,44,0.5)"),
        test=("#0969da", "#ddf4ff", "rgba(84,174,255,0.5)"),
    ),
}

# 8 x 8 pixel icons from the icon library, as row strings.
ICONS = {
    "hammer": ["######..", "#....##.", "######..", "...#....", "...#....", "...#....", "...#....", "..###..."],
    "terminal": ["########", "#......#", "#.#....#", "#..#...#", "#.#....#", "#...##.#", "#......#", "########"],
    "feather": [".....###", "....#..#", "...#..#.", "..#..#..", ".#.##...", ".##.....", "#.......", "........"],
    "heart": ["........", ".##.##..", "#..#..#.", "#.....#.", ".#...#..", "..#.#...", "...#....", "........"],
}
HEART_SOLID = [".##.##.", "#######", "#######", ".#####.", "..###..", "...#..."]


def pixels(rows, x, y, size, fill):
    """Pixel art at (x, y), drawn `size` px tall, one rect per run."""
    k = size / len(rows)
    out = []
    for r, row in enumerate(rows):
        c = 0
        while c < len(row):
            if row[c] == "#":
                s = c
                while c < len(row) and row[c] == "#":
                    c += 1
                out.append(f"M{x + s * k:g} {y + r * k:g}h{(c - s) * k:g}v{k:g}h{-(c - s) * k:g}z")
            else:
                c += 1
    return f'<path d="{"".join(out)}" fill="{fill}" shape-rendering="crispEdges"/>'


def txt(s, font, size, x, y, fill, tracking=0.0):
    d, w = text_path(s, font, size, x, y, tracking=tracking)
    return f'<path d="{d}" fill="{fill}"/>', w


def width(s, font, size, tracking=0.0):
    return text_path(s, font, size, 0, 0, tracking=tracking)[1]


def plus(x, y, fill):
    return f'<path d="M{x - 3:g} {y}h7M{x + 0.5:g} {y - 3.5:g}v7" stroke="{fill}" stroke-width="1"/>'


def rule(y, t, marks=True):
    """A hairline across the content with "+" marks at both ends and over
    the number column, as on sayerhs.com."""
    out = [f'<path d="M0 {y + 0.5}H{W}" stroke="{t["line"]}"/>']
    if marks:
        out += [plus(3, y + 0.5, t["muted"]), plus(54, y + 0.5, t["muted"]), plus(W - 4, y + 0.5, t["muted"])]
    return "".join(out)


def svg(body, h, alt, vb_x=VB_X, vb_w=VB_W):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{vb_w:g}" height="{h:g}" '
        f'viewBox="{vb_x:g} 0 {vb_w:g} {h:g}" role="img" aria-label="{html.escape(alt)}">'
        f"<title>{html.escape(alt)}</title>{body}</svg>"
    )


def save(name, theme, content):
    path = os.path.join(OUT, f"{name}-{theme}.svg")
    with open(path, "w") as f:
        f.write(content)
    return path


def runs_wrap(runs, max_w, size):
    """Lay out [(text, font, fill)] runs, wrapping at spaces within max_w.
    Returns a list of lines, each a list of (text, font, fill, x)."""
    lines, line, x = [], [], 0.0
    space = {}
    gap = False  # a space is owed before the next word
    for text, font, fill in runs:
        words = text.split(" ")
        for i, word in enumerate(words):
            if i > 0:
                gap = True
            if word == "":
                continue
            sp = space.setdefault(font, width(" ", font, size))
            lead = sp if (line and gap) else 0
            gap = False
            w = width(word, font, size)
            if line and x + lead + w > max_w:
                lines.append(line)
                line, x, lead = [], 0.0, 0
            line.append((word, font, fill, x + lead))
            x += lead + w
    if line:
        lines.append(line)
    return lines


def draw_lines(lines, x0, y0, size, lh):
    out = []
    for i, line in enumerate(lines):
        for word, font, fill, x in line:
            out.append(txt(word, font, size, x0 + x, y0 + i * lh, fill)[0])
    return "".join(out)


def section_label(icon, label, x, y, t):
    """Pixel icon plus spaced-out mono caps; y is the label's baseline."""
    icon_svg = pixels(ICONS[icon], x, y - 12.5, 16, t["text"])
    word, w = txt(label, "mono-400", 12, x + 24, y, t["muted"], tracking=12 * 0.12)
    return icon_svg + word, 24 + w


# ---------------------------------------------------------------- sections

def header(theme):
    """Name and place. The README shows them inside the animated intro GIF,
    which is built from this file (see scripts/README.md)."""
    t = THEMES[theme]
    name, nw = txt("Shreyas Bhosale", "disp-500", 28, 0, 29, t["text"], tracking=-0.56)
    place, pw = txt("Mumbai, India", "disp-400", 12, nw + 12, 29, t["muted"])
    w = nw + 12 + pw + 2
    return svg(name + place, 37, "Shreyas Bhosale, Mumbai, India", 0, w), w


NAV = [
    ("portfolio", "Portfolio", "https://sayerhs.com"),
    ("email", "Email", "mailto:shreyasbhosle89@gmail.com"),
    ("linkedin", "LinkedIn", "https://www.linkedin.com/in/shreyasbhosale/"),
    ("x", "X", "https://x.com/saayerhs"),
    ("refrakt", "Refrakt", "https://refrakt.app/shreyas"),
    ("resume", "Résumé", "https://drive.google.com/file/d/12Ft2nj3CUvBjyttjrJgf8ixg0Y-sMzz7/view"),
]


def nav_item(label, first, theme):
    """One link, with the divider before it unless it comes first."""
    t = THEMES[theme]
    x = 0 if first else 29
    word, w = txt(label, "disp-500", 14, x, 15, t["text"])
    bar = "" if first else f'<rect x="14" y="3" width="1" height="14" fill="{t["border"]}"/>'
    total = x + w + 1
    return svg(bar + word, 20, label, 0, total), total


def about(theme):
    t = THEMES[theme]
    rows = [
        [("Interdisciplinary designer", "inter-500"), (" exploring ideas through ", "inter-400"),
         ("interfaces, code and experimentation", "inter-500"), (".", "inter-400")],
        [("Senior Product Designer at ", "inter-400"), ("Pixeldust", "inter-500"),
         (", designing and building ", "inter-400"), ("products across different domains", "inter-500"), (".", "inter-400")],
        [("Exploring ", "inter-400"), ("frontend development, creative coding and AI", "inter-500"),
         (", learning TypeScript and React in public.", "inter-400")],
    ]
    top = 36 - P_GAP  # the links row sits 36px above the first rule
    out, y = [rule(top, t)], top + 1
    for i, row in enumerate(rows):
        runs = [(s, f, t["text"]) for s, f in row]
        lines = runs_wrap(runs, W - 54, 16)
        h = 18 + 24 * len(lines) + 18
        base = y + 18 + 17
        out.append(txt(f"[0{i + 1}]", "mono-400", 12, 0, base, t["muted"], tracking=0.48)[0])
        out.append(draw_lines(lines, 54, base, 16, 24))
        y += h
        if i < len(rows) - 1:
            out.append(f'<path d="M0 {y + 0.5}H{W}" stroke="{t["line"]}"/>')
            y += 1
    out.append(rule(y, t))
    h = y + 6
    return svg("".join(out), h, "[01] Interdisciplinary designer exploring ideas through interfaces, code and experimentation. "
               "[02] Senior Product Designer at Pixeldust, designing and building products across different domains. "
               "[03] Exploring frontend development, creative coding and AI, learning TypeScript and React in public.")


BUILDING = [
    ("Claude Design → Figma", "Open-source plugin that brings Claude Design exports into Figma as native, editable layers.", "PLANNING", "plan"),
    ("Visual Agent", "Pick an element in your running app, describe the change, and a coding agent edits the real source.", "PLANNING", "plan"),
    ("Play Against Shreyas", "A chess opponent built from my own Chess.com and Lichess games.", "BUILDING", "build"),
    ("Humané", "A free, self-hosted health and training app that turns your wearable data and workout log into one morning call: push, train normally or ease off.", "TESTING", "test"),
]


def badge(label, kind, right, base, t):
    fg, bg, bd = t[kind]
    w = width(label, "mono-400", 12, tracking=0.72) + 16
    h = 12 * 1.4 + 4
    x = right - w
    top = base - 12.5
    word = txt(label, "mono-400", 12, x + 8, base, fg, tracking=0.72)[0]
    return f'<rect x="{x + 0.5:g}" y="{top + 0.5:g}" width="{w - 1:g}" height="{h - 1:g}" rx="4" fill="{bg}" stroke="{bd}"/>' + word


def building(theme):
    t = THEMES[theme]
    # 40px of space after the intro's closing rule, less GitHub's own gap.
    y0 = 40 - P_GAP
    label, _ = section_label("hammer", "BUILDING", 0, y0 + 13, t)
    out, y = [label], y0 + 16 + 14
    out.append(f'<path d="M0 {y + 0.5}H{W}" stroke="{t["line"]}"/>')
    y += 1
    alt = []
    for name, desc, status, kind in BUILDING:
        runs = [(name, "inter-500", t["text"]), (" " + desc, "inter-400", t["muted"])]
        lines = runs_wrap(runs, 600, 16)
        base = y + 14 + 17
        out.append(draw_lines(lines, 0, base, 16, 24))
        out.append(badge(status, kind, W, base, t))
        y += 14 + 24 * len(lines) + 14
        out.append(f'<path d="M0 {y + 0.5}H{W}" stroke="{t["line"]}"/>')
        y += 1
        alt.append(f"{name}: {desc} ({status.lower()})")
    return svg("".join(out), y + 1, "Building. " + " ".join(alt))


def section_top(icon, label, t, note=None):
    """Rule with marks, 40px, then the section's label (and a note beside it)."""
    y0 = 40 - P_GAP
    out = [rule(y0, t)]
    base = y0 + 1 + 40 + 13
    lab, lw = section_label(icon, label, 0, base, t)
    out.append(lab)
    if note:
        out.append(txt(note, "inter-400", 14, lw + 14, base, t["muted"])[0])
    return "".join(out), base + 4


def terminal_label(theme):
    t = THEMES[theme]
    body, h = section_top("terminal", "IN YOUR TERMINAL", t, "Same portfolio, in your terminal.")
    return svg(body, h, "In your terminal. Same portfolio, in your terminal.")


def writing_label(theme):
    t = THEMES[theme]
    body, h = section_top("feather", "SOMETIMES I WRITE", t)
    return svg(body, h, "Sometimes I write")


CARD_W = (W - 16) / 2


def card(theme, side, title, desc, link):
    """One of the two writing cards. Each image carries half the 16px gap on
    its inner side so two at 50% width sit flush with the content edges."""
    t = THEMES[theme]
    inner = CARD_W - 32
    title_font = "inter-400" if link else "inter-500"
    title_fill = t["link"] if link else t["text"]
    tl = runs_wrap([(title, title_font, title_fill)], inner, 16)
    dl = runs_wrap([(desc, "inter-400", t["muted"])], inner, 16)
    x0 = 0 if side == "left" else 8
    base = 16 + 17
    out = [draw_lines(tl, x0 + 16, base, 16, 24)]
    if link:
        for i, line in enumerate(tl):
            end = line[-1][3] + width(line[-1][0], title_font, 16)
            out.append(f'<path d="M{x0 + 16} {base + i * 24 + 3.5}H{x0 + 16 + end:.1f}" stroke="{t["link"]}"/>')
    dy = base + 24 * len(tl) + 4
    out.append(draw_lines(dl, x0 + 16, dy, 16, 24))
    return out, len(tl) + len(dl), x0


def cards(theme):
    """Both cards share one height, so build them together."""
    t = THEMES[theme]
    a = card(theme, "left", "The Hardest Part Wasn't Animation. It Was Getting Started.",
             "On how Figma Motion removed the friction of getting started.", True)
    b = card(theme, "right", "Next post: coming soon.", "Currently busy procrastinating on it. Very productively.", False)
    n = max(a[1], b[1])
    h = 16 + 24 * n + 4 + 16
    res = []
    for (body, _, x0), alt in ((a, "The Hardest Part Wasn't Animation. It Was Getting Started. On how Figma Motion removed the friction of getting started."),
                               (b, "Next post: coming soon. Currently busy procrastinating on it. Very productively.")):
        frame = f'<rect x="{x0 + 0.5}" y="0.5" width="{CARD_W - 1:g}" height="{h - 1:g}" rx="6" fill="none" stroke="{t["border"]}"/>'
        res.append(svg(frame + "".join(body), h, alt, 0, CARD_W + 8))
    return res


SPRITES = [
    ("joey", "Joey", None, 56, 76, "Joey the dog"),
    ("mithu", "Mithu", "ringneck", 36, 38, "Mithu the ringneck parakeet"),
    ("bithu", "Bithu", "plum-head", 36, 38, "Bithu the plum-headed parakeet"),
    ("kiko", "Kiko", "cockatiel", 36, 40, "Kiko the cockatiel"),
    ("orochi", "Orochi", "pulchra", 88, 24, "Orochi the pulchra fish"),
    ("red", "Red", "red-stripe", 88, 24, "Red the red-stripe fish"),
]
SPRITE_DIR = os.path.join(REPO_ROOT, "assets", "sprites")


def cast(theme):
    t = THEMES[theme]
    top, label_h = section_top("heart", "CONTRIBUTORS OF MY LIFE", t)
    y_img_bottom = label_h + 14 + 76
    out, x = [top], 0.0
    for key, name, kind, w, h, desc in SPRITES:
        with open(os.path.join(SPRITE_DIR, f"{key}.png"), "rb") as f:
            data = base64.b64encode(f.read()).decode()
        nw = width(name, "disp-400", 14)
        kw = width(" " + kind, "disp-400", 12) if kind else 0
        cap_w = nw + kw
        col = max(w, cap_w)
        ix = x + (col - w) / 2
        out.append(f'<image href="data:image/png;base64,{data}" x="{ix:g}" y="{y_img_bottom - h:g}" width="{w}" height="{h}" '
                   f'style="image-rendering:pixelated" preserveAspectRatio="none"><title>{desc}</title></image>')
        cx = x + (col - cap_w) / 2
        base = y_img_bottom + 8 + 15
        out.append(txt(name, "disp-400", 14, cx, base, t["text"])[0])
        if kind:
            out.append(txt(" " + kind, "disp-400", 12, cx + nw, base, t["muted"])[0])
        x += col + 36
    return svg("".join(out), y_img_bottom + 8 + 21, "Contributors of my life: Joey the dog, Mithu the ringneck, "
               "Bithu the plum-head, Kiko the cockatiel, and the fish Orochi and Red.")


def footer(theme):
    t = THEMES[theme]
    y0 = 40 - P_GAP
    out = [rule(y0, t)]
    base = y0 + 1 + 32 + 15
    x = 0.0
    for s, fill in (("Curious about ", t["muted"]), ("how things work", t["text"]),
                    (" and what else they ", t["muted"]), ("could become.", t["text"])):
        d, w = txt(s, "disp-400", 14, x, base, fill, tracking=-0.14)
        out.append(d)
        x += w
    right_parts = [("Designed and built with ", None), ("♥", "heart"), (" by Shreyas", None)]
    w1 = width("Designed and built with", "disp-400", 14)
    w2 = width("by Shreyas", "disp-400", 14)
    total = w1 + 5 + 14 + 5 + w2
    rx = W - total
    out.append(txt("Designed and built with", "disp-400", 14, rx, base, t["text"])[0])
    out.append(pixels(HEART_SOLID, rx + w1 + 5, base - 10, 12, t["heart"]))
    out.append(txt("by Shreyas", "disp-400", 14, rx + w1 + 5 + 14 + 5, base, t["text"])[0])
    return svg("".join(out), base + 6, "Curious about how things work and what else they could become. Designed and built with love by Shreyas.")


def main():
    sizes = {}
    for theme in THEMES:
        s, w = header(theme)
        save("header", theme, s)
        sizes["header"] = w
        for i, (key, label, _) in enumerate(NAV):
            s, w = nav_item(label, i == 0, theme)
            save(f"nav-{key}", theme, s)
            sizes[f"nav-{key}"] = w
        save("about", theme, about(theme))
        save("building", theme, building(theme))
        save("label-terminal", theme, terminal_label(theme))
        save("label-writing", theme, writing_label(theme))
        left, right = cards(theme)
        save("card-post", theme, left)
        save("card-next", theme, right)
        save("cast", theme, cast(theme))
        save("footer", theme, footer(theme))
    for k, v in sizes.items():
        print(f"{k:16} {v:.1f}px wide")
    print(f"wrote SVGs to {OUT}")


if __name__ == "__main__":
    main()
