# The Plenty Software Standard

Everything Plenty Software makes follows one set of rules: the Plenty Software Standard. This is the public summary of its fifth edition (26 December 2026), for anyone who wants to know what we stand for and how our apps are made. If one of our apps doesn't match what's written here, that's a fault, and we want to hear about it.

## What we're working towards

Everyday apps that belong to the people who use them. We want Plenty to be a real alternative to Google and Microsoft for the apps you use every day: calls and texts, contacts, calendars, notes, photos, files and more. We take the best ideas from the best apps, open source and big company alike, and put them into one family of apps that actually connect together. Many open-source apps are excellent but don't talk to each other. Ours do.

Every decision is weighed against four things:

- **Uniformity.** Learn one Plenty app and you know them all.
- **Privacy and security.** Your things are yours, and they're kept safe.
- **Transparency.** You can see what every app does, and why.
- **Simplicity.** Fewer taps, plain words, and the default way is the best way. You can change things if you need to.

## Our promises

1. **It works on your phone by itself.** No account with us, no sign-in, no internet needed for the everyday things.
2. **Nothing leaves your phone unless you choose.** It goes only where you send it: your other devices, your family, or your own server at home.
3. **No ads, no analytics, no tracking.** We collect nothing about you and we sell nothing about you. Crash notes stay on your phone.
4. **No outside services unless you turn them on.** An app reaches an outside website or service only when you switch it on, or ask for the thing it's for (adding a place to Weather asks the weather services, and the app tells you so the first time). Each app lists every outside service it can reach, in the app, on its page and in its security notes.
5. **You can always take your things with you.** Every app exports in common formats, and brings things in from other apps, so you're never locked in.
6. **It's all open source.** Every line is public under the GPL-3.0-or-later licence, so anyone can check it, fix it or build on it.
7. **What we say is what the code does.** We only promise what an automatic check has proved. If what an app sends or keeps changes, its page, its listing and our privacy policy change in the same update.

## Your own server, if you want one

**Plenty Connect** is a small server a household runs at home, on a NAS or a spare computer, with a phone app to look after it. It keeps everyone's phones in step, keeps a copy of everyone's things, and lets a family share calendars, lists, contacts and more. It's optional: every app works fully without it, and two devices can also sync straight to each other over Wi-Fi, or through a folder you already sync.

- **Everyone has their own account and their own things.** You share only what you choose, with the people you choose: everyone at home, chosen people, or nobody. Each share can be "can edit" or "view only".
- **Who can see your data on Plenty Connect:** the people who run your server (its admins) can download a copy of your data. Each download is logged. If an admin downloads your data, you see it in your own "Who saw what".
- **Some things are sealed end to end** so even the server can't open them: locked notes and folders, locked backups, and photos and files sent between people.
- **Everyone else can download only their own data,** and downloading your own tells nobody.
- **The web page is for the household's admins only.** Everyone else uses the Plenty Connect app, or each app, to see, download or delete their own things. Public links you choose to make (a view-only calendar, a shared folder of bookmarks) still open in any browser.
- **Joining is one scan.** One QR code joins your phone, and every other Plenty app on it then joins with one tap.
- **Everything is encrypted** between your phone and your server, and on the server's disk.

## Defaults that respect you

- **Every feature can be turned on or off,** and every switch says in plain words what it does and whether it's on by default.
- **Settings start from your phone's own:** time format, date format, units, currency, first day of the week, and light or dark. An app never picks its own. A household can set its own defaults when the server is set up, for people who join afterwards.
- **Screenshots are blocked by default** in every app, to keep what's on screen private. When one is blocked, the app says so and lets you keep it blocked, allow that one screenshot, or turn screenshots on.
- **Link previews** fetch a website, which tells it your internet address, so they're on only for people in your contacts.
- **Backups just work:** every day by default, locked with your password, to a folder you choose and, if you like, to your own server.
- **Deleted things wait 30 days** in a recycle bin, and every delete, archive or block can be undone straight away. Recent changes to a single thing can be brought back too.
- **Deleting on one phone stays on that phone** unless you choose for deletes to reach the rest of your household's devices.
- **Your phone's own backup is turned off** for our apps, so your things don't end up in a cloud you didn't pick.

