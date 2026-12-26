# Plenty Core in plain words

## What Plenty Core is

Plenty Core is the one shared engine under every Plenty app and the Plenty Connect server. It's written in Rust, once, and used everywhere. It keeps phones in step through your own Plenty Connect server, locks what's sent, makes and reads backups, stores each app's things on the phone, reaches the phone's system (notifications, calls, texts, widgets), and draws the Plenty look.

Because every app uses the same Core, a fix made once reaches every app. A fault found in one app (a slow bulk delete, a Back button that loops) is fixed in Core and checked automatically, so the next app never has it.

Plenty Core, Plenty Talk and Plenty Connect are the **foundation**.


## What it does for every app

- **Syncing:** one way to sync for every app. Join once, and your things come back after a fresh install. It says honestly what it did ("Synced 2 minutes ago · 14 things", "4 of 120 waiting").
- **Your data:** choose what to export or import down to single items; backups; moving to a new phone; a lock on exports.
- **Choosing several things:** hold to start, tap to add, select all, then act on thousands at once without a crash.
- **Deleting:** a recycle bin for 30 days, and deletes that stay on this phone unless you choose otherwise.
- **Privacy:** screenshots blocked by default (with a notice and a choice), App lock, hidden details stripped from shared files, rough location, copied codes cleared, private notifications, an offline switch, a proxy or Tor, a list of every address an app reached, and a check that the app is genuine.
- **The phone's system:** notifications that behave the way Android expects (Do Not Disturb, conversations), calls and texts, reminders, widgets, permissions asked one at a time.
- **The look:** every menu, bar, list, card, button and Settings page, the same in every app.
- **Checks:** every screen walked on seven kinds of screen, every button pressed, the layout checked and a fresh install restored, before any release.


## Its pieces

Plenty Core is a set of small libraries (crates) in one repository, `plentysoftware/plenty-core`.

| Piece | What it does |
|---|---|
| `plenty-model` | The shapes of the family's data, and the one list of every Plenty app |
| `plenty-crypto` | Signing, sealing and the encrypted link to Plenty Connect; locked files; App lock's PIN and pattern |
| `plenty-protocol` | Every request and answer the Plenty Connect server knows, each problem in plain words |
| `plenty-sync` | Syncing with Plenty Connect, joining, phone to phone and through a folder |
| `plenty-backup` | Backups, Download everything, Move everything to a new phone |
| `plenty-store` | Storage on the phone and the 30-day recycle bin |
| `plenty-ui` | The Plenty look: every shared screen and piece, the words and the icons |
| `plenty-shell` | The one small piece that reaches the phone's system: the Keystore, notifications, background work, permissions, pickers, sharing, widgets, the camera, calls and texts |
| `plenty-privacy` | Share privately, plain file names, rough location, the file lock, the clipboard timer, Keep for, What this app sent, Is this app genuine? |
| `plenty-links` | Links with their tracking taken out, a link's safety check, a page's details |
| `plenty-codes` | QR codes and barcodes |
| `plenty-photo`, `plenty-ocr`, `plenty-ml`, `plenty-pdf` | Photos and their hidden details, reading text in pictures, small picture models, PDFs |
| `plenty-audio`, `plenty-player`, `plenty-transcribe` | Sound, playing music, and writing down speech on the phone (FUTO's English-74 by default) |
| `plenty-web`, `plenty-nutrition` | Reading web pages a person gives an app; food and nutrients |
| `plenty-testkit` | Test data and a test server, for checks only |

There are 32 apps in the family list. The only part that isn't Rust is "the shell": a few small Java pieces Android insists on, written once and shared by every app.


## The versions

- **Released now:** Plenty Core **COREVER**, Plenty Talk **TALKVER**, Plenty Connect **CONNECTVER** (server and app).
- **The other apps** are at 0.22.0, waiting their turn for the newest Core.
- **How the numbers work:** while Core is 0.x (beta), a change apps must react to raises the middle number; anything else raises the last. Every app pins an exact released Core, so a new Core changes nothing for an app until that app moves to it. Everything leaves beta together at 1.0.

## How a change gets to your phone

1. The change is made on GitHub.
2. Every check runs on GitHub: every screen on seven kinds of screen, every button, the layout, a fresh install restored, a household of phones syncing.
3. It's tried by hand on a real phone, with made-up data.
4. When everything is green, it's released, signed with the one family key.
5. F-Droid and plentysoftware.org update by themselves. Your phone updates the app in place, with everything kept.

## What stays the same, whatever happens

- No accounts with us, no ads, no tracking.
- Your things stay on your phone, and on your own server if you run one.
- Your phone's secret key never leaves your phone.
- Every feature can be switched on or off, and the defaults are chosen for you, not for us.
- Everything is open source under the GPL-3.0.


## Questions people ask

**Will my things still be there after an update?** Yes. Every update reads what the last one kept, and an automatic check proves a fresh install brings everything back before any app promises it.

**Why does every app look the same?** Because they share one Core. Learn one Plenty app and you know them all.

**Why can't I take a screenshot?** Plenty blocks screenshots by default, for your privacy. When you try, a notice lets you keep them blocked, allow just this one, or turn them on.

**Why Rust?** It's fast, it runs on Android, iPhone and servers alike, and it catches many mistakes before the software is ever released.

**When do the other apps move to the newest Core?** After the six bundles and a round of refining, one or two apps at a time.
