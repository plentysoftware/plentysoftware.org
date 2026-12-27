#!/usr/bin/env python3
"""Checks the built site in public/ before it is deployed. Any fault stops the deploy.

    python3 tools/check_site.py [public]

1. Every link and picture on every page points at a file that exists, and every #place on a page of ours exists.
2. No inline code: no <style>, no style="", no script without a file, no on...="" handlers, no embedded data: pictures.
   (The Content-Security-Policy in public/_headers allows this site's own files only, so inline code would be blocked.)
3. Every page has its link-preview tags, with a picture that exists, a canonical address and the news feed links.
4. The news feeds are well-formed, and every item has a title, a link and a date.
5. Nothing private: no home folders, private network addresses, test devices or working notes. More words to refuse
   can be given in PRIVATE_WORDS (one per line, kept as a secret, never in this repo).
6. No phone numbers outside Privacy Tools (which lists Australia's official helplines).
7. Addresses never break: every address in tools/urls.txt (every one this site has ever published) is still served or
   redirected, with any #place it lists, and every page the build wrote is in that list.
"""
import html, os, re, sys
import xml.etree.ElementTree as ET

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public'))
faults = []


def fault(where, what):
    faults.append('%s: %s' % (where, what))


def target(path):
    """The file a site address is served from, or None."""
    path = path.split('#')[0].split('?')[0]
    t = os.path.join(ROOT, path.lstrip('/'))
    for c in (t, os.path.join(t, 'index.html'), t.rstrip('/') + '.html'):
        if os.path.isfile(c):
            return c
    return None


pages = {}
for d, _, files in os.walk(ROOT):
    for name in files:
        if name.endswith('.html'):
            f = os.path.join(d, name)
            pages[f] = open(f, encoding='utf-8').read()
ids = {f: set(re.findall(r'\sid="([^"]+)"', t)) for f, t in pages.items()}
redirects = set()
moved = {}
if os.path.exists(os.path.join(ROOT, '_redirects')):
    for line in open(os.path.join(ROOT, '_redirects')):
        parts = line.split()
        if len(parts) >= 2 and not line.startswith('#'):
            redirects.add(parts[0].rstrip('/'))
            moved[parts[0].rstrip('/')] = parts[1]
            if len(parts) > 2 and parts[2] != '301':
                fault('_redirects', '%s moves with a %s: a page that moved moves for good (301)' % (parts[0], parts[2]))
            if not target(parts[1]):
                fault('_redirects', '%s goes to %s, which does not exist' % (parts[0], parts[1]))

PRIVATE = [r'/home/\w', r'/srv/\w', r'/tmp/\w', r'\b192\.168\.\d', r'\b10\.\d+\.\d+\.\d+\b', r'\b172\.(1[6-9]|2\d|3[01])\.\d+\.\d+\b',
           r'\bPixel \d', r'\bThinkPad\b', r'\blaptop-health\b', r'\bcoordinator\b', r'\bhelper rules\b', r"the inbox's", r'plenty-inbox', r'Inbox-log', r'\bClaude\b',
           r'Co-Authored-By', r'\bDeclan(?! Plenty)\b', r'[\w.+-]+@(?!plentysoftware\.org|submit\.spam\.acma\.gov\.au|servicesaustralia\.gov\.au)[\w-]+\.[\w.]+']
extra = [w.strip() for w in os.environ.get('PRIVATE_WORDS', '').splitlines() if w.strip()]
PHONE = re.compile(r'(?<![\w.#-])(?:\+61|0)[2-578](?:[ -]?\d){8}\b|\b1[38]00[ -]?\d{3}[ -]?\d{3}\b|\b13[ -]?\d{2}[ -]?\d{2}\b')

