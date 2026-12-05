"""Build the profile README and its spiral-engraved drawings.

Run from anywhere:  python3 profile/src/build.py
Writes README.md (repo root) and profile/NNN-<key>.svg. No dependencies beyond Python 3.
See .claude/CLAUDE.md for how the effect works and how to add a project.
"""
import base64, html, math, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'profile'
FONT = Path(__file__).resolve().parent / 'ibm-plex-mono-400.woff2'   # subset: only what abbreviate.el's drawing needs
GH = 'https://github.com/VernonGrant/'

# ---------- copy ----------
HEAD = ['Engineer was the job title.', 'Making was always the job.']
INTRO = ('I’ve been making software since 2013, most of it for the love of it: Emacs packages, '
         'colour themes, small C tools, a podcast about Emacs. In 2026 the way I work changed. '
         'AI agents write most of the code now. What’s left is what mattered all along: deciding '
         'what’s worth making, and not letting it go until it’s great.')
# Steve Jobs, verbatim from book.stevejobsarchive.com. Lines are broken by hand to fit QW at 25px
# Plex Serif Light Italic; re-break them (and re-subset the fonts) if the words change.
QUOTE = [['There’s lots of ways to be, as a person. And some people',
          'express their deep appreciation in different ways. But one',
          'of the ways that I believe people express their appreciation',
          'to the rest of humanity is to make something wonderful',
          'and put it out there.'],
         ['And you never meet the people. You never shake their hands.',
          'You never hear their story or tell yours. But somehow,',
          'in the act of making something with a great deal of care',
          'and love, something’s transmitted there. And it’s a way',
          'of expressing to the rest of our species our deep appreciation.',
          'So we need to be true to who we are and remember',
          'what’s really important to us.']]
QUOTE_STRONG = ['make something wonderful', 'and put it out there.']   # set in the heavier italic
QUOTE_BY = 'Steve Jobs · Apple employee meeting · October 23, 2007'
S1 = ('2013–2025', 'Tools I wanted to exist. Every line typed myself.')
S2 = ('Made with agents', '2026 →', 'Agents write the code. Everyone has agents. Where’s the moat?')

# Made by hand: (drawing key, year, name, stars, description)
PAST = [
    ('break', '2014', 'break', '12 ★', 'An Atom package that reminds you to take breaks. My first public project.'),
    ('animations', '2021', 'effective-code-animations-engine', '', 'A C engine for educational animations.'),
    ('blkh', '2021', 'blkh', '', 'Block and unblock hosts, in C.'),
    ('manual', '2022', 'gnu-c-language-manual', '695 ★', 'Richard Stallman’s GNU C Language Intro and Reference, mirrored in Markdown and PDF.'),
    ('keys', '2022', 'emacs-keyboard-shortcuts', '116 ★', 'The Emacs keys I use every day.'),
    ('sidekick', '2022', 'sidekick.el', '37 ★', 'Information about the symbol at point, in one window.'),
    ('abbrev', '2022', 'abbreviate.el', '6 ★', 'Abbreviates the word at point.'),
    ('themes', '2022 →', 'think-theme.el', '', 'A low-contrast dark theme for Emacs. Also nobs-theme, volcano-theme, tango-now-theme and classic-theme.el.'),
    ('jsn', '2022', 'jsn.c', '2 ★', 'A small JSON utility for config files, in C.'),
    ('podcast', '2023', 'Discovering Emacs', '36 ★', 'A podcast about Emacs’ lesser-known features. 5\u00a0episodes.'),
    ('markup', '2024', 'guile-markup', '', 'HTML markup from Guile Scheme.'),
    ('boards', '2024', 'math-boards', '', 'Maths lessons in Guile Scheme, compiled to WASM with Hoot.'),
]
PAST_LINKS = {'break': 'break', 'animations': 'effective-code-animations-engine', 'blkh': 'blkh',
              'manual': 'gnu-c-language-manual', 'keys': 'emacs-keyboard-shortcuts', 'sidekick': 'sidekick.el',
              'abbrev': 'abbreviate.el', 'themes': 'think-theme.el', 'jsn': 'jsn.c', 'podcast': 'discovering-emacs',
              'markup': 'guile-markup', 'boards': 'math-boards'}
