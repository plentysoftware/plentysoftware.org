<p align="center"><img src="public/brand/plenty-apps-icon.svg" width="96" height="96" alt="Plenty Apps logo"></p>
<h1 align="center">plentysoftware.org</h1>
<p align="center">The website for Plenty Software: <b>Plenty Apps</b> and <b>Restock</b>.</p>

---

Plain HTML and CSS, with no framework, no build step, no JavaScript, no cookies and no trackers. Cloudflare Workers
serves the files in `public/` as static assets, and every push to `main` goes live.

| Page | File |
|---|---|
| Home (the two front doors) | `public/index.html` |
| Plenty Apps | `public/apps/index.html` |
| Restock | `public/restock/index.html` |
| Privacy | `public/privacy/index.html` |
| Not found | `public/404.html` |

- `public/_headers`: security headers (a strict Content-Security-Policy, HSTS, no referrer, no framing).
- `public/.well-known/security.txt`: where to report security problems. Renew `Expires` each year.
- `wrangler.jsonc`: the Cloudflare Workers settings (static files only, no server code).

Each app's full page, with its current version, stays on the
[Plenty Apps F-Droid site](https://d-plenty.github.io/plenty-fdroid/) and [Restock's GitHub page](https://github.com/d-plenty/Restock),
so they're never out of date here.

Contact: support@plentysoftware.org

## Licence

GPL-3.0. See [LICENSE](LICENSE).
