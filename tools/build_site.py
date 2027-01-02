#!/usr/bin/env python3
"""Builds plentysoftware.org: every page, the stylesheet, the script, the news feeds and the redirects, into public/.

    python3 tools/build_site.py --fdroid ../plenty-fdroid --core ../plenty-core --index-dir /tmp/idx

Inputs:
- plenty-fdroid (--fdroid): tools/apps.py (every app's words, features, privacy, what syncs, standout features) and
  tools/help.py (the questions and answers), brand/icons and site/<app>/shots (kept at their old addresses).
- the F-Droid indexes (--index-dir: idx-apps.json, idx-restock.json, idx-littlejoey.json, idx-refuel.json, each a
  repo's index-v1.json): every app's newest version. Nothing is hard-coded: the red "in development" banner and the
  Beta chip come from the version (below 1.0), so they leave a page by themselves at an app's first 1.0.
- plenty-core (--core): README.md, CHANGES.md and SECURITY.md, for the Core pages and the release history.
- this folder: content.py (hand-written words, the news), protect.json (Privacy Tools, fact-checked), shots.json (which
  pictures, their captions and alt text), popup.py (how the full feature list is grouped), docs/ (public docs),
  site.css and site.js.
The site's Content-Security-Policy allows no inline code, so every style="" in the templates becomes a class in
site.css (no_inline), and the script is one file. Pictures are files under public/img and public/og.
"""
import argparse, hashlib, html, json, os, re, runpy, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument('--fdroid', default=os.path.join(HERE, '..', '..', 'plenty-fdroid'))
ap.add_argument('--core', default=os.path.join(HERE, '..', '..', 'plenty-core'))
ap.add_argument('--index-dir', default='')
ap.add_argument('--out', default=os.path.join(HERE, '..', 'public'))
ap.add_argument('--site', default=os.environ.get('SITE_URL') or 'https://plentysoftware.org',
                help='the address the pages are served at (a preview passes its own, so its link previews can be tried)')
ARGS = ap.parse_args()
FD, CORE, OUT = os.path.abspath(ARGS.fdroid), os.path.abspath(ARGS.core), os.path.abspath(ARGS.out)
C = runpy.run_path(os.path.join(HERE, 'content.py'))
ST = runpy.run_path(os.path.join(HERE, 'popup.py'))
sys.path.insert(0, os.path.join(FD, 'tools'))
_A = runpy.run_path(os.path.join(FD, 'tools', 'apps.py'))
_H = runpy.run_path(os.path.join(FD, 'tools', 'help.py'))
# through JSON, so tuples and lists read the same everywhere below
# Plenty Code Scanner is Plenty Scan on this site (content.py SCAN): plenty-fdroid keeps its old slug and name, for
# F-Droid, until the redesign is released, so the name is changed in the words here as they're read.
SC = C['SCAN']
def scan_words(s): return re.sub(r'\bCode Scanner\b', 'Scan', s.replace('Plenty Code Scanner', SC['name']))
A = json.loads(scan_words(json.dumps({'apps': _A['APPS'], 'connect': _A['CONNECT'], 'groups': _A['GROUPS']}, default=str)))
H = json.loads(scan_words(json.dumps({k: _H[k] for k in ('COMMON', 'TALK_FAMILY', 'FAQ', 'CONNECT_FAQ')}, default=str)))
for _a in A['apps']:
    if _a['slug'] == SC['old']:
        _a.update(slug=SC['slug'], name=SC['name'], tagline=SC['tagline'], intro=SC['intro'], shots=SC['old'])
for _g in A['groups']:
    _g[2] = [SC['slug'] if s == SC['old'] else s for s in _g[2]]
if SC['old'] in H['FAQ']:
    H['FAQ'][SC['slug']] = H['FAQ'].pop(SC['old'])
DEV = C['DEVELOPING']  # the new apps in development: a page and a card each, no APK yet
FLOW = C['FLOW']  # Plenty Flow, the Pilates app for iPhone and iPad: its own repo, its own look, its page at /flow/
SHARED_BUILT_WITH = json.loads(json.dumps(_A.get('SHARED_BUILT_WITH', []), default=str))
APPS = A['apps']; BY = {a['slug']: a for a in APPS}
CONNECT = A['connect']
GH = C['GH']

def p(*a): return os.path.join(HERE, *a)
def esc(s): return html.escape(s, quote=True)

def nb(s):
    """Join the last two words so no heading or button ends with one word alone."""
    s = s.strip()
    i = s.rfind(' ')
    return s if i < 0 else s[:i] + '\u00a0' + s[i + 1:]

def inline(s):
    """Small Markdown: **bold**, `code`, [text](url). Input is plain text from our own data."""
    s = esc(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+)\)', r'<a href="\2" rel="noopener">\1</a>', s)
    s = re.sub(r'(?<![">])(https?://[^\s<)]+[^\s<).,])', r'<a href="\1" rel="noopener">\1</a>', s)
    return s

def md(text):
    """A small Markdown renderer for our own docs: headings, lists, tables, quotes, code, paragraphs."""
    out, para, lst, tbl = [], [], None, []
    lines = text.split('\n'); i = 0
    def flush():
        nonlocal para, lst, tbl
        if para: out.append('<p>%s</p>' % inline(' '.join(para))); para = []
        if lst: out.append('<%s>%s</%s>' % (lst[0], ''.join('<li>%s</li>' % inline(x) for x in lst[1]), lst[0])); lst = None
        if tbl:
            rows = [r for r in tbl if not re.match(r'^\|[\s:|-]+\|$', r)]
            cells = [[c.strip() for c in r.strip('|').split('|')] for r in rows]
            h = '<tr>%s</tr>' % ''.join('<th>%s</th>' % inline(c) for c in cells[0])
            b = ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % inline(c) for c in r) for r in cells[1:])
            out.append('<div class="tablewrap"><table>%s%s</table></div>' % (h, b)); tbl = []
    while i < len(lines):
        l = lines[i]
        if l.startswith('```'):
            flush(); j = i + 1; code = []
            while j < len(lines) and not lines[j].startswith('```'): code.append(lines[j]); j += 1
            out.append('<pre><code>%s</code></pre>' % esc('\n'.join(code))); i = j + 1; continue
        m = re.match(r'^(#{1,4}) (.*)', l)
        if m:
            flush(); n = len(m.group(1))
            out.append('<h%d>%s</h%d>' % (n, inline(nb(m.group(2))), n))
        elif l.startswith('|'):
            if para or lst: flush()
            tbl.append(l)
        elif re.match(r'^\s*([-*]|\d+\.) ', l):
            if para or tbl: flush()
            kind = 'ol' if re.match(r'^\s*\d+\.', l) else 'ul'
            if not lst: lst = (kind, [])
            lst[1].append(re.sub(r'^\s*([-*]|\d+\.) ', '', l))
        elif l.startswith('> '):
            flush(); out.append('<blockquote>%s</blockquote>' % inline(l[2:]))
        elif not l.strip() or l.strip() == '---':
            flush()
        elif lst and l.startswith('  '):
            lst[1][-1] += ' ' + l.strip()
        else:
            if tbl or lst: flush()
            para.append(l.strip())
        i += 1
    flush()
    return '\n'.join(out)

# ------------------------------------------------------------------ assets
CSS = open(p('site.css')).read()
JS = open(p('site.js')).read()

# every logo is a file: /img/logo/<slug>.webp (168 px), or an SVG in /brand for the apps that are coming later
ICON_CSS = []
LOGO_SLUGS = [a['slug'] for a in APPS] + ['connect', 'restock', 'refuel', 'little-joey', 'software', 'plenty-apps']
SUITES = C['SUITES']
SUITE_LOGOS = list(SUITES) + [a[0] for s_ in SUITES.values() for a in s_['apps']]  # Plenty Office and Plenty Create, and their apps
SVG_LOGOS = set(C['COMING']) | set(DEV) | {SC['slug'], 'flow'} | set(SUITE_LOGOS)  # these logos are SVGs in /brand, from their design pages
def logo_uri(slug):
    return '/brand/%s.svg' % slug if slug in SVG_LOGOS else '/img/logo/%s.webp' % slug
for slug in LOGO_SLUGS + list(C['COMING']) + list(DEV) + ['flow'] + SUITE_LOGOS:
    if not os.path.exists(os.path.join(OUT, logo_uri(slug).lstrip('/'))):
        sys.exit('no logo for %s: add %s' % (slug, 'public' + logo_uri(slug)))
    ICON_CSS.append('.i-%s{background-image:url(%s)}' % (slug, logo_uri(slug)))
SOFTWARE_SVG = '/brand/plenty-apps-icon.svg'  # the Plenty Software logo (the file kept its first name)
SOFTWARE_LOGO = logo_uri('software')
PROTECT_LOGO = '/brand/plenty-protect.svg'
QR = {k: '/img/' + v[2] for k, v in C['REPO'].items()}

def ai(slug, size='', label=None):
    lab = ' role="img" aria-label="%s"' % esc(label) if label else ' aria-hidden="true"'
    return '<span class="ai %s i-%s"%s></span>' % (size, slug, lab)

# a small set of line icons (24 px, currentColor)
I = {
 'check': '<path d="M5 12.5l4.2 4.2L19 7"/>',
 'shield': '<path d="M12 3l7 3v5c0 4.6-3 8.3-7 10-4-1.7-7-5.4-7-10V6z"/>',
 'lock': '<rect x="5" y="10.5" width="14" height="10" rx="2.5"/><path d="M8 10.5V8a4 4 0 018 0v2.5"/>',
 'leaf': '<path d="M5 19c0-8 5-13 14-14 0 9-5 14-13 14"/><path d="M5 19l7-7"/>',
 'code': '<path d="M8.5 8L4.5 12l4 4M15.5 8l4 4-4 4M13.5 5l-3 14"/>',
 'server': '<rect x="4" y="4" width="16" height="7" rx="2"/><rect x="4" y="13" width="16" height="7" rx="2"/><path d="M8 7.5h.01M8 16.5h.01"/>',
 'phone': '<rect x="7" y="3" width="10" height="18" rx="2.5"/><path d="M11 18h2"/>',
 'sync': '<path d="M20 12a8 8 0 01-13.7 5.6M4 12a8 8 0 0113.7-5.6"/><path d="M18 3v4h-4M6 21v-4h4"/>',
 'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
 'github': '<path d="M9 19c-4 1.3-4-2-6-2.5m12 4.5v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 00-1.3-3.2 4.2 4.2 0 00-.1-3.2s-1-.3-3.3 1.3a11.4 11.4 0 00-6 0C6.6 2.8 5.6 3.1 5.6 3.1a4.2 4.2 0 00-.1 3.2A4.6 4.6 0 004.2 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21"/>',
 'download': '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',
 'menu': '<path d="M4 7h16M4 12h16M4 17h16"/>',
 'look': '<circle cx="12" cy="12" r="8"/><path d="M12 4v16" /><path d="M12 4a8 8 0 010 16z" fill="currentColor"/>',
 'search': '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4 4"/>',
 'people': '<circle cx="9" cy="8.5" r="3.2"/><path d="M3.5 19c.6-3.2 2.8-5 5.5-5s4.9 1.8 5.5 5"/><circle cx="17" cy="9.5" r="2.5"/><path d="M15.8 14.2c2.3.2 4 1.8 4.6 4.8"/>',
 'globe': '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.5 2.6 3.6 5.6 3.6 8.5s-1.1 5.9-3.6 8.5c-2.5-2.6-3.6-5.6-3.6-8.5s1.1-5.9 3.6-8.5z"/>',
 'book': '<path d="M5 4.5h9.5a4 4 0 014 4V20H9a4 4 0 01-4-4z"/><path d="M5 16a4 4 0 014-4h9.5"/>',
 'eye': '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3"/>',
 'bin': '<path d="M5 7h14M10 7V4.5h4V7M7 7l1 13h8l1-13"/>',
 'access': '<circle cx="12" cy="4.8" r="1.8"/><path d="M5 8.5l7 1.5 7-1.5M12 10v4.5l-3.5 6M12 14.5l3.5 6"/>',
 'heart': '<path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0112 7.3 4.3 4.3 0 0119.5 10c0 5.4-7.5 10-7.5 10z"/>',
 'gear': '<circle cx="12" cy="12" r="3"/><path d="M12 2.8v2.6M12 18.6v2.6M21.2 12h-2.6M5.4 12H2.8M18.5 5.5l-1.8 1.8M7.3 16.7l-1.8 1.8M18.5 18.5l-1.8-1.8M7.3 7.3L5.5 5.5"/>',
 'mail': '<rect x="3.5" y="5.5" width="17" height="13" rx="2.5"/><path d="M4 7l8 6 8-6"/>',
 'key': '<circle cx="8" cy="14" r="4"/><path d="M11 11l8-8M16 6l2.5 2.5M14 8l2 2"/>',
 'bolt': '<path d="M13 3L5 13.5h6L10 21l8-10.5h-6z"/>',
 'tv': '<rect x="3" y="5" width="18" height="12" rx="2.5"/><path d="M8 20h8"/>',
 'wifi-off': '<path d="M3 3l18 18"/><path d="M8.6 16.6a5 5 0 016.8 0"/><path d="M5.2 13a9.6 9.6 0 013.3-2.2M18.8 13a9.6 9.6 0 00-4.2-2.5"/><path d="M2 9.4a14.4 14.4 0 013.3-2.3M22 9.4A14.4 14.4 0 009.9 5.6"/><path d="M12 20h.01"/>',
 'signal-off': '<path d="M3 3l18 18"/><path d="M5 20v-3M10 20v-6M15 20v-4.5M20 20V5M15 9.5V9"/>',
 'tablet': '<rect x="4.5" y="3" width="15" height="18" rx="2.5"/><path d="M11 17.5h2"/>',
 'desktop': '<rect x="3" y="4" width="18" height="12" rx="2.5"/><path d="M8.5 20h7M12 16v4"/>',
 'rss': '<path d="M5 5a14 14 0 0114 14M5 11.5a7.5 7.5 0 017.5 7.5"/><circle cx="6.2" cy="17.8" r="1.3"/>',
 'copy': '<rect x="9" y="9" width="11" height="11" rx="2.5"/><path d="M6 15H5a1 1 0 01-1-1V5a1 1 0 011-1h9a1 1 0 011 1v1"/>',
 'warn': '<path d="M12 4l9 15.5H3z"/><path d="M12 10v4.5M12 17.2h.01"/>',
 'x': '<path d="M6 6l12 12M18 6L6 18"/>',
 'star': '<path d="M12 4l2.5 5 5.5.8-4 3.9.9 5.5L12 16.6 7.1 19.2l.9-5.5-4-3.9 5.5-.8z"/>',
}
def ic(name, cls=''):
    return '<svg class="%s" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>' % (cls, I[name])
FDROID = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M4.6 2.4a.6.6 0 01.8.2l1.3 2.2A8 8 0 0112 3.6a8 8 0 015.3 1.2l1.3-2.2a.6.6 0 011 .6l-1.3 2.2A6.8 6.8 0 0121 10.6V11H3v-.4a6.8 6.8 0 012.7-5.2L4.4 3.2a.6.6 0 01.2-.8zM8 7.6a1.1 1.1 0 100 2.2 1.1 1.1 0 000-2.2zm8 0a1.1 1.1 0 100 2.2 1.1 1.1 0 000-2.2zM3 12.4h18V20a2 2 0 01-2 2H5a2 2 0 01-2-2zm9 1.6a3 3 0 100 6 3 3 0 000-6z"/></svg>'

# ------------------------------------------------------------------ versions
VER = {}
for r in ('apps', 'restock', 'littlejoey', 'refuel'):
    try:
        d = json.load(open(os.path.join(ARGS.index_dir, 'idx-%s.json' % r)))
        for pkg, vs in d['packages'].items():
            VER[pkg] = max(vs, key=lambda x: x['versionCode'])['versionName']
    except (FileNotFoundError, ValueError):
        if r == 'apps' and ARGS.index_dir: sys.exit('no F-Droid index for Plenty Apps in ' + ARGS.index_dir)
def version(slug):
    if slug == 'connect': return VER.get('org.plentysoftware.connect', '')
    if slug in BY: return VER.get(BY[slug]['id'], '')
    return {'restock': VER.get('org.plentysoftware.restock'), 'refuel': VER.get('org.plentysoftware.refuel'),
            'little-joey': VER.get('org.plentysoftware.littlejoey')}.get(slug, '')

def core_file(name): return open(os.path.join(CORE, name)).read()
CORE_VER = re.search(r'^## (\d+\.\d+\.\d+)', core_file('CHANGES.md'), re.M).group(1)
def in_dev(v):
    """True until an app's official release (1.0). Drives the red banner, so it goes by itself when the version reaches 1.0."""
    m = re.match(r'(\d+)\.', v or '')
    return not m or int(m.group(1)) < 1
def rel_word(slug, fallback=''):
    """'Beta' below 1.0, 'Full release' from 1.0, from the version F-Droid serves."""
    return 'Beta' if in_dev(version(slug) or fallback) else 'Full release'
def dev_banner(words):
    return '<p class="devbanner" role="note">%s<span>%s</span></p>' % (ic('warn'), words)
def beta_note():
    """The family-wide red notice (home and Download), shown while any app is below 1.0: it goes by itself at 1.0."""
    if not any(in_dev(version(a['slug'])) for a in APPS):
        return ''
    return dev_banner("These apps are still in development, so we don't recommend relying on them every day just&nbsp;yet.")

# ------------------------------------------------------------------ screenshots
MAN = json.load(open(p('shots.json')))
def shots(slug):
    """The pictures for one app (tools/shots.json): files in public/img/shots/<slug>/, 460 px wide and 756 px wide."""
    sd = BY[slug].get('shots', slug) if slug in BY else slug  # Scan's pictures are still in code-scanner/
    m = MAN.get(sd) or {}
    res = []
    for s in m.get('shots', [])[:m.get('max', 5)]:
        n = s['file'].split('.')[0]; src = '/img/shots/%s/%s.webp' % (sd, n)
        svg = os.path.join(OUT, 'img', 'drawn', sd, n + '.svg')
        if os.path.exists(svg):
            # a drawn picture (tools/draw_screens.py): its alt text is its own label, so the words can't drift from it
            alt = html.unescape(re.search(r'aria-label="([^"]*)"', open(svg, encoding='utf-8').read()).group(1))
            res.append(dict(cls='sh-%s-%s' % (slug, n), src='/img/drawn/%s/%s.svg' % (sd, n), big='', alt=alt, cap=s.get('caption', ''), kind='drawn', tag=''))
        elif os.path.exists(os.path.join(OUT, src.lstrip('/'))):
            big = src[:-5] + '-756.webp'
            res.append(dict(cls='sh-%s-%s' % (slug, n), src=src, big=big if os.path.exists(os.path.join(OUT, big.lstrip('/'))) else '',
                            alt=s.get('alt', ''), cap=s.get('caption', ''), kind=s.get('kind', 'real'), tag=''))
    return m.get('label', ''), res

def shot1(slug, n):
    """One named picture, for the home page."""
    _, ss = shots(slug)
    return next(s for s in ss if s['cls'] == 'sh-%s-%d' % (slug, n))

def shot_img(s, alt, eager=False):
    srcset = ' srcset="%s 460w, %s 756w" sizes="(max-width:560px) 210px, 290px"' % (s['src'], s['big']) if s['big'] else ''
    w, h = (360, 760) if s['kind'] == 'drawn' else (460, 920 if s['kind'] == 'real' else 971)
    return '<img class="shot" src="%s"%s width="%d" height="%d" alt="%s"%s decoding="async">' % (
        s['src'], srcset, w, h, alt, '' if eager else ' loading="lazy"')

def dev(s, button=False, eager=False):
    """A phone mock-up around one picture."""
    real = ' real' if s['kind'] == 'real' else ''
    alt = esc(s['alt'] or s['cap'])
    if button:
        return ('<button type="button" class="dev%s" data-shot="%s" data-cap="%s" data-note="%s" aria-label="Show larger: %s. %s">%s</button>') % (
            real, s['cls'], esc(s['cap'] + (' · ' + s['tag'] if s.get('tag') else '')), alt, esc(s['cap']), alt, shot_img(s, ''))
    return '<span class="dev%s">%s</span>' % (real, shot_img(s, alt, eager))

def mock_phone(slug, colour, title, rows, cls='phone'):
    """A drawn phone in the family look, for when no picture exists yet (made-up rows)."""
    r = ''.join('<div class="mock-row"><i style="background:%s"></i><div><b>%s</b><s>%s</s></div></div>' % (colour, esc(a), esc(b)) for a, b in rows)
    return ('<span class="dev"><span class="mock"><span class="mock-bar" style="background:%s">%s<span>%s</span></span>'
            '<span class="mock-body">%s</span></span></span>') % (colour, ai(slug, 's'), esc(title), r)

def label_chips(label, ss):
    """Only an honest status is shown over the pictures: "Coming later" for apps that aren't out yet."""
    if 'later' in label.lower():
        return '<span class="chip later"><span class="dot"></span>Coming later</span>'
    return ''

def hero_duo(slug, name, colour):
    label, ss = shots(slug)
    if not ss:
        rows = [('Pictures to come', 'Once the app is built'), ('Made-up data only', 'Never anyone real')] if slug in DEV else [('Pictures coming', 'From the next screen check'), ('Made-up data only', 'Never anyone real')]
        return '<div class="duo single">%s</div>' % mock_phone(slug, colour, name, rows)
    # two phones overlap on purpose (data-layer tells the overlap check)
    return '<div class="duo%s">%s</div>' % (' single' if len(ss) == 1 else '" data-layer="phones', ''.join(dev(s, eager=True) for s in ss[:2]))

def gallery(slug, name, colour, heading=True):
    label, ss = shots(slug)
    head = '<div class="head"><span class="kicker">A look inside</span><h2>%s</h2></div>' % nb('See %s' % name) if heading else ''
    if not ss:
        return head + '<p class="quiet">Pictures are on the way. Each one comes from the app\'s automatic screen checks, with made-up data.</p>'
    def fig(s):
        tag = '<span class="chip %s">%s</span>' % ('info' if s['tag'] != 'Now' else 'ok', s['tag']) if s['tag'] else ''
        return '<figure class="reveal">%s<figcaption>%s%s</figcaption></figure>' % (dev(s, button=True), esc(s['cap']), tag)
    chips = label_chips(label, ss)
    return ('%s%s<div class="shots stagger">%s</div>'
            '<p class="small quiet center" style="margin:0">Tap a picture to see it larger. %s</p>') % (
        head, '<div class="g-label chips">%s</div>' % chips if chips else '', ''.join(fig(s) for s in ss),
        'The pictures are drawn to show how the app looks, with made-up people and details.' if ss[0]['kind'] == 'drawn' else 'Every picture uses made-up names and details.')

# ------------------------------------------------------------------ pieces
def fdroid_link(repo_key):
    url, fp, _ = C['REPO'][repo_key]
    host = url.split('://')[1]
    return 'intent://%s?fingerprint=%s#Intent;scheme=fdroidrepos;end' % (host, fp)

REPO_NAME = {'apps': 'Plenty Apps', 'restock': 'Restock', 'littlejoey': 'Little Joey', 'refuel': 'Plenty Refuel'}
def install_block(repo_key, gh_repo, what, anchor=None):
    anchor = anchor or 'install-%s-%s' % (repo_key, gh_repo)
    url, fp, _ = C['REPO'][repo_key]
    rn = REPO_NAME[repo_key]
    return '''<div class="card install reveal" id="%s">
<div><span class="kicker">%s Get it on F-Droid</span><h2>%s</h2>
<ol class="steps"><li><div><b>Get F-Droid</b>, the free, open-source app store. <a href="https://f-droid.org/F-Droid.apk">Download F-Droid</a> from f-droid.org and open it once.</div></li>
<li><div><b>Add the %s repo.</b> On your phone, tap the button below. On a computer, scan the code with your phone.</div></li>
<li><div><b>Install, and you're done.</b> F-Droid keeps it up to date from then on.</div></li></ol>
<div class="btns" style="margin-top:26px"><a class="btn main" href="#%s" data-fdroid="%s">%s Add to F-Droid</a><a class="btn" href="%s/%s/releases">%s Releases on GitHub</a></div>
<details class="tech"><summary>Repo link and signing key</summary>
<p class="small quiet" style="margin:10px 0 0">Or in F-Droid: Settings, Repositories, +, and paste this link.</p><div class="fp">%s?fingerprint=%s</div>
<p class="small quiet" style="margin:14px 0 0">Every Plenty app is signed with the same key, so F-Droid and GitHub give you exactly the same app. App signing certificate (SHA-256):</p><div class="fp">%s</div></details></div>
<div><div class="qr"><img src="%s" alt="QR code for the %s F-Droid repo"></div><p class="qrcap">Scan with your phone to add the&nbsp;repo</p></div></div>''' % (
        anchor, FDROID, nb(what), rn, anchor, fdroid_link(repo_key), FDROID, GH, gh_repo, ic('github'), url, fp, C['APP_FP'], QR[repo_key], rn)

def qa_list(items):
    out = []
    for q, a in items:
        a = a if isinstance(a, str) else ' '.join(a)
        paras = ''.join('<p>%s</p>' % inline(x) for x in a.split('\n\n'))
        out.append('<details><summary>%s</summary><div>%s</div></details>' % (inline(q if q.endswith(('?', '.')) or len(q) > 40 else q), paras))
    return '<div class="qa">%s</div>' % ''.join(out)

def faq_items(slug):
    items = H['FAQ'].get(slug, [])
    out = []
    for q, a in items:
        if not q.rstrip().endswith('?') and len(q) < 30:  # FAQ_AS_LIST style: a topic and its words
            out.append((q, a[0].upper() + a[1:]))
        else:
            out.append((q, a))
    return out

FAMILY_STRIP = [('Plenty Connect', 'Sync and back up with your household server, joined by scanning its QR code, over an encrypted link.'),
                ('Your data', 'Choose what to export or import, with a tick for each part, or move everything to a new phone.'),
                ('Make it yours', 'Light, dark or true black, any colour from a wheel, corners, spacing, Format and full Accessibility.'),
                ('Privacy and security', 'App lock with your fingerprint, a PIN or a pattern, Hide from screenshots, and a Permissions page.'),
                ('Send feedback', 'Email Plenty Software (no account needed) or report it on GitHub, from Settings.')]