PRIVATE = {'animations', 'blkh', 'boards'}   # private repos: never link them

# ---------- svg ----------
SRC = FONT.parent   # Plex Serif subsets: only the characters of QUOTE and QUOTE_BY
FONTS = {'m4': ('IBM Plex Mono', FONT, 400, 'normal'),
         's3i': ('IBM Plex Serif', SRC / 'ibm-plex-serif-300i.woff2', 300, 'italic'),
         's4i': ('IBM Plex Serif', SRC / 'ibm-plex-serif-400i.woff2', 400, 'italic'),
         's4': ('IBM Plex Serif', SRC / 'ibm-plex-serif-400.woff2', 400, 'normal')}

def fontface(keys):
    out = ''
    for k in keys:
        fam, path, w, st = FONTS[k]
        b = base64.b64encode(path.read_bytes()).decode()
        out += (f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:{st};"
                f"src:url(data:font/woff2;base64,{b}) format('woff2')}}")
    return out

CSS = """
.bg{fill:#1a1a19}.pl{fill:#1a1a19}.ink{fill:#e6e1d3}.mu{fill:#9a968b}.fa{fill:#c9c9c9}
.s{fill:none;stroke:#111111;stroke-width:1.25;stroke-linecap:square}
.sm{fill:none;stroke:#8a8a8a;stroke-width:1}.sf{fill:none;stroke:#d4d4d4;stroke-width:1}
.sd{fill:none;stroke:#111111;stroke-width:1.25;stroke-dasharray:3 3}
.pf{fill:#f2f2f2}.r{fill:none;stroke:#111111;stroke-width:1.5}
.g1{fill:#dcdcdc}.g2{fill:#bdbdbd}.g3{fill:#8f8f8f}.g4{fill:#5f5f5f}.g5{fill:#2e2e2e}
.sp0{fill:none;stroke:#46443e;stroke-width:0.55}.sp1{fill:none;stroke:#e6e1d3;stroke-width:1.25}.sp2{fill:none;stroke:#e6e1d3;stroke-width:2.3}
.tx{paint-order:stroke;stroke:#1a1a19;stroke-width:4px;stroke-linejoin:round}.tx.bg{stroke:#e6e1d3;stroke-width:9px}
.mA *,.mB *{fill:none;stroke:none}
.mA .ink,.mA .g5,.mA .g4,.mA .g3,.mA .g2{fill:#fff}.mA .s,.mA .r{stroke:#fff;stroke-width:8}.mA .sd{stroke:#fff;stroke-width:7}.mA .sm{stroke:#fff;stroke-width:5}.mA .sf{stroke:#fff;stroke-width:2}
.mA .pl,.mA .bg,.mA .pf,.mA .g1{fill:#000}
.mB .ink,.mB .g5,.mB .g4{fill:#fff}.mB .s,.mB .r{stroke:#fff;stroke-width:3.5}.mB .sd{stroke:#fff;stroke-width:3}
.mB .pl,.mB .bg,.mB .pf,.mB .g1,.mB .g2,.mB .g3{fill:#000}
text{font-kerning:normal}
.t{font-family:'Schibsted Grotesk',Helvetica,Arial,sans-serif}
.m{font-family:'IBM Plex Mono',ui-monospace,Menlo,monospace;font-variant-numeric:tabular-nums}
"""

def svg(w, h, body, fonts):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<style>{fontface(fonts)}{CSS}</style><rect class="bg" width="{w}" height="{h}"/>{body}</svg>')

def write(name, s):
    (OUT / name).write_text(s + '\n')

