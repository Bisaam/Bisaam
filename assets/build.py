#!/usr/bin/env python3
"""Build the Catppuccin + Iosevka SVGs and README.md for github.com/Bisaam.

GitHub won't load web fonts inside README images, so every character is drawn as a glyph outline
taken from Iosevka Nerd Font Mono. The SVGs need no fonts and look the same in every browser.

    python3 assets/build.py <dir containing IosevkaNerdFontMono-*.ttf>

Needs fonttools (pip install fonttools). Edit the content below, re-run, commit.
"""
import html
import pathlib
import re
import sys
from contextlib import contextmanager

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

REPO = pathlib.Path(__file__).resolve().parent.parent
FONT_DIR = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__))
SITE = 'https://bisaam.github.io'
GH = 'https://github.com/Bisaam'
RAW = 'https://raw.githubusercontent.com/Bisaam/Bisaam/main/assets'

PALETTES = {
    'mocha': dict(rosewater='#f5e0dc', pink='#f5c2e7', mauve='#cba6f7', red='#f38ba8', peach='#fab387',
                  yellow='#f9e2af', green='#a6e3a1', teal='#94e2d5', sky='#89dceb', sapphire='#74c7ec',
                  blue='#89b4fa', text='#cdd6f4', subtext1='#bac2de', subtext0='#a6adc8', overlay2='#9399b2',
                  overlay1='#7f849c', overlay0='#6c7086', surface2='#585b70', surface1='#45475a',
                  surface0='#313244', base='#1e1e2e', mantle='#181825', crust='#11111b', shadow=.5, glow=.16),
    'latte': dict(rosewater='#dc8a78', pink='#ea76cb', mauve='#8839ef', red='#d20f39', peach='#fe640b',
                  yellow='#df8e1d', green='#40a02b', teal='#179299', sky='#04a5e5', sapphire='#209fb5',
                  blue='#1e66f5', text='#4c4f69', subtext1='#5c5f77', subtext0='#6c6f85', overlay2='#7c7f93',
                  overlay1='#8c8fa1', overlay0='#9ca0b0', surface2='#acb0be', surface1='#bcc0cc',
                  surface0='#ccd0da', base='#eff1f5', mantle='#e6e9ef', crust='#dce0e8', shadow=.14, glow=.10),
}

# ----------------------------------------------------------------------------- content
EYEBROW = 'Cybersecurity · Linux · Networking · Lahore'
HEADLINE = [[('I learn how systems work', 'text')], [('by ', 'text'), ('taking them apart.', 'mauve')]]
LEAD = ('IT trainee at **Stewart Pakistan**, **CompTIA Network+** and **Security+** trained. '
        'I root lab VMs, intercept traffic in Burp and read packets in Wireshark.')
STATS = [('2', 'CompTIA courses'), ('~100', 'WPM typing'), ('5', 'Tools shipped')]
FASTFETCH = [('OS', 'Linux · Windows · macOS'), ('Role', 'EUS Trainee @ Stewart'),
             ('Training', 'Network+ · Security+'), ('Labs', 'Web Security Academy (ongoing)'),
             ('Tools', 'Burp · Wireshark · Metasploit'), ('Homelab', 'Docker · Jellyfin · Immich'),
             ('Typing', '~100 WPM')]
LOGO = ['  ▄▄▄▄▄▄▄▄▄', ' █         █', ' █  <▄▀▀▀▄>  █', ' █  <█   █>  █', ' █ <▄█▄▄▄█▄> █',
        ' █ <███ ███> █', ' █ <███▄███> █', ' █ <▀▀▀▀▀▀▀> █', '  ▀▄     ▄▀', '    ▀▄▄▄▀']

BUTTONS = [('site', '', 'bisaam.github.io', SITE, True),
           ('linkedin', '', 'LinkedIn', 'https://www.linkedin.com/in/muhammadbisaamkhurram', False),
           ('email', '', 'Email', 'mailto:bisaam.khurram786@gmail.com', False),
           ('notebook', '', 'Lab notebook', SITE + '/writeups/lab-notes.html', False)]

