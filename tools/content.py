# Hand-written words for plentysoftware.org. Everything about an app (its words, features, privacy, what syncs, what goes
# online, standout features) comes from plenty-fdroid's tools/apps.py and help.py, and versions from the F-Droid indexes.
# Australian English, plain words, made-up data only.

REPO = {
    'apps': ('https://apps.plentysoftware.org/repo', 'DA44D65827E471D60B6237021C0DF362D208F990466E1C71A360FDCD469E2A87', 'plenty-fdroid-qr.svg'),
    'restock': ('https://restock.plentysoftware.org/repo', '74b35f1e9885dafc7c38a3cf9c7a503343a4156580760e4d257b531e74c908d6', 'restock-fdroid-qr.svg'),
    'littlejoey': ('https://littlejoey.plentysoftware.org/repo', '35ad9730b55364f48ce48602eb31519b30dea5ba7abdb646788415fb89d772a5', 'little-joey-fdroid-qr.svg'),
    'refuel': ('https://refuel.plentysoftware.org/repo', '6a94abd579fd712b6882ae1217a32e36e3f95c8763b78605f4b41e7cf2a33e76', 'refuel-fdroid-qr.svg'),
}
APP_FP = '1A:5E:1A:45:D5:A3:11:F2:80:6E:65:D2:73:CE:D9:68:AE:A7:37:F7:D7:0C:9C:5C:8E:B4:BF:E6:2A:45:D8:3B'
GH = 'https://github.com/plentysoftware'

STATUS = {  # slug: (status words, kind) kind: rel | old | later | full
    'mail': ('Released · older code, moving to Rust later', 'old'),
    'maps': ('Released · older code, moving to Rust later', 'old'),
}

ROADMAP = [
    ('Now', 'The foundation: Plenty Core, Plenty Connect and Plenty Talk', 'Six bundled releases bring redrawn screens, instant sync, Undo everywhere, the family and data-control pages, new messaging and calling features, widgets, and the rest of Plenty Connect. Each bundle is checked on every kind of screen before it goes out, and the first two are already out.'),
    ('Next', 'The apps, one or two at a time', 'Each app moves to the newest Plenty Core: Bookmarks and Refuel first, then Health, News, Scan and Find, then Price Tracker, then the rest of the family.'),
    ('Then', 'Restock\'s rebuild', 'Restock is rebuilt on Plenty Core and syncs through Plenty Connect. Its own repo, its own section here and its Australian look stay.'),
    ('Later', 'Plenty Mail, Plenty Maps and Plenty Flow', 'Mail and Maps move to Rust. Plenty Flow, our Pilates app for iPhone and iPad, moves to Plenty Core once Core runs on iPhone. Until then it keeps going as it is.'),
    ('Soon', 'iPhone, iPad and Linux desktop', 'Versions for iPhone and iPad, and desktop apps for Linux, built from the same Rust code on Plenty Core. Android comes first for every new feature.'),
    ('After that', 'Six new apps', 'Plenty Docs, Launcher, Keyboard, Tools, Pets and Garage are designed and in development. They follow once the rest of the family is up to date.'),
    ('Last', 'Plenty Browser and Plenty Watch', 'Two more new apps, already designed: a privacy-minded browser on Firefox\'s engine, and a front end for your Jellyfin server, on phones, tablets and Android TV.'),
]

PRINCIPLES = [
    ('Rust wherever it makes sense', 'Every app and the Plenty Connect server are written in Rust on Plenty Core. Only the small pieces Android insists on are Java, written once and shared. Where a proven engine already does the job well (a browser engine, a map engine), we use it and write the rest in Rust.'),
    ('Private by default', 'No accounts with us, no ads, no analytics, no crash reports sent anywhere. An app reaches an outside service only when you turn it on, and it says where it goes.'),
    ('For everyone', 'We build towards WCAG 2.2 AA: 4.5 to 1 contrast in every theme, 48 dp buttons, TalkBack labels, text that grows without cutting off, and a Simple mode.'),
    ('No Google services needed', 'Nothing needs Google Play services, so the apps run on GrapheneOS, CalyxOS, /e/OS, LineageOS and any Android 8 or newer.'),
    ('Plain Australian English', 'Written the way you\'d talk to a neighbour: "people", not "users", and never an error code. When something goes wrong, the app tells you what happened and gives you the one button that fixes it.'),
    ('One look', 'The same look and feel in every app, so menus and Settings are always where you expect them. Each app has its own colour, so you can tell them apart at a glance.'),
]

# The seven looks every screen is checked in (plenty-core .github/workflows/screens.yml: normal, large-text, small-phone,
# small-phone+large-text, tablet, sideways, dark).
LOOKS = [('Normal', 'A standard phone'), ('Large text', 'Text at 1.3 times'), ('Small phone', 'A 360 dp screen'),
         ('Small phone, large text', 'The hardest fit'), ('Tablet', 'A wide screen'), ('Sideways', 'The phone turned'),
         ('Dark', 'The dark theme')]

