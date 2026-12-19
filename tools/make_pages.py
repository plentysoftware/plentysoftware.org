#!/usr/bin/env python3
"""Writes every page of plentysoftware.org into public/, with one top bar, footer and Accessibility panel.

Run from the repo's root:  python3 tools/make_pages.py
The words live here; the look lives in public/site.css. No inline styles (the site's Content-Security-Policy blocks them).
"""
import html
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public')
CSS = '/site.css?v=20261210w6'
JS = '/a11y.js?v=20261209t'
e = html.escape

APPS_SITE = '/apps/'
APP_COUNT = 28  # the Plenty Apps, as plenty-fdroid's tools/apps.py lists them (make_apps.py warns when they differ)
CONNECT = '/apps/connect/'
CONNECT_GUIDE = 'https://github.com/plentysoftware/plenty-connect/blob/main/docs/guide.md'
FDROID_APK = 'https://f-droid.org/F-Droid.apk'
GH = 'https://github.com/plentysoftware'


def intent(host, fp):
    return (f'intent://{host}/repo?fingerprint={fp}#Intent;scheme=fdroidrepos;'
            f'S.browser_fallback_url={FALLBACK.get(host, "https%3A%2F%2F" + host + "%2F")};end')


FALLBACK = {'apps.plentysoftware.org': 'https%3A%2F%2Fplentysoftware.org%2Fapps%2F%23install'}


REPOS = {
    'apps': ('apps.plentysoftware.org', 'DA44D65827E471D60B6237021C0DF362D208F990466E1C71A360FDCD469E2A87'),
    'restock': ('restock.plentysoftware.org', '74b35f1e9885dafc7c38a3cf9c7a503343a4156580760e4d257b531e74c908d6'),
    'tracker': ('pricetracker.plentysoftware.org', '59d36e24b49da45ad41ea24835889503bb16fb0a5156b93d4db8a71ef4d3e2bc'),
    'joey': ('littlejoey.plentysoftware.org', '35ad9730b55364f48ce48602eb31519b30dea5ba7abdb646788415fb89d772a5'),
    'refuel': ('refuel.plentysoftware.org', '6a94abd579fd712b6882ae1217a32e36e3f95c8763b78605f4b41e7cf2a33e76'),
}

A11Y_ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
             'stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="4.5" r="1.8"/>'
             '<path d="M5 8.5c2.3.7 4.6 1 7 1s4.7-.3 7-1M12 9.5v5M12 14.5l-3 6M12 14.5l3 6"/></svg>')
MENU_ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
             'aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>')


# The link preview picture for each part of the site (made by tools/make_share.py): the first match wins.
SHARE = [('/apps/connect/', 'plenty-connect', 'Plenty Connect'), ('/apps/', 'plenty-apps', 'Plenty Apps'),
         ('/restock/', 'restock', 'Restock'), ('/price-tracker/', 'price-tracker', 'Price Tracker'),
         ('/little-joey/', 'little-joey', 'Little Joey'), ('/protect/', 'privacy-tools', 'Privacy Tools'),
         ('/', 'plenty-software', 'Plenty Software')]


def share_image(path):
    """The full address of the page's link preview picture, with ?v= so apps fetch a changed picture again."""
    import hashlib
    name, label = next((n, l) for start, n, l in SHARE if path.startswith(start))
    f = os.path.join(ROOT, 'img', 'share', name + '.jpg')
    v = hashlib.sha256(open(f, 'rb').read()).hexdigest()[:8]
    return f'https://plentysoftware.org/img/share/{name}.jpg?v={v}', f'{label} by Plenty Software'


def head(title, desc, path, body_class=''):
    url = 'https://plentysoftware.org' + path
    img, img_alt = share_image(path)
    return f'''<!doctype html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/brand/plenty-apps-icon.svg" type="image/svg+xml">
<link rel="icon" href="/brand/icon-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#08142A">
<meta property="og:site_name" content="Plenty Software">
<meta property="og:locale" content="en_AU">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:image" content="{img}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(img_alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{img}">
<link rel="preload" href="/fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{CSS}">
<script src="{JS}"></script>
<script src="/fdroid.js" defer></script>
</head>
<body{f' class="{body_class}"' if body_class else ''}>
<a class="skip" href="#main">Skip to content</a>
'''


def top(current=''):
    def link(href, label, key):
        cur = ' aria-current="page"' if key == current else ''
        return f'<a href="{href}"{cur}>{label}</a>'
    prod = ''.join([link(APPS_SITE, 'Plenty Apps', 'apps'), link('/restock/', 'Restock', 'restock'),
                    link('/little-joey/', 'Little Joey', 'joey'),
                    link('/refuel/', 'Refuel', 'refuel'), link(CONNECT, 'Plenty Connect', 'connect')])
    about = ' aria-current="page"' if current == 'about' else ''
    prot = ' aria-current="page"' if current == 'protect' else ''
    dl = ' aria-current="page"' if current == 'download' else ''
    return f'''<header class="top"><div class="wrap bar">
<a class="brand" href="/"><img src="/brand/plenty-apps-icon.svg" alt="" width="36" height="36">Plenty Software</a>
<nav class="nav" id="nav" aria-label="Main">
<div class="prod">{prod}</div>
<span class="sep" aria-hidden="true"></span>
<a class="about" href="/protect/"{prot}>Privacy Tools</a>
<a class="about" href="/about/"{about}>About</a>
<a class="dl" href="/download/"{dl}>Download</a>
</nav>
<div class="top-tools">
<button class="iconbtn" id="a11y-btn" type="button" aria-label="Accessibility options" aria-expanded="false" aria-controls="a11y">{A11Y_ICON}</button>
<button class="iconbtn menu-btn" id="menu-btn" type="button" aria-label="Menu" aria-expanded="false" aria-controls="nav">{MENU_ICON}</button>
</div>
</div>
<section class="a11y" id="a11y" role="dialog" aria-label="Accessibility options" hidden>
<div class="a11y-head"><h2>Accessibility</h2><button class="reset" type="button">Reset</button></div>
<p class="label">Text size</p>
<div class="sizes" role="radiogroup" aria-label="Text size"><button type="button" role="radio" data-size="0" aria-checked="true">Standard</button><button type="button" role="radio" data-size="1" aria-checked="false">Large</button><button type="button" role="radio" data-size="2" aria-checked="false">Larger</button></div>
<div class="switch-row"><div><b>High contrast</b><span>Stronger colours and clearer edges.</span></div><button class="switch" type="button" role="switch" data-key="hc" aria-checked="false" aria-label="High contrast"></button></div>
<div class="switch-row"><div><b>Reduce motion</b><span>No sliding or moving pictures.</span></div><button class="switch" type="button" role="switch" data-key="rm" aria-checked="false" aria-label="Reduce motion"></button></div>
<div class="switch-row"><div><b>Underline links</b><span>Makes every link easy to spot.</span></div><button class="switch" type="button" role="switch" data-key="ul" aria-checked="false" aria-label="Underline links"></button></div>
<div class="switch-row"><div><b>More space between lines</b><span>Easier to follow long text.</span></div><button class="switch" type="button" role="switch" data-key="ls" aria-checked="false" aria-label="More space between lines"></button></div>
<p class="note">Remembered on this device only. Your own browser and phone text settings are followed too.</p>
</section>
</header>
<main id="main">
'''


FOOT = f'''</main>
<footer class="foot"><div class="wrap"><div>
<a class="brand" href="/"><img src="/brand/plenty-apps-icon.svg" alt="" width="28" height="28">Plenty Software</a>
<nav aria-label="More"><a href="{APPS_SITE}">Plenty Apps</a><a href="/restock/">Restock</a><a href="/little-joey/">Little Joey</a><a href="/refuel/">Refuel</a><a href="/protect/">Privacy Tools</a><a href="/about/">About</a><a href="/download/">Download</a><a href="/privacy/">Privacy</a><a href="{GH}">GitHub</a><a href="mailto:support@plentysoftware.org">Contact</a></nav>
</div><p class="copy">© 2026 Plenty Software · Free software under the GPL-3.0-or-later</p></div></footer>
</body>
</html>
'''


def bust(text, here='/'):
    """Adds ?v=<a hash of the file> to every logo and picture, so a changed one shows at once instead of a day later
    (browsers keep /brand/ and /img/ files for a day). Works for /brand/... and for addresses relative to the page."""
    import hashlib
    import posixpath
    import re

    def tag(m):
        ref = m.group(2)
        url = ref if ref.startswith('/') else posixpath.normpath(posixpath.join(here, ref))
        if not (url.startswith('/brand/') or url.startswith('/img/') or '/brand/' in url) or not url.endswith(('.svg', '.png', '.jpg', '.webp')):
            return m.group(0)
        f = os.path.join(ROOT, url.lstrip('/'))
        if not os.path.isfile(f):
            return m.group(0)
        v = hashlib.sha256(open(f, 'rb').read()).hexdigest()[:8]
        return f'{m.group(1)}="{ref}?v={v}"'
    return re.sub(r'\b(src|href)="((?:/|\.\./|brand/)[^"?#]*)"', tag, text)


def page(path, title, desc, current, body, body_class=''):
    out = os.path.join(ROOT, path.strip('/'), 'index.html') if path != '/404' else os.path.join(ROOT, '404.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w') as f:
        f.write(bust(head(title, desc, path if path != '/404' else '/', body_class) + top(current) + body + FOOT,
                     path.rstrip('/') + '/'))


# ---------------------------------------------------------------- Home
WALL = ['talk', 'calendar', 'notes', 'to-do', 'clock', 'weather', 'mail', 'maps', 'camera', 'gallery', 'music', 'files',
        'connect', 'calculator', 'wallet', 'budget', 'recipes', 'plants', 'warranty', 'voice-recorder', 'phone',
        'messages', 'contacts', '../restock', '../price-tracker']


def wall():
    out = []
    for i, n in enumerate(WALL):
        cls = 'hub' if n == 'connect' else f'dim{1 + (i * 7) % 3}'
        out.append(f'<img class="{cls}" src="/brand/icons/{n}.svg" alt="" width="72" height="72">')
    return ''.join(out)


PROTECT_LINE = ('Plain-English privacy and security help for all Australians: where to start protecting yourself, who to call, '
                'where to report, and the first steps to take after a data breach, scam or hack. Nothing to sign up for.')
WARN_ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" '
             'stroke-linejoin="round" aria-hidden="true"><path d="M12 3L2 20h20z"/><path d="M12 10v4"/><path d="M12 17h.01"/></svg>')
TICK_ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" '
             'stroke-linejoin="round" aria-hidden="true"><path d="M5 12l5 5 9-10"/></svg>')


def home():
    strip = ''.join(f'<img src="/brand/icons/{n}.svg" alt="" width="34" height="34">' for n in WALL[:10])
    body = f'''
<section class="hero"><div class="wrap">
<div class="hero-text">
<h1>Free, open-source apps that stay <span class="mint">yours.</span></h1>
<p class="lede">No accounts, no ads and no tracking. Your things live on your phone, and on your own server at home if you want one.</p>
<div class="cta"><a class="btn" href="/download/">Get the apps on F-Droid</a><a class="btn ghost" href="{APPS_SITE}">Browse the apps</a></div>
<p class="fine get-fdroid">No F-Droid yet? <a href="{FDROID_APK}">Download F-Droid</a> first.</p>
</div>
<div class="wall-box" aria-hidden="true"><div class="wall">{wall()}</div></div>
</div></section>

<div class="wrap">
<section class="connect-band protect-band" aria-labelledby="band-protect">
<span class="plogo"><img src="/brand/plenty-protect.svg" alt="" width="84" height="84"></span>
<div class="txt">
<p class="eyebrow">Privacy Tools · For all Australians</p>
<h2 id="band-protect">Stay safe online</h2>
<p class="body">{PROTECT_LINE}</p>
</div>
<div class="cta"><a class="btn small" href="/protect/">Learn more</a><a class="btn ghost small" href="/protect/help/">I need help now</a></div>
</section>

<div class="doors">
<a class="door apps" href="{APPS_SITE}">
<div class="top-row"><img class="logo" src="/brand/plenty-apps.svg" alt="" width="64" height="64"><span class="chip beta">Beta</span></div>
<h2>Plenty Apps</h2>
<p class="tag">Everyday apps, one look.</p>
<p class="warn">{WARN_ICON}<span><b>Beta:</b> used every day, still being polished.</span></p>
<p class="body">Apps for the everyday things on your phone. They look and work the same, back up the same way, and can share one server at home. Take one or take them all.</p>
<span class="strip">{strip}</span>
<span class="go">See all {APP_COUNT} apps →</span>
</a>
<a class="door restock" href="/restock/">
<div class="top-row"><img class="logo" src="/brand/restock.svg" alt="" width="64" height="64"><span class="chip full">{TICK_ICON}Full release</span></div>
<h2>Restock</h2>
<p class="tag">Half price? Prove it.</p>
<p class="body">Watches Coles, Woolworths and Aldi, and tells you when a special is real, when to wait, and when to swap.</p>
<span class="go">See Restock →</span>
</a>
<a class="door joey" href="/little-joey/">
<div class="top-row"><img class="logo" src="/brand/little-joey.svg" alt="" width="64" height="64"><span class="chip beta">Beta</span></div>
<h2>Little Joey</h2>
<p class="tag">A baby tracker that stays with your family.</p>
<p class="body">Feeds, sleeps and nappies in a tap, made for 3am. Both parents see it live, and it never leaves the family.</p>
<span class="go">See Little Joey →</span>
</a>
<a class="door refuel" href="/refuel/">
<div class="top-row"><img class="logo" src="/brand/refuel.svg" alt="" width="64" height="64"><span class="chip beta">Beta</span></div>
<h2>Plenty Refuel</h2>
<p class="tag">Fuel prices and chargers near you.</p>
<p class="body">The cheapest fuel and the nearest chargers across Australia, straight from each state's own price scheme. Your location never leaves your phone.</p>
<span class="go">See Refuel →</span>
</a>
</div>
</div>

<section class="section"><div class="wrap">
<h2>What you can count on</h2>
<ul class="cards">
<li class="card"><div class="num">01</div><h3>Private by design</h3><p>No accounts, no ads, no analytics. What you put in stays on your phone, or on your own server.</p></li>
<li class="card"><div class="num">02</div><h3>Open source</h3><p>Every line is on GitHub under the GPL-3.0-or-later, so anyone can check what the apps do.</p></li>
<li class="card"><div class="num">03</div><h3>Secure</h3><p>Signed releases, locked backups and an encrypted link to your server.</p></li>
<li class="card"><div class="num">04</div><h3>Built to last</h3><p>The everyday things work offline. No company server to shut down, no subscription to lapse.</p></li>
</ul>
<p class="fine">How we make sure of it: <a href="/standard/">the Plenty Software Standard</a>.</p>
</div></section>

<div class="wrap section">
<section class="connect-band" aria-labelledby="band-connect">
<img src="/brand/icons/connect.svg" alt="" width="84" height="84">
<div class="txt">
<p class="eyebrow">Plenty Connect Server</p>
<h2 id="band-connect">Connecting your household and all your favourite apps</h2>
<p class="body">One small server at home keeps every phone in the house in step: Plenty Apps, Restock, Little Joey and Refuel. It runs on a NAS or any spare computer, so your family's things stay in your home, not in someone else's cloud.</p>
</div>
<div class="cta"><a class="btn small" href="{CONNECT}">See Plenty Connect</a><a class="btn ghost small" href="{CONNECT_GUIDE}">Set it up</a></div>
</section>
</div>
'''
    page('/', 'Plenty Software: free, open-source apps that stay yours',
         'Plenty Apps, Restock, Little Joey and Plenty Refuel: free, open-source apps with no accounts, ads or tracking. '
         'Your things stay on your phone, or your own server at home.', 'home', body)


# ---------------------------------------------------------------- Download
def repo_card(cls, name, sub, text, icon, key, qr):
    host, fp = REPOS[key]
    return f'''<div class="repo {cls}" id="repo-{key}">
<div class="head"><img src="{icon}" alt="" width="52" height="52"><div><h3>{name}</h3><p class="sub">{sub}</p></div></div>
<p class="body">{text}</p>
<div class="get"><img class="qr" src="{qr}" alt="QR code that adds the {name} repo to F-Droid" width="112" height="112">
<div class="acts"><a class="btn small {'green' if cls == 'apps' else 'gold' if cls == 'restock' else 'peach' if cls == 'joey' else 'sky' if cls == 'refuel' else 'yellow'}" href="#repo-{key}" data-fdroid="{intent(host, fp)}">Add to F-Droid</a><span>or scan the code</span></div></div>
<p class="url">https://{host}/repo?fingerprint={fp}</p>
</div>'''


