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
S1 = ('Made by hand', '2013–2025', 'Tools I wanted to exist. Every line typed myself.')
S2 = ('Made with agents', '2026 →', 'Agents write the lines. I decide what gets made, and hold it to a high standard.')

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
# Made with agents: (drawing key, status, name, year, description, link)
FUT = [
    ('cockpit', 'In use', 'Agent cockpit', '', 'Several Claude Code agents running side by side in Emacs, with one overview of all of them.', None),
    ('mirror', 'In use', 'agent-mirror', '', 'Every running agent on my phone: read, prompt, approve, start and stop.', None),
    ('notes', 'In use', 'notes-mirror', '', 'My project notes on my phone, saved back through Emacs.', None),
    ('reviewer', 'In use', 'reviewer', '', 'Turns AI explanations of code into readable pages, with the real code beside them.', None),
    ('think', 'Ongoing', 'think-theme.el', '2026', 'Still being refined. Continues 008.', GH + 'think-theme.el'),
]

# ---------- svg ----------
FONTS = {'m4': ('IBM Plex Mono', FONT, 400)}

def fontface(keys):
    out = ''
    for k in keys:
        fam, path, w = FONTS[k]
        b = base64.b64encode(path.read_bytes()).decode()
        out += f"@font-face{{font-family:'{fam}';font-weight:{w};src:url(data:font/woff2;base64,{b}) format('woff2')}}"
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

def d_cockpit():
    o = R(72, 32, 256, 168, 'bg') + R(72, 32, 256, 168)
    rows = [(32, 20, 'o'), (52, 108, 'f'), (160, 20, 'd'), (180, 20, 'w')]
    for y, h, st in rows:
        if y > 32: o += L(72, y, 328, y)
        cy = y + 10
        if st == 'f':
            o += L(72, y, 328, y)
            for i, w in enumerate([150, 120, 180, 90, 160, 110]):
                o += L(90, y + 18 + i * 14, 90 + w, y + 18 + i * 14, 'sm')
            o += R(90, y + 96, 7, 2, 'ink')
            continue
        o += R(72, y, 256, h, 'pl') + R(72, y, 256, h)
        if st == 'o': o += C(86, cy, 3.5, 's')
        if st == 'w': o += C(86, cy, 3.5, 'ink')
        if st == 'd': o += C(86, cy, 3.5, 's') + C(86, cy, 1.5, 'ink')
        o += L(98, cy, 98 + {'o': 90, 'd': 130, 'w': 110}[st], cy, 'sm')
    return o

def d_mirror():
    o = R(56, 44, 168, 144)
    ys = [44, 80, 116, 152]
    for i, y in enumerate(ys):
        if i: o += L(56, y, 224, y)
        o += C(70, y + 18, 3.5, 'ink' if i == 1 else 's')
        o += L(82, y + 18, 82 + [90, 120, 70, 104][i], y + 18, 'sm')
    o += R(284, 40, 64, 152, 's', 10)
    for i in range(4):
        y = 62 + i * 28
        o += R(294, y, 44, 20, 's', 2)
        o += C(301, y + 10, 2, 'ink' if i == 1 else 's')
        o += P(f'M 224 {ys[i] + 18} C 254 {ys[i] + 18} 262 {y + 10} 294 {y + 10}', 'sm')
    return o

def d_notes():
    o = R(60, 52, 10, 10, 'ink')
    o += L(65, 62, 65, 172)
    for y in (84, 150):
        o += L(65, y, 92, y) + R(92, y - 5, 10, 10, 's')
    o += L(97, 89, 97, 128)
    for y in (106, 128):
        o += L(97, y, 124, y) + R(124, y - 4, 24, 8, 'ink' if y == 106 else 's')
    o += L(97, 155, 97, 172) + L(97, 172, 124, 172) + R(124, 168, 24, 8, 's')
    o += R(264, 40, 76, 152, 's', 10)
    for i, w in enumerate([40, 52, 30, 50, 44, 26]):
        o += L(276, 66 + i * 14, 276 + w, 66 + i * 14, 'sm')
    o += R(276, 160, 52, 20, 's', 2)
    o += L(152, 100, 252, 100) + P('M 246 96 L 252 100 L 246 104', 's')
    o += L(160, 112, 252, 112, 'sm') + P('M 166 108 L 160 112 L 166 116', 'sm')
    return o

def d_reviewer():
    o = R(60, 40, 120, 8, 'ink')
    for i, w in enumerate([120, 104, 116, 60, 120, 92, 110, 72]):
        y = 64 + i * 15
        o += L(60, y, 60 + w, y, 'sm')
    o += R(60, 107, 60, 4, 'ink')
    o += R(212, 36, 128, 160)
    for i, (ind, w) in enumerate([(0, 70), (10, 60), (10, 84), (20, 50), (20, 66), (10, 30), (0, 10), (0, 74), (10, 56)]):
        y = 54 + i * 16
        o += L(220, y, 226, y, 'sm')
        o += L(236 + ind, y, 236 + ind + w, y, 'sm' if not 2 <= i <= 4 else 's')
    o += P('M 340 80 H 346 V 126 H 340', 's') if False else ''
    o += R(232, 80, 104, 46, 'sd')
    o += P('M 120 109 H 196 V 103 H 232', 'sm')
    return o