# ---------- drawings (plate 400 x 232, origin top-left) ----------
PW, PH = 400, 232
SIZE = {'ask': (800, 464)}   # plates that aren't PW x PH
def L(x1, y1, x2, y2, c='s'): return f'<line class="{c}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>'
def R(x, y, w, h, c='s', rx=0): return f'<rect class="{c}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/>'
def C(x, y, r, c='s'): return f'<circle class="{c}" cx="{x}" cy="{y}" r="{r}"/>'
def P(d, c='s'): return f'<path class="{c}" d="{d}"/>'

def d_break():
    o = ''
    for i, (y, step) in enumerate([(76, 48), (116, 64), (156, 96)]):
        x = 56
        while x < 344:
            x2 = min(x + step - 10, 344)
            o += L(x, y, x2, y)
            if x2 < 344: o += C(x2 + 5, y, 2.5, 'ink')
            x = x2 + 10
        o += L(56, y - 6, 56, y + 6) + L(344, y - 6, 344, y + 6)
    return o

def d_animations():
    o = P('M 64 176 Q 200 24 336 120', 'sm')
    pts = []
    for i in range(7):
        t = i / 6
        x = (1 - t) ** 2 * 64 + 2 * (1 - t) * t * 200 + t * t * 336
        y = (1 - t) ** 2 * 176 + 2 * (1 - t) * t * 24 + t * t * 120
        pts.append((x, y))
    for i, (x, y) in enumerate(pts):
        o += C(round(x, 1), round(y, 1), 7, 'ink' if i == 6 else ('s' if i >= 4 else 'sm'))
    # frame strip
    for i in range(7):
        x = 116 + i * 24
        o += R(x, 196, 16, 12, 'ink' if i == 6 else 's')
    return o

def d_blkh():
    o = R(193, 109, 14, 14, 'ink')
    for i in range(8):
        a = -math.pi / 2 + i * math.pi / 4
        cx, cy = 200 + 84 * math.cos(a), 116 + 84 * math.sin(a)
        sx, sy = 200 + 14 * math.cos(a), 116 + 14 * math.sin(a)
        if i in (1, 4, 6):
            mx, my = 200 + 48 * math.cos(a), 116 + 48 * math.sin(a)
            o += L(round(sx, 1), round(sy, 1), round(mx, 1), round(my, 1))
            px, py = -math.sin(a) * 7, math.cos(a) * 7
            o += L(round(mx - px, 1), round(my - py, 1), round(mx + px, 1), round(my + py, 1))
            o += C(round(cx, 1), round(cy, 1), 7, 'sd')
        else:
            ex, ey = 200 + 77 * math.cos(a), 116 + 77 * math.sin(a)
            o += L(round(sx, 1), round(sy, 1), round(ex, 1), round(ey, 1)) + C(round(cx, 1), round(cy, 1), 7)
    return o

def d_manual():
    o = R(76, 40, 120, 152) + R(204, 40, 120, 152)
    rag = [92, 70, 84, 96, 60, 88, 76, 92, 50]
    o += R(90, 56, 64, 6, 'ink') + R(218, 56, 64, 6, 'ink')
    for i, w in enumerate(rag):
        y = 76 + i * 12
        o += L(90, y, 90 + w, y, 'sm')
        o += L(218, y, 310 if i < 8 else 218 + 50, y, 'sm')
    o += L(260, 182, 268, 182)
    return o

def d_keys():
    o = ''; k = 20; g = 5
    rows = [(12, 0), (11, 8), (10, 16)]
    x0 = 200 - (12 * (k + g) - g) / 2; y0 = 62
    hl = {(1, 3), (2, 1)}  # f (row 1 index 3), x (row 2 index 1)
    for r, (n, off) in enumerate(rows):
        for i in range(n):
            x = x0 + off + i * (k + g); y = y0 + r * (k + g)
            o += R(round(x, 1), y, k, k, 'ink' if (r, i) in hl else 's', 2)
    y = y0 + 3 * (k + g)
    o += R(round(x0, 1), y, 45, k, 'ink', 2)                      # control
    o += R(round(x0 + 50, 1), y, 32, k, 's', 2)
    o += R(round(x0 + 87, 1), y, 120, k, 's', 2)                  # space
    o += R(round(x0 + 212, 1), y, 32, k, 's', 2)
    o += R(round(x0 + 249, 1), y, 46, k, 's', 2)
    return o