def download():
    body = f'''
<section class="hero"><div class="wrap"><div class="hero-text">
<p class="eyebrow">Download</p>
<h1>Get the apps</h1>
<p class="lede">Every Plenty app comes through F-Droid, a free app store for open-source Android apps. Set it up once, add the apps you want, and updates turn up on their own after that.</p>
</div></div></section>

<div class="wrap">
<section class="fdroid-panel" aria-labelledby="step1">
<div class="txt">
<div class="step"><span class="stepno">1</span><h2 id="step1">Get F-Droid</h2></div>
<p>Most phones only come with Google Play, but it isn't the only app store. F-Droid has been around since 2010. It's run by volunteers and only carries free, open-source apps: no account to sign in to, no ads and no tracking.</p>
<p class="fine">When you open the download, your phone will ask whether your browser can install apps. Say yes. That's normal for any app that doesn't come from Google Play.</p>
<div class="cta"><a class="btn" href="{FDROID_APK}">Download F-Droid</a><a class="btn ghost" href="https://f-droid.org">Find out more at f-droid.org</a></div>
</div>
<ul class="whys">
<li><b>Free</b><span>Every app costs nothing.</span></li>
<li><b>Open source</b><span>Anyone can read the code.</span></li>
<li><b>No account</b><span>Nothing to sign in to.</span></li>
<li><b>Updates</b><span>New versions, in one tap.</span></li>
</ul>
</section>
</div>

<section class="section"><div class="wrap">
<div class="step"><span class="stepno">2</span><h2>Add the ones you want</h2></div>
<p class="intro">On your phone, tap <b>Add to F-Droid</b>. On a computer, scan the code with your phone's camera. You can also paste the address into F-Droid under Settings, Repositories, +.</p>
<div class="repos">
{repo_card('apps', 'Plenty Apps', f'{APP_COUNT} apps and Plenty Connect', 'Calls, calendar, notes, maps, music, Price Tracker and the rest of the family, all from one repo.', '/brand/plenty-apps.svg', 'apps', '/img/plenty-fdroid-qr.svg')}
{repo_card('restock', 'Restock', 'Groceries', 'Watches Coles, Woolworths and Aldi, and tells you when a special is real.', '/brand/restock.svg', 'restock', '/img/restock-fdroid-qr.svg')}
<div class="joey-strip" id="repo-tracker">
<img src="/brand/price-tracker.svg" alt="" width="52" height="52">
<div class="txt"><h3>Price Tracker has moved</h3><p>From version 0.21.0 Price Tracker is in the Plenty Apps repo above. Had it from its own repo? Add the Plenty Apps repo and it updates from there, keeping everything. Then you can remove the old Price Tracker repo from F-Droid.</p></div>
<a class="btn small yellow" href="{APPS_SITE}price-tracker/">See Price Tracker</a>
</div>
{repo_card('joey', 'Little Joey', 'Baby tracker · beta', 'Feeds, sleeps and nappies, shared live between parents, and simple at 3am.', '/brand/little-joey.svg', 'joey', '/img/little-joey-fdroid-qr.svg')}
{repo_card('refuel', 'Plenty Refuel', 'Fuel and chargers · Australia · beta', 'Fuel prices and chargers near you, straight from each state, with your location kept on your phone.', '/brand/refuel.svg', 'refuel', '/img/refuel-fdroid-qr.svg')}
</div>
</div></section>

<section class="section"><div class="wrap">
<div class="step"><span class="stepno">3</span><h2>Install, and that's it</h2></div>
<p class="intro">Search for the app in F-Droid and tap Install. F-Droid checks for new versions and lets you know when there's an update.</p>
<div class="cards two">
<div class="card"><h3>Rather install by hand?</h3><p>Every release is on GitHub too. F-Droid and GitHub have exactly the same files, signed with the same key, so you can switch between them any time.</p><p><a href="{GH}">Plenty Software on GitHub</a></p></div>
<div class="card"><h3>Setting up Plenty Connect?</h3><p>The server runs at home, on a NAS or a spare computer, with Docker. The phone side is the Plenty Connect app, which is in the Plenty Apps repo above.</p><p><a href="{CONNECT_GUIDE}">Set up Plenty Connect</a></p></div>
</div>
</div></section>

<section class="section"><div class="wrap">
<div class="alt-band">
<div class="txt"><h2>We don’t make every app</h2><p>Looking for privacy-friendly apps for the things we don’t make? See the apps we recommend for passwords, email, browsing and more, or search AlternativeTo for alternatives to almost any app.</p></div>
<div class="cta"><a class="btn" href="/protect/apps/">Apps we recommend</a><a class="btn ghost" href="https://alternativeto.net/">AlternativeTo ↗</a></div>
</div>
</div></section>
'''
    page('/download/', 'Download: Plenty Software', 'How to get every Plenty Software app through F-Droid: get F-Droid, '
         'add the repos you want, and install.', 'download', body)


# ---------------------------------------------------------------- About
PROJECTS = [
    ('Where the apps started', 'Several Plenty apps began as someone else’s app. We took their work, gave it the Plenty look and added what a household needs. The apps rebuilt in Rust keep what those apps did, written again, without their code.', [
        ('Fossify', 'GPL-3.0', 'https://github.com/FossifyOrg', 'Fossify Commons, the shared code under Mail and Maps, the two apps not yet rebuilt in Rust. Talk, Phone, Messages and Contacts began as Fossify Phone, Messages and Contacts, and Calendar, Gallery and Files as Fossify apps too; their Rust versions keep what those apps did, without their code.', ['Talk', 'Phone', 'Messages', 'Contacts', 'Mail', 'Maps', 'Calendar', 'Gallery', 'Files']),
        ('Thunderbird for Android and K-9 Mail', 'Apache-2.0', 'https://github.com/thunderbird/thunderbird-android', 'The whole email engine: accounts, folders, sending and the message list.', ['Mail']),
        ('CoMaps and Organic Maps', 'Apache-2.0', 'https://codeberg.org/comaps/comaps', 'The offline map engine, search and turn-by-turn directions.', ['Maps']),
        ('OpenStreetMap contributors', 'ODbL', 'https://www.openstreetmap.org/copyright', 'The map itself, drawn by volunteers all over the world.', ['Maps', 'Weather', 'Find', 'Refuel']),
    ]),
    ('Doing the hard work inside', 'Libraries that handle one tricky job very well, so we don’t have to reinvent it.', [
        ('Plenty Core', 'GPL-3.0', 'https://github.com/plentysoftware/plenty-core', 'Our own shared code in Rust: sync, the encrypted link, backups, storage and the Plenty look.', ['Every app rebuilt in Rust', 'Plenty Connect']),
        ('Slint', 'GPL-3.0', 'https://slint.dev', 'Draws the screens of every app rebuilt in Rust.', ['Every app rebuilt in Rust']),
        ('ocrs', 'MIT and Apache-2.0', 'https://github.com/robertknight/ocrs', 'Reads the words in a photo, on the phone.', ['Budget', 'Recipes', 'Camera', 'Files']),
        ('rxing', 'Apache-2.0', 'https://github.com/rxing-core/rxing', 'Reads and draws barcodes and QR codes (a Rust port of ZXing).', ['Wallet', 'Camera', 'Code Scanner']),
        ('Symphonia', 'MPL-2.0', 'https://github.com/pdeljanov/Symphonia', 'Reads every kind of music and sound file.', ['Music', 'Voice Recorder', 'Files']),
        ('whisper.cpp', 'MIT', 'https://github.com/ggml-org/whisper.cpp', 'Turns recordings and voicemail into words, on the phone.', ['Voice Recorder', 'Talk', 'Phone']),
        ('libreadability', 'MIT', 'https://crates.io/crates/libreadability', 'Finds the story on a web page, for a clean reader view.', ['Bookmarks', 'News']),
        ('MapLibre Native', 'BSD-2-Clause', 'https://maplibre.org', 'Draws the map, with tiles from OpenFreeMap or your own server.', ['Find', 'Refuel']),
        ('LocalSend', 'Apache-2.0', 'https://github.com/localsend/localsend', 'The open way of sending files to phones and computers nearby.', ['Files']),
    ]),
    ('Where the information comes from', 'Free services the apps ask, only when you use them, and the open data built into them.', [
        ('Open-Meteo', 'Free service', 'https://open-meteo.com', 'Forecasts from weather models around the world (Weather’s forecasts, unless you pick your own server), and the weather for your plants.', ['Weather', 'Plants']),
        ('Bureau of Meteorology', 'Australia', 'https://www.bom.gov.au', 'Weather warnings and the rain radar.', ['Weather']),
        ('Pl@ntNet, Wikipedia and GBIF', 'Free service', 'https://plantnet.org', 'Naming a plant from a photo, and what to know about it.', ['Plants']),
        ('MusicBrainz and LRCLIB', 'Free service', 'https://musicbrainz.org', 'Album details and song lyrics.', ['Music', 'Code Scanner']),
        ('Open Food Facts', 'ODbL', 'https://world.openfoodfacts.org', 'Food and product details from a barcode, with its sister databases for beauty, pet food and other products.', ['Health', 'Code Scanner']),
        ('Open Library', 'Free service', 'https://openlibrary.org', 'Book details from an ISBN.', ['Code Scanner']),
        ('Food Standards Australia New Zealand', 'CC BY 4.0', 'https://www.foodstandards.gov.au', 'The Australian Food Composition Database, kept inside the app.', ['Health']),
        ('Adult Compendium of Physical Activities', 'Research', 'https://pacompendium.com', 'How much energy a workout uses (2024 edition).', ['Health']),
        ('FuelCheck, FuelWatch and the other state price schemes', 'Open data', 'https://www.fuelcheck.nsw.gov.au', 'Fuel prices from Queensland, New South Wales, Western Australia (FuelWatch), South Australia and Victoria.', ['Refuel']),
        ('Open Charge Map', 'CC BY 4.0', 'https://openchargemap.org', 'Electric car chargers, with OpenStreetMap and the state lists.', ['Refuel']),
        ('Frankfurter', 'Free service', 'https://frankfurter.dev', 'Daily currency rates.', ['Calculator']),
    ]),
    ('Ideas we learned from', 'No code taken, but these apps showed us what good looks like.', [
        ('Catima and FossWallet', 'Ideas', 'https://catima.app', 'Loyalty cards and passes, done well.', ['Wallet']),
        ('Joplin and FUTO Notes', 'Ideas', 'https://joplinapp.org', 'Notes as plain files you own.', ['Notes']),
        ('Audile and SongRec', 'Ideas', 'https://github.com/marin-m/SongRec', 'Working out what song is playing.', ['Music']),
        ('Warracker', 'Ideas', 'https://github.com/sassanix/Warracker', 'Keeping warranties and receipts together.', ['Warranty']),
        ('Socket Weather', 'Ideas', 'https://github.com/chris-horner/SocketWeather', 'How to read the Bureau’s data.', ['Weather']),
        ('Actual Budget, Ivy Wallet and Cashew', 'Ideas', 'https://actualbudget.org', 'Budgets that don’t need a bank login.', ['Budget']),
        ('Barcode Scanner by Atharok', 'Ideas', 'https://gitlab.com/Atharok/BarcodeScanner', 'Every kind of code, read and explained clearly.', ['Code Scanner']),
        ('Feeder and Read You', 'Ideas', 'https://github.com/spacecowboy/Feeder', 'Feed readers that stay out of the way.', ['News']),
    ]),
]


def about():
    groups = []
    for title, line, items in PROJECTS:
        cards = ''.join(
            f'<a class="proj" href="{u}"><div class="row"><h3>{e(n)}</h3><span class="lic">{e(l)}</span></div>'
            f'<p>{e(w)}</p><div class="chips">{"".join(f"<span>{e(a)}</span>" for a in apps)}</div></a>'
            for n, l, u, w, apps in items)
        groups.append(f'<section class="section"><div class="wrap"><h2>{e(title)}</h2><p class="intro">{e(line)}</p>'
                      f'<div class="projects">{cards}</div></div></section>')
    body = f'''
<section class="hero about-hero"><div class="wrap">
<div class="text">
<p class="eyebrow">About</p>
<h1>Built in the open, with a lot of help.</h1>
<p class="lede">Plenty Software makes free, open-source apps for everyday life, and a small server so a household can share them. None of it would exist without the open-source projects below. Some gave us the app to start from, some do a hard job inside an app, and some we simply learned from.</p>
</div>
<div class="stats"><div><b>{APP_COUNT}</b><span>everyday apps</span></div><div><b>4</b><span>F-Droid repos</span></div><div><b>30+</b><span>projects we build on</span></div></div>
</div></section>
{''.join(groups)}

<section class="section" id="standard"><div class="wrap">
<h2>The Plenty Software Standard</h2>
<p class="intro">Everything we make follows one set of rules. It's what keeps the apps alike, private and plain to use. In short:</p>
<div class="standard">
<div class="card"><h3>What we're working towards</h3><p>Everyday apps that belong to the people who use them, and that a household can run for itself, for as long as it likes. Every decision is weighed against four things: uniformity, privacy and security, transparency and simplicity.</p></div>
<div class="card"><h3>Our promises</h3><ol><li>It works on your phone by itself.</li><li>Nothing leaves your phone unless you send it.</li><li>No ads, no analytics, no tracking.</li><li>You can always take your things with you.</li><li>It's all open source, and the code does what we say.</li></ol></div>
<div class="card"><h3>How it looks and reads</h3><p>One look and one Settings layout across the family, with the everyday things a tap away. Plain Australian English, no jargon and no error codes. Big text, high contrast, reduced motion and screen readers are built in, and we build towards WCAG 2.2 AA.</p></div>
</div>
</div></section>

<section class="section" id="logo"><div class="wrap">
<p class="eyebrow">About the logo</p>
<h2>A tree inside a shield</h2>
<p class="intro">The logo is kept deliberately simple. It has to read clearly as a small icon on a phone, and it has to say what Plenty is about without any words.</p>
<div class="logo-story">
<div class="mark">
<img src="/brand/plenty-apps-icon.svg" alt="The Plenty logo: a white tree on a green canopy, inside a navy shield" width="300" height="300">
<div class="swatches"><span><i class="sw navy"></i>Navy #0F1F3A</span><span><i class="sw green"></i>Green #0B6E4F</span><span><i class="sw gold"></i>Gold #F5C451</span></div>
</div>
<div class="logo-parts">
<div class="card"><h3>A tree drawn like a network</h3><p>Look closely and the tree is drawn as connections: one trunk, with branches that end in round points. That's how Plenty is put together. Every app grows from the same shared code, and a household's phones join back to one server of its own. Like a family tree, each branch goes its own way and stays attached.</p></div>
<div class="card"><h3>Rooted at home</h3><p>The trunk runs down into the shield and stops there. The apps keep your things on your phone and do their work there, so they don't stop working when a company changes its plans. When an app needs something from outside, like a forecast, a news feed or this week's shop prices, it asks only for that, and it tells you where it asks.</p></div>
<div class="card"><h3>The shield comes first</h3><p>The shield isn't a badge stuck on the side. It's the outline of the whole mark, and everything else sits inside it. That's the order things are built in: privacy and security set the boundary, and the features fit within it.</p></div>
<div class="card"><h3>Navy, green and a touch of gold</h3><p>Navy for the shield, and green for the canopy, which ends in a soft, uneven edge like a treeline. A white edge keeps the shield clear on the navy tile. Gold is kept for the extra piece each part of the family adds, like Plenty Connect's server or the keyhole in Privacy Tools. The rounded corners and even line weights match the app icons, so it sits naturally beside them.</p></div>
</div>
</div>
<div class="logo-family"><figure><img src="/brand/plenty-apps-icon.svg" alt="" width="96" height="96"><figcaption><b>Plenty Software</b>The shield on its own.</figcaption></figure><figure><img src="/brand/plenty-apps.svg" alt="" width="96" height="96"><figcaption><b>Plenty Apps</b>The shield in a wall of apps.</figcaption></figure><figure><img src="/brand/icons/connect.svg" alt="" width="96" height="96"><figcaption><b>Plenty Connect</b>Kept in sync, with a server at home.</figcaption></figure><figure><img src="/brand/plenty-protect.svg" alt="" width="96" height="96"><figcaption><b>Privacy Tools</b>The shield, locked.</figcaption></figure></div>
<div class="std-band">
<p>The logo is the standard in one picture: connected apps, kept at home, inside a promise to keep your things private.</p>
<a class="btn big" href="/standard/">Read the Plenty Software Standard</a>
</div>
</div></section>


<section class="section"><div class="wrap">
<div class="band">
<div class="txt"><h2>Giving back</h2><p>Every Plenty app is free software under the GPL-3.0-or-later, so anything we add is free for others to use in turn. Each app's About page names the projects it uses, with their licences.</p></div>
<div class="cta"><a class="btn" href="{GH}">Plenty Software on GitHub</a><a class="btn ghost" href="mailto:support@plentysoftware.org">support@plentysoftware.org</a></div>
</div>
</div></section>
'''
    page('/about/', 'About Plenty Software', 'Plenty Software makes free, open-source apps for everyday life. The '
         'open-source projects it builds on, and the Plenty Software Standard.', 'about', body)


