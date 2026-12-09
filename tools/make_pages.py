#!/usr/bin/env python3
"""Writes every page of plentysoftware.org into public/, with one top bar, footer and Accessibility panel.

Run from the repo's root:  python3 tools/make_pages.py
The words live here; the look lives in public/site.css. No inline styles (the site's Content-Security-Policy blocks them).
"""
import html
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public')
CSS = '/site.css?v=20261209t'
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
    dl = ' aria-current="page"' if current == 'download' else ''
    return f'''<header class="top"><div class="wrap bar">
<a class="brand" href="/"><img src="/brand/plenty-apps-icon.svg" alt="" width="36" height="36">Plenty Software</a>
<nav class="nav" id="nav" aria-label="Main">
<div class="prod">{prod}</div>
<span class="sep" aria-hidden="true"></span>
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
<nav aria-label="More"><a href="{APPS_SITE}">Plenty Apps</a><a href="/restock/">Restock</a><a href="/price-tracker/">Price Tracker</a><a href="/little-joey/">Little Joey</a><a href="/about/">About</a><a href="/download/">Download</a><a href="/privacy/">Privacy</a><a href="{GH}">GitHub</a><a href="mailto:support@plentysoftware.org">Contact</a></nav>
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
<section class="connect-band" aria-labelledby="band-connect">
<img src="/brand/icons/connect.svg" alt="" width="84" height="84">
<div class="txt">
<p class="eyebrow">Plenty Connect Server</p>
<h2 id="band-connect">Connecting your household and all your favourite apps</h2>
<p class="body">One small server at home keeps every phone in the house in step: Plenty Apps, Restock, Price Tracker and soon Little Joey. It runs on a NAS or any spare computer, and your family's things never leave it.</p>
</div>
<div class="cta"><a class="btn small" href="{CONNECT}">See Plenty Connect</a><a class="btn ghost small" href="{CONNECT_GUIDE}">Set it up</a></div>
</section>

<div class="doors">
<a class="door apps" href="{APPS_SITE}">
<img class="logo" src="/brand/plenty-apps-icon.svg" alt="" width="64" height="64">
<h2>Plenty Apps</h2>
<p class="tag">Everyday apps, one look.</p>
<p class="body">Apps for the everyday things on your phone. They look and work the same, back up the same way, and can share one server at home. Take one or take them all.</p>
<span class="strip">{strip}</span>
<span class="go">See all 22 apps →</span>
</a>
<a class="door restock" href="/restock/">
<img class="logo" src="/brand/restock.svg" alt="" width="64" height="64">
<h2>Restock</h2>
<p class="tag">Half price? Prove it.</p>
<p class="body">Watches Coles, Woolworths and Aldi, and tells you when a special is real, when to wait, and when to swap.</p>
<span class="go">See Restock →</span>
</a>
<a class="door tracker" href="/price-tracker/">
<img class="logo" src="/brand/price-tracker.svg" alt="" width="64" height="64">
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


if __name__ == '__main__':
    home(); download(); about(); standard(); joey(); restock(); tracker(); privacy(); not_found(); apps_moved()
    print('done')
