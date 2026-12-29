#!/usr/bin/env python3
"""Generates the Undertale-style SVGs used in the README.

    python3 scripts/generate_assets.py

Edit the lists under "content" below to change what is written, then rerun.
Everything (text included) is drawn as pixel paths, because README images can't
load fonts or run JS. Sprites and font bitmaps live in pixels.json; the font is
Pixel Operator (CC0).
"""
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "assets"
PIX = json.loads((ROOT / "pixels.json").read_text())

# --- content ---------------------------------------------------------------

# two lines per dialogue, up to 46 characters each
HERO_LINES = [
    ("* EDGAR blocks the way!", "* Full Stack Developer from Brazil."),
    ("* Building web and mobile experiences.", "* It's super... wait, wrong game."),
    ("* Studying cybersecurity.", "* Your vulnerabilities are being analyzed."),
    ("* Biomedical Informatics student.", "* Mostly found in the frontend."),
    ("* The cat is waving at you.", "* It fills you with DETERMINATION."),
]

# file, label, caption, selected
BUTTONS = [
    ("btn-fight", "FIGHT", "Projects", True),
    ("btn-act", "ACT", "About me", False),
    ("btn-item", "ITEM", "Tech stack", False),
    ("btn-mercy", "MERCY", "Contact", False),
]

# file, section title
TITLES = [
    ("title-about", "ABOUT ME"),
    ("title-stack", "TECH STACK"),
    ("title-contact", "CONNECT WITH ME"),
]

# label, value, smaller detail line
ABOUT = [
    ("CLASS", "Biomedical Informatics student", "Working mostly on the frontend"),
    ("WEAPON", "Frontend", "Web and mobile experiences"),
    ("ARMOR", "Cybersecurity", "Vulnerability analysis and secure development"),
    ("TALK", "Cybersecurity and games", "Always happy to chat"),
]

# file, label, caption
CONTACTS = [
    ("btn-instagram", "INSTAGRAM", "@edgar.enos"),
    ("btn-linkedin", "LINKEDIN", "Let's connect"),
    ("btn-email", "EMAIL", "Send a letter"),
]

# file, label, caption: the wide button above the contacts
SITE = ("btn-site", "ENOSS.DEV", "Visit my portfolio")

# one line each, up to 30 characters
THANKS_LINES = ["* Thanks for visiting!", "* Stay determined."]

# (group title, column where it starts, [(sprite, name, flavour text)]) per row;
# a row has 7 columns
STACK = [
    [("FRONTEND", 0, [
        ("html5", "HTML5", "The bones of every page. Sans approves."),
        ("css3", "CSS3", "You centered the div. You feel powerful."),
        ("javascript", "JavaScript", "'2' + 2 = '22'. It's a feature."),
        ("react", "React", "It re-renders with DETERMINATION."),
        ("typescript", "TypeScript", "JavaScript, but it wears armor."),
        ("tailwind", "Tailwind", "class='so many classes'. Looks great."),
        ("vite", "Vite", "It was ready before you blinked."),
    ])],
    [("BACKEND", 0, [
        ("php", "PHP", "Still alive. Refuses to die."),
        ("laravel", "Laravel", "PHP put on a nice suit."),
        ("nestjs", "NestJS", "A cat guards your endpoints."),
        ("java", "Java", "A hot cup of objects. Heals 20 HP."),
        ("python", "Python", "A friendly snake. Indent carefully."),
        ("wordpress", "WordPress", "Do not update on a Friday."),
    ])],
    [("DATABASE", 0, [
        ("oracle", "Oracle", "It already knew your query."),
        ("mysql", "MySQL", "The dolphin remembers everything."),
        ("postgresql", "PostgreSQL", "An elephant never drops a table."),
    ]), ("MOBILE", 4, [
        ("flutter", "Flutter", "Widgets inside widgets inside widgets."),
        ("reactnative", "React Native", "React, but it fits in your pocket."),
        ("dart", "Dart", "Sharp. Goes well with Flutter."),
    ])],
    [("TOOLS", 0, [
        ("git", "Git", "The real SAVE point."),
        ("github", "GitHub", "You are here."),
        ("actions", "Actions", "The robots run the tests for you."),
        ("linux", "Linux", "The penguin asks for your password."),
        ("jest", "Jest", "All tests passed. Suspicious."),
        ("azure", "Azure", "Someone else's computer, but blue."),
        ("trello", "Trello", "To do. Doing. Done. To do again."),
    ])],
]