MUST_DO = [
    ('Works on its own', 'Everything everyday works on the phone, offline, with no account.'),
    ('Says where it goes online', 'Every outside service is listed in the app, on its page here and in its SECURITY.md.'),
    ('Exports and imports everything', 'Choose what to export or import, down to one item, in common formats. An import brings back every kind the export wrote.'),
    ('Comes back after a fresh install', 'Join Plenty Connect on a new phone and everything comes down, each thing once. An automatic check proves it.'),
    ('Keeps deletes for 30 days', 'A recycle bin, Undo on every delete, archive or block, and deletes that stay on this phone unless you choose otherwise.'),
    ('Blocks screenshots by default', 'With a notice that lets you keep them blocked, allow just this one, or turn them on.'),
    ('Asks for one permission at a time', 'Only when it\'s needed, saying why, with a Permissions page listing every one.'),
    ('Every feature can be switched', 'Features are on by default unless they touch your privacy or safety, and every switch says what it does and what it starts as.'),
    ('Starts from your phone\'s settings', 'Time and date format, units, currency, first day of the week, light or dark.'),
    ('Never freezes on a big job', 'Deleting or adding thousands at once runs in the background and says how far it\'s got.'),
    ('Back always goes back', 'Never round in a loop, never to a page you didn\'t come from.'),
    ('One menu, one width', 'Every menu and dialog opens in the middle of the screen, always the same width, over a softly blurred page.'),
    ('No word alone on a line', 'Titles, buttons and short lines are kept balanced, whatever the text size.'),
    ('Passes the seven looks', 'Every screen walked and every button pressed on seven kinds of screen, with nothing cut off or overlapping.'),
]

# News: big milestones only (major releases, new apps, big developments, things worth knowing), newest first. Not every update.
# The page, the RSS feed (/news/feed.xml) and the Atom feed (/news/atom.xml) are all written from this list.
# (date YYYY-MM-DD, id for the link, title, words, icon, a link to read more)
# Words are plain text, or a list of text and (app id, version, words once F-Droid serves that version, words until then),
# so an item never says a release is out before F-Droid has it, and changes by itself when it arrives.
NEWS = [
    ('2026-12-26', 'core-0-34-8', 'Plenty Core 0.34.8, the second big release',
     ['Every screen piece redrawn to be rounder and calmer: one width for every dialog and menu, icons in soft tiles, a roomier share menu, and no word left alone on a line. App lock gains "Lock again after" in every app. ',
      ('org.plentysoftware.talk', '0.24.9', 'Plenty Talk, Phone, Messages and Contacts 0.24.9 are the first apps built on it, and they are out now on F-Droid. ',
       'Plenty Talk, Phone, Messages and Contacts 0.24.9 are the first apps built on it, and they are on their way to F-Droid. '),
      ('org.plentysoftware.connect', '0.35.6', 'Plenty Connect 0.35.6, built on it too, is out now. ', 'Plenty Connect 0.35.6, built on it too, is on its way. '),
      'Each other app follows as it moves to this Core.'], 'core', 'https://github.com/plentysoftware/plenty-core/releases/tag/v0.34.8'),
    ('2026-12-26', 'ios-linux-coming', 'iPhone, iPad and Linux desktop are coming soon', 'The apps are for Android today. Versions for iPhone and iPad, and desktop apps for Linux, are coming soon. They are built from the same Rust code on Plenty Core, so they will look and work the same.', 'software', 'https://plentysoftware.org/development/'),
    ('2026-12-28', 'six-new-apps', 'Six new apps, and Code Scanner becomes Plenty Scan', 'Plenty Docs, Plenty Launcher, Plenty Keyboard, Plenty Tools, Plenty Pets and Plenty Garage are designed and now in development, so they have their own pages here. Plenty Code Scanner is being redesigned as Plenty Scan, which scans paper as well as codes.', 'software', 'https://plentysoftware.org/apps/'),
    ('2026-12-26', 'browser-watch-designed', 'Plenty Browser and Plenty Watch are designed', 'Two new apps are designed and waiting their turn. Plenty Browser is a privacy-minded browser on Firefox\'s engine with a built-in blocker. Plenty Watch is a front end for your own Jellyfin server on phones, tablets and Android TV, with open-source casting that needs nothing from Google, for Watch and for Plenty Music.', 'browser', 'https://plentysoftware.org/apps/browser/'),
    ('2026-12-25', 'talk-0-24-8', 'Plenty Talk 0.24.8 and Plenty Core 0.34.7, the first big release', 'Deleting or adding thousands of contacts, calls or texts at once works in the background and says how far it has got. A new phone joined to Plenty Connect gets everything back, each thing once. Every app\'s screens are now checked automatically for cut-off or overlapping words.', 'talk', 'https://github.com/plentysoftware/plenty-talk/releases/tag/v0.24.8'),
    ('2026-12-24', 'connect-0-35-5', 'Plenty Connect 0.35.5: your data, to download or delete', 'On the household server you can now delete all of one kind of data or one thing at a time, with "Download a copy first" offered every time. The app opens faster too.', 'connect', 'https://github.com/plentysoftware/plenty-connect/releases/tag/v0.35.5'),
    ('2026-12-17', 'rebuilt-in-rust', 'The family is rebuilt in Rust', 'From version 0.21.0 the Plenty apps are rebuilt in Rust on one shared core, with everything they did before. Plenty Mail and Plenty Maps follow later. Price Tracker moved into the Plenty Apps F-Droid repo at the same time.', 'core', 'https://plentysoftware.org/core/'),
]