PAGES = {}  # route: (title, body), in the order they are made
SUBNAV_RE = re.compile(r'(<div class="subnav">.*?</nav></div></div>)', re.S)
HERO_RE = re.compile(r'<div class="(?:hero|apphero)\b[^"]*"[^>]*>')
def section(route, title, body, cls=''):
    """One page. (The one-file preview kept every page as a section; the name stayed.)
    A page's sub-menu goes inside its hero, as the hero's first child, so one background runs behind the floating menu,
    the sub-menu and the heading, however many lines the sub-menu takes. A page with no hero keeps it on the plain page."""
    m = SUBNAV_RE.match(body)
    if m:
        rest = body[m.end():]
        h = HERO_RE.match(rest)
        if h:
            body = rest[:h.end()] + m.group(1) + rest[h.end():]
    if not HERO_RE.search(body):
        # No hero: the page still runs up behind the floating menu on the same background as the hero pages, with no band.
        body = '<div class="plainpage">%s</div>' % body
    PAGES[route] = (title, body)
    return ''

def cta_band(title='Get the apps on F-Droid', text='One repo for the whole family. Add it once, install the apps you want, and updates arrive by themselves from then on.'):
    return '''<div class="wrap section tight"><div class="cta reveal"><div class="in"><div><h2>%s</h2><p class="lede" style="color:#D3DCE8">%s</p>
<div class="btns" style="margin-top:28px"><a class="btn main lg" href="#/download">%s Get started</a><a class="btn lg" href="#/apps">Browse the apps</a></div></div>
<div><div class="qr"><img src="%s" alt="QR code for the Plenty Apps F-Droid repo"></div><p class="qrcap">Have F-Droid already? Scan to add the&nbsp;repo</p></div></div></div></div>''' % (
        nb(title), text, FDROID, QR['apps'])

# ------------------------------------------------------------------ status
TALK_FAMILY = {'talk', 'phone', 'messages', 'contacts'}
def status(slug):
    if slug in C['STATUS']: return C['STATUS'][slug]
    return ('Beta · rebuilt in Rust', 'rel')
def chip_for(kind, words):
    k = {'rel': 'ok', 'old': 'warn', 'later': 'later', 'full': 'ok'}[kind]
    return '<span class="chip %s"><span class="dot"></span>%s</span>' % (k, esc(words))

GROUPS = [(g[0], g[1], list(g[2])) for g in A['groups']]
placed = {s for g in GROUPS for s in g[2]}
for s in [a['slug'] for a in APPS if a['slug'] not in placed]:
    GROUPS[-1][2].append(s)
for _s, _c in DEV.items():
    next((g for g in GROUPS if g[0] == _c['group']), GROUPS[-1])[2].append(_s)
GROUPS[-1][2].append('browser')
def gname(s): return (BY[s]['name'] if s in BY else DEV[s]['name'] if s in DEV else C['COMING'][s]['name'])

# other words for each page (content.py ALIASES, turned round): the app search and the not-found page find them too
ALSO = {}
for _w, _routes in C['ALIASES'].items():
    for _r in _routes:
        ALSO.setdefault(_r, []).append(_w.replace('-', ' '))
def acard(href, slug, name, tag, colour, meta, kind='ok', badge=''):
    k = ' data-k="%s"' % esc(' '.join(ALSO[href])) if href in ALSO else ''
    return ('<a class="acard" href="#%s" style="--c:%s"%s>%s<b>%s</b>%s<span class="s">%s</span>'
            '<span class="meta"><span class="v %s"><span class="dot"></span>%s</span><span class="go" aria-hidden="true">%s</span></span></a>') % (
        href, colour, k, ai(slug), esc(name), '<span class="chip aus">%s</span>' % esc(badge) if badge else '', esc(tag), kind, esc(meta), ic('arrow'))

def tile(slug):
    if slug in DEV:
        c = DEV[slug]
        return acard('/apps/' + slug, slug, c['name'], c['tag'], c['colour'], 'In development', 'indev')
    if slug in C['COMING']:
        c = C['COMING'][slug]
        return acard('/apps/' + slug if c['family'] else '/' + slug, slug, c['name'], c['tag'], c['colour'], 'Coming later', 'later')
    a = BY[slug]
    old = status(slug)[1] == 'old'
    return acard('/apps/' + slug, slug, a['name'], a['tagline'], a['colour'], '%s · %s%s' % (version(slug), rel_word(slug).lower(), ' · older code' if old else ''), 'old' if old else 'ok')

# ------------------------------------------------------------------ wayfinding: breadcrumbs, At a glance, next and previous
def crumbs(name):
    """Home › Apps › the app, on every app's page."""
    return ('<nav class="crumbs" aria-label="Breadcrumb"><a href="#/">Home</a><span aria-hidden="true">›</span><a href="#/apps">Apps</a>'
            '<span aria-hidden="true">›</span><span aria-current="page">%s</span></nav>') % esc(name.replace('Plenty ', ''))

def page_of(s):
    """Where an app's page is, and its name, for the links between app pages."""
    if s == 'connect': return '/connect', 'Plenty Connect'
    if s in C['BRANDS']: return '/' + s, C['BRANDS'][s]['name']
    if s == 'flow': return '/flow', FLOW['name']
    if s in C['COMING']: return ('/apps/' + s if C['COMING'][s]['family'] else '/' + s), C['COMING'][s]['name']
    return '/apps/' + s, gname(s)

def app_ring():
    """Every app page in the order of the Apps page: the groups, then Connect, the Australian apps, Watch and Flow."""
    seen, out = set(), []
    for s in [x for g in GROUPS for x in g[2]] + ['connect', 'restock', 'little-joey', 'refuel', 'watch', 'flow']:
        if s not in seen:
            seen.add(s); out.append(s)
    return out

def prev_next(slug):
    """The previous and next app, at the foot of each app's page (going round at the ends)."""
    ring = app_ring()
    if slug not in ring: return ''
    i = ring.index(slug)
    (pr, pn), (nr, nn) = page_of(ring[i - 1]), page_of(ring[(i + 1) % len(ring)])
    return ('<div class="wrap section tight"><nav class="pn" aria-label="More apps"><a class="pn-a prev" href="#%s"><small>Previous app</small><span>%s<b>%s</b></span></a>'
            '<a class="pn-all" href="#/apps">All apps</a><a class="pn-a next" href="#%s"><small>Next app</small><span><b>%s</b>%s</span></a></nav></div>') % (
        pr, ai(ring[i - 1], ''), esc(pn), nr, esc(nn), ai(ring[(i + 1) % len(ring)], ''))

def works_with(slug):
    links = ''.join('<a class="chip" href="#%s">%s%s</a>' % (page_of(s)[0], ai(s, ''), esc(page_of(s)[1].replace('Plenty ', '')))
                    for s in C['WORKS_WITH'].get(slug, []) if s in BY or s in DEV or s in C['COMING'] or s in C['BRANDS'])
    return '<div class="ww"><b>Works well with</b><div class="chips">%s</div></div>' % links if links else ''

def glance(slug, what, offline=None, syncs=None, online=None, state=None):
    """At a glance: the same short box on every app's page. What it's for, whether it works offline, whether it syncs
    with Plenty Connect, what goes online, and where it's up to."""
    rows = [('For', what)]
    if offline is not None: rows.append(('Works offline', offline))
    if syncs is not None: rows.append(('Syncs with Plenty Connect', syncs))
    if online is not None: rows.append(('What goes online', online))
    if state: rows.append(('Status', state))
    return ('<div class="wrap"><section class="glance reveal" aria-labelledby="gl-%s"><h2 id="gl-%s">At a glance</h2><dl>%s</dl>%s</section></div>') % (
        slug, slug, ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(k), inline(v)) for k, v in rows), works_with(slug))

def yes_no(words, yes='Yes'):
    """'Nothing. …' from the sync list means no; anything else is yes, with what it keeps in step."""
    if words.startswith('Nothing.') and '. ' in words:
        return 'No. ' + first_sentence(words.split('. ', 1)[1])
    w = first_sentence(words) if words else ''
    return '%s: %s' % (yes, w[:1].lower() + w[1:]) if w else yes

def state_words(v):
    """Released from 1.0; in testing (beta) before that; the version F-Droid serves."""
    return ('In testing: beta %s on F-Droid' % v) if in_dev(v) else ('Released: %s on F-Droid' % v)

# ================================================================== HOME
def drawn(name, eager=False):
    """A drawn phone picture (public/img/drawn, made by tools/draw_screens.py) in the phone mock-up. The alt text is the
    picture's own label, so the words and the picture can't drift apart."""
    svg = open(os.path.join(OUT, 'img', 'drawn', name + '.svg'), encoding='utf-8').read()
    alt = html.unescape(re.search(r'aria-label="([^"]*)"', svg).group(1))
    return '<span class="dev"><img class="shot" src="/img/drawn/%s.svg" width="360" height="760" alt="%s"%s decoding="async"></span>' % (
        name, esc(alt), '' if eager else ' loading="lazy"')

def your_day():
    """Your day: seven times of one made-up Saturday, each with its app and a picture that matches its words."""
    tabs = panels = ''
    for i, (t, head, words, pic, slug, apps) in enumerate(C['YOUR_DAY']):
        k = 'y%d' % (i + 1)
        tabs += '<button type="button" class="ytab %s" data-day="%d" aria-pressed="%s" aria-label="%s"><i data-layer="dot" aria-hidden="true"></i><b>%s</b></button>' % (
            k, i, 'true' if i == 0 else 'false', esc(t + ': ' + head), t.replace(' ', '<br>'))
        href = '#/connect' if slug == 'connect' else '#/apps/%s' % slug
        name = 'Connect' if slug == 'connect' else gname(slug).replace('Plenty ', '')
        row = ''.join('<a href="%s">%s%s</a>' % ('#/connect' if s == 'connect' else '#/apps/%s' % s, ai(s, ''), esc('Connect' if s == 'connect' else gname(s).replace('Plenty ', '')))
                      for s in apps if s == 'connect' or s in BY or s in DEV)
        panels += ('<article class="ypanel %s%s" data-daypanel="%d"><div class="ytext"><p class="ytime">%s</p><h3>%s</h3><p class="lede">%s</p>'
                   '<p class="ylab">Apps for this time of day</p><div class="iconrow">%s</div><div class="btns"><button class="btn" type="button" data-daystep="-1">Earlier</button>'
                   '<button class="btn main" type="button" data-daystep="1">Later</button><a class="more" href="%s">More about %s %s</a></div></div>'
                   '<div class="ysky" data-layer="phone over its sky"><i aria-hidden="true"></i>%s</div></article>') % (
            k, ' on' if i == 0 else '', i, t.replace(' ', '&nbsp;'), nb(head), esc(words), row, href, esc(name), ic('arrow'), drawn(pic))
    return ('<div class="band" id="your-day"><div class="wrap section"><div class="head center reveal"><span class="kicker">Your day</span><h2>How Plenty fits your&nbsp;day</h2>'
            '<p class="lede">Pick a time, and see what the apps do for one made-up family on one&nbsp;Saturday.</p></div>'
            '<div class="yday reveal"><div class="ystrip" role="group" aria-label="Pick a time of day">%s</div>%s</div>'
            '<p class="small quiet center yfoot">The pictures are drawn to show how each app looks, with made-up people and&nbsp;places.</p></div></div>') % (tabs, panels)

def ways():
    """Find your way: five plain questions, each going to the page that answers it."""
    cards = ''.join('<a class="way reveal" href="#%s"><span class="icotile">%s</span><b>%s</b><span>%s</span></a>' % (r, ic(i_), nb(t), esc(x)) for t, x, r, i_ in C['WAYS'])
    return ('<div class="wrap section tight" id="find-your-way"><div class="head center reveal"><span class="kicker">Find your way</span><h2>Start with a&nbsp;question</h2></div>'
            '<div class="ways stagger">%s</div></div>') % cards

def home():
    fan = ''.join(drawn(n, eager=True) for n in ['music-sleep', 'talk-calls', 'messages-inbox', 'calendar-month', 'recipes-tonight'])
    n_apps = len(APPS); n_all = len(APPS) + len(DEV)
    all_slugs = [s for g in GROUPS for s in g[2] if s in BY]
    half = len(all_slugs) // 2
    def track(slugs, cls=''):
        icons = ''.join(ai(s, '') for s in slugs)
        return '<div class="track %s">%s%s</div>' % (cls, icons, icons)
    marquee = '<div class="marquee" aria-hidden="true">%s%s</div>' % (track(all_slugs[:half] + ['connect']), track(all_slugs[half:] + ['restock', 'refuel', 'little-joey'], 'rev'))
    groups = ''
    for title, sub, slugs in GROUPS:
        icons = ''.join('<a href="#/apps/%s">%s%s</a>' % (s, ai(s, ''), esc(gname(s).replace('Plenty ', ''))) for s in slugs)
        groups += '<div class="group reveal"><h3>%s</h3><p>%s</p><div class="iconrow">%s</div></div>' % (nb(title), esc(sub), icons)
    def spot(slug, picks, head, text, ticks, flip=False):
        a = BY[slug]
        return '''<div class="spot%s reveal"><div class="spot-vis" data-layer="phones" style="--c:%s">%s</div>
<div><span class="name">%s %s</span><h3>%s</h3><p class="lede">%s</p><ul class="ticks">%s</ul>
<a class="btn" href="#/apps/%s">More about %s %s</a></div></div>''' % (
            ' flip' if flip else '', a['colour'], ''.join(drawn(n) for n in picks), ai(slug, 's'), esc(a['name']), nb(head), text,
            ''.join('<li><div>%s</div></li>' % t for t in ticks), slug, esc(a['name'].replace('Plenty ', '')), ic('arrow', 'arr'))
    spots = (spot('talk', ['talk-calls', 'talk-sarah'], 'Calls, texts and contacts, in one app',
                  'Your phone, texting and contacts app in one, with no ads and nothing locked in.',
                  ['<b>Scam checks</b> on every call and text, done on your phone.', '<b>Pinned people and Needs you</b> at the top: the calls and texts you haven\'t got back to.', '<b>Voicemail in words,</b> written down on the phone itself.']) +
             spot('calendar', ['calendar-month', 'calendar-event'], 'Your week and the family\'s, side by side',
                  'Every calendar you have in one place, each in its own colour.',
                  ['<b>Share a calendar</b> with the household, or just some people.', '<b>School terms and public holidays</b> from a link, with no extra app.', '<b>Standard .ics files</b> in and out, so you\'re never locked in.'], flip=True) +
             spot('recipes', ['recipes-tonight', 'recipes-cook'], 'What\'s for dinner, and what to buy',
                  'The family\'s recipes together: saved from a link, scanned from a cookbook or written yourself.',
                  ['<b>Find by what\'s in the fridge,</b> the time you have, or the effort you feel like.', '<b>Cook step by step,</b> with timers that ring like an alarm.', '<b>Plan the week</b> and add up the shopping list.']) +
             spot('to-do', ['to-do-shopping', 'to-do-today'], 'Lists for the day, and for the shops',
                  'To-do and shopping lists that stay on your phone, work offline, and can be shared at home.',
                  ['<b>Share a list</b> with the household or just some people: each can tick it, or only see it.', '<b>Shopping lists</b> get their own tab, with ticked items sliding to the bottom.', '<b>Due dates and reminders,</b> with a Done button right on the notification.'], flip=True))
    # the kinds of screen, each with a line drawing of its own (48 x 40, one stroke); large text is checked on each of them too
    shapes = [('Small phone', '<rect x="18" y="9" width="12" height="22" rx="3"/><path d="M22.5 27.5h3"/>'),
              ('Large phone', '<rect x="14.5" y="2" width="19" height="36" rx="4"/><path d="M21.5 33.5h5"/>'),
              ('Sideways', '<rect x="4" y="10.5" width="40" height="19" rx="4"/><path d="M38.5 17.5v5"/>'),
              ('Tablet', '<rect x="8" y="3" width="32" height="34" rx="4"/><path d="M21.5 33h5"/>'),
              ('Dark mode', '<rect x="14.5" y="2" width="19" height="36" rx="4"/><path d="M27 14.5a5.5 5.5 0 1 1-6.5 6.5 4.5 4.5 0 0 0 6.5-6.5z"/>'),
              ('Desktop', '<rect x="4" y="3" width="40" height="26" rx="3"/><path d="M18 37h12M24 29v8"/>')]
    looks = ''.join('<div><svg viewBox="0 0 48 40" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg><b>%s</b>%s</div>' % (
        d, t, '<small class="soon">Coming</small>' if t == 'Desktop' else '') for t, d in shapes)
    BETA_NOTE = beta_note()
    steps = ''.join('<li><b aria-hidden="true">%d</b><div><h3>%s</h3><p>%s</p><a class="more" href="%s">%s %s</a></div></li>' % (i, t, w, h, l, ic('arrow')) for i, (t, w, h, l) in enumerate([
        ('Install F-Droid', 'It\u2019s a free app store, and you don\u2019t need an&nbsp;account.', 'https://f-droid.org/F-Droid.apk', 'Download F-Droid'),
        ('Add Plenty to it', 'One tap on your phone, or scan the code from your computer\u2019s&nbsp;screen.', '#/download', 'Add the repo'),
        ('Choose your apps', 'Take one or take them all. F-Droid keeps them up to&nbsp;date.', '#/apps', 'Browse the apps')], 1))
    body = f'''
<div class="hero home-hero"><div class="wrap one top" style="padding-bottom:0">
 <div>
  <p class="newline"><a class="newpill" href="/download/#google-verification"><b>New</b><span>Android is changing. Here’s what to&nbsp;do</span></a></p>
  <div class="herobrand"><img src="{SOFTWARE_SVG}" alt="The Plenty Software logo: a tree drawn like a network, inside a shield" width="104" height="104"><span>Plenty Software</span></div>
  <h1>Everyday apps that <em>stay&nbsp;yours.</em></h1>
  <p class="lede">{n_apps} free, open-source apps, with {len(DEV)} more in development. They all look and work the same way, and your things stay on your phone and on your&nbsp;server.</p>
  <div class="btns"><a class="btn main lg" href="#/download">{FDROID} Get it on F-Droid</a><a class="btn ghost lg" href="#/apps">Browse Plenty Apps {ic('arrow', 'arr')}</a></div>
  <div class="promise-line"><span>{ic('check')} No account</span><span>{ic('check')} No ads</span><span>{ic('check')} No tracking</span><span>{ic('check')} No Google services needed</span></div>
 </div></div>
 <div class="fan" data-layer="phones">{fan}</div>
 <p class="fancap">Plenty Music, Talk, Messages, Calendar and Recipes, with made-up&nbsp;data.</p>
 {marquee}
</div>
{ways()}
{your_day()}

<div class="wrap section"><div class="head center reveal"><span class="kicker">What you can count on</span><h2>Private by&nbsp;design</h2>
<p class="lede">Every Plenty app keeps these promises. If one ever doesn't, that's a bug, and we'd like to hear about&nbsp;it.</p></div>
<div class="bento stagger">
 <div class="b w3 glow reveal"><h3>Nothing to sign up&nbsp;for</h3><p>No accounts and no ads. We don't collect anything about you, so there's nothing to&nbsp;sell.</p>
  <div class="vis zeros"><div><b>0</b><span>accounts</span></div><div><b>0</b><span>ads</span></div><div><b>0</b><span>trackers</span></div></div></div>
 <div class="b w3 glow blue reveal"><h3>Works without&nbsp;signal</h3><p>Your things are kept on your phone, so the apps work anywhere, with or without the&nbsp;internet.</p>
  <div class="vis zeros nosig"><div>{ic('wifi-off')}<span>No Wi-Fi</span></div><div>{ic('signal-off')}<span>No mobile signal</span></div><div>{ic('check', 'ok')}<span>Still works</span></div></div></div>
 <div class="b w3 glow reveal"><h3>Your own server, if you&nbsp;like</h3><p>Plenty Connect keeps everyone at home in sync, on a server you control. Nothing goes to anyone else's&nbsp;cloud.</p>
  <div class="vis"><a class="meet" href="#/connect">{ai('connect', 'm', 'The Plenty Connect logo')}<span><b>Meet Plenty&nbsp;Connect</b><small>The household server, and the app that runs&nbsp;it</small></span>{ic('arrow')}</a></div></div>
 <div class="b w3 glow gold reveal"><h3>Open for anyone to&nbsp;check</h3><p>Every line of code is on GitHub. Read it, build it yourself, or tell us what's&nbsp;wrong.</p>
  <div class="vis"><div class="term"><i>$</i> <b>git clone</b> github.com/plentysoftware/plenty-talk
<u>licence</u>  GPL-3.0-or-later</div></div></div>
 <div class="b full glow blue reveal"><div class="sevenhead"><div><h3>Familiar everywhere, checked on every&nbsp;screen</h3><p>Once you know one app, you'll find your way around the rest. Before an update goes out, every screen is opened and every button pressed on each of these, and again with large text. Desktop joins them when the desktop apps&nbsp;arrive.</p></div>
  <ul class="plats" aria-label="Where the apps run"><li>{ic('phone')}<span><b>Android</b><small class="now">Available now</small></span></li><li>{ic('tablet')}<span><b>iPhone and iPad</b><small>Coming soon</small></span></li><li>{ic('desktop')}<span><b>Linux desktop</b><small>Coming soon</small></span></li></ul></div>
  <div class="vis looks seven">{looks}</div></div>
</div></div>

<div class="band"><div class="wrap section">{BETA_NOTE}<div class="cat-head reveal"><div class="head" style="margin:0"><span class="kicker">{ai('plenty-apps', 's')} Plenty Apps</span><h2>{n_all} apps, one&nbsp;look</h2><p class="lede">The same look and feel, with a simple, familiar design across every&nbsp;app.</p></div>
<a class="btn" href="#/apps">See all {n_all} apps {ic('arrow', 'arr')}</a></div>
<div class="groups stagger" style="margin-top:36px">{groups}</div></div></div>

<div class="wrap section"><div class="head center reveal"><span class="kicker">A closer look</span><h2>The apps you'll use most, up&nbsp;close</h2></div>
{spots}</div>

<div class="band"><div class="wrap section"><div class="split">
 <div class="reveal"><span class="kicker">{ic('server')} Plenty Connect</span><h2>Your household in step, on a server you&nbsp;control</h2>
 <p class="lede">One small server at home shares calendars, lists, contacts and recipes with the people you choose, and keeps each person's own things on every phone they&nbsp;use.</p>
 <ul class="ticks"><li><div><b>You choose who sees what.</b> Share with everyone at home, with chosen people, or nobody. The household's admins can still see and download people's data until end-to-end encryption&nbsp;arrives.</div></li><li><div><b>Encrypted</b> between your phone and your server, and on the server's disk.</div></li><li><div><b>Optional.</b> Every app works fully without it, and two phones can sync straight to each other.</div></li></ul>
 <div class="btns"><a class="btn main" href="#/connect">{ai('connect', 'btnlogo')} Meet Plenty Connect</a><a class="btn" href="#/docs/connect-guide">Set it up</a></div></div>
 <div class="reveal">{household_svg()}</div>
</div></div></div>

<div class="wrap section"><div class="split">
 <div class="reveal">{core_term()}</div>
 <div class="reveal"><span class="kicker">{ic('code')} How it's built</span><h2>One Rust core under every&nbsp;app</h2>
 <p class="lede">Sync, the encrypted link, backups, storage and the Plenty look are written once, in Rust. A fault found in one app is fixed in Plenty Core, so the next app never has&nbsp;it.</p>
 <div class="btns" style="margin-top:28px"><a class="btn main" href="#/core">Inside Plenty Core</a><a class="btn" href="#/development">How we work</a></div></div>
</div></div>

<div class="band"><div class="wrap section"><div class="head center reveal"><span class="kicker">Also from Plenty Software</span><h2>Made for Australia, and for&nbsp;families</h2>
<p class="lede">A few apps have a home of their own, with their own F-Droid repo and their own look, and they keep the same&nbsp;promises.</p></div>
<div class="appgrid stagger">
 {acard('/restock', 'restock', 'Restock', 'Half price? Prove it. Watches Coles, Woolworths and Aldi, and tells you when a special is real.', '#1E7A4F', rel_word('restock', C['BRANDS']['restock']['version']), badge='Australia only')}
 {acard('/little-joey', 'little-joey', 'Little Joey', 'A baby tracker that stays with your family. Feeds, sleeps and nappies in a tap, made for 3am.', '#B4532F', rel_word('little-joey', C['BRANDS']['little-joey']['version']))}
 {acard('/refuel', 'refuel', 'Plenty Refuel', "The cheapest fuel and the nearest chargers across Australia, from each state's own price scheme.", '#17538A', rel_word('refuel', C['BRANDS']['refuel']['version']) + ' · Australia', badge='Australia only')}
</div>
<a class="card reveal" href="#/protect" style="margin-top:20px;display:flex;gap:24px;align-items:center;flex-wrap:wrap"><img src="{PROTECT_LOGO}" alt="" width="56" height="56" style="border-radius:16px"><span style="flex:1;min-width:240px"><span class="chips"><span class="chip info">A free guide, not an app</span><span class="chip aus">Australia only</span></span><h3>Privacy Tools: stay safe&nbsp;online</h3><span class="quiet">Privacy and security help in plain English, for people in Australia: where to start, who to call, and what to do first after a data breach, a scam or a hack.</span></span><span class="more" style="margin:0">Learn more {ic('arrow')}</span></a>
<div class="head center reveal" style="margin-top:clamp(56px,7vw,96px)"><h2>Other apps built by Plenty&nbsp;Software</h2>
<p class="lede">Two more apps of ours, each with its own repo and its own&nbsp;look.</p></div>
<div class="appgrid stagger">
 {acard('/watch', 'watch', 'Plenty Watch', 'Your own Jellyfin, on phones, tablets and Android TV. Designed, and coming after the other apps.', '#2A3F8F', 'Coming later', 'later')}
 {acard('/flow', 'flow', FLOW['name'], FLOW['card'], FLOW['colour'], '%s · iPhone and iPad' % rel_word('', FLOW['version']))}
</div>
</div></div>

<div class="wrap section"><div class="starthere reveal"><div class="head"><span class="kicker">{FDROID_K} Get the apps</span><h2>Start&nbsp;here</h2><p class="lede">Every Plenty app comes through F-Droid, the free app store for open-source&nbsp;apps.</p></div>
<ol class="steps3">{steps}</ol></div></div>
{cta_band()}'''
    return section('/', '', body)

# ------------------------------------------------------------------ diagrams
SVGN=[0]
FDROID_K = FDROID.replace('<svg ', '<svg width="16" height="16" ')
def core_term():
    """The Core workspace, as a listing: real crate names and what each does, from the plenty-core README."""
    rows = [('plenty-ui', 'the Plenty look'), ('plenty-sync', 'sync and joining'), ('plenty-crypto', 'signing and sealing'), ('plenty-store', 'storage, recycle bin'),
            ('plenty-backup', 'backups and Move'), ('plenty-protocol', 'every request'), ('plenty-shell', "the phone's system")]
    lines = ''.join('%s <b>%s</b>%s<i>%s</i>\n' % ('├─', n, ' ' * (18 - len(n)), d) for n, d in rows)
    return ('<div class="card" style="padding:22px"><div class="term" role="img" aria-label="The plenty-core workspace: 21 Rust crates, including plenty-ui, plenty-sync, plenty-crypto, plenty-store, plenty-backup, plenty-protocol and plenty-shell."><div class="bar"><s></s><s></s><s></s></div>'
            '<u>plenty-core/</u>          21 crates · one workspace\n%s└─ … and 14 more</div>'
            '<p class="small quiet" style="margin:14px 4px 0">The same Core runs inside every app and inside Plenty Connect, the household server.</p></div>') % lines

