#!/usr/bin/env python3
"""Writes the Plenty Apps pages (plentysoftware.org/apps/) into public/apps/.

The words, app list and pictures live in the plenty-fdroid repo (tools/apps.py, tools/help.py, site/<app>/shots);
this wraps its pages in this site's top bar, footer and stylesheet, so there's one website with one look.

    python3 tools/make_apps.py ../plenty-fdroid [index-v1.json] [connect-version]

With an index-v1.json (the F-Droid repo's index), each app's newest version is filled in.
No inline styles: the site's Content-Security-Policy blocks them, so any the pages carry become classes in apps.css.
"""
import hashlib
import html
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_pages as mp  # noqa: E402

FD = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'plenty-fdroid'))
INDEX = sys.argv[2] if len(sys.argv) > 2 else ''
CONNECT_V = sys.argv[3] if len(sys.argv) > 3 else ''  # the newest Plenty Connect release tag, e.g. v0.22.0
sys.path.insert(0, os.path.join(FD, 'tools'))
import make_site as ms  # noqa: E402

OUT = os.path.join(mp.ROOT, 'apps')
if len(ms.APPS) != mp.APP_COUNT:
    print(f'warning: plenty-fdroid lists {len(ms.APPS)} apps but make_pages.py says APP_COUNT = {mp.APP_COUNT} (Home, Download and About): change it and run make_pages.py')
e = html.escape

# ---- the apps stylesheet, scoped to the Plenty Apps pages' content -------------------------------------------
# The top bar, footer and Accessibility panel come from /site.css; these are left out of the apps stylesheet.
CHROME = re.compile(r'(^|[\s,>+~(])\.(top|brand|nav|prod|sep|dl|top-tools|a11y|a11y-head|reset|label|foot|foot-row|small|'
                    r'skip|menu-btn|iconbtn|switch|switch-row|sizes|note-a11y)(?![\w-])')
SCOPE = '.pa main'


def scope_selector(sel):
    sel = sel.strip()
    if CHROME.search(sel):
        return None
    if sel in (':root', 'html', 'body'):
        return SCOPE
    m = re.match(r'^(html(?:[.\[][^\s]*)?)\s*(.*)$', sel)
    if m and sel.startswith('html'):
        rest = m.group(2)
        if rest.startswith('body'):
            rest = rest[4:].strip()
        return f'{m.group(1)} {SCOPE}' + (f' {rest}' if rest else '')
    if sel.startswith('body'):
        rest = sel[4:].strip()
        return SCOPE + (f' {rest}' if rest else '')
    return f'{SCOPE} {sel}'


def blocks(css):
    """Top-level (prelude, inner) pairs, with comments removed."""
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    out, i = [], 0
    while True:
        j = css.find('{', i)
        if j < 0:
            return out
        depth, k = 1, j + 1
        while depth:
            depth += {'{': 1, '}': -1}.get(css[k], 0)
            k += 1
        out.append((css[i:j].strip(), css[j + 1:k - 1]))
        i = k


def scope_css(css):
    rules = []
    for prelude, inner in blocks(css):
        if prelude.startswith('@font-face'):
            continue  # /site.css has the same Inter fonts
        if prelude.startswith('@media') or prelude.startswith('@supports'):
            body = scope_css(inner)
            if body:
                rules.append(f'{prelude}{{{body}}}')
            continue
        if prelude.startswith('@'):
            rules.append(f'{prelude}{{{inner}}}')
            continue
        sels = [s for s in (scope_selector(x) for x in prelude.split(',')) if s]
        if sels:
            rules.append(f'{",".join(sels)}{{{inner.strip()}}}')
    return '\n'.join(rules)


# ---- inline styles become classes ----------------------------------------------------------------------------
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
            return t[:cm.start()] + f' class="{cm.group(1)} {k}"' + t[cm.end():]
        return re.sub(r'^<([a-zA-Z][\w-]*)', lambda x: f'<{x.group(1)} class="{k}"', t)
    return re.sub(r'<[a-zA-Z][^<>]*\sstyle="[^"]*"[^<>]*>', tag, text)


def style_rules():
    def imp(style):
        return ';'.join(d.strip() + ' !important' for d in style.split(';') if d.strip())
    return '\n'.join(f'{SCOPE} .{k}{{{imp(v)}}}' for k, v in sorted(STYLES.items()))


