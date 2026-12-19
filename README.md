<p align="center"><img src="public/brand/plenty-apps-icon.svg" width="96" height="96" alt="Plenty Apps logo"></p>
<h1 align="center">plentysoftware.org</h1>
<p align="center">The website for Plenty Software: <b>Plenty Apps</b>, <b>Restock</b>, <b>Little Joey</b>, <b>Plenty Refuel</b> and <b>Privacy Tools</b>.</p>

---

Plain HTML and CSS, with no framework, no cookies and no trackers; the only JavaScript is two small files of our own (`a11y.js` for the Accessibility panel, `fdroid.js` for the Add to F-Droid buttons). Cloudflare Workers
serves the files in `public/` as static assets, and every push to `main` goes live.

| Page | File |
|---|---|
| Home (the front doors) | `public/index.html` |
| Download (every F-Droid repo) | `public/download/index.html` |
| About (credits and the Standard in short) | `public/about/index.html` |
| The Plenty Software Standard (public) | `public/standard/index.html` |
| Little Joey | `public/little-joey/index.html` |
| Plenty Refuel | `public/refuel/index.html` |
| Plenty Apps | `public/apps/index.html` |
| Restock | `public/restock/index.html` |
| Price Tracker (moved into Plenty Apps with 0.21.0: this page sends people to /apps/price-tracker/) | `public/price-tracker/index.html` |
| Privacy Tools (privacy and security help: overview, help, guides, recommended apps) | `public/protect/` |
| Privacy | `public/privacy/index.html` |
| Plenty Apps (the app list, every app's page, Plenty Connect, Help, Credits, their privacy policy) | `public/apps/`, built by `tools/make_apps.py` |
| Not found | `public/404.html` |

- `public/img/share/`: the link preview pictures (the card that shows when a link is shared in Messages, Signal,
  Facebook and so on), one per part of the site, plus `public/apple-touch-icon.png`, `public/favicon.ico` and
  `public/brand/icon-*.png`. Made by `python3 tools/make_share.py` (needs Playwright); run it again after changing a
  logo or the card wording, then `python3 tools/make_pages.py`.
- `public/_headers`: security headers (a strict Content-Security-Policy, HSTS, no referrer, no framing).
- `public/.well-known/security.txt`: where to report security problems. Renew `Expires` each year.
- `wrangler.jsonc`: the Cloudflare Workers settings (static files only, no server code).

The Plenty Apps pages (`/apps/`) aren't kept in this repo: the Deploy workflow builds them every hour from the
[plenty-fdroid](https://github.com/plentysoftware/plenty-fdroid) repo's app list and pictures, with each app's newest
version from the F-Droid repo (which stays at apps.plentysoftware.org/repo). To see them locally, clone plenty-fdroid
next to this repo and run `python3 tools/make_apps.py ../plenty-fdroid` (needs `pip install qrcode`).

Contact: support@plentysoftware.org

## Licence

GPL-3.0-or-later. See [LICENSE](LICENSE).
