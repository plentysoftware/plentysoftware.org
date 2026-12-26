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
    ('Now', 'The foundation: Plenty Core, Plenty Connect and Plenty Talk', 'Six bundled releases bring redrawn screens, instant sync, Undo everywhere, the family and data-control pages, new messaging and calling features, widgets, and the rest of Plenty Connect. Each bundle is checked on every kind of screen before it goes out.'),
    ('Next', 'The apps, one or two at a time', 'Each app moves to the newest Plenty Core: Bookmarks and Refuel first, then Health, News, Code Scanner and Find, then Price Tracker, then the rest of the family.'),
    ('Then', 'Restock\'s rebuild', 'Restock is rebuilt on Plenty Core and syncs through Plenty Connect. Its own repo, its own section here and its Australian look stay.'),
    ('Later', 'Plenty Mail, Plenty Maps and Plenty Flow', 'Mail and Maps move to Rust. Plenty Flow, a Pilates app, joins the site when it\'s ready.'),
    ('Soon', 'iPhone, iPad and Linux desktop', 'Versions for iPhone and iPad, and desktop apps for Linux, built from the same Rust code on Plenty Core. Android comes first for every new feature.'),
    ('Last', 'Plenty Browser and Plenty Watch', 'Two new apps, designed and waiting: a privacy-minded browser on Firefox\'s engine, and a front end for your Jellyfin server, on phones, tablets and Android TV.'),
]

PRINCIPLES = [
    ('Rust wherever it makes sense', 'Every app and the Plenty Connect server are written in Rust on Plenty Core. Only the small pieces Android insists on are Java, written once and shared. Where a proven engine already does the job well (a browser engine, a map engine), we use it and write the rest in Rust.'),
    ('Private by default', 'No accounts with us, no ads, no analytics, no crash reports sent anywhere. An app reaches an outside service only when you turn it on, and it says where it goes.'),
    ('For everyone', 'We build towards WCAG 2.2 AA: 4.5 to 1 contrast in every theme, 48 dp buttons, TalkBack labels, text that grows without cutting off, and a Simple mode.'),
    ('No Google services needed', 'Nothing needs Google Play services, so the apps run on GrapheneOS, CalyxOS, /e/OS, LineageOS and any Android 8 or newer.'),
    ('Plain Australian English', 'The way you\'d talk to a neighbour. "People", not "users". No error codes, ever: the app says what happened and offers the one button that fixes it.'),
    ('One look', 'The same bars, buttons, menus and Settings, in the same order, in every app. Each app has its own colour so you can tell them apart.'),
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
    ('Every feature can be switched', 'On by default unless it touches privacy, and every switch says what it does and its default.'),
    ('Starts from your phone\'s settings', 'Time and date format, units, currency, first day of the week, light or dark.'),
    ('Never freezes on a big job', 'Deleting or adding thousands at once runs in the background and says how far it\'s got.'),
    ('Back always goes back', 'Never round in a loop, never to a page you didn\'t come from.'),
    ('One menu, one width', 'Every menu and dialog opens in the middle, the same width, over a softly blurred page.'),
    ('No word alone on a line', 'Titles, buttons and short text are balanced, at every text size.'),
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
    ('2026-12-26', 'browser-watch-designed', 'Plenty Browser and Plenty Watch are designed', 'Two new apps are designed and waiting their turn. Plenty Browser is a privacy-minded browser on Firefox\'s engine with a built-in blocker. Plenty Watch is a front end for your own Jellyfin server on phones, tablets and Android TV, and open-source casting with nothing from Google is planned for it and for Plenty Music.', 'browser', 'https://plentysoftware.org/apps/browser/'),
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
                  ('A built-in blocker', 'Ads and trackers blocked with daily lists, the way Brave does it.'),
                  ('Your password manager', 'Passwords, passkeys, cards and addresses come from the password manager already on your phone (Bitwarden, Google Password Manager and others). The browser saves none of them unless you turn that on.'),
                  ('One bookmark list', 'Shared with Plenty Bookmarks, and in step on every device through Plenty Connect. Delete on one, gone on all.'),
                  ('Private tabs', 'Never written to the disk and never sent to Plenty Connect.')]),
    'watch': dict(name='Plenty Watch', colour='#101C3A', tag='Your own Jellyfin, on every screen.', family=False,
        intro='A front end for your own Jellyfin server, on phones, tablets and Android TV. Sign-in and everything that talks to Jellyfin is Jellyfin\'s own code; the screens are Rust. Its own F-Droid repo, under Plenty Software, and no Plenty Connect: your Jellyfin server holds your library.',
        features=[('Phones, tablets and TV', 'One app, from one F-Droid repo, with a proper TV launcher entry.'),
                  ('Home and away', 'Your server\'s home address first on Wi-Fi, then the away address, by itself.'),
                  ('Requests', 'Discover and request films and shows through Seerr, with approvals for admins.'),
                  ('Light on your server', 'Plays files as they are where your device can, so the server converts only what it must.'),
                  ('Casting without Google', 'Open-source casting only, with nothing that needs Google Play services.')]),
}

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