# ---- the page shell: this site's top bar and footer, then a Plenty Apps bar and the beta notice ---------------
SUB = [('', 'All apps'), ('connect/', 'Plenty Connect'), ('help/', 'Help'), ('privacy/', 'Privacy'), ('credits/', 'Credits')]
BETA = ('<div class="betabar" role="note">' + mp.WARN_ICON + '<span><b>Beta releases.</b> Plenty Apps haven’t been fully '
        'tested yet and aren’t recommended for daily use.</span><a href="/apps/#apps">What this means</a></div>')
CSS_LINK = ''
# /site.css takes the browser's spacing off paragraphs; the apps stylesheet counts on it, so it's put back first.
RESTORE = '.pa main p{margin:1em 0}'
# Wider on computers, like the rest of the site: more on each screen, less scrolling. Phones keep one column.
WIDE = ('.pa main .wrap{max-width:1440px}.pa main .narrow{max-width:1440px}.pa main .intro{max-width:64rem}'
        '.pa main .features{grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr))}'
        '@media (min-width:1300px){.pa main .wrap{padding:0 3rem}.pa main .section.wrap{padding:3.5rem 3rem}}'
        '@media (min-width:1100px){'
        '.pa main .qas,.pa main .faq{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.75rem;align-items:start}'
        '.pa main .qas .qa,.pa main .faq details{margin:0}'
        '.pa main .libs{grid-template-columns:repeat(3,minmax(0,1fr))}}')
# The Plenty Apps bar and the beta notice sit inside <main>, so they're set back to this site's own look here.
KEEP = ('.pa main .sn-title{color:#F3F6F4}.pa main .sn-links a{color:#B9C6D8}.pa main .sn-links a:hover{color:#3DDC97}'
        '.pa main .sn-links a[aria-current=page]{color:#F3F6F4}.pa main .betabar a{color:#fff}')


def page(title, desc, body, depth=0, path=''):
    links = ''.join(f'<a href="/apps/{h}"{" aria-current=\"page\"" if h == path else ""}>{t}</a>' for h, t in SUB)
    links += f'<a href="{ms.GH}">GitHub</a>'
    sub = (f'<nav class="subnav" aria-label="Plenty Apps"><div class="wrap"><a class="sn-title" href="/apps/">'
           f'<img src="/brand/plenty-apps.svg" alt="" width="24" height="24">Plenty Apps</a>'
           f'<div class="sn-links">{links}</div></div></nav>')
    head = mp.head(title, desc, '/apps/' + path, 'pa')
    return head + mp.top('connect' if path == 'connect/' else 'apps') + sub + BETA + '\n' + body + mp.FOOT


# The Plenty Connect logo on the website is this site's own (public/brand/icons/connect.svg), new in December 2026;
# the apps keep theirs until they're updated. The same goes for the Plenty Software logo (brand/plenty-apps-icon.svg) and the Plenty Apps one (brand/plenty-apps.svg).
CONNECT_LOGO = open(os.path.join(mp.ROOT, 'brand', 'icons', 'connect.svg')).read().strip()
_icon_svg = ms.icon_svg


def icon_svg(slug, size=None):
    if slug != 'connect':
        return _icon_svg(slug, size)
    return CONNECT_LOGO if size is None else CONNECT_LOGO.replace('width="512" height="512"', f'width="{size}" height="{size}"', 1)


def write(path, text, mode='w'):
    assert path.startswith('site/'), path
    out = os.path.join(OUT, path[len('site/'):])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, mode) as f:
        f.write(no_inline(text) if out.endswith('.html') else text)


# ---- the pictures and files the pages point at ------------------------------------------------------------------
def copy_assets():
    missing = []
    for d, _, files in os.walk(OUT):
        for name in files:
            if not name.endswith('.html'):
                continue
            src = open(os.path.join(d, name)).read()
            for ref in re.findall(r'(?:href|src)="([^"]+)"', src):
                ref = html.unescape(ref).split('#')[0].split('?')[0]
                if not ref or re.match(r'^[a-z][a-z0-9+.-]*:', ref) or ref.startswith('//'):
                    continue
                if ref.startswith('/'):
                    if not ref.startswith('/apps/'):
                        continue
                    target = os.path.normpath(os.path.join(mp.ROOT, ref.lstrip('/')))
                else:
                    target = os.path.normpath(os.path.join(d, ref))
                if os.path.isdir(target) or os.path.exists(target) or os.path.exists(os.path.join(target, 'index.html')):
                    continue
                rel = os.path.relpath(target, OUT)
                if rel.startswith('..'):
                    missing.append((name, ref))
                    continue
                for base in (os.path.join(FD, 'site'), FD):
                    if os.path.isfile(os.path.join(base, rel)):
                        os.makedirs(os.path.dirname(target), exist_ok=True)
                        shutil.copy(os.path.join(base, rel), target)
                        break
                else:
                    missing.append((os.path.relpath(os.path.join(d, name), OUT), ref))
    return missing


