#!/usr/bin/env python3
"""Writes every page of plentysoftware.org into public/, with one top bar, footer and Accessibility panel.

Run from the repo's root:  python3 tools/make_pages.py
The words live here; the look lives in public/site.css. No inline styles (the site's Content-Security-Policy blocks them).
"""
import html
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public')
CSS = '/site.css?v=20261210q'
JS = '/a11y.js?v=20261209t'
e = html.escape

APPS_SITE = 'https://apps.plentysoftware.org/'
CONNECT = 'https://apps.plentysoftware.org/connect/'
CONNECT_GUIDE = 'https://github.com/plentysoftware/plenty-connect/blob/main/docs/guide.md'
FDROID_APK = 'https://f-droid.org/F-Droid.apk'
GH = 'https://github.com/plentysoftware'


def intent(host, fp):
    return (f'intent://{host}/repo?fingerprint={fp}#Intent;scheme=fdroidrepos;'
            f'S.browser_fallback_url=https%3A%2F%2F{host}%2F;end')


REPOS = {
    'apps': ('apps.plentysoftware.org', 'DA44D65827E471D60B6237021C0DF362D208F990466E1C71A360FDCD469E2A87'),
    'restock': ('restock.plentysoftware.org', '74b35f1e9885dafc7c38a3cf9c7a503343a4156580760e4d257b531e74c908d6'),
    'tracker': ('pricetracker.plentysoftware.org', '59d36e24b49da45ad41ea24835889503bb16fb0a5156b93d4db8a71ef4d3e2bc'),
}

A11Y_ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
             'stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="4.5" r="1.8"/>'
             '<path d="M5 8.5c2.3.7 4.6 1 7 1s4.7-.3 7-1M12 9.5v5M12 14.5l-3 6M12 14.5l3 6"/></svg>')
MENU_ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
             'aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>')


def head(title, desc, path, body_class=''):
    url = 'https://plentysoftware.org' + path
    return f'''<!doctype html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/brand/plenty-apps-icon.svg" type="image/svg+xml">
<meta name="theme-color" content="#08142A">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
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
                    link('/price-tracker/', 'Price Tracker', 'tracker'), link('/little-joey/', 'Little Joey', 'joey'),
                    link(CONNECT, 'Plenty Connect', 'connect')])
    about = ' aria-current="page"' if current == 'about' else ''
    prot = ' aria-current="page"' if current == 'protect' else ''
    dl = ' aria-current="page"' if current == 'download' else ''
    return f'''<header class="top"><div class="wrap bar">