def d_sidekick():
    o = R(56, 40, 288, 152) + L(250, 40, 250, 192)
    code = [(0, 90), (12, 120), (12, 64), (24, 110), (24, 82), (12, 40), (0, 20), (0, 96), (12, 130)]
    for i, (ind, w) in enumerate(code):
        y = 58 + i * 15
        o += L(70 + ind, y, 70 + ind + w, y, 'sm')
    o += R(128, 98, 30, 8, 'ink')                                 # symbol at point
    o += P('M 158 102 H 236 V 60 H 250', 's')
    o += R(262, 54, 66, 6, 'ink')
    for i, w in enumerate([60, 44, 52, 30, 56, 40]):
        o += L(262, 74 + i * 15, 262 + w, 74 + i * 15, 'sm')
    return o

def d_abbrev():
    o = ''; word = 'function'; k = 30; g = 6
    x0 = 200 - (len(word) * (k + g) - g) / 2
    keep = {0: 0, 5: 1}
    for i, ch in enumerate(word):
        x = x0 + i * (k + g)
        cls = 'ink' if i in keep else 's'
        o += R(round(x, 1), 52, k, k, cls)
        o += f'<text class="m {"bg" if i in keep else "ink"}" x="{round(x + k/2, 1)}" y="{52 + 21}" font-size="17" text-anchor="middle">{ch}</text>'
    bx0 = 200 - (2 * (k + g) - g) / 2
    for i, j in keep.items():
        tx = x0 + i * (k + g) + k / 2; bx = bx0 + j * (k + g) + k / 2
        o += P(f'M {round(tx,1)} 82 V 116 H {round(bx,1)} V 150', 's')
    for j, ch in enumerate('fn'):
        x = bx0 + j * (k + g)
        o += R(round(x, 1), 150, k, k, 's')
        o += f'<text class="m ink" x="{round(x + k/2, 1)}" y="{150 + 21}" font-size="17" text-anchor="middle">{ch}</text>'
    return o

def d_themes():
    o = ''
    ramps = [['g5', 'g5', 'g4', 'g4', 'g3', 'g3', 'g4'],
             ['g5', 'g4', 'g3', 'g2', 'g3', 'g4', 'g2'],
             ['g5', 'g3', 'g2', 'g1', 'g2', 'g3', 'g1'],
             ['g4', 'g2', 'g3', 'g1', 'g4', 'g2', 'g1'],
             ['g1', 'g2', 'g4', 'g5', 'g3', 'g5', 'g4']]
    s = 26; g = 6; x0 = 200 - (7 * (s + g) - g) / 2
    for r, ramp in enumerate(ramps):
        y = 40 + r * (s + g) if r == 0 else 40 + s + 14 + (r - 1) * (s * 0.6 + g)
        hh = s if r == 0 else s * 0.6
        for i, c in enumerate(ramp):
            o += R(round(x0 + i * (s + g), 1), round(y, 1), s, round(hh, 1), c)
    o += R(round(x0 - 6, 1), 34, 7 * (s + g) - g + 12, s + 12, 's')
    return o

def d_jsn():
    o = R(80, 110, 12, 12, 'ink')
    kids = [66, 116, 166]
    o += L(92, 116, 140, 116) + L(140, kids[0], 140, kids[-1])
    for y in kids:
        o += L(140, y, 176, y) + R(176, y - 6, 12, 12, 's')
    o += L(188, 66, 236, 66) + R(236, 63, 76, 6, 'ink')
    o += L(188, 116, 212, 116) + L(212, 96, 212, 136)
    for y, w in [(96, 52), (116, 88), (136, 40)]:
        o += L(212, y, 236, y) + R(236, y - 3, w, 6, 'ink')
    o += L(188, 166, 236, 166) + R(236, 163, 104, 6, 'ink')
    return o