BRANDS = {
    'restock': dict(name='Restock', colour='#0F1F3A', accent='#F5C451', tag='Half price? Prove it.',
        status='Full release 1.4.0 · rebuild on Plenty Core coming', version='1.4.0', repo='Restock', fdroid='restock',
        intro='A free, open-source app for Android, iPhone and iPad that watches prices at Coles, Woolworths and Aldi, and tells you when a special is real, when to wait, and when to swap.',
        verdicts=[('Great deal', '30% or more below its usual price.', '#2FBF71'), ('On special', '15% or more below its usual price.', '#2FBF71'),
                  ('Small saving', 'Any drop below its usual price, even 5 cents.', '#2FBF71'), ('Wait for a better sale', 'It\'s been cheaper lately and usually comes back down.', '#F5C451'),
                  ('Fake sale', 'Marked as a special at its usual price.', '#FF6B6B'), ('Swap and save', 'Something you\'d happily buy instead is cheaper per 100 g, litre or item.', '#4DA3FF')],
        features=[('Your shops, your items', 'Coles, Woolworths and Aldi, with the products you actually buy at each one, and your own branch\'s prices.'),
                  ('Shop around, or one shop', 'Your list puts each thing at its cheapest shop, or finds the one shop that has everything when the savings are small.'),
                  ('Scan to add', 'A barcode scanner built in, with Open Food Facts, and Scan several to fill your list from the cupboard.'),
                  ('Price history', 'A chart for every product at every shop, how often it goes on special, and when the next special is likely.'),
                  ('Your household', 'Up to 6 phones share one pantry and list straight over your Wi-Fi, with no server needed.'),
                  ('Recall alerts', 'Once a day, the official Australian recall lists are checked against what you have.'),
                  ('Works without Google', 'No Google Play services, so it runs on GrapheneOS, CalyxOS, /e/OS and other de-Googled phones.'),
                  ('Local first', 'Your list, pantry and prices live on your phone. In a shopping centre with no reception, your list still opens straight away.')],
        note='Restock is made in Australia, for Australian shoppers. It isn\'t connected to, or endorsed by, Coles, Woolworths or Aldi.'),
    'refuel': dict(name='Plenty Refuel', colour='#0B3B5C', accent='#F5C451', tag='Fuel prices and chargers near you, across Australia.',
        status='Beta · 0.22.0 · Australia only', version='0.22.0', repo='plenty-refuel', fdroid='refuel',
        intro='The cheapest and closest fuel for your car, and electric car chargers, straight from each state\'s official price scheme and open charger maps. It works on its own, and your location never leaves your phone.',
        features=[('Map and Nearby', 'The cheapest and closest stations for your car\'s fuel. Live prices where the state gives them; Victoria\'s are yesterday\'s and say so.'),
                  ('Your fuels', 'U91, U95, U98, E10, E85, Diesel, Premium diesel and LPG. Star the ones you use.'),
                  ('Charging', 'Chargers from OpenStreetMap, Open Charge Map and the government lists, and a charge calculator for time and cost.'),
                  ('Saved and alerts', 'Saved stations and places, and an alert when a price drops under yours.'),
                  ('Trends and fill-ups', 'Price trends near you, and a fill-up log for each car with L/100 km and cost per km.'),
                  ('Sync, if you like', 'Through your own Plenty Connect, which can hold the state keys and fetch prices once for the whole household.'),
                  ('Fuel data by state', 'Western Australia needs no key. Queensland, New South Wales, South Australia and Victoria each give a free or nominal key.'),
                  ('Private', 'Price and charger requests ask only for a whole state or a wide square of the map, never where you are.')],
        note='Refuel isn\'t connected to, or endorsed by, any state government or fuel company.'),
    'little-joey': dict(name='Little Joey', colour='#3A2A4F', accent='#F5C451', tag='A baby tracker that stays with your family.',
        status='Beta · 0.22.0', version='0.22.0', repo='little-joey', fdroid='littlejoey',
        intro='Feeds, sleeps and nappies in a tap, made for 3am with a baby in one arm. Two parents see each other\'s entries as they happen, and none of it goes to anyone else\'s cloud.',
        features=[('Simple at 3am', 'Feed, Sleep and Nappy are one tap from Today. Big buttons, one hand, and a warm night look with no white or blue light.'),
                  ('Two parents, live', 'One logs a feed and the other phone shows it moments later. Either parent can stop a timer the other started.'),
                  ('Before and after birth', 'Contractions, kicks and the hospital bag first. Then tap "Bub\'s here!" and everything carries across.'),
                  ('The day at a glance', 'A timeline of every feed, sleep and nappy, with who logged each one, and trends over time.'),
                  ('For the nurse or GP', 'A clean PDF report with the totals and a day-by-day table.'),
                  ('Grandparents and daycare', 'Their own access, with Log only for daycare.'),
                  ('Three ways to share', 'Just this phone, phone to phone over your own Wi-Fi, or your household\'s Plenty Connect.'),
                  ('Records, not advice', 'It never gives medical advice or works out doses. It links to Healthdirect, Red Nose, ASCIA and PANDA.')],
        note='Little Joey writes things down and shows them back to you. It never gives medical advice.'),
}

