<p align="center"><img src="public/brand/plenty-apps-icon.svg" width="96" height="96" alt="Plenty Software logo"></p>
<h1 align="center">plentysoftware.org</h1>
<p align="center">The website for Plenty Software: <b>Plenty Apps</b>, <b>Plenty Connect</b>, <b>Plenty Core</b>, <b>Restock</b>, <b>Little Joey</b>, <b>Plenty Refuel</b>, the docs, the news and <b>Privacy Tools</b>.</p>

---

Plain HTML and CSS, with no framework, no cookies and no trackers; the only JavaScript is one small file of our own
(`site.js`: the look and accessibility panel, the menu, the larger picture view, the searches and the Add to F-Droid
buttons). Cloudflare Workers serves the files in `public/` as static assets, and every push to `main` goes live.

## How it is built

Every page is written by **`tools/build_site.py`** when the Deploy workflow runs: on a push to `main`, every hour, and
whenever [plenty-fdroid](https://github.com/plentysoftware/plenty-fdroid) has published a release. Nothing about a
release is typed in here by hand.

| What | Where it comes from |
|---|---|
| Each app's words, features, privacy, what syncs, what goes online, standout features, credits | plenty-fdroid `tools/apps.py` |
| The questions and answers (Help, each app's page) | plenty-fdroid `tools/help.py` |
| Each app's version, and so the red "in development" banner and the Beta chip (shown while the version is below 1.0) | the F-Droid repos' indexes, fetched at build time |
| Plenty Core's pages and release history | [plenty-core](https://github.com/plentysoftware/plenty-core) `README.md`, `CHANGES.md`, `SECURITY.md` |
| Home, Development, About, Download, Privacy, Restock, Little Joey, Refuel, Watch, Browser, the roadmap | `tools/content.py` and the templates in `tools/build_site.py` |
| Plenty Flow, the Pilates app for iPhone and iPad (`/flow/`) | `FLOW` in `tools/content.py`; its pictures are taken from the app itself, with made-up data, by the Plenty Flow pictures workflow (`.github/workflows/flow-shots.yml`, `tools/flow-shots/`) and committed by hand |
| The apps in development (Docs, Launcher, Keyboard, Tools, Pets, Garage) and Plenty Scan's new name | `DEVELOPING` and `SCAN` in `tools/content.py`; their logos are `public/brand/<app>.svg` |
| The not-found page's "Were you looking for…?" | every page, plus the other names in `ALIASES` in `tools/content.py`, matched in `site.js` |
| News, with `/news/feed.xml` (RSS) and `/news/atom.xml` | `NEWS` in `tools/content.py`: big milestones only, added by hand |
| Privacy Tools (for people in Australia) | `tools/protect.json`, with the date it was last checked against each organisation's own website |
| The public docs (the Standard, Core in plain words) | `tools/docs/` |
| Which pictures each app shows, with captions and alt text | `tools/shots.json`; the files are `public/img/shots/<app>/` (WebP, 460 and 756 px wide) |
| The look | `tools/site.css` and `tools/site.js` (written to `public/` by the build) |

To build it on your own computer, with plenty-fdroid and plenty-core cloned next to this repo:

    tools/build.sh ../plenty-fdroid ../plenty-core
    python3 -m http.server -d public

`tools/build.sh` fetches the F-Droid indexes, runs `build_site.py`, then `tools/check_site.py`, which stops the deploy
if a link or picture is missing, if a page holds inline code (the Content-Security-Policy would block it), if a page
has no link-preview tags, if a news feed isn't well-formed, or if something private has slipped in.

## Kept in this repo

- `public/_headers`: the security headers (a strict Content-Security-Policy, HSTS, no referrer, no framing) and caching.
- `public/og/`: the link-preview pictures (the card shown when a link is shared), one for the site, one for each main
  section and one per app. Made by `python3 tools/og.py --fdroid ../plenty-fdroid` (needs Firefox and Pillow); run it
  again when an icon, name or tagline changes, and commit the pictures. `public/img/share/` holds the earlier cards,
  kept because old shared links still point at them.
- `public/img/`, `public/brand/`, `public/fonts/`: pictures, logos and the self-hosted fonts (Inter, Space Grotesk).
- `public/.well-known/security.txt`: where to report security problems. Renew `Expires` each year.
- `wrangler.jsonc`: the Cloudflare Workers settings for the live site (static files only, no server code).
- Pages that moved keep their old address: `MOVED` in `tools/build_site.py` writes `public/_redirects` (always 301).
- `tools/urls.txt`: every address the site has ever published. `check_site.py` fails if one is no longer served and has
  no redirect, if a `#place` listed there is gone, or if a new page isn't in the list yet. Add to it; never take away.

## Trying a change before it goes live

Push it to a branch named `redesign-…` or `preview-…` (or start the **Preview** workflow by hand on any branch). It
builds the branch the same way and publishes it to a separate Worker at https://preview.plentysoftware.org
(`wrangler.preview.jsonc`), which search engines are told not to list. Then it checks the colour contrast
(`tools/contrast.py`) and every page at four widths in headless Firefox (`tools/overflow_check.py`), and fails if either
finds anything. Only `main` is ever published to plentysoftware.org.

Contact: support@plentysoftware.org

## Licence

GPL-3.0-or-later. See [LICENSE](LICENSE).
