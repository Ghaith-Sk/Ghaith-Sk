"""
Generates the SVG graphics for a GitHub profile README.

Edit the CONFIG section, then run:   python3 build.py
Everything lands in ./assets/ and README.md points at it.

GitHub strips CSS and scripts from README HTML, but an SVG loaded through
<img> keeps its own styles and animations. That is the whole trick behind
"fancy" profiles: the design lives inside SVG images.
"""
from pathlib import Path
from xml.sax.saxutils import escape
import textwrap

# ───────────────────────────── CONFIG ─────────────────────────────
NAME = "Ghaith Skhiri"
TAGLINE = [  # right-hand blurb in the banner, one line per item
    "I build things with data,",
    "machine learning and code,",
    "and point them at finance.",
]
NOW = "Now · M.Sc. Financial Engineering @ EPFL · Data Analysis intern @ UNDP"

# Colours (change ACCENT to make it yours)
BG, PANEL, BORDER = "#0d1117", "#0f141b", "#30363d"
TEXT, MUTED = "#e6edf3", "#8b949e"
ACCENT = "#ff4d4d"      # career line + primary button (EPFL-ish red)
EDU = "#58a6ff"         # education line
SIDE = "#f0883e"        # projects line
LIVE = "#3fb950"        # the "now" dot

# Timeline. x is 0..1 across the track. line = "edu" | "career" | "side".
# pos = "above" | "below" places the label (default: career above, side below).
CAREER_BRANCH_X = 0.21  # where the career line splits off the education line
SIDE_BRANCH_X = 0.56    # where the projects line splits off
END_X = 0.95            # where the "now" capsule sits
SIDE_END_X = 0.915
STATIONS = [
    dict(line="edu",    x=0.07, pos="above", title="EPFL",            sub="B.Sc. Computer Science · 2022"),
    dict(line="edu",    x=0.45, pos="below", title="HKUST",           sub="Exchange year · Hong Kong · 2025"),
    dict(line="career", x=0.33, title="EPFL",               sub="Student assistant · 2023"),
    dict(line="career", x=0.75, title="UNDP · RBAS",        sub="Data analysis intern · 2026"),
    dict(line="side",   x=0.635, title="Swissquote Wallet", sub="Hackathon · Oct 2026"),
    dict(line="side",   x=0.765, pos="below2", title="Wall Street & the game", sub="ADA data story · 2026"),
    dict(line="side",   x=0.895, title="Mario Kart Assist", sub="ML project · 2026"),
]
NOW_LABEL = ("EPFL M.Sc. + UNDP", "now")
LEGEND = [("career", "career"), ("edu", "education"), ("side", "projects")]

# Link buttons: (label, icon, primary?)  — hrefs are set in README.md
BUTTONS = [
    ("CV", "doc", True),
    ("LinkedIn", "linkedin", False),
    ("Email", "mail", False),
]

# Project cards. stats: up to 2 (big number, caption). Leave [] to show tags instead.
# deco: spark | nodes | wave | keys | grid ; color: ACCENT | EDU | SIDE
CARDS = [
    dict(slug="mariokart", kicker="Machine learning · EPFL · 2026", title="Mario Kart Assist",
         desc="RL agent that tells blind players when to steer in Super Mario Kart, through audio cues.",
         stats=[("20 / 20", "races finished, word cues"), ("17 → 8", "wall hits with tones")],
         deco="wave", color=ACCENT),
    dict(slug="ada", kicker="Data story · EPFL ADA", title="Does Wall Street watch the game?",
         desc="Event study: do Super Bowls and World Cups change how much the market trades?",
         stats=[("196", "stocks & funds"), ("21 + 6", "Super Bowls + World Cups")],
         deco="spark", color=EDU),
    dict(slug="wallet", kicker="Hackathon · Swissquote · 2026", title="Swissquote Wallet",
         desc="Self-custody crypto wallet: Face ID login, gasless USDC, recovery when the phone is lost.",
         stats=[("2 of 3", "MPC key shares to sign"), ("5", "demo acts on live testnets")],
         deco="keys", color=SIDE),
    dict(slug="derma", kicker="Deep learning · PyTorch", title="DermaMNIST classifier",
         desc="CNN vs MLP for sorting skin-lesion images into seven diagnostic classes.",
         stats=[("73.7%", "CNN test accuracy"), ("9,012", "dermoscopic images")],
         deco="grid", color=ACCENT),
]
# ──────────────────────────────────────────────────────────────────