for f, text in sorted(pages.items()):
    rel = '/' + os.path.relpath(f, ROOT)
    here = rel[:-len('index.html')] if rel.endswith('/index.html') else rel
    # 1. links
    for attr, ref in re.findall(r'\s(href|src)="([^"]*)"', text):
        ref = html.unescape(ref)
        if re.match(r'^(https?:|mailto:|tel:|intent:)', ref):
            continue
        if ref.startswith('#'):
            if len(ref) > 1 and ref[1:] not in ids[f]:
                fault(rel, 'no place called %s on this page' % ref)
            continue
        if not ref.startswith('/'):
            fault(rel, '%s="%s" is not a whole address (start it with /)' % (attr, ref))
            continue
        t = target(ref)
        if not t:
            if ref.split('#')[0].split('?')[0].rstrip('/') not in redirects:
                fault(rel, '%s does not exist' % ref)
        elif '#' in ref and t in ids and ref.split('#', 1)[1] not in ids[t]:
            fault(rel, 'no place called #%s on %s' % (ref.split('#', 1)[1], ref.split('#')[0]))
    for srcset in re.findall(r'\ssrcset="([^"]*)"', text):
        for part in srcset.split(','):
            if not target(part.split()[0]):
                fault(rel, 'picture %s does not exist' % part.split()[0])
    # 2. no inline code
    if re.search(r'<style\b', text):
        fault(rel, 'a <style> block (move it into site.css)')
    if re.search(r'<[^<>]*\sstyle="', text):
        fault(rel, 'a style="" (build_site.py turns these into classes)')
    for m in re.finditer(r'<script\b([^>]*)>', text):
        if 'src="/' not in m.group(1):
            fault(rel, 'a script that is not one of this site\'s own files')
    if re.search(r'<[^<>]*\son[a-z]+="', text):
        fault(rel, 'an on...="" handler')
    if re.search(r'(src|href|srcset)="data:', text) or 'javascript:' in text:
        fault(rel, 'an embedded data: or javascript: address')
    for m in re.finditer(r'<(?:script|link|img|source)\b[^>]*\s(?:src|href)="(https?:)?//', text):
        if 'rel="canonical"' not in m.group(0) and 'rel="alternate"' not in m.group(0):
            fault(rel, 'a file loaded from another website: ' + m.group(0)[:80])
    # 3. link previews
    for need in ('og:title', 'og:description', 'og:url', 'og:image', 'og:image:width', 'og:image:alt', 'og:site_name', 'og:type'):
        if 'property="%s"' % need not in text:
            fault(rel, 'no %s tag' % need)
    for need in ('twitter:card', 'twitter:title', 'twitter:description', 'twitter:image'):
        if 'name="%s"' % need not in text:
            fault(rel, 'no %s tag' % need)
    for img in re.findall(r'(?:property="og:image"|name="twitter:image") content="([^"]*)"', text):
        if not re.match(r'^https://[^/]+/og/[\w/-]+\.jpg$', img):
            fault(rel, 'the preview picture must be a whole https address: ' + img)
        elif not target('/' + img.split('/', 3)[3]):
            fault(rel, 'the preview picture %s does not exist' % img)
    for need in ('rel="alternate" type="application/rss+xml"', 'rel="alternate" type="application/atom+xml"', 'rel="apple-touch-icon"', 'rel="icon"', 'name="theme-color"',
                 '<title>', 'name="description"'):
        if need not in text:
            fault(rel, 'no %s in the head' % need)
    if rel != '/404.html':
        m = re.search(r'<link rel="canonical" href="([^"]*)"', text)
        if not m:
            fault(rel, 'no canonical address')
        elif not m.group(1).endswith(here):
            fault(rel, 'the canonical address %s is not this page (%s)' % (m.group(1), here))
    # 5 and 6. nothing private, no phone numbers outside Privacy Tools
    words = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?s)<svg\b.*?</svg>', ' ', text)))
    for pat in PRIVATE:
        m = re.search(pat, words)
        if m:
            fault(rel, 'looks private (%s): …%s…' % (pat, words[max(0, m.start() - 40):m.end() + 40].replace('\n', ' ')))
    low = text.lower()
    for w in extra:
        if w.lower() in low:
            fault(rel, 'holds a word from PRIVATE_WORDS')
    if not rel.startswith('/protect/'):
        m = PHONE.search(words)
        if m:
            fault(rel, 'a phone number outside Privacy Tools: ' + m.group(0))

# 7. addresses never break
URLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'urls.txt')
listed = set()
for n, line in enumerate(open(URLS, encoding='utf-8'), 1):
    line = line.strip()
    if not line or line.startswith('#'):
        continue
    path, _, place = line.partition('#')
    listed.add(path.rstrip('/') or '/')
    where = 'tools/urls.txt line %d' % n
    f = target(path)
    if not f:
        dest = moved.get(path.rstrip('/'))
        if not dest:
            fault(where, '%s is no longer served and has no redirect: add it to MOVED in build_site.py, never take it away' % path)
            continue
        f = target(dest)
    if place and f in ids and place not in ids[f]:
        fault(where, 'no place called #%s on %s' % (place, path))
for f in pages:
    rel = '/' + os.path.relpath(f, ROOT)
    if rel == '/404.html' or not rel.endswith('/index.html'):
        continue
    route = rel[:-len('index.html')].rstrip('/') or '/'
    if route not in listed:
        fault(rel, 'a new page: add %s/ to tools/urls.txt, so its address is kept from now on' % ('' if route == '/' else route))

# 4. the feeds
for name, item, need in (('news/feed.xml', './channel/item', ('title', 'link', 'pubDate', 'guid', 'description')),
                         ('news/atom.xml', '{http://www.w3.org/2005/Atom}entry', ('{http://www.w3.org/2005/Atom}title', '{http://www.w3.org/2005/Atom}id', '{http://www.w3.org/2005/Atom}updated'))):
    f = os.path.join(ROOT, name)
    try:
        tree = ET.parse(f)
    except (OSError, ET.ParseError) as err:
        fault(name, 'not a well-formed feed: %s' % err)
        continue
    items = tree.getroot().findall(item)
    selfs = [e.get('href') for e in tree.getroot().iter('{http://www.w3.org/2005/Atom}link') if e.get('rel') == 'self']
    if selfs != ['https://plentysoftware.org/' + name]:
        fault(name, 'the feed must name its own address (https://plentysoftware.org/%s), not %s' % (name, selfs))
    if not items:
        fault(name, 'no items')
    for it in items:
        for n in need:
            if it.find(n) is None or not (it.find(n).text or '').strip():
                fault(name, 'an item without %s' % n.split('}')[-1])
for name in ('site.css', 'site.js', '_headers', '_redirects', 'robots.txt', 'favicon.ico', 'apple-touch-icon.png', '404.html', 'index.html'):
    if not os.path.isfile(os.path.join(ROOT, name)):
        fault(name, 'missing')
css = open(os.path.join(ROOT, 'site.css'), encoding='utf-8').read() if os.path.isfile(os.path.join(ROOT, 'site.css')) else ''
for ref in re.findall(r'url\(([^)]+)\)', css):
    ref = ref.strip('"\'')
    if ref.startswith('data:') or not ref.startswith('/') or not target(ref):
        fault('site.css', 'url(%s) is not a file of this site' % ref[:60])

for line in faults:
    print('::error::' + line)
print('%d pages checked, %d faults' % (len(pages), len(faults)))
sys.exit(1 if faults else 0)