# --- pixel helpers ---------------------------------------------------------

WHITE, YELLOW, ORANGE, RED = "#ffffff", "#ffff00", "#ff7f27", "#ff0000"


def path(cells, s, ox=0, oy=0):
    """Path data for a set of (x, y) cells, merged into horizontal runs."""
    cells, out = set(cells), []
    n = lambda v: f"{v:g}"
    for x, y in sorted(cells, key=lambda c: (c[1], c[0])):
        if (x - 1, y) in cells:
            continue
        w = 1
        while (x + w, y) in cells:
            w += 1
        out.append(f"M{n(ox + x * s)} {n(oy + y * s)}h{n(w * s)}v{n(s)}h-{n(w * s)}z")
    return "".join(out)


def cells(rows, on="#"):
    return [(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c in on]


def sprite(g, s, ox=0, oy=0):
    return "".join(
        f'<path fill="{col}" d="{path(cells(g["rows"], k), s, ox, oy)}"/>'
        for k, col in g["palette"].items())


def text_width(t, s, font="bold"):
    return sum(PIX["fonts"][font][c][0] for c in t) * s


def text(t, x, y, s, fill=WHITE, font="bold", anchor="start"):
    if anchor == "middle":
        x -= text_width(t, s, font) / 2
    if anchor == "end":
        x -= text_width(t, s, font)
    pts, cx = [], 0
    for c in t:
        w, rows = PIX["fonts"][font][c]
        pts += [(cx + i, j) for i, j in cells(rows, "1")]
        cx += w
    return f'<path fill="{fill}" d="{path(pts, s, x, y)}"/>'


HEART = [".##.##.", "#######", "#######", "#######", ".#####.", "..###..", "...#..."]


def heart(s, ox=0, oy=0, fill=RED):
    return f'<path fill="{fill}" d="{path(cells(HEART), s, ox, oy)}"/>'


def svg(name, w, h, label, style, body):
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{label}" shape-rendering="crispEdges">\n'
        f"<!-- generated by scripts/generate_assets.py -->\n"
        f"<style>{style}</style>\n{body}\n</svg>\n")


def typed_box_css(n, seconds, columns):
    """n dialogues share one timeline: each is shown for 1/n of it and typed out
    by shrinking a black cover, one character column per step. The window is
    rounded down so two neighbours never show in the same frame."""
    show, typing = 100 / n, 100 / n * 0.3
    return f"""
.say{{opacity:0;animation:say {n * seconds}s step-end infinite}}
@keyframes say{{0%{{opacity:1}}{int(show * 100) / 100 - .01:.2f}%{{opacity:0}}100%{{opacity:0}}}}
.cover{{animation:type {n * seconds}s infinite}}
@keyframes type{{0%{{transform:scaleX(1);animation-timing-function:steps({columns})}}{typing:.4f}%,100%{{transform:scaleX(0)}}}}
.late{{animation-name:late}}
@keyframes late{{0%{{transform:scaleX(1)}}{typing:.4f}%{{transform:scaleX(1);animation-timing-function:steps({columns})}}{typing * 2:.4f}%,100%{{transform:scaleX(0)}}}}
"""


def cover(x, y, w, h, delay, late=False):
    """Black rect whose right edge is the local origin, so scaleX uncovers left to right.
    late: for a second line, which starts typing once the first one is done."""
    return (f'<g transform="translate({x + w} {y})"><rect class="cover{" late" if late else ""}" x="-{w}" y="0" width="{w}" height="{h}" '
            f'style="animation-delay:{delay:g}s" transform="scale(0 1)"/></g>')


# --- hero ------------------------------------------------------------------