def standard():
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'standard.md')
    lines = open(src).read().splitlines()
    out, inlist = [], None
    def close():
        nonlocal inlist
        if inlist:
            out.append(f'</{inlist}>')
            inlist = None
    import re
    def inline(t):
        t = e(t)
        t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
        return t.replace('support@plentysoftware.org', '<a href="mailto:support@plentysoftware.org">support@plentysoftware.org</a>')
    for ln in lines:
        if ln.startswith('# '):
            continue
        if ln.startswith('## '):
            close(); out.append(f'<h2>{e(ln[3:])}</h2>')
        elif re.match(r'^\d+\. ', ln):
            if inlist != 'ol':
                close(); out.append('<ol>'); inlist = 'ol'
            out.append(f'<li>{inline(ln.split(". ", 1)[1])}</li>')
        elif ln.startswith('- '):
            if inlist != 'ul':
                close(); out.append('<ul>'); inlist = 'ul'
            out.append(f'<li>{inline(ln[2:])}</li>')
        elif ln.strip():
            close(); out.append(f'<p>{inline(ln)}</p>')
        else:
            close()
    close()
    body = f'''
<section class="section"><div class="wrap narrow prose">
<p class="eyebrow">About</p>
<h1>The Plenty Software Standard</h1>
{''.join(out)}
<p class="fine">Last updated 20 December 2026. <a href="/about/">Back to About</a>.</p>
</div></section>
'''
    page('/standard/', 'The Plenty Software Standard', 'The rules everything Plenty Software makes follows: the goals, '
         'the promises, how the apps look and read, and how they are made and released.', 'about', body)


# ---------------------------------------------------------------- Plenty Refuel
def refuel():
    body = f'''
<section class="page-hero refuel"><div class="wrap">
<div class="text">
<img class="logo" src="/brand/refuel.svg" alt="Plenty Refuel logo" width="96" height="96">
<p><span class="status">Beta · 0.22.0 · Australia only</span></p>
<h1>Plenty Refuel</h1>
<p class="tagline">Fuel prices and chargers near you, across Australia.</p>
<p class="lede">The cheapest and closest fuel for your car, and electric car chargers, straight from each state's official price scheme and open charger maps. It works on its own, and your location never leaves your phone.</p>
<div class="cta"><a class="btn sky" href="/download/#repo-refuel" data-fdroid="{intent(*REPOS['refuel'])}">Get it on F-Droid</a><a class="btn ghost" href="{GH}/plenty-refuel/releases">GitHub</a><a class="btn ghost" href="https://apps.obtainium.imranr.dev/redirect?r=obtainium://add/{GH}/plenty-refuel">Obtainium</a></div>
<p class="fine">Free and open source, by Plenty Software. For Android. No F-Droid yet? <a href="{FDROID_APK}">Download F-Droid</a> first.</p>
</div>
</div></section>

<section class="section"><div class="wrap">
<h2>What's in it</h2>
<ul class="cards">
<li class="card"><h3>Map and Nearby</h3><p>The cheapest and closest stations for your car's fuel. Live prices where the state gives them; Victoria's are yesterday's and say so; WA's tomorrow prices come as a notification.</p></li>
<li class="card"><h3>Your fuels</h3><p>U91, U95, U98, E10, E85, Diesel, Premium diesel and LPG. Star the ones you use and the rest sit under Other.</p></li>
<li class="card"><h3>Charging</h3><p>Chargers from OpenStreetMap, Open Charge Map and the government lists, and a charge calculator for time and cost.</p></li>
<li class="card"><h3>Saved and alerts</h3><p>Saved stations and places, and an alert when a price drops under yours.</p></li>
<li class="card"><h3>Trends and fill-ups</h3><p>Price trends near you, and a fill-up log for each car with discounts, L/100 km (or kWh/100 km) and cost per km.</p></li>
<li class="card"><h3>Home and Work</h3><p>From your location, the map's centre or a search on the phone. Two widgets (Cheapest nearby, Saved stations) and three shortcuts.</p></li>
<li class="card"><h3>Your data</h3><p>A backup a day (the newest 7, in a folder you pick if you like), fill-ups as CSV both ways, and moving everything to a new phone.</p></li>
<li class="card"><h3>Sync, if you like</h3><p>Through your own <a href="{CONNECT}">Plenty Connect</a> server (0.34.0 or newer), which can also hold the state keys and fetch prices once for the whole household, or straight to another phone.</p></li>
</ul>
</div></section>

<section class="section"><div class="wrap">
<div class="cards two">
<div class="card"><h3>Fuel data by state</h3><p>Western Australia needs no key. Queensland, New South Wales (with the ACT and Tasmania), South Australia and Victoria each give a key from their own price scheme (free, or a nominal dollar or so in Queensland and South Australia). <b>Settings › Fuel data</b> in the app shows the steps for your state. Put the key on your phone, or have whoever runs your Plenty Connect server add it once for the household.</p></div>
<div class="card"><h3>Private</h3><p>No ads, no account, no analytics, no tracking. Price and charger requests ask only for a whole state or a wide square of the map, never where you are. Your keys stay on your phone, or on your own server.</p></div>
</div>
<p class="fine">Fuel prices: the State of Queensland, the NSW Government (FuelCheck), FuelWatch (Western Australia), the State of South Australia, and the State of Victoria through the Service Victoria Platform (CC BY 4.0). Chargers: OpenStreetMap contributors (ODbL), Open Charge Map (CC BY 4.0) and the state governments' lists. The map: MapLibre Native and OpenFreeMap. Refuel isn't connected to, or endorsed by, any state government or fuel company. 0.22.0 is a beta that passed every automatic check but hasn't yet had its hands-on check on a real phone. <a href="{GH}/plenty-refuel">Source and help on GitHub</a>.</p>
</div></section>
'''
    page('/refuel/', 'Plenty Refuel: fuel prices and chargers near you',
         'Plenty Refuel by Plenty Software: the cheapest fuel and the nearest chargers across Australia, straight from '
         'each state, with your location kept on your phone. Beta on F-Droid and GitHub.', 'refuel', body, 'refuel')


# ---------------------------------------------------------------- Little Joey
def joey():
    body = f'''
<section class="page-hero joey"><div class="wrap">
<div class="text">
<img class="logo" src="/brand/little-joey.svg" alt="Little Joey logo" width="96" height="96">
<p><span class="status">Beta · 0.22.0</span></p>
<h1>Little Joey</h1>
<p class="tagline">A baby tracker that stays with your family.</p>
<p class="lede">Feeds, sleeps and nappies in a tap, made for 3am with a baby in one arm. Two parents see each other's entries as they happen, and none of it goes to anyone else's cloud.</p>
<div class="cta"><a class="btn peach" href="/download/#repo-joey" data-fdroid="{intent(*REPOS['joey'])}">Get it on F-Droid</a><a class="btn ghost" href="{GH}/little-joey/releases">GitHub</a><a class="btn ghost" href="https://apps.obtainium.imranr.dev/redirect?r=obtainium://add/{GH}/little-joey">Obtainium</a></div>
<p class="fine">Free and open source, by Plenty Software. For Android. No F-Droid yet? <a href="{FDROID_APK}">Download F-Droid</a> first.</p>
</div>
<div class="shots">
<div class="phone s"><img src="/img/little-joey/today.webp" alt="Little Joey's Today screen: a sleep running, and big Feed, Sleep and Nappy buttons with how long ago each was" width="540" height="1169"></div>
<div class="phone m"><img src="/img/little-joey/night.webp" alt="The night look in warm amber, with a big feed timer" width="540" height="1169"></div>
</div>
</div></section>

<section class="section"><div class="wrap">
<ul class="cards">
<li class="card"><h3 class="tint">Simple at 3am</h3><p>Feed, Sleep and Nappy are one tap from Today. Big buttons, one hand, and a warm night look with no white or blue light.</p></li>
<li class="card"><h3 class="tint">Two parents, live</h3><p>One logs a feed and the other phone shows it moments later. Either parent can stop a timer the other started.</p></li>
<li class="card"><h3 class="tint">Before and after birth</h3><p>Contractions, kicks and the hospital bag first. Then tap "Bub's here!" and everything carries across.</p></li>
<li class="card"><h3 class="tint">Private</h3><p>No account, no ads, no tracking and no AI. Your baby's records stay on your phones, or your own server at home.</p></li>
</ul>
</div></section>

<section class="section"><div class="wrap split">
<div class="txt">
<h2>See the day at a glance</h2>
<p>A timeline of every feed, sleep and nappy, with who logged each one, and Last 24 hours at a glance. Trends show your own numbers over time.</p>
<p>When the child health nurse asks how things are going, a clean PDF report has the totals and a day-by-day table.</p>
</div>
<div class="shots">
<div class="phone xs"><img src="/img/little-joey/feed.webp" alt="The breastfeed timer with big Left and Right circles" width="540" height="1169" loading="lazy"></div>
<div class="phone xs"><img src="/img/little-joey/timeline.webp" alt="The timeline, with a 24-hour strip and who logged each entry" width="540" height="1169" loading="lazy"></div>
<div class="phone xs"><img src="/img/little-joey/trends.webp" alt="Trends: a sleep chart and the sleep pattern map" width="540" height="1169" loading="lazy"></div>
</div>
</div></section>

<section class="section"><div class="wrap">
<h2>What's in it</h2>
<p class="intro">The first beta covers the everyday and much more. Any tracker you don't need can be switched off, and it disappears everywhere.</p>
<div class="lists">
<div class="card"><p class="eyebrow label-tint">In 0.22.0</p><ul>
<li>Breastfeed timer that remembers the last side</li><li>Bottles: formula, expressed, mixed or donor, in mL</li>
<li>Sleep timer and Awake for</li><li>Nappies in one tap, with colour and rash if you want</li>
<li>Pump timer, tummy time, bath, temperatures and medicines given</li><li>Twins and siblings, with Feeding both</li>
<li>Lock-screen timer, a widget, Quick Settings tiles and NFC stickers</li><li>Contractions, kicks and the due date</li>
<li>Solids, the milk stash and formula stock</li><li>Growth with the WHO line, vaccines and visits</li>
<li>Moments with photos, the baby book and a monthly photo card</li><li>Grandparents and daycare, with their own access</li>
<li>Routines and white noise, teething and potty</li><li>Backups, CSV, Baby Buddy both ways, and a PDF for the nurse or GP</li></ul></div>
<div class="card later"><p class="eyebrow label-tint">We're working on it</p><ul>
<li>Home Assistant: nursery temperature and night-feed lamps</li><li>Wear OS watch app</li>
<li>Imports from other trackers</li></ul></div>
</div>
</div></section>

<section class="section"><div class="wrap">
<div class="cards two">
<div class="card blue"><h3>Three ways to share</h3><p><b>Just this phone</b> works with nothing else. <b>Phone to phone</b> keeps two parents in step over your own Wi-Fi. <b>Plenty Connect</b> is there for households that run one (0.32.0 or newer), with Log only for daycare, and adds Home Assistant later on.</p></div>
<div class="card"><h3>Records, not advice</h3><p>Little Joey writes things down and shows them back to you. It never gives medical advice or works out doses. Where it matters, it links to Healthdirect, Red Nose, ASCIA and PANDA.</p></div>
</div>
</div></section>
'''
    page('/little-joey/', 'Little Joey: a baby tracker that stays with your family',
         'Little Joey by Plenty Software: feeds, sleeps and nappies in a tap, two parents in step, and nothing on anyone '
         'else’s cloud. Beta on F-Droid and GitHub.', 'joey', body, 'joey')


# ---------------------------------------------------------------- Restock and Price Tracker
def restock():
    host, fp = REPOS['restock']
    body = f'''
<section class="page-hero restock"><div class="wrap">
<div class="text">
<img class="logo" src="/brand/restock.svg" alt="Restock logo" width="96" height="96">
<h1>Restock</h1>
<p class="tagline">Half price? Prove it.</p>
<p class="lede">A free, open-source app for Android, iPhone and iPad that watches prices at Coles, Woolworths and Aldi, and tells you when a special is real, when to wait, and when to swap.</p>
<div class="cta"><a class="btn gold" href="/download/#repo-restock" data-fdroid="{intent(host, fp)}">Get it on F-Droid</a><a class="btn ghost" href="{GH}/Restock">GitHub</a></div>
<p class="fine">No F-Droid yet? <a href="{FDROID_APK}">Download F-Droid</a> first.</p>
</div>
</div></section>

<section class="showcase"><div class="wrap">
<img src="/img/restock-showcase.webp" alt="Restock's Home screen and shopping list on a phone, and the Restock server's web page on a computer" width="1600" height="800" loading="lazy">
</div></section>

<section class="section"><div class="wrap">
<h2>What it tells you</h2>
<p class="intro">A yellow ticket doesn't tell you whether the price is actually low. Restock keeps the price history of the things you buy, at the shops you use, and answers one question in plain words: is this special worth it?</p>
<ul class="labels">
<li><b class="l-great">Great deal</b><p>30% or more below its usual price.</p></li>
<li><b class="l-special">On special</b><p>15% or more below its usual price.</p></li>
<li><b class="l-small">Small saving</b><p>Any drop below its usual price, even 5 cents.</p></li>
<li><b class="l-wait">Wait for a better sale</b><p>It's been cheaper lately and usually comes back down.</p></li>
<li><b class="l-fake">Fake sale</b><p>Marked as a special at its usual price.</p></li>
<li><b class="l-swap">Swap and save</b><p>Something you'd happily buy instead is cheaper per 100 g, litre or item.</p></li>
</ul>
</div></section>

<section class="section"><div class="wrap">
<h2>What's in it</h2>
<ul class="cards">
<li class="card"><h3>Your shops, your items</h3><p>Coles, Woolworths and Aldi, with the products you actually buy at each one, and your own branch's prices.</p></li>
<li class="card"><h3>Shop around, or one shop</h3><p>Your list puts each thing at its cheapest shop, or finds the one shop that has everything when the savings are small.</p></li>
<li class="card"><h3>Scan to add</h3><p>A barcode scanner built in, with Open Food Facts, and Scan several to fill your list from the cupboard.</p></li>
<li class="card"><h3>Price history</h3><p>A chart for every product at every shop, how often it goes on special, and when the next special is likely.</p></li>
<li class="card"><h3>Your household</h3><p>Up to 6 phones share one pantry and list straight over your Wi-Fi, with no server needed.</p></li>
<li class="card"><h3>Your own server</h3><p>Optional. Already running Plenty Connect? Restock is built into it. Or run a Restock server on a NAS, mini PC or Raspberry Pi, or in Home Assistant.</p></li>
<li class="card"><h3>Recall alerts</h3><p>Once a day, the official Australian recall lists are checked against what you have.</p></li>
<li class="card"><h3>Works without Google</h3><p>No Google Play services, so it runs on GrapheneOS, CalyxOS, /e/OS and other de-Googled phones.</p></li>
</ul>
<p class="fine">Also: loyalty and gift cards, receipts read on the phone, widgets, backups you can lock with a password, spreadsheets, true-black dark mode and a full set of accessibility settings. <a href="{GH}/Restock#highlights">Every feature</a>.</p>
</div></section>

<section class="section"><div class="wrap narrow">
<p class="quote"><b>Local first. Works without signal.</b> Your list, pantry and prices live on your phone, not in a cloud. In a shopping centre with no reception, your list still opens straight away.</p>
</div></section>

<section class="section"><div class="wrap">
<div class="cards two">
<div class="card"><h3>Android</h3><p>Restock has its own F-Droid repo, which keeps it up to date. <a href="/download/#repo-restock">Add it to F-Droid</a>. Every release is on <a href="{GH}/Restock/releases">GitHub</a> too.</p></div>
<div class="card"><h3>iPhone and iPad</h3><p>The iPhone and iPad app is installed from a computer for now. The App Store and Google Play are on the way. <a href="{GH}/Restock#iphone-and-ipad">How to install it on iPhone</a>.</p></div>
<div class="card"><h3>Your own Restock server</h3><p>Your household syncs around the clock, at home and away. It keeps your history and runs your Home Assistant shopping list, even with every phone closed. <a href="{GH}/restock-server">Set up a Restock server</a>.</p></div>
</div>
<p class="fine">Restock is made in Australia, for Australian shoppers. It isn't connected to, or endorsed by, Coles, Woolworths or Aldi. <a href="{GH}/Restock/blob/main/PRIVACY.md">Restock's privacy policy</a>.</p>
</div></section>
'''
    page('/restock/', 'Restock: is that special worth it?', 'Restock watches prices at Coles, Woolworths and Aldi, and '
         'tells you when a special is real, when to wait, and when to swap. Free and open source.', 'restock', body)


