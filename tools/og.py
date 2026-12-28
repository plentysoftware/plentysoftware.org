#!/usr/bin/env python3
"""Draws the link-preview pictures (the card shown when a link is shared): 1200 x 630 JPEGs in public/og.

    python3 tools/og.py --fdroid ../plenty-fdroid            every card
    python3 tools/og.py --fdroid ../plenty-fdroid apps/talk  only the ones named

One card for the site, one each for Apps, Connect, Core and News, and one per app (public/og/apps/<slug>.jpg) from the
app's icon, name and tagline. Each is a small web page turned into a picture by headless Firefox (needs Firefox and
Pillow), so run it by hand when an icon, name or tagline changes, and commit the pictures: the Deploy workflow only
checks that every page's picture exists. Some apps keep a preview for days, so a changed picture shows up slowly.
"""
import argparse, functools, html, http.server, os, runpy, shutil, subprocess, sys, tempfile, threading
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.abspath(os.path.join(HERE, '..', 'public'))
ap = argparse.ArgumentParser()
ap.add_argument('--fdroid', default=os.path.join(HERE, '..', '..', 'plenty-fdroid'))
ap.add_argument('names', nargs='*')
ARGS = ap.parse_args()
APPS = runpy.run_path(os.path.join(os.path.abspath(ARGS.fdroid), 'tools', 'apps.py'))['APPS']
C = runpy.run_path(os.path.join(HERE, 'content.py'))
esc = html.escape

CSS = """
@font-face{font-family:Inter;font-weight:400;src:url(/fonts/inter-latin-400-normal.woff2) format("woff2")}
@font-face{font-family:Inter;font-weight:600;src:url(/fonts/inter-latin-600-normal.woff2) format("woff2")}
@font-face{font-family:"Space Grotesk";font-weight:700;src:url(/fonts/space-grotesk-latin-700-normal.woff2) format("woff2")}
html,body{margin:0;width:1200px;height:630px;overflow:hidden;background:#0B111B}
.ai{display:inline-block;flex:none;background-size:cover;background-position:center}
.card{position:relative;width:1200px;height:630px;box-sizing:border-box;padding:64px 72px;display:flex;flex-direction:column;justify-content:space-between;color:#F2F5F9;
 background:radial-gradient(900px 520px at 88% -10%,VARc 0%,transparent 62%),radial-gradient(700px 500px at -8% 112%,#1D3B66AA 0%,transparent 60%),linear-gradient(160deg,#101A2A,#0B111B)}
.top{display:flex;align-items:center;gap:22px;font:700 34px/1 'Space Grotesk',sans-serif;letter-spacing:-.01em}
.top img{width:92px;height:92px;border-radius:25px;box-shadow:0 0 0 1px #ffffff22,0 24px 50px -20px #000}
.mid{display:flex;align-items:center;gap:44px}
.mid .big{width:200px;height:200px;border-radius:54px;box-shadow:0 0 0 1px #ffffff22,0 40px 80px -30px #000}
h1{font:700 SIZEpx/1.06 'Space Grotesk',sans-serif;letter-spacing:-.03em;margin:0;max-width:1000px}
h1 em{font-style:normal;background:linear-gradient(90deg,#3DDC84,#F2C14E);-webkit-background-clip:text;background-clip:text;color:transparent}
p{font:400 30px/1.35 Inter,sans-serif;color:#B9C4D4;margin:18px 0 0;max-width:940px}
.row{display:flex;align-items:center;justify-content:space-between;gap:24px}
.icons{display:flex;gap:14px}.icons .ai{width:72px;height:72px;border-radius:20px;box-shadow:0 0 0 1px #ffffff1f}
.url{font:600 26px/1 Inter,sans-serif;color:#8CE3B0}
"""


def logo(slug):
    return '/brand/%s.svg' % slug if slug in C['COMING'] or slug in C['DEVELOPING'] or slug == 'flow' else '/img/logo/%s.webp' % slug


def ai(slug, cls=''):
    return '<span class="ai %s" style="background-image:url(%s)"></span>' % (cls, logo(slug))