<a class="brand" href="/"><img src="/brand/plenty-apps-icon.svg" alt="" width="36" height="36">Plenty Software</a>
<nav class="nav" id="nav" aria-label="Main">
<div class="prod">{prod}</div>
<span class="sep" aria-hidden="true"></span>
<a class="about" href="/protect/"{prot}>Protect</a>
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
<nav aria-label="More"><a href="{APPS_SITE}">Plenty Apps</a><a href="/restock/">Restock</a><a href="/price-tracker/">Price Tracker</a><a href="/little-joey/">Little Joey</a><a href="/protect/">Protect</a><a href="/about/">About</a><a href="/download/">Download</a><a href="/privacy/">Privacy</a><a href="{GH}">GitHub</a><a href="mailto:support@plentysoftware.org">Contact</a></nav>
</div><p class="copy">© 2026 Plenty Software · Free software under the GPL-3.0</p></div></footer>
</body>
</html>
'''


def page(path, title, desc, current, body, body_class=''):
    out = os.path.join(ROOT, path.strip('/'), 'index.html') if path != '/404' else os.path.join(ROOT, '404.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w') as f:
        f.write(head(title, desc, path if path != '/404' else '/', body_class) + top(current) + body + FOOT)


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
<span class="shield" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l7 3v5c0 5-3.5 8.5-7 10-3.5-1.5-7-5-7-10V6z"/><path d="M9 12l2 2 4-4"/></svg></span>
<div class="txt">
<p class="eyebrow">Protect · For all Australians</p>
<h2 id="band-protect">Stay safe online</h2>
<p class="body">{PROTECT_LINE}</p>
</div>
<div class="cta"><a class="btn small" href="/protect/">Learn more</a><a class="btn ghost small" href="/protect/#help">I need help now</a></div>
</section>

<div class="doors">
<a class="door apps" href="{APPS_SITE}">
<div class="top-row"><img class="logo" src="/brand/plenty-apps-icon.svg" alt="" width="64" height="64"><span class="chip beta">Beta</span></div>
<h2>Plenty Apps</h2>
<p class="tag">Everyday apps, one look.</p>
<p class="warn">{WARN_ICON}<span><b>Beta releases.</b> These haven't been fully tested yet and aren't recommended for daily use.</span></p>
<p class="body">Apps for the everyday things on your phone. They look and work the same, back up the same way, and can share one server at home. Take one or take them all.</p>
<span class="strip">{strip}</span>
<span class="go">See all 22 apps →</span>
</a>
<a class="door restock" href="/restock/">
<div class="top-row"><img class="logo" src="/brand/restock.svg" alt="" width="64" height="64"><span class="chip full">{TICK_ICON}Full release</span></div>
<h2>Restock</h2>
<p class="tag">Half price? Prove it.</p>
<p class="body">Watches Coles, Woolworths and Aldi, and tells you when a special is real, when to wait, and when to swap.</p>
<span class="go">See Restock →</span>
</a>
<a class="door tracker" href="/price-tracker/">
<div class="top-row"><img class="logo" src="/brand/price-tracker.svg" alt="" width="64" height="64"><span class="chip beta">Beta</span></div>
<h2>Price Tracker</h2>
<p class="tag">Watch a price at every shop.</p>
<p class="body">Add a link from each shop that sells it. It checks every day and tells you when a price moves.</p>
<span class="go">See Price Tracker →</span>
</a>
<a class="door joey" href="/little-joey/">
<div class="top-row"><img class="logo" src="/brand/little-joey.svg" alt="" width="64" height="64"><span class="chip">Coming soon</span></div>
<h2>Little Joey</h2>
<p class="tag">A baby tracker that stays with your family.</p>
<p class="body">Feeds, sleeps and nappies in a tap, made for 3am. Both parents see it live, and it never leaves the family.</p>
<span class="go">See Little Joey →</span>
</a>
</div>
</div>

<section class="section"><div class="wrap">
<h2>What you can count on</h2>
<ul class="cards">
<li class="card"><div class="num">01</div><h3>Private by design</h3><p>No accounts, no ads, no analytics. What you put in stays on your phone, or on your own server.</p></li>
<li class="card"><div class="num">02</div><h3>Open source</h3><p>Every line is on GitHub under the GPL-3.0, so anyone can check what the apps do.</p></li>
<li class="card"><div class="num">03</div><h3>Secure</h3><p>Signed releases, locked backups and an encrypted link to your server.</p></li>
<li class="card"><div class="num">04</div><h3>Built to last</h3><p>Everything works offline. No company server to shut down, no subscription to lapse.</p></li>
</ul>
<p class="fine">How we make sure of it: <a href="/standard/">the Plenty Software Standard</a>.</p>
</div></section>

<div class="wrap section">
<section class="connect-band" aria-labelledby="band-connect">
<img src="/brand/icons/connect.svg" alt="" width="84" height="84">
<div class="txt">
<p class="eyebrow">Plenty Connect Server</p>
<h2 id="band-connect">Connecting your household and all your favourite apps</h2>
<p class="body">One small server at home keeps every phone in the house in step: Plenty Apps, Restock, Price Tracker and soon Little Joey. It runs on a NAS or any spare computer, and your family's things never leave it.</p>
</div>
<div class="cta"><a class="btn small" href="{CONNECT}">See Plenty Connect</a><a class="btn ghost small" href="{CONNECT_GUIDE}">Set it up</a></div>
</section>
</div>
'''
    page('/', 'Plenty Software: free, open-source apps that stay yours',
         'Plenty Apps, Restock, Price Tracker and Little Joey: free, open-source apps with no accounts, ads or tracking. '
         'Your things stay on your phone, or your own server at home.', 'home', body)


# ---------------------------------------------------------------- Download
def repo_card(cls, name, sub, text, icon, key, qr):
    host, fp = REPOS[key]
    return f'''<div class="repo {cls}" id="repo-{key}">
<div class="head"><img src="{icon}" alt="" width="52" height="52"><div><h3>{name}</h3><p class="sub">{sub}</p></div></div>
<p class="body">{text}</p>
<div class="get"><img class="qr" src="{qr}" alt="QR code that adds the {name} repo to F-Droid" width="112" height="112">
<div class="acts"><a class="btn small {'green' if cls == 'apps' else 'gold' if cls == 'restock' else 'yellow'}" href="#repo-{key}" data-fdroid="{intent(host, fp)}">Add to F-Droid</a><span>or scan the code</span></div></div>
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
{repo_card('apps', 'Plenty Apps', '22 apps and Plenty Connect', 'Calls, calendar, notes, maps, music and the rest of the family, all from one repo.', '/brand/plenty-apps-icon.svg', 'apps', '/img/plenty-fdroid-qr.svg')}
{repo_card('restock', 'Restock', 'Groceries', 'Watches Coles, Woolworths and Aldi, and tells you when a special is real.', '/brand/restock.svg', 'restock', '/img/restock-fdroid-qr.svg')}
{repo_card('tracker', 'Price Tracker', 'Prices anywhere', 'Add a link from each shop that sells it, and hear when a price moves.', '/brand/price-tracker.svg', 'tracker', '/img/price-tracker-fdroid-qr.svg')}
</div>
<div class="joey-strip">
<img src="/brand/little-joey.svg" alt="" width="52" height="52">
<div class="txt"><h3>Little Joey</h3><p>Our baby tracker is still being built. Its own F-Droid repo is coming soon. Until then, you can follow along on GitHub.</p></div>
<span class="soon">F-Droid coming soon</span>
<a class="btn small peach" href="{GH}/little-joey">GitHub</a>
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
'''
    page('/download/', 'Download: Plenty Software', 'How to get every Plenty Software app through F-Droid: get F-Droid, '
         'add the repos you want, and install.', 'download', body)