COMING = {
    'browser': dict(name='Plenty Browser', colour='#0E4F5C', tag='The web, a little more private, by default.', family=True,
        intro='A browser on Firefox\'s engine, with a built-in blocker and your bookmarks, history and tabs kept in step through your own Plenty Connect. Hardened by default without getting in the way, and every choice can be changed in Settings.',
        features=[('Hardened, not awkward', 'A sensible sweep of the usual Firefox hardening is on from the start. Cookies still work, so searches, sign-ins and saved pages behave as you expect. "Delete cookies when Browser closes" is a setting, off by default.'),
                  ('Nothing calling home', 'Telemetry, studies, sponsored tiles, suggestions from partners, stories and promotions are taken out, not just switched off. The home screen is clean.'),
                  ('A built-in blocker', 'Ads and trackers are blocked, with the block lists updated every day.'),
                  ('Your password manager', 'Passwords, passkeys, cards and addresses come from the password manager already on your phone (Bitwarden, Google Password Manager and others). The browser saves none of them unless you turn that on.'),
                  ('One bookmark list', 'Shared with Plenty Bookmarks, and in step on every device through Plenty Connect. Delete on one, gone on all.'),
                  ('Private tabs', 'Never written to the disk and never sent to Plenty Connect.')]),
    'watch': dict(name='Plenty Watch', colour='#101C3A', tag='Your own Jellyfin, on every screen.', family=False,
        intro='A front end for your own Jellyfin server, on phones, tablets and Android TV. Signing in, and everything that talks to Jellyfin, is Jellyfin\'s own code; the screens are Rust. It has its own F-Droid repo under Plenty Software, and doesn\'t use Plenty Connect: your Jellyfin server already holds your library.',
        features=[('Phones, tablets and TV', 'One app, from one F-Droid repo, with a proper TV launcher entry.'),
                  ('Home and away', 'Your server\'s home address first on Wi-Fi, then the away address, by itself.'),
                  ('Requests', 'Discover and request films and shows through Seerr, with approvals for admins.'),
                  ('Light on your server', 'Plays files as they are where your device can, so the server converts only what it must.'),
                  ('Casting without Google', 'Open-source casting only, with nothing that needs Google Play services.')]),
}