def qr():
    import qrcode  # pip install qrcode
    import qrcode.image.svg
    img = qrcode.make(f'fdroidrepos://{ms.REPO_URL.split("://")[1]}?fingerprint={ms.REPO_FP}',
                      image_factory=qrcode.image.svg.SvgPathFillImage, box_size=10, border=2)
    img.save(os.path.join(OUT, 'fdroid-qr.svg'))


def main():
    global CSS_LINK
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)
    css = scope_css(ms.CSS)
    ms.page, ms.write, ms.icon_svg = page, write, icon_svg
    os.makedirs(os.path.join(OUT, 'brand', 'icons'))
    shutil.copy(os.path.join(mp.ROOT, 'brand', 'icons', 'connect.svg'), os.path.join(OUT, 'brand', 'icons', 'connect.svg'))
    # every app's icon and the Plenty Apps logo, which the apps' GitHub READMEs show from here (the site's own
    # Plenty Connect logo, copied above, stays)
    for name in sorted(os.listdir(os.path.join(FD, 'brand', 'icons'))):
        if name.endswith('.svg') and name != 'connect.svg':
            shutil.copy(os.path.join(FD, 'brand', 'icons', name), os.path.join(OUT, 'brand', 'icons', name))
    shutil.copy(os.path.join(FD, 'brand', 'plenty-apps-logo.svg'), os.path.join(OUT, 'brand', 'plenty-apps-logo.svg'))
    # the Privacy and Credits headers here show the Plenty Apps logo
    shutil.copy(os.path.join(mp.ROOT, 'brand', 'plenty-apps.svg'), os.path.join(OUT, 'brand', 'plenty-apps-icon.svg'))
    # the stylesheet's address changes whenever it does; the inline-style rules are added once the pages exist
    ms.make_index()
    for a in ms.APPS:
        ms.make_app_page(a)
    ms.make_app_page(ms.CONNECT, connect=True)
    ms.make_privacy()
    ms.make_credits()
    ms.make_help()
    full = '/* Plenty Apps pages: made by tools/make_apps.py from plenty-fdroid/tools/site.css. Don\'t edit by hand. */\n' + \
        RESTORE + '\n' + css + '\n' + KEEP + '\n' + WIDE + '\n' + style_rules() + '\n'
    v = hashlib.sha256(full.encode()).hexdigest()[:8]
    with open(os.path.join(OUT, 'apps.css'), 'w') as f:
        f.write(full)
    CSS_LINK = f'<link rel="stylesheet" href="/apps/apps.css?v={v}">'
    for d, _, files in os.walk(OUT):
        for name in files:
            if name.endswith('.html'):
                p = os.path.join(d, name)
                t = open(p).read().replace('<script src="/fdroid.js" defer></script>\n</head>',
                                           '<script src="/fdroid.js" defer></script>\n' + CSS_LINK + '\n</head>', 1)
                open(p, 'w').write(t)
    qr()
    missing = copy_assets()
    for d, _, files in os.walk(OUT):   # logos and pictures get ?v=<hash>, so a new one shows at once
        for name in files:
            if name.endswith('.html'):
                p = os.path.join(d, name)
                here = '/' + os.path.relpath(d, mp.ROOT).replace(os.sep, '/') + '/'
                t = open(p).read()
                open(p, 'w').write(mp.bust(t, here))
    if INDEX:
        subprocess.run([sys.executable, os.path.join(FD, 'tools', 'fill_versions.py'), INDEX, OUT, CONNECT_V], check=True)
    if missing:
        for f, ref in missing:
            print(f'missing: {f} -> {ref}')
        sys.exit(1)
    print('apps pages done')


if __name__ == '__main__':
    main()