def tracker():
    """Price Tracker moved into Plenty Apps with 0.21.0 (16 Dec 2026): the old page sends people there."""
    to = 'https://plentysoftware.org/apps/price-tracker/'
    os.makedirs(os.path.join(ROOT, 'price-tracker'), exist_ok=True)
    with open(os.path.join(ROOT, 'price-tracker', 'index.html'), 'w') as f:
        f.write(f'''<!doctype html>
<html lang="en-AU"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Price Tracker has moved to Plenty Apps</title>
<meta name="robots" content="noindex"><link rel="canonical" href="{to}">
<meta http-equiv="refresh" content="0; url={to}"></head>
<body><p>Price Tracker is now one of the Plenty Apps: <a href="{to}">plentysoftware.org/apps/price-tracker/</a>.</p></body></html>
''')


def privacy():
    body = f'''
<section class="section"><div class="wrap narrow prose">
<h1>Privacy</h1>
<p class="lede">The short version: this website doesn't track you, and neither do the apps.</p>
<h2>This website</h2>
<ul>
<li>No cookies, no analytics, no ads, no trackers and no outside scripts.</li>
<li>Every picture, font and file comes from plentysoftware.org itself. The page doesn't contact any other website until you tap a link.</li>
<li>The Accessibility options you choose are kept in your own browser, on that device. They're never sent anywhere.</li>
<li>The site is hosted on Cloudflare. Like any web host, Cloudflare handles your IP address and browser details to deliver the page and protect it from attacks. We don't use these to identify you, and we don't add any tracking on top.</li>
<li>Links to GitHub and F-Droid take you to those services, under their own privacy policies.</li>
</ul>
<h2>Our F-Droid repos</h2>
<p>The Plenty Apps F-Droid repo is served by GitHub Pages, which sees your IP address when your app store checks for updates. The Restock, Little Joey and Plenty Refuel repos are served the same way. Like this website, they pass through Cloudflare on the way. We add no tracking to them.</p>
<h2>The apps</h2>
<p>Each app has its own privacy policy, and the same promises: no accounts, no ads, no tracking, and nothing about you sent to the people who make it, unless you choose to send it (feedback, for example).</p>
<p>Plenty Connect and the Restock server are servers you or your household run. What your phones sync goes to your server, and nowhere else. Nobody at Plenty Software can see it.</p>
<p>On Plenty Connect, the people who run your server (its admins) can download a copy of your data. Each download is logged. The link between phone and server is encrypted, and so is the data on the server's disk. Locked notes, locked folders and locked backups are sealed on your phone, so the server can't open them.</p>
<ul>
<li><a href="/apps/privacy/">Plenty Apps privacy policy</a></li>
<li><a href="{GH}/Restock/blob/main/PRIVACY.md">Restock privacy policy</a></li>
<li><a href="{GH}/plenty-price-tracker#privacy">Price Tracker privacy</a></li>
<li><a href="{GH}/.github/blob/main/SECURITY.md">Reporting a security problem</a>; each app's own SECURITY.md on GitHub says how it keeps its promises</li>
<li><a href="/standard/">The Plenty Software Standard</a>, the promises every app keeps</li>
</ul>
<h2>Email</h2>
<p>If you email <a href="mailto:support@plentysoftware.org">support@plentysoftware.org</a>, we use your message only to reply to you. We never share it or add you to a mailing list. When you use Send feedback in a Plenty app, the app's version, your phone's model and its Android version go in only if you tick the box, and the email shows exactly what's added before you send it.</p>
<h2>Questions</h2>
<p>Email <a href="mailto:support@plentysoftware.org">support@plentysoftware.org</a>. To report a security problem, see <a href="/.well-known/security.txt">security.txt</a>.</p>
<p class="fine">Last updated 20 December 2026.</p>
</div></section>
'''
    page('/privacy/', 'Privacy: Plenty Software', 'This website doesn’t track you, and neither do the apps.', 'privacy', body)


def not_found():
    body = f'''
<section class="hero"><div class="wrap"><div class="hero-text">
<h1>Page not found</h1>
<p class="lede">That page isn't here. It may have moved.</p>
<div class="cta"><a class="btn" href="/">Home</a><a class="btn ghost" href="{APPS_SITE}">Plenty Apps</a><a class="btn ghost" href="/download/">Download</a></div>
</div></div></section>
'''
    page('/404', 'Page not found: Plenty Software', 'That page isn’t here.', '', body)


# ---------------------------------------------------------------- Protect
# Plain-English privacy and security help for Australians. Keep the words simple: most readers have never
# thought about this before. Only link to official or Australian sources, and re-check every phone number,
# link and fact before changing them (see CHECKED).
CHECKED = 'December 2026'
PROTECT_LOGO = '<img src="/brand/plenty-protect.svg" alt="" width="{0}" height="{0}">'
SHIELD = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
          'stroke-linejoin="round" aria-hidden="true"><path d="M12 3l7 3v5c0 5-3.5 8.5-7 10-3.5-1.5-7-5-7-10V6z"/>'
          '<path d="M9 12l2 2 4-4"/></svg>')
HOTLINE = '<a class="big-num" href="tel:1300292371">1300 CYBER1</a>'
IDCARE = '<a class="big-num" href="tel:1800595160">1800 595 160</a>'
IDCARE_HOURS = 'Weekdays 7am to 7pm AEST (8am to 8pm in Sydney, Melbourne and Canberra during daylight saving)'
TAGLINE = 'Most of us were never taught how. Here’s how, in plain English.'
L = {
    'reportcyber': 'https://www.cyber.gov.au/report',
    'scamwatch': 'https://www.scamwatch.gov.au/',
    'esafety': 'https://www.esafety.gov.au/',
    'esafety_report': 'https://www.esafety.gov.au/report',
    'esafety_guide': 'https://www.esafety.gov.au/key-topics/esafety-guide',
    'acma': 'https://www.acma.gov.au/',
    'acma_sms': 'https://www.acma.gov.au/articles/2024-09/scam-alert-5-most-common-sms-impersonation-scams',
    'ato_scams': 'https://www.ato.gov.au/General/Online-services/Identity-security-and-scams/Scam-alerts/',
    'cyber_wifi': 'https://www.cyber.gov.au/protect-yourself/staying-secure-online/secure-your-wifi-and-router',
    'beconnected': 'https://beconnected.esafety.gov.au/',
    'esafety_seniors': 'https://www.esafety.gov.au/seniors',
    'esafety_parents_age': 'https://www.esafety.gov.au/parents/social-media-age-restrictions',
    'esafety_getready': 'https://www.esafety.gov.au/parents/social-media-age-restrictions/get-ready-guide',
    'dnc': 'https://www.donotcall.gov.au/',
    'oaic': 'https://www.oaic.gov.au/',
    'oaic_complain': 'https://www.oaic.gov.au/privacy/privacy-complaints',
    'accc_loyalty': 'https://www.accc.gov.au/consumers/advertising-and-promotions/customer-loyalty-schemes',
    'hibp': 'https://haveibeenpwned.com/',
    'jdm': 'https://justdeleteme.xyz/',
    'takeout': 'https://takeout.google.com/',
    'equifax': 'https://www.equifax.com.au/',
    'experian_ban': 'https://www.experian.com.au/consumer/request-a-ban',
    'abn': 'https://abr.business.gov.au/',
    'moneysmart': 'https://moneysmart.gov.au/',
    'acsc': 'https://www.cyber.gov.au/',
    'idcare': 'https://www.idcare.org/',
    'lifeline': 'https://www.lifeline.org.au/',
    'ssd': 'https://ssd.eff.org/',
    'pg': 'https://www.privacyguides.org/',
    'techlore': 'https://techlore.tech/',
    'choice': 'https://www.choice.com.au/',
    'troy': 'https://www.troyhunt.com/',
    'itnews': 'https://www.itnews.com.au/',
    'cyberdaily': 'https://www.cyberdaily.au/',
    'bleeping': 'https://www.bleepingcomputer.com/',
    'krebs': 'https://krebsonsecurity.com/',
    'risky': 'https://risky.biz/',
    'efa': 'https://efa.org.au/',
    'drw': 'https://digitalrightswatch.org.au/',
    '2fa': 'https://2fa.directory/',
    'telstra': 'https://www.telstra.com.au/cyber-security-and-safety/scams/fraud-prevention',
    'optus': 'https://www.optus.com.au/',
    'vodafone': 'https://www.vodafone.com.au/',
    'applepay_privacy': 'https://www.apple.com/au/legal/privacy/data/en/apple-pay/',
    'gpay_privacy': 'https://payments.google.com/payments/apis-secure/get_legal_document?ldi=350762',
    'stripe_link': 'https://support.stripe.com/questions/link-faq',
    'shop_pay': 'https://help.shopify.com/manual/payments/shop-pay',
    'click_to_pay': 'https://www.mastercard.com/au/en/personal/ways-to-pay/click-to-pay.html',
    'paypal_privacy': 'https://www.paypal.com/au/legalhub/paypal/privacy-full',
    # Social media: each platform's own privacy help, and eSafety's guide to it
    'fb_help': 'https://www.facebook.com/help/325807937506242/',
    'es_fb': 'https://www.esafety.gov.au/key-issues/esafety-guide/facebook',
    'es_messenger': 'https://www.esafety.gov.au/key-topics/esafety-guide/facebook-messenger',
    'ig_help': 'https://help.instagram.com/196883487377501',
    'es_ig': 'https://www.esafety.gov.au/key-topics/esafety-guide/instagram',
    'snap_help': 'https://support.snapchat.com/en-GB/a/privacy-settings2',
    'es_snap': 'https://www.esafety.gov.au/key-topics/esafety-guide/snapchat',
    'tt_help': 'https://www.tiktok.com/safety/en/tools-and-guides/privacy-and-security-on-tiktok',
    'es_tt': 'https://www.esafety.gov.au/key-topics/esafety-guide/tiktok',
    'yt_help': 'https://support.google.com/youtube/topic/2803240',
    'x_help': 'https://help.twitter.com/en/safety-and-security/how-to-make-twitter-private-and-public',
    'wa_help': 'https://www.whatsapp.com/security',
    'es_wa': 'https://www.esafety.gov.au/key-topics/esafety-guide/whatsapp',
    'li_help': 'https://www.linkedin.com/help/linkedin/answer/66',
    'es_li': 'https://www.esafety.gov.au/key-topics/esafety-guide/linkedin',
}

# Recommended apps: shown the same way everywhere (logo, name, line, web address, Our pick).
APPS = {
    'bitwarden': ('Bitwarden', 'bitwarden.svg', 'https://bitwarden.com/', 'bitwarden.com',
                  'Free password manager for your phone, computer and browser. Open source, and you can even run it on your own server.'),
    'protonpass': ('Proton Pass', 'proton-pass.svg', 'https://proton.me/pass', 'proton.me/pass',
                   'Password manager from Proton, the Swiss privacy company. Free plan, open source, and it can make email aliases too.'),
    'keepassxc': ('KeePassXC', 'keepassxc.svg', 'https://keepassxc.org/', 'keepassxc.org',
                  'Keeps your passwords in one locked file on your computer, with nothing online. Doesn’t sync between devices by itself, so it’s not for most people.'),
    'ente': ('Ente Auth', 'ente-auth.png', 'https://ente.io/auth', 'ente.io/auth',
             'Free, open-source authenticator app. Backs up your codes, locked so only you can read them, on every device.'),
    'protonauth': ('Proton Authenticator', 'proton-authenticator.png', 'https://proton.me/authenticator', 'proton.me/authenticator',
                   'Free, open-source authenticator from Proton. Works without a Proton account, with backups if you sign in.'),
    'bwauth': ('Bitwarden Authenticator', 'bitwarden.svg', 'https://bitwarden.com/products/authenticator/', 'bitwarden.com',
               'Free, open-source authenticator from the Bitwarden team. No account needed.'),
    'simplelogin': ('SimpleLogin', 'simplelogin.svg', 'https://simplelogin.io/', 'simplelogin.io',
                    'Make a different email address for every shop, all landing in your normal inbox. Free plan.'),
    'addy': ('addy.io', 'addy.svg', 'https://addy.io/', 'addy.io',
             'Another trusted alias service with a free plan. Pick whichever you find easier.'),
    'signal': ('Signal', 'signal.svg', 'https://signal.org/', 'signal.org',
               'Free private messages and calls. Nobody, not even Signal, can read them. The easiest one to get your family on.'),
    'simplex': ('SimpleX Chat', 'simplex.png', 'https://simplex.chat/', 'simplex.chat',
                'Private messages with no phone number or username at all. A step further than Signal, for the more privacy-minded.'),
    'briar': ('Briar', 'briar.svg', 'https://briarproject.org/', 'briarproject.org',
              'Messages that can travel over Bluetooth or Wi-Fi when the internet is down. Android only.'),
    'protonmail': ('Proton Mail', 'proton-mail.svg', 'https://proton.me/mail', 'proton.me/mail',
                   'Encrypted email from Switzerland, with a free plan. Pairs with SimpleLogin, which Proton owns.'),
    'tuta': ('Tuta', 'tuta.png', 'https://tuta.com/', 'tuta.com',
             'Encrypted email from Germany, with a free plan. Open source.'),
    'fastmail': ('Fastmail', 'fastmail.svg', 'https://www.fastmail.com/', 'fastmail.com',
                 'Paid email with no ads, made in Melbourne. Not end-to-end encrypted like the other two, but fast, private and easy to move to.'),
    'brave': ('Brave', 'brave.png', 'https://brave.com/', 'brave.com',
              'A web browser that blocks ads and trackers out of the box. Feels just like Chrome, on phone and computer.'),
    'firefox': ('Firefox', 'firefox.svg', 'https://www.mozilla.org/firefox/', 'mozilla.org/firefox',
                'Open-source browser from a non-profit. Add a blocker below and turn on strict tracking protection.'),
    'adguard': ('AdGuard', 'adguard.svg', 'https://adguard.com/', 'adguard.com',
                'Blocks ads, trackers and scam sites in your browser. The browser extension is free and open source.'),
    'ublock': ('uBlock Origin', 'ublock.png', 'https://github.com/gorhill/uBlock', 'github.com/gorhill/uBlock',
               'Free, open-source blocker trusted for years. Works fully in Firefox; Chrome only allows a cut-down version.'),
    'bravesearch': ('Brave Search', 'brave.png', 'https://search.brave.com/', 'search.brave.com',
                    'Private search that runs its own index, instead of renting results from Google or Bing.'),
    'ddg': ('DuckDuckGo', 'duckduckgo.png', 'https://duckduckgo.com/', 'duckduckgo.com',
            'Private search that doesn’t build a profile of you. Many results come from Bing.'),
    'protonvpn': ('Proton VPN', 'proton-vpn.svg', 'https://protonvpn.com/', 'protonvpn.com',
                  'Swiss VPN with a genuinely free plan and no data limit. The easiest start.'),
    'windscribe': ('Windscribe', 'windscribe.png', 'https://windscribe.com/', 'windscribe.com',
                   'VPN with a free plan (with a monthly data limit) and cheap paid plans.'),
    'ivpn': ('IVPN', 'ivpn.png', 'https://www.ivpn.net/', 'ivpn.net',
             'Paid VPN that doesn’t need your email to sign up. Open source apps.'),
    'mullvad': ('Mullvad VPN', 'mullvad.svg', 'https://mullvad.net/', 'mullvad.net',
                'Paid VPN with one flat price and no email needed. You can even pay in cash.'),
    'protondrive': ('Proton Drive', 'proton-drive.svg', 'https://proton.me/drive', 'proton.me/drive',
                    'Encrypted cloud storage for files and photos, with a free plan. Only you can open your files.'),
    'cryptomator': ('Cryptomator', 'cryptomator.png', 'https://cryptomator.org/', 'cryptomator.org',
                    'Locks your files before they go into Google Drive, OneDrive or Dropbox, so those companies can’t read them. Free on computers.'),
    'fdroid': ('F-Droid', 'fdroid.png', 'https://f-droid.org/', 'f-droid.org',
               'Free app store for Android with only open-source apps. No account, no ads. It’s how you get our apps.'),
    'optery': ('Optery', None, 'https://www.optery.com/', 'optery.com',
               'Paid service that asks data brokers to remove your details, including Australian broker sites. Has a free scan.'),
    'adguarddns': ('AdGuard DNS', 'adguard.svg', 'https://adguard-dns.io/', 'adguard-dns.io',
                   'Free DNS that blocks ads, trackers and known scam sites for your whole phone or home.'),
    'quad9': ('Quad9', 'quad9.svg', 'https://www.quad9.net/', 'quad9.net',
              'Free DNS from a Swiss non-profit that blocks known scam and malware sites. Doesn’t block ads.'),
    'alternativeto': ('AlternativeTo', 'alternativeto.svg', 'https://alternativeto.net/', 'alternativeto.net',
                      'Search for any app and find alternatives. Run by its community, so check what you pick.'),
}
PICKS = {'bitwarden', 'ente', 'signal', 'protonmail', 'brave', 'bravesearch', 'protonvpn', 'protondrive', 'fdroid'}


