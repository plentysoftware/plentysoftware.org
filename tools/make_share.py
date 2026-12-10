#!/usr/bin/env python3
"""Makes the link preview pictures (the card that shows when someone shares a plentysoftware.org link in Messages,
Signal, Facebook, Discord and so on), plus the PNG icons phones and browsers ask for.

Run from the repo's root after changing a logo or the wording below:  python3 tools/make_share.py
Needs:  pip install playwright && playwright install chromium   (only on the computer that runs this, not the site)

Writes:
  public/img/share/<card>.jpg    1200 x 630, one per section (make_pages.py picks the right one for each page)
  public/apple-touch-icon.png    180 x 180, for iPhone home screens and iMessage link previews
  public/favicon.ico             for browsers and apps that only look for /favicon.ico
  public/brand/icon-192.png, icon-512.png
"""
import html
import io
import os
import pathlib

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent / 'public'
OUT = ROOT / 'img' / 'share'
e = html.escape

# name: (logo, eyebrow, headline, line under it, word in the headline to colour)
# The words come straight from each page, so the card matches what people see when they open the link.
CARDS = {
    'plenty-software': (None, 'Plenty Software', 'Free, open-source apps that stay yours.',
                        'No accounts, no ads and no tracking.', 'yours.'),
    'plenty-apps': ('brand/plenty-apps.svg', 'Plenty Apps', 'Everyday apps, one look.',
                    'For the things you do every day. Take one or take them all.', 'one look.'),
    'plenty-connect': ('brand/icons/connect.svg', 'Plenty Connect', 'Your household\'s own server.',
                       '', 'own server.'),
    'restock': ('brand/restock.svg', 'Restock', 'Half price? Prove it.',
                'Tells you when a special is real, when to wait, and when to swap.', 'Prove it.'),
    'price-tracker': ('brand/price-tracker.svg', 'Price Tracker', 'Watch a price at every shop.',
                      'Buy when it\'s right.', 'every shop.'),
    'little-joey': ('brand/little-joey.svg', 'Little Joey', 'A baby tracker that stays with your family.',
                    'Feeds, sleeps and nappies in a tap. Coming soon.', 'your family.'),
    'privacy-tools': ('brand/plenty-protect.svg', 'Privacy Tools', 'Stay safe online',
                      'Most of us were never taught how. Here’s how, in plain English.', 'safe online'),
}

WALL = ['talk', 'calendar', 'notes', 'to-do', 'clock', 'weather', 'mail', 'maps', 'camera', 'gallery', 'music',
        'files', 'connect', 'calculator', 'wallet', 'budget', 'recipes', 'plants', 'warranty', 'voice-recorder']