def card(headline, sub, glow='#1F7A4D99', icons=('talk', 'messages', 'calendar', 'music', 'recipes', 'to-do', 'notes'), big=None, size=76):
    mid = '<div><h1>%s</h1><p>%s</p></div>' % (headline, esc(sub))
    if big:
        mid = '<div class="mid">%s%s</div>' % (ai(big, 'big'), mid)
    return ('<!DOCTYPE html><html><head><meta charset="utf-8"><style>%s</style></head><body><div class="card">'
            '<div class="top"><img src="/brand/plenty-apps-icon.svg" alt="">Plenty Software</div>%s'
            '<div class="row"><div class="icons">%s</div><div class="url">plentysoftware.org</div></div></div></body></html>') % (
        CSS.replace('VARc', glow).replace('SIZE', str(size)), mid, ''.join(ai(s) for s in icons))


cards = {
    'plenty-software': card('Everyday apps that <em>stay yours.</em>', 'Free and open source. No accounts, no ads, no tracking.', size=88),
    'apps': card('%d everyday apps, <em>one look.</em>' % (len(APPS) + len(C['DEVELOPING'])), 'Free and open source, and your things stay on your phone and on your server.',
                 icons=('talk', 'calendar', 'notes', 'to-do', 'music', 'recipes', 'weather', 'gallery', 'wallet'), big='plenty-apps'),
    'connect': card('Your household in step, on a server <em>you control.</em>', 'Plenty Connect keeps every Plenty app in step, encrypted, at home.',
                    glow='#1D4E9E99', icons=('talk', 'calendar', 'to-do', 'notes', 'recipes', 'budget'), big='connect', size=62),
    'core': card('One Rust core <em>under every app.</em>', 'Sync, sealing, backups and the Plenty look, written once and made in the open.',
                 glow='#8A5A1499', icons=(), big='software', size=70),
    'news': card('News from <em>Plenty Software</em>', 'The big milestones: major releases, new apps and things worth knowing.',
                 glow='#6B3FA099', icons=(), big='news', size=70),
}
for a in APPS:
    cards['apps/' + a['slug']] = card(esc(a['name']), a['tagline'], icons=(), big=a['slug'], size=84)
for slug, b in list(C['BRANDS'].items()) + list(C['COMING'].items()) + [('flow', C['FLOW'])]:
    cards['apps/' + slug] = card(esc(b['name']), b['tag'], icons=(), big=slug, size=84 if len(b['name']) < 14 else 76)


def hot():
    """True while the computer's processor is at 70 C or more (only where `sensors` exists)."""
    try:
        import re
        m = re.search(r'Tctl:\s*\+([\d.]+)', subprocess.run(['sensors'], capture_output=True, text=True).stdout)
        return bool(m) and float(m.group(1)) >= 70
    except OSError:
        return False


def main():
    import time
    want = ARGS.names or list(cards)
    tmp = os.path.join(PUB, '_og')
    os.makedirs(tmp, exist_ok=True)
    profile = tempfile.mkdtemp(prefix='og-firefox-')
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(Quiet, directory=PUB)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        for name in want:
            while hot():
                time.sleep(30)
            page = name.replace('/', '-') + '.html'
            open(os.path.join(tmp, page), 'w').write(cards[name])
            png = os.path.join(tmp, name.replace('/', '-') + '.png')
            for attempt in range(3):   # now and then Firefox leaves a picture half written: draw it again
                subprocess.run(['firefox', '--headless', '--no-remote', '--profile', profile, '--window-size', '1200,630', '--screenshot', png,
                                'http://127.0.0.1:%d/_og/%s' % (srv.server_address[1], page)], capture_output=True, timeout=180)
                try:
                    im = Image.open(png).convert('RGB')
                    break
                except (OSError, SyntaxError):
                    if attempt == 2:
                        raise
                    time.sleep(2)
            dst = os.path.join(PUB, 'og', name + '.jpg')
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            assert im.size == (1200, 630), im.size
            q = 88
            while True:
                im.save(dst, 'JPEG', quality=q, optimize=True, progressive=True)
                if os.path.getsize(dst) < 290000 or q <= 60:
                    break
                q -= 4
            print('%-28s %d KB (quality %d)' % (name + '.jpg', os.path.getsize(dst) // 1024, q), flush=True)
    finally:
        srv.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.rmtree(profile, ignore_errors=True)


if __name__ == '__main__':
    main()