def d_podcast():
    o = ''; seg = 52; gap = 12; x0 = 200 - (5 * (seg + gap) - gap) / 2
    for e in range(5):
        for i in range(13):
            x = x0 + e * (seg + gap) + i * 4 + 2
            h = 8 + 52 * abs(math.sin(i * 0.9 + e * 1.7)) * (0.55 + 0.45 * math.sin(i / 12 * math.pi))
            o += L(round(x, 1), round(116 - h / 2, 1), round(x, 1), round(116 + h / 2, 1))
        o += L(round(x0 + e * (seg + gap), 1), 172, round(x0 + e * (seg + gap) + seg, 1), 172, 'sm')
        o += L(round(x0 + e * (seg + gap), 1), 168, round(x0 + e * (seg + gap), 1), 176, 's')
    return o

def d_markup():
    o = R(80, 36, 240, 160)
    o += R(80, 36, 8, 8, 'ink')
    o += R(96, 52, 208, 28) + R(96, 52, 8, 8, 'ink')
    o += L(112, 70, 188, 70, 'sm')
    o += R(96, 88, 208, 92) + R(96, 88, 8, 8, 'ink')
    o += R(112, 104, 176, 28) + R(112, 104, 8, 8, 'ink') + L(128, 122, 250, 122, 'sm')
    o += R(112, 140, 176, 28) + R(112, 140, 8, 8, 'ink') + L(128, 158, 220, 158, 'sm')
    return o

def d_boards():
    o = ''
    for i in range(15):
        o += L(60 + i * 20, 36, 60 + i * 20, 196, 'sf')
    for j in range(9):
        o += L(60, 36 + j * 20, 340, 36 + j * 20, 'sf')
    o += L(60, 176, 340, 176) + L(200, 36, 200, 196)
    d = 'M ' + ' L '.join(f'{x} {round(176 - ((x - 200) / 20) ** 2 * 7.5, 1)}' for x in range(130, 271, 5))
    o += P(d)
    for xx in (-3, -2, 0, 2, 3):
        x = 200 + xx * 20
        o += C(x, round(176 - xx * xx * 7.5, 1), 3.5, 'ink')
    return o

def d_ask():
    # a geometric question mark on an 800 x 464 plate: a three-quarter ring, a stem dropped
    # from its lowest point, and a dot, with the construction lines left in
    cx, cy, r, t = 400, 150, 80, 14          # bowl centre, centre-line radius, half the stroke
    ro, ri = r + t, r - t
    o = C(cx, cy, r, 'sf') + L(cx - 120, cy, cx + 120, cy, 'sf') + L(cx, 34, cx, 400, 'sf')
    o += L(cx - 6, cy, cx + 6, cy, 'sm') + L(cx, cy - 6, cx, cy + 6, 'sm')
    o += P(f'M {cx - ro} {cy} A {ro} {ro} 0 1 1 {cx} {cy + ro} L {cx} {cy + ri} '
           f'A {ri} {ri} 0 1 0 {cx - ri} {cy} Z', 'ink')
    o += R(cx - t, cy + ri, 2 * t, 300 - cy - ri, 'ink')
    o += C(cx, 360, t + 2, 'ink') + C(cx, 360, t + 14, 'sf')
    o += L(cx - 150, 56, cx + 150, 56, 'sf') + L(cx - 150, 376, cx + 150, 376, 'sm')   # cap height, baseline
    for y in (56, 376):
        o += L(cx + 160, y, cx + 176, y, 's')
    o += L(cx + 168, 56, cx + 168, 376, 'sm')   # height dimension
    return o


DRAW = {'break': d_break, 'animations': d_animations, 'blkh': d_blkh, 'manual': d_manual, 'keys': d_keys,
        'sidekick': d_sidekick, 'abbrev': d_abbrev, 'themes': d_themes, 'jsn': d_jsn, 'podcast': d_podcast,
        'markup': d_markup, 'boards': d_boards, 'ask': d_ask}