PROJECTS = [
    ('packetlab', 'PL', 'green', 'Networking · Python', 'PacketLab', GH + '/PacketLab',
     'A personal networking laboratory for experimenting with traffic, protocols and packet behaviour.',
     ['Python', 'Scapy', 'Wireshark']),
    ('wifistatus', 'WS', 'sky', 'macOS · Swift', 'WifiStatus', GH + '/WifiStatus',
     'A menu-bar app that checks for actual internet connectivity instead of trusting the Wi-Fi signal icon.',
     ['Swift', 'macOS', 'Menu bar']),
    ('scroll-space-switcher', 'SS', 'mauve', 'macOS · Swift', 'Scroll-space-switcher', GH + '/Scroll-space-switcher',
     'Switch between desktops using your mouse, built on low-level macOS event handling.',
     ['Swift', 'Event handling', 'macOS']),
    ('tui-clock', 'TC', 'peach', 'Desktop · PyQt6', 'TUI-clock', GH + '/TUI-clock',
     'A retro, TUI-style desktop widget for Windows, macOS and Linux: clock, stopwatch, calculator, '
     'calendar, timers and more.', ['Python', 'PyQt6', 'Cross-platform']),
    ('dotfiles', 'DF', 'pink', 'Terminal · Shell', 'dotfiles', GH + '/dotfiles',
     'The shell and terminal configuration behind my everyday command-line environment.',
     ['Shell', 'Terminal', 'Config']),
    ('homelab', 'HL', 'blue', 'Self-hosted · Docker', 'Home lab', SITE + '/#projects',
     'Jellyfin, Immich and other self-hosted apps in Docker, plus a Jellyfin media server on Windows 11 '
     'installed natively on a smartphone.', ['Docker', 'Jellyfin', 'Immich']),
]

SKILLS = [  # (title, icon, colour, [chips]); chip = 'text' | ('icon', 'text') | ('!', 'highlighted')
    ('Security', '', 'red', ['Metasploit', 'Burp Suite', 'Wireshark', 'Web app security', 'Pentesting',
                                    'CLI security tools']),
    ('Systems', '', 'green', [('', 'Linux'), ('', 'Windows'), ('', 'macOS'),
                                    ('', 'Docker'), 'Jellyfin', 'Immich']),
    ('Networking', '', 'sky', [('!', 'CompTIA Network+'), 'Nmap', 'Packet crafting · Scapy',
                                     'Protocol analysis', 'DNS enumeration', 'NAT & port forwarding',
                                     'Firewall rules', 'Reverse proxy + TLS', 'VPN / remote access',
                                     'Docker networking']),
    ('Code & tools', '', 'mauve', [('', 'Python'), ('', 'Swift'), ('', 'Bash'), 'PyQt6',
                                         ('', 'Git'), ('', 'GitHub')]),
]

# ----------------------------------------------------------------------------- glyph outlines
WEIGHTS = {400: 'Regular', 600: 'SemiBold', 700: 'Bold', 800: 'ExtraBold'}
_fonts = {}


def outline(weight, ch):
    if weight not in _fonts:
        f = TTFont(FONT_DIR / f'IosevkaNerdFontMono-{WEIGHTS[weight]}.ttf')
        _fonts[weight] = (f, f.getGlyphSet(), f.getBestCmap(), {})
    f, glyphs, cmap, cache = _fonts[weight]
    if ch not in cache:
        name = cmap.get(ord(ch))
        if name is None:
            sys.exit(f'U+{ord(ch):04X} is missing from Iosevka {WEIGHTS[weight]}')
        if f['hmtx'][name][0] != 500:
            sys.exit(f'U+{ord(ch):04X} is not single-width')
        pen = SVGPathPen(glyphs, ntos=lambda v: f'{v:g}')
        glyphs[name].draw(pen)
        g = f['glyf'][name]
        cache[ch] = (pen.getCommands(), (g.yMin + g.yMax) / 2 if g.numberOfContours else 0)
    return cache[ch]


ICON_SCALE = 1.3


def is_icon(ch):
    return 0xE000 <= ord(ch) <= 0xF8FF


def mix(a, b, t):
    """CSS color-mix(a t, b)."""
    pa, pb = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (a, b))
    return '#%02x%02x%02x' % tuple(round(x * t + y * (1 - t)) for x, y in zip(pa, pb))


def md(s, color='subtext0', strong=('text', 700)):
    """'**bold**' markup -> runs of (text, colour, weight)."""
    return [(p[2:-2], *strong) if p.startswith('**') else (p, color, 400)
            for p in re.split(r'(\*\*.+?\*\*)', s) if p]