SANS = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'JetBrains Mono', Menlo, Consolas, monospace"
OUT = Path(__file__).parent / "assets"
OUT.mkdir(exist_ok=True)
e = escape


def text_w(s, size, mono=False, bold=False):
    """Rough text width; good enough for sizing pills."""
    k = 0.60 if mono else (0.54 if bold else 0.52)
    return len(s) * size * k


def dots(w, h, step=22):
    return (f'<pattern id="dots" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
            f'<circle cx="1" cy="1" r="1" fill="#ffffff" opacity="0.05"/></pattern>'
            f'<rect width="{w}" height="{h}" fill="url(#dots)"/>')


# ───────────── hero banner with the metro-map timeline ─────────────
def hero():
    W, H = 1200, 610
    x0, x1 = 70, 1110                     # track extents
    X = lambda f: x0 + f * (x1 - x0)
    y_edu, y_car, y_side = 410, 352, 468
    ys = dict(edu=y_edu, career=y_car, side=y_side)
    col = dict(edu=EDU, career=ACCENT, side=SIDE)
    bx, b2, ex, sx = X(CAREER_BRANCH_X), X(SIDE_BRANCH_X), X(END_X), X(SIDE_END_X)

    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
         f'''<style>
  .sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}}
  .ln{{fill:none;stroke-width:6;stroke-linecap:round;stroke-linejoin:round;
       stroke-dasharray:1400;stroke-dashoffset:1400;animation:draw 1.6s ease-out forwards}}
  .l2{{animation-delay:.35s}} .l3{{animation-delay:.6s}}
  .st{{opacity:0;animation:pop .4s ease-out forwards}}
  .pulse{{animation:pulse 2s ease-in-out infinite;transform-origin:center;transform-box:fill-box}}
  @keyframes draw{{to{{stroke-dashoffset:0}}}}
  @keyframes pop{{to{{opacity:1}}}}
  @keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
  @media (prefers-reduced-motion: reduce){{.ln{{animation:none;stroke-dashoffset:0}}.st{{animation:none;opacity:1}}.pulse{{animation:none}}}}
</style>''',
         f'<rect width="{W}" height="{H}" rx="14" fill="{PANEL}"/>', dots(W, H),
         # heading
         f'<text x="{x0}" y="92" class="sans" font-size="30" font-weight="700" fill="{TEXT}">Hi, I\'m</text>',
         f'<text x="{x0-4}" y="178" class="sans" font-size="92" font-weight="800" letter-spacing="-3" fill="{TEXT}">{e(NAME)}</text>',
         f'<circle cx="{x0+8}" cy="226" r="6" fill="{LIVE}" class="pulse"/>',
         f'<text x="{x0+24}" y="232" class="mono" font-size="17" fill="{MUTED}">{e(NOW)}</text>']
    for i, line in enumerate(TAGLINE):
        p.append(f'<text x="{W-70}" y="{88+i*34}" text-anchor="end" class="sans" font-size="24" fill="{TEXT}" opacity=".9">{e(line)}</text>')

    # lines
    p.append(f'<path class="ln" stroke="{EDU}" d="M{x0},{y_edu} H{ex}"/>')
    p.append(f'<path class="ln l2" stroke="{ACCENT}" d="M{bx},{y_edu} L{bx+50},{y_car} H{ex}"/>')
    p.append(f'<path class="ln l3" stroke="{SIDE}" d="M{b2},{y_edu} L{b2+50},{y_side} H{sx}"/>')
    p.append(f'<line x1="{sx}" y1="{y_side-12}" x2="{sx}" y2="{y_side+12}" stroke="{SIDE}" stroke-width="6" stroke-linecap="round" class="st" style="animation-delay:1.6s"/>')

    # stations
    for i, s in enumerate(STATIONS):
        x, y = X(s["x"]), ys[s["line"]]
        d = f'style="animation-delay:{0.9+i*0.12:.2f}s"'
        p.append(f'<g class="st" {d}><circle cx="{x}" cy="{y}" r="9" fill="{PANEL}" stroke="{TEXT}" stroke-width="3.5"/>')
        pos = s.get("pos", "below" if s["line"] == "side" else "above")
        if pos == "below2":       # second row, for crowded stretches
            p.append(f'<line x1="{x}" y1="{y+12}" x2="{x}" y2="{y+70}" stroke="{BORDER}" stroke-width="1.5"/>')
            ty, sy = y + 94, y + 116
        elif pos == "below":
            ty, sy = y + 40, y + 62
        else:                     # labels above
            ty, sy = y - 44, y - 22
        p.append(f'<text x="{x}" y="{ty}" text-anchor="middle" class="sans" font-size="19" font-weight="700" fill="{TEXT}">{e(s["title"])}</text>')
        p.append(f'<text x="{x}" y="{sy}" text-anchor="middle" class="mono" font-size="14" fill="{MUTED}">{e(s["sub"])}</text></g>')

    # "now" capsule spanning career + education lines
    p.append(f'<g class="st" style="animation-delay:1.7s">'
             f'<rect x="{ex-14}" y="{y_car-18}" width="28" height="{y_edu-y_car+36}" rx="14" fill="{PANEL}" stroke="{ACCENT}" stroke-width="4"/>'
             f'<text x="{ex}" y="{y_car-50}" text-anchor="middle" class="sans" font-size="19" font-weight="700" fill="{TEXT}">{e(NOW_LABEL[0])}</text>'
             f'<text x="{ex}" y="{y_car-28}" text-anchor="middle" class="mono" font-size="14" fill="{LIVE}">{e(NOW_LABEL[1])}</text></g>')

    # legend
    lx, ly = 70, 490
    for i, (k, lab) in enumerate(LEGEND):
        c = col[k]
        yy = ly + i * 26
        p.append(f'<rect x="{lx}" y="{yy-5}" width="28" height="5" rx="2.5" fill="{c}"/>'
                 f'<text x="{lx+38}" y="{yy+1}" class="mono" font-size="14" fill="{MUTED}">{lab}</text>')
    p.append('</svg>')
    (OUT / "timeline.svg").write_text("\n".join(p))