def household_svg():
    """Three devices and the server. Every label sits inside its box with room to spare (the overflow check measures it)."""
    SVGN[0]+=1; n=SVGN[0]
    phones = [(16, 30, 'Your phone'), (16, 180, 'Your partner\'s phone'), (16, 330, 'Kids\' tablet')]
    s = ['<div class="diagram"><svg viewBox="0 0 640 450" role="img" aria-labelledby="hh-t%d"><title id="hh-t%d">' % (n, n) + 'A household: your phone, your partner\'s phone and the kids\' tablet keep in step through one Plenty Connect server at home, encrypted. Nothing goes to an outside cloud.</title>']
    for x, y, t in phones:
        s.append('<path class="dg-flow" d="M%d %dC 340 %d, 320 225, 400 225"/>' % (x + 248, y + 42, y + 42))
        s.append('<rect class="dg-box" x="%d" y="%d" width="248" height="84" rx="22"/><rect class="dg-info" x="%d" y="%d" width="26" height="44" rx="7"/><text class="dg-t" x="%d" y="%d">%s</text><text class="dg-s" x="%d" y="%d">Plenty apps, joined once</text>' % (x, y, x + 18, y + 20, x + 58, y + 38, t, x + 58, y + 58))
    s.append('<rect class="dg-acc" x="400" y="140" width="224" height="170" rx="26"/><rect class="dg-gold" x="422" y="162" width="44" height="14" rx="5"/><rect class="dg-gold" x="422" y="180" width="44" height="14" rx="5"/><text class="dg-t" x="422" y="226">Plenty Connect</text><text class="dg-s" x="422" y="248">At home, on a NAS</text><text class="dg-s" x="422" y="266">or a spare computer</text><text class="dg-m" x="422" y="292">encrypted on disk</text>')
    s.append('<rect class="dg-box" x="400" y="346" width="224" height="68" rx="20" style="stroke-dasharray:5 5;fill:none"/><text class="dg-s" x="422" y="375">Outside clouds:</text><text class="dg-t" x="422" y="397">never</text>')
    s.append('<text class="dg-m" x="290" y="128">encrypted link</text></svg></div>')
    return ''.join(s)