def d_think():
    o = ''; n = 9; s = 30; x0 = 200 - n * s / 2
    cls = ['g5', 'g5', 'g4', 'g4', 'g4', 'g3', 'g3', 'g3', 'g2']
    for i, c in enumerate(cls):
        o += R(x0 + i * s, 70, s, 56, c)
    o += R(x0 + 4 * s, 64, s, 68, 's')
    for i in range(n * 3 + 1):
        x = x0 + i * s / 3
        o += L(x, 150, x, 150 + (10 if i % 3 == 0 else 5), 's' if i % 3 == 0 else 'sm')
    o += L(x0, 150, x0 + n * s, 150, 'sm')
    o += P(f'M {x0 + 4.5 * s - 5} 172 L {x0 + 4.5 * s} 166 L {x0 + 4.5 * s + 5} 172', 's')
    return o


DRAW = {'break': d_break, 'animations': d_animations, 'blkh': d_blkh, 'manual': d_manual, 'keys': d_keys,
        'sidekick': d_sidekick, 'abbrev': d_abbrev, 'themes': d_themes, 'jsn': d_jsn, 'podcast': d_podcast,
        'markup': d_markup, 'boards': d_boards, 'cockpit': d_cockpit, 'mirror': d_mirror, 'notes': d_notes,
        'reviewer': d_reviewer, 'think': d_think}


# ---------- spiral engraving (after the profile portrait) ----------
SP = 3.8                      # distance between turns
FOCUS = {'blkh': (200, 116), 'keys': (140, 87), 'sidekick': (143, 102), 'abbrev': (200, 116),
         'animations': (330, 120), 'jsn': (86, 116), 'think': (200, 98), 'mirror': (200, 116)}
def spiral(cx, cy):
    far = max(math.hypot(cx - x, cy - y) for x in (0, PW) for y in (0, PH)) + SP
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
    cx, cy = FOCUS.get(key, (200, 116))
    sp = spiral(cx, cy)
    box = f'maskUnits="userSpaceOnUse" x="0" y="0" width="{PW}" height="{PH}"'
    o = f'<defs><clipPath id="cp"><rect width="{PW}" height="{PH}"/></clipPath>'
    o += f'<mask id="ma" {box}><rect width="{PW}" height="{PH}" fill="#000"/><g class="mA">{shapes}</g></mask>'
    o += f'<mask id="mb" {box}><rect width="{PW}" height="{PH}" fill="#000"/><g class="mB">{shapes}</g></mask>'
    o += f'<path id="sp" d="{sp}"/></defs>'
    o += '<g clip-path="url(#cp)">'
    o += '<use href="#sp" class="sp0"/>'
    o += '<use href="#sp" class="sp1" mask="url(#ma)"/>'
    o += '<use href="#sp" class="sp2" mask="url(#mb)"/>'
    o += '</g>' + texts
    return o


def plate(key):
    b = f'<rect class="pl" width="{PW}" height="{PH}"/><g>{engrave(key)}</g>'
    return svg(PW, PH, b, ['m4'] if key == 'abbrev' else [])

items = []   # (section, num, file, meta, title, link, desc)
n = 0
for key, tr, title, tright, desc in PAST:
    n += 1; num = f'{n:03d}'; fn = f'{num}-{key}.svg'
    write(fn, plate(key))
    meta = ' · '.join(x for x in (num, tr, tright.replace(' ★', ' ★') if tright else '') if x)
    items.append(('hand', num, fn, meta, title, None if key in PRIVATE else GH + PAST_LINKS[key], desc))
for key, tr, title, tright, desc, link in FUT:
    n += 1; num = f'{n:03d}'; fn = f'{num}-{key}.svg'
    write(fn, plate(key))
    meta = ' · '.join(x for x in (num, tright, tr) if x)
    items.append(('agents', num, fn, meta, title, link, desc))


# emphasis (applied to the README only; the source strings stay plain)
EMPH_INTRO = [('for the love of it', '<b>for the love of it</b>'),
              ('In 2026 the way I work changed.', '<em>In 2026 the way I work changed.</em>'),
              ('deciding what’s worth making, and not letting it go until it’s great.',
               '<b>deciding what’s worth making, and not letting it go until it’s great.</b>')]
EMPH_S1 = [('Every line typed myself.', '<em>Every line typed myself.</em>')]
EMPH_S2 = [('I decide what gets made', '<b>I decide what gets made</b>'), ('a high standard', '<em>a high standard</em>')]
EMPH_DESC = {
    'break': [('My first public project.', '<em>My first public project.</em>')],
    'gnu-c-language-manual': [('GNU C Language Intro and Reference', '<em>GNU C Language Intro and Reference</em>')],
    'Discovering Emacs': [('lesser-known features', '<em>lesser-known</em> features')],
    'Agent cockpit': [('Several Claude Code agents', '<b>Several Claude Code agents</b>')],
    'agent-mirror': [('Every running agent on my phone', '<b>Every running agent on my phone</b>')],
    'notes-mirror': [('My project notes on my phone', '<b>My project notes on my phone</b>')],
    'reviewer': [('readable pages', '<b>readable pages</b>')],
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

<h2>{S1[0]} · {S1[1]}</h2>

<p>{emph(S1[2], EMPH_S1)}</p>

{table('hand')}

<h2>{S2[0]} · {S2[1]}</h2>

<p>{emph(S2[2], EMPH_S2)}</p>

{table('agents')}

<hr>

<p><a href="https://vernon-grant.com">vernon-grant.com</a> · <a href="mailto:info@vernon-grant.com">info@vernon-grant.com</a> · Cape Town</p>
"""


if __name__ == '__main__':
    (ROOT / 'README.md').write_text(readme('profile/'))
    print(f'wrote README.md and {len(items)} drawings to {OUT.relative_to(ROOT)}/')