# ───────────────────────────── buttons ─────────────────────────────
ICONS = {
    "globe": lambda c: f'<circle cx="11" cy="11" r="9" fill="none" stroke="{c}" stroke-width="2"/><ellipse cx="11" cy="11" rx="4" ry="9" fill="none" stroke="{c}" stroke-width="2"/><path d="M2 11h18" stroke="{c}" stroke-width="2"/>',
    "doc": lambda c: f'<path d="M5 2h8l5 5v13H5z" fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round"/><path d="M8 11h7M8 15h7" stroke="{c}" stroke-width="2"/>',
    "linkedin": lambda c: f'<rect x="2" y="2" width="18" height="18" rx="3" fill="none" stroke="{c}" stroke-width="2"/><path d="M7 9v7M7 6.2v.1M11 16v-7M11 12c0-3 5-3.5 5 0v4" stroke="{c}" stroke-width="2" stroke-linecap="round" fill="none"/>',
    "mail": lambda c: f'<rect x="2" y="4" width="18" height="14" rx="2" fill="none" stroke="{c}" stroke-width="2"/><path d="M3 5l8 7 8-7" fill="none" stroke="{c}" stroke-width="2"/>',
    "github": lambda c: f'<circle cx="11" cy="11" r="9" fill="none" stroke="{c}" stroke-width="2"/><path d="M8 19v-3c0-1 .5-1.5 1-2-2-.3-4-1-4-4 0-1 .4-1.8 1-2.4-.1-.4-.3-1.4.1-2.6 0 0 1-.3 2.8 1a8 8 0 0 1 4.2 0c1.8-1.3 2.8-1 2.8-1 .4 1.2.2 2.2.1 2.6.6.6 1 1.4 1 2.4 0 3-2 3.7-4 4 .5.5 1 1 1 2v3" fill="none" stroke="{c}" stroke-width="1.6"/>',
}


def button(label, icon, primary):
    h, fs = 52, 20
    w = int(28 + 22 + 12 + text_w(label, fs, bold=True) + 28)
    fg = "#111" if primary else TEXT
    bg = f'fill="{ACCENT}"' if primary else f'fill="{BG}" stroke="{BORDER}" stroke-width="1.5"'
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
           f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{h/2-1}" {bg}/>'
           f'<g transform="translate(26 {h/2-11})">{ICONS[icon](fg)}</g>'
           f'<text x="{26+22+12}" y="{h/2+7}" font-family="{SANS}" font-size="{fs}" font-weight="700" fill="{fg}">{e(label)}</text></svg>')
    (OUT / f"btn-{label.lower()}.svg").write_text(svg)