# ---------------------------------------------------------------- About
PROJECTS = [
    ('Where the apps started', 'Several Plenty apps began as someone else’s app. We took their work, gave it the Plenty look and added what a household needs.', [
        ('Fossify', 'GPL-3.0', 'https://github.com/FossifyOrg', 'Phone, Messages, Contacts, Calendar, Gallery and File Manager, plus Fossify Commons, the shared code most Plenty apps sit on.', ['Talk', 'Phone', 'Messages', 'Contacts', 'Calendar', 'Gallery', 'Files', 'Most of the family']),
        ('Thunderbird for Android and K-9 Mail', 'Apache-2.0', 'https://github.com/thunderbird/thunderbird-android', 'The whole email engine: accounts, folders, sending and the message list.', ['Mail']),
        ('CoMaps and Organic Maps', 'Apache-2.0', 'https://codeberg.org/comaps/comaps', 'The offline map engine, search and turn-by-turn directions.', ['Maps']),
        ('OpenStreetMap contributors', 'ODbL', 'https://www.openstreetmap.org/copyright', 'The map itself, drawn by volunteers all over the world.', ['Maps', 'Weather']),
    ]),
    ('Doing the hard work inside', 'Libraries that handle one tricky job very well, so we don’t have to reinvent it.', [
        ('Tesseract', 'Apache-2.0', 'https://github.com/tesseract-ocr/tesseract', 'Reads the words in a photo, on the phone.', ['Camera', 'Recipes', 'Budget']),
        ('ZXing and zxing-cpp', 'Apache-2.0', 'https://github.com/zxing-cpp/zxing-cpp', 'Reads and draws barcodes and QR codes.', ['Wallet', 'Camera']),
        ('Media3 ExoPlayer', 'Apache-2.0', 'https://github.com/androidx/media', 'Plays every kind of music file and stream.', ['Music']),
        ('CameraX', 'Apache-2.0', 'https://developer.android.com/media/camera/camerax', 'Talks to the camera on each phone.', ['Camera']),
        ('whisper.cpp', 'MIT', 'https://github.com/ggml-org/whisper.cpp', 'Turns recordings into words, on the phone.', ['Voice Recorder']),
        ('Android Image Cropper', 'Apache-2.0', 'https://github.com/CanHub/Android-Image-Cropper', 'Cropping and rotating photos.', ['Gallery']),
        ('LocalSend', 'Apache-2.0', 'https://github.com/localsend/localsend', 'Sending files to phones and computers nearby.', ['Files']),
        ('osmdroid', 'Apache-2.0', 'https://github.com/osmdroid/osmdroid', 'The map under the weather radar.', ['Weather']),
    ]),
    ('Where the information comes from', 'Free services the apps ask, and only when you use them.', [
        ('Bureau of Meteorology', 'Australia', 'https://www.bom.gov.au', 'Forecasts, radar and warnings.', ['Weather']),
        ('Open-Meteo', 'Free service', 'https://open-meteo.com', 'Forecast models from around the world, and the weather for your plants.', ['Weather', 'Plants']),
        ('Pl@ntNet, Wikipedia and GBIF', 'Free service', 'https://plantnet.org', 'Naming a plant from a photo, and what to know about it.', ['Plants']),
        ('MusicBrainz and LRCLIB', 'Free service', 'https://musicbrainz.org', 'Album details and song lyrics.', ['Music']),
        ('Frankfurter', 'Free service', 'https://frankfurter.dev', 'Daily currency rates.', ['Calculator']),
    ]),
    ('Ideas we learned from', 'No code taken, but these apps showed us what good looks like.', [
        ('Catima and FossWallet', 'Ideas', 'https://catima.app', 'Loyalty cards and passes, done well.', ['Wallet']),
        ('Joplin and FUTO Notes', 'Ideas', 'https://joplinapp.org', 'Notes as plain files you own.', ['Notes']),
        ('Audile and SongRec', 'Ideas', 'https://github.com/marin-m/SongRec', 'Working out what song is playing.', ['Music']),
        ('Warracker', 'Ideas', 'https://github.com/sassanix/Warracker', 'Keeping warranties and receipts together.', ['Warranty']),
        ('Socket Weather', 'Ideas', 'https://github.com/SocketWeather', 'How to read the Bureau’s data.', ['Weather']),
        ('Actual Budget, Ivy Wallet and Cashew', 'Ideas', 'https://actualbudget.org', 'Budgets that don’t need a bank login.', ['Budget']),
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
<div class="stats"><div><b>22</b><span>everyday apps</span></div><div><b>3</b><span>F-Droid repos</span></div><div><b>30+</b><span>projects we build on</span></div></div>
</div></section>
{''.join(groups)}

<section class="section" id="standard"><div class="wrap">
<h2>The Plenty Software Standard</h2>
<p class="intro">Everything we make follows one set of rules. It's what keeps the apps alike, private and plain to use. In short:</p>
<div class="standard">
<div class="card"><h3>What we're working towards</h3><p>Everyday apps that belong to the people who use them, and that a household can run for itself, for as long as it likes. Every decision is weighed against four things: uniformity, privacy and security, transparency and simplicity.</p></div>
<div class="card"><h3>Our promises</h3><ol><li>It works on your phone by itself.</li><li>Nothing leaves your phone unless you send it.</li><li>No ads, no analytics, no tracking.</li><li>You can always take your things with you.</li><li>It's all open source, and the code does what we say.</li></ol></div>
<div class="card"><h3>How it looks and reads</h3><p>One look and one Settings layout across the family, with the everyday things a tap away. Plain Australian English, no jargon and no error codes. Big text, high contrast and screen readers are supported throughout.</p></div>
</div>
</div></section>

<section class="section" id="logo"><div class="wrap">
<p class="eyebrow">About the logo</p>
<h2>A tree inside a shield</h2>
<p class="intro">The logo is kept deliberately simple. It has to read clearly as a small icon on a phone, and it has to say what Plenty is about without any words.</p>
<div class="logo-story">
<div class="mark">
<img src="/brand/plenty-apps-icon.svg" alt="The Plenty logo: a white tree on a green canopy, inside a navy shield" width="300" height="300">
<div class="swatches"><span><i class="sw navy"></i>Navy #0F1F3A</span><span><i class="sw green"></i>Green #0B6E4F</span></div>
</div>
<div class="logo-parts">
<div class="card"><h3>A tree drawn like a network</h3><p>Look closely and the tree is drawn as connections: one trunk, with branches that end in round points. That's how Plenty is put together. Every app grows from the same shared code, and a household's phones join back to one server of its own. Like a family tree, each branch goes its own way and stays attached.</p></div>
<div class="card"><h3>Rooted at home</h3><p>The trunk runs down into the shield and stops there. Nothing reaches outside it. The apps keep your things on your phone and do their work there, so they don't stop working when a company changes its plans. Restock is the one exception: shop prices can only come from the shops.</p></div>
<div class="card"><h3>The shield comes first</h3><p>The shield isn't a badge stuck on the side. It's the outline of the whole mark, and everything else sits inside it. That's the order things are built in: privacy and security set the boundary, and the features fit within it.</p></div>
<div class="card"><h3>Two colours, used everywhere</h3><p>Navy for the shield, and green for the canopy, which ends in a soft, uneven edge like a treeline. The same navy and green run through both websites and Plenty Connect, and the logo's rounded corners and even line weights match the app icons, so it sits naturally beside them.</p></div>
</div>
</div>
<div class="std-band">
<p>The logo is the standard in one picture: connected apps, kept at home, inside a promise to keep your things private.</p>
<a class="btn big" href="/standard/">Read the Plenty Software Standard</a>
</div>
</div></section>


<section class="section"><div class="wrap">
<div class="band">
<div class="txt"><h2>Giving back</h2><p>Every Plenty app is GPL-3.0, so anything we add is free for others to use in turn. Each app's About page names the projects it uses, with their licences.</p></div>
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
<p class="fine">Last updated 9 December 2026. <a href="/about/">Back to About</a>.</p>
</div></section>
'''
    page('/standard/', 'The Plenty Software Standard', 'The rules everything Plenty Software makes follows: the goals, '
         'the promises, how the apps look and read, and how they are made and released.', 'about', body)


# ---------------------------------------------------------------- Little Joey
def joey():
    body = f'''
<section class="page-hero joey"><div class="wrap">
<div class="text">
<img class="logo" src="/brand/little-joey.svg" alt="Little Joey logo" width="96" height="96">
<p><span class="status">In the works · coming soon</span></p>
<h1>Little Joey</h1>
<p class="tagline">A baby tracker that stays with your family.</p>
<p class="lede">Feeds, sleeps and nappies in a tap, made for 3am with a baby in one arm. Two parents see each other's entries as they happen, and none of it goes to anyone else's cloud.</p>
<div class="cta"><span class="soon">F-Droid coming soon</span><a class="btn peach" href="{GH}/little-joey">Follow it on GitHub</a></div>
<p class="fine">Free and open source, by Plenty Software. For Android.</p>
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
<p>A timeline of every feed, sleep and nappy, with who logged each one. Trends for the last week, month or since birth, and a sleep pattern map that shows the nights getting longer.</p>
<p>When the child health nurse asks how things are going, a clean PDF report has the totals, a day-by-day table and the questions you jotted down at 3am.</p>
</div>
<div class="shots">
<div class="phone xs"><img src="/img/little-joey/feed.webp" alt="The breastfeed timer with big Left and Right circles" width="540" height="1169" loading="lazy"></div>
<div class="phone xs"><img src="/img/little-joey/timeline.webp" alt="The timeline, with a 24-hour strip and who logged each entry" width="540" height="1169" loading="lazy"></div>
<div class="phone xs"><img src="/img/little-joey/trends.webp" alt="Trends: a sleep chart and the sleep pattern map" width="540" height="1169" loading="lazy"></div>
</div>
</div></section>

<section class="section"><div class="wrap">
<h2>What's in it</h2>
<p class="intro">The first version covers the everyday. The rest is on the way. Any tracker you don't need can be switched off, and it disappears everywhere.</p>
<div class="lists">
<div class="card"><p class="eyebrow label-tint">First version</p><ul>
<li>Breastfeed timer that remembers the last side</li><li>Bottles: formula, expressed, mixed or donor, in mL</li>
<li>Sleep timer, wake windows and night wakings</li><li>Nappies in one tap, with colour and rash if you want</li>
<li>Pump timer, tummy time, bath, temperatures and medicines given</li><li>Twins and siblings, with "log for both"</li>
<li>Lock-screen timer, widgets and Quick Settings tiles</li><li>Contraction timer, kick counter and due date countdown</li>
<li>CSV export and a PDF report for the nurse or GP</li></ul></div>
<div class="card later"><p class="eyebrow label-tint">We're working on it</p><ul>
<li>Solids and allergen introduction</li><li>Milk stash, with use-by reminders</li>
<li>Growth charts and the immunisation schedule</li><li>Moments: firsts, photos and a baby book</li>
<li>Grandparents and carers, with their own access</li><li>Import from Baby Buddy and other trackers</li>
<li>Home Assistant: nursery temperature and night-feed lamps</li><li>Wear OS watch app</li></ul></div>
</div>
</div></section>

<section class="section"><div class="wrap">
<div class="cards two">
<div class="card blue"><h3>Three ways to share</h3><p><b>Just this phone</b> works with nothing else. <b>Phone to phone</b> keeps two parents in step over your own Wi-Fi. <b>Plenty Connect</b> is there for households that run one, and adds Home Assistant later on.</p></div>
<div class="card"><h3>Records, not advice</h3><p>Little Joey writes things down and shows them back to you. It never gives medical advice or works out doses. Where it matters, it links to Healthdirect, Red Nose, ASCIA and PANDA.</p></div>
</div>
</div></section>
'''
    page('/little-joey/', 'Little Joey: a baby tracker that stays with your family',
         'Little Joey by Plenty Software: feeds, sleeps and nappies in a tap, two parents in step, and nothing on anyone '
         'else’s cloud. Coming soon.', 'joey', body, 'joey')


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
    host, fp = REPOS['tracker']
    body = f'''
<section class="page-hero tracker"><div class="wrap">
<div class="text">
<img class="logo" src="/brand/price-tracker.svg" alt="Price Tracker logo" width="96" height="96">
<h1>Price Tracker</h1>
<p class="tagline">Watch a price at every shop. Buy when it's right.</p>
<p class="lede">A free, open-source app for Android. Add a link from each shop that has what you want. It checks the prices every day and tells you when one moves.</p>
<div class="cta"><a class="btn yellow" href="/download/#repo-tracker" data-fdroid="{intent(host, fp)}">Get it on F-Droid</a><a class="btn ghost" href="{GH}/plenty-price-tracker">GitHub</a></div>
<p class="fine">No F-Droid yet? <a href="{FDROID_APK}">Download F-Droid</a> first.</p>
</div>
</div></section>

<section class="showcase"><div class="wrap">
<img src="/img/price-tracker-showcase.webp" alt="Price Tracker on three phones: the things being watched with their best prices, a laptop's price history at three shops, and the archive of things bought" width="1600" height="900" loading="lazy">
<p class="fine">Example things and prices.</p>
</div></section>

<section class="section"><div class="wrap">
<h2>How it works</h2>
<ul class="cards">
<li class="card"><div class="num">1</div><h3>Add the links</h3><p>Found a laptop at three shops? Paste the three links, or share each page from your browser.</p></li>
<li class="card"><div class="num">2</div><h3>It checks every day</h3><p>Your phone looks at each shop's page and keeps the price.</p></li>
<li class="card"><div class="num">3</div><h3>It tells you</h3><p>You get a notification when the price changes, with the cheapest shop.</p></li>
</ul>
</div></section>

<section class="section"><div class="wrap">
<h2>What's in it</h2>
<ul class="cards">
<li class="card"><h3>The best price now</h3><p>Each thing you're watching, its lowest price, which shop has it and what changed.</p></li>
<li class="card"><h3>Alerts you choose</h3><p>Any change, your price, on sale, the lowest yet, or back in stock.</p></li>
<li class="card"><h3>Price history</h3><p>One chart with a line for each shop, over 30 days, 3 months or all of it.</p></li>
<li class="card"><h3>Not just one shop</h3><p>Works from a shop's own web page, so you're not stuck with a set list.</p></li>
<li class="card"><h3>Archive</h3><p>What you bought, what you paid and what you saved.</p></li>
<li class="card"><h3>Sync, if you want it</h3><p>Your own Plenty Connect server, your other phone over Wi-Fi, or a folder.</p></li>
<li class="card"><h3>Yours to take</h3><p>Backups, a spreadsheet of every price, and an easy move to a new phone.</p></li>
<li class="card"><h3>No ads, no account</h3><p>No sponsored results and no shopping links that earn us money.</p></li>
</ul>
<p class="fine">Some shops turn apps away. For those, you can open the shop's page in the app and read the price with it, or type the price in yourself.</p>
</div></section>

<section class="section"><div class="wrap narrow">
<p class="quote"><b>What you're watching is your business.</b> Your phone visits the shops you add, the way a browser does. Nothing goes to Plenty Software. <a href="{GH}/plenty-price-tracker#privacy">More about privacy</a>.</p>
</div></section>

<section class="section"><div class="wrap">
<div class="cards two">
<div class="card"><h3>Android</h3><p>It's a beta (versions 0.x), so back up anything important. Price Tracker has its own F-Droid repo: <a href="/download/#repo-tracker">add it to F-Droid</a>. Every release is on <a href="{GH}/plenty-price-tracker/releases">GitHub</a> too, signed with the same key.</p></div>
<div class="card"><h3>iPhone and iPad</h3><p>Planned for later, after Android.</p></div>
</div>
<p class="fine">Buying groceries? <a href="/restock/">Restock</a> is made for Coles, Woolworths and Aldi. Price Tracker isn't connected to, or endorsed by, any shop.</p>
</div></section>
'''
    page('/price-tracker/', 'Price Tracker: watch a price at every shop', 'Price Tracker checks the price of anything, '
         'at every shop you add, and tells you when it moves. Free and open source.', 'tracker', body)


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
<h2>The apps</h2>
<p>Each app has its own privacy policy, and the same promises: no accounts, no ads, no tracking, and nothing about you sent to the people who make it, unless you choose to send it (feedback, for example).</p>
<p>Plenty Connect and the Restock server are servers you run yourself. What your phones sync goes to your server, and nowhere else. Nobody at Plenty Software can see it.</p>
<ul>
<li><a href="https://apps.plentysoftware.org/privacy/">Plenty Apps privacy policy</a></li>
<li><a href="{GH}/Restock/blob/main/PRIVACY.md">Restock privacy policy</a></li>
<li><a href="{GH}/plenty-price-tracker#privacy">Price Tracker privacy</a></li>
<li><a href="{GH}/plenty-apps/blob/main/SECURITY.md">How the Plenty apps keep your data private (security and privacy)</a></li>
<li><a href="/standard/">The Plenty Software Standard</a>, the promises every app keeps</li>
</ul>
<h2>Email</h2>
<p>If you email <a href="mailto:support@plentysoftware.org">support@plentysoftware.org</a>, we use your message only to reply to you. We never share it or add you to a mailing list. When you use Send feedback in a Plenty app, the app's version, your phone's model and its Android version go in only if you tick the box, and the email shows exactly what's added before you send it.</p>
<h2>Questions</h2>
<p>Email <a href="mailto:support@plentysoftware.org">support@plentysoftware.org</a>. To report a security problem, see <a href="/.well-known/security.txt">security.txt</a>.</p>
<p class="fine">Last updated 9 December 2026.</p>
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


def apps_moved():
    """The old /apps/ page now lives on apps.plentysoftware.org."""
    os.makedirs(os.path.join(ROOT, 'apps'), exist_ok=True)
    with open(os.path.join(ROOT, 'apps', 'index.html'), 'w') as f:
        f.write(f'''<!doctype html>
<html lang="en-AU"><head><meta charset="utf-8"><title>Plenty Apps</title>
<meta http-equiv="refresh" content="0; url={APPS_SITE}"><link rel="canonical" href="{APPS_SITE}"></head>
<body><p>Plenty Apps has moved to <a href="{APPS_SITE}">apps.plentysoftware.org</a>.</p></body></html>
''')


# ---------------------------------------------------------------- Protect
# Plain-English privacy and security help for Australians. Keep the words simple: most readers have never
# thought about this before. Only link to official or Australian sources, and re-check every phone number,
# link and fact before changing them (see CHECKED).
CHECKED = 'December 2026'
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
    'bankwest_vc': 'https://www.bankwest.com.au/virtual-cards',
    'applepay': 'https://www.apple.com/au/apple-pay/',
    'gwallet': 'https://wallet.google/',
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
}
PICKS = {'bitwarden', 'ente', 'signal'}


def app_row(key, pick=None):
    name, logo, url, domain, text = APPS[key]
    is_pick = key in PICKS if pick is None else pick
    badge = '<span class="pick">Our pick</span>' if is_pick else ''
    return (f'<a class="approw" href="{url}"><img src="/img/apps/{logo}" alt="" width="48" height="48">'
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
]
OTHER = [('apps', 'Recommended apps', '')]
NEXT = '<span class="go">Read more →</span>'
CHECKED_NOTE = (f'<p class="fine checked">Checked {CHECKED}. Services change, so if something’s out of date, tell us at '
                '<a href="mailto:support@plentysoftware.org">support@plentysoftware.org</a>. This is general information, '
                'not legal or financial advice.</p>')


def gpage(slug, title, lede, body, desc, related=()):
    links = ''.join(f'<li><a href="/protect/{s}/">{e(t)} →</a></li>' for s, t, _ in DOS + GUIDES + OTHER if s in related)
    side = f'<div class="card"><h3>Read next</h3><ul class="next">{links}</ul></div>' if links else ''
    html_ = f'''
<section class="ghero"><div class="wrap">
<p class="crumbs"><a href="/protect/">Stay safe online</a> › {e(title)}</p>
<h1>{e(title)}</h1>
<p class="lede">{lede}</p>
</div></section>
<div class="wrap gwrap">
<article class="gmain prose">{body}
{CHECKED_NOTE}
</article>
<aside class="gside">
<div class="card urgent"><h3>Something wrong right now?</h3><p>Scammed or hacked: Australian Cyber Security Hotline, 24/7</p>{HOTLINE}<p>ID stolen: IDCARE, free, weekdays</p>{IDCARE}<p><a href="/protect/#help">More help →</a></p></div>
{side}
</aside>
</div>
'''
    page(f'/protect/{slug}/', f'{title}: Stay safe online', desc, 'protect', html_)


def steps(items):
    return '<ol class="gsteps">' + ''.join(f'<li><h3>{t}</h3><p>{b}</p></li>' for t, b in items) + '</ol>'


def webbtn(key, text):
    return f'<a class="webbtn" href="{L[key]}">{text} ↗</a>'


def protect_home():
    dos = ''.join(f'<a class="do" href="/protect/{s}/"><span class="n">{i}</span><span><b>{e(t)}</b><span>{e(d)}</span></span></a>'
                  for i, (s, t, d) in enumerate(DOS, 1))
    guides = ''.join(f'<a class="card linkcard" href="/protect/{s}/"><h3>{e(t)}</h3><p>{e(d)}</p>{NEXT}</a>'
                     for s, t, d in GUIDES)

    def item(key, name, where, text):
        return f'<li><a href="{L[key]}">{name}</a> <span class="where">{where}</span><p>{text}</p></li>'
    body = f'''
<section class="hero"><div class="wrap ptop">
<div class="hero-text">
<span class="shield big" aria-hidden="true">{SHIELD}</span>
<p class="eyebrow">Protect · For all Australians</p>
<h1>Stay safe online</h1>
<p class="tagline-p">{TAGLINE}</p>
<p class="lede">{PROTECT_LINE}</p>
</div>
<nav class="card toc" aria-label="On this page"><h2>On this page</h2><ul>
<li><a href="#help">Something wrong right now?</a></li><li><a href="#now">Do these now</a></li>
<li><a href="#guides">If something’s gone wrong</a></li><li><a href="#apps">Apps we recommend</a></li>
<li><a href="#contacts">Who to contact</a></li><li><a href="#learn">Learn more</a></li></ul></nav>
</div></section>

<div class="wrap">
<section class="help" id="help" aria-labelledby="help-h">
<h2 id="help-h">{WARN_ICON}Something wrong right now?</h2>
<p class="sub">Do these first. You can read the guides once you’re safe.</p>
<div class="help-grid">
<div class="hcard"><h3>Money gone, or you gave out bank or card details</h3><p>Call your bank straight away. Only use the number on the back of your card, in your bank’s own app, or on its official website.</p><p><b>Never</b> use a number or link from a phone call, text or email, even if it looks real.</p></div>
<div class="hcard"><h3>Scammed, hacked, or something just feels wrong</h3><p>Call the Australian Cyber Security Hotline. They’ll tell you what to do next.</p>{HOTLINE}<p class="small">1300 292 371 · free · 24 hours, 7 days</p>{webbtn('acsc', 'cyber.gov.au')}</div>
<div class="hcard"><h3>Someone has your licence, passport, Medicare or other ID details</h3><p>Call IDCARE. They’ll make a plan with you, for free.</p>{IDCARE}<p class="small">{IDCARE_HOURS}</p>{webbtn('idcare', 'idcare.org')}</div>
<div class="hcard"><h3>Ban your credit file</h3><p>If your ID details got out, a ban stops anyone getting a loan or credit card in your name. It’s free and lasts 21 days, and you can make it longer. Ask both.</p><div class="btnrow">{webbtn('experian_ban', 'Experian')}{webbtn('equifax', 'Equifax')}</div></div>
<div class="hcard"><h3>Someone is sharing, or threatening to share, images of you</h3><p>Report it to the eSafety Commissioner. They can help get it taken down.</p>{webbtn('esafety_report', 'esafety.gov.au/report')}</div>
<div class="hcard"><h3>In danger right now?</h3><p>Call <b>000</b>.</p><p>Struggling after a scam? Lifeline is there any time on <a href="tel:131114">13 11 14</a>.</p>{webbtn('lifeline', 'lifeline.org.au')}</div>
</div>
</section>

<section class="section" id="now"><h2>Do these now, before anything goes wrong</h2>
<p class="intro">Most people don’t think about this until it’s too late. Do these once, over a weekend, and you’re safer than most. Tap each one for an easy how-to.</p>
<div class="dos">{dos}</div>
</section>

<section class="section" id="guides"><h2>If something’s gone wrong</h2>
<p class="intro">Step-by-step guides, in plain English.</p>
<div class="cards">{guides}</div>
</section>

<section class="section" id="apps"><h2>Apps we recommend</h2>
<p class="intro">Free apps we use ourselves. Nobody pays us to list them, and we don’t earn anything if you sign up.</p>
{app_rows('bitwarden', 'ente', 'simplelogin', 'signal')}
<div class="cta"><a class="btn" href="/protect/apps/">See all recommended apps</a></div>
</section>

<section class="section" id="contacts"><h2>Who to contact</h2>
<p class="intro">Official, free services.</p>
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
</section>

<section class="section" id="learn"><h2>Learn more</h2>
<p class="intro">Where we go to learn and keep up. All free.</p>
<div class="cards two">
<div class="card"><h3>Guides and courses</h3><ul class="plain">
<li>{a('acsc', 'cyber.gov.au')}, guides from the Australian Signals Directorate</li>
<li>{a('esafety_guide', 'The eSafety Guide')}, privacy settings for every common app</li>
<li>{a('ssd', 'Surveillance Self-Defense')}, from the Electronic Frontier Foundation</li>
<li>{a('pg', 'Privacy Guides')}</li>
<li>{a('techlore', 'Techlore')}, videos and the free Go Incognito course</li>
<li>{a('choice', 'CHOICE')}, on privacy and scams</li></ul></div>
<div class="card"><h3>News, podcasts and rights groups</h3><ul class="plain">
<li>{a('troy', 'Troy Hunt')}, {a('itnews', 'iTnews')} and {a('cyberdaily', 'Cyber Daily')}, from Australia</li>
<li>{a('bleeping', 'BleepingComputer')} and {a('krebs', 'Krebs on Security')}</li>
<li>{a('risky', 'Risky Business')}, an Australian security podcast</li>
<li>{a('efa', 'Electronic Frontiers Australia')} and {a('drw', 'Digital Rights Watch')}</li></ul></div>
</div>
{CHECKED_NOTE}
</section>
</div>
'''
    page('/protect/', 'Stay safe online: Plenty Software',
         'Plain-English privacy and security help for all Australians: where to start, who to call, where to report, '
         'and what to do after a data breach, scam or hack.', 'protect', body)


EGGS = '''<h2>Don’t keep all your eggs in one basket</h2>
<p>Keep your two-step codes in a <b>different app, from a different company</b>, to your password manager. For example: Bitwarden for passwords, and Ente Auth or Proton Authenticator for codes.</p>
<p>Some password managers can hold your codes too, and that’s still far better than no codes at all. But if one company ever has a problem, it can’t expose both your passwords and your codes at once.</p>
<p>Your <b>email account</b> matters most, because it can reset every other password. Give it its own long password and the strongest two-step sign-in it offers.</p>'''


def protect_pages():
    protect_home()

    gpage('apps', 'Recommended apps',
          'Free apps we use and trust. Nobody pays us to list them, and we don’t earn anything if you sign up.',
          f'''
<h2>Passwords</h2>
<p>One app remembers every password, so every account gets its own. <a href="/protect/passwords/">How to use a password manager</a>.</p>
{app_rows('bitwarden', 'protonpass', 'keepassxc')}
<h2>Two-step codes</h2>
<p>An app that makes the 6-digit codes for two-step sign-in. <a href="/protect/two-factor/">How two-step sign-in works</a>.</p>
{app_rows('ente', 'protonauth', 'bwauth')}
{EGGS}
<h2>Email aliases</h2>
<p>A different email address for every shop, all landing in your normal inbox. <a href="/protect/email-aliases/">How email aliases work</a>.</p>
{app_rows('simplelogin', 'addy')}
<p>Using Proton Pass? It can make aliases too, so you may not need a separate one.</p>
<h2>Messages and calls</h2>
<p>For chatting with family and friends without a social media company reading along. <a href="/protect/social-media/">More about social media</a>.</p>
{app_rows('signal')}
''', 'The free privacy and security apps we recommend: password managers, authenticator apps, email aliases and messaging.',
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
<p>Some Australian banks can make a separate card number in their app just for online shopping. Some are single-use: they stop working after one purchase, so a stolen number is useless. Bankwest is one example ({a('bankwest_vc', 'Bankwest virtual cards')}). Ask your own bank, or look in its app, for “virtual card”.</p>
<h2>Option 3: Apple Pay or Google Pay at the checkout</h2>
<p>Where a shop offers them, Apple Pay and Google Pay pay with a stand-in number instead of your real card number. Set them up in your phone’s wallet app.</p>
<h2>Option 4: PayPal, if you’d rather a known name</h2>
<p>With PayPal, the shop never sees your card number. But PayPal itself collects a lot about you. Its own {a('paypal_privacy', 'privacy statement')} says it may work out things like your income, shopping habits and creditworthiness, can get information about you from data brokers, and shares information with advertising and marketing partners. It works, but it isn’t private.</p>
<h2>Avoid buy now, pay later</h2>
<p>Buy now, pay later services are another company holding your details and your spending habits, and late fees add up. Use a card instead.</p>
<h2>Good to know</h2>
<ul><li>Never type card details into a page you opened from a link in an email or text. Go to the shop’s website yourself.</li>
<li>Don’t let websites save your card unless you really need them to.</li>
<li>Check your bank statements every month. Call your bank on the number on your card about anything you don’t recognise.</li></ul>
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
<p>Using Proton Pass? It can make aliases too, so you may not need a separate one.</p>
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


if __name__ == '__main__':
    home(); download(); about(); standard(); joey(); restock(); tracker(); privacy(); protect_pages(); not_found(); apps_moved()
    print('done')