def rects(*boxes, cut=()):
    out = {(x, y) for x0, y0, x1, y1 in boxes for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
    return out - set(cut)


def logo():
    """EDGAR in chunky slab letters; the R's bowl is left open for the SOUL."""
    E = rects((1, 0, 5, 19), (0, 0, 14, 3), (0, 16, 14, 19), (12, 0, 14, 5), (12, 14, 14, 19),
              (5, 8, 9, 11), (9, 7, 10, 12))
    D = rects((1, 0, 5, 19), (0, 0, 12, 3), (0, 16, 12, 19), (11, 2, 15, 17), (12, 1, 14, 18),
              cut=[]) | {(10, 4), (10, 15)}
    G = rects((0, 2, 4, 17), (1, 1, 5, 18), (2, 0, 15, 3), (2, 16, 15, 19), (13, 0, 15, 6),
              (11, 10, 15, 19), (8, 10, 16, 12))
    A = rects((4, 0, 12, 3), (3, 2, 6, 5), (10, 2, 13, 5), (2, 5, 6, 17), (10, 5, 14, 17),
              (2, 10, 14, 12), (0, 17, 7, 19), (9, 17, 16, 19))
    R = rects((1, 0, 5, 19), (0, 0, 16, 2), (0, 17, 6, 19), (15, 1, 18, 12), (16, 2, 19, 11),
              (5, 12, 17, 14), (10, 14, 14, 15), (11, 15, 15, 16), (12, 16, 17, 17), (13, 17, 19, 19))
    out, x = [], 0
    for letter, w in ((E, 15), (D, 16), (G, 17), (A, 17), (R, 20)):
        out.append({(cx + x, cy) for cx, cy in letter})
        x += w + 2
    r_x = x - 22
    return out, x - 2, r_x


FLOWER_BIG = [
    "..yyy...yyy..",
    ".yyyyy.yyyyy.",
    ".yyyyy.yyyyy.",
    "..yyyyyyyyy..",
    "yyy.yodoy.yyy",
    "yyyyodddoyyyy",
    "yyyyyodoyyyyy",
    ".yy.yyyyy.yy.",
    "...yyy.yyy...",
    "..yyyy.yyyy..",
    "...yy...yy...",
]
FLOWER_SMALL = [
    "..yy.yy..",
    ".yyy.yyy.",
    "..yyyyy..",
    "yy.ydy.yy",
    "yyyodoyyy",
    ".y.yyy.y.",
    "..yy.yy..",
    "..yy.yy..",
]


def flower_bed(cx, base, half, s, rng):
    """A mound of golden flowers in the footer's palette, as (back, front) layers."""
    pal = {"y": "#fcf400", "o": "#d9ae00", "d": "#7d6a00"}
    out = []
    leaves = set()
    for x in range(-half, half):
        top = int(12 * (1 - (x / half) ** 2) ** 0.5)
        for y in range(-top, 3):
            if rng.random() < 0.8:
                leaves.add((x, y))
    out.append(f'<path fill="#8a6f00" d="{path(leaves, s, cx, base)}"/>')
    spots = []
    for row, (dy, step) in enumerate(((-12, 11), (-6, 12), (0, 12))):
        reach = int(half * (0.72, 0.9, 0.98)[row])
        for x in range(-reach, reach + 1, step):
            spots.append((row, x + rng.randint(-2, 2), dy + rng.randint(-1, 1)))
    layers = ["".join(out), ""]
    for row, x, y in spots:
        f = FLOWER_BIG if rng.random() < 0.5 else FLOWER_SMALL
        w, h = len(f[0]), len(f)
        px, py = cx + (x - w // 2) * s, base + (y - h // 2) * s
        solid = set(cells(f, "yod"))
        edge = {(a + i, b + j) for a, b in solid for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))} - solid
        out = [f'<path d="{path(edge, s, px, py)}"/>']
        out += [f'<path fill="{c}" d="{path(cells(f, k), s, px, py)}"/>' for k, c in pal.items()]
        layers[row == 2] += "".join(out)
    return layers