def wrap(runs, width):
    """Greedy word wrap of runs to `width` characters per line."""
    words, cur = [], []
    for t, c, w in runs:
        for ch in t:
            if ch == ' ':
                if cur:
                    words.append(cur)
                cur = []
            else:
                cur.append((ch, c, w))
    if cur:
        words.append(cur)
    lines, line = [], []
    for word in words:
        if line and len(line) + 1 + len(word) > width:
            lines.append(line)
            line = []
        line += ([(' ',) + word[0][1:]] if line else []) + word
    lines.append(line)
    out = []
    for line in lines:
        runs = []
        for ch, c, w in line:
            if runs and runs[-1][1:] == [c, w]:
                runs[-1][0] += ch
            else:
                runs.append([ch, c, w])
        out.append([tuple(r) for r in runs])
    return out


CSS = """
.rise{animation:rise .8s cubic-bezier(.2,.7,.2,1) both}
@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.show{animation:show .5s ease both}
@keyframes show{from{opacity:0}to{opacity:1}}
.key{animation:show .04s linear both}
.blink{animation:blink 1.6s ease-in-out infinite}
@keyframes blink{0%,100%{opacity:1}50%{opacity:.15}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


class Svg:
    def __init__(self, w, h, pal, label):
        self.w, self.h, self.p, self.label = w, h, pal, label
        self.out, self.defs, self.used, self.css = [], [], {}, ''

    def c(self, name):
        return self.p.get(name, name)

    def add(self, s):
        self.out.append(s)

    @contextmanager
    def g(self, attrs=''):
        self.add(f'<g {attrs}>')
        yield
        self.add('</g>')

    def text(self, x, y, runs, size, ls=0.0, anchor='start', weight=400, color='text'):
        """Draw runs [(text, colour, weight)] (or a str) with the baseline at y. Returns the width."""
        if isinstance(runs, str):
            runs = [(runs, color, weight)]
        n = sum(len(t) for t, _, _ in runs)
        adv = size * (.5 + ls)
        width = n * adv - (size * ls if n else 0)
        x -= {'start': 0, 'middle': width / 2, 'end': width}[anchor]
        k, step, i = size / 1000, 1000 * (.5 + ls), 0
        for t, c, w in runs:
            uses = []
            for ch in t:
                if ch != ' ':
                    gid = f'g{w}-{ord(ch):x}'
                    self.used[gid] = (w, ch)
                    if is_icon(ch):
                        cx, cy = i * step + 250, outline(w, ch)[1]
                        uses.append(f'<use href="#{gid}" x="{i * step:g}" transform="translate({cx:g} {cy:g}) '
                                    f'scale({ICON_SCALE}) translate({-cx:g} {-cy:g})"/>')
                    else:
                        uses.append(f'<use href="#{gid}" x="{i * step:g}"/>')
                i += 1
            if uses:
                self.add(f'<g fill="{self.c(c)}" transform="translate({x:.2f} {y:.2f}) scale({k:g} {-k:g})">'
                         + ''.join(uses) + '</g>')
        return width

    def render(self):
        glyphs = ''.join(f'<path id="{gid}" d="{outline(w, ch)[0]}"/>' for gid, (w, ch) in sorted(self.used.items()))
        label = html.escape(self.label)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{label}"><title>{label}</title>'
                f'<style>{CSS}{self.css}</style><defs>{glyphs}{"".join(self.defs)}</defs>{"".join(self.out)}</svg>\n')


def blur(id_, sd):
    return f'<filter id="{id_}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{sd}"/></filter>'


def chip(s, x, y, label, size, padx, h, icon=None, hl=False):
    """Pill chip with its top-left at (x, y). Returns its width."""
    p = s.p
    runs = ([(icon + ' ', 'overlay2', 400)] if icon else []) + [(label, 'peach' if hl else 'subtext1', 400)]
    w = 2 * padx + sum(len(t) for t, _, _ in runs) * size * .5
    fill = mix(p['peach'], p['mantle'], .08) if hl else p['mantle']
    stroke = mix(p['peach'], p['surface0'], .45) if hl else p['surface0']
    s.add(f'<rect x="{x + .5:g}" y="{y + .5:g}" width="{w - 1:g}" height="{h - 1:g}" rx="{h / 2:g}" '
          f'fill="{fill}" stroke="{stroke}"/>')
    s.text(x + padx, y + h / 2 + size * .35, runs, size)
    return w


def chip_width(item, size, padx):
    icon, label, _ = chip_parts(item)
    return 2 * padx + (len(label) + (2 if icon else 0)) * size * .5


def chip_parts(item):
    if isinstance(item, str):
        return None, item, False
    return (None, item[1], True) if item[0] == '!' else (item[0], item[1], False)


# ----------------------------------------------------------------------------- banner
def banner(p):
    W, M = 860, 8
    tx, tw, ty = 446, 384, 26                       # terminal box
    fs, lh = 13, 20.8                               # terminal text
    bx = tx + 20                                    # terminal body left
    body = ty + 38 + 18
    ff = body + 52                                  # fastfetch block top
    th = 38 + 18 + 52 + 9 * lh + 10 + 12 + 20
    H = round(ty + th + 26)
    s = Svg(W, H, p, 'Muhammad Bisaam Khurram: I learn how systems work by taking them apart.')

    s.defs += [
        f'<clipPath id="bclip"><rect x="{M}" y="0" width="{W - 2 * M}" height="{H}" rx="16"/></clipPath>',
        f'<clipPath id="tclip"><rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="12"/></clipPath>',
        f'<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">'
        f'<circle cx="11" cy="11" r="1.1" fill="{p["surface1"]}"/></pattern>',
        '<radialGradient id="fade" cx=".32" cy=".42" r=".75"><stop offset="0" stop-color="#fff" stop-opacity=".9"/>'
        '<stop offset=".6" stop-color="#fff" stop-opacity=".25"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>',
        f'<mask id="dmask"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>',
        blur('glow', 60), blur('shadow', 22),
    ]
    s.add(f'<rect x="{M + .5}" y=".5" width="{W - 2 * M - 1}" height="{H - 1}" rx="16" fill="{p["base"]}" '
          f'stroke="{p["surface0"]}"/>')
    with s.g('clip-path="url(#bclip)"'):
        s.add(f'<rect width="{W}" height="{H}" fill="url(#dots)" mask="url(#dmask)"/>')
        s.add(f'<ellipse cx="{tx + tw / 2}" cy="{ty + th / 2}" rx="230" ry="170" fill="{p["mauve"]}" '
              f'opacity="{p["glow"]}" filter="url(#glow)"/>')

    # left column: logo, eyebrow, headline, lead, stats (vertically centred against the terminal)
    x0, colh = 42, 314
    with s.g(f'transform="translate(0 {ty + (th - colh) / 2:.1f})"'):
        with s.g('class="rise" style="animation-delay:.05s"'):
            s.text(x0, 19, [('bisaam', 'text', 800), ('.', 'green', 800), ('khurram', 'text', 800)], 20, ls=-.01)
        with s.g('class="rise" style="animation-delay:.12s"'):
            s.add(f'<rect x="{x0}" y="59.5" width="28" height="1" fill="{p["green"]}"/>')
            s.text(x0 + 40, 64, EYEBROW.upper(), 11.5, ls=.16, color='green')
        with s.g('class="rise" style="animation-delay:.2s"'):
            for i, line in enumerate(HEADLINE):
                s.text(x0, 120 + i * 38, [(t, c, 800) for t, c in line], 33, ls=-.035)
        with s.g('class="rise" style="animation-delay:.3s"'):
            for i, line in enumerate(wrap(md(LEAD), 53)):
                s.text(x0, 196 + i * 22, line, 14)
        with s.g('class="rise" style="animation-delay:.4s"'):
            for i, (num, label) in enumerate(STATS):
                sx = x0 + i * 126
                s.text(sx, 290, num, 26, ls=-.02, weight=800, color='mauve')
                s.text(sx, 310, label.upper(), 10, ls=.14, color='overlay1')

    # terminal window
    with s.g('class="rise" style="animation-delay:.25s"'):
        s.add(f'<rect x="{tx + 12}" y="{ty + 36}" width="{tw - 24}" height="{th - 26}" rx="14" fill="#000" '
              f'opacity="{p["shadow"]}" filter="url(#shadow)"/>')
        with s.g('clip-path="url(#tclip)"'):
            s.add(f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" fill="{p["crust"]}"/>')
            s.add(f'<rect x="{tx}" y="{ty}" width="{tw}" height="38" fill="{p["mantle"]}"/>')
            s.add(f'<rect x="{tx}" y="{ty + 38}" width="{tw}" height="1" fill="{p["surface0"]}"/>')
        s.add(f'<rect x="{tx + .5}" y="{ty + .5}" width="{tw - 1}" height="{th - 1}" rx="12" fill="none" '
              f'stroke="{p["surface0"]}"/>')
        for i, c in enumerate(('red', 'yellow', 'green')):
            s.add(f'<circle cx="{tx + 18 + i * 18}" cy="{ty + 19}" r="5.5" fill="{p[c]}"/>')
        s.text(tx + 92, ty + 23, 'bisaam@macos: ~', 12, ls=.03, color='overlay1')

        s.text(bx, body + 14, [('┌──(', 'sapphire', 400), ('bisaam', 'sapphire', 400), ('@', 'mauve', 400),
                               ('macos', 'green', 400), (')-[', 'sapphire', 400), ('~', 'green', 400),
                               (']', 'sapphire', 400)], fs)
        s.text(bx, body + 34, [('└─', 'sapphire', 400), ('$', 'text', 700)], fs)

        # typed command + caret that follows it
        cmd, t0, dt = 'fastfetch', 1.0, .08
        cx = bx + 4 * fs * .5
        for i, ch in enumerate(cmd):
            with s.g(f'class="key" style="animation-delay:{t0 + i * dt:.2f}s"'):
                s.text(cx + i * fs * .5, body + 34, ch, fs, color='green')
        s.css += (f'.caret{{animation:cmove {len(cmd) * dt:.2f}s steps({len(cmd)},jump-start) {t0}s forwards}}'
                  f'@keyframes cmove{{to{{transform:translateX({len(cmd) * fs * .5}px)}}}}')
        with s.g('class="caret"'):
            s.add(f'<rect class="blink" x="{cx + 2}" y="{body + 34 - .92 * fs:.2f}" width="{.55 * fs:.2f}" '
                  f'height="{1.1 * fs:.2f}" fill="{p["rosewater"]}"/>')

        # fastfetch output
        out = t0 + len(cmd) * dt + .3
        with s.g(f'class="show" style="animation-delay:{out:.2f}s"'):
            for j, line in enumerate(LOGO):
                runs, peach = [], False
                for part in re.split(r'([<>])', line):
                    if part in '<>':
                        peach = part == '<'
                    elif part:
                        runs.append((part, 'peach' if peach else 'mauve', 400))
                s.text(bx, ff + 16 + j * 14.95, runs, fs)
        ix = bx + 12 * fs * .5 + 20
        rows = [[('bisaam', 'mauve', 700), ('@', 'text', 700), ('macos', 'mauve', 700)],
                [('------------', 'surface2', 400)]]
        rows += [[(k, 'blue', 700), (':', 'overlay1', 400), (' ' + v, 'subtext1', 400)] for k, v in FASTFETCH]
        for i, runs in enumerate(rows):
            with s.g(f'class="show" style="animation-delay:{out + .05 * i:.2f}s"'):
                s.text(ix, ff + 14.8 + i * lh, runs, fs)
        with s.g(f'class="show" style="animation-delay:{out + .05 * len(rows):.2f}s"'):
            for i, c in enumerate(('red', 'peach', 'yellow', 'green', 'teal', 'blue', 'mauve', 'pink')):
                s.add(f'<rect x="{ix + i * 20}" y="{ff + 9 * lh + 10:.1f}" width="20" height="12" fill="{p[c]}"/>')
    return s


# ----------------------------------------------------------------------------- buttons
def button(p, icon, label, primary, external, first):
    fs, padx, h = 14, 20, 40
    ml, mr = (8 if first else 0), 6
    text = f'{icon} {label}' + (' ↗' if external else '')
    w = 2 * padx + len(text) * fs * .5
    s = Svg(round(ml + w + mr), h, p, label)
    if primary:
        s.add(f'<rect x="{ml}" y="0" width="{w}" height="{h}" rx="{h / 2}" fill="{p["mauve"]}"/>')
    else:
        s.add(f'<rect x="{ml + .5}" y=".5" width="{w - 1}" height="{h - 1}" rx="{(h - 1) / 2}" fill="{p["mantle"]}" '
              f'stroke="{p["surface1"]}"/>')
    s.text(ml + padx, h / 2 + fs * .35, text, fs, weight=600, color='crust' if primary else 'subtext1')
    return s


# ----------------------------------------------------------------------------- section heading
def heading(p, num, label, title):
    s = Svg(860, 88, p, title[0][0] + title[1][0])
    s.text(8, 26, [('# ', 'surface2', 400), (f'{num} / {label.upper()}', 'green', 400)], 12, ls=.2)
    s.text(8, 70, [(t, c, 800) for t, c in title], 28, ls=-.03)
    return s


# ----------------------------------------------------------------------------- project card
DESC_CH = 54


def card(p, proj, lines_max):
    _, mono, accent, kicker, title, _, desc, chips = proj
    a = p[accent]
    W, M, pad = 430, 8, 22
    cw = W - 2 * M
    desc_lines = wrap(md(desc), DESC_CH)
    y_desc = M + pad + 46 + 26
    y_rule = y_desc + (lines_max - 1) * 21 + 20
    H = y_rule + 14 + 24 + pad + M
    s = Svg(W, H, p, f'{title}: {desc}')
    s.defs += [
        f'<clipPath id="cclip"><rect x="{M}" y="{M}" width="{cw}" height="{H - 2 * M}" rx="14"/></clipPath>',
        f'<radialGradient id="cglow" cx="0" cy="0" r=".9"><stop offset="0" stop-color="{a}" stop-opacity=".13"/>'
        f'<stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient>',
        f'<linearGradient id="mono" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a}"/>'
        f'<stop offset="1" stop-color="{mix(a, p["rosewater"], .55)}"/></linearGradient>',
        blur('mshadow', 7),
    ]
    s.add(f'<rect x="{M + .5}" y="{M + .5}" width="{cw - 1}" height="{H - 2 * M - 1}" rx="14" fill="{p["mantle"]}" '
          f'stroke="{p["surface0"]}"/>')
    s.add(f'<rect x="{M}" y="{M}" width="{cw}" height="{H - 2 * M}" fill="url(#cglow)" clip-path="url(#cclip)"/>')

    bx, by = M + pad, M + pad
    s.add(f'<rect x="{bx + 6}" y="{by + 12}" width="34" height="34" rx="12" fill="{a}" opacity=".55" '
          f'filter="url(#mshadow)"/>')
    s.add(f'<rect x="{bx}" y="{by}" width="46" height="46" rx="12" fill="url(#mono)"/>')
    s.text(bx + 23, by + 23 + 17 * .35, mono, 17, anchor='middle', weight=800, color='crust')
    s.text(bx + 60, by + 16, kicker.upper(), 11, ls=.16, color=accent)
    s.text(bx + 60, by + 40, title, 19, weight=700)

    for i, line in enumerate(desc_lines):
        s.text(bx, y_desc + i * 21, line, 13.5)

    s.add(f'<line x1="{bx}" y1="{y_rule + .5}" x2="{M + cw - pad}" y2="{y_rule + .5}" stroke="{p["surface0"]}" '
          f'stroke-dasharray="4 4"/>')
    x = bx
    for c in chips:
        x += chip(s, x, y_rule + 14, c, 12, 10, 24) + 7
    if proj[0] == 'homelab':
        link = [(' Running at home', 'overlay1', 400)]
    else:
        link = [(' Source ↗', accent, 400)]
    s.text(M + cw - pad, y_rule + 14 + 12 + 13 * .35, link, 13, anchor='end')
    return s


# ----------------------------------------------------------------------------- skills
def skills(p):
    W, M, gap, pad = 860, 8, 16, 22
    colw = (W - 2 * M - gap) / 2
    fs, padx, ch, cgap = 13, 12, 28, 8

    def layout(items):
        rows, x = [[]], 0
        for it in items:
            w = chip_width(it, fs, padx)
            if rows[-1] and x + w > colw - 2 * pad:
                rows.append([])
                x = 0
            rows[-1].append((it, x, w))
            x += w + cgap
        return rows

    groups = [(g, layout(g[3])) for g in SKILLS]
    heights = [pad + 30 + len(r) * ch + (len(r) - 1) * cgap + pad for _, r in groups]
    cols = [[0, 1], [2, 3]]
    colh = [sum(heights[i] for i in c) + gap for c in cols]
    H = max(colh) + 2 * M
    s = Svg(W, H, p, 'Skills: security, systems, networking, code and tools')
    for ci, col in enumerate(cols):
        x0, y = M + ci * (colw + gap), M
        for n, gi in enumerate(col):
            (title, icon, color, _), rows = groups[gi]
            h = heights[gi] + (max(colh) - colh[ci]) / len(col)
            s.add(f'<rect x="{x0 + .5}" y="{y + .5}" width="{colw - 1}" height="{h - 1}" rx="14" '
                  f'fill="{p["mantle"]}" stroke="{p["surface0"]}"/>')
            s.text(x0 + pad, y + pad + 10, [(icon + ' ', color, 400), (title.upper(), color, 700)], 12.5, ls=.16)
            for r, row in enumerate(rows):
                for it, cx, _ in row:
                    icon_, label, hl = chip_parts(it)
                    chip(s, x0 + pad + cx, y + pad + 30 + r * (ch + cgap), label, fs, padx, ch, icon_, hl)
            y += h + gap
    return s


# ----------------------------------------------------------------------------- footer
def footer(p, flavor):
    W, H = 860, 64
    s = Svg(W, H, p, f'Catppuccin {flavor} and Iosevka Nerd Font Mono')
    colors = ('red', 'peach', 'yellow', 'green', 'teal', 'blue', 'mauve', 'pink')
    x = W / 2 - len(colors) * 18 / 2
    for i, c in enumerate(colors):
        s.add(f'<rect x="{x + i * 18}" y="14" width="18" height="6" fill="{p[c]}"/>')
    s.text(W / 2, 46, f'catppuccin {flavor} · iosevka nerd font mono', 11, ls=.08, anchor='middle', color='overlay0')
    return s


# ----------------------------------------------------------------------------- README
def pic(name, alt, width=None):
    w = f' width="{width}"' if width else ''
    return (f'<picture><source media="(prefers-color-scheme: light)" srcset="{RAW}/latte/{name}.svg">'
            f'<img src="{RAW}/mocha/{name}.svg" alt="{html.escape(alt)}"{w}></picture>')


def link(href, inner):
    return f'<a href="{href}">{inner}</a>'


def readme():
    out = ['<!-- Generated by assets/build.py: edit the content there and re-run. -->', '',
           link(SITE, pic('banner', 'Muhammad Bisaam Khurram: I learn how systems work by taking them apart.',
                          '100%')), '',
           '<p>' + ' '.join(link(url, pic(f'btn-{key}', label)) for key, _, label, url, _ in BUTTONS) + '</p>', '',
           link(SITE + '/#projects', pic('h-projects', 'Projects: small tools for everyday friction', '100%')), '',
           '<p>']
    for i in range(0, len(PROJECTS), 2):
        pair = PROJECTS[i:i + 2]
        out.append(''.join(link(pr[5], pic(f'card-{pr[0]}', f'{pr[4]}: {pr[6]}', '50%')) for pr in pair)
                   + ('<br>' if i + 2 < len(PROJECTS) else ''))
    out += ['</p>', '',
            link(SITE + '/#skills', pic('h-skills', 'Skills: the tools and skills I work with', '100%')), '',
            link(SITE + '/#skills', pic('skills', 'Security, systems, networking, code and tools', '100%')), '',
            link(SITE, pic('footer', 'Catppuccin Mocha and Iosevka Nerd Font Mono', '100%')), '']
    return '\n'.join(out)


def main():
    lines_max = max(len(wrap(md(pr[6]), DESC_CH)) for pr in PROJECTS)
    for flavor, p in PALETTES.items():
        d = REPO / 'assets' / flavor
        d.mkdir(parents=True, exist_ok=True)
        files = {'banner': banner(p), 'skills': skills(p), 'footer': footer(p, flavor),
                 'h-projects': heading(p, '01', 'projects', [('Small tools for ', 'text'), ('everyday friction.', 'mauve')]),
                 'h-skills': heading(p, '02', 'skills', [('The tools and skills ', 'text'), ('I work with.', 'mauve')])}
        for i, (key, icon, label, url, primary) in enumerate(BUTTONS):
            files[f'btn-{key}'] = button(p, icon, label, primary, not url.startswith('mailto:'), i == 0)
        for pr in PROJECTS:
            files[f'card-{pr[0]}'] = card(p, pr, lines_max)
        for name, svg in files.items():
            (d / f'{name}.svg').write_text(svg.render())
    (REPO / 'README.md').write_text(readme())


if __name__ == '__main__':
    main()