## How the apps look and feel

- **One look across the family.** The same bars, the same buttons, the same menus and the same Settings, in the same order, in every app. Each app has its own colour so you can tell them apart.
- **Modern and calm.** Rounded cards and buttons, clear spacing, and one main action on each screen, within reach of your thumb.
- **One kind of menu.** Every menu and dialog opens in the middle of the screen, the same width everywhere, over a softly blurred page, with Cancel in the same place.
- **The common job is quick.** Calling someone back, replying or sharing a card takes one or two taps from opening the app. Nothing is hidden behind a gesture: anything you can swipe or hold for also has a button.
- **Yours to change.** Light, dark and true black themes; every colour can be changed; widgets you can style (solid, tinted, glass or clear), resize and recolour.
- **Kind when things go wrong.** If something fails, the app says what happened and what to do, in plain words, with the one button that fixes it. Never an error code.

## For everyone

We build towards the **WCAG 2.2 AA** accessibility standard, and check it before every release:

- words that are easy to read against their background (at least 4.5 to 1), in every theme;
- buttons big enough to press (at least 48 dp);
- every control labelled for screen readers, and tested with TalkBack;
- text size that works on top of your phone's own, and nothing cut off at the largest size;
- bold text, high contrast, reduced motion, bigger touch targets, no swiping, and messages that stay longer;
- a **Simple mode** that makes an app bigger and calmer while keeping everything important on its main screens.

## Your data, in your control

- **Choose what to export,** down to single contacts, conversations or calls, or download everything at once.
- **Bring things in** from Google, Microsoft, other open-source apps, your SIM or a file.
- **Send your settings** to another of your phones, or **move everything** to a new phone.
- **See what each app keeps on your phone,** and what leaves it, in plain words.
- **Privacy pages** in every app: who can see your things, who saw what and when, how long things are kept, and emergency access (nobody by default).

## Why Talk doesn't offer RCS

Plenty Talk handles your calls, texts (SMS) and picture messages (MMS). It doesn't offer RCS, the newer "chat" messages. The rules for RCS are open to read, but sending RCS needs a phone carrier's or Google's server to let an app in, and Android only gives RCS to apps that come preinstalled and are certified by carriers. We won't route your messages through Google Messages to get around that. If RCS opens up to other apps, we'll add it straight away. In the meantime we're planning Plenty chat, which sends messages between Plenty Talk users over your own Plenty Connect, with ordinary texts as the fallback.

## How we write

Plain Australian English, the way you'd talk to a neighbour. We say "people", not "users". We say what something does, not how amazing it is. Short words first, with more detail one tap away.

Our apps keep records. They never give medical, legal or financial advice; where advice matters, they point you to the official source.

## How it's made and released

- **Built on the work of others.** Many good open-source projects help make our apps, and every one is credited in each app and on our website.
- **One shared core.** Our apps are written in Rust on Plenty Core, our shared library, so a fix or a new feature reaches every app the same way. (Plenty Mail and Plenty Maps are still on their older code and move across later.)
- **Tested before it goes out.** Every update is built and checked automatically: on different screen sizes, at large text, in the dark, with every button pressed, with a household of devices syncing together, and with a fresh install that must get everything back. Then it's checked by hand on a real phone.
- **Released in bundles,** a few larger updates rather than a constant stream of small ones.
- **Beta first.** Versions starting with 0 are beta: "Beta: used every day, still being polished." Version 1.0 and later are tested by hand before they go out.
- **Installed through F-Droid,** the free, open-source app store, from our own repository. Every release is on GitHub too, signed with the same key.

## Questions

If something here isn't true of one of our apps, that's a fault and we want to hear about it: email support@plentysoftware.org, or open an issue on GitHub (github.com/plentysoftware).