def hero():
    W, H, rng = 840, 548, random.Random(7)
    n, sec = len(HERO_LINES), 6
    s = 6
    letters, lw, r_x = logo()
    lx, ly = (W - lw * s) // 2, 34
    # SOUL slot inside the R, and how far it is from where the intro starts
    hx, hy = lx + (r_x + 7) * s, ly + 4 * s
    dx, dy = W / 2 - 21 - hx, 250 - hy

    style = typed_box_css(n, sec, 48) + f"""
.soul{{animation:enter 1.7s linear backwards,beat 1.2s steps(1) 1.7s infinite}}
@keyframes enter{{0%{{transform:translate({dx:g}px,{dy:g}px);opacity:1}}12%{{opacity:0}}22%{{opacity:1}}32%{{opacity:0}}42%{{transform:translate({dx:g}px,{dy:g}px);opacity:1}}80%,100%{{transform:none;opacity:1}}}}
@keyframes beat{{0%{{opacity:1}}50%{{opacity:.72}}100%{{opacity:1}}}}
.l{{animation:slam .28s steps(4) backwards}}
@keyframes slam{{0%{{transform:translateY(-190px)}}100%{{transform:none}}}}
.scene{{animation:fade .9s steps(6) 2.1s backwards}}
@keyframes fade{{0%{{opacity:0}}}}
.quake{{animation:quake .3s steps(1) 2s}}
@keyframes quake{{0%{{transform:translate(0,6px)}}25%{{transform:translate(-4px,-4px)}}50%{{transform:translate(4px,2px)}}75%{{transform:translate(-2px,0)}}}}
.c{{opacity:0;animation:1.0s step-end infinite}}
.c0{{animation-name:c0}}.c1{{animation-name:c1}}.c2{{animation-name:c2}}
@keyframes c0{{0%{{opacity:1}}20%{{opacity:0}}50%{{opacity:1}}70%{{opacity:0}}}}
@keyframes c1{{0%{{opacity:0}}20%{{opacity:1}}25%{{opacity:0}}45%{{opacity:1}}50%{{opacity:0}}70%{{opacity:1}}75%{{opacity:0}}95%{{opacity:1}}}}
@keyframes c2{{0%{{opacity:0}}25%{{opacity:1}}45%{{opacity:0}}75%{{opacity:1}}95%{{opacity:0}}}}
.m{{opacity:0;animation:drift 9s linear infinite}}
@keyframes drift{{0%{{transform:none;opacity:0}}15%{{opacity:.9}}80%{{opacity:.7}}100%{{transform:translate(14px,-150px);opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.first{{opacity:1}}.c0{{opacity:1}}}}
"""
    b = [f'<rect width="{W}" height="{H}"/>', '<g class="quake">']

    # shaft of light over the flowers, like the opening of the game
    b.append('<g class="scene">')
    for top, bot, op in ((150, 330, .05), (110, 270, .06), (70, 205, .07)):
        b.append(f'<path fill="#fff6c8" opacity="{op}" shape-rendering="auto" '
                 f'd="M{W//2-top} 0H{W//2+top}L{W//2+bot} 372H{W//2-bot}z"/>')
    back, front = flower_bed(W // 2, 350, 64, 4, rng)
    b.append(back)
    cat_x, cat_y = W // 2 - 60, 212
    for i, frame in enumerate(PIX["cat"]):
        b.append(f'<g class="c c{i}">{sprite(frame, 6, cat_x, cat_y)}</g>')
    b.append(front)
    for i in range(16):
        x, y = W // 2 + rng.randint(-190, 190), rng.randint(230, 340)
        b.append(f'<rect class="m" x="{x}" y="{y}" width="4" height="4" fill="#fff3a0" '
                 f'style="animation-delay:{-rng.random() * 9:.1f}s"/>')
    b.append('</g>')

    for i, letter in enumerate(letters):
        b.append(f'<path class="l" fill="#fff" style="animation-delay:{1.35 + i * .13:.2f}s" d="{path(letter, s, lx, ly)}"/>')
    b.append(f'<g class="scene">{text("FULL STACK DEVELOPER", W / 2, 164, 2, YELLOW, anchor="middle")}</g>')
    b.append(f'<g class="soul">{heart(s, hx, hy)}</g>')

    # dialogue box
    b.append('<g class="scene">')
    b.append(f'<rect x="23" y="381" width="{W-46}" height="106" stroke="#fff" stroke-width="6"/>')
    for i, pair in enumerate(HERO_LINES):
        delay = round(2.1 + i * sec - (n * sec if i else 0), 1)  # after the intro
        b.append(f'<g class="say{" first" if not i else ""}" style="animation-delay:{delay}s">')
        for j, line in enumerate(pair):
            assert len(line) <= 46, line
            y = 393 + j * 40
            b.append(text(line, 44, y, 2, font="mono"))
            b.append(cover(44, y, 768, 38, delay, late=j == 1))
        b.append('</g>')
    b.append('</g>')

    # stats
    b.append('<g class="scene">')
    b.append(text("EDGAR", 26, 504, 2))
    b.append(text("LV 1", 190, 504, 2))
    b.append(text("HP", 340, 508, 1.5))
    b.append(f'<rect x="378" y="506" width="110" height="28" fill="{YELLOW}"/>')
    b.append(text("20 / 20", 506, 504, 2))
    b.append(text("BRAZIL", W - 26, 504, 2, anchor="end"))
    b.append('</g></g>')
    svg("hero", W, H, "EDGAR, Full Stack Developer from Brazil: an Undertale encounter with a waving cat on golden flowers",
        style, "\n".join(b))


# --- buttons ---------------------------------------------------------------

BTN_ICONS = {
    "ACT": ["...#......", "...#...#..", ".#.#..#...", "..##.#....", "####......", "..##.#....", ".#.#..#...", "...#...#..", "...#......"],
    "ITEM": ["...####...", "..#....#..", "..#....#..", ".########.", "##########", "##########", "##########", "##########", ".########."],
    "MERCY": ["##......##", ".##....##.", "..##..##..", "...####...", "....##....", "...####...", "..##..##..", ".##....##.", "##......##"],
}


def buttons():
    W, H = 204, 96
    for name, label, caption, selected in BUTTONS:
        col = YELLOW if selected else ORANGE
        tw = text_width(label, 2)
        x = (W - (30 + 12 + tw)) / 2
        icon = (f'<g class="p">{heart(4, x, 19)}</g>' if selected
                else f'<path fill="{col}" d="{path(cells(BTN_ICONS[label]), 3, x, 19)}"/>')
        style = ("@media (prefers-reduced-motion:no-preference){.p{animation:p 1.2s steps(1) infinite}"
                 "@keyframes p{50%{opacity:.6}}}" if selected else "")
        svg(name, W, H, f"{label}: {caption}", style,
            f'<rect width="{W}" height="{H}"/>'
            f'<rect x="3" y="3" width="{W-6}" height="58" stroke="{col}" stroke-width="4"/>'
            f'{icon}{text(label, x + 42, 16, 2, col)}'
            f'{text(caption, W / 2, 67, 1.5, WHITE, anchor="middle")}')


def titles():
    """Section headings: the title between two golden flowers and dotted lines."""
    W, H, s = 840, 68, 4
    pal = {"y": "#fcf400", "o": "#d9ae00", "d": "#7d6a00"}
    fw = len(FLOWER_SMALL[0]) * s
    for name, title in TITLES:
        half = text_width(title, 3) / 2
        b = [f'<rect width="{W}" height="{H}"/>', text(title, W / 2, 10, 3, anchor="middle")]
        for x in (W / 2 - half - 24 - fw, W / 2 + half + 24):
            b.append(sprite({"palette": pal, "rows": FLOWER_SMALL}, s, x, 18))
        # dots run outwards from the flowers so both sides mirror each other
        reach = int((W / 2 - half - 24 - fw - 16 - 24) // 12)
        for i in range(reach):
            d = half + 24 + fw + 16 + i * 12
            b += [f'<rect x="{x:g}" y="32" width="4" height="4" fill="#fff"/>' for x in (W / 2 - d - 4, W / 2 + d)]
        svg(name, W, H, title.title(), "", "\n".join(b))


# the SAVE point, in its two twinkling frames
STAR = [[
    ".......#.......",
    ".......#.......",
    "......###......",
    "......###......",
    "..#..#####..#..",
    "...#########...",
    "...#########...",
    ".#############.",
    "...#########...",
    "...#########...",
    "..#..#####..#..",
    "......###......",
    "......###......",
    ".......#.......",
    ".......#.......",
], [
    "...............",
    "...............",
    ".......#.......",
    ".......#.......",
    "......###......",
    ".....#####.....",
    "....#######....",
    "..###########..",
    "....#######....",
    ".....#####.....",
    "......###......",
    ".......#.......",
    ".......#.......",
    "...............",
    "...............",
]]


def about():
    W, row_h, top, sec = 840, 76, 24, 2.5
    n = len(ABOUT)
    H = top * 2 + n * row_h - 6
    style = f"""
.on{{opacity:0;animation:on {n * sec:g}s step-end infinite}}
@keyframes on{{0%{{opacity:1}}{100 / n - .01:.2f}%{{opacity:0}}100%{{opacity:0}}}}
.s1{{opacity:0}}
.s0,.s1{{animation:s 1s step-end infinite}}
.s1{{animation-delay:-.5s}}
@keyframes s{{0%{{opacity:1}}49.99%{{opacity:0}}100%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.first{{opacity:1}}}}
"""
    b = [f'<rect x="3" y="3" width="{W-6}" height="{H-6}" stroke="#fff" stroke-width="6"/>']
    for i, (label, value, detail) in enumerate(ABOUT):
        y, delay = top + i * row_h, i * sec - (n * sec if i else 0)
        b.append(text(label, 66, y, 2))
        b.append(text(value, 214, y, 2))
        b.append(text(detail, 214, y + 35, 1.5, "#b0b0b0"))
        b.append(f'<g class="on{"" if i else " first"}" style="animation-delay:{delay:g}s">'
                 f'{heart(3, 32, y + 7)}{text(label, 66, y, 2, YELLOW)}</g>')
    for i, frame in enumerate(STAR):
        b.append(f'<path class="s{i}" fill="{YELLOW}" d="{path(cells(frame), 6, W - 126, 36)}"/>')
    svg("about-me", W, H, "About me: " + "; ".join(f"{l.title()}: {v}. {d}" for l, v, d in ABOUT), style, "\n".join(b))


CONTACT_ICONS = {
    "INSTAGRAM": ({"p": "#e1306c", "o": "#fcaf45", "v": "#a040c8"}, [
        ".vvvvvvvvvv.",
        "vv........vv",
        "v.......v..v",
        "p...pppp...p",
        "p..p....p..p",
        "p..p....p..p",
        "p..p....p..p",
        "p..p....p..p",
        "p...pppp...p",
        "o..........o",
        "oo........oo",
        ".oooooooooo.",
    ]),
    "LINKEDIN": ({"b": "#0a78d0", "w": "#ffffff"}, [
        "bbbbbbbbbbbb",
        "bbwwbbbbbbbb",
        "bbwwbbbbbbbb",
        "bbbbbbbbbbbb",
        "bbwwbwwwwwbb",
        "bbwwbwwwwwwb",
        "bbwwbwwbbwwb",
        "bbwwbwwbbwwb",
        "bbwwbwwbbwwb",
        "bbwwbwwbbwwb",
        "bbwwbwwbbwwb",
        "bbbbbbbbbbbb",
    ]),
    # a letter sealed with the SOUL
    "EMAIL": ({"w": "#ffffff", "r": RED}, [
        "............",
        "wwwwwwwwwwww",
        "ww........ww",
        "w.w......w.w",
        "w..rr..rr..w",
        "w..rrrrrr..w",
        "w..rrrrrr..w",
        "w...rrrr...w",
        "w....rr....w",
        "w..........w",
        "wwwwwwwwwwww",
        "............",
    ]),
}


def site():
    """Yellow like a selected option, with the twinkling SAVE star."""
    W, H = 824, 96
    name, label, caption = SITE
    x = (W - (45 + 14 + text_width(label, 2))) / 2
    style = """
.s1{opacity:0}
@media (prefers-reduced-motion:no-preference){.s0,.s1{animation:s 1s step-end infinite}.s1{animation-delay:-.5s}}
@keyframes s{0%{opacity:1}49.99%{opacity:0}100%{opacity:0}}
"""
    star = "".join(f'<path class="s{i}" fill="{YELLOW}" d="{path(cells(fr), 3, x, 10)}"/>' for i, fr in enumerate(STAR))
    svg(name, W, H, f"{label}: {caption}", style,
        f'<rect width="{W}" height="{H}"/>'
        f'<rect x="3" y="3" width="{W-6}" height="58" stroke="{YELLOW}" stroke-width="4"/>'
        f'{star}{text(label, x + 59, 16, 2, YELLOW)}'
        f'{text(caption, W / 2, 67, 1.5, WHITE, anchor="middle")}')


def contacts():
    W, H = 272, 96
    for name, label, caption in CONTACTS:
        palette, rows = CONTACT_ICONS[label]
        x = (W - (36 + 12 + text_width(label, 2))) / 2
        svg(name, W, H, f"{label}: {caption}", "",
            f'<rect width="{W}" height="{H}"/>'
            f'<rect x="3" y="3" width="{W-6}" height="58" stroke="{ORANGE}" stroke-width="4"/>'
            f'{sprite({"palette": palette, "rows": rows}, 3, x, 14)}{text(label, x + 48, 16, 2, ORANGE)}'
            f'{text(caption, W / 2, 67, 1.5, WHITE, anchor="middle")}')


def thanks():
    W, H, sec, cols = 600, 76, 5, 30
    n = len(THANKS_LINES)
    style = typed_box_css(n, sec, cols) + """
.p{animation:p 1.2s steps(1) infinite}
@keyframes p{50%{opacity:.6}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.first{opacity:1}}
"""
    b = [f'<rect x="3" y="3" width="{W-6}" height="{H-6}" stroke="#fff" stroke-width="6"/>',
         f'<g class="p">{heart(4, 30, 24, "#00c000")}</g>']
    for i, line in enumerate(THANKS_LINES):
        assert len(line) <= cols, line
        delay = i * sec - (n * sec if i else 0)
        b.append(f'<g class="say{"" if i else " first"}" style="animation-delay:{delay}s">'
                 f'{text(line, 76, 20, 2, font="mono")}{cover(76, 20, cols * 16, 38, delay)}</g>')
    svg("thanks", W, H, "Thanks for visiting!", style, "\n".join(b))


# --- tech stack ------------------------------------------------------------

def stack():
    W, row_h, top, sec, col = 840, 158, 20, 2.5, 112
    groups = [(r, *g) for r, row in enumerate(STACK) for g in row]
    items = [(r, c0 + c, *it) for r, _, c0, its in groups for c, it in enumerate(its)]
    n = len(items)
    box_h = len(STACK) * row_h + 24
    H = box_h + 12 + 112
    left = lambda c: 32 + c * col
    show = 100 / n

    style = typed_box_css(n, sec, 48) + f"""
.on{{opacity:0;animation:say {n * sec:g}s step-end infinite}}
.i{{animation:hop {n * sec:g}s infinite}}
@keyframes hop{{0%{{transform:none;animation-timing-function:steps(2)}}{show*.06:.3f}%{{transform:translateY(-8px);animation-timing-function:steps(2)}}{show*.13:.3f}%,100%{{transform:none}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.first{{opacity:1}}}}
"""
    b = [f'<rect width="{W}" height="{H}"/>',
         f'<rect x="3" y="3" width="{W-6}" height="{box_h-6}" stroke="#fff" stroke-width="6"/>']
    for r, title, c0, _ in groups:
        b.append(text(f"* {title}", left(c0), top + r * row_h, 2))
        if r and not c0:
            b.append(f'<path stroke="#444" stroke-width="2" stroke-dasharray="6 6" d="M32 {top + r * row_h - 7}H{W-32}"/>')
    y0 = box_h + 12
    b.append(f'<rect x="3" y="{y0+3}" width="{W-6}" height="106" stroke="#fff" stroke-width="6"/>')
    for k, (r, c, key, name, desc) in enumerate(items):
        assert len(desc) <= 46, desc
        x, y = left(c) + 52, top + r * row_h + 40
        delay = k * sec - (n * sec if k else 0)
        d, first = f'style="animation-delay:{delay:g}s"', "" if k else " first"
        b.append(f'<g class="i" {d}>{sprite(PIX["icons"][key], 3, x - 36, y)}</g>')
        b.append(text(name, x, y + 76, 1.5, anchor="middle"))
        b.append(f'<g class="on{first}" {d}>{text(name, x, y + 76, 1.5, YELLOW, anchor="middle")}'
                 f'{heart(3, x - 62, y + 26)}</g>')
        b.append(f'<g class="say{first}" {d}>{text("* " + name, 26, y0 + 15, 2, YELLOW, "mono")}'
                 f'{text("  " + desc, 26, y0 + 55, 2, font="mono")}{cover(26, y0 + 55, 768, 38, delay)}</g>')
    svg("tech-stack", W, H, "Tech stack: " + "; ".join(
        f"{t.title()}: {', '.join(i[1] for i in its)}" for _, t, _, its in groups), style, "\n".join(b))


if __name__ == "__main__":
    hero()
    buttons()
    titles()
    about()
    site()
    contacts()
    thanks()
    stack()