# ───────────────────────────── cards ─────────────────────────────
def deco(kind, c):
    path = lambda pts: " ".join(f"{'M' if i == 0 else 'L'}{x},{y}" for i, (x, y) in enumerate(pts))
    if kind == "spark":
        d = path([(0, 40), (14, 30), (26, 36), (40, 20), (54, 28), (68, 12), (82, 18), (100, 2)])
        return (f'<path d="{d} L100,48 L0,48Z" fill="{c}" opacity=".10"/>'
                f'<path d="{d}" fill="none" stroke="{c}" stroke-width="2.5" stroke-linejoin="round"/>'
                f'<circle cx="100" cy="2" r="4" fill="{c}"/>')
    if kind == "wave":   # audio-cue bars
        hs = [10, 22, 34, 18, 44, 28, 14, 38, 24, 8]
        return "".join(f'<rect x="{i*10}" y="{24-h/2}" width="5" height="{h}" rx="2.5" fill="{c}" opacity="{.35+.065*i:.2f}"/>'
                       for i, h in enumerate(hs))
    if kind == "keys":   # 2-of-3 key shares
        return (f'<path d="M18,38 L50,8 L82,38 Z" fill="none" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="4 4"/>'
                f'<circle cx="18" cy="38" r="9" fill="{c}"/><circle cx="50" cy="8" r="9" fill="{c}"/>'
                f'<circle cx="82" cy="38" r="9" fill="{PANEL}" stroke="{MUTED}" stroke-width="2"/>')
    if kind == "grid":   # pixel image
        import random
        rnd = random.Random(7)
        return "".join(f'<rect x="{x*12}" y="{y*12}" width="10" height="10" rx="2" fill="{c}" opacity="{rnd.choice([.12,.25,.45,.8])}"/>'
                       for x in range(8) for y in range(4))
    d = path([(0, 40), (28, 6), (56, 34), (92, 10)])
    return (f'<path d="{d}" fill="none" stroke="{c}" stroke-width="2.5"/>'
            + "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="{PANEL}" stroke="{MUTED}" stroke-width="2"/>' for x, y in [(0, 40), (28, 6), (56, 34)])
            + f'<circle cx="92" cy="10" r="6" fill="{c}"/>')


def card(c):
    W, H = 600, 320
    dot = c.get("color", ACCENT)
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
         f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="{PANEL}" stroke="{BORDER}" stroke-width="1.5"/>',
         f'<circle cx="40" cy="48" r="5" fill="{dot}"/>',
         f'<text x="54" y="54" font-family="{MONO}" font-size="16" fill="{MUTED}">{e(c["kicker"])}</text>',
         f'<g transform="translate({W-140} 28)">{deco(c["deco"], dot)}</g>',
         f'<text x="36" y="136" font-family="{SANS}" font-size="{36 if len(c["title"]) < 24 else 30}" font-weight="800" letter-spacing="-1" fill="{TEXT}">{e(c["title"])}</text>']
    for i, line in enumerate(textwrap.wrap(c["desc"], 54)[:2]):
        p.append(f'<text x="36" y="{176+i*28}" font-family="{SANS}" font-size="19" fill="{MUTED}">{e(line)}</text>')
    p.append(f'<line x1="36" y1="234" x2="{W-36}" y2="234" stroke="{BORDER}"/>')
    if c["stats"]:
        for i, (big, cap) in enumerate(c["stats"][:2]):
            x = 36 + i * 260
            p.append(f'<text x="{x}" y="278" font-family="{SANS}" font-size="38" font-weight="800" fill="{dot}">{e(big)}</text>'
                     f'<text x="{x}" y="302" font-family="{MONO}" font-size="15" fill="{MUTED}">{e(cap)}</text>')
    else:
        x = 36
        for t in c["tags"]:
            w = text_w(t, 15, mono=True) + 28
            p.append(f'<rect x="{x}" y="256" width="{w}" height="34" rx="17" fill="none" stroke="{BORDER}" stroke-width="1.5"/>'
                     f'<text x="{x+14}" y="278" font-family="{MONO}" font-size="15" fill="{TEXT}">{e(t)}</text>')
            x += w + 10
    p.append('</svg>')
    (OUT / f"card-{c['slug']}.svg").write_text("\n".join(p))


if __name__ == "__main__":
    hero()
    for b in BUTTONS:
        button(*b)
    for c in CARDS:
        card(c)
    print("Wrote", sorted(f.name for f in OUT.iterdir()))