def app_row(key, pick=None):
    name, logo, url, domain, text = APPS[key]
    is_pick = key in PICKS if pick is None else pick
    badge = '<span class="pick">Our pick</span>' if is_pick else ''
    pic = (f'<img src="/img/apps/{logo}" alt="" width="48" height="48">' if logo
           else f'<span class="tile" aria-hidden="true">{e(name[0])}</span>')
    return (f'<a class="approw" href="{url}">{pic}'
            f'<span class="txt"><b>{e(name)}{badge}</b><span>{e(text)}</span></span>'
            f'<span class="site">{e(domain)} ↗</span></a>')


def app_rows(*keys):
    return '<div class="approws">' + ''.join(app_row(k) for k in keys) + '</div>'


def a(key, text):
    return f'<a href="{L[key]}">{text}</a>'


def more(*links):
    """A 'Find out more' line: pairs of (key, text)."""
    return '<p class="more"><b>Find out more:</b> ' + ' · '.join(a(k, t) for k, t in links) + '</p>'


DOS = [
    ('passwords', 'Use a password manager', 'One app remembers every password, so each account gets its own.'),
    ('two-factor', 'Turn on two-step sign-in', 'A password alone won’t get anyone into your accounts.'),
    ('updates', 'Keep your phone, computer and apps updated', 'Updates fix the holes criminals already know about.'),
    ('online-payments', 'Use a separate card for online shopping', 'If it’s stolen, your pay and bills are safe.'),
    ('email-aliases', 'Sign up with email aliases', 'Give each shop its own address, not your real one.'),
    ('less-online', 'Shrink your online footprint', 'Delete old accounts and skip rewards programs.'),
    ('social-media', 'Lock down your social media', 'Stop strangers piecing your life together.'),
]
GUIDES = [
    ('scammed', 'I’ve been scammed: what now', 'What to do in the first hour, and who to tell.'),
    ('data-breach', 'A company leaked my details', 'What matters after a data breach, and what to do.'),
    ('sim-swap', 'Lock your phone number', 'Stop someone moving your number to their phone.'),
    ('your-rights', 'Your privacy rights in Australia', 'What companies must do, and how to complain.'),
    ('spot-a-scam', 'How to spot a scam', 'The scams Australians get most, and the warning signs.'),
    ('home-wifi', 'Secure your home Wi-Fi', 'Lock down the box that connects your whole house.'),
    ('older-family', 'Helping older family members', 'A checklist to sit down and do together.'),
    ('kids-online', 'Kids and teens online', 'The under-16 social media rules, and what still matters.'),
]
OTHER = [('apps', 'Recommended apps', '')]
NEXT = '<span class="go">Read more →</span>'
CHECKED_NOTE = (f'<p class="fine checked">Checked {CHECKED}. Services change, so if something’s out of date, tell us at '
                '<a href="mailto:support@plentysoftware.org">support@plentysoftware.org</a>. This is general information, '
                'not legal or financial advice.</p>')


PT_NAV = [('', 'Overview'), ('help/', 'Help now'), ('start/', 'Do these now'), ('guides/', 'If something goes wrong'),
          ('apps/', 'Recommended apps'), ('contacts/', 'Who to contact'), ('learn/', 'Learn more')]
SECTION_OF = {s: 'start/' for s, _, _ in DOS}
SECTION_OF.update({s: 'guides/' for s, _, _ in GUIDES})
SECTION_OF['apps'] = 'apps/'


def subnav(current):
    links = ''.join(f'<a href="/protect/{h}"{" aria-current=\"page\"" if h == current else ""}>{e(t)}</a>'
                    for h, t in PT_NAV)
    return (f'<nav class="subnav" aria-label="Privacy Tools"><div class="wrap">'
            f'<a class="sn-title" href="/protect/">{PROTECT_LOGO.format(24)}Privacy Tools</a><div class="sn-links">{links}</div></div></nav>')


URGENT_SIDE = (f'<div class="card urgent"><h3>Something wrong right now?</h3><p>Scammed or hacked: Australian Cyber '
               f'Security Hotline, 24/7</p>{HOTLINE}<p>ID stolen: IDCARE, free, weekdays</p>{IDCARE}'
               f'<p><a href="/protect/help/">More help →</a></p></div>')


def gpage(slug, title, lede, body, desc, related=()):
    links = ''.join(f'<li><a href="/protect/{s}/">{e(t)} →</a></li>' for s, t, _ in DOS + GUIDES + OTHER if s in related)
    side = f'<div class="card"><h3>Read next</h3><ul class="next">{links}</ul></div>' if links else ''
    sec = SECTION_OF.get(slug, '')
    sec_name = dict(PT_NAV).get(sec, 'Overview')
    crumb = (f'<a href="/protect/">Privacy Tools</a> › <a href="/protect/{sec}">{e(sec_name)}</a> › {e(title)}'
             if sec and sec != 'apps/' else f'<a href="/protect/">Privacy Tools</a> › {e(title)}')
    html_ = f'''{subnav(sec)}
<section class="ghero"><div class="wrap">
<p class="crumbs">{crumb}</p>
<h1>{e(title)}</h1>
<p class="lede">{lede}</p>
</div></section>
<div class="wrap gwrap">
<article class="gmain prose">{body}
{CHECKED_NOTE}
</article>
<aside class="gside">
{URGENT_SIDE}
{side}
</aside>
</div>
'''
    page(f'/protect/{slug}/', f'{title}: Privacy Tools', desc, 'protect', html_)


def spage(slug, title, lede, body, desc):
    """A Privacy Tools section page: full width, with the section bar."""
    html_ = f'''{subnav(slug)}
<section class="ghero"><div class="wrap">
<p class="crumbs"><a href="/protect/">Privacy Tools</a> › {e(title)}</p>
<h1>{e(title)}</h1>
<p class="lede">{lede}</p>
</div></section>
<div class="wrap spage">{body}
{CHECKED_NOTE}
</div>
'''
    page(f'/protect/{slug}', f'{title}: Privacy Tools', desc, 'protect', html_)


def steps(items):
    return '<ol class="gsteps">' + ''.join(f'<li><h3>{t}</h3><p>{b}</p></li>' for t, b in items) + '</ol>'


def webbtn(key, text):
    return f'<a class="webbtn" href="{L[key]}">{text} ↗</a>'


DO_MORE = {
    'passwords': 'Reusing passwords is how one leak turns into ten hacked accounts. A password manager fixes that for good, and you only remember one password.',
    'two-factor': 'Even if a criminal gets your password, they still can’t get in without the code on your phone. It takes a minute per account.',
    'updates': 'Most hacks use holes that were fixed months ago. Turn on automatic updates once and you rarely have to think about it.',
    'online-payments': 'Shops get hacked. Keep your pay, bills and savings away from the card you type into websites.',
    'email-aliases': 'Every shop gets its own address. When one leaks or sells it, switch that one off and the spam stops.',
    'less-online': 'Every account and rewards card is another copy of your details waiting to leak. Have fewer of them.',
    'social-media': 'Strangers can work out where you live, work and holiday from what you post. Lock it down.',
}
GUIDE_MORE = {
    'scammed': 'Stop the money, lock your accounts, protect your identity, and report it. Six steps, in order.',
    'data-breach': 'Find out what was taken, watch for the scams that follow, and what to do if ID or card details were in it.',
    'sim-swap': 'How criminals steal your phone number to get your text codes, the signs, and how to lock it with your phone company.',
    'your-rights': 'What the Privacy Act covers, what you can ask a company for, and how to complain to the OAIC.',
    'spot-a-scam': 'Fake parcel, toll, myGov and bank texts, Marketplace PayID scams, “your computer has a virus” calls, romance and investment scams.',
    'home-wifi': 'Change the passwords, turn on updates, and give visitors and smart gadgets their own guest network.',
    'older-family': 'Updates, passwords, a family code word, and the free Be Connected courses. Do it together over a cuppa.',
    'kids-online': 'What changed on 10 December 2025, which apps are affected, and how to keep kids safe on the ones they still use.',
}


def protect_home():
    tiles = [
        ('help/', 'Help now', 'Something wrong right now? Who to call first, with phone numbers and websites.', True),
        ('start/', 'Do these now', 'Seven things to do over a weekend, before anything goes wrong.', False),
        ('guides/', 'If something goes wrong', 'Step-by-step guides: spotting scams, after a scam or breach, home Wi-Fi, older family, kids online and more.', False),
        ('apps/', 'Recommended apps', 'Free, trustworthy apps for passwords, email, browsing, messaging and more.', False),
        ('contacts/', 'Who to contact', 'Official Australian services for reporting, your rights and your credit.', False),
        ('learn/', 'Learn more', 'Free guides and courses worth your time.', False),
    ]
    tiles_html = ''.join(f'<a class="card linkcard{" hot" if hot else ""}" href="/protect/{h}"><h3>{e(t)}</h3><p>{e(d)}</p>{NEXT}</a>'
                         for h, t, d, hot in tiles)
    body = f'''{subnav('')}
<section class="hero"><div class="wrap ptop">
<div class="hero-text">
<span class="plogo big">{PROTECT_LOGO.format(96)}</span>
<p class="eyebrow">Privacy Tools · For all Australians</p>
<h1>Stay safe online</h1>
<p class="tagline-p">{TAGLINE}</p>
<p class="lede">{PROTECT_LINE}</p>
</div>
</div></section>

<div class="wrap">
<section class="help urgent-strip" aria-labelledby="help-h">
<div class="txt"><h2 id="help-h">{WARN_ICON}Something wrong right now?</h2>
<p class="sub">Scammed or hacked: <a href="tel:1300292371"><b>1300 CYBER1</b></a> (24/7) · ID stolen: <a href="tel:1800595160"><b>1800 595 160</b></a> · In danger: <b>000</b></p></div>
<a class="btn red" href="/protect/help/">Get help now</a>
</section>

<section class="section"><h2>Where do you want to start?</h2>
<div class="cards tiles3">{tiles_html}</div>
</section>

<section class="section"><h2>Do these now</h2>
<p class="intro">The seven things that stop most of what goes wrong for most people.</p>
<div class="dos">{''.join(f'<a class="do" href="/protect/{s}/"><span class="n">{i}</span><span><b>{e(t)}</b><span>{e(d)}</span></span></a>' for i, (s, t, d) in enumerate(DOS, 1))}</div>
</section>
{CHECKED_NOTE}
</div>
'''
    page('/protect/', 'Privacy Tools: stay safe online, from Plenty Software',
         'Plain-English privacy and security help for all Australians: where to start, who to call, where to report, '
         'and what to do after a data breach, scam or hack.', 'protect', body)

    spage('help/', 'Something wrong right now?', 'Do these first. You can read the guides once you’re safe.', f'''
<section class="help" aria-label="Who to call">
<div class="help-grid">
<div class="hcard"><h3>Money gone, or you gave out bank or card details</h3><p>Call your bank straight away. Only use the number on the back of your card, in your bank’s own app, or on its official website.</p><p><b>Never</b> use a number or link from a phone call, text or email, even if it looks real.</p></div>
<div class="hcard"><h3>Scammed, hacked, or something just feels wrong</h3><p>Call the Australian Cyber Security Hotline. They’ll tell you what to do next.</p>{HOTLINE}<p class="small">1300 292 371 · free · 24 hours, 7 days</p>{webbtn('acsc', 'cyber.gov.au')}</div>
<div class="hcard"><h3>Someone has your licence, passport, Medicare or other ID details</h3><p>Call IDCARE. They’ll make a plan with you, for free.</p>{IDCARE}<p class="small">{IDCARE_HOURS}</p>{webbtn('idcare', 'idcare.org')}</div>
<div class="hcard"><h3>Ban your credit file</h3><p>If your ID details got out, a ban stops anyone getting a loan or credit card in your name. It’s free and lasts 21 days, and you can make it longer. Ask both.</p><div class="btnrow">{webbtn('experian_ban', 'Experian')}{webbtn('equifax', 'Equifax')}</div></div>
<div class="hcard"><h3>Someone is sharing, or threatening to share, images of you</h3><p>Report it to the eSafety Commissioner. They can help get it taken down.</p>{webbtn('esafety_report', 'esafety.gov.au/report')}</div>
<div class="hcard"><h3>In danger right now?</h3><p>Call <b>000</b>.</p><p>Struggling after a scam? Lifeline is there any time on <a href="tel:131114">13 11 14</a>.</p>{webbtn('lifeline', 'lifeline.org.au')}</div>
</div>
</section>
<section class="section"><h2>What scammers say</h2>
<p class="intro">If you hear any of these, it’s a scam. Hang up, and call back on a number you’ve found yourself.</p>
<div class="cards grid2">
<div class="card"><ul class="plain">
<li>“Your account’s been hacked. Move your money to a safe account.”</li>
<li>“Read me the code we just texted you.”</li>
<li>“Your computer has a virus. Let me connect to fix it.”</li>
<li>“Pay with gift cards, crypto or a bank transfer.”</li></ul></div>
<div class="card"><ul class="plain">
<li>“You’re owed a refund. Just pay a small fee first.”</li>
<li>“Act now or you’ll be fined, cut off or arrested.”</li>
<li>“Hi Mum, I’ve got a new number. Can you help me pay a bill?”</li>
<li>“Don’t tell your bank. They’ll only slow it down.”</li></ul></div>
</div>
<p class="more"><b>More:</b> <a href="/protect/spot-a-scam/">how to spot a scam</a></p>
</section>
<section class="section"><h2>Once you’re safe</h2>
<div class="cards">{''.join(f'<a class="card linkcard" href="/protect/{s}/"><h3>{e(t)}</h3><p>{e(GUIDE_MORE[s])}</p>{NEXT}</a>' for s, t, _ in GUIDES)}</div>
<p class="more"><b>Report it:</b> <a href="/protect/contacts/">who to contact</a></p>
</section>
''', 'Who to call first if you’ve been scammed or hacked, your ID was stolen, or images of you are being shared. Australian numbers and websites.')

    spage('start/', 'Do these now, before anything goes wrong',
          'Most people don’t think about this until it’s too late. Do these once, over a weekend, and you’re safer than most. Each one has an easy how-to.', f'''
<div class="dos big">{''.join(f'<a class="do" href="/protect/{s}/"><span class="n">{i}</span><span><b>{e(t)}</b><span>{e(DO_MORE[s])}</span><span class="go">Show me how →</span></span></a>' for i, (s, t, _) in enumerate(DOS, 1))}</div>
<p class="more"><b>The apps that help:</b> <a href="/protect/apps/">recommended apps</a></p>
''', 'Seven things every Australian should do to stay safe online: passwords, two-step sign-in, updates, cards, email aliases, footprint and social media.')

    spage('guides/', 'If something goes wrong', 'Step-by-step guides, in plain English. Something happening right now? <a href="/protect/help/">Get help first</a>.', f'''
<div class="cards grid2">{''.join(f'<a class="card linkcard" href="/protect/{s}/"><h3>{e(t)}</h3><p>{e(GUIDE_MORE[s])}</p>{NEXT}</a>' for s, t, _ in GUIDES)}</div>
''', 'Plain-English guides for Australians: what to do after a scam, a data breach or a stolen phone number, and your privacy rights.')

    def item(key, name, where, text):
        return f'<li><a href="{L[key]}">{name}</a> <span class="where">{where}</span><p>{text}</p></li>'
    spage('contacts/', 'Who to contact', 'Official, free Australian services.', f'''
<div class="cards grid2">
<div class="card"><h3>Report it</h3><ul class="links">
{item('reportcyber', 'ReportCyber', 'cyber.gov.au', 'Report online crime to police: hacking, online fraud, threats.')}
{item('scamwatch', 'Scamwatch', 'scamwatch.gov.au', 'Report a scam so others get warned, and see the latest scams.')}
{item('esafety_report', 'eSafety Commissioner', 'esafety.gov.au', 'Image-based abuse, cyberbullying and other online harm.')}
{item('acma', 'ACMA', 'acma.gov.au', 'Complain about spam texts, emails and calls.')}
{item('dnc', 'Do Not Call Register', 'donotcall.gov.au', 'Stop most telemarketing calls to your number. Free.')}
</ul></div>
<div class="card"><h3>Your details and your rights</h3><ul class="links">
{item('oaic', 'OAIC', 'oaic.gov.au', 'The privacy watchdog: complaints, your rights, and data breach notices.')}
{item('hibp', 'Have I Been Pwned', 'haveibeenpwned.com', 'Check if your email was in a data breach, and get told about the next one. Run by an Australian.')}
{item('jdm', 'JustDeleteMe', 'justdeleteme.xyz', 'How to delete your account on most websites.')}
{item('takeout', 'Google Takeout', 'takeout.google.com', 'See everything Google keeps on you. Facebook and Instagram have the same, under Accounts Centre in Settings.')}
</ul></div>
<div class="card"><h3>Protect your credit</h3><ul class="links">
{item('experian_ban', 'Experian', 'experian.com.au', 'Ban your credit file, or get a free copy of your credit report. Experian now includes the old illion files.')}
{item('equifax', 'Equifax', 'equifax.com.au', 'Ban your credit file, or get a free copy of your credit report.')}
</ul></div>
<div class="card"><h3>Check before you pay</h3><ul class="links">
{item('abn', 'ABN Lookup', 'abr.business.gov.au', 'Check a business is real before you send money.')}
{item('moneysmart', 'Moneysmart', 'moneysmart.gov.au', 'Check an investment offer, and learn the signs of money scams.')}
{item('acsc', 'ACSC alerts', 'cyber.gov.au', 'Free emails from the government when there’s a threat you need to act on.')}
</ul></div>
</div>
''', 'Official Australian services to report scams and cybercrime, complain about privacy, protect your credit and check a business.')

    spage('learn/', 'Learn more', 'Free guides and courses worth your time.', f'''
<div class="cards grid2">
<div class="card"><h3>Guides and courses</h3><ul class="links">
{item('acsc', 'cyber.gov.au', 'Australian Signals Directorate', 'The government’s own guides to staying secure, in plain English.')}
{item('esafety_guide', 'The eSafety Guide', 'esafety.gov.au', 'Privacy settings and reporting for every common app, game and site.')}
{item('ssd', 'Surveillance Self-Defense', 'ssd.eff.org', 'Clear guides from the Electronic Frontier Foundation.')}
{item('techlore', 'Techlore', 'techlore.tech', 'Videos, and the free Go Incognito course.')}
{item('choice', 'CHOICE', 'choice.com.au', 'Australia’s consumer group, on privacy and scams.')}
</ul></div>
</div>
''', 'Free guides and courses on privacy and security worth your time, starting with Australian ones.')