def core_svg(compact=False):
    SVGN[0]+=1; n=SVGN[0]
    apps = ['Talk', 'Calendar', 'Notes', 'Music', 'Bookmarks', '…and %d more' % (len(APPS) - 5)]
    pieces = [('plenty-ui', 'The Plenty look'), ('plenty-sync', 'Sync and joining'), ('plenty-crypto', 'Signing and sealing'), ('plenty-backup', 'Backups and Move'),
              ('plenty-store', 'Storage, recycle bin'), ('plenty-privacy', 'Privacy pieces'), ('plenty-protocol', 'Every request'), ('plenty-model', 'Shared data shapes')]
    W = 1000 if not compact else 620
    s = ['<div class="diagram"><svg viewBox="0 0 %d %d" role="img" aria-labelledby="core-t%d"><title id="core-t%d">How Plenty is built: every app sits on Plenty Core, a set of Rust pieces; a small shell reaches the phone\'s system; Plenty Connect runs the same Core on the server.</title>' % (W, 560 if not compact else 520, n, n)]
    if compact:
        for i, a in enumerate(apps):
            x = 20 + (i % 3) * 196; y = 20 + (i // 3) * 64
            s.append('<rect class="dg-info" x="%d" y="%d" width="184" height="52" rx="16"/><text class="dg-t" x="%d" y="%d" text-anchor="middle">%s</text>' % (x, y, x + 92, y + 32, a))
        s.append('<rect class="dg-acc" x="20" y="168" width="576" height="200" rx="24"/><text class="dg-t" x="44" y="202">Plenty Core · Rust</text>')
        for i, (n, d) in enumerate(pieces):
            x = 44 + (i % 4) * 136; y = 220 + (i // 4) * 70
            s.append('<rect class="dg-box" x="%d" y="%d" width="124" height="56" rx="14"/><text class="dg-m" x="%d" y="%d" text-anchor="middle">%s</text><text class="dg-s" x="%d" y="%d" text-anchor="middle" style="font-size:11px">%s</text>' % (x, y, x + 62, y + 24, n, x + 62, y + 42, d))
        s.append('<rect class="dg-gold" x="20" y="388" width="280" height="60" rx="18"/><text class="dg-t" x="40" y="414">The shell</text><text class="dg-s" x="40" y="434">The few pieces Android insists on</text>')
        s.append('<rect class="dg-box" x="316" y="388" width="280" height="60" rx="18"/><text class="dg-t" x="336" y="414">Android</text><text class="dg-s" x="336" y="434">No Google services needed</text>')
        s.append('<text class="dg-s" x="20" y="490">The same Core runs inside Plenty Connect, the household server.</text></svg></div>')
        return ''.join(s)
    # full diagram
    s.append('<text class="dg-s" x="20" y="28">THE APPS (each in its own repo, almost all in Rust)</text>')
    for i, a in enumerate(apps):
        x = 20 + i * 160
        s.append('<rect class="dg-info" x="%d" y="40" width="148" height="56" rx="16"/><text class="dg-t" x="%d" y="74" text-anchor="middle">%s</text>' % (x, x + 74, a))
    s.append('<rect class="dg-acc" x="20" y="124" width="660" height="290" rx="26"/><text class="dg-t" x="44" y="160">Plenty Core</text><text class="dg-s" x="160" y="160">21 Rust crates in one workspace</text>')
    allp = pieces + [('plenty-links', 'Links, clean'), ('plenty-codes', 'QR and barcodes'), ('plenty-photo', 'Photos'), ('plenty-ocr', 'Text in pictures'),
                     ('plenty-audio', 'Sound'), ('plenty-transcribe', 'Speech to words'), ('plenty-pdf', 'PDFs'), ('plenty-web', 'Web pages')]
    for i, (n, d) in enumerate(allp):
        x = 44 + (i % 4) * 156; y = 180 + (i // 4) * 56
        s.append('<rect class="dg-box" x="%d" y="%d" width="144" height="46" rx="12"/><text class="dg-m" x="%d" y="%d" text-anchor="middle">%s</text><text class="dg-s" x="%d" y="%d" text-anchor="middle" style="font-size:11px">%s</text>' % (x, y, x + 72, y + 20, n, x + 72, y + 36, d))
    s.append('<rect class="dg-gold" x="20" y="436" width="660" height="56" rx="18"/><text class="dg-t" x="44" y="470">plenty-shell</text><text class="dg-s" x="160" y="470">Keystore, notifications, permissions, calls, widgets: the few Java pieces</text>')
    s.append('<rect class="dg-box" x="20" y="506" width="660" height="44" rx="14"/><text class="dg-t" x="44" y="534">Android 8 or newer</text><text class="dg-s" x="220" y="534">No Google Play services needed</text>')
    s.append('<rect class="dg-acc" x="720" y="124" width="260" height="290" rx="26"/><text class="dg-t" x="744" y="160">Plenty Connect</text><text class="dg-s" x="744" y="182">The household server</text>')
    for i, (n, d) in enumerate([('plenty-protocol', 'the same requests'), ('plenty-crypto', 'the same sealing'), ('plenty-model', 'the same data'), ('plenty-sync', 'the same rules')]):
        y = 200 + i * 50
        s.append('<rect class="dg-box" x="744" y="%d" width="212" height="42" rx="12"/><text class="dg-m" x="760" y="%d">%s</text><text class="dg-s" x="760" y="%d" style="font-size:11px">%s</text>' % (y, y + 18, n, y + 33, d))
    s.append('<path class="dg-solid" d="M680 270 H720"/><text class="dg-m" x="690" y="262" style="font-size:10px">v1</text>')
    s.append('<rect class="dg-box" x="720" y="436" width="260" height="114" rx="18"/><text class="dg-t" x="744" y="470">Docker, at home</text><text class="dg-s" x="744" y="494">NAS, mini PC, Raspberry Pi</text><text class="dg-s" x="744" y="514">or an old laptop · about 32 MB</text>')
    s.append('</svg></div>')
    return ''.join(s)

# ================================================================== APPS
def apps_page():
    filt = '<div class="filters" role="group" aria-label="Show a group"><button type="button" data-filter="all" aria-pressed="true">All</button>%s</div>' % ''.join(
        '<button type="button" data-filter="%d" aria-pressed="false">%s</button>' % (i, esc(g[0])) for i, g in enumerate(GROUPS))
    cats = ''
    for i, (title, sub, slugs) in enumerate(GROUPS):
        cats += '<div class="cat" data-cat="%d"><div class="cat-head"><div><h2>%s</h2><p>%s</p></div><span class="count">%d apps</span></div><div class="appgrid">%s</div></div>' % (
            i, nb(title), esc(sub), len(slugs), ''.join(tile(s) for s in slugs))
    cats += '''<div class="cat" data-cat="x"><div class="cat-head"><div><h2>The household server</h2><p>It's optional, and it runs at home. Every app above works without it.</p></div></div>
<div class="appgrid">%s</div></div>''' % acard('/connect', 'connect', 'Plenty Connect', "Your household's own server, and the app that runs it.", '#13305A', '%s · %s' % (version('connect'), rel_word('connect').lower()))
    cats += '''<div class="cat" data-cat="y"><div class="cat-head"><div><h2>Made for Australia, and for&nbsp;families</h2><p>They aren't part of Plenty Apps: each has its own repo and its own F-Droid repo, and they keep the same promises.</p></div></div>
<div class="appgrid">%s%s%s</div></div>''' % (
        acard('/restock', 'restock', 'Restock', 'Half price? Prove it.', '#1E7A4F', '%s · %s' % (version('restock') or C['BRANDS']['restock']['version'], rel_word('restock', C['BRANDS']['restock']['version']).lower())),
        acard('/little-joey', 'little-joey', 'Little Joey', 'A baby tracker that stays with your family.', '#B4532F', '%s · %s' % (version('little-joey') or C['BRANDS']['little-joey']['version'], rel_word('little-joey', C['BRANDS']['little-joey']['version']).lower())),
        acard('/refuel', 'refuel', 'Plenty Refuel', 'Fuel prices and chargers near you.', '#17538A', '%s · %s · Australia' % (version('refuel') or C['BRANDS']['refuel']['version'], rel_word('refuel', C['BRANDS']['refuel']['version']).lower())),
    )
    cats += '''<div class="cat" data-cat="z"><div class="cat-head"><div><h2>Other apps built by Plenty&nbsp;Software</h2><p>Each has its own repo and its own look.</p></div></div>
<div class="appgrid">%s%s</div></div>''' % (
        acard('/watch', 'watch', 'Plenty Watch', 'Your own Jellyfin, on every screen.', '#2A3F8F', 'Coming later', 'later'),
        acard('/flow', 'flow', FLOW['name'], 'A Pilates class planner, for iPhone and iPad.', FLOW['colour'], '%s · %s' % (FLOW['version'], rel_word('', FLOW['version']).lower())))
    cats += '''<div class="cat" data-cat="s"><div class="cat-head"><div><h2>Plenty Office and Plenty&nbsp;Create</h2><p>Two suites for computers first, planned for around mid-2027. Each will have its own F-Droid repo.</p></div></div>
<div class="appgrid">%s</div></div>''' % ''.join(acard('/' + s, s, c['name'], c['tag'], c['colour'], 'Coming · planned', 'later') for s, c in SUITES.items())
    body = '''<div class="hero"><div class="wrap one" style="padding-bottom:36px">
<div>%s<span class="kicker">Plenty Apps</span><h1>Everyday apps that feel&nbsp;familiar.</h1>
<p class="lede">%d apps for the things you do every day, with %d more in development. They look and work the same way, back up the same way, and can share one server at home. Every app is still in beta (version 0.x): it works, and we're still building and checking&nbsp;it.</p>
<div class="btns" style="margin-top:28px"><a class="btn main" href="#install-apps-plenty-fdroid" data-fdroid="%s">%s Add the Plenty Apps repo</a><a class="btn ghost" href="#/download">How to install</a></div>
<p class="quiet alsocoming">Also coming: <a href="#/office">Plenty Office</a> and <a href="#/create">Plenty Create</a>, for computers first.</p>
</div></div></div>
<div class="toolbar"><div class="wrap">%s<label class="search">%s<span class="sr">Find an app</span><input id="appsearch" type="search" placeholder="Find an app, like music" autocomplete="off"></label></div></div>
<div class="wrap" style="padding-bottom:40px">%s<p class="none" id="appnone" hidden>No app matches that. Try a shorter word, like "music" or "texts".</p>
<div class="section tight" id="install" style="margin-top:32px">%s</div>
<p class="quiet" id="help" style="margin-top:8px">Questions? <a href="#/help">Help</a> has the answers that apply to every app, and each app's page has its own. Or email <a href="mailto:support@plentysoftware.org">support@plentysoftware.org</a>.</p></div>''' % (dev_banner("All these apps are still in development, so we don't recommend relying on them every day just&nbsp;yet."), len(APPS), len(DEV), fdroid_link('apps'), FDROID, filt, ic('search'), cats,
        install_block('apps', 'plenty-fdroid', 'One repo for every Plenty app'))
    return section('/apps', 'Plenty Apps', body)

def first_sentence(x):
    m = re.match(r'^(.*?[.!?])(\s|$)', x.strip()); t = m.group(1) if m else x.strip()
    return t[:1].upper() + t[1:]

def standouts(a, feats):
    """The short list at the top of an app's features: 4 to 6 lines, picked in plenty-fdroid's apps.py (each app's
    "standout": a feature's title, shown with its first sentence, or a (title, sentence) pair). Without one, the first five."""
    out = []
    by_title = {f[0]: f[1] for f in feats}
    for k in a.get('standout') or [f[0] for f in feats[:5]]:
        if isinstance(k, list): t, x = k
        elif k in by_title: t, x = k, first_sentence(by_title[k])
        else: sys.exit('%s: standout "%s" is not one of its features' % (a['slug'], k))
        out.append('<li><span class="icotile">%s</span><div><b>%s</b><p>%s</p></div></li>' % (ic('star'), inline(t), inline(x)))
    return '<ul class="standouts stagger">%s</ul>' % ''.join(out)

def feature_dialog(slug, name, feats):
    """Every feature from the app's card, with its full words, grouped, in a pop-up (a <dialog>: the browser traps focus,
    Esc closes it, and focus goes back to the button)."""
    groups = {}
    for t, x in feats:
        g = next((n for n, pat in ST['GROUPS'] if re.search(pat, t, re.I)), ST['MAIN_GROUP'])
        groups.setdefault(g, []).append((t, x))
    order = [ST['MAIN_GROUP']] + [n for n, _ in ST['GROUPS']]
    body = ''.join('<h3 class="fgroup">%s</h3><div class="flist">%s</div>' % (g, feat_cards(groups[g])) for g in order if g in groups)
    did = 'feat-' + slug
    return ('<dialog class="fdlg" id="%s" aria-labelledby="%s-t"><div class="fdlg-head"><h2 id="%s-t">%s</h2>'
            '<button class="iconbtn" type="button" data-close aria-label="Close">%s</button></div>'
            '<div class="fdlg-body" tabindex="0">%s<p class="small quiet" style="margin:20px 0 0">%d features. The same list is in the app\'s README on GitHub.</p></div></dialog>') % (
        did, did, did, nb('Everything %s can do' % name), ic('x'), body, len(feats))

def feat_cards(feats):
    return ''.join('<div class="fcard"><h3><span>%s</span></h3><p>%s</p></div>' % (inline(nb(t)), inline(x[:1].upper() + x[1:])) for t, x in feats)

FAMILY_ICONS = ['sync', 'download', 'look', 'lock', 'mail']
def family_strip():
    return ''.join('<div>%s<b>%s</b><span>%s</span></div>' % (ic(i), t, x) for (t, x), i in zip(FAMILY_STRIP, FAMILY_ICONS))

def trust_line(items):
    return '<div class="trust">%s</div>' % ''.join('<span>%s %s</span>' % (ic('check'), t) for t in items)

def safety_block(slug):
    """The plain safety section (content.py SAFETY) for apps with health, child-care or safety information."""
    if slug not in C['SAFETY']:
        return ''
    title, points, sources = C['SAFETY'][slug]
    src = ''
    if sources:
        src = '<h3>Where the information comes&nbsp;from</h3><ul class="safelist">%s</ul>' % ''.join(
            '<li><a href="%s" rel="noopener">%s</a>: %s.</li>' % (esc(u), esc(n), esc(w)) for n, u, w in sources)
    return ('<div class="wrap section tight" id="safety"><div class="head reveal"><span class="kicker">%s Safety</span><h2>%s</h2></div>'
            '<div class="card safety reveal"><ul class="safelist">%s</ul>%s<p class="small quiet">%s</p></div></div>') % (
        ic('shield'), nb(title), ''.join('<li>%s</li>' % esc(x) for x in points), src, esc(C['FAMILY_STATEMENT']))

def app_page(a):
    slug, name, colour = a['slug'], a['name'], a['colour']
    glow = '#3B4A57' if colour.lower() in ('#000000', '#2a2823', '#2a2f36') else colour
    v = version(slug)
    st, kind = status(slug)
    group = next((g[0] for g in GROUPS if slug in g[2]), 'Plenty Apps')
    short = name.replace('Plenty ', '')
    flist = [f for f in a['features'] if isinstance(f, list)]
    banner = dev_banner("%s is still in development, so we don't recommend relying on it every day just&nbsp;yet." % esc(name)) if in_dev(v) else ''
    relchip = ('<span class="chip warn"><span class="dot"></span>Beta</span>' if in_dev(v) else '<span class="chip ok"><span class="dot"></span>Full release</span>')
    lang = 'Rust, on Plenty Core' if a.get('lang') == 'rust' else 'Kotlin, moving to Rust later'
    sync = a.get('sync') or 'Its own things, with your household\'s server if you join one.'
    online = a.get('online') or 'Only your own server, if you join one. It doesn\'t go anywhere else.'
    privacy = a.get('privacy') or 'No ads, no account, no analytics, no tracking. Your things stay on your phone unless you join your own Plenty Connect server or pair your other phone.'
    faq = faq_items(slug)
    notes = ''
    if slug in TALK_FAMILY:
        notes = ('<div class="infocard reveal" style="margin-top:12px"><span class="i" aria-hidden="true">i</span><p><b>Why no RCS?</b> RCS needs a carrier\'s or Google\'s server to let an app in, and Android keeps it for apps that come with the phone. Apps from F-Droid can\'t get in, and we won\'t send your texts through Google Messages. Talk uses ordinary texts and picture messages, which reach everyone. <a href="#/help/rcs">Read the full answer</a>.</p></div>'
                 '<div class="infocard reveal" style="margin-top:16px"><span class="i" aria-hidden="true">i</span><p><b>Making it your default app.</b> On Android 15 and newer: Settings, Apps, %s, the ⋮ menu, Allow restricted settings. Then choose it under Default apps.</p></div>' % esc(name))
    if slug == 'news':
        notes = ('<div class="infocard reveal" style="margin-top:24px"><span class="i" aria-hidden="true">i</span><p><b>Plenty Software\'s news, already there.</b> Open Plenty News for the first time and the Plenty Software feed (the milestones on <a href="#/news">the News page</a>) is already added, so there\'s something to read straight away. It\'s an ordinary feed: remove it like any other and it stays gone.</p></div>')
    redesign = ''
    if slug == SC['slug']:
        redesign = '<div class="infocard reveal" style="margin:0 0 24px"><span class="i" aria-hidden="true">i</span><p><b>A redesign with new features, in development.</b> %s</p></div>' % esc(SC['redesign'])
    credits = ''.join('<a class="chip" href="%s" rel="noopener">%s</a>' % (esc(u), esc(t)) for t, u in a.get('credits', []))
    built = ''.join('<a class="chip" href="%s" rel="noopener">%s · %s</a>' % (esc(u), esc(t), esc(l)) for t, u, l in a.get('built_with', []))
    repo = a['repo']
    # id="help": every app's "More help on the web" (plenty-core plenty-ui help.rs) opens /apps/<app>/#help
    faq_html = ('<div class="wrap section tight" id="help"><div class="head"><span class="kicker">Help</span><h2>%s</h2></div>%s<p class="small quiet" style="margin-top:16px">Settings, backups, moving phones, sharing and Plenty Connect work the same way in every app: see <a href="#/help">Help</a>. <a href="%s/%s/issues">Report a problem or share an idea</a>.</p></div>' % (
        nb('Questions about %s' % short), qa_list(faq) if faq else '', GH, repo))
    body = f'''<div class="apphero" style="--c:{glow}"><div class="wrap"><div>
{banner}{crumbs(name)}
<div class="apptitle">{ai(slug, 'xl', name + ' icon')}<div><h1>{esc(name)}</h1></div></div>
<p class="tag">{esc(a['tagline'])}</p>
<div class="chips" style="margin-bottom:20px">{'<span class="chip indev"><span class="dot"></span>Redesign in development</span>' if redesign else ''}{relchip}<span class="chip">Version {esc(v)}</span>{'<span class="chip warn">Older code, moving to Rust later</span>' if kind == 'old' else ''}</div>
<p class="intro">{inline(a['intro'])}</p>
<div class="btns" style="margin-top:28px"><a class="btn main lg" href="#install-apps-{repo}" data-fdroid="{fdroid_link('apps')}">{FDROID} Get it on F-Droid</a><a class="btn" href="{GH}/{repo}">{ic('github')} Source code</a><a class="btn ghost" href="{GH}/{repo}/releases">What's new</a></div>
{trust_line(['No account', 'No ads or tracking', 'Works offline', 'Open source'])}
</div>
{hero_duo(slug, name, colour)}
</div></div>
{glance(slug, a.get('summary') or a['tagline'], C['OFFLINE'].get(slug, 'Yes.'), yes_no(a.get('sync', '')), a.get('online') or "Only your own server, if you join one. Nothing else.", state_words(v))}
<div class="wrap">{redesign}<dl class="facts reveal"><div><dt>Version</dt><dd>{esc(v)} · {rel_word(slug).lower()}</dd></div><div><dt>Built with</dt><dd class="w">{esc(lang)}</dd></div><div><dt>Android</dt><dd class="w">8 and newer, no Google services</dd></div><div><dt>Licence</dt><dd>{esc(a.get('licence', 'GPL-3.0-or-later'))}</dd></div><div><dt>App ID</dt><dd class="mono">{esc(a['id'])}</dd></div><div><dt>Group</dt><dd class="w">{esc(group)}</dd></div></dl></div>
<div class="wrap section tight" style="padding-top:clamp(48px,6vw,80px)">{gallery(slug, name, colour)}</div>
<div class="wrap section tight"><div class="head reveal"><span class="kicker">Privacy facts</span><h2>What stays, what syncs, what goes&nbsp;online</h2></div>
<div class="pfacts reveal">
<div><div class="icotile gold">{ic('shield')}</div><h3>Privacy</h3><p>{inline(privacy)}</p></div>
<div><div class="icotile">{ic('sync')}</div><h3>What syncs through Plenty&nbsp;Connect</h3><p>{esc(sync)}</p><p class="small">Optional. Without a server, two phones can sync straight to each other over Wi-Fi, or through a folder.</p></div>
<div><div class="icotile info">{ic('globe')}</div><h3>What goes&nbsp;online</h3><p>{esc(online)}</p><p class="small">Every outside service is listed in the app's Privacy and security settings and its <a href="{GH}/{repo}/blob/main/SECURITY.md">SECURITY.md</a>.</p></div>
</div></div>
{safety_block(slug)}
<div class="wrap section tight"><div class="head reveal"><span class="kicker">What it does</span><h2>{nb('Where %s stands out' % name)}</h2></div>{standouts(a, flist)}
<div class="btns" style="margin-top:28px"><button class="btn main" type="button" data-dialog="feat-{slug}" aria-haspopup="dialog">{nb('Find out more about what %s can do' % name)}</button></div>{feature_dialog(slug, name, flist)}{notes}</div>
<div class="band"><div class="wrap section tight"><div class="head reveal" style="margin-bottom:24px"><span class="kicker">The family</span><h2 style="font-size:clamp(1.5rem,2.4vw,1.9rem)">What every Plenty app&nbsp;has</h2></div><div class="family-strip">{family_strip()}</div></div></div>
{faq_html}
<div class="wrap section tight">{install_block('apps', repo, 'Get %s' % name)}</div>
<div class="wrap section tight"><h2 style="font-size:1.4rem">Thank you</h2><p class="quiet">{esc(name)} is built with these open-source projects. Thank you to everyone who makes them.</p><div class="chips">{built}{credits}<a class="chip" href="#/about">Every library and its licence</a></div></div>
{prev_next(slug)}
'''
    return section('/apps/' + slug, name, body)

def coming_page(slug):
    c = C['COMING'][slug]
    label, ss = shots(slug)
    gal = '<div class="wrap section tight" style="padding-top:clamp(48px,6vw,80px)">%s</div>' % gallery(slug, c['name'], c['colour']) if ss else ''
    where = ('Part of Plenty Apps: it will come from the Plenty Apps F-Droid repo, signed with the family key.' if c['family'] else
             'Not part of Plenty Apps: it gets its own GitHub repo and its own F-Droid repo (watch.plentysoftware.org), under Plenty Software, signed with the family key.')
    feats = feat_cards(c['features'])
    extra = ''
    if slug == 'browser':
        extra = '''<div class="wrap section tight"><div class="head"><span class="kicker">Hardened by default</span><h2>A little more private, out of the&nbsp;box</h2>
<p class="lede">The usual Firefox hardening, chosen so that nothing gets awkward. Everything can be changed in Settings.</p></div>
<div class="tablewrap"><table class="table"><tr><th>Setting</th><th>Out of the box</th></tr>
<tr><td>Telemetry, studies, experiments</td><td>Removed from the app</td></tr><tr><td>Sponsored tiles, stories, promotions</td><td>Removed; a clean home screen</td></tr>
<tr><td>Ads and trackers</td><td>Blocked, with daily lists</td></tr><tr><td>Cross-site tracking protection</td><td>On (Firefox's own)</td></tr>
<tr><td>Cookies</td><td>On, so sign-ins and searches work</td></tr><tr><td>Delete cookies when Browser closes</td><td>Off, a setting</td></tr>
<tr><td>Passwords, passkeys, cards, addresses</td><td>Your phone's password manager; the browser saves none unless you turn it on</td></tr>
<tr><td>Mozilla account and sync</td><td>Not in the app; sync is through your own Plenty Connect</td></tr></table></div>
<p class="small quiet" style="margin-top:16px">Before the first release, the full list of defaults will be here and in the app's README.</p></div>'''
    body = '''<div class="apphero" style="--c:%s"><div class="wrap"><div>
%s
<div class="apptitle">%s<div><h1>%s</h1></div></div><p class="tag">%s</p>
<div class="chips" style="margin-bottom:20px"><span class="chip later"><span class="dot"></span>Coming later</span><span class="chip">Designed, not built yet</span></div>
<p class="intro">%s</p><p class="quiet" style="max-width:38rem">%s We'll build it once the other apps are finished and out.</p>
<div class="btns" style="margin-top:24px"><a class="btn" href="%s/plenty-%s">%s Follow it on GitHub</a><a class="btn ghost" href="#/development">See the roadmap</a></div></div>
%s</div></div>
%s%s
<div class="wrap section tight"><div class="head"><span class="kicker">The design</span><h2>What it will&nbsp;do</h2></div><div class="masonry">%s</div></div>%s%s''' % (
        c['colour'], crumbs(c['name']), ai(slug, 'xl', c['name'] + ' icon'), c['name'], esc(c['tag']), esc(c['intro']), where,
        GH, slug, ic('github'), hero_duo(slug, c['name'], c['colour']),
        glance(slug, c['tag'], syncs=('Yes: bookmarks, history and tabs, through your own Plenty Connect. Private tabs never.' if slug == 'browser' else
                                      "No. Your Jellyfin server already holds your library." if slug == 'watch' else None), state='Coming later: designed, not built yet'),
        gal, feats, extra, prev_next(slug))
    return section('/apps/' + slug if c['family'] else '/' + slug, c['name'], body)

def developing_page(slug):
    """A new app that's designed and being built (content.py DEVELOPING): the red In development pill where the version
    would be, what it's for, and what it does. It has no APK yet, so there's nothing to install."""
    c = DEV[slug]
    feats = feat_cards(c['features'])
    body = '''<div class="apphero" style="--c:%s"><div class="wrap"><div>
%s
<div class="apptitle">%s<div><h1>%s</h1></div></div><p class="tag">%s</p>
<div class="chips" style="margin-bottom:20px"><span class="chip indev"><span class="dot"></span>In development</span><span class="chip">%s</span></div>
<p class="intro">%s</p><p class="quiet" style="max-width:38rem">It isn't out yet. When it is, it comes from the Plenty Apps F-Droid repo like the rest of the family, signed with the same key, and it'll be announced on the <a href="#/news">News page</a>.</p>
<div class="btns" style="margin-top:24px"><a class="btn" href="#/apps">Browse the apps</a><a class="btn ghost" href="#/development#roadmap">See what's coming</a></div></div>
%s</div></div>
%s
<div class="wrap section tight"><div class="head"><span class="kicker">What it does</span><h2>%s</h2></div><div class="masonry">%s</div></div>
<div class="band"><div class="wrap section tight"><div class="head reveal" style="margin-bottom:24px"><span class="kicker">The family</span><h2 style="font-size:clamp(1.5rem,2.4vw,1.9rem)">What every Plenty app&nbsp;has</h2></div><div class="family-strip">%s</div></div></div>%s''' % (
        c['colour'], crumbs(c['name']), ai(slug, 'xl', c['name'] + ' icon'), esc(c['name']), esc(c['tag']), esc(c['built']), esc(c['intro']),
        hero_duo(slug, c['name'], c['colour']), glance(slug, c['tag'], state='In development: not out yet'), nb('What %s is being built to do' % c['name']), feats, family_strip(), prev_next(slug))
    return section('/apps/' + slug, c['name'], body)

def brand_page(slug):
    b = C['BRANDS'][slug]
    gal = gallery(slug, b['name'], b['colour'])
    feats = feat_cards(b['features'])
    verdicts = ''
    if b.get('verdicts'):
        verdicts = '<div class="wrap section tight"><div class="head"><span class="kicker">What it tells you</span><h2>Is this special worth&nbsp;it?</h2><p class="lede">A yellow ticket doesn\'t tell you whether the price is actually low. Restock keeps the price history of the things you buy, at the shops you use, and answers in plain words. Each colour always comes with its word.</p></div><div class="grid g3">%s</div></div>' % ''.join(
            '<div class="card flat"><span class="chip" style="background:color-mix(in srgb,%s 20%%,var(--surf-1));color:var(--text)"><span class="dot" style="color:%s"></span>%s</span><p class="quiet" style="margin-top:14px">%s</p></div>' % (c, c, t, x) for t, x, c in b['verdicts'])
    rk = b['fdroid']
    extra = safety_block(slug)
    if slug == 'restock':
        extra += '<div class="wrap"><div class="infocard" style="margin-top:28px"><span class="i" aria-hidden="true">i</span><p><b>Moving to Plenty Connect.</b> Restock is being rebuilt on Plenty Core, and will sync through Plenty Connect. The separate Restock server is being retired: people using one will see a notice in the app explaining the move, with nothing lost. Without a server, phones keep sharing straight over Wi-Fi. Restock on iPhone and iPad is installed from a computer for now.</p></div></div>'
    body = '''<div class="apphero" style="--c:%s"><div class="wrap"><div>
%s%s
<div class="apptitle">%s<div><h1>%s</h1></div></div><p class="tag">%s</p>
<div class="chips" style="margin-bottom:20px"><span class="chip %s"><span class="dot"></span>%s</span><span class="chip">Its own F-Droid repo</span></div>
<p class="intro">%s</p>
<div class="btns" style="margin-top:28px"><a class="btn main lg" href="#install-%s-%s" data-fdroid="%s">%s Get it on F-Droid</a><a class="btn" href="%s/%s">%s GitHub</a></div>
%s</div>
%s</div></div>
%s
<div class="wrap"><dl class="facts four reveal"><div><dt>Version</dt><dd>%s</dd></div><div><dt>Made by</dt><dd>Plenty Software</dd></div><div><dt>Android</dt><dd class="w">8 and newer, no Google services</dd></div><div><dt>Licence</dt><dd>GPL-3.0-or-later</dd></div></dl></div>%s
<div class="wrap section tight" style="padding-top:clamp(48px,6vw,80px)">%s</div>%s
<div class="wrap section tight"><div class="head"><span class="kicker">What's in it</span><h2>Made for how you really&nbsp;use&nbsp;it</h2></div><div class="masonry">%s</div><p class="small quiet" style="margin-top:16px">%s</p></div>
<div class="wrap section tight">%s</div>
<div class="wrap section tight" id="help"><div class="head"><span class="kicker">Help</span><h2>%s</h2></div><p class="quiet">Open an issue on <a href="%s/%s/issues">%s's GitHub page</a>: say what you did, what you expected and what happened, with the app and Android versions. Or email <a href="mailto:support@plentysoftware.org">support@plentysoftware.org</a>. Settings, backups and sharing work much the same as in every Plenty app: see <a href="#/help">Help</a>.</p></div>%s''' % (
        b['colour'], dev_banner("%s is still in development, so we don't recommend relying on it every day just&nbsp;yet." % esc(b['name'])) if in_dev(version(slug) or b['version']) else '',
        crumbs(b['name']), ai(slug, 'xl', b['name'] + ' icon'), b['name'], esc(b['tag']), 'warn' if in_dev(version(slug) or b['version']) else 'ok', esc(b['status']), esc(b['intro']),
        rk, b['repo'], fdroid_link(rk), FDROID, GH, b['repo'], ic('github'),
        trust_line(['No account', 'No ads or tracking', 'Open source']), hero_duo(slug, b['name'], b['colour']),
        glance(slug, b['tag'], C['OFFLINE'].get(slug), C['BRAND_GLANCE'][slug][0], C['BRAND_GLANCE'][slug][1], state_words(version(slug) or b['version'])),
        esc(version(slug) or b['version']), extra, gal, verdicts, feats, esc(b['note']), install_block(rk, b['repo'], 'Get %s' % b['name']),
        nb('Help with %s' % b['name']), GH, b['repo'], esc(b['name']), prev_next(slug))
    return section('/' + slug, b['name'], body)

def flow_page():
    """/flow/: Plenty Flow, the Pilates class planner for iPhone and iPad (content.py FLOW). The same layout as the other
    apps' pages, with more pictures (tools/shots.json "flow", taken from the app itself with made-up data by
    .github/workflows/flow-shots.yml), a walk through a class, the iPad, and how to install it while it isn't in the App Store."""
    f = FLOW
    slug, name, colour, gh = 'flow', f['name'], f['colour'], f['gh']
    _, ss = shots(slug)
    by = {s['cls'].rsplit('-', 1)[1]: s for s in ss}
    feats = feat_cards(f['features'])
    def walk(n, picks, kicker, head, text, ticks, flip=False):
        vis = ''.join(dev(by[k]) for k in picks if k in by)
        return '''<div class="spot%s reveal"><div class="spot-vis" data-layer="phones" style="--c:%s">%s</div>
<div><span class="name">%d · %s</span><h3>%s</h3><p class="lede">%s</p><ul class="ticks">%s</ul></div></div>''' % (
            ' flip' if flip else '', colour, vis, n, esc(kicker), nb(head), esc(text), ''.join('<li><div>%s</div></li>' % inline(t) for t in ticks))
    walks = ''.join(walk(i + 1, *w, flip=bool(i % 2)) for i, w in enumerate(f['walk']))
    ipad = ''
    if os.path.exists(os.path.join(OUT, 'img', 'shots', 'flow', 'ipad.webp')):
        ipad = '''<div class="wrap section tight"><div class="head reveal"><span class="kicker">iPad</span><h2>%s</h2><p class="lede">%s</p></div>
<figure class="reveal" style="margin:0"><img src="/img/shots/flow/ipad.webp" srcset="/img/shots/flow/ipad-760.webp 760w, /img/shots/flow/ipad.webp 1200w" sizes="(max-width:1240px) 92vw, 1160px" width="1200" height="900" alt="%s" loading="lazy" decoding="async" style="display:block;width:100%%;height:auto;border-radius:22px;border:1px solid var(--line);box-shadow:var(--shadow)">
<figcaption class="small quiet center" style="margin-top:14px">%s</figcaption></figure></div>''' % (
            nb(f['ipad'][0]), esc(f['ipad'][1]), esc(f['ipad'][2]), esc(f['ipad'][3]))
    steps = ''.join('<li><div>%s</div></li>' % inline(x) for x in f['install'])
    good = ''.join('<li><div>%s</div></li>' % inline(x) for x in f['install_notes'])
    privacy = ''.join('<li><div>%s</div></li>' % inline(x) for x in f['privacy'])
    built = ''.join('<a class="chip" href="%s" rel="noopener">%s · %s</a>' % (esc(u), esc(t), esc(l)) for t, u, l in f['built_with'])
    v = f['version']
    banner = dev_banner("%s is still in development, so we don't recommend relying on it every day just&nbsp;yet." % esc(name)) if in_dev(v) else ''
    rel = rel_word('', v)
    body = f"""<div class="apphero" style="--c:{colour}"><div class="wrap"><div>
{banner}{crumbs(name)}
<div class="apptitle">{ai(slug, 'xl', name + ' icon')}<div><h1>{esc(name)}</h1></div></div><p class="tag">{esc(f['tag'])}</p>
<div class="chips" style="margin-bottom:20px"><span class="chip {'warn' if in_dev(v) else 'ok'}"><span class="dot"></span>{rel}</span><span class="chip">Version {esc(v)}</span><span class="chip">iPhone and iPad</span><span class="chip">Its own look</span></div>
<p class="intro">{esc(f['intro'])}</p>
<div class="btns" style="margin-top:28px"><a class="btn main lg" href="#get-it">{ic('download')} How to get it</a><a class="btn" href="{gh}">{ic('github')} Source code</a><a class="btn ghost" href="{gh}/releases">What's new</a></div>
{trust_line(['No account', 'No ads or tracking', 'Works offline', 'Open source'])}</div>
{hero_duo(slug, name, colour)}</div></div>
{glance(slug, f['tag'], 'Yes.', 'No. It keeps everything on your iPhone or iPad.', 'Nothing. Everything stays on your device.', state_words(v))}
<div class="wrap"><dl class="facts reveal"><div><dt>Version</dt><dd>{esc(v)} · {rel.lower()}</dd></div><div><dt>Released</dt><dd>{esc(f['released'])}</dd></div><div><dt>Made by</dt><dd>Plenty Software</dd></div><div><dt>iPhone and iPad</dt><dd class="w">iOS and iPadOS 15 or newer</dd></div><div><dt>Licence</dt><dd>GPL-3.0-or-later</dd></div><div><dt>App ID</dt><dd class="mono">{esc(f['id'])}</dd></div></dl></div>
<div class="wrap section tight" style="padding-top:clamp(48px,6vw,80px)">{gallery(slug, name, colour)}</div>
<div class="wrap section tight"><div class="head center reveal"><span class="kicker">A class, start to finish</span><h2>From a blank page to the end of&nbsp;class</h2><p class="lede">{esc(f['walk_intro'])}</p></div>{walks}</div>
{ipad}
<div class="wrap section tight"><div class="head"><span class="kicker">What's in it</span><h2>Everything it does, in&nbsp;detail</h2></div><div class="masonry">{feats}</div>
<div class="infocard reveal" style="margin-top:12px"><span class="i" aria-hidden="true">i</span><p><b>Coming later.</b> {esc(f['later'])}</p></div>
<p class="small quiet" style="margin-top:16px">{esc(f['note'])}</p></div>
<div class="band"><div class="wrap section tight"><div class="head reveal"><span class="kicker">Privacy facts</span><h2>Everything stays on your&nbsp;device</h2></div>
<ul class="ticks">{privacy}</ul><p class="small quiet" style="margin-top:16px">The full list, with every permission it asks for, is in <a href="{gh}/blob/main/PRIVACY.md">PRIVACY.md</a>.</p></div></div>
<div class="wrap section tight" id="get-it"><div class="card reveal"><span class="kicker">{ic('download')} How to get it</span><h2>{nb('Installing ' + name + ' on an iPhone or iPad')}</h2>
<p class="quiet" style="max-width:44rem">{esc(f['install_intro'])}</p>
<ol class="steps" style="margin-top:20px">{steps}</ol>
<h3 style="margin-top:28px">Good to know</h3><ul class="ticks">{good}</ul>
<div class="btns" style="margin-top:26px"><a class="btn main" href="{gh}/releases/latest">{ic('download')} Get the newest release</a><a class="btn" href="{gh}/blob/main/docs/IPHONE.md">The full install guide</a></div></div></div>
<div class="wrap section tight" id="help"><div class="head"><span class="kicker">Help</span><h2>{nb('Help with ' + name)}</h2></div><p class="quiet">Open an issue on <a href="{gh}/issues">{esc(name)}'s GitHub page</a>: say what you did, what you expected and what happened, with the app version and your iPhone or iPad. Or email <a href="mailto:support@plentysoftware.org">support@plentysoftware.org</a>.</p></div>
<div class="wrap section tight"><h2 style="font-size:1.4rem">Thank you</h2><p class="quiet">{esc(name)} is built with these open-source projects. Thank you to everyone who makes them.</p><div class="chips">{built}</div></div>
{prev_next(slug)}
"""
    return section('/flow', name, body)

# ================================================================== CONNECT
# ------------------------------------------------------------------ Plenty Office and Plenty Create (content.py SUITES)
def suite_page(slug):
    """A planned suite built on the Craft apps: what's in it, a sketch of its home, how saving works, what comes when,
    and the credit to the Craft apps it's built on. It isn't out, so there's nothing to download."""
    c = SUITES[slug]
    other = 'create' if slug == 'office' else 'office'
    names = [a[4] for a in c['apps']]
    craft = (', '.join(names[:-1]) + ' and ' + names[-1]) if len(names) > 1 else names[0]
    apps = ''.join('<div class="suiteapp">%s<div><h3>%s</h3><p>%s</p><p class="small quiet">Built on %s.</p></div></div>' % (
        ai(s, "m", n + " logo"), esc(n), esc(w), esc(cn)) for s, n, w, _r, cn in c['apps'])
    if c.get('more'):
        apps += '<div class="suiteapp tocome"><span class="plus" aria-hidden="true">+</span><div><h3>More to come</h3><p>%s</p></div></div>' % esc(c['more'])
    how = ''.join('<div class="fcard"><h3>%s</h3><p>%s</p></div>' % (esc(t), esc(w)) for t, w in c['how'])
    later = ''.join('<div class="fcard"><h3>%s</h3><p>%s</p></div>' % (esc(t), esc(w)) for t, w in c['later'])
    later += '<div class="fcard"><h3>Its own F-Droid repo</h3><p>When %s is out, it comes from an F-Droid repo of its own, not the Plenty Apps one. It will be announced on the <a href="#/news">News page</a>.</p></div>' % esc(c['name'])
    rows = ''.join(('<li><b><a href="{g}{r}" rel="noopener">{cn}</a></b><span>Becomes {n}</span><span>Licence: <a href="{g}{r}/blob/HEAD/LICENSE-MIT" rel="noopener">MIT</a> or '
                    '<a href="{g}{r}/blob/HEAD/LICENSE-APACHE" rel="noopener">Apache-2.0</a></span></li>').format(g=C['CRAFT_GH'], r=r, cn=esc(cn), n=esc(n))
                   for _s, n, _w, r, cn in c['apps'])
    pic, high, alt = c['sketch']
    desk = ''.join('<figure class="sketch deskmore"><img src="/img/drawn/%s" alt="%s" width="960" height="%d" loading="lazy" decoding="async"><figcaption>%s. A sketch, not a screenshot.</figcaption></figure>' % (f, esc(al), h, esc(cap)) for f, h, cap, al in c['desk'])
    phones = ''.join('<figure>%s<figcaption>%s</figcaption></figure>' % (drawn('%s/%s' % (slug, f)), esc(cap)) for f, cap in c['phones'])
    mail = '<p class="quiet" style="margin-top:20px">%s</p>' % c['mail'] if c['mail'] else ''
    body = f'''<div class="apphero suite" style="--c:{c['colour']}"><div class="wrap one"><div>
<nav class="crumbs" aria-label="Breadcrumb"><a href="#/">Home</a><span aria-hidden="true">›</span><span aria-current="page">{esc(c['name'].replace('Plenty ', ''))}</span></nav>
<div class="apptitle">{ai(slug, 'xl', c['name'] + ' logo')}<div><h1>{esc(c['name'])}</h1></div></div>
<p class="tag">{esc(c['tag'])}</p>
<div class="chips" style="margin-bottom:20px"><span class="chip later"><span class="dot"></span>Coming</span><span class="chip">Planned: work starts around mid&#8209;2027</span><span class="chip">Linux desktop first</span></div>
<p class="intro">{esc(c['intro'])}</p>
<div class="infocard credit"><span class="i" aria-hidden="true">i</span><p><b>Built on the Craft apps. Thank you.</b> {esc(c['name'])} is built on {esc(craft)}, {'open-source apps' if len(names) > 1 else 'an open-source app'} from the ArtCraft project. <a href="#credit">Links and licences</a></p></div>
<div class="btns" style="margin-top:24px"><a class="btn" href="#/development#roadmap">See the roadmap</a><a class="btn ghost" href="#/{other}">{esc(SUITES[other]['name'])}</a></div>
</div></div></div>
{glance(slug, c['tag'], syncs='Yes: your files, through your own Plenty Connect, and backed up at home. You can keep a file on the computer only instead.', state='Planned: work starts around mid-2027, Linux desktop first, phone apps later')}
<div class="wrap section tight"><div class="head"><span class="kicker">What's in it</span><h2>{nb('The apps in %s' % c['name'])}</h2></div><div class="suiteapps">{apps}</div>{mail}</div>
<div class="wrap section tight"><div class="head"><span class="kicker">The home</span><h2>One place to start</h2><p class="lede">{esc(c['home'])}</p></div>
<figure class="sketch"><img src="/img/drawn/{pic}" alt="{esc(alt)}" width="960" height="{high}" loading="lazy" decoding="async"><figcaption>A sketch of what's planned, with made-up files. It isn't a screenshot, and it may change.</figcaption></figure></div>
<div class="wrap section tight"><div class="head"><span class="kicker">Sketches</span><h2>{nb('How %s is planned to look' % c['name'])}</h2><p class="lede">Drawn from the plans, with made-up files and names. Nothing here is built yet, and it may change. On a computer, each app keeps the screens of the Craft app it's built on.</p></div>
{desk}<div class="shots sketchphones">{phones}</div></div>
<div class="wrap section tight"><div class="head"><span class="kicker">How it works</span><h2>Opening and saving&nbsp;files</h2></div><div class="masonry">{how}</div></div>
<div class="wrap section tight"><div class="head"><span class="kicker">What comes when</span><h2>Computers first, phones&nbsp;later</h2><p class="lede">Nothing is built yet. Work starts around mid-2027.</p></div><div class="masonry">{later}</div></div>
<div class="wrap section tight" id="credit"><div class="head"><span class="kicker">Credit</span><h2>{nb('What %s is built on' % c['name'])}</h2>
<p class="lede">Thank you to the people who make the Craft apps. {esc(c['name'])} wouldn't exist without their work.</p></div>
<ul class="credits">{rows}</ul>
<p class="small quiet" style="margin-top:16px">The names {esc(', '.join(['ArtCraft'] + names[:-1]) + ' and ' + names[-1])} belong to their owners. We use them here only to say where the code comes from. {esc(c['name'])} won't use their logos or marks, and it isn't made or endorsed by them. Every licence and notice file from their code is kept.</p></div>
'''
    return section('/' + slug, c['name'], body)

def connect_faq():
    """The Connect questions, with "What do I need" kept in step with the What you need section on this page (round 3)."""
    need = ('Any computer that can run Docker and stays on: an old laptop, a mini PC running Proxmox, a NAS running TrueNAS or Unraid, '
            'or a Raspberry Pi 4 or 5. It\'s light: about 10 MB of memory idle and under 50 MB at its busiest, with 1 GB for the whole '
            'machine at the least and 2 GB recommended. Storage is 1 to 2 GB for the app plus about 1 GB per person for each year of data. '
            'See What you need, above, for the table and a storage calculator.')
    return [(q, need if q.startswith('What do I need to run') else a) for q, a in H['CONNECT_FAQ']]

def connect_page():
    c = CONNECT
    feats = feat_cards([(f[0], f[1][:420] + ('…' if len(f[1]) > 420 else '')) for f in c['features'] if isinstance(f, list) and f[0] not in ('The web page',)])
    compose = '''services:
  plenty-connect:
    image: ghcr.io/plentysoftware/plenty-connect:latest
    restart: unless-stopped
    ports:
      - "8787:8787"
    environment:
      TZ: Australia/Brisbane
    volumes:
      - ./data:/data'''
    body = f'''<div class="apphero" style="--c:#13305A"><div class="wrap"><div>
{dev_banner("Plenty Connect is still in development, so we don't recommend relying on it every day just&nbsp;yet.") if in_dev(version('connect')) else ''}{crumbs('Plenty Connect')}
<div class="apptitle">{ai('connect', 'xl', 'Plenty Connect icon')}<div><h1>Plenty Connect</h1></div></div><p class="tag">Your household's own&nbsp;server.</p>
<div class="chips" style="margin-bottom:20px"><span class="chip {'warn' if in_dev(version('connect')) else 'ok'}"><span class="dot"></span>{rel_word('connect')}</span><span class="chip">Server and app {esc(version('connect'))}</span><span class="chip">Rust, on Plenty Core</span></div>
<p class="intro">{inline(c['intro'])}</p>
<div class="btns" style="margin-top:28px"><a class="btn main lg" href="#run-it">{ic('server')} Run it at home</a><a class="btn" href="#install-apps-plenty-connect" data-fdroid="{fdroid_link('apps')}">{FDROID} Get the phone app</a><a class="btn ghost" href="{GH}/plenty-connect">{ic('github')} GitHub</a></div>
{trust_line(['Runs at home', 'Encrypted link and disk', 'Optional', 'Open source'])}</div>
{hero_duo('connect', 'Plenty Connect', '#0F1F3A')}</div></div>
<div class="wrap"><div class="trio stagger">{''.join('<section class="card reveal"><div class="icotile">%s</div><h2>%s</h2><p>%s</p></section>' % (ic(i_), esc(t_), esc(x_)) for t_, i_, x_ in C['CONNECT_TRIO'])}</div>
<p class="small quiet trio-foot">{esc(state_words(version('connect')))} · <a href="#run-it">How to run it</a> · <a href="#/apps">The apps that use it</a></p></div>
<div class="wrap section"><div class="head center"><span class="kicker">How a household works</span><h2>One server for the whole&nbsp;household</h2><p class="lede">One person sets up the server and becomes its first admin. Everyone else joins with one scan, and then every Plenty app on their phone joins with a&nbsp;tap.</p></div>
<div class="grid g4 stagger">
<div class="card reveal"><div class="icotile">{ic('phone')}</div><h3>Join once, from any&nbsp;app</h3><p class="quiet">Scan the QR code in any Plenty app and tick the others on the phone, and they all join together. An app you install later just says Welcome back.</p></div>
<div class="card reveal"><div class="icotile">{ic('people')}</div><h3>Share what you&nbsp;choose</h3><p class="quiet">Keep things to yourself, share with everyone at home, or with picked people, each "can edit" or "view only".</p></div>
<div class="card reveal"><div class="icotile">{ic('lock')}</div><h3>Locked where it&nbsp;counts</h3><p class="quiet">Locked notes and folders, locked backups, and files sent between people are sealed on the phone: even the server can't open them.</p></div>
<div class="card reveal"><div class="icotile">{ic('download')}</div><h3>Backups that prove themselves</h3><p class="quiet">A copy of everything, every night, kept for as long as you choose and put back with a tap. Every Sunday the newest one is opened and checked, so you know it works.</p></div>
</div>
<div class="infocard reveal" style="margin-top:24px"><span class="i" aria-hidden="true">i</span><p><b>The web page is for the household's admins only.</b> Everyone else uses the Plenty Connect app, or each app, to see, download or delete their own things. Admins can download a copy of anyone's data, and each download is logged and shows in that person's own "Who saw what"; downloading your own tells nobody. Public links you choose to make (a view-only calendar, a shared folder of bookmarks) still open in any browser.</p></div><div class="infocard reveal" style="margin-top:16px"><span class="i" aria-hidden="true">i</span><p><b>What admins can see.</b> Until end-to-end encryption arrives, the household's admins can see and download people's data, apart from the things sealed on the phone (locked notes and folders, locked backups and files sent between people). That's why a household server is run by someone the family trusts. End-to-end encryption is planned as a step in setting up the server, turned on unless the admin turns it off; then admins can't read people's things either.</p></div></div>
<div class="band"><div class="wrap section"><div class="split"><div><span class="kicker">What it keeps in step</span><h2>Every app, one&nbsp;server</h2><p class="lede">Your phone, your partner's phone and the kids' tablet, all in step. Contacts, calls and texts, calendars, notes, lists, alarms, cards, recordings, recipes, warranties, plants, bookmarks, health, news, places and more, each app switched on the first time anyone uses it.</p></div><div>{household_svg()}</div></div></div></div>
<div class="wrap section tight" style="padding-top:clamp(48px,6vw,80px)">{gallery('connect', 'the Plenty Connect app', '#0F1F3A')}</div>
<div class="wrap section tight"><div class="head"><span class="kicker">Features</span><h2>What it does</h2></div><div class="masonry">{feats}</div></div>
<div class="band"><div class="wrap section" id="run-it"><div class="split" style="align-items:start"><div><span class="kicker">{ic('server')} Self-hosting</span><h2>Run it at&nbsp;home</h2>
<p class="lede">Any computer that can run Docker and stays on: an old laptop, a mini PC running Proxmox, a NAS running TrueNAS or Unraid, or a Raspberry Pi 4 or 5. It's light: about 10 MB of memory when it's idle. <a href="#need">What you need</a></p>
<ol class="steps" style="margin-top:24px"><li><div><b>Start the container</b> with Dockge, Portainer or a compose.yaml.</div></li><li><div><b>Open the web page</b> on port 8787, enter the set-up code from the container's log, name your household and set your passphrase. You're the first admin.</div></li><li><div><b>Add people and phones.</b> Each new phone scans a QR code in the Plenty Connect app.</div></li><li><div><b>Keep data/keys.json safe,</b> somewhere off the server: without it, the data and backups can't be read.</div></li></ol>
<div class="btns" style="margin-top:28px"><a class="btn main" href="#/docs/connect-guide">Read the guide</a><a class="btn" href="{GH}/plenty-connect/blob/main/docs/guide.md">The full guide on GitHub</a></div></div>
<div><div class="card" style="padding:22px"><div class="term" style="border:0;padding:4px 6px"><div class="bar"><s></s><s></s><s></s></div><u>compose.yaml</u></div><pre aria-label="compose.yaml" style="border:0;background:none;padding:0 6px;margin:0"><code>{esc(compose)}</code></pre></div><p class="small quiet" style="margin-top:16px">Phones try the home address first, then an away address you give it: a Cloudflare Tunnel, your own reverse proxy, or Tailscale. Updates are a tap on the web page or in the app, with the small updater container.</p></div></div></div></div>
<div class="wrap section" id="need"><div class="head"><span class="kicker">{ic('server')} Requirements</span><h2>What you&nbsp;need</h2>
<p class="lede">Plenty Connect is very light. The server itself uses about 10 MB of memory when it's idle, and under 50 MB at its busiest, however big the household and however many apps you use. Most of what a machine needs is for its own system around it.</p></div>
<div class="grid g3">
<div class="card flat"><h3>Where it&nbsp;runs</h3><p class="quiet">An old laptop, a mini PC running Proxmox, or a NAS running TrueNAS or Unraid, each with the Docker container for now. Dedicated installs for Proxmox, Unraid, TrueNAS and more are coming.</p></div>
<div class="card flat"><h3>Memory</h3><p class="quiet">1 GB for the whole machine at the least, 2 GB recommended. That's for the system and Docker: Plenty Connect itself stays under 50&nbsp;MB.</p></div>
<div class="card flat"><h3>Processor</h3><p class="quiet">Any 64-bit computer from the last ten years, Intel, AMD or ARM, with 2 cores recommended. Everyday syncing takes a fraction of a second. On old hardware, setting up many phones at once is slower.</p></div></div>
<div class="needtable" style="margin-top:32px"><table class="table"><caption class="sr">What Plenty Connect needs, by household size</caption><thead><tr><th scope="col">Household</th><th scope="col">Plenty Connect's memory</th><th scope="col">Whole machine</th><th scope="col">Storage, first year</th><th scope="col">Each year after</th></tr></thead><tbody>
<tr><th scope="row">1 to 2 people</th><td data-label="Plenty Connect's memory">about 10 MB idle, under 50 MB busy</td><td data-label="Whole machine">1 GB, 2 GB recommended</td><td data-label="Storage, first year">2 to 4 GB</td><td data-label="Each year after">about 1 to 2 GB</td></tr>
<tr><th scope="row">2 to 4 people</th><td data-label="Plenty Connect's memory">about 10 MB idle, under 50 MB busy</td><td data-label="Whole machine">1 GB, 2 GB recommended</td><td data-label="Storage, first year">3 to 6 GB</td><td data-label="Each year after">about 2 to 4 GB</td></tr>
<tr><th scope="row">4 to 8 people</th><td data-label="Plenty Connect's memory">about 10 MB idle, under 50 MB busy</td><td data-label="Whole machine">1 GB, 2 GB recommended</td><td data-label="Storage, first year">5 to 10 GB</td><td data-label="Each year after">about 4 to 8 GB</td></tr></tbody></table></div>
<p class="small quiet" style="margin-top:14px">Storage is 1 to 2 GB for the app, plus about 1 GB per person for each year of data, with the default 3 months of nightly backups kept. The number of apps barely changes the memory. Storage grows mainly with Plenty Talk's texts (about half of it) and with the backups.</p>
<div class="card calc" id="storage-calc" hidden><h3>Work out your storage</h3>
<div class="calcrow"><label>People<input type="number" id="calc-people" min="1" max="50" value="4" inputmode="numeric"></label>
<label>Years of data<input type="number" id="calc-years" min="1" max="30" value="3" inputmode="numeric"></label>
<label>Months of backups kept<input type="number" id="calc-months" min="1" max="36" value="3" inputmode="numeric"></label></div>
<p class="calcout" aria-live="polite">About <b id="calc-result">11 GB</b> of storage.</p>
<p class="small quiet">1 GB for the app, plus people × years × 8.6 MB of data, and one nightly backup copy of it for every day kept.</p></div>
<div class="infocard" style="margin-top:24px"><span class="i" aria-hidden="true">i</span><p><b>Files and Photos, coming later,</b> will need about the size of everyone's photos and videos on top of this, often tens to hundreds of GB each. Backups won't copy them again each night.</p></div>
<p class="small quiet" style="margin-top:16px">Measured in January 2027 on a test server with made-up households of 2, 4 and 8 people, each with a busy year of data. Old hardware will be slower.</p></div>
<div class="wrap section tight" id="help"><div class="head"><span class="kicker">Help</span><h2>Questions about running&nbsp;it</h2></div>{qa_list(connect_faq())}</div>
<div class="wrap section tight">{install_block('apps', 'plenty-connect', 'Get the Plenty Connect app')}</div>
{prev_next('connect')}'''
    return section('/connect', 'Plenty Connect', body)

def subnav(items, current, label):
    """A row of tabs under the header, for pages that share one menu tab (Core and development; Help and the docs)."""
    return '<div class="subnav"><div class="wrap"><nav aria-label="%s">%s</nav></div></div>' % (label, ''.join(
        '<a href="#%s"%s>%s</a>' % (r, ' aria-current="page"' if r == current else '', t) for r, t in items))
CORE_TABS = [('/core', 'Plenty Core'), ('/development', 'Development'), ('/docs/core-plain', 'Core in plain words'), ('/docs/core-changes', 'Release history')]
HELP_TABS = [('/help', 'Questions and answers'), ('/docs', 'Docs'), ('/download', 'Getting the apps'), ('/help/rcs', 'Why no RCS?')]

# ================================================================== CORE
def core_page():
    readme = core_file('README.md')
    rows = re.findall(r'^\| `([a-z-]+)` \| (.+?) \|$', readme, re.M)
    table = '<div class="tablewrap"><table class="table"><tr><th>Crate</th><th>What it does</th></tr>%s</table></div>' % ''.join(
        '<tr><td class="mono">%s</td><td>%s</td></tr>' % (n, inline(d)) for n, d in rows)
    must = ''.join('<li><b>%s</b><span>%s</span></li>' % (nb(t), esc(x)) for t, x in C['MUST_DO'])
    hist = core_history(8)
    # What has shipped, from the release notes (dates in Australian Eastern time, the bundle's last release); then what's coming, without dates
    bundles = [('Bundle 1 · out 25 Dec', 'Big jobs in the background', 'Adding or deleting thousands at once says how far it\'s got, and a new phone gets everything back, each thing once.'),
               ('Bundle 2 · out 26 Dec', 'Every screen redrawn', 'Rounder, calmer and more finished, with one width for every menu and dialog.'),
               ('Bundle 3 · out 30 Dec', 'The foundations', 'Instant sync, Undo everywhere, What\'s new, Simple mode, and the family and data-control pages.'),
               ('Bundle 4 · out 31 Dec', 'Messages', 'Voice messages and their words, reactions with any emoji, swipe rows, suggestion chips and the media grid.'),
               ('Bundle 5 · out 1 Jan', 'Calls, contacts and widgets', 'My card, scanning a business card, birthdays, call statistics, I\'m OK, new widgets and Quick Settings tiles.'),
               ('Bundle 6 · out 2 Jan', 'The rest of Connect', 'Off-site backup and a copy with a friend, test restores, invites that end, guests, server health, CalDAV and CardDAV.'),
               ('Coming', 'Refining the six', 'Going back over what the bundles brought, to smooth and finish it.'),
               ('Coming', 'The rest of the family', 'Each app moves to the newest Plenty Core, one or two at a time, with everything the bundles brought.')]
    bund = ''.join('<div class="card"><div class="when">%s</div><h3>%s</h3><p class="quiet">%s</p></div>' % (a, nb(b), esc(c)) for a, b, c in bundles)
    body = f'''{subnav(CORE_TABS, '/core', 'Core and development')}<div class="hero"><div class="wrap"><div><span class="kicker">{ic('code')} Plenty Core</span><h1>The shared engine inside every Plenty&nbsp;app.</h1>
<p class="lede">One shared library, written once in Rust and used everywhere: in every app, and inside the Plenty Connect server. It handles sync, sealing, backups and storage, and it draws the Plenty&nbsp;look.</p>
<div class="btns" style="margin-top:28px"><a class="btn main" href="#/docs/core-plain">Read it in plain words</a><a class="btn" href="#/development">How it's developed</a><a class="btn ghost" href="{GH}/plenty-core">{ic('github')} plenty-core on GitHub</a></div>
<div class="chips" style="margin-top:24px"><span class="chip ok"><span class="dot"></span>Released {CORE_VER}</span><span class="chip warn">Beta</span><span class="chip">GPL-3.0-or-later</span></div></div>
<div>{core_term()}</div></div></div>
<div class="wrap"><div class="statrow reveal"><div><div class="num">{len(rows)}</div><span>Rust crates in one workspace</span></div><div><div class="num">{len(APPS)}</div><span>apps built on it, plus the server</span></div><div><div class="num">7</div><span>kinds of screen every update is checked on</span></div><div><div class="num">1</div><span>shared core, so one fix reaches every app</span></div></div></div>
<div class="wrap section tight" style="padding-top:clamp(40px,5vw,64px)"><div class="grid g3 stagger">
<div class="card reveal"><div class="icotile">{ic('bolt')}</div><h3>A fix made once reaches every&nbsp;app</h3><p class="quiet">A fault found in one app (a slow bulk delete, a Back button that loops) is fixed in Core and checked automatically, so the next app never has it.</p></div>
<div class="card reveal"><div class="icotile">{ic('sync')}</div><h3>The phone and the server can't&nbsp;disagree</h3><p class="quiet">They run the same code for requests, sealing and data, so they can't misunderstand each other.</p></div>
<div class="card reveal"><div class="icotile">{ic('shield')}</div><h3>Safer by&nbsp;design</h3><p class="quiet">Rust prevents whole kinds of crashes and security holes. No unsafe Rust in our own code outside the shell's reviewed system calls, and nothing personal in any log.</p></div></div></div>
<div class="wrap section"><div class="head"><span class="kicker">Architecture</span><h2>How it fits&nbsp;together</h2><p class="lede">Apps are built from Core's pieces. The only part that isn't Rust is the shell: a few small Java pieces Android insists on, written once and shared by every app.</p></div>
{core_svg()}</div>
<div class="band"><div class="wrap section"><div class="head"><span class="kicker">The pieces</span><h2>{len(rows)} crates, one&nbsp;workspace</h2><p class="lede">Each piece does one job. An app uses only what it needs.</p></div>{table}</div></div>
<div class="wrap section"><div class="head"><span class="kicker">The family's rules, in code</span><h2>What each app must&nbsp;do</h2><p class="lede">Every app that moves to the current Core goes down this list, and an automatic check guards each line wherever it can.</p></div><ol class="checklist">{must}</ol>
<p style="margin-top:20px"><a href="#/docs/standard">The Plenty Software Standard</a> has the rest.</p></div>
<div class="band"><div class="wrap section"><div class="split" style="align-items:start"><div><span class="kicker">What's next</span><h2>A few big updates, not lots of little&nbsp;ones</h2><p class="lede">The work goes out in six big, well-checked releases, each covering Core, Talk and Plenty Connect together. All six are&nbsp;out.</p></div>
<div class="timeline">{bund}</div></div></div></div>
<div class="wrap section"><div class="cat-head"><div><span class="kicker">Release history</span><h2 style="font-size:clamp(1.9rem,3.4vw,2.9rem)">Recent&nbsp;releases</h2></div><a class="btn" href="#/docs/core-changes">Every release {ic('arrow', 'arr')}</a></div><div class="timeline" style="margin-top:12px;max-width:860px">{hist}</div></div>'''
    return section('/core', 'Plenty Core', body)

def scrub(t):
    """Keeps the release history to what matters outside the project: sentences about how the work was organised
    (who asked for it, which test device, working notes) are left out."""
    out = []
    for sent in re.split(r'(?<=[.!?])\s+(?=[A-Z(*"])', t):
        if re.search(r"Declan|laptop|helper|Pixel|test phone|test device|/home/|192\.168|\bAI\b|\binbox|coordinator", sent):
            continue
        out.append(sent)
    return ' '.join(out)

def core_history(n, full=False):
    ch = core_file('CHANGES.md')
    parts = re.split(r'^## ', ch, flags=re.M)[1:]
    items = []
    for part in parts[: (len(parts) if full else n)]:
        head, _, rest = part.partition('\n')
        paras = [x.strip() for x in rest.strip().split('\n\n') if x.strip() and not x.strip().startswith(('-', '|', '#', '`'))]
        first = scrub(' '.join(paras[0].split('\n'))) if paras else ''
        first = re.sub(r'\s*\([^)]*\b(?:plan|track|step|Carry list)\b[^)]*\)', '', first)
        if len(first) > 320: first = first[:320].rsplit(' ', 1)[0] + '…'
        items.append('<div class="card"><div class="when">%s</div><h3>Plenty Core %s</h3><p class="quiet">%s</p></div>' % (
            esc(re.sub(r'^[\d.]+\s*', '', head).strip('() ') or 'December 2026'), esc(head.split(' ')[0]), inline(first)))
    return ''.join(items)

# ================================================================== DEVELOPMENT
def dev_page():
    pr = ''.join('<div class="card reveal"><div class="icotile">%s</div><h3>%s</h3><p class="quiet">%s</p></div>' % (ic(i), nb(t), esc(x)) for (t, x), i in zip(C['PRINCIPLES'], ['code', 'lock', 'access', 'shield', 'book', 'eye']))
    looks = ''.join('<div><i style="width:%dpx;height:%dpx"></i><b>%s</b><span>%s</span></div>' % (w, h, t, s) for (t, s), (w, h) in zip(C['LOOKS'], [(26, 48), (26, 48), (22, 40), (22, 40), (56, 42), (48, 26), (26, 48)]))
    road = ''.join('<div class="card reveal"><div class="when">%s</div><h3>%s</h3><p class="quiet">%s</p></div>' % (a, nb(b), esc(c)) for a, b, c in C['ROADMAP'])
    pipe = ''.join('<li><b>%s</b><span>%s</span></li>' % x for x in [
        ('The change', 'Made on GitHub, in the open.'), ('Every check', 'Every screen on seven kinds of screen, every button, the layout, a fresh install restored, a household syncing.'),
        ('A real phone', 'Tried by hand, with made-up data.'), ('Signed', 'Released when everything is green, with the one family key.'),
        ('Your phone', 'F-Droid and this site update by themselves. The app updates in place, with everything kept.')])
    body = f'''{subnav(CORE_TABS, '/development', 'Core and development')}<div class="hero"><div class="wrap one"><div><span class="kicker">{ic('code')} Development</span><h1>Made in the open, and checked before it reaches your&nbsp;phone.</h1>
<p class="lede">What we hold to, the checks every update has to pass, how releases are signed, what's coming next, and how you can&nbsp;help.</p>
<div class="btns" style="margin-top:28px"><a class="btn main" href="{GH}">{ic('github')} Plenty Software on GitHub</a><a class="btn" href="#/core">Inside Plenty Core</a><a class="btn ghost" href="#/docs">Read the docs</a></div></div></div></div>
<div class="wrap section tight"><div class="head"><span class="kicker">How a change gets to your phone</span><h2>The same five steps, every&nbsp;time</h2></div><ol class="pipe">{pipe}</ol>
<div class="infocard" style="margin-top:24px" id="how-its-made"><span class="i" aria-hidden="true">i</span><p><b>How it's made.</b> AI helps speed up the work, and helps with the privacy and security checks. Every change still goes through the same automatic checks on GitHub: the build and its tests, the screen walk on seven kinds of screen, the layout check, a fresh install restored, a household syncing and, for Plenty Core and the server, a check of every library against published security advisories. A person decides what goes in, and uses and tests the apps every day on real phones. No outside security audit has been done yet: paid, independent audits are planned once the software matures.</p></div></div>
<div class="wrap section tight"><div class="head"><span class="kicker">Principles</span><h2>What we keep coming back&nbsp;to</h2></div><div class="grid g3 stagger">{pr}</div></div>
<div class="band"><div class="wrap section"><div class="head"><span class="kicker">Process</span><h2>Every update, checked seven&nbsp;ways</h2>
<p class="lede">Every check runs on GitHub. The screen walk opens every page and presses every button, on seven kinds of screen, and the layout check fails the build if any words are cut off or run over each other.</p></div>
<div class="looks">{looks}</div>
<div class="infocard" style="margin-top:20px"><span class="i" aria-hidden="true">i</span><p><b>Where the apps run.</b> Android 8 and newer today, with no Google services needed. iPhone and iPad versions are coming soon, and Linux desktop apps are coming soon too: the apps are written in Rust on Plenty Core so the same code can be built for each.</p></div>
<div class="grid g3" style="margin-top:20px">
<div class="card flat"><h3>A household, syncing</h3><p class="quiet">A test household of devices syncs together through a real Plenty Connect server, with made-up data.</p></div>
<div class="card flat"><h3>A fresh install that gets everything&nbsp;back</h3><p class="quiet">An app may only promise your things come back after a fresh install once an automatic check has proved it.</p></div>
<div class="card flat"><h3>Then a real&nbsp;phone</h3><p class="quiet">Each release is tried by hand on a real phone, with made-up data, before it goes out.</p></div></div></div></div>
<div class="wrap section" id="signing"><div class="split" style="align-items:start"><div><span class="kicker">{ic('key')} Releases</span><h2>Signed with one family&nbsp;key</h2>
<p class="lede">Every Plenty app is signed with the same key, so F-Droid and GitHub give you exactly the same app, and an update from either installs over the other.</p>
<p class="small quiet" style="margin-top:24px">App signing certificate (SHA-256)</p><div class="fp">{C['APP_FP']}</div>
<p class="small quiet" style="margin-top:20px">Releases are built by GitHub Actions from the tagged source and published to our own F-Droid repos, which update by themselves after each release, and to GitHub. Each app comes as one APK per phone processor, and F-Droid picks the right one. We don't yet offer reproducible builds checked by F-Droid's own build servers: that's on the list for after 1.0.</p></div>
<div class="card"><h3>Version numbers</h3><p class="quiet">Versions starting with 0 are beta: still in development, and not recommended for daily use yet. Every app pins an exact released Plenty Core, so a new Core changes nothing for an app until that app moves to it. Everything leaves beta together at 1.0, tested by hand.</p>
<h3 style="margin-top:24px">Released in bundles</h3><p class="quiet">A few larger, well-checked updates rather than a constant stream of small ones.</p>
<h3 style="margin-top:24px">Plain release notes</h3><p class="quiet">Every release says what changed in plain words, and a release stops if its note doesn't name its version.</p></div></div></div>
<div class="band"><div class="wrap section" id="roadmap"><div class="head"><span class="kicker">Roadmap</span><h2>What comes&nbsp;next</h2><p class="lede">In order, and without dates: each step goes out once it passes every check.</p></div><div class="timeline" style="max-width:860px">{road}</div></div></div>
<div class="wrap section"><div class="head"><span class="kicker">{ic('heart')} Get involved</span><h2>Report, suggest, or send a&nbsp;fix</h2></div><div class="grid g3">
<div class="card"><div class="icotile">{ic('mail')}</div><h3>Report a&nbsp;problem</h3><p class="quiet">In any app: Settings, Send feedback. Email us (no account needed) or open an issue on the app's GitHub page: what you did, what you expected and what happened, with the app and Android versions.</p></div>
<div class="card"><div class="icotile gold">{ic('shield')}</div><h3>Security problems</h3><p class="quiet">Please don't open a public issue. Follow the app's SECURITY.md, or see <a href="{GH}/.github/blob/main/SECURITY.md">how to report a security problem</a>.</p></div>
<div class="card"><div class="icotile info">{ic('github')}</div><h3>Send a pull&nbsp;request</h3><p class="quiet">Every app builds from its GitHub repo, and every check runs on GitHub when you open a pull request. Read <a href="#/docs/standard">the Standard</a> first: it's how the apps stay alike.</p></div></div>
<p class="quiet" style="margin-top:24px">Or email <a href="mailto:support@plentysoftware.org">support@plentysoftware.org</a>.</p></div>'''
    return section('/development', 'Development', body)

# ================================================================== DOCS
DOCS = []  # (route, group, title, html, source, status)
def add_doc(route, group, title, body, source, state):
    DOCS.append((route, group, title, body, source, state))

def core_plain_md():
    """tools/docs/core-plain.md: the public copy of "Plenty Core in plain words", with today's versions filled in."""
    t = open(p('docs', 'core-plain.md')).read()
    return t.replace('COREVER', CORE_VER).replace('TALKVER', version('talk')).replace('CONNECTVER', version('connect'))

def standard_md():
    """tools/docs/standard.md: the public Plenty Software Standard."""
    return open(p('docs', 'standard.md')).read()

def look_book_html():
    themes = [('True black', '#000000', '#1C1C1E', '#F2F5F9'), ('Dark', '#0F1724', '#1B2433', '#F2F5F9'), ('Light', '#F4F6F9', '#FFFFFF', '#13233F')]
    sw = ''.join('<div><i style="background:linear-gradient(90deg,%s 50%%,%s 50%%)"></i><span><b>%s</b><small>page %s · card %s</small></span></div>' % (a, b, n, a, b) for n, a, b, _ in themes)
    fixed = [('Plenty navy', '#0F1F3A'), ('Plenty green', '#0B6E4F'), ('Accent green', '#2FBF71'), ('Gold', '#F5C451'), ('Information blue, dark', '#4DA3FF'), ('Information blue, light', '#1F6FD1'), ('Hang-up red', '#C62828'), ('Danger, dark', '#FF6B6B')]
    fx = ''.join('<div><i style="background:%s"></i><span><b>%s</b><small>%s</small></span></div>' % (c, n, c) for n, c in fixed)
    appc = ''.join('<div><i style="background:%s;display:grid;place-items:center">%s</i><span><b>%s</b><small>%s</small></span></div>' % (a['colour'], ai(a['slug'], 's'), esc(a['name'].replace('Plenty ', '')), a['colour']) for a in APPS[:16])
    return '''<h1>The Plenty look&nbsp;book</h1><div class="docmeta"><span class="chip ok">Public</span><span class="chip">Look book 2.0.0, public parts</span></div>
<p class="lede">The family's look in one place: themes, colours, type, corners and the rules every screen follows. The full page, with every Core piece drawn, lives with the standards.</p>
<h2>Three themes</h2><p>Dark first. Every app offers true black, dark and light, and starts from the phone's own choice.</p><div class="swatches">%s</div>
<h2>Fixed colours</h2><p>Navy and green from the logo, gold for the extra piece each part of the family adds. The ⓘ information icon is always blue, never the app's accent.</p><div class="swatches">%s</div>
<h2>Each app's own colour</h2><p>Each app has a bar colour and an accent, so you can tell them apart at a glance. Words on an accent always pass 4.5 to 1.</p><div class="swatches">%s</div>
<h2>Type, spacing and corners</h2>
<div class="tablewrap"><table><tr><th>Piece</th><th>Size</th></tr><tr><td>Large title on main screens</td><td>32 px, collapsing into the bar on scroll</td></tr><tr><td>Spacing</td><td>8, 12 and 20 px on an 8 px grid; 16 px side margins</td></tr>
<tr><td>Corners</td><td>Cards 24, bars 28, menus and dialogs 28, sheets 32, rows 20, fields 16</td></tr><tr><td>Menus and dialogs</td><td>One width (312 px on a 360 px phone), centred over a blurred page</td></tr>
<tr><td>Icon tiles</td><td>40 px rounded squares with 12 px corners: never pills</td></tr><tr><td>Controls</td><td>Search 52 px, tab pill 64 × 32, switch 52 × 32, round + 64 px, dial keys 72 px</td></tr>
<tr><td>Touch targets</td><td>At least 48 dp</td></tr></table></div>
<h2>The rules every screen follows</h2><ul><li>One main action on each screen, in the lower half, within reach of your thumb.</li><li>Every menu is the one centred menu, with Cancel in the same place.</li><li>Faint lines between the rows of a card, a gap between groups.</li><li>No single word alone on a line, in any title or button, at any text size.</li><li>Anything you can swipe or hold for also has a button.</li><li>Empty screens say one quiet line, with the next step as a button.</li><li>When something fails, plain words and the one button that fixes it. Never an error code.</li></ul>''' % (sw, fx, appc)

def connect_guide_md():
    run = next(g for g in H['COMMON'] if g[0].startswith('Plenty Connect'))
    out = ['# Running Plenty Connect', '', 'A short guide for the person who sets up and runs a household\'s server. The full guide is in the plenty-connect repo, docs/guide.md.', '',
           '## Set it up', '', 'Plenty Connect runs in Docker. Add this to Dockge, Portainer or a compose.yaml and start it:', '', '```',
           'services:', '  plenty-connect:', '    image: ghcr.io/plentysoftware/plenty-connect:latest', '    restart: unless-stopped', '    ports:', '      - "8787:8787"',
           '    environment:', '      TZ: Australia/Brisbane', '    volumes:', '      - ./data:/data', '```', '',
           'Open the web page on port 8787, enter the set-up code from the container\'s log, name your household and set your passphrase. You\'re the first admin. Keep `data/keys.json` safe, somewhere off the server: without it the data can\'t be read.', '']
    for q, a in H['CONNECT_FAQ']:
        out += ['## ' + q, '', a, '']
    out += ['## For everyone in the household', '']
    for q, a in run[1]:
        out += ['### ' + q, '', a, '']
    return '\n'.join(out)

def app_docs_html():
    rows = ''.join('<tr><td>%s %s</td><td><a href="%s/%s#readme">README</a> · <a href="%s/%s/blob/main/SECURITY.md">SECURITY.md</a> · <a href="#/apps/%s#help">Help</a> · <a href="%s/%s/releases">Releases</a></td></tr>' % (
        ai(a['slug'], 's').replace('class="ai s', 'style="display:inline-block;vertical-align:middle;margin-right:8px" class="ai s'), esc(a['name']), GH, a['repo'], GH, a['repo'], a['slug'], GH, a['repo']) for a in APPS)
    return '<h1>Each app\'s&nbsp;docs</h1><div class="docmeta"><span class="chip ok">Public</span><span class="chip">From each repo</span></div><p class="lede">Every app keeps its own README, its SECURITY.md (what it sends, where, and how each promise is kept) and its release notes in its own GitHub repo, so they\'re always current. Each app\'s questions and answers are on its page here.</p><div class="tablewrap"><table>%s</table></div>' % rows

def talk_help_md():
    out = ['# Plenty Talk: help', '', 'Questions about Plenty Talk, Phone, Messages and Contacts. The same answers are on each app\'s page and in the app (Settings, Help).', '']
    for q, a in H['FAQ']['talk']:
        out += ['## ' + q, '', a, '']
    return '\n'.join(out)

def docs_pages():
    add_doc('/docs/standard', 'The Standard', 'The Plenty Software Standard', md(standard_md()), 'Standard 5.0.0, public summary 2.0.0', 'Public as it is')
    add_doc('/docs/look-book', 'The Standard', 'The Plenty look book', look_book_html(), 'Look book 2.0.0, public parts', 'Public after trimming')
    add_doc('/docs/core-plain', 'Plenty Core', 'Plenty Core in plain words', md(core_plain_md()), 'Core in plain words 2.0.0, trimmed', 'Public after trimming')
    readme = core_file('README.md')
    pieces = readme.split('## What\'s in it', 1)[1].split('## Read more', 1)[0]
    add_doc('/docs/core-pieces', 'Plenty Core', 'The pieces and how they\'re checked', md('# The pieces and how they\'re checked\n\n' + pieces), 'plenty-core README.md', 'Public as it is')
    add_doc('/docs/core-changes', 'Plenty Core', 'Release history', '<h1>Plenty Core release&nbsp;history</h1><div class="docmeta"><span class="chip ok">Public after trimming</span><span class="chip">From CHANGES.md</span></div><p class="lede">The first paragraph of every release. Each release\'s full notes are on GitHub.</p><div class="timeline">%s</div>' % core_history(0, full=True), 'plenty-core CHANGES.md, trimmed', 'Public after trimming')
    sec = core_file('SECURITY.md')
    add_doc('/docs/core-security', 'Plenty Core', 'Security', md(sec), 'plenty-core SECURITY.md', 'Public as it is')
    add_doc('/docs/connect-guide', 'Plenty Connect', 'Running Plenty Connect', md(connect_guide_md()), 'Connect help and guide', 'Public as it is')
    add_doc('/docs/talk-help', 'The apps', 'Plenty Talk: help', md(talk_help_md()), 'plenty-fdroid tools/help.py', 'Public as it is')
    add_doc('/docs/app-docs', 'The apps', 'Each app\'s docs', app_docs_html(), 'Each app repo', 'Public as it is')

DOC_ICON = {'The Standard': 'book', 'Plenty Core': 'code', 'Plenty Connect': 'server', 'The apps': 'phone'}
def doc_shell(route, title, inner, src, state):
    groups = []
    for r, g, t, *_ in DOCS:
        if g not in groups: groups.append(g)
    def cur(r): return ' aria-current="page"' if r == route else ''
    nav = '<a href="#/docs"%s>Start here</a>' % cur('/docs') + ''.join('<h4>%s</h4>%s' % (g, ''.join('<a href="#%s"%s>%s</a>' % (r, cur(r), esc(t)) for r, gg, t, *_ in DOCS if gg == g)) for g in groups)
    idx = [d[0] for d in DOCS]
    pager = ''; group = ''
    if route in idx:
        i = idx.index(route); group = DOCS[i][1]
        prev = DOCS[i - 1] if i > 0 else None; nxt = DOCS[i + 1] if i + 1 < len(DOCS) else None
        pager = '<div class="pager">%s%s</div>' % ('<a href="#%s"><small>← Before</small>%s</a>' % (prev[0], esc(prev[2])) if prev else '',
                                                  '<a class="next" href="#%s"><small>Next →</small>%s</a>' % (nxt[0], esc(nxt[2])) if nxt else '')
    meta = '' if 'docmeta' in inner or route == '/docs' else '<div class="docmeta"><span class="chip ok">%s</span><span class="chip">%s</span></div>' % (esc(state), esc(src))
    if meta:
        inner = re.sub(r'(</h1>)', lambda m: m.group(1) + meta, inner, count=1)
    # "On this page": every h2 gets an id, and a link in the right-hand column
    toc = []
    def h2(m):
        hid = 'd-%s-%d' % (route.strip('/').replace('/', '-'), len(toc) + 1)
        toc.append('<a href="#%s">%s</a>' % (hid, re.sub(r'<[^>]+>', '', m.group(1)).replace('\u00a0', ' ')))
        return '<h2 id="%s">%s</h2>' % (hid, m.group(1))
    if route != '/docs':
        inner = re.sub(r'<h2>(.*?)</h2>', h2, inner)
    tochtml = '<nav class="toc" aria-label="On this page"><h4>On this page</h4>%s</nav>' % ''.join(toc[:40]) if len(toc) > 1 else ('<div></div>' if route != '/docs' else '')
    crumbs = '<nav class="crumbs" aria-label="Breadcrumb"><a href="#/help">Help</a><span aria-hidden="true">›</span><a href="#/docs">Docs</a>%s</nav>' % (
        '<span aria-hidden="true">›</span><span>%s</span><span aria-hidden="true">›</span><span>%s</span>' % (esc(group), esc(title)) if group else '<span aria-hidden="true">›</span><span>Start here</span>')
    bar = '<div class="docbar"><div class="wrap">%s%s</div></div>' % (crumbs, '' if route == '/docs' else '<a class="btn sm ghost" href="#/docs" style="margin-left:auto">%s Search the docs</a>' % ic('search'))
    return '%s<div class="wrap docs%s"><nav class="docnav" aria-label="Docs">%s</nav><article class="prose">%s%s</article>%s</div>' % (
        bar, ' hub' if route == '/docs' else '', nav, inner, pager, tochtml)

def docs_routes():
    docs_pages()
    out = []
    groups = []
    for r, g, *_ in DOCS:
        if g not in groups: groups.append(g)
    cards = ''
    for g in groups:
        cards += '<h2 class="docgroup">%s</h2><div class="doccards">%s</div>' % (esc(g), ''.join(
            '<a href="#%s"><span class="icotile">%s</span><b>%s</b><span>%s</span></a>' % (r, ic(DOC_ICON.get(g, 'book')), esc(t), esc(s)) for r, gg, t, b, s, st in DOCS if gg == g))
    hub = '''<h1>Plenty&nbsp;docs</h1><p class="lede">How Plenty works, in the open: the Standard every app follows, the look book, Plenty Core, Plenty Connect, and each app's own docs. Written in plain words, kept with the code.</p>
<label class="search" style="margin:28px 0 8px;max-width:none;height:56px">%s<span class="sr">Search the docs</span><input id="docsearch" type="search" placeholder="Search the docs, like backup or RCS" autocomplete="off"></label><div id="docresults" class="results" aria-live="polite"></div>
%s''' % (ic('search'), cards)
    out.append(section('/docs', 'Docs', subnav(HELP_TABS, '/docs', 'Help') + doc_shell('/docs', 'Docs', hub, '', '')))
    for r, g, t, b, s, st in DOCS:
        section(r, t, doc_shell(r, t, b, s, st))
    return ''.join(out)

# ================================================================== HELP, DOWNLOAD, PRIVACY, ABOUT, NEWS, PROTECT
def help_page():
    HELPNAV = subnav(HELP_TABS, '/help', 'Help')
    groups = ''; nav = ''
    for i, (g, items) in enumerate(H['COMMON']):
        if i == 0:
            items = list(items) + [('Do the apps work on GrapheneOS?', 'Yes, fully, with no Google account needed. We build and test the apps on GrapheneOS: our test phone is a Pixel running it. If you want the most private phone, it\'s the one we recommend. See GrapheneOS in Privacy Tools for what it is and what to check first.')]
        groups += '<div class="qa-group" id="help-g%d"><h2>%s</h2>%s</div>' % (i, nb(g), qa_list(items))
        nav += '<a href="#help-g%d">%s</a>' % (i, esc(g))
    groups = groups.replace('See GrapheneOS in Privacy Tools', 'See <a href="#/protect/grapheneos">GrapheneOS in Privacy Tools</a>')
    rcs = next(a for q, a in H['FAQ']['talk'] if 'RCS' in q)
    doccards = ''.join('<a href="#%s"><span class="icotile">%s</span><b>%s</b><span>%s</span></a>' % (r, ic(DOC_ICON.get(g, 'book')), esc(t), esc(g)) for r, g, t, *_ in DOCS)
    body = HELPNAV + '''<div class="hero"><div class="wrap one" style="padding-bottom:36px"><div><span class="kicker">Help and docs</span><h1>Questions and&nbsp;answers</h1>
<p class="lede">Wherever they can, the Plenty apps work the same way: the same settings, the same backups, the same sharing. Find the answer once here, or go deeper in the docs. Each app's page has its own questions too.</p>
<label class="search" style="margin-top:28px;height:56px">%s<span class="sr">Search the questions</span><input id="helpsearch" type="search" placeholder="Search the questions, like backup" autocomplete="off"></label></div></div></div>
<div class="wrap" style="padding-bottom:88px"><div class="grid g3">
<a class="card" href="#/docs"><div class="icotile info">%s</div><h3>Read the&nbsp;docs</h3><p class="quiet">The Standard, the look book, Plenty Core, and each app's own docs.</p></a>
<a class="card" href="#/download"><div class="icotile">%s</div><h3>Getting the&nbsp;apps</h3><p class="quiet">F-Droid, step by step.</p></a>
<a class="card" href="#/docs/connect-guide"><div class="icotile gold">%s</div><h3>Running Plenty&nbsp;Connect</h3><p class="quiet">Setting up the household server.</p></a></div>
<div class="helpgrid" style="margin-top:24px"><nav class="helpnav" aria-label="Help topics" style="margin-top:48px"><h4>Topics</h4>%s<a href="#help-docs">The docs</a><a href="#help-stuck">Still stuck?</a></nav>
<div>%s<p class="none" id="helpnone" hidden>No question matches that. Try fewer words, or email us and we'll help.</p>
<div class="qa-group" id="help-docs"><h2>The&nbsp;docs</h2><p class="quiet">How Plenty works, in the open, in plain words. <a href="#/docs">Open the docs hub</a> to search them all.</p><div class="doccards" style="margin-top:20px">%s</div></div>
<div class="qa-group" id="help-stuck"><h2>Still&nbsp;stuck?</h2><p class="quiet">Open an issue on the app's GitHub page: say what you did, what you expected and what happened, with the app and Android versions. Or email <a href="mailto:support@plentysoftware.org">support@plentysoftware.org</a>.</p></div></div></div></div>''' % (
        ic('search'), ic('book'), ic('download'), ic('server'), nav, groups, doccards)
    rcsbody = subnav(HELP_TABS, '/help/rcs', 'Help') + '''<div class="wrap section reading"><nav class="crumbs"><a href="#/help">Help</a><span aria-hidden="true">›</span><span>Plenty Talk</span></nav><span class="kicker">Plenty Talk</span><h1 style="font-size:clamp(2rem,4vw,3rem)">Why doesn't Plenty Talk use&nbsp;RCS?</h1>
<div class="prose">%s</div><div class="infocard" style="margin-top:28px"><span class="i" aria-hidden="true">i</span><p>If RCS opens up to apps like Talk, we'll add it straight away. Until then, Plenty chat is planned: Plenty users texting each other through their own Plenty Connect server, with read receipts, reactions and full-quality photos, falling back to ordinary texts for everyone else.</p></div>
<div class="btns" style="margin-top:28px"><a class="btn" href="#/apps/talk">About Plenty Talk</a><a class="btn ghost" href="#/help">All questions</a></div></div>''' % ''.join('<p>%s</p>' % inline(x) for x in rcs.split('\n\n'))
    return section('/help', 'Help', body) + section('/help/rcs', 'Why no RCS?', rcsbody)

# Google's developer verification (checked 27 Dec 2026 against Google's own pages: developer.android.com/developer-verification,
# its FAQ, the 19 Nov 2026 post "Expanding Android developer verification in 2027" and support.google.com/android/answer/17588095;
# F-Droid's open letter of 24 Feb 2026; keepandroidopen.org). Check again whenever Google changes its plans.
def google_section():
    steps = ''.join('<li><div>%s</div></li>' % x for x in [
        '<b>Turn on Developer options.</b> Open Settings, then About phone, and tap <b>Build number</b> seven times. (Some phone makers put it somewhere else.)',
        '<b>Allow apps from unverified developers.</b> In Settings, open System, then Developer options, and turn on <b>Allow apps from unverified developers</b>. Android asks a quick question to check nobody is talking you into it, then asks you to restart the phone and unlock it again.',
        '<b>Wait one day.</b> Android makes you wait 24 hours, once, so nobody can rush you.',
        '<b>Confirm, and choose how long.</b> Come back to the same setting and confirm with your fingerprint, face or PIN. Then choose 7 days or <b>indefinitely</b>. Choose indefinitely if you want F-Droid to keep installing our updates: while the setting is off, updates to apps from unverified developers fail.',
        '<b>Install as usual.</b> Android still warns that the app is from an unverified developer: tap <b>Install anyway</b>. You can turn Developer options off again afterwards, and the setting stays on.'])
    return '''<div class="section tight" id="google-verification"><div class="head"><span class="kicker">%s Google's change</span><h2>Google's developer verification, and what it means for&nbsp;you</h2>
<p class="lede">Google is changing Android so that, on most phones, an app can only be installed if its developer has registered with Google. It covers every way of getting apps, F-Droid and downloads from websites included.</p></div>
<div class="grid g2">
<div class="card"><h3>What's changing, and&nbsp;when</h3><p class="quiet">Developers must give Google their identity, with government ID and a fee, and register each app and the key it's signed with. Google's checks started on 30 September 2026 in Brazil, Indonesia, Singapore and Thailand, for installs from seven big app stores. From January 2027 Google says they will spread to every country and every way of installing apps, over several months. Google hasn't said when they reach Australia. Until they do, nothing changes for you.</p></div>
<div class="card"><h3>Who isn't&nbsp;affected</h3><p class="quiet">The checks run only on Google-certified phones: the ones that come with Google Play (Android 8 and newer). GrapheneOS, and other systems without Google's certification such as CalyxOS, LineageOS and /e/OS, aren't affected, and our apps install on them as they do today.</p></div></div>
<div class="infocard" style="margin-top:20px"><span class="i" aria-hidden="true">i</span><p><b>Plenty Software hasn't registered yet.</b> We will register at a later date, once the apps are mature. Until then, once Google's checks reach Australia, a Google-certified phone needs Google's one-time "advanced flow" to install apps from unverified developers, ours included.</p></div>
<h3 style="margin-top:32px">The advanced flow, step by&nbsp;step</h3><p class="quiet">As Google describes it in December 2026. The names can differ a little between phone makers, and Google may change them: <a href="https://support.google.com/android/answer/17588095" rel="noopener">Google's own steps</a>.</p>
<ol class="steps" style="margin-top:16px">%s</ol>
<p class="small quiet" style="margin-top:16px">If you're comfortable with a computer, installing with adb isn't affected by the checks or the wait.</p>
<div class="card" style="margin-top:24px"><h3>Our view</h3><p class="quiet">Scams are real, and Android already warns before it installs an app from outside its own store. But making every developer register with one company, for every app from every source, takes away people's freedom to choose what runs on the phone they own. It shuts out developers who can't, or won't, hand over their identity. F-Droid and more than 70 organisations, among them the Electronic Frontier Foundation and the Free Software Foundation Europe, have asked Google to change course.</p>
<div class="btns" style="margin-top:20px"><a class="btn main sm" href="https://keepandroidopen.org/" rel="noopener">Keep Android Open</a><a class="btn sm" href="https://www.change.org/p/stop-google-from-limiting-apk-file-usage/" rel="noopener">Sign the petition</a><a class="btn sm" href="https://f-droid.org/en/2026/02/24/open-letter-opposing-developer-verification.html" rel="noopener">F-Droid's open letter</a></div></div></div>''' % (ic('warn'), steps)

def download_page():
    body = subnav(HELP_TABS, '/download', 'Help') + '''<div class="hero"><div class="wrap one" style="padding-bottom:40px"><div><span class="kicker">%s Download</span><h1>Get the apps in three&nbsp;steps</h1>
<p class="lede">Every Plenty app comes through F-Droid, a free app store for open-source Android apps. Set it up once, add the apps you want, and updates turn up on their own after that.</p></div></div></div>
<div class="wrap" style="padding-bottom:40px">%s<div class="three">
<div><h3>Get F-Droid</h3><p>Run by volunteers since 2010, it only carries free, open-source apps: no account, no ads and no tracking. When your phone asks whether your browser can install apps, say yes.</p><a class="btn main sm" href="https://f-droid.org/F-Droid.apk">%s Download F-Droid</a></div>
<div><h3>Add the repo you&nbsp;want</h3><p>On your phone, tap Add to F-Droid. On a computer, scan the code with your phone. Or paste the address into F-Droid under Settings, Repositories, +.</p></div>
<div><h3>Install, and you're&nbsp;done</h3><p>Search for the app in F-Droid and tap Install. F-Droid checks for new versions and lets you know when there's an update.</p></div></div>
<div class="section tight">%s</div>
<div class="head" style="margin-top:24px"><h2>Repos with their own&nbsp;apps</h2></div><div class="grid g3">%s</div>
<div class="grid g2" style="margin-top:20px">
<div class="card"><h3>Price Tracker has&nbsp;moved</h3><p class="quiet">From 0.21.0 Price Tracker is in the Plenty Apps repo. Had it from its own repo? Add the Plenty Apps repo and it updates from there, keeping everything. Then remove the old repo.</p><a class="more" href="#/apps/price-tracker">See Price Tracker %s</a></div>
<div class="card"><h3>Rather install by&nbsp;hand?</h3><p class="quiet">Every release is on GitHub too, with one APK per phone processor (most phones want arm64). The files are exactly the same and signed with the same key, so you can switch any time.</p><a class="more" href="%s">Plenty Software on GitHub %s</a></div></div>
<div class="card" style="margin-top:20px"><h3>Works on&nbsp;GrapheneOS</h3><p class="quiet">Every Plenty app works fully on GrapheneOS, the private phone system for Google Pixels, with no Google account. We build and test them on it, and it's the phone system we recommend.</p><a class="more" href="#/protect/grapheneos">About GrapheneOS %s</a></div>
<div class="card" style="margin-top:20px"><h3>We don't make every&nbsp;app</h3><p class="quiet">Looking for privacy-friendly apps for the things we don't make? See the apps we recommend for passwords, email, browsing and more.</p><a class="more" href="#/protect">Apps we recommend %s</a></div>
%s</div>''' % (
        ic('download'), beta_note(), FDROID, install_block('apps', 'plenty-fdroid', 'Plenty Apps: %d apps and Plenty Connect' % len(APPS), 'install-download'),
        ''.join('<div class="card"><div style="display:flex;gap:16px;align-items:center">%s<div><h3 style="margin:0">%s</h3><p class="quiet small" style="margin:2px 0 0">%s</p></div></div><div style="display:flex;gap:18px;align-items:center;margin-top:20px;flex-wrap:wrap"><div class="qr" style="width:120px;padding:10px;border-radius:16px;justify-self:start"><img src="%s" alt="QR code for the %s repo"></div><a class="btn main sm" href="#/%s" data-fdroid="%s">%s Add to F-Droid</a></div><details class="tech"><summary>Repo link</summary><div class="fp">%s?fingerprint=%s</div></details></div>' % (
            ai(s, 'm'), n, d, QR[k], n, s, fdroid_link(k), FDROID, C['REPO'][k][0], C['REPO'][k][1])
            for s, n, d, k in [('restock', 'Restock', 'Groceries. Watches Coles, Woolworths and Aldi.', 'restock'), ('little-joey', 'Little Joey', 'Baby tracker, shared live between parents.', 'littlejoey'), ('refuel', 'Plenty Refuel', 'Fuel and chargers across Australia.', 'refuel')]),
        ic('arrow'), GH, ic('arrow'), ic('arrow'), ic('arrow'), google_section())
    return section('/download', 'Download', body)

def privacy_page():
    body = '''<div class="wrap section" style="max-width:860px"><span class="kicker">%s Privacy</span><h1 style="font-size:clamp(2.2rem,4.4vw,3.4rem)">This website doesn't track you, and neither do the&nbsp;apps.</h1>
<div class="prose">
<h2>This website</h2><p>No cookies, no analytics, no ads, no trackers and no outside scripts. Every picture, font and file comes from plentysoftware.org itself. The page doesn't contact any other website until you tap a link.</p>
<p>Your look and accessibility choices are kept in your own browser, on that device. They're never sent anywhere.</p>
<p>The site is hosted on Cloudflare. Like any web host, Cloudflare handles your IP address and browser details to deliver the page and protect it from attacks. We don't use these to identify you, and we don't add any tracking on top. Links to GitHub and F-Droid take you to those services, under their own privacy policies.</p>
<h2>Our F-Droid repos</h2><p>The Plenty Apps F-Droid repo is served by GitHub Pages, which sees your IP address when your app store checks for updates. The Restock, Little Joey and Plenty Refuel repos are served the same way. Like this website, they pass through Cloudflare on the way. We add no tracking to them.</p>
<h2>The apps</h2><p><b>What we collect: nothing.</b> The Plenty apps have no accounts, no ads, no analytics, no crash reporting and no tracking of any kind. They never send anything to Plenty Software, and we have no servers that could receive it.</p>
<p><b>Where your data is:</b> on your phone, in each app's private storage, which other apps can't read. Android's cloud backup is switched off for the apps, so your data doesn't end up in a cloud you didn't pick.</p>
<p><b>When it leaves your phone:</b> only when you send it, and only to where you choose: your own Plenty Connect server, your other phone, an account you added, or a person you share with.</p>
<h2>Plenty Connect</h2><p>Plenty Connect is a server you or your household run. What your phones sync goes to your server, and nowhere else. Nobody at Plenty Software can see it. The link between phone and server is encrypted, and so is the data on the server's disk. But until end-to-end encryption arrives, the people who run your server (its admins) can see and download your data. Each download is logged and shows in your own "Who saw what" (someone reading the server's files directly wouldn't show there). A household server is run by someone the family trusts. Locked notes, locked folders and locked backups are sealed on your phone, so the server can't open them. End-to-end encryption is planned as a step in setting up the server, on unless the admin turns it off.</p>
<h2>Email</h2><p>If you email support@plentysoftware.org, we use your message only to reply to you. We never share it or add you to a mailing list. When you use Send feedback in a Plenty app, the app's version, your phone's model and its Android version go in only if you tick the box, and the email shows exactly what's added before you send it.</p>
<h2>More</h2><ul><li><a href="%s/Restock/blob/main/PRIVACY.md">Restock's privacy policy</a></li><li><a href="%s/.github/blob/main/SECURITY.md">Reporting a security problem</a>; each app's own SECURITY.md says how it keeps its promises</li><li><a href="#/docs/standard">The Plenty Software Standard</a>, the promises every app keeps</li></ul>
<p class="quiet small">Questions: <a href="mailto:support@plentysoftware.org">support@plentysoftware.org</a>. Last updated 27 December 2026.</p></div></div>''' % (ic('shield'), GH, GH)
    return section('/privacy', 'Privacy', body)

def about_page():
    # Checked 26 Dec 2026 against plenty-core's Cargo.lock and README ("Thanks"), each crate's licence on crates.io,
    # the apps' own credits (plenty-fdroid tools/apps.py) and the Browser, Watch and casting plans. (name, licence, what it does)
    # Credit only where code is used (Declan, 28 Dec 2026): no credit for ideas, anywhere.
    started = [('Fossify Commons', 'GPL-3.0', 'The shared code under Plenty Mail and Plenty Maps, which are still Kotlin apps for now.'),
               ('Thunderbird for Android and K-9 Mail', 'Apache-2.0', 'The whole email engine in Plenty Mail.'),
               ('CoMaps and Organic Maps', 'Apache-2.0', 'The offline map engine, search and directions in Plenty Maps.'),
               ('OpenStreetMap contributors', 'ODbL', 'The map itself, drawn by volunteers all over the world.'),
               ('F-Droid', 'GPL-3.0-or-later', 'The free app store every Plenty app comes through, and the repo format ours are published in.')]
    core = [('Slint', 'GPL-3.0-only', 'Draws the screens of every app rebuilt in Rust, with femtovg for drawing and AccessKit for screen readers (both MIT or Apache-2.0).'),
            ('SQLite and rusqlite', 'Public domain and MIT', 'Where every app keeps its things on the phone, and where Plenty Connect keeps the household\'s.'),
            ('RustCrypto and curve25519-dalek', 'MIT, Apache-2.0 and BSD-3-Clause', 'Sealing and signing: AES-GCM, ChaCha20-Poly1305, HKDF, SHA-2, P-256, ML-KEM and X25519.'),
            ('rustls, ring and ureq', 'Apache-2.0, ISC and MIT', 'The encrypted connection whenever an app goes online.'),
            ('serde and serde_json', 'MIT or Apache-2.0', 'Reads and writes every request, backup and export.'),
            ('whisper.cpp and whisper-rs', 'MIT and Unlicense', 'Turns recordings and voicemail into words on the phone, with OpenAI\'s Whisper speech models fine-tuned by FUTO.'),
            ('ocrs and rten', 'MIT or Apache-2.0', 'Reads the words in a photo, on the phone.'),
            ('rxing and qrcode', 'Apache-2.0, and MIT or Apache-2.0', 'Reads and draws barcodes and QR codes.'),
            ('ZXing and zxing-android-embedded', 'Apache-2.0', 'The camera scanner the apps use to read a QR code, such as the one that joins Plenty Connect.'),
            ('Symphonia and LAME', 'MPL-2.0 and LGPL-3.0', 'Reads every kind of music and sound file, and writes MP3.'),
            ('image, lopdf and pdf-writer', 'MIT, and MIT or Apache-2.0', 'Reads photos, and reads and writes PDFs.'),
            ('resvg and tiny-skia', 'Apache-2.0 or MIT, and BSD-3-Clause', 'Draws designed codes and pictures.'),
            ('pulldown-cmark, scraper, ammonia and readability', 'MIT, ISC, and MIT or Apache-2.0', 'Formatted notes, and clean reader views of web pages.'),
            ('zip and flate2', 'MIT, and MIT or Apache-2.0', 'Packs backups and exports.'),
            ('jni, ndk and android-activity', 'MIT or Apache-2.0', 'The bridge between Rust and Android.'),
            ('MapLibre Native', 'BSD-2-Clause', 'Draws the map in Find and Refuel.'),
            ('hyper', 'MIT', 'Serves Plenty Connect, the household server. Watchtower (Apache-2.0) is its optional updater.'),
            ('Inter and Space Grotesk', 'OFL-1.1', 'The fonts on this website, served from plentysoftware.org itself.'),
            ('Open-Meteo, the Bureau of Meteorology, Open Food Facts, Pl@ntNet, Wikipedia, GBIF, MusicBrainz and OpenFreeMap', 'Open data', 'The information the apps ask for, only when you use them.')]
    planned = [('GeckoView, Android Components and application-services', 'MPL-2.0 · planned', 'Mozilla\'s Firefox engine, for Plenty Browser.'),
               ('Jellyfin\'s Kotlin SDK and Media3', 'LGPL-3.0 and Apache-2.0 · planned', 'Sign-in, the server and playing video, for Plenty Watch.'),
               ('FCast sender library (fcast-sender-sdk), by FUTO', 'MIT · planned', 'Open-source casting with nothing from Google, for Watch, Music and any app that casts.')]
    def crcards(items):
        return ''.join('<div class="card flat"><span class="chip">%s</span><h3 style="margin-top:12px">%s</h3><p class="quiet small">%s</p></div>' % (esc(l), nb(n), esc(d)) for n, l, d in items)
    cr = ('<h3 class="crhead">Inside Plenty Mail and Plenty Maps, and how the apps reach you</h3><div class="grid g3">%s</div>'
          '<h3 class="crhead">Inside Plenty Core and the Rust apps</h3><div class="grid g3">%s</div>'
          '<h3 class="crhead">Planned, for apps that are coming later</h3><div class="grid g3">%s</div>') % (crcards(started), crcards(core), crcards(planned))
    body = '''<div class="hero"><div class="wrap"><div><span class="kicker">About</span><h1>Built in the open, on the work of a lot of generous&nbsp;people.</h1>
<p class="lede">Plenty Software makes free, open-source apps for everyday life, and a small server so a household can share them. We want Plenty to be a real alternative to Google and Microsoft for the apps you use every day: the best ideas from the best apps, in one family that actually connects together.</p>
<p class="quiet">Made in Australia by Declan Plenty, with every commit on GitHub. Contact: <a href="mailto:support@plentysoftware.org">support@plentysoftware.org</a>.</p></div>
<div class="center"><img src="%s" alt="The Plenty Software logo: a tree drawn like a network, inside a shield" width="260" height="260" style="margin:0 auto;border-radius:64px;box-shadow:var(--shadow)"></div></div></div>
<div class="wrap section tight"><div class="grid g4">
<div class="card flat"><div class="num">%d</div><div class="quiet">everyday apps</div></div><div class="card flat"><div class="num">4</div><div class="quiet">F-Droid repos</div></div><div class="card flat"><div class="num">30+</div><div class="quiet">projects we build on</div></div><div class="card flat"><div class="num">1</div><div class="quiet">Standard for all of it</div></div></div></div>
<div class="band"><div class="wrap section"><div class="split"><div><span class="kicker">About the logo</span><h2>A tree inside a&nbsp;shield</h2>
<p><b>A tree drawn like a network.</b> One trunk, with branches that end in round points. Every app grows from the same shared code, and a household's phones join back to one server of its own.</p>
<p><b>Rooted at home.</b> The trunk runs down into the shield and stops there. The apps keep your things on your phone and do their work there.</p>
<p><b>The shield comes first.</b> It's the outline of the whole mark: privacy and security set the boundary, and the features fit within it.</p>
<p><b>Navy, green and a touch of gold.</b> Gold is kept for the extra piece each part of the family adds, like Plenty Connect's server or the keyhole in Privacy Tools.</p></div>
<div class="grid g2">%s</div></div></div></div>
<div class="wrap section"><span class="kicker">Thank you</span><h2>The projects we build&nbsp;on</h2><p class="lede">These are the projects whose code runs inside the apps, and the open data they show. Each app's About page names every project it uses, with its licence, and <a href="%s/plenty-core/blob/main/Cargo.lock">Plenty Core's full list</a> is on GitHub.</p>%s
<p style="margin-top:24px">Every Plenty app is free software under the GPL-3.0-or-later, so anything we add is free for others to use in turn.</p></div>''' % (
        SOFTWARE_SVG, len(APPS),
        ''.join('<div class="card flat center">%s<p class="small quiet" style="margin:12px 0 0">%s</p></div>' % (ai(s, 'l').replace('class="ai l', 'style="margin:0 auto" class="ai l'), t) for s, t in [('software', 'Plenty Software: the shield on its own'), ('plenty-apps', 'Plenty Apps: the shield in a wall of apps'), ('connect', 'Plenty Connect: kept in sync, with a server at home')]) +
        '<div class="card flat center"><img src="%s" alt="" width="96" height="96" style="margin:0 auto;border-radius:26px"><p class="small quiet" style="margin:12px 0 0">Privacy Tools: the shield, locked</p></div>' % PROTECT_LOGO, GH, cr)
    return section('/about', 'About', body)

SITE = ARGS.site.rstrip('/')
LIVE = 'https://plentysoftware.org'  # addresses written in the words (content.py) are the live site's
FEED_RSS = LIVE + '/news/feed.xml'   # the feeds, and the address people copy, always name the live site
FEED_ATOM = LIVE + '/news/atom.xml'
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
def nice_date(iso):
    y, m, d = iso.split('-'); return '%d %s %s' % (int(d), MONTHS[int(m) - 1], y)
def served(pkg, want):
    """True when the F-Droid index this build read has that app at that version or newer."""
    def key(v): return [int(x) for x in re.findall(r'\d+', v or '')]
    return bool(VER.get(pkg)) and key(VER[pkg]) >= key(want)
def news_words(words):
    """A news item's words: plain text, or a list of text and (app id, version, words once F-Droid has it, words until then)."""
    if isinstance(words, str): return words
    return ''.join(w if isinstance(w, str) else (w[2] if served(w[0], w[1]) else w[3]) for w in words)
def news_items():
    items = [(d, nid, t, news_words(w), sl, more) for d, nid, t, w, sl, more in C['NEWS']]
    return sorted(items, key=lambda n: n[0], reverse=True)  # the list's own order is kept within a day

def write_feeds(folder):
    """/news/feed.xml (RSS 2.0) and /news/atom.xml (Atom), written from content.py's NEWS (milestones only): adding a NEWS
    line updates the page and both feeds in one build."""
    import datetime, email.utils
    from xml.sax.saxutils import escape as x
    def when(iso): return datetime.datetime.strptime(iso, '%Y-%m-%d').replace(hour=9, tzinfo=datetime.timezone(datetime.timedelta(hours=10)))
    items = news_items(); newest = when(items[0][0])
    rss = ['<?xml version="1.0" encoding="UTF-8"?>', '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">', '<channel>',
           '<title>Plenty Software news</title>', '<link>%s/news/</link>' % LIVE,
           '<description>Milestones from Plenty Software: major releases, new apps and things worth knowing. Not every update.</description>',
           '<language>en-AU</language>', '<lastBuildDate>%s</lastBuildDate>' % email.utils.format_datetime(newest),
           '<atom:link href="%s" rel="self" type="application/rss+xml"/>' % FEED_RSS,
           '<image><url>%s/brand/plenty-software-192.png</url><title>Plenty Software news</title><link>%s/news/</link></image>' % (LIVE, LIVE)]
    atom = ['<?xml version="1.0" encoding="UTF-8"?>', '<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="en-AU">', '<title>Plenty Software news</title>',
            '<subtitle>Milestones from Plenty Software: major releases, new apps and things worth knowing. Not every update.</subtitle>',
            '<link href="%s/news/"/>' % LIVE, '<link href="%s" rel="self" type="application/atom+xml"/>' % FEED_ATOM, '<id>%s/news/</id>' % LIVE,
            '<updated>%s</updated>' % newest.isoformat(), '<author><name>Plenty Software</name></author>', '<icon>%s/brand/plenty-software-192.png</icon>' % LIVE]
    for d, nid, t, words, _, more in items:
        url = '%s/news/#%s' % (LIVE, nid)
        rss += ['<item>', '<title>%s</title>' % x(t), '<link>%s</link>' % url, '<guid isPermaLink="true">%s</guid>' % url,
                '<pubDate>%s</pubDate>' % email.utils.format_datetime(when(d)), '<description>%s</description>' % x(words), '</item>']
        atom += ['<entry>', '<title>%s</title>' % x(t), '<link href="%s"/>' % url, '<link rel="related" href="%s"/>' % x(more), '<id>%s</id>' % url,
                 '<updated>%s</updated>' % when(d).isoformat(), '<summary>%s</summary>' % x(words), '</entry>']
    rss += ['</channel>', '</rss>']; atom += ['</feed>']
    os.makedirs(folder, exist_ok=True)
    open(os.path.join(folder, 'feed.xml'), 'w').write('\n'.join(rss) + '\n')
    open(os.path.join(folder, 'atom.xml'), 'w').write('\n'.join(atom) + '\n')

def news_page():
    def icon(sl): return ai('software' if sl == 'core' else sl, 's')
    items = ''.join('<div class="card" id="%s"><div class="when">%s</div><div style="display:flex;gap:14px;align-items:center;margin-bottom:10px">%s<h3 style="margin:0">%s</h3></div><p class="quiet">%s</p><a class="more" href="%s" style="margin:12px 0 0">%s %s</a></div>' % (
        nid, nice_date(d), icon(sl), nb(t), esc(x), more.replace(LIVE, '#').rstrip('/') if more.startswith(LIVE) else more, 'Read more' if more.startswith(LIVE) else 'Release notes on GitHub', ic('arrow')) for d, nid, t, x, sl, more in news_items())
    rels = ''
    for r, nice in (('plenty-talk', 'Plenty Talk'), ('plenty-connect', 'Plenty Connect')):
        rels += '<a class="card flat" href="%s/%s/releases"><h3>%s releases</h3><p class="quiet small">Every release note, in plain words, on GitHub.</p></a>' % (GH, r, nice)
    body = '''<div class="wrap section"><span class="kicker">%s News</span><h1 style="font-size:clamp(2.2rem,4.4vw,3.4rem)">What's&nbsp;new</h1><p class="lede">The big milestones: major releases, new apps and things worth knowing. Not every little update, though: each app's full notes are on its GitHub releases page, and in the app under What's new.</p>
<div class="split newsgrid" style="align-items:start;margin-top:40px"><div class="timeline">%s</div><div class="grid" style="position:sticky;top:96px">
<div class="card feedbox" id="feed"><div class="icotile gold">%s</div><h2>Add to your news&nbsp;app</h2><p class="quiet">Follow these milestones in any feed reader. Copy the address and add it as a new feed.</p>
<label class="small quiet" for="feedurl">RSS feed</label><div class="copyrow"><input id="feedurl" class="fp" type="text" readonly value="%s"><button class="btn sm main" type="button" data-copy="feedurl">%s Copy</button></div>
<label class="small quiet" for="atomurl">Atom feed</label><div class="copyrow"><input id="atomurl" class="fp" type="text" readonly value="%s"><button class="btn sm" type="button" data-copy="atomurl">%s Copy</button></div>
<p class="small quiet" role="status" aria-live="polite" id="copied" style="min-height:1.4em;margin:10px 0 0"></p>
<a class="meet" href="#/apps/news" style="margin-top:6px">%s<span><b>Plenty&nbsp;News</b><small>Our own feed reader. Download it and this feed is already there, ready to read. You can remove it like any other&nbsp;feed.</small></span>%s</a></div>
%s<a class="card flat" href="#/docs/core-changes"><h3>Plenty Core releases</h3><p class="quiet small">The first paragraph of every Core release.</p></a></div></div></div>''' % (
        ic('rss'), items, ic('rss'), FEED_RSS, ic('copy'), FEED_ATOM, ic('copy'), ai('news', 's', 'The Plenty News logo'), ic('arrow'), rels)
    return section('/news', 'News', body)

PROTECT = json.load(open(p('protect.json')))  # Privacy Tools: the fact-checked words, with the date they were checked
def protect_tabs(current):
    tabs = [('/protect', 'Start here')]
    for t in PROTECT['tabs']:
        tabs.append(('/protect/' + t['slug'], t['title']))
        if t['slug'] == 'apps':
            tabs.append(('/protect/grapheneos', 'GrapheneOS'))
    return subnav(tabs, current, 'Privacy Tools')
def protect_item(it):
    tel = ''
    if it.get('phone'):
        par = re.search(r'\(([0-9 ]{6,})\)', it['phone'])  # "1300 CYBER1 (1300 292 371)": dial the digits in the brackets
        digits = re.sub(r'[^0-9+]', '', par.group(1) if par else re.sub(r'[A-Za-z]', lambda m: str('22233344455566677778889999'[ord(m.group(0).upper()) - 65]), it['phone']))
        tel = '<p class="tel">%s <a href="tel:%s">%s</a>%s</p>' % (ic('phone'), digits, esc(it['phone']), ' <span class="quiet small">· %s</span>' % esc(it['hours']) if it.get('hours') else '')
    elif it.get('hours'):
        tel = '<p class="quiet small">%s</p>' % esc(it['hours'])
    steps = '<ol class="steps">%s</ol>' % ''.join('<li><div>%s</div></li>' % esc(x) for x in it['steps']) if it.get('steps') else ''
    links = '<p class="plinks">%s</p>' % ''.join('<a href="%s" rel="noopener">%s %s</a>' % (esc(l['url']), esc(l['label']), ic('arrow')) for l in it.get('links', [])) if it.get('links') else ''
    return '<div class="card flat pitem"><h3>%s</h3>%s%s%s%s</div>' % (esc(it['title']), '<p class="quiet">%s</p>' % esc(it['text']) if it.get('text') else '', tel, steps, links)
def protect_page():
    if not PROTECT:
        return section('/protect', 'Privacy Tools', '<div class="wrap section"><h1>Privacy Tools</h1><p>Being checked.</p></div>')
    P = PROTECT; chk = P['checked']
    helptab = next(t for t in P['tabs'] if t['slug'] == 'help')
    quick = [it for sec in helptab['sections'] for it in sec['items'] if it.get('phone')][:3]
    urgent = ''.join('<li><b>%s</b> %s</li>' % (esc(it['title']), re.search(r'<a href="tel.*?</a>', protect_item(it)).group(0)) for it in quick)
    cards = ''.join('<a class="card" href="#/protect/%s"><h3>%s</h3><p class="quiet">%s</p><span class="more">Open %s</span></a>' % (t['slug'], nb(t['title']), esc(t['intro']), ic('arrow')) for t in P['tabs'])
    out = section('/protect', 'Privacy Tools', '''%s<div class="hero"><div class="wrap"><div><span class="kicker">Privacy Tools · For people in Australia</span><h1>Stay safe online, in plain&nbsp;English.</h1>
<p class="lede">Most of us were never taught how. Where to start protecting yourself, who to call, where to report, and the first steps after a data breach, scam or hack, using Australia's own official services. Nothing to sign up for.</p>
<div class="card urgent" style="margin-top:24px"><h3>Something wrong right&nbsp;now?</h3><ul>%s</ul><a class="more" href="#/protect/help" style="margin:10px 0 0">Everyone to contact, by what happened %s</a></div></div>
<div class="center"><img src="%s" alt="The Privacy Tools logo: the shield, locked" width="220" height="220" style="margin:0 auto;border-radius:56px;box-shadow:var(--shadow)"></div></div></div>
<div class="wrap section tight"><div class="grid g3">%s</div><p class="small quiet" style="margin-top:24px">Written for Australia: the services, numbers and laws here are Australian. Checked on %s against each organisation's own website. This is general information, not legal or financial advice.</p></div>''' % (
        protect_tabs('/protect'), urgent, ic('arrow'), PROTECT_LOGO, cards, esc(chk)))
    for t in P['tabs']:
        secs = ''.join('<div class="psec"><h2>%s</h2><div class="pgrid">%s</div></div>' % (nb(sec['heading']), ''.join(protect_item(it) for it in sec['items'])) for sec in t['sections'])
        if t['slug'] == 'apps':
            secs = GRAPHENE_CARD + secs
        out += section('/protect/' + t['slug'], t['title'], '''%s<div class="hero"><div class="wrap one ptitle"><div><nav class="crumbs" aria-label="Breadcrumb"><a href="#/protect">Privacy Tools</a><span aria-hidden="true">›</span><span>%s</span></nav>
<span class="kicker">For people in Australia</span><h1>%s</h1><p class="lede">%s</p>
<div class="chips" style="margin-top:18px"><span class="chip ok"><span class="dot"></span>Checked on %s</span><span class="chip">Australia</span></div></div></div></div>
<div class="wrap section tight" style="padding-top:8px">%s
<p class="small quiet" style="margin-top:28px">Checked on %s against each organisation's own website. Numbers and opening hours can change: the organisation's own page is always right. General information, not legal or financial advice.</p></div>''' % (
            protect_tabs('/protect/' + t['slug']), esc(t['title']), nb(t['title']), esc(t['intro']), esc(chk), secs, esc(chk)))
    return out + graphene_page()

GRAPHENE = 'https://grapheneos.org/'
GRAPHENE_CARD = ('<div class="psec"><h2>Phone&nbsp;system</h2><div class="pgrid"><div class="card flat pitem"><h3>GrapheneOS</h3><p class="quiet">Our pick for the most private phone. '
                 'It replaces the system on a Google Pixel, with no Google apps unless you add them. Every Plenty app works fully on it.</p>'
                 '<p class="plinks"><a href="#/protect/grapheneos">About GrapheneOS, and what to check first %s</a></p></div></div></div>') % ic('arrow')

def graphene_page():
    """GrapheneOS, the phone system we recommend (2 January 2027). Facts from Declan's GrapheneOS page and grapheneos.org; the
    pictures are our own drawings of its settings, with made-up people. GrapheneOS is named in words only, with no logo."""
    feats = [
        ('install', 'Installing an app', 'Every app asks for the internet as it installs. Leave the box empty and the app can\'t use the internet, so it can\'t send your details anywhere.'),
        ('scopes', 'Sharing contacts', 'An app wants your contacts? Show it one person, a group, or nobody. It just sees a short list, and doesn\'t know the difference. Storage Scopes does the same for your files.'),
        ('usb', 'Guarding the charging port', 'While the phone is locked, anything new plugged into it only gets to charge it. That makes it much harder to break in with a cable.'),
        ('duress', 'The PIN that wipes it', 'Set a second PIN. Type it instead of your real one and everything on the phone is gone for good. It can\'t be undone, and wiping a phone during a police or border search could get you charged, so know the law where you are.')]
    shots = ''.join('<figure>%s<figcaption><b>%s</b><span>%s</span></figcaption></figure>' % (drawn('grapheneos/' + f), esc(t), esc(d)) for f, t, d in feats)
    body = protect_tabs('/protect/grapheneos') + '''<div class="hero"><div class="wrap one ptitle"><div><nav class="crumbs" aria-label="Breadcrumb"><a href="#/protect">Privacy Tools</a><span aria-hidden="true">›</span><span>GrapheneOS</span></nav>
<span class="kicker">Phone system</span><h1>GrapheneOS: the most private phone we&nbsp;know</h1>
<p class="lede">Not iPhone, not the usual Android: a third choice. GrapheneOS is a free, open-source phone system made by a non-profit. It looks and works like a normal phone, and you decide what apps, companies and thieves can get at.</p>
<div class="chips" style="margin-top:18px"><span class="chip ok"><span class="dot"></span>Every Plenty app works on it</span><span class="chip">Google Pixel phones</span><span class="chip">No Google account needed</span></div></div></div></div>
<div class="wrap section tight" style="padding-top:8px">
<div class="infocard"><span class="i" aria-hidden="true">i</span><p><b>Plenty's apps work fully on GrapheneOS, with no Google account.</b> We build and test them on it: our test phone is a Pixel running GrapheneOS. Get F-Droid, add our repo, and everything works as it does anywhere else. <a href="#/download">Getting the apps</a></p></div>
<div class="head" style="margin-top:56px"><h2>A phone is two things: the body and the&nbsp;brain</h2><p class="lede">The body is what you hold. The brain is the system that runs it, and it decides what every app is allowed to know about you.</p></div>
<div class="grid g3">
<div class="card flat"><h3>iPhone</h3><p class="quiet">Apple makes the brain (iOS) and the body. One company makes both, and you can't swap either.</p></div>
<div class="card flat"><h3>Android</h3><p class="quiet">Google's Android, plus whatever the phone maker adds, on phones from Samsung, Oppo, Motorola, Google and more. Google's services are built in, often with apps you can't delete.</p></div>
<div class="card flat"><h3>GrapheneOS</h3><p class="quiet">Android's public code, toughened up by a non-profit, with no Google apps built in. You buy a normal Google Pixel and replace its brain.</p></div></div>
<div class="head" style="margin-top:56px"><h2>What's missing, on&nbsp;purpose</h2><p class="lede">It starts black, white and quiet, with a small set of plain apps, no adverts and nothing from your phone company. It collects no data about how you use the phone. Google's services are an optional download, and if you add them they run as ordinary apps with no special access.</p></div>
<div class="head" style="margin-top:56px"><h2>Apps are nosy. Here you choose what they&nbsp;get</h2><p class="lede">Drawings of a few of its settings, with made-up people. The real screens may differ a little.</p></div>
<div class="shots gshots">%s</div>
<div class="grid g2" style="margin-top:48px">
<div class="card flat"><h3>Carries on as&nbsp;normal</h3><ul class="plainlist"><li>Calls, texts, photos, music, alarms and web browsing</li><li>Most Android apps, the same ones other Android phones use</li><li>The Google Play Store, if you choose to add it</li><li>Every Plenty app, with no Google account</li></ul></div>
<div class="card flat"><h3>Check before you&nbsp;switch</h3><ul class="plainlist"><li><b>Your bank's app.</b> Many work, some refuse.</li><li><b>Paying with your phone.</b> Google blocks Google Wallet's tap to pay on it. Some other payment apps work, but keep a card on you.</li><li><b>Coming from an iPhone.</b> iMessage and AirDrop belong to Apple and don't come with you.</li></ul></div></div>
<div class="head" style="margin-top:56px"><h2>You need a Google&nbsp;Pixel</h2><p class="lede">It sounds odd to buy a Google phone to get away from Google, but Pixels let you replace the system and still lock the phone up tight, and few others do. Newer is better, because each phone gets updates for a set number of years. Check the current list on GrapheneOS's own site before you buy.</p></div>
<div class="infocard warn"><span class="i" aria-hidden="true">!</span><p><b>Installing it wipes the phone.</b> It replaces the phone's system, and everything on the phone is erased. Save your photos and other things first, and check your bank's app and anything else you rely on. Then follow <a href="https://grapheneos.org/install/" rel="noopener">GrapheneOS's own install guide</a>: it takes you through each step.</p></div>
<div class="btns" style="margin-top:28px"><a class="btn main" href="https://grapheneos.org/install/" rel="noopener">Install guide on grapheneos.org</a><a class="btn" href="https://grapheneos.org/faq#device-support" rel="noopener">Which phones it supports</a><a class="btn ghost" href="#/download">Get the Plenty apps</a></div>
<p class="small quiet" style="margin-top:28px">GrapheneOS is made by its own non-profit project, not by Plenty Software, and the name is theirs. We recommend it because we use it. Nobody pays us to.</p></div>''' % shots
    return section('/protect/grapheneos', 'GrapheneOS', body)

MAIN_SECTIONS = [('/apps', 'Plenty Apps', 'Every app, in one place'), ('/connect', 'Plenty Connect', 'The household server'), ('/core', 'Plenty Core', 'How the apps are built'),
                 ('/help', 'Help', 'Questions and answers'), ('/news', 'News', 'The big milestones'), ('/download', 'Download', 'Getting the apps on F-Droid'),
                 ('/protect', 'Privacy Tools', 'Staying safe online, in Australia')]
def notfound():
    """The page Cloudflare shows for any address that isn't here (wrangler.jsonc: not_found_handling 404-page). It works
    with no script: a button home and the main sections. site.js adds "Were you looking for…?" from #nfall: every page,
    with its title, its address's words and content.py ALIASES (old names and other words), matched on the words in the
    address that was asked for, in the browser, with nothing sent anywhere."""
    pages = [r for r in PAGES if r not in ('/', '/404')]
    def words(r):
        title = PAGES[r][0]
        return ' '.join([title, r.replace('/', ' ').replace('-', ' ')] + ALSO.get(r, [])).lower()
    allp = ''.join('<li><a href="#%s" data-k="%s">%s</a></li>' % (r, esc(words(r)), esc(PAGES[r][0] or 'Home')) for r in pages)
    main = ''.join('<a href="#%s"><b>%s</b><span>%s</span></a>' % x for x in MAIN_SECTIONS)
    body = ('<div class="wrap section nf"><div class="head center"><span class="kicker">Page not found</span><h1>Sorry, we couldn\'t find what you\'re looking&nbsp;for.</h1>'
            '<p class="lede">The page may have moved, or there may be a small typo in the address. One of these should help.</p>'
            '<div class="btns" style="justify-content:center;margin-top:28px"><a class="btn main lg" href="#/">Go to the home page</a><a class="btn lg" href="#/apps">Browse the apps</a></div></div>'
            '<div class="nf-sugg" id="nfsugg" hidden><h2>Were you looking&nbsp;for…?</h2><ul class="nf-list" id="nflist" aria-live="polite"></ul></div>'
            '<h2 class="nf-h">The main parts of the&nbsp;site</h2><nav class="nf-main" aria-label="The main parts of the site">%s</nav>'
            '<ul id="nfall" hidden>%s</ul></div>') % (main, allp)
    return section('/404', 'Not found', body)

def credits_page():
    """/apps/credits/: every project each app is built on and with, and its licence (from plenty-fdroid's apps.py)."""
    def libs(items):
        out = []
        for x in items:
            after = ' <span class="quiet small">%s</span>' % inline(x[3]) if len(x) > 3 else ''
            out.append('<a class="chip" href="%s" rel="noopener">%s · %s</a>%s' % (esc(x[1]), esc(x[0]), esc(x[2]), after))
        return '<div class="chips">%s</div>' % ''.join(out)
    per = ''
    for a in APPS + [CONNECT]:
        if a.get('source'): continue
        ps = ['<a href="%s" rel="noopener">%s</a>' % (esc(u), esc(n)) for n, u in a.get('credits', [])]
        built_on = '<p class="quiet">%s%s.</p>' % ('With thanks to ' if a.get('lang') == 'rust' else 'Built on ', ', '.join(ps)) if ps else ''
        names = a['name'] + (' (and Plenty Phone, Messages and Contacts)' if a['slug'] == 'talk' else '')
        href = '#/connect' if a['slug'] == 'connect' else '#/apps/' + a['slug']
        per += '<div class="card flat"><h3><a href="%s">%s</a></h3>%s%s</div>' % (href, esc(names), built_on,
            libs(a['built_with']) if a.get('built_with') else '<p class="quiet small">Only the libraries every Plenty app uses.</p>')
    body = '''<div class="hero"><div class="wrap one" style="padding-bottom:36px"><div><nav class="crumbs" aria-label="Breadcrumb"><a href="#/about">About</a><span aria-hidden="true">›</span><span>Credits</span></nav>
<span class="kicker">Plenty Apps</span><h1>Credits</h1>
<p class="lede">Plenty Apps stand on the shoulders of a lot of generous people. Here is every project the apps are built on and with, and its&nbsp;licence.</p></div></div></div>
<div class="wrap section tight"><div class="head"><h2>In every app rebuilt in&nbsp;Rust</h2><p class="lede">Plenty Connect and every app rebuilt in Rust are written on <a href="#/core">Plenty Core</a>, our own shared code, with screens drawn by Slint. <a href="#/about">About</a> lists what's inside Core.</p></div>%s</div>
<div class="wrap section tight"><div class="head"><h2>In the apps not yet&nbsp;rebuilt</h2><p class="lede">Plenty Mail and Plenty Maps are still Kotlin apps. Their shared code started as a fork of Fossify Commons. Thank you to the Fossify team and everyone who worked on Simple Mobile Tools before them.</p></div>%s</div>
<div class="wrap section tight"><div class="head"><h2>App by&nbsp;app</h2></div><div class="grid g3">%s</div>
<p class="small quiet" style="margin-top:24px">Each app's full list of libraries and versions is in its source code on GitHub (Cargo.lock for the Rust apps, gradle/libs.versions.toml for the others). Spotted something missing? <a href="%s/plenty-fdroid/issues">Tell us</a>.</p></div>''' % (
        libs([('Plenty Core', GH + '/plenty-core', 'GPL-3.0'), ('Slint', 'https://slint.dev/', 'GPL-3.0')]), libs(SHARED_BUILT_WITH), per, GH)
    return section('/apps/credits', 'Credits', body)

# ================================================================== link previews
OG_W, OG_H = 1200, 630
def page_meta():
    """Every page's title, description and preview picture, for the link-preview tags (Open Graph and Twitter cards).
    The pictures are in public/og, made by tools/og.py; an app's card is public/og/apps/<slug>.jpg."""
    home = 'Free, open-source apps that stay yours. No accounts, no ads, no tracking. Your things on your phone, or your own Plenty Connect server at home.'
    M = {'/': ('Plenty Software: everyday apps that stay yours', home, 'plenty-software'),
         '/apps': ('Plenty Apps: %d everyday apps, one look' % (len(APPS) + len(DEV)), 'Free, open-source Android apps for calls, texts, calendar, notes, photos, music and more. No accounts, no ads, no tracking. All in beta, with more in development.', 'apps'),
         '/connect': ('Plenty Connect: your household\'s own server', 'A small server you run at home that keeps your household\'s Plenty apps in step, encrypted, with nothing in anyone else\'s cloud.', 'connect'),
         '/core': ('Plenty Core: the engine under every Plenty app', 'One shared library, written once in Rust: sync, sealing, backups, storage and the Plenty look, in every app and in Plenty Connect.', 'core'),
         '/development': ('How Plenty Software is developed', 'Made in the open and checked before it ships: the principles, the seven looks every screen is checked in, signing, and the roadmap.', 'core'),
         '/news': ('News from Plenty Software', 'The big milestones: major releases, new apps and things worth knowing. With an RSS feed for your news app.', 'news'),
         '/help': ('Help and docs · Plenty Software', 'Questions and answers for every Plenty app, and the docs: the Standard, the look book, Plenty Core and Plenty Connect.', 'plenty-software'),
         '/help/rcs': ('Why doesn\'t Plenty Talk use RCS? · Plenty Software', 'RCS needs a carrier\'s or Google\'s server to let an app in. Why Plenty Talk uses ordinary texts and picture messages, and what\'s planned.', 'apps/talk'),
         '/docs': ('Docs · Plenty Software', 'How Plenty works, in the open: the Standard every app follows, the look book, Plenty Core, Plenty Connect and each app\'s docs.', 'plenty-software'),
         '/download': ('Get the Plenty apps on F-Droid', 'Three steps: get F-Droid, add the Plenty Apps repo, install what you want. Updates turn up by themselves.', 'apps'),
         '/privacy': ('Privacy · Plenty Software', 'This website doesn\'t track you, and neither do the apps. No cookies, no analytics, no ads.', 'plenty-software'),
         '/about': ('About Plenty Software', 'Free, open-source apps for everyday life, made in Australia, and the open-source projects they are built on.', 'plenty-software'),
         '/apps/credits': ('Credits · Plenty Apps', 'Every open-source project the Plenty apps are built on and with, and its licence.', 'apps'),
         '/404': ('Not found · Plenty Software', 'Sorry, we couldn\'t find what you\'re looking for. The page may have moved, or there may be a typo in the address.', 'plenty-software'),
         '/office': ('Plenty Office: documents, spreadsheets, slides and PDFs', 'Write, Sheets, Slides and PDF, with one home that opens them, saved to your own Plenty Connect. Built on the Craft apps. Planned: work starts around mid-2027, Linux first.', 'plenty-software'),
         '/create': ('Plenty Create: creative apps, starting with Photo Editor', 'Plenty Photo Editor first, with more creative apps to come, saved to your own Plenty Connect. Built on the Craft apps. Planned: work starts around mid-2027, Linux first.', 'plenty-software'),
         '/protect': ('Privacy Tools: stay safe online, in plain English', 'Privacy and security help for people in Australia: where to start, who to call, and the first steps after a scam, hack or data breach.', 'plenty-software')}
    for a in APPS:
        M['/apps/' + a['slug']] = ('%s: %s' % (a['name'], a['tagline'].rstrip('.')), first_sentence(a['intro'])[:200], 'apps/' + a['slug'])
    for sl, b in C['BRANDS'].items():
        M['/' + sl] = ('%s: %s' % (b['name'], b['tag'].rstrip('.')), first_sentence(b['intro'])[:200], 'apps/' + sl)
    for sl, c in C['COMING'].items():
        M[('/apps/' if c['family'] else '/') + sl] = ('%s: %s' % (c['name'], c['tag'].rstrip('.')), first_sentence(c['intro'])[:200], 'apps/' + sl)
    M['/flow'] = ('Plenty Flow: a Pilates class planner for iPhone and iPad', first_sentence(FLOW['intro'])[:200], 'apps/flow')
    for sl, c in DEV.items():
        M['/apps/' + sl] = ('%s: %s' % (c['name'], c['tag'].rstrip('.')), first_sentence(c['intro'])[:200], 'apps/' + sl)
    if PROTECT:
        for t in PROTECT['tabs']:
            M['/protect/' + t['slug']] = ('%s · Privacy Tools, for Australia' % t['title'], t['intro'][:200], 'plenty-software')
        M['/protect/grapheneos'] = ('GrapheneOS: the phone system we recommend · Privacy Tools', 'GrapheneOS, the private phone system for Google Pixels: what it is, what to check first, and how every Plenty app works on it with no Google account.', 'plenty-software')
    return M
META = page_meta()
def text_of(h):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?s)<(svg|dialog|nav)\b.*?</\1>', ' ', h)))).replace('\u00a0', ' ').strip()
def meta_for(route):
    """(title, description, picture). Pages without their own line (the docs) get the page's title and its first words."""
    if route in META: return META[route]
    title, body = PAGES[route]
    m = re.search(r'(?s)<p class="lede">(.*?)</p>', body) or re.search(r'(?s)<article class="prose">.*?<p>(.*?)</p>', body)
    d = text_of(m.group(1)) if m else 'How Plenty works, in the open, in plain words.'
    if len(d) > 200: d = d[:200].rsplit(' ', 1)[0] + '…'
    return ('%s · Plenty Software docs' % title if route.startswith('/docs/') else '%s · Plenty Software' % title, d, 'core' if 'core' in route else 'plenty-software')
def url_of(route):
    return SITE + ('/' if route == '/' else route + '/')
def og_tags(route):
    t, d, img = meta_for(route)
    if img.startswith('apps/') and not os.path.exists(os.path.join(OUT, 'og', img + '.jpg')):
        img = 'apps'  # a new app (or a new name) without its own card yet: the Plenty Apps card, until tools/og.py makes one
    if not os.path.exists(os.path.join(OUT, 'og', img + '.jpg')): sys.exit('no link-preview picture public/og/%s.jpg (make it with tools/og.py)' % img)
    alt = 'The Plenty Software logo, with the words: %s' % t
    return '\n'.join(['<meta property="og:type" content="website">', '<meta property="og:site_name" content="Plenty Software">', '<meta property="og:locale" content="en_AU">',
        '<meta property="og:title" content="%s">' % esc(t), '<meta property="og:description" content="%s">' % esc(d), '<meta property="og:url" content="%s">' % url_of(route),
        '<meta property="og:image" content="%s/og/%s.jpg">' % (SITE, img), '<meta property="og:image:type" content="image/jpeg">', '<meta property="og:image:width" content="%d">' % OG_W, '<meta property="og:image:height" content="%d">' % OG_H,
        '<meta property="og:image:alt" content="%s">' % esc(alt), '<meta name="twitter:card" content="summary_large_image">', '<meta name="twitter:title" content="%s">' % esc(t),
        '<meta name="twitter:description" content="%s">' % esc(d), '<meta name="twitter:image" content="%s/og/%s.jpg">' % (SITE, img), '<meta name="twitter:image:alt" content="%s">' % esc(alt)])

# ================================================================== no inline code
# The Content-Security-Policy allows styles and scripts from this site's own files only, so every style="" becomes a class.
STYLES = {}
def no_inline(text):
    def tag(m):
        t = m.group(0)
        sm = re.search(r'\sstyle="([^"]*)"', t)
        style = html.unescape(sm.group(1)).strip().rstrip(';')
        k = 'st-' + hashlib.sha1(style.encode()).hexdigest()[:8]
        STYLES[k] = style
        t = t[:sm.start()] + t[sm.end():]
        cm = re.search(r'\sclass="([^"]*)"', t)
        if cm:
            return t[:cm.start()] + ' class="%s %s"' % (cm.group(1), k) + t[cm.end():]
        return re.sub(r'^<([a-zA-Z][\w-]*)', lambda x: '<%s class="%s"' % (x.group(1), k), t)
    return re.sub(r'<[a-zA-Z][^<>]*\sstyle="[^"]*"[^<>]*>', tag, text)
def style_rules():
    def imp(style):
        # a custom property (--c) is set as it is; everything else must win over the stylesheet, as an inline style did
        return ';'.join(d.strip() + ('' if d.strip().startswith('--') else ' !important') for d in style.split(';') if d.strip())
    return '\n'.join('.%s{%s}' % (k, imp(v)) for k, v in sorted(STYLES.items()))

def live_links(text, route):
    """The templates write links the preview's way (#/apps/talk); on the site every page is a real address (/apps/talk/)."""
    def fix(m):
        t, _, place = m.group(1).partition('#')
        return 'href="%s%s"' % ('/' if t == '/' else t.rstrip('/') + '/', '#' + place if place else '')
    text = re.sub(r'href="#(/[^"]*)"', fix, text)
    if route != '/news': text = text.replace('href="#feed"', 'href="/news/#feed"')
    return text

# ================================================================== frame
# The notice about Google's developer verification is now the small "New" bar at the top of the home page (home()).
TOPNOTE = ''
TAB_OF = {'development': 'core', 'docs': 'help', 'download': 'help'}  # pages that share a menu tab
def frame(route, ver):
    """One whole page: the head (with its own link-preview tags), the header, the page, the footer."""
    title, body = PAGES[route]
    top = route.split('/')[1] if route != '/' else ''
    top = TAB_OF.get(top, top)
    # Eight tabs. Core and Development share one; the docs live under Help. Every old page still exists and is linked from its tab's sub-nav.
    links = [('/apps', 'Apps'), ('/office', 'Office'), ('/create', 'Create'), ('/connect', 'Connect'), ('/core', 'Core &amp; development'), ('/help', 'Help'), ('/about', 'About'), ('/news', 'News')]
    nav = ''.join('<a class="navlink" href="#%s"%s>%s</a>' % (l[0], ' aria-current="page"' if l[0] == '/' + top else '', l[1]) for l in links)
    drawer = ''.join('<a href="#%s">%s</a>' % l for l in links + [('/development', 'Development'), ('/docs', 'Docs'), ('/download', 'Download'), ('/protect', 'Privacy Tools'), ('/privacy', 'Privacy')])
    drawer += '<a class="btn main" href="#/download">%s Get the apps</a>' % FDROID
    panel = '''<div class="panel" id="lookpanel" role="dialog" aria-label="Look and accessibility"><h2>Look and accessibility</h2>
<div class="lab">Theme</div><div class="seg"><button type="button" data-set="theme:dark">Dark</button><button type="button" data-set="theme:black">True black</button><button type="button" data-set="theme:light">Light</button></div>
<div class="lab">Text size</div><div class="seg"><button type="button" data-set="size:standard">Standard</button><button type="button" data-set="size:large">Large</button><button type="button" data-set="size:larger">Larger</button></div>
<label><span>High contrast<small>Stronger colours and clearer edges.</small></span><input class="sw" type="checkbox" data-toggle="contrast:more"></label>
<label><span>Reduce motion<small>No sliding or floating pictures.</small></span><input class="sw" type="checkbox" data-toggle="motion:reduce"></label>
<label><span>Underline links<small>Makes every link easy to spot.</small></span><input class="sw" type="checkbox" data-toggle="links:underline"></label>
<label><span>More space between lines<small>Easier to follow long text.</small></span><input class="sw" type="checkbox" data-toggle="lines:more"></label>
<p class="small quiet" style="margin:14px 0 0">Remembered on this device only. Your browser's and phone's own settings are followed too.</p>
<div class="btns" style="margin-top:14px;justify-content:space-between"><button class="btn sm" type="button" data-reset>Reset</button><button class="btn sm main" type="button" data-open="lookpanel">Done</button></div></div>'''
    lightbox = '''<dialog class="lb" id="lb" aria-label="Picture, larger"><div class="in">
<button class="nav-b prev" type="button" data-lb="-1" aria-label="Picture before">%s</button><span class="dev"><img class="shot" id="lbshot" alt="" width="756" height="1596" sizes="380px"></span>
<button class="nav-b next" type="button" data-lb="1" aria-label="Next picture">%s</button>
<p class="cap" aria-live="polite"><span id="lbcap"></span><small id="lbnote"></small></p>
<button class="nav-b x" type="button" data-lb="0" aria-label="Close">%s</button></div></dialog>''' % (ic('arrow'), ic('arrow'), '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>') if 'data-shot=' in body else ''
    foot = '''<footer class="foot"><div class="wrap"><div class="cols">
<div><a class="brand" href="#/"><img src="%s" alt="" width="40" height="40">Plenty Software</a><p class="quiet" style="margin-top:16px;max-width:22rem">Free, open-source apps that stay yours, with no accounts, no ads and no tracking. Made in Australia.</p>
<div class="btns" style="margin-top:20px"><a class="btn main sm" href="#/download">%s Get the apps</a><a class="btn sm" href="%s">%s GitHub</a></div></div>
<div><h4>Apps</h4><a href="#/apps">Plenty Apps</a><a href="#/office">Plenty Office</a><a href="#/create">Plenty Create</a><a href="#/connect">Plenty Connect</a><a href="#/restock">Restock</a><a href="#/little-joey">Little Joey</a><a href="#/refuel">Plenty Refuel</a><a href="#/watch">Plenty Watch</a><a href="#/flow">Plenty Flow</a></div>
<div><h4>Build</h4><a href="#/core">Plenty Core</a><a href="#/development">Development</a><a href="#/docs">Docs</a><a href="#/docs/standard">The Standard</a><a href="#/news">News</a><a href="#feed">News feed (RSS)</a></div>
<div><h4>Help</h4><a href="#/help">Questions and answers</a><a href="#/download">Download</a><a href="#/protect">Privacy Tools</a><a href="mailto:support@plentysoftware.org">Contact</a></div>
<div><h4>Trust</h4><a href="#/privacy">Privacy</a><a href="%s/.github/blob/main/SECURITY.md">Security</a><a href="#/about">About and credits</a><a href="#/development#signing">Signing key</a></div></div>
<div class="legal"><span>© 2026 Plenty Software · Free software under the GPL-3.0-or-later</span><span>No cookies, no analytics, no trackers on this site.</span></div></div></footer>''' % (SOFTWARE_LOGO, FDROID, GH, ic('github'), GH)
    t, d, _ = meta_for(route)
    canonical = '' if route == '/404' else '<link rel="canonical" href="%s">' % url_of(route)
    robots = '<meta name="robots" content="noindex">' if route == '/404' or SITE != LIVE else ''
    extra = '<script src="/docs/search-index.js?v=%s" defer></script>' % ver['docs'] if route == '/docs' else ''
    page = '''<!DOCTYPE html>
<html lang="en-AU" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title><meta name="description" content="%s">%s
<meta name="color-scheme" content="dark light"><meta name="theme-color" content="#0F1724" media="(prefers-color-scheme: dark)"><meta name="theme-color" content="#F4F6F9" media="(prefers-color-scheme: light)">
<link rel="icon" type="image/svg+xml" href="%s"><link rel="icon" type="image/png" sizes="192x192" href="/brand/plenty-software-192.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">%s
<link rel="alternate" type="application/rss+xml" title="Plenty Software news" href="%s"><link rel="alternate" type="application/atom+xml" title="Plenty Software news (Atom)" href="%s">
%s
<link rel="preload" href="/fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/site.css?v=%s"><script src="/site.js?v=%s"></script>%s</head><body>
<a class="skip" href="#main">Skip to content</a>%s
<header class="nav"><div class="wrap"><a class="brand" href="#/"><img src="%s" alt="" width="40" height="40">Plenty Software</a><nav class="navlinks" aria-label="Main">%s</nav>
<div class="navend"><button class="iconbtn" type="button" data-open="lookpanel" aria-expanded="false" aria-controls="lookpanel" aria-label="Look and accessibility">%s</button><a class="btn main sm" href="#/download">%s Get the apps</a>
<a class="iconbtn menubtn" href="#drawer" role="button" data-open="drawer" aria-expanded="false" aria-controls="drawer" aria-label="Menu">%s</a></div></div>
<nav class="drawer" id="drawer" aria-label="Menu">%s</nav></header>%s
<main id="main" tabindex="-1"><section data-route="%s" id="route-%s" class="on">%s</section></main>%s%s
</body></html>
''' % (esc(t), esc(d), robots, SOFTWARE_SVG, canonical, SITE + '/news/feed.xml', SITE + '/news/atom.xml', og_tags(route), ver['css'], ver['js'], extra,
       TOPNOTE, SOFTWARE_LOGO, nav, ic('access'), FDROID, ic('menu'), drawer, panel, route, route.strip('/').replace('/', '-') or 'home', body, foot, lightbox)
    return no_inline(live_links(page, route))

# ================================================================== old addresses
# Pages that moved keep their old address: Cloudflare reads public/_redirects. The Privacy Tools guides that were pages of
# their own are now inside the six fact-checked tabs, so each old guide address goes to the tab that holds it.
# Every address ever published is in tools/urls.txt, and check_site.py fails if one stops working: when a page moves,
# add its old address here (always a 301, so links and search engines follow it for good).
MOVED = [('/apps/connect', '/connect/', 301), ('/apps/privacy', '/privacy/', 301), ('/apps/help', '/help/', 301), ('/standard', '/docs/standard/', 301),
         ('/price-tracker', '/apps/price-tracker/', 301), ('/apps/code-scanner', '/apps/scan/', 301),
         ('/apps/flow', '/flow/', 301), ('/plenty-flow', '/flow/', 301), ('/apps/docs', '/office/', 301)]
MOVED += [('/protect/' + old, '/protect/%s/' % tab, 301) for old, tab in [
    ('scammed', 'guides'), ('data-breach', 'guides'), ('sim-swap', 'guides'), ('spot-a-scam', 'guides'), ('home-wifi', 'guides'), ('kids-online', 'guides'),
    ('older-family', 'guides'), ('your-rights', 'guides'), ('passwords', 'start'), ('two-factor', 'start'), ('updates', 'start'), ('less-online', 'start'),
    ('online-payments', 'start'), ('social-media', 'start'), ('email-aliases', 'apps')]]

def copy_old_files():
    """Files other places point at stay at their old addresses: the app icons the GitHub READMEs show (/apps/brand/icons),
    the Plenty Apps logos, the repo's QR code, and each app's earlier pictures (/apps/<app>/shots)."""
    apps = os.path.join(OUT, 'apps')
    os.makedirs(os.path.join(apps, 'brand', 'icons'), exist_ok=True)
    # everything the first site published under /apps/brand (cards, 512 px icons, badges), from plenty-fdroid's site/brand
    if os.path.isdir(os.path.join(FD, 'site', 'brand')):
        shutil.copytree(os.path.join(FD, 'site', 'brand'), os.path.join(apps, 'brand'), dirs_exist_ok=True)
    icons = os.path.join(FD, 'brand', 'icons')
    for name in sorted(os.listdir(icons)) if os.path.isdir(icons) else []:
        if name.endswith('.svg') and name != 'connect.svg':
            shutil.copy(os.path.join(icons, name), os.path.join(apps, 'brand', 'icons', name))
    shutil.copy(os.path.join(OUT, 'brand', 'icons', 'connect.svg'), os.path.join(apps, 'brand', 'icons', 'connect.svg'))  # the site's own Connect logo
    if os.path.exists(os.path.join(FD, 'brand', 'plenty-apps-logo.svg')):
        shutil.copy(os.path.join(FD, 'brand', 'plenty-apps-logo.svg'), os.path.join(apps, 'brand', 'plenty-apps-logo.svg'))
    shutil.copy(os.path.join(OUT, 'brand', 'plenty-apps.svg'), os.path.join(apps, 'brand', 'plenty-apps-icon.svg'))
    shutil.copy(os.path.join(OUT, 'img', 'plenty-fdroid-qr.svg'), os.path.join(apps, 'fdroid-qr.svg'))
    for slug in sorted(SVG_LOGOS):  # the apps with SVG logos get an icon there too, for their READMEs
        shutil.copy(os.path.join(OUT, 'brand', slug + '.svg'), os.path.join(apps, 'brand', 'icons', slug + '.svg'))
    for a in APPS:
        old = a.get('shots', a['slug'])  # Scan's earlier pictures stay at /apps/code-scanner/shots
        src = os.path.join(FD, 'site', old, 'shots')
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(apps, old, 'shots'), dirs_exist_ok=True)

def main():
    for d in ('apps', 'connect', 'core', 'development', 'docs', 'help', 'download', 'privacy', 'about', 'news', 'protect', 'restock',
              'refuel', 'little-joey', 'watch', 'flow', 'standard', 'price-tracker', 'office', 'create'):
        shutil.rmtree(os.path.join(OUT, d), ignore_errors=True)   # everything this script writes, so nothing stale is published
    home(); apps_page()
    for a in APPS: app_page(a)
    coming_page('browser'); coming_page('watch')
    for s in DEV: developing_page(s)
    for s in C['BRANDS']: brand_page(s)
    flow_page()
    for s in SUITES: suite_page(s)
    connect_page(); core_page(); dev_page(); docs_routes(); help_page(); download_page(); privacy_page(); about_page(); news_page(); protect_page()
    credits_page(); notfound()
    # the docs search reads one small file, only on the Docs page (a script file, because the policy allows no fetch)
    index = [dict(r=r + '/', t=t, x=text_of(b)) for r, g, t, b, *_ in DOCS]
    docs_js = 'window.PLENTY_DOCS=%s;\n' % json.dumps(index, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    ver = dict(js=hashlib.sha256(JS.encode()).hexdigest()[:8], docs=hashlib.sha256(docs_js.encode()).hexdigest()[:8], css='CSSVER')
    pages = {r: frame(r, ver) for r in PAGES}
    css = CSS + '\n/* each logo, by app */\n' + '\n'.join(ICON_CSS) + '\n/* the templates\' one-off styles, as classes (made by build_site.py) */\n' + style_rules() + '\n'
    cssv = hashlib.sha256(css.encode()).hexdigest()[:8]
    for r, text in pages.items():
        out = os.path.join(OUT, '404.html') if r == '/404' else os.path.join(OUT, r.strip('/'), 'index.html')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, 'w').write(text.replace('/site.css?v=CSSVER', '/site.css?v=' + cssv))
    open(os.path.join(OUT, 'site.css'), 'w').write(css)
    open(os.path.join(OUT, 'site.js'), 'w').write(JS)
    open(os.path.join(OUT, 'docs', 'search-index.js'), 'w').write(docs_js)
    write_feeds(os.path.join(OUT, 'news'))
    lines = ['# Old addresses that moved. Written by tools/build_site.py: change MOVED there.']
    for old, new, code in MOVED:
        lines += ['%s %s %d' % (old, new, code), '%s/ %s %d' % (old, new, code)]
    open(os.path.join(OUT, '_redirects'), 'w').write('\n'.join(lines) + '\n')
    urls = ''.join('<url><loc>%s</loc></url>\n' % url_of(r) for r in PAGES if r != '/404')
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % urls)
    copy_old_files()
    print('wrote %d pages, %d one-off style classes, site.css %d KB, site.js %d KB' % (len(pages), len(STYLES), len(css) // 1024, len(JS) // 1024))

if __name__ == '__main__':
    main()