# Plenty Flow (Declan, 28 Dec 2026): the Pilates class planner, for iPhone and iPad. One of the "Other apps built by
# Plenty Software" with Plenty Watch: its own repo (d-plenty/Plentyflowpilates), its own look (orange, white and blue),
# not part of Plenty Apps and not on F-Droid. Its page is /flow/, written by build_site.py flow_page(). Facts come from
# its README, CHANGELOG, PRIVACY, BUILD and docs/IPHONE.md at v0.8.0; the pictures are the app itself with made-up data.
FLOW = dict(name='Plenty Flow', colour='#1F5E8C', tag='Breathe in, plan out.', version='0.8.0', released='29 November 2026',
    id='family.plenty.plentyflow', gh='https://github.com/d-plenty/Plentyflowpilates',
    card='A Pilates class planner for instructors, reformer first and mat too, on iPhone and iPad.',
    intro='A Pilates class planner for instructors: reformer first, mat too. Plan your flows on your iPhone or iPad, check them as you go, then teach straight from them. Everything stays on your device, with no account, no ads and no tracking.',
    walk_intro='Here\'s how a week of classes comes together, from the studio you teach at to the note you write when the last client leaves.',
    # (pictures, kicker, heading, words, ticks)
    walk=[
        (['flow', 'block'], 'Plan', 'Build a flow, part by part',
         'Pick the parts of the class, fill each one from the library or your saved blocks, and put it in order. Springs follow the studio you\'re teaching at.',
         ['**Springs as coloured dots,** in your studio\'s own colours and letters.', '**Easier and harder options** on any movement, and layers for everyone.', '**Blocks** you saved once drop into any flow in a tap.']),
        (['checks', 'movement'], 'Check', 'See what the class adds up to',
         'While you plan, Flow adds up the time in each part and counts the spring changes, and looks at muscle balance, spine movement and props.',
         ['**Time for each part,** and the whole class against its length.', '**Spring changes** counted against what the class type allows.', '**A nudge for variety** when the same movements keep coming up at a studio.']),
        (['play', 'week'], 'Teach', 'Teach from your phone',
         'Play shows one movement at a time with its timer, springs and what\'s next. Your week of shifts is on the calendar, with a flow planned for each class.',
         ['**A buzz at 30 seconds left** and when time\'s up, and a chime if you like. The screen stays awake.', '**Tick movements off** as you go, then note how it went.', '**Your roster,** with cover, cancellations and reminders.']),
    ],
    ipad=('One app for iPhone and iPad', 'Held sideways, the tabs move down the left, and there\'s room for the checks right beside your flow.',
          'Plenty Flow on an iPad held sideways: the tabs down the left, and a flow with its checks beside it.', 'A flow and its checks on an iPad, held sideways, with made-up data.'),
    features=[('Your studios', 'Each place you teach has its own reformers, springs, props and class types, so a flow always shows the right springs for the studio it\'s taught at.'),
              ('Flows, step by step', 'Pick the parts of the class, fill each one, put it in order, then fine-tune it in the flow editor: springs, reps, layers, props, and easier or harder options for clients who need them. Undo and redo as you go.'),
              ('Movements in your own words', 'Write a movement your way when the library doesn\'t have it, and link it to a library movement for its drawing and muscles if you like.'),
              ('Blocks', 'Save a run of movements as a block, like a warm-up or a standing legs sequence, and drop it into any flow.'),
              ('Paste from Notes', 'Paste a plan you wrote in your notes app, with its parts, spring letters like R/RB, reps, blocks and props, and it becomes a flow. Copy a flow back out as text too.'),
              ('Search that understands you', 'It knows related words and forgives typos, across movements, series, blocks and flows.'),
              ('Checks as you plan', 'Time for each part of the class, spring changes, muscle balance, spine movement and props.'),
              ('184 movements and 18 series', 'Each with a drawing and the muscles it works. Change any of them, add your own, and star your favourites.'),
              ('Play', 'One movement at a time with a timer, the springs and what\'s next, with a buzz (and a chime, if you turn it on) at 30 seconds left and when time\'s up. Tick movements off as you go. The screen stays awake.'),
              ('A note after class', 'After Finish, write down what worked and what to change. It\'s waiting at the top of the flow next time.'),
              ('Plan the weeks ahead', 'Make next week\'s version of a flow, one step harder. Get a nudge when the same movements keep coming up at a studio, with ideas to swap in.'),
              ('A class sheet to print', 'One A4 page with the parts and their minutes, numbered movements, reps, springs as coloured dots, blocks, options and props.'),
              ('Your roster', 'Add the shifts you work, or save one like "Saturday mornings" and add it in a tap. Plan a flow for each class, cancel or cover one, add a note about the room, and get reminders. Shifts can go into the iPhone Calendar app, or out as a calendar file.'),
              ('An optional timesheet', 'Hours each week and month, and your pay if you add a rate.'),
              ('iPhone and iPad in step', 'Sync up to 6 of your own devices over your Wi-Fi. Each one keeps everything.'),
              ('Sharing', 'Send a flow to another device on the same Wi-Fi with a QR code, or send a flow or a studio as a file.'),
              ('Backups', 'Made about once a day and kept in the Files app, with a reminder now and then to copy one off the device.'),
              ('Your look', 'Light, dark or true black, a choice of colours and app icons, and holiday looks for Christmas, New Year, Australia Day, Easter and Halloween. Text size, bold text, high contrast, bigger buttons and less motion.')],
    later='Draft a flow for me, a studio server you run yourself, a computer version, Android and home screen widgets. They\'re greyed out in the app until they\'re ready.',
    note='Every movement in the library was written for Plenty Flow in its own words and checked against published sources for its name and usual springs. It\'s a planning aid for qualified teachers, not teaching or medical advice. The app is GPL-3.0-or-later; the movement library is CC BY-SA 4.0.',
    privacy=['**No account and no server.** There\'s nothing to sign in to, and the app never contacts a server: no analytics, no crash reports, no ads.',
             '**Your flows, studios, movements and calendar** are kept in the app\'s own storage on the device, and in the backups it makes in the Files app.',
             '**Sharing by QR code** goes straight from one device to the other over your own Wi-Fi, sealed with a key that exists only in the code on screen. It works once and stops after ten minutes.',
             '**Syncing your own devices** stays on your Wi-Fi too, sealed with a key only your devices hold.',
             '**Permissions only when needed:** the camera to scan a sharing code, the local network to share and sync, notifications for reminders, and Calendar only if you add your shifts to it.'],
    install_intro='Plenty Flow isn\'t in the App Store or TestFlight yet. For now it\'s installed from a computer (Windows or Mac) with a free tool called Sideloadly and your own Apple Account, the way a developer would. It takes about ten minutes the first time.',
    install=['Download the app\'s **.ipa file** from the newest release on [the releases page](https://github.com/d-plenty/Plentyflowpilates/releases/latest), under Assets.',
             'On Windows, install **iTunes** and **iCloud** from Apple\'s website (not the Microsoft Store versions). Then install **Sideloadly** from sideloadly.io.',
             'Plug in your iPhone or iPad with a cable, unlock it, and tap **Trust**.',
             'Drag the .ipa file onto Sideloadly, type your Apple Account email and press **Start**. It asks for your password and a sign-in code.',
             'On the iPhone: **Settings › General › VPN & Device Management**, tap your Apple Account, then **Trust**. On iOS 16 or later, also turn on **Settings › Privacy & Security › Developer Mode**.',
             'Open Plenty Flow.'],
    install_notes=['**It needs renewing every 7 days.** A free Apple Account only signs an app for a week, so plug in and do step 4 again. Install over the top and never delete the app first: your flows stay.',
                   '**Back up often** (More › Backups › Back up now), and copy the file off the device. If the app is deleted, a backup is the only copy of your flows.',
                   '**Updates work the same way:** install the newer .ipa over the top.',
                   '**It\'s unofficial.** Apple doesn\'t support installing apps this way, and Sideloadly is made by other people, not by us or Apple.',
                   'You need an iPhone or iPad on **iOS or iPadOS 15 or later**. A free Apple Account can have 3 apps installed this way at once.'],
    built_with=[('Capacitor', 'https://capacitorjs.com/', 'MIT'), ('React', 'https://react.dev/', 'MIT'), ('noble-ciphers and noble-hashes', 'https://paulmillr.com/noble/', 'MIT'),
                ('fflate', 'https://github.com/101arrowz/fflate', 'MIT'), ('zxing-wasm', 'https://github.com/Sec-ant/zxing-wasm', 'MIT'),
                ('Inter', 'https://rsms.me/inter/', 'OFL-1.1'), ('Space Grotesk', 'https://github.com/floriankarsten/space-grotesk', 'OFL-1.1')])

# Safety pages (Declan, 27 Dec 2026): every app that gives health, medical, child-care or safety information says
# plainly what it is and isn't, sends people to a professional, names its sources, and carries the family statement.
# (title, points, sources as (name, link, what it's used for))
FAMILY_STATEMENT = ('Every Plenty app is free and open source. They\'re built to help you, not to do things for you, '
                    'and like any tool they come with risks. Please read this before you rely on one.')