CSS = f'''
@font-face{{font-family:Inter;font-weight:500;src:url({(ROOT / 'fonts/inter-latin-500-normal.woff2').as_uri()})}}
@font-face{{font-family:Inter;font-weight:700;src:url({(ROOT / 'fonts/inter-latin-700-normal.woff2').as_uri()})}}
@font-face{{font-family:SG;font-weight:700;src:url({(ROOT / 'fonts/space-grotesk-latin-700-normal.woff2').as_uri()})}}
*{{box-sizing:border-box;margin:0}}
html,body{{width:1200px;height:630px;overflow:hidden}}
body{{background:radial-gradient(900px 600px at 85% 40%,#123063 0%,#0B1D3A 45%,#08142A 100%);color:#E8EEF6;
  font-family:Inter,sans-serif;position:relative}}
.bar{{position:absolute;left:0;top:0;bottom:0;width:14px;background:#3DDC97}}
.text{{position:absolute;left:84px;top:0;bottom:96px;width:640px;display:flex;flex-direction:column;justify-content:center}}
.eyebrow{{font-weight:700;font-size:26px;letter-spacing:.12em;text-transform:uppercase;color:#3DDC97}}
h1{{font-family:SG;font-weight:700;font-size:66px;line-height:1.06;letter-spacing:-.02em;color:#fff;margin-top:22px}}
h1 .m{{color:#3DDC97}}
p{{font-weight:500;font-size:30px;line-height:1.35;color:#B9C6D8;margin-top:26px}}
.foot{{position:absolute;left:84px;bottom:52px;display:flex;align-items:center;gap:16px;font-weight:700;
  font-size:26px;color:#fff}}
.foot img{{width:48px;height:48px}}
.foot span{{color:#93A5BD;font-weight:500}}
.logo{{position:absolute;right:96px;top:50%;width:340px;height:340px;margin-top:-170px;border-radius:76px;
  box-shadow:0 30px 80px rgba(0,0,0,.45),0 0 0 1px rgba(255,255,255,.08)}}
.wall{{position:absolute;right:-70px;top:-90px;width:520px;display:grid;grid-template-columns:repeat(4,112px);gap:20px;
  transform:rotate(-12deg)}}
.wall img{{width:112px;height:112px;border-radius:26px;box-shadow:0 12px 30px rgba(0,0,0,.4)}}
.wall .d1{{opacity:.95}}.wall .d2{{opacity:.6}}.wall .d3{{opacity:.35}}
.shield{{position:absolute;right:150px;top:50%;width:250px;height:250px;margin-top:-125px;border-radius:58px;
  box-shadow:0 30px 90px rgba(0,0,0,.7),0 0 0 10px rgba(8,20,42,.85)}}
'''


def card(logo, eyebrow, headline, line, accent):
    h = e(headline)
    if accent and h.endswith(e(accent)):
        h = h[:-len(e(accent))] + f'<span class="m">{e(accent)}</span>'
    if logo:
        art = f'<img class="logo" src="{(ROOT / logo).as_uri()}">'
    else:
        dims = ['d1', 'd2', 'd3']
        tiles = ''.join(f'<img class="{dims[(i + i // 4) % 3]}" src="{(ROOT / "brand/icons" / (n + ".svg")).as_uri()}">'
                        for i, n in enumerate(WALL))
        art = f'<div class="wall">{tiles}</div><img class="shield" src="{(ROOT / "brand/plenty-apps-icon.svg").as_uri()}">'
    foot_logo = (ROOT / 'brand/plenty-apps-icon.svg').as_uri()
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="bar"></div>{art}
<div class="text"><div class="eyebrow">{e(eyebrow)}</div><h1>{h}</h1>{f'<p>{e(line)}</p>' if line else ''}</div>
<div class="foot"><img src="{foot_logo}">Plenty Software <span>plentysoftware.org</span></div>
</body></html>'''


def icon_png(page, size):
    svg = (ROOT / 'brand/plenty-apps-icon.svg').as_uri()
    page.set_viewport_size({'width': size, 'height': size})
    page.set_content(f'<html><body style="margin:0;background:#08142A"><img src="{svg}" '
                     f'style="width:{size}px;height:{size}px;display:block"></body></html>')
    page.wait_for_load_state('networkidle')
    return Image.open(io.BytesIO(page.screenshot())).convert('RGB')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={'width': 1200, 'height': 630})
        for name, spec in CARDS.items():
            src = OUT / f'.{name}.html'
            src.write_text(card(*spec))
            page.goto(src.as_uri())
            page.evaluate('document.fonts.ready')
            page.wait_for_timeout(150)
            png = Image.open(io.BytesIO(page.screenshot())).convert('RGB')
            src.unlink()
            png.save(OUT / f'{name}.jpg', quality=90, optimize=True, progressive=True)
            print('wrote', OUT / f'{name}.jpg')
        icon_png(page, 180).save(ROOT / 'apple-touch-icon.png', optimize=True)
        icon_png(page, 192).save(ROOT / 'brand/icon-192.png', optimize=True)
        icon_png(page, 512).save(ROOT / 'brand/icon-512.png', optimize=True)
        icon_png(page, 256).save(ROOT / 'favicon.ico', sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
        b.close()
    print('done')


if __name__ == '__main__':
    main()