# ---------- spiral engraving (after the profile portrait) ----------
SP = 3.8                      # distance between turns
FOCUS = {'blkh': (200, 116), 'keys': (140, 87), 'sidekick': (143, 102), 'abbrev': (200, 116),
         'animations': (330, 120), 'jsn': (86, 116), 'ask': (400, 150)}
def spiral(cx, cy, w=PW, h=PH):
    far = max(math.hypot(cx - x, cy - y) for x in (0, w) for y in (0, h)) + SP
    n = int(2 * far / SP) + 2
    d = f'M {cx + SP / 2:.1f} {cy}'
    for k in range(1, n):
        r = k * SP / 2
        ex = (cx - r) if k % 2 else (cx + SP / 2 + r)
        d += f' A {r:.1f} {r:.1f} 0 0 1 {ex:.1f} {cy}'
    return d

def engrave(key):
    art = DRAW[key]()
    shapes = re.sub(r'<text[^>]*>.*?</text>', '', art)
    texts = ''.join(re.findall(r'<text[^>]*>.*?</text>', art))
    texts = re.sub(r'class="m ', 'class="m tx ', texts)
    w, h = SIZE.get(key, (PW, PH))
    cx, cy = FOCUS.get(key, (w // 2, h // 2))
    sp = spiral(cx, cy, w, h)
    box = f'maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}"'
    o = f'<defs><clipPath id="cp"><rect width="{w}" height="{h}"/></clipPath>'
    o += f'<mask id="ma" {box}><rect width="{w}" height="{h}" fill="#000"/><g class="mA">{shapes}</g></mask>'
    o += f'<mask id="mb" {box}><rect width="{w}" height="{h}" fill="#000"/><g class="mB">{shapes}</g></mask>'
    o += f'<path id="sp" d="{sp}"/></defs>'
    o += '<g clip-path="url(#cp)">'
    o += '<use href="#sp" class="sp0"/>'
    o += '<use href="#sp" class="sp1" mask="url(#ma)"/>'
    o += '<use href="#sp" class="sp2" mask="url(#mb)"/>'
    o += '</g>' + texts
    return o


def plate(key):
    w, h = SIZE.get(key, (PW, PH))
    b = f'<rect class="pl" width="{w}" height="{h}"/><g>{engrave(key)}</g>'
    return svg(w, h, b, ['m4'] if key == 'abbrev' else [])

# ---------- the quote (type only, transparent, one file per GitHub theme) ----------
QW = 760
QTHEME = {'light': ('#1a1a19', '#8a857a'), 'dark': ('#e6e1d3', '#8f8a7e')}   # ink, muted

def quote(theme):
    ink, mu = QTHEME[theme]
    x0, lead, y = 96, 38, 72
    css = (f"text{{font-family:'IBM Plex Serif',Georgia,serif;font-kerning:normal}}"
           f".q{{fill:{ink};font-size:25px;font-style:italic;font-weight:300}}.q .k{{font-weight:400}}"
           f".mu{{fill:{mu}}}.by{{font-size:14px;letter-spacing:.04em}}")
    o = f'<text class="mu" x="36" y="122" font-size="112">“</text>'
    strong = list(QUOTE_STRONG)
    for p, lines in enumerate(QUOTE):
        if p: y += 16
        for line in lines:
            t = html.escape(line, quote=False)
            if strong and strong[0] in line:
                s = html.escape(strong.pop(0), quote=False)
                t = t.replace(s, f'<tspan class="k">{s}</tspan>', 1)
            o += f'<text class="q" x="{x0}" y="{y}">{t}</text>'
            y += lead
    assert not strong, strong
    y += 12
    o += f'<line x1="{x0}" y1="{y - 5}" x2="{x0 + 28}" y2="{y - 5}" stroke="{mu}" stroke-width="1"/>'
    o += f'<text class="mu by" x="{x0 + 40}" y="{y}">{html.escape(QUOTE_BY)}</text>'
    h = y + 44
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{QW}" height="{h}" viewBox="0 0 {QW} {h}">'
            f'<style>{fontface(["s3i", "s4i", "s4"])}{css}</style>{o}</svg>')

for theme in QTHEME:
    write(f'quote-{theme}.svg', quote(theme))
QUOTE_ALT = '“' + ' '.join(' '.join(p) for p in QUOTE) + '” — ' + QUOTE_BY

write('next.svg', plate('ask'))


items = []   # (section, num, file, meta, title, link, desc)
n = 0
for key, tr, title, tright, desc in PAST:
    n += 1; num = f'{n:03d}'; fn = f'{num}-{key}.svg'
    write(fn, plate(key))
    meta = ' · '.join(x for x in (num, tr, tright.replace(' ★', ' ★') if tright else '') if x)
    items.append(('hand', num, fn, meta, title, None if key in PRIVATE else GH + PAST_LINKS[key], desc))


# emphasis (applied to the README only; the source strings stay plain)
EMPH_INTRO = [('for the love of it', '<b>for the love of it</b>'),
              ('In 2026 the way I work changed.', '<em>In 2026 the way I work changed.</em>'),
              ('deciding what’s worth making, and not letting it go until it’s great.',
               '<b>deciding what’s worth making, and not letting it go until it’s great.</b>')]
EMPH_S1 = [('Every line typed myself.', '<em>Every line typed myself.</em>')]
EMPH_S2 = [('Everyone has agents.', '<em>Everyone has agents.</em>'), ('Where’s the moat?', '<b>Where’s the moat?</b>')]
EMPH_DESC = {
    'break': [('My first public project.', '<em>My first public project.</em>')],
    'gnu-c-language-manual': [('GNU C Language Intro and Reference', '<em>GNU C Language Intro and Reference</em>')],
    'Discovering Emacs': [('lesser-known features', '<em>lesser-known</em> features')],
}
def emph(text, pairs):
    for a, b in pairs:
        assert a in text, (a, text)
        text = text.replace(a, b, 1)
    return text

def readme(base):
    def img(fn, alt):
        return f'<img src="{base}{fn}" alt="{html.escape(alt)}">'
    def cell(it):
        _, num, fn, meta, title, link, desc = it
        pic = img(fn, f'Illustration for {title}')
        name = f'<b>{html.escape(title)}</b>'
        return (f'<td width="50%" valign="top">\n{pic}\n<br>\n<sub>{html.escape(meta)}</sub>\n<br>\n'
                f'{name}\n<br>\n{emph(html.escape(desc, quote=False), EMPH_DESC.get(title, []))}\n</td>')
    def table(sec):
        its = [it for it in items if it[0] == sec]
        rows = []
        for k in range(0, len(its), 2):
            pair = its[k:k + 2]
            cells = [cell(it) for it in pair]
            if len(pair) == 1: cells.append('<td width="50%"></td>')
            rows.append('<tr>\n' + '\n'.join(cells) + '\n</tr>')
        return '<table>\n' + '\n'.join(rows) + '\n</table>'
    return f"""<h1>{HEAD[0]}<br>{HEAD[1]}</h1>

<p>{emph(INTRO, EMPH_INTRO)}</p>

<picture>
<source media="(prefers-color-scheme: dark)" srcset="{base}quote-dark.svg">
<img src="{base}quote-light.svg" alt="{html.escape(QUOTE_ALT)}">
</picture>

<h2>{S1[0]}</h2>

<p>{emph(S1[1], EMPH_S1)}</p>

{table('hand')}

<h2>{S2[0]} · {S2[1]}</h2>

<p>{emph(S2[2], EMPH_S2)}</p>

{img('next.svg', 'A large question mark, engraved in one spiral')}

<hr>

<p><a href="https://vernon-grant.com">vernon-grant.com</a> · <a href="mailto:info@vernon-grant.com">info@vernon-grant.com</a> · Cape Town</p>
"""


if __name__ == '__main__':
    (ROOT / 'README.md').write_text(readme('profile/'))
    print(f'wrote README.md and {len(items)} drawings to {OUT.relative_to(ROOT)}/')