SAFETY = {
    'health': ('Plenty Health is not a doctor', [
        'Plenty Health isn\'t a doctor, a nurse or any kind of medical professional. It\'s for your own tracking: it writes down what you tell it and shows it back to you.',
        'It never diagnoses anything, and never gives medical, diet or fitness advice. Your goals are the numbers you type in.',
        'Cycle tracking is not contraception. Its estimates of the next start and fertile days are guesses from your own entries: never rely on them to prevent or plan a pregnancy.',
        'Do your own research, and take any question or worry to your GP, a pharmacist or another healthcare professional. The best people to know you are you and your doctor. For free health advice in Australia, see healthdirect.gov.au. In an emergency, call 000.'],
        [('Australian Food Composition Database, Release 3, Food Standards Australia New Zealand', 'https://www.foodstandards.gov.au/', 'the built-in food list'),
         ('Open Food Facts', 'https://world.openfoodfacts.org', 'food searches and barcodes, while they\'re switched on. Written by volunteers, so check the label'),
         ('The 2024 Adult Compendium of Physical Activities', 'https://pacompendium.com/', 'the energy a workout uses, as an estimate')]),
    'little-joey': ('Little Joey is not a doctor', [
        'Little Joey isn\'t a doctor, a nurse, a midwife or a child health nurse. It\'s for your own records: it writes down feeds, sleeps, nappies, growth and medicines, and shows them back to you.',
        'It never gives medical advice, never works out doses, and never says an amount is right or wrong.',
        'Do your own research, and take any question or worry about your baby to your child health nurse, GP or Healthdirect. The best people to know your family are you and your doctor. If your baby is very unwell, call 000.'],
        [('WHO Child Growth Standards, from the WHO\'s own anthro package', 'https://www.who.int/tools/child-growth-standards', 'the growth chart\'s middle line and band'),
         ('Healthdirect', 'https://www.healthdirect.gov.au', 'free health advice, linked from the app'),
         ('Red Nose', 'https://rednose.org.au', 'safe sleep, linked from the app'),
         ('ASCIA', 'https://www.allergy.org.au', 'allergies, linked from the app'),
         ('PANDA', 'https://panda.org.au', 'support for parents\' mental health, linked from the app')]),
    'plants': ('Plenty Plants is a guide, not an expert', [
        'Plenty Plants isn\'t a vet, a doctor or a botanist. It\'s for keeping track of your plants.',
        'Naming a plant from a photo can be wrong. Never eat a plant, or let a child or a pet near one, because the app named it.',
        'Pet and child safety comes from published lists: a plant is listed as toxic, listed as safe, or not listed. A plant that isn\'t listed is not known to be safe.',
        'Do your own research. If someone may have eaten something poisonous, call the Poisons Information Centre or 000. For a pet, call your vet straight away.'],
        [('ASPCA Toxic and Non-Toxic Plants list', 'https://www.aspca.org/pet-care/animal-poison-control/toxic-and-non-toxic-plants', 'pet safety. It\'s an American list, so some Australian plants aren\'t on it'),
         ('Biosecurity Queensland, restricted invasive plants', 'https://www.business.qld.gov.au/industries/farms-fishing-forestry/agriculture/land-management/health-pests-weeds-diseases/weeds-diseases/invasive-plants/restricted', 'the weed list'),
         ('Pl@ntNet, Wikipedia and GBIF', 'https://plantnet.org', 'naming plants and their summaries, only when you switch them on')]),
    'find': ('Plenty Find is not an emergency service', [
        'Crash detection can miss a crash, or mistake a bump for one. It never calls emergency services by itself: it rings your phone, and tells your family if you don\'t answer.',
        'Where someone is can be late or wrong when their phone is off, out of signal or saving battery.',
        'In an emergency, call 000 yourself.'], []),
}