EGGS = '''<h2>Don’t keep all your eggs in one basket</h2>
<p>Keep your two-step codes in a <b>different app, from a different company</b>, to your password manager. For example: Bitwarden for passwords, and Ente Auth or Proton Authenticator for codes.</p>
<p>Some password managers can hold your codes too, and that’s still far better than no codes at all. But if one company ever has a problem, it can’t expose both your passwords and your codes at once.</p>
<p>Your <b>email account</b> matters most, because it can reset every other password. Give it its own long password and the strongest two-step sign-in it offers.</p>'''


def protect_pages():
    protect_home()

    gpage('apps', 'Recommended apps',
          'Free and trustworthy apps we recommend, in plain English. Nobody pays us to list them, and we don’t earn '
          'anything if you sign up. Where we have a favourite, it says “Our pick”.',
          f'''
<h2>Passwords</h2>
<p>One app remembers every password, so every account gets its own. <a href="/protect/passwords/">How to use a password manager</a>.</p>
{app_rows('bitwarden', 'protonpass', 'keepassxc')}
<div class="group-note"><p><b>Bitwarden and email aliases:</b> Bitwarden doesn’t make aliases itself, but link it to SimpleLogin or addy.io and it can make a new alias for you every time you sign up somewhere.</p></div>
<h2>Two-step codes</h2>
<p>An app that makes the 6-digit codes for two-step sign-in. <a href="/protect/two-factor/">How two-step sign-in works</a>.</p>
{app_rows('ente', 'protonauth', 'bwauth')}
<div class="group-note"><p><b>Don’t keep all your eggs in one basket.</b> Keep your codes in a different app, from a different company, to your password manager. For example: Bitwarden for passwords, Ente Auth for codes.</p></div>
<h2>Email</h2>
<p>Your email can reset every other account, so it matters most. These don’t read your mail to sell you ads.</p>
{app_rows('protonmail', 'tuta', 'fastmail')}
<h2>Email aliases</h2>
<p>A different email address for every shop, all landing in your normal inbox. <a href="/protect/email-aliases/">How email aliases work</a>.</p>
{app_rows('simplelogin', 'addy')}
<div class="group-note"><p>Using Proton Pass or Proton Mail? They can make aliases too, so you may not need a separate one.</p></div>
<h2>Messages and calls</h2>
<p>For chatting with family and friends without a social media company reading along. Start with Signal: it’s the easiest to get everyone on. <a href="/protect/social-media/">More about social media</a>.</p>
{app_rows('signal', 'simplex', 'briar')}
<h2>Web browsers</h2>
<p>Your browser sees everything you do online. These block tracking instead of profiting from it.</p>
{app_rows('brave', 'firefox')}
<h2>Ad and tracker blockers</h2>
<p>Add one to your browser to stop ads, trackers and many scam pages. Brave already has this built in.</p>
{app_rows('adguard', 'ublock')}
<h2>Search engines</h2>
<p>Search without building a profile of everything you look up. Set one as the default in your browser.</p>
{app_rows('bravesearch', 'ddg')}
<h2>VPNs</h2>
<p>A VPN hides what you do online from your internet provider and from public Wi-Fi, and hides where you are from websites.</p>
{app_rows('protonvpn', 'windscribe', 'ivpn', 'mullvad')}
<div class="group-note"><p><b>What a VPN won’t do:</b> it doesn’t make you anonymous, and it can’t stop tracking by sites you’re signed in to, like Facebook or Google.</p><p><b>Avoid other free VPNs.</b> Many make their money from your data, which is the opposite of the point.</p></div>
<h2>Cloud storage</h2>
<p>Somewhere to keep your files and photos that the storage company can’t look through.</p>
{app_rows('protondrive', 'cryptomator')}
<h2>App stores</h2>
<p>An Android app store for open-source apps, with no account and no ads. <a href="/download/">How to get F-Droid</a>.</p>
{app_rows('fdroid')}
<h2>Removing your details from data brokers</h2>
<p>Data brokers collect and sell people’s names, addresses, phone numbers and more. You can ask each one to remove you, or pay a service to do it for you.</p>
{app_rows('optery')}
<h2>DNS: for the more technical</h2>
<p>DNS is the internet’s phone book. It turns a website’s name into the address your device connects to. By default your internet provider does this, so it can see every site you visit. These free alternatives also block known scam and malware sites. Set one on your phone (Android: Settings, then Private DNS) or on your home router.</p>
{app_rows('adguarddns', 'quad9')}
<h2>Find more apps</h2>
<p>Looking for something we haven’t listed?</p>
{app_rows('alternativeto')}
''', 'The free, privacy-friendly apps we recommend: passwords, two-step codes, email, messaging, browsers, blockers, search, VPNs, cloud storage and more.',
          ('passwords', 'two-factor', 'email-aliases'))

    gpage('passwords', 'Use a password manager',
          'A password manager is an app that remembers all your passwords for you. Every account gets its own long, '
          'random password, and you only have to remember one.',
          f'''
<h2>Why it matters</h2>
<p>Websites get hacked all the time. When they do, criminals take the email addresses and passwords and try them on banks, email and shopping sites. If you use the same password everywhere, one leak can open everything.</p>
<p>Nobody can remember 100 different passwords. A password manager does it for you.</p>
<h2>How it works</h2>
{steps([
    ('Install it', 'Put the app on your phone, and add it to your computer’s web browser.'),
    ('Make one strong main password', 'This is the only one you need to remember. Make it long: four or five random words strung together works well, like <i>paddock kettle orbit lemon</i> (but not that one). Write it on paper and keep it somewhere safe at home if you’re worried you’ll forget it.'),
    ('Let it save your logins', 'Sign in to your accounts as normal, and it offers to save each one. Next time, it fills them in for you.'),
    ('Change your most important passwords first', 'Start with your email, then your bank, myGov, and any shopping site with your card saved. Let the app make a new random password for each.'),
    ('Do the rest bit by bit', 'Each time you sign in somewhere, swap the old password for a new one from the app.'),
])}
<h2>What we recommend</h2>
{app_rows('bitwarden', 'protonpass', 'keepassxc')}
<h2>Good to know</h2>
<ul><li>Your browser’s built-in password saving is better than nothing, but a password manager works across every browser and device.</li>
<li>Turn on <a href="/protect/two-factor/">two-step sign-in</a> for the password manager itself, using a code app from a different company.</li></ul>
<h2>Moving your passwords out of your browser</h2>
<p>If Chrome, Safari or Firefox has been saving your passwords, you can bring them all across. Export them from the browser, use the import option in the password manager’s settings, then delete the exported file straight away and turn off password saving in the browser.</p>
<h2>Common mistakes</h2>
<ul><li>Using the same password with a small change, like <i>Footy2025</i> then <i>Footy2026</i>. Criminals try those first.</li>
<li>Keeping your main password in your notes app or an email to yourself.</li>
<li>Sending passwords by text or email. Most password managers can share them safely instead.</li></ul>
<h2>If you forget your main password</h2>
<p>A good password manager can’t get it back for you. That’s what keeps your passwords safe from everyone else, the company included. So write your main password on paper, keep it somewhere safe at home, and tell someone you trust where it is.</p>
{more(('acsc', 'cyber.gov.au: passphrases and password managers'))}
''', 'How a password manager keeps you safe, and the free ones we recommend.', ('two-factor', 'apps'))

    gpage('two-factor', 'Turn on two-step sign-in',
          'Two-step sign-in (also called two-factor or 2FA) means your password alone isn’t enough to get into your '
          'account. You also need a code that only you have.',
          f'''
<h2>Why it matters</h2>
<p>Even if a criminal gets your password, they still can’t get in without the second step. It’s one of the best things you can do, and it takes a minute per account.</p>
<h2>Not all codes are equal</h2>
<ul class="levels">
<li><span class="lvl weak">Weakest</span><div><b>Text message codes</b><p>Better than nothing. But criminals can steal your phone number (a <a href="/protect/sim-swap/">SIM swap</a>) and get your codes.</p></div></li>
<li><span class="lvl weak">Weak</span><div><b>Email codes</b><p>If someone gets into your email, they get these codes too.</p></div></li>
<li><span class="lvl strong">Strong</span><div><b>An authenticator app</b><p>The app on your phone makes a new 6-digit code every 30 seconds. Nobody can intercept it. <b>Use this wherever you can.</b></p></div></li>
<li><span class="lvl strong">Strongest</span><div><b>Passkeys and security keys</b><p>Some sites let you sign in with your fingerprint or face instead of a password and code. If a site offers a passkey, it’s a great choice.</p></div></li>
</ul>
<h2>How to set it up</h2>
{steps([
    ('Install an authenticator app', 'We recommend Ente Auth (below).'),
    ('Open the account’s security settings', 'On the website or app, look in Settings for <i>Security</i>, then something like <i>Two-step verification</i>, <i>Two-factor authentication</i>, <i>2FA</i> or <i>Authenticator app</i>.'),
    ('Scan the QR code', 'The site shows a square code. In the authenticator app, tap + and point your camera at it.'),
    ('Type in the code', 'Enter the 6-digit code the app shows, to prove it worked.'),
    ('Save the backup codes', 'Most sites give you a few spare codes. Keep them in your password manager or on paper at home, in case you lose your phone.'),
    ('Start with the important ones', 'Your email first (it can reset every other password), then your bank, myGov, your password manager and social media.'),
])}
<p>Not sure if a site has it? {a('2fa', '2fa.directory')} lists which sites offer two-step sign-in.</p>
<h2>What we recommend</h2>
{app_rows('ente', 'protonauth', 'bwauth')}
{EGGS}
<h2>Common mistakes</h2>
<ul><li><b>Giving your code to someone who calls.</b> No real bank, government department or company will ever ring and ask for it. That’s always a scam.</li>
<li><b>Tapping “Yes, it’s me” on a sign-in request you didn’t start.</b> If your phone asks whether you’re signing in and you’re not, tap No and change that password.</li>
<li><b>Not saving the backup codes.</b> Without them, a lost phone can lock you out for good.</li></ul>
<h2>myGov</h2>
<p>myGov lets you sign in with a passkey or Digital ID instead of a password and text code. Both are safer against fake myGov pages. Set one up in your myGov sign-in settings.</p>
<h2>If you lose your phone</h2>
<ul><li>Sign in with one of your saved backup codes, then set two-step sign-in up again on your new phone.</li>
<li>If your authenticator app backs up (Ente Auth and Proton Authenticator both can), sign in to it on the new phone and your codes come back.</li></ul>
{more(('acsc', 'cyber.gov.au: turn on multi-factor authentication'))}
''', 'What two-step sign-in is, why text codes are the weakest, and the free authenticator apps we recommend.',
          ('passwords', 'sim-swap', 'apps'))

    gpage('updates', 'Keep your phone, computer and apps updated',
          'Updates fix security holes that criminals already know about. Turn on automatic updates once and you’ll '
          'rarely have to think about it.',
          f'''
<h2>Android phones</h2>
<ul><li><b>The phone:</b> Settings, then System, then Software update (on Samsung: Settings, then Software update). Names change a little between brands.</li>
<li><b>Apps:</b> open the Play Store, tap your picture in the top corner, then Manage apps and device, then Update all.</li>
<li><b>Automatic app updates:</b> Play Store, your picture, Settings, Network preferences, Auto-update apps.</li></ul>
<h2>iPhone and iPad</h2>
<ul><li><b>The phone:</b> Settings, then General, then Software Update. Turn on Automatic Updates.</li>
<li><b>Apps:</b> Settings, then App Store, and turn on App Updates.</li></ul>
<h2>Windows</h2>
<ul><li>Start, then Settings, then Windows Update, then Check for updates.</li>
<li>Windows 10 stopped getting regular free security updates in October 2025. If your computer still runs it, move to Windows 11 if it can, or get advice before using it for banking.</li></ul>
<h2>Mac</h2>
<ul><li>Apple menu, then System Settings, then General, then Software Update. Turn on automatic updates there too.</li></ul>
<h2>Linux</h2>
<ul><li>Open your Software or Update Manager app and install what it offers. On Ubuntu, Mint or Debian you can also run <code>sudo apt update && sudo apt upgrade</code>.</li></ul>
<h2>Good to know</h2>
<ul><li>Your web browser updates itself when you close it and open it again. Don’t leave it open for weeks.</li>
<li>If your phone no longer gets updates, it’s time to think about a new one, especially if you bank on it.</li>
<li>Only update from the app store or the phone’s own settings. A pop-up on a website saying you need an update is a scam.</li></ul>
<h2>Don’t forget the other gadgets</h2>
<p>Your Wi-Fi router, smart TV, security cameras, video doorbell and smart speakers all need updates too, and they’re easy to forget. Turn on automatic updates in each one’s app or settings. For the router, see <a href="/protect/home-wifi/">secure your home Wi-Fi</a>.</p>
<h2>Common mistakes</h2>
<ul><li>Tapping “Remind me later” for weeks. Update overnight while you’re asleep instead.</li>
<li>Keeping an old phone or tablet that no longer gets updates and still using it for banking or email.</li>
<li>Downloading apps from links in texts or emails. Only use the official app store.</li></ul>
{more(('acsc', 'cyber.gov.au: update your devices'))}
''', 'How to keep Android, iPhone, Windows, Mac and Linux up to date, step by step.', ('passwords', 'two-factor'))

    gpage('online-payments', 'Use a separate card for online shopping',
          'Don’t shop online with the card your pay goes into. Use a card with little or no money on it, or one '
          'that hides your real card number from the shop.',
          f'''
<h2>Why it matters</h2>
<p>Shops get hacked, and card details get stolen. If that happens to the card your pay, bills and savings run through, it can be a mess to sort out. If it happens to a card with nothing on it, there’s nothing to take.</p>
<h2>Option 1: a spare card, kept empty</h2>
{steps([
    ('Open a second account with its own card', 'Most Australian banks let you do this in their app, usually for free. Many give you a digital card straight away.'),
    ('Keep it empty', 'Leave no money on it, and use it only for online shopping.'),
    ('Top it up when you buy', 'Move just enough across from your main account in your banking app, then pay.'),
    ('If it’s ever stolen', 'Lock or cancel it in your banking app. Your main account was never exposed.'),
])}
<h2>Option 2: your bank’s virtual or single-use cards</h2>
<p>Some Australian banks can make a separate card number in their app just for online shopping. Some are single-use: they stop working after one purchase, so a stolen number is useless. Look in your banking app for “virtual card”, or ask your bank.</p>
<p>Your bank already sees your spending, so this doesn’t hand your details to anyone new.</p>
<h2>Option 3: Apple Pay or Google Pay at the checkout</h2>
<p>Where a shop offers them, Apple Pay and Google Pay pay with a stand-in number instead of your real card number. Set them up in your phone’s wallet app.</p>
<p>But Apple and Google then keep a record of your purchases too. Google’s own notice says it collects the date, time and amount of each payment, and the shop’s location and description, and can get information about you from other companies. Read their privacy statements: {a('applepay_privacy', 'Apple Pay and privacy')} · {a('gpay_privacy', 'Google Payments privacy notice')}.</p>
<h2>Option 4: PayPal</h2>
<p>With PayPal, the shop never sees your card number. But PayPal itself collects a lot about you. Its own {a('paypal_privacy', 'privacy statement')} says it may work out things like your income, shopping habits and creditworthiness, can get information about you from data brokers, and shares information with advertising and marketing partners. It works, but it isn’t private.</p>
<h2>Don’t save your card with checkout services</h2>
<p>When you check out as a guest, some shops offer to save your details with a separate service, with a button like “Save my info for faster checkout” or “Pay with Link”. <b>Say no.</b> That company then holds your card, address, email and phone number, ready for every shop that uses it. It’s one more place for your details to leak, and one more record of everything you buy.</p>
<ul><li><b>Link</b>, from Stripe ({a('stripe_link', 'what Link is')})</li>
<li><b>Shop Pay</b>, from Shopify ({a('shop_pay', 'what Shop Pay is')})</li>
<li><b>Click to Pay</b>, from Visa and Mastercard ({a('click_to_pay', 'what Click to Pay is')}). It hides your card number from the shop, but some banks sign you up automatically. Check your banking app for Click to Pay and turn it off if you don’t want it.</li></ul>
<h2>Avoid buy now, pay later</h2>
<p>Buy now, pay later services are another company holding your details and your spending habits, and late fees add up. Use a card instead.</p>
<h2>Good to know</h2>
<ul><li>Never type card details into a page you opened from a link in an email or text. Go to the shop’s website yourself.</li>
<li>Don’t let websites save your card unless you really need them to.</li>
<li>Check your bank statements every month. Call your bank on the number on your card about anything you don’t recognise.</li></ul>
<h2>Red flags when you pay</h2>
<ul><li><b>They want gift cards, crypto or a bank transfer.</b> Real shops take cards. Those three are almost impossible to get back.</li>
<li><b>A price that’s too good to be true.</b> Fake shops copy real ones and slash the prices.</li>
<li><b>Buying from a stranger on Marketplace or Gumtree.</b> Pay when you pick it up and can see it, not before. See <a href="/protect/spot-a-scam/">how to spot a scam</a>.</li></ul>
<h2>If something goes wrong</h2>
<p>Call your bank straight away on the number on your card. If you paid by card, your bank can sometimes reverse the payment (called a chargeback). The sooner you ask, the better your chances.</p>
{more(('moneysmart', 'Moneysmart'), ('scamwatch', 'Scamwatch: online shopping scams'))}
''', 'Why you should shop online with a separate card, virtual card or wallet, and why PayPal isn’t private.',
          ('email-aliases', 'scammed'))

    gpage('email-aliases', 'Sign up with email aliases',
          'An email alias is a stand-in address that forwards to your real inbox. Give every shop and website its '
          'own alias, and your real email address stays private.',
          f'''
<h2>Why it matters</h2>
<ul><li>When a website leaks its customer list, criminals get an alias, not your real email.</li>
<li>If an alias starts getting spam or scam emails, you know exactly which company leaked or sold it. Switch that alias off and the emails stop.</li>
<li>Scammers can’t use your email to look you up across other sites.</li></ul>
<h2>How it works</h2>
{steps([
    ('Sign up to an alias service', 'Use your real email, just this once.'),
    ('Make a new alias for each site', 'Most services have a browser add-on that makes one for you when you sign up somewhere.'),
    ('Emails arrive as normal', 'They land in your usual inbox. Most services let you reply from the alias too.'),
    ('Turn off an alias any time', 'One switch, and that site can’t reach you again.'),
])}
<p>Keep your real address for people you know, your bank and the government.</p>
<h2>What we recommend</h2>
{app_rows('simplelogin', 'addy')}
<p>Using Proton Pass or Proton Mail? They can make aliases too, so you may not need a separate one. Using Bitwarden? Link it to SimpleLogin or addy.io and it can make a new alias for you every time you sign up somewhere.</p>
<h2>Common mistakes</h2>
<ul><li>Using an alias for your bank or myGov. Keep your real address for those, so you never miss something important.</li>
<li>Forgetting which alias you used. Save it with the login in your password manager and you’ll always know.</li></ul>
{more(('hibp', 'Have I Been Pwned: see which of your emails have leaked'))}
''', 'What email aliases are, why they protect you, and the free services we recommend.',
          ('less-online', 'passwords', 'apps'))

    gpage('less-online', 'Shrink your online footprint',
          'Companies want your details because your details make them money. Then they lose them, send you a '
          'sorry email, and move on. The less you hand over, the less they can lose.',
          f'''
<h2>Here’s how it usually goes</h2>
<p>You sign up for a discount, a rewards card or a newsletter. The company keeps your name, email, phone number, address, birthday and everything you buy, for years. Then it gets hacked, and your details end up for sale. You get an apology email. You deal with the scam calls, the fake texts and the risk of someone using your name.</p>
<p>Millions of Australians have been caught up in data breaches at big, well-known companies. The fines rarely touch the people whose details were taken. <b>The only real protection is not handing your details over in the first place.</b></p>
<h2>Stop signing up for everything</h2>
<ul class="nolist">
<li><b>No rewards programs.</b> The points are usually worth very little. Your shopping habits are what they’re really after.</li>
<li><b>No newsletters.</b> “10% off your first order” is them buying your email address cheap.</li>
<li><b>No online competitions.</b> Most exist to collect names, numbers and addresses.</li>
<li><b>No account with every shop.</b> Check out as a guest.</li>
<li><b>No optional details.</b> If they don’t need your birthday, phone number or address, leave it out.</li>
</ul>
<h2>The truth about rewards programs</h2>
<p>The ACCC, Australia’s consumer watchdog, looked into Australian loyalty programs. It found they collect far more about members than most people realise, can share it with other businesses, and can cut what your points are worth.</p>
<p>If you’re in one, ask yourself what you’ve actually got back. Then delete your membership. Don’t just stop using it.</p>
{more(('accc_loyalty', 'ACCC: customer loyalty schemes'))}
<h2>Unsubscribing isn’t enough</h2>
<p>Unsubscribing cleans up your inbox, but it only stops the emails. The company still keeps your account, your details and your history. If they get hacked, your details go with it. <b>Delete accounts you don’t use.</b></p>
{steps([
    ('Find your old accounts', 'Search your email for words like <i>welcome</i>, <i>verify your account</i> or <i>your order</i>. Each one is a company that has your details.'),
    ('Delete each account', f'Look in the account’s settings for <i>Delete account</i> or <i>Close account</i>. {a("jdm", "JustDeleteMe")} shows how for most websites.'),
    ('Ask them to delete your details too', 'Some companies keep your details after you close the account. Email their privacy officer (the address is in their privacy policy) and ask them to delete your account and personal information.'),
])}
{more(('jdm', 'JustDeleteMe'))}
<h2>What the law says about deleting your details</h2>
<p>In Australia, there’s no general right to make a company delete your details just because you asked. The law says companies must destroy your information once they no longer need it, but they decide what they need. Many small businesses (under $3 million a year) don’t have to follow the Privacy Act at all.</p>
<p><b>Ask anyway.</b> Many companies will do it when asked. More about <a href="/protect/your-rights/">your privacy rights</a>.</p>
{more(('oaic', 'OAIC: your privacy rights'))}
<h2>People search and data broker sites</h2>
<p>Data brokers collect names, addresses, phone numbers and ages from all over the place, and sell them. You can ask each site to remove you, or pay a service to do it for you. See <a href="/protect/apps/">recommended apps</a> for one that covers Australian broker sites.</p>
<h2>And your social media</h2>
<p>Social media is the biggest footprint most people have. <a href="/protect/social-media/">Lock down your social media</a>.</p>
''', 'Why you should stop signing up for rewards programs, newsletters and store accounts, and how to delete what’s already out there.',
          ('social-media', 'email-aliases', 'your-rights'))

    def plat(name, steps_, help_key, es_key):
        lis = ''.join(f'<li>{s}</li>' for s in steps_)
        es = f' · {a(es_key, "eSafety Guide")}' if es_key else ''
        return (f'<div class="card plat"><h3>{name}</h3><ol>{lis}</ol>'
                f'<p class="more"><b>Find out more:</b> {a(help_key, name + " privacy help")}{es}</p></div>')
    plats = ''.join([
        plat('Facebook and Messenger', [
            'Open Settings and privacy, then <b>Privacy Checkup</b>, and work through every part.',
            'Set “Who can see your future posts?” to <b>Friends</b>, and use <b>Limit past posts</b>.',
            'Turn off letting search engines outside Facebook link to your profile.',
            'Hide your friends list, birthday, phone number and email from everyone but you.',
        ], 'fb_help', 'es_fb'),
        plat('Instagram', [
            'Settings, then Account privacy: turn on <b>Private account</b>.',
            'Don’t add a location to posts, and don’t share your location on the Instagram map.',
            'Turn off activity status, so people can’t see when you’re online.',
        ], 'ig_help', 'es_ig'),
        plat('Snapchat', [
            'On the Snap Map, turn on <b>Ghost Mode</b> so nobody can see where you are.',
            'Set <b>Contact me</b> and <b>View my story</b> to friends only.',
            'Only add people you know in real life.',
        ], 'snap_help', 'es_snap'),
        plat('TikTok', [
            'Settings and privacy, then Privacy: turn on <b>Private account</b>.',
            'Turn off <b>Suggest your account to others</b>.',
            'Limit who can comment, message and mention you.',
        ], 'tt_help', 'es_tt'),
        plat('YouTube', [
            'Post videos as <b>Private</b> or <b>Unlisted</b> unless you want the world to see them.',
            'Keep your subscriptions and saved playlists private.',
            'Check videos for anything that shows your house, street, car rego or school uniforms.',
        ], 'yt_help', None),
        plat('X (Twitter)', [
            'Settings and privacy, then Privacy and safety, then Audience: turn on <b>Protect your posts</b>.',
            'Turn off precise location and photo tagging.',
        ], 'x_help', None),
        plat('WhatsApp', [
            'Settings, then Privacy: set Last seen, Profile photo and About to <b>My contacts</b>.',
            'Set who can add you to groups to <b>My contacts</b>.',
            'Settings, then Account: turn on <b>Two-step verification</b>.',
        ], 'wa_help', 'es_wa'),
        plat('LinkedIn', [
            'Leave your birthday, phone number and home suburb off your profile.',
            'Be wary of “recruiters” you don’t know who ask for documents or money.',
            'Only connect with people you’ve actually worked with.',
        ], 'li_help', 'es_li'),
    ])
    gpage('social-media', 'Lock down your social media',
          'Social media makes it easy for strangers, scammers and stalkers to piece your life together: where you '
          'live, where you work, who your kids are and when you’re away. The less you share, the safer you are.',
          f'''
<h2>The safest option: use less of it</h2>
<p>Every account and every post adds to what a stranger can find. Think about which accounts you actually need, and delete the rest. You don’t have to be on everything.</p>
<p>For keeping in touch with family and friends, a private messaging app is safer than any social network. We recommend Signal: it’s free, nobody can read your messages, and it’s easy to get the family on.</p>
{app_rows('signal')}
<h2>Rules for every platform</h2>
<ul class="nolist">
<li><b>Go private.</b> Only people you approve should see your posts.</li>
<li><b>Only accept people you know in real life.</b> Fake profiles are how scammers get close.</li>
<li><b>Don’t share where you are.</b> No check-ins, no location on posts, and post holiday photos after you’re home.</li>
<li><b>Don’t share where you work.</b> It tells people where to find you every day.</li>
<li><b>Keep your home, car and kids private.</b> Watch for street signs, house numbers, rego plates and school uniforms in photos.</li>
<li><b>Skip the quizzes.</b> “Your first pet” and “the street you grew up on” are common bank security questions.</li>
<li><b>Hide your birthday, phone number and email.</b> They’re what criminals use to pretend to be you.</li>
<li><b>Turn on <a href="/protect/two-factor/">two-step sign-in</a>.</b> Hacked accounts get used to scam your friends.</li>
<li><b>Running a business?</b> Keep the business page separate from your personal profile, and don’t share staff names, rosters or your home address.</li>
</ul>
<h2>Stop photos giving away where you are</h2>
<p>Photos can hold the exact spot they were taken. Turn that off in the camera:</p>
<ul><li><b>iPhone:</b> Settings, then Privacy and Security, then Location Services, then Camera: choose <b>Never</b>.</li>
<li><b>Android:</b> open the Camera app’s settings and turn off <b>Location tags</b> (sometimes called Save location).</li></ul>
<h2>Platform by platform</h2>
<p>Settings move around, so each one links to the platform’s own help page and to the eSafety Commissioner’s guide.</p>
<div class="plats">{plats}</div>
<h2>Fake profiles and romance scams</h2>
<p>Scammers make fake profiles, often with stolen photos, and spend weeks building trust before asking for money or an “investment”. If someone you’ve never met in person asks for money, gift cards or crypto, it’s a scam, every time. See <a href="/protect/spot-a-scam/">how to spot a scam</a>.</p>
{more(('esafety_guide', 'The eSafety Guide: every common app'), ('esafety_report', 'eSafety: report online harm'))}
''', 'How to stop strangers piecing your life together on Facebook, Instagram, Snapchat, TikTok and more, in plain English.',
          ('less-online', 'two-factor', 'apps'))

    gpage('scammed', 'I’ve been scammed: what now',
          'It happens to careful people every day, and acting fast makes a real difference. Work through these in order.',
          f'''
{steps([
    ('Stop all contact, and don’t pay any more', 'Hang up, stop replying and block them. Be wary of anyone who then offers to get your money back for a fee. That’s often the same scammers coming back.'),
    ('Call your bank now', 'Use the number on the back of your card, in your bank’s app, or on its official website. Never a number from a call, text or email. Ask them to stop or recall any payments, and to lock your cards. The sooner you call, the better the chance of getting money back.'),
    ('Lock down your accounts', 'Change your email password first, since it can reset everything else. Then change any account you used with the scammer, and turn on <a href="/protect/two-factor/">two-step sign-in</a>. If they had remote access to your computer, get it checked before you bank on it again.'),
    ('Gave out ID details? Protect your identity', f'Call IDCARE on <a href="tel:1800595160">1800 595 160</a> ({a("idcare", "idcare.org")}) for a free plan, and ban your credit file with {a("experian_ban", "Experian")} and {a("equifax", "Equifax")} so nobody can get credit in your name. For a licence, passport or Medicare card, ask whoever issued it about a replacement.'),
    ('Report it', f'Report it to police through {a("reportcyber", "ReportCyber")}, and to {a("scamwatch", "Scamwatch")} so others get warned. Report the scammer’s account to the website or app they used. Keep screenshots, messages and receipts.'),
    ('Look after yourself', f'Being scammed is stressful, and it isn’t your fault. Talk to someone you trust. If it’s getting on top of you, Lifeline is there any time on <a href="tel:131114">13 11 14</a> ({a("lifeline", "lifeline.org.au")}).'),
])}
{more(('scamwatch', 'Scamwatch'), ('acsc', 'cyber.gov.au'))}
''', 'What to do in the first hour after a scam, and who to tell, in plain English.',
          ('data-breach', 'online-payments', 'two-factor'))

    gpage('data-breach', 'A company leaked my details',
          'A company you deal with has been hacked or has leaked customer details. Here’s what matters and what to do.',
          f'''
{steps([
    ('Find out what was taken', 'The company should email or write to you saying what was leaked: your name and email, your ID numbers, or your card details. What you do next depends on this.'),
    ('Expect scams pretending to be that company', 'Criminals know you’re a customer. Don’t click links in emails or texts about the breach, even ones that look real. Go to the company’s official website yourself, or call the number from your bill or card.'),
    ('Change that password', 'Change your password for that company, and anywhere else you used the same one. A <a href="/protect/passwords/">password manager</a> makes this easy. Turn on <a href="/protect/two-factor/">two-step sign-in</a>.'),
    ('ID numbers taken? Ban your credit file', f'If your licence, passport or Medicare number was taken, ban your credit file with {a("experian_ban", "Experian")} and {a("equifax", "Equifax")}, and ask whoever issued the ID about a replacement. IDCARE (<a href="tel:1800595160">1800 595 160</a>) can help, for free.'),
    ('Card details taken? Call your bank', 'Use the number on the back of your card. Ask them to cancel it and send a new one.'),
    ('Check what else is out there', f'Put your email into {a("hibp", "Have I Been Pwned")} to see other breaches you’re in, and sign up to hear about the next one.'),
])}
<p>Companies covered by the Privacy Act must tell you about a serious data breach. You can complain to the {a("oaic_complain", "OAIC")} if you think they didn’t handle it properly.</p>
{more(('oaic', 'OAIC: data breaches'), ('idcare', 'IDCARE'))}
''', 'What to do after a company leaks your details in a data breach, step by step.',
          ('scammed', 'your-rights', 'passwords'))

    gpage('sim-swap', 'Lock your phone number',
          'In a SIM swap or “port out”, a criminal pretends to be you and gets your phone number moved to their phone. '
          'Then they get your calls and your text message codes.',
          f'''
<h2>Lock it down now</h2>
{steps([
    ('Put a PIN or password on your phone account', 'Call your phone company, or use its app, and ask for a PIN or password that must be given before any SIM change or number move.'),
    ('Turn on extra sign-in protection in your phone company’s app', f'Telstra: turn on a Telstra PIN and fingerprint or face sign-in in the My Telstra app ({a("telstra", "Telstra’s guide")}). {a("optus", "Optus")} and {a("vodafone", "Vodafone")}: set an account PIN and keep your account details up to date in their apps. On another provider, call and ask what they offer.'),
    ('Move important accounts off text message codes', 'Use an <a href="/protect/two-factor/">authenticator app</a> for your email, bank and password manager wherever they let you.'),
    ('Keep your details off social media', 'Your birthday, address and phone number are what criminals use to pretend to be you. <a href="/protect/social-media/">Lock down your social media</a>.'),
])}
<h2>Signs it’s happening</h2>
<ul><li>Your phone suddenly says <b>SOS only</b> or <b>No service</b> where it normally works.</li>
<li>A text or email about a SIM change, new SIM or moving your number that you didn’t ask for.</li></ul>
<h2>If it happens</h2>
{steps([
    ('Call your phone company straight away', 'From another phone. Tell them your number has been stolen and ask them to stop it and give you a new SIM.'),
    ('Call your bank', 'Use the number on the back of your card. Tell them your number was stolen, so they can watch for codes being used.'),
    ('Get help and report it', f'IDCARE (<a href="tel:1800595160">1800 595 160</a>) can walk you through it, for free. Report any fraud to police through {a("reportcyber", "ReportCyber")}.'),
])}
{more(('idcare', 'IDCARE'), ('telstra', 'Telstra: fraud and scam prevention'))}
''', 'How to stop criminals stealing your phone number (SIM swaps), and what to do if it happens.',
          ('two-factor', 'scammed'))

    gpage('your-rights', 'Your privacy rights in Australia',
          'The Privacy Act gives you some rights over your personal details. Here they are in plain English.',
          f'''
<h2>Who has to follow the Privacy Act</h2>
<p>Australian government agencies, and most businesses that make more than $3 million a year. Some smaller businesses are covered too, such as health services and businesses that sell personal information. Many small businesses aren’t covered at all.</p>
<h2>What you can ask for</h2>
<ul>
<li><b>To know what they collect and why.</b> They must have a privacy policy that explains it.</li>
<li><b>A copy of what they hold about you.</b> Ask their privacy officer. They can’t charge you for asking, but can charge a reasonable fee for giving it to you.</li>
<li><b>To fix anything wrong.</b> If your details are out of date or wrong, they must correct them.</li>
<li><b>To stop marketing.</b> You can tell a business to stop sending you marketing.</li>
<li><b>To be told about serious data breaches.</b> If a leak is likely to cause you serious harm, they must tell you.</li>
</ul>
<h2>What about deleting your details?</h2>
<p>There’s no general right to have a company delete your details just because you asked. Companies must destroy or de-identify your information once they no longer need it, but they decide what they need. Asking still works more often than not. See <a href="/protect/less-online/">shrinking your online footprint</a>.</p>
<h2>How to complain</h2>
{steps([
    ('Complain to the company first', 'Email their privacy officer (it’s in their privacy policy) and say what went wrong and what you want them to do.'),
    ('Give them time to reply', 'Keep a copy of everything you send and get back.'),
    ('Then go to the OAIC', f'If they don’t reply, or you’re not happy with the answer, complain to the {a("oaic_complain", "OAIC")}, the privacy watchdog. It’s free.'),
])}
{more(('oaic', 'OAIC'), ('oaic_complain', 'OAIC: privacy complaints'))}
''', 'Your rights under Australia’s Privacy Act, in plain English, and how to complain.',
          ('less-online', 'data-breach'))


    gpage('spot-a-scam', 'How to spot a scam',
          'Scammers pretend to be companies and people you trust. Once you know the signs, most scams are easy to spot.',
          f"""
<h2>The three warning signs</h2>
<ul class="nolist">
<li><b>It came out of the blue.</b> A text, email, call or message you weren’t expecting.</li>
<li><b>It’s urgent.</b> There’s a deadline, or something bad happens if you don’t act now.</li>
<li><b>It’s about money.</b> A refund or prize you’re owed, or a fine, debt or threat.</li>
</ul>
<p>Two or more of these? Stop. Don’t click, don’t reply, and don’t call any number in the message. Look up the real contact details yourself.</p>
<h2>Texts pretending to be someone you know</h2>
<p>These are the fake texts Australians report most:</p>
<ul class="nolist">
<li><b>Parcel delivery.</b> Australia Post, DHL or Amazon, asking you to pay a small fee or update your address.</li>
<li><b>Toll roads.</b> Linkt or another toll company, saying you owe money.</li>
<li><b>Government.</b> myGov, the ATO or Medicare, offering a refund or asking you to update your details.</li>
<li><b>Your bank.</b> Saying there’s a problem with your account, with a link to “fix” it.</li>
<li><b>“Hi Mum” or “Hi Dad”.</b> A family member with a “new number” who needs money for a bill.</li>
</ul>
<p>myGov and the ATO never send links by text or email to sign in. If you’re not sure, call the ATO on <a href="tel:1800008540">1800 008 540</a>, or Services Australia’s scam line on <a href="tel:1800941126">1800 941 126</a>.</p>
<p>Since July 2026, texts using a business or government name that isn’t registered can show as <b>Unverified</b>. Treat those as scams.</p>
{more(('acma_sms', 'ACMA: the most common scam texts'), ('ato_scams', 'ATO: scam alerts'))}
<h2>Selling on Facebook Marketplace or Gumtree</h2>
<p>A “buyer” says they’ve paid you with PayID, then you get an email saying you need to pay a fee to upgrade your account, or that they “overpaid” and you need to send money back. <b>It’s fake.</b> PayID never emails or texts you, and it never charges a fee. Check your banking app: if the money isn’t there, you haven’t been paid.</p>
<h2>“Your computer has a virus”</h2>
<p>A call or pop-up says your computer or internet is hacked, and asks you to install an app so they can fix it. Hang up. Never let a stranger connect to your computer or phone, whoever they say they are.</p>
<h2>Romance and investment scams</h2>
<p>Someone you’ve met online, or a “financial expert” on social media, offers love or guaranteed big returns, then asks for money or crypto. Never send money to anyone you haven’t met in person, and be very wary of any investment that sounds too good to be true.</p>
<h2>After you’ve been scammed</h2>
<p>Watch out for a second scam: people offering to get your money back for a fee. That’s the same trick again. See <a href="/protect/scammed/">I’ve been scammed: what now</a>.</p>
{more(('scamwatch', 'Scamwatch'), ('moneysmart', 'Moneysmart'))}
""", 'The scams Australians get most: fake parcel, toll, myGov and bank texts, PayID Marketplace scams, remote access, romance and investment scams.',
          ('scammed', 'older-family', 'online-payments'))

    gpage('home-wifi', 'Secure your home Wi-Fi',
          'Your Wi-Fi router is the box everything in your house connects through. Locking it down takes about half an hour.',
          f"""
<h2>Before you start</h2>
<p>You’ll need to sign in to your router’s settings. The sticker on the bottom of the router usually has the web address and the sign-in details. Some routers are set up through your internet company’s app instead.</p>
<h2>Do these</h2>
{steps([
    ('Change the router’s sign-in password', 'The sign-in for the router’s settings is different to your Wi-Fi password. If it’s still the one printed on the sticker, change it to a long passphrase and save it in your password manager.'),
    ('Change the Wi-Fi password and name', 'Use a long passphrase for the Wi-Fi password. Change the network name too, so it doesn’t give away the brand and model of your router.'),
    ('Use the strongest security setting', 'In the Wi-Fi settings, choose WPA3. If your router doesn’t have it, choose WPA2.'),
    ('Turn on automatic updates', 'Look for “firmware update” in the settings and turn on automatic updates if there’s an option. If there are no updates at all any more, it’s time for a new router.'),
    ('Set up a guest network', 'Give visitors the guest Wi-Fi, so you never have to share your main password. Put smart TVs, cameras and other gadgets on it too, away from your phones and computers.'),
    ('Turn off what you don’t use', 'Turn off “UPnP” and “remote management” unless you know you need them. They let things change your router’s settings without asking.'),
])}
<h2>Using public Wi-Fi</h2>
<p>At cafes, airports and shopping centres, use your phone’s hotspot or a VPN for anything private, like banking. See <a href="/protect/apps/">recommended apps</a>.</p>
{more(('cyber_wifi', 'cyber.gov.au: secure your Wi-Fi and router'))}
""", 'How to secure your home Wi-Fi router in half an hour: passwords, WPA3, updates and a guest network for visitors and smart devices.',
          ('updates', 'passwords'))

    gpage('older-family', 'Helping older family members',
          'Older Australians are targeted by scammers more than anyone. Sit down together with a cuppa and work through this list.',
          f"""
<h2>The checklist</h2>
{steps([
    ('Turn on automatic updates', 'On their phone, tablet and computer. See <a href="/protect/updates/">keep your phone, computer and apps updated</a>.'),
    ('Sort out their passwords', 'A password manager is best. If that’s too much, a password book kept at home is far safer than using one password everywhere. Never keep it in their wallet or handbag.'),
    ('Turn on two-step sign-in', 'Start with their email and their bank. See <a href="/protect/two-factor/">turn on two-step sign-in</a>.'),
    ('Agree a family code word', 'Pick a word only your family knows. If someone calls or texts claiming to be family and asking for money, ask for the code word. Scammers won’t know it.'),
    ('Teach the hang-up rule', 'Nobody real will mind being called back. If a call is about money, accounts or computers, hang up and call back on a number from a bill, card or official website.'),
    ('Put the help numbers on the fridge', 'Their bank’s number from the back of the card, the Cyber Security Hotline 1300 292 371, IDCARE 1800 595 160, and your number.'),
    ('Check their social media', 'Make their accounts private and talk about not accepting strangers. See <a href="/protect/social-media/">lock down your social media</a>.'),
])}
<h2>Free help in plain English</h2>
<p>Be Connected is a free Australian Government program with online courses, videos and free classes at local community centres, made for older Australians and their families.</p>
{more(('beconnected', 'Be Connected'), ('esafety_seniors', 'eSafety: advice for older Australians'))}
""", 'A simple checklist to help older family members stay safe online, plus the free Be Connected courses and classes.',
          ('spot-a-scam', 'two-factor', 'updates'))

    gpage('kids-online', 'Kids and teens online',
          'Australia’s social media rules changed on 10 December 2025. Here’s what changed, and what still matters for keeping kids safe.',
          f"""
<h2>What changed</h2>
<p>Since 10 December 2025, many social media platforms aren’t allowed to let Australians under 16 have an account. They include Facebook, Instagram, Snapchat, TikTok, YouTube, X, Reddit, Threads, Twitch and Kick. eSafety keeps the up-to-date list.</p>
<ul><li>It’s on the platforms to keep under-16s off, not on kids or parents. There are no penalties for families.</li>
<li>Kids can still see public posts and videos that don’t need an account.</li>
<li>Messaging apps, online games and some other services aren’t covered, so kids will still be online.</li></ul>
{more(('esafety_parents_age', 'eSafety: social media age restrictions and your family'), ('esafety_getready', 'eSafety: get-ready guide for parents'))}
<h2>What still matters</h2>
{steps([
    ('Keep talking', 'Ask what apps and games they use and who they talk to. Make it normal to tell you when something feels wrong, without fear of losing their phone.'),
    ('Set up privacy settings together', 'On every app and game they use: private account, friends only, location off. See <a href="/protect/social-media/">lock down your social media</a>.'),
    ('Keep devices in shared spaces', 'Especially for younger kids, and especially at night.'),
    ('Talk about the big risks', 'Strangers who are too friendly, being asked for photos, and being threatened over photos already sent (sextortion). Tell them it’s never their fault and they can always come to you.'),
    ('Know where to report', 'eSafety can help get cyberbullying and image-based abuse taken down, often fast.'),
])}
{more(('esafety_report', 'eSafety: report online harm'), ('esafety_guide', 'The eSafety Guide: every common app'))}
""", 'What Australia’s under-16 social media rules mean for your family, and how to keep kids and teens safe on the apps they still use.',
          ('social-media', 'older-family'))


if __name__ == '__main__':
    home(); download(); about(); standard(); joey(); refuel(); restock(); tracker(); privacy(); protect_pages(); not_found()
    print('done')