# New apps in development (Declan, 28 Dec 2026): designed and accepted, not built yet, so there's no APK and nothing in
# any F-Droid repo. Each has a page at /apps/<slug>/ with an "In development" pill, a card in its group on the Plenty
# Apps page, and its logo at /brand/<slug>.svg (from its design page's chosen logo; Tools' is a first version).
# (group is the title of one of plenty-fdroid's GROUPS; built says what it's written in)
DEVELOPING = {
    'tools': dict(name='Plenty Tools', colour='#6B6A1A', group='Everyday tools', repo='plenty-tools',
        tag='Torch, level, ruler, compass and dozens more, on your phone\'s own sensors.',
        built='Rust, on Plenty Core',
        intro='The drawer of handy things: torch, screen light, ruler, level, angle, sound meter, compass, altitude, speed, sun and moon, magnifier, mirror, colour finder, tuner, metronome, counters, dice and more, about forty tools in all. Every tool runs on the phone\'s own sensors, and the app never goes online.',
        features=[('Light', 'A torch with brightness, Flash and SOS, and a screen light in five colours.'),
                  ('Measure', 'A ruler you can set true with a bank card, a level, an angle finder and a sound meter with a chart.'),
                  ('Find your way', 'A compass with true north, height and air pressure where the phone has the sensor, speed, and the sun and moon.'),
                  ('See and hear', 'A magnifier, a mirror, a colour finder, a tuner and a metronome.'),
                  ('Count and choose', 'Named counters, dice, a coin and Pick for me, plus Plenty Calculator\'s calculator and converter.'),
                  ('Greyed, never hidden', 'If your phone can\'t do something, the tool is greyed out and says why.')]),
    'docs': dict(name='Plenty Docs', colour='#852F7A', group='Everyday tools', repo='plenty-docs',
        tag='Documents, sheets and slides, with shared folders and a way back in time.',
        built='Rust, on Plenty Core, with LibreOffice\'s engine inside',
        intro='One app for documents, sheets, slides, drawings and PDFs. It opens and saves Word, Excel and PowerPoint files as well as OpenDocument, works with no server at all, and shares folders with your household through your own Plenty Connect. LibreOffice\'s engine does the hard work; every screen is drawn by Plenty Core.',
        features=[('Documents, sheets and slides', 'Styles, tables, pictures, comments and suggestions in documents; every LibreOffice function, charts and filters in sheets; layouts, notes and presenting from your phone in slides.'),
                  ('Ordinary files', 'Opens and saves .docx, .xlsx and .pptx, OpenDocument, .rtf, .csv and more, and reads PDFs. Your files stay files you can open anywhere.'),
                  ('Shared folders, three levels', 'Share a folder or a single file with the household or chosen people: view only; view and edit; or view, edit and delete. View and edit is where it starts.'),
                  ('A way back in time', 'Every save is kept as a version you can open side by side and bring back, and a whole folder can go back to a chosen day.'),
                  ('Locked files', 'Lock a file with a password. It\'s sealed on your phone, so even your server can\'t open it.'),
                  ('Search inside everything', 'Find a word in any of your files, searched on the phone itself.')]),
    'keyboard': dict(name='Plenty Keyboard', colour='#7C3AED', group='Everyday tools', repo='plenty-keyboard',
        tag='Swipe, tap and voice typing, with no way to go online.',
        built='C++ with a Rust core, on Plenty Core',
        intro='A keyboard that can\'t go online: it has no internet permission at all. Swipe and tap typing, corrections that learn your words on the phone, voice typing done on the phone, emoji search, a clipboard that forgets codes, and a plain light and dark look you can recolour. It\'s written in C++ with a Rust core, using Android\'s own open-source keyboard engine.',
        features=[('No internet, ever', 'The app has no internet permission, so nothing you type can leave the phone through it.'),
                  ('Swipe and tap', 'Corrections with Undo, next-word suggestions and your own words, learned on the phone. Names from Plenty Contacts are suggested too.'),
                  ('Voice typing on the phone', 'Speech turned into words on the phone itself, with the same voice model the other Plenty apps use.'),
                  ('A proper clipboard', 'Search, pins, pictures, private items, and codes that are cleared by themselves.'),
                  ('Every layout you\'d expect', 'QWERTY, QWERTZ, AZERTY, Dvorak and Colemak, a number row, one-handed, split and floating.'),
                  ('A look of your own', 'Plain light and dark to start with, your own colour or picture, and a design for each app if you like.')]),
    'launcher': dict(name='Plenty Launcher', colour='#6E6A8F', group='Everyday tools', repo='plenty-launcher',
        tag='Your home screen, in two styles, tied into every Plenty app.',
        built='Rust, on Plenty Core',
        intro='The phone\'s home screen, and the one place the Plenty apps meet. Pick the style you like when you set it up: Classic, with pages, a dock and an app drawer, or Today, where the home screen is your day, with what\'s next, what needs you, your favourites under your thumb and cards from every Plenty app.',
        features=[('Classic or Today', 'A familiar home screen with pages, folders and widgets, or one built around your day. You can switch any time.'),
                  ('One search for everything', 'Apps, people, Settings pages, sums and conversions, and anything your Plenty apps offer, from one search bar you can put where you like.'),
                  ('Icons your way', 'Icons stay as their makers drew them, or take one shape or one colour, or come from an icon pack.'),
                  ('Groups and spaces', 'Your own groups in All apps, and spaces that follow Clock\'s bedtime or Talk\'s driving reply.'),
                  ('Kids mode', 'Chosen apps, chosen people, a time limit and a PIN to leave.'),
                  ('Your layout comes back', 'On a new phone joined to Plenty Connect, your home screen comes back as it was, with Install on anything not there yet.')]),
    'pets': dict(name='Plenty Pets', colour='#3E7A1E', group='Everything else', repo='plenty-pets',
        tag='A pet\'s whole life in one place, shared with the whole household.',
        built='Rust, on Plenty Core',
        intro='Everything about your pets in one place, from the day they come home: vaccinations and treatments with their due dates, food and how long it will last, vet visits, weight, papers, costs and a journal of photos and moments. "Has the dog been fed?" is answered on every phone in the house the moment someone ticks it off.',
        features=[('Fed today?', 'Tick off a meal and every phone at home sees it straight away, with who and when.'),
                  ('What\'s due', 'Vaccinations, flea, tick and worm treatments and medicines, with reminders that ring on one phone, not all of them.'),
                  ('How long the food will last', 'Bags, cans and doses counted down, with a reminder a week before they run out.'),
                  ('Health and the vet', 'Vet visits with invoices, conditions, allergies and a weight chart, and a record for the vet as a PDF.'),
                  ('Sitters and family', 'A sitter card, tick-offs for sitters and children, and a lost pet poster if you ever need one.'),
                  ('Records, not advice', 'It shows what makers and official sources say, each named as theirs. It never gives its own veterinary advice.')]),
    'garage': dict(name='Plenty Garage', colour='#7A6A4F', group='Everything else', repo='plenty-garage',
        tag='Servicing, papers and running costs for every vehicle, with your mechanic a tap away.',
        built='Rust, on Plenty Core',
        intro='The service book, glovebox folder and running-costs notebook for every vehicle you own. It reminds you when a service, rego, insurance or anything else is due, by date or by distance, whichever comes first, keeps the history and the papers, works out what each vehicle costs, and puts your mechanic one tap away.',
        features=[('What\'s due', 'Services, rego, CTP, insurance, tyres and your licence, by date, distance or both.'),
                  ('The whole history', 'Services, repairs, parts, tyres and trips, each with its cost, odometer reading and invoice.'),
                  ('Papers in one place', 'Scanned papers you can search, and the handbook as a PDF.'),
                  ('What it really costs', 'Fuel use from tank to tank, and costs by kind, by vehicle and per kilometre.'),
                  ('Your mechanic, a tap away', 'Book online, call or get directions, and see the work each one has done.'),
                  ('Works with the family', 'Fill-ups shared with Plenty Refuel, warranties in Plenty Warranty and invoices from Plenty Scan.')]),
}

# Plenty Code Scanner becomes Plenty Scan (Declan, 28 Dec 2026): the same app (app ID org.plentysoftware.codescanner),
# redesigned to scan paper as well as codes. Its page moved from /apps/code-scanner/ to /apps/scan/ (a 301 in MOVED).
# F-Droid keeps the name Plenty Code Scanner until the redesign is released.
SCAN = dict(old='code-scanner', slug='scan', name='Plenty Scan', tagline='Scan paper and codes, and make codes of your own.',
    intro='Plenty Scan (Scan on your home screen) reads barcodes, QR codes and NFC tags on the phone, says plainly what each one is, and makes and designs codes of your own. Links never open by themselves, and every online look-up is off until you turn it on.',
    redesign='Plenty Scan is the new name for Plenty Code Scanner, and it\'s being redesigned with new features: it will scan paper as well as codes, opening straight on the camera and telling a page from a code by itself. Until the redesign is out, F-Droid still lists it as Plenty Code Scanner, and everything it does today stays.')

# Other words people might type in an address, for the "Were you looking for…?" list on the not-found page: an old
# name, a nickname or a word for what a page is about, and the pages it should suggest (most likely first).
ALIASES = {
    'code-scanner': ['/apps/scan'], 'codescanner': ['/apps/scan'], 'scanner': ['/apps/scan'], 'barcode': ['/apps/scan'], 'qr': ['/apps/scan'],
    'messages': ['/apps/messages', '/apps/talk'], 'sms': ['/apps/messages', '/apps/talk'], 'texts': ['/apps/messages', '/apps/talk'], 'texting': ['/apps/messages', '/apps/talk'], 'mms': ['/apps/messages'],
    'rcs': ['/help/rcs', '/apps/messages'], 'dialer': ['/apps/phone', '/apps/talk'], 'dialler': ['/apps/phone', '/apps/talk'], 'calls': ['/apps/phone', '/apps/talk'], 'voicemail': ['/apps/phone', '/apps/talk'],
    'people': ['/apps/contacts'], 'address-book': ['/apps/contacts'],
    'sync': ['/connect'], 'server': ['/connect', '/docs/connect-guide'], 'nas': ['/connect', '/docs/connect-guide'], 'docker': ['/docs/connect-guide', '/connect'], 'self-hosting': ['/connect'], 'household': ['/connect'],
    'caldav': ['/connect'], 'carddav': ['/connect'], 'thunderbird': ['/connect'], 'guests': ['/connect'], 'invite': ['/connect'], 'backups': ['/connect', '/docs/connect-guide'], 'switching': ['/connect'], 'move-from-google': ['/connect'],
    'groceries': ['/restock', '/apps/price-tracker'], 'coles': ['/restock'], 'woolworths': ['/restock'], 'aldi': ['/restock'], 'specials': ['/restock', '/apps/price-tracker'], 'prices': ['/apps/price-tracker', '/restock'],
    'fuel': ['/refuel'], 'petrol': ['/refuel'], 'diesel': ['/refuel'], 'chargers': ['/refuel'], 'ev': ['/refuel'], 'car': ['/apps/garage', '/refuel'], 'vehicle': ['/apps/garage'], 'rego': ['/apps/garage'],
    'baby': ['/little-joey'], 'joey': ['/little-joey'], 'pilates': ['/flow'], 'reformer': ['/flow'], 'plenty-flow': ['/flow'], 'flowpilates': ['/flow'], 'iphone': ['/flow'], 'ipad': ['/flow'], 'jellyfin': ['/watch'], 'tv': ['/watch'], 'firefox': ['/apps/browser'], 'web': ['/apps/browser'],
    'rss': ['/news', '/apps/news'], 'feed': ['/news', '/apps/news'], 'atom': ['/news'], 'reader': ['/apps/news'],
    'word': ['/apps/docs'], 'excel': ['/apps/docs'], 'office': ['/apps/docs'], 'libreoffice': ['/apps/docs'], 'spreadsheet': ['/apps/docs'], 'documents': ['/apps/docs', '/apps/scan'],
    'home-screen': ['/apps/launcher'], 'typing': ['/apps/keyboard'], 'torch': ['/apps/tools'], 'flashlight': ['/apps/tools'], 'level': ['/apps/tools'], 'compass': ['/apps/tools'],
    'dog': ['/apps/pets'], 'cat': ['/apps/pets'], 'vet': ['/apps/pets'],
    'scam': ['/protect/help', '/protect'], 'scams': ['/protect/help', '/protect'], 'hacked': ['/protect/help'], 'breach': ['/protect/help', '/protect/guides'], 'passwords': ['/protect/start', '/protect/apps'], 'protect': ['/protect'],
    'changelog': ['/docs/core-changes', '/news'], 'releases': ['/docs/core-changes', '/news'], 'roadmap': ['/development'], 'standard': ['/docs/standard'], 'look-book': ['/docs/look-book'],
    'install': ['/download'], 'fdroid': ['/download'], 'f-droid': ['/download'], 'apk': ['/download'], 'google': ['/download'], 'verification': ['/download'],
    'contact': ['/help', '/about'], 'support': ['/help'], 'faq': ['/help'], 'credits': ['/apps/credits', '/about'], 'licence': ['/about'], 'license': ['/about'], 'security': ['/docs/core-security'], 'privacy-policy': ['/privacy'],
}
