"""Draws the home page's phone pictures as SVG files in public/img/drawn/, in the Plenty look (Standard 5, look book 2.0.1):
True black page, the app's own bar and accent colours, 24 px cards, 28 px bar corners, the 64 x 32 tab pill.

They are drawn, not taken on a phone, so every name, time and word matches the words beside it on the page. Made-up people
and places only (one made-up family on one Saturday, 9 January 2027). Run: python3 -I tools/draw_screens.py (from the repo),
then commit public/img/drawn/. Each picture is 360 x 760, the screen inside the site's phone frame (.dev)."""
import os
from xml.sax.saxutils import escape

W, H = 360, 760
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'img', 'drawn')
FONT = "Roboto, 'Noto Sans', 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
PAGE, SURF1, SURF2, SURF3 = '#000000', '#1C1C1E', '#26272A', '#303135'
TEXT, QUIET, LINE = '#F2F5F9', '#9A9C9F', '#FFFFFF14'
WARN, INFO, DANGER, OK = '#F5C451', '#4DA3FF', '#FF6B6B', '#5FD08F'

# the app's bar and accent (look book 2.0.1, "every app's bar, accent, words-on-accent and accent-word")
APP = {
    'weather': ('#1D5FA6', '#F5B82E', '#000000', '#F5B82E'),
    'talk': ('#13233F', '#17A35B', '#000000', '#17A35B'),
    'messages': ('#1E4FB3', '#FFB703', '#000000', '#FFB703'),
    'wallet': ('#5C3A21', '#F5B841', '#000000', '#F5B841'),
    'to-do': ('#2A2823', '#F5C842', '#000000', '#F5C842'),
    'recipes': ('#2E4A2A', '#C2401F', '#FFFFFF', '#CE684E'),
    'music': ('#1D4ED8', '#FACC15', '#000000', '#FACC15'),
    'connect': ('#0F1F3A', '#0B6E4F', '#FFFFFF', '#4A927B'),
    'calendar': ('#2E2A6B', '#FF6B5B', '#000000', '#FF6B5B'),
}

# simple line icons, 24 x 24, drawn for these pictures
ICON = {
    'search': '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
    'back': '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    'more': '<circle cx="12" cy="5.5" r="1.3"/><circle cx="12" cy="12" r="1.3"/><circle cx="12" cy="18.5" r="1.3"/>',
    'gear': '<path d="M21.08 9.97L21.08 14.03L18.46 14.43L18.27 14.88L19.85 16.98L16.98 19.85L14.85 18.29L14.40 18.47L14.03 21.08L9.97 21.08L9.57 18.46L9.12 18.27L7.02 19.85L4.15 16.98L5.71 14.85L5.53 14.40L2.92 14.03L2.92 9.97L5.54 9.57L5.73 9.12L4.15 7.02L7.02 4.15L9.15 5.71L9.60 5.53L9.97 2.92L14.03 2.92L14.43 5.54L14.88 5.73L16.98 4.15L19.85 7.02L18.29 9.15L18.47 9.60z"/><circle cx="12" cy="12" r="2.8"/>',
    'call': '<path d="M6.5 3.5h3l1.5 4-2 1.5a11 11 0 006 6l1.5-2 4 1.5v3a2 2 0 01-2 2A16 16 0 014.5 5.5a2 2 0 012-2z"/>',
    'message': '<path d="M4 5.5h16v10.5H9l-5 4z"/>',
    'person': '<circle cx="12" cy="8.5" r="3.8"/><path d="M4.5 20a7.5 7.5 0 0115 0"/>',
    'people': '<circle cx="9" cy="9" r="3.3"/><path d="M3 19.5a6 6 0 0112 0"/><path d="M15.5 6a3 3 0 010 6M17.5 14.5a5.5 5.5 0 013.5 5"/>',
    'home': '<path d="M4 11l8-6.5 8 6.5V20h-5v-5.5H9V20H4z"/>',
    'apps': '<rect x="4" y="4" width="6.5" height="6.5" rx="2"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="2"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="2"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="2"/>',
    'server': '<rect x="4" y="4.5" width="16" height="6" rx="2"/><rect x="4" y="13.5" width="16" height="6" rx="2"/><path d="M8 7.5h.01M8 16.5h.01"/>',
    'check': '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    'sun': '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.5M12 19v2.5M2.5 12H5M19 12h2.5M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8"/>',
    'storm': '<path d="M7 16.5a4.5 4.5 0 01-.5-9 6 6 0 0111.3 1.6A3.7 3.7 0 0117.5 16.5"/><path d="M12.5 13l-2.5 4h3l-2 4"/>',
    'cloud': '<path d="M7 18a4.5 4.5 0 01-.5-9 6 6 0 0111.3 1.6A3.7 3.7 0 0117.5 18z"/>',
    'warn': '<path d="M12 4l9 15.5H3z"/><path d="M12 10v4.5M12 17.2h.01"/>',
    'today': '<rect x="4" y="5" width="16" height="15" rx="3"/><path d="M4 10h16M9 3v4M15 3v4"/>',
    'list': '<path d="M9 7h11M9 12h11M9 17h11M4.5 7h.01M4.5 12h.01M4.5 17h.01"/>',
    'cart': '<path d="M3.5 4.5h2.5l2 10.5h10l2-7.5H7"/><circle cx="9.5" cy="19" r="1.3"/><circle cx="17" cy="19" r="1.3"/>',
    'play': '<path d="M8 5.5l11 6.5-11 6.5z"/>',
    'pause': '<path d="M8.5 5.5v13M15.5 5.5v13"/>',
    'prev': '<path d="M18 6l-8 6 8 6zM6 6v12"/>',
    'next': '<path d="M6 6l8 6-8 6zM18 6v12"/>',
    'moon': '<path d="M19 14.5A7.5 7.5 0 119.5 5a6 6 0 009.5 9.5z"/>',
    'timer': '<circle cx="12" cy="13" r="7.5"/><path d="M12 9v4l2.5 2M10 2.5h4"/>',
    'plus': '<path d="M12 5v14M5 12h14"/>',
    'mic': '<rect x="9" y="3.5" width="6" height="11" rx="3"/><path d="M6 11.5a6 6 0 0012 0M12 17.5V21"/>',
    'recipes': '<path d="M6 3.5v7a2.5 2.5 0 005 0v-7M8.5 3.5V21M16.5 3.5c-2 1.5-2.5 4-2.5 7h2.5V21"/>',
    'find': '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
    'plan': '<rect x="4" y="5" width="16" height="15" rx="3"/><path d="M4 10h16M9 3v4M15 3v4"/>',
    'books': '<path d="M5 4.5h9.5a4 4 0 014 4V20H9a4 4 0 01-4-4z"/><path d="M5 16a4 4 0 014-4h9.5"/>',
    'library': '<path d="M5 4v16M10 4v16M15 4.5l4 15"/>',
    'discover': '<circle cx="12" cy="12" r="8.5"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
    'hourly': '<circle cx="12" cy="12" r="8.5"/><path d="M12 7v5l3 2"/>',
    'week': '<path d="M4 7h16M4 12h16M4 17h10"/>',
    'radar': '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4"/><path d="M12 12l6-6"/>',
    'bell': '<path d="M6 16.5V11a6 6 0 0112 0v5.5l1.5 2h-15z"/><path d="M10 20.5a2 2 0 004 0"/>',
    'map': '<path d="M12 21s-6.5-6-6.5-11a6.5 6.5 0 0113 0c0 5-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.3"/>',
    'share': '<circle cx="6.5" cy="12" r="2.3"/><circle cx="17.5" cy="6" r="2.3"/><circle cx="17.5" cy="18" r="2.3"/><path d="M8.5 11l7-4M8.5 13l7 4"/>',
    'nosignal': '<path d="M4 20h16L20 4z" fill="none"/><path d="M3 3l18 18"/>',
    'plane': '<path d="M3 13.5l7-1.5 4-7.5h2l-1.5 7 4.5-1 2 2-6 2-3 6h-2l.5-5.5-6 1.5z"/>',
    'shield': '<path d="M12 3.5l7 2.5v5.5c0 4.5-3 7.8-7 9-4-1.2-7-4.5-7-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    'disk': '<rect x="4" y="6" width="16" height="12" rx="3"/><path d="M8 14h.01M12 14h4"/>',
    'restore': '<path d="M4.5 12a7.5 7.5 0 102.2-5.3L4.5 9"/><path d="M4.5 4.5V9H9"/>',
    'update': '<path d="M12 4v11M7.5 10.5L12 15l4.5-4.5M5 19.5h14"/>',
    'voicemail': '<circle cx="7" cy="12" r="3.5"/><circle cx="17" cy="12" r="3.5"/><path d="M7 15.5h10"/>',
}


def e(s):
    return escape(s, {'"': '&quot;'})


class S:
    """One screen being drawn."""

    def __init__(self, app, time, dark_status=False, signal=True):
        self.bar, self.acc, self.on_acc, self.tacc = APP[app]
        self.p = []
        self.time = time
        self.signal = signal

    def add(self, x):
        self.p.append(x)

    def text(self, x, y, s, size=16, weight=400, fill=TEXT, anchor='start', op=None, ls=None):
        extra = (' opacity="%s"' % op if op else '') + (' letter-spacing="%s"' % ls if ls else '')
        self.add('<text x="%s" y="%s" font-size="%s" font-weight="%s" fill="%s" text-anchor="%s"%s>%s</text>' % (
            x, y, size, weight, fill, anchor, extra, e(s)))

    def rect(self, x, y, w, h, r, fill, extra=''):
        self.add('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s"%s/>' % (x, y, w, h, r, fill, extra))

    def icon(self, name, x, y, size=24, colour=TEXT, width=1.9, fill='none'):
        k = size / 24
        self.add('<g transform="translate(%s %s) scale(%s)" fill="%s" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round">%s</g>' % (
            x, y, round(k, 4), fill, colour, round(width / k, 3), ICON[name]))

    def status(self, colour='#FFFFFF'):
        """The phone's status bar: time on the left, signal, Wi-Fi and battery on the right."""
        self.text(28, 23, self.time, 13, 600, colour)
        self.add('<circle cx="180" cy="17" r="5" fill="#050505"/>')
        x = 290
        if self.signal:
            self.add('<path d="M%s 23h15V12z" fill="%s"/>' % (x, colour))
            self.add('<path d="M%s 23l-7.5-9a12 12 0 0115 0z" fill="%s"/>' % (x + 30, colour))
        else:
            self.add('<path d="M%s 23h15V12z" fill="none" stroke="%s" stroke-width="1.4"/>' % (x, colour))
            self.add('<path d="M%s 11l17 13" stroke="%s" stroke-width="1.6" stroke-linecap="round"/>' % (x - 1, colour))
        self.rect(x + 36 - 6, 13, 21, 11, 3, 'none', ' stroke="%s" stroke-width="1.5"' % colour)
        self.rect(x + 36 - 4, 15, 14, 7, 1, colour)

    def top(self, height, title=None, large=None, back=False, sub=None, actions=('search', 'gear'), avatar=None):
        """The app's bar across the top, with its 28 px lower corners."""
        self.add('<path d="M0 0H%s V%s a28 28 0 0 1 -28 28 H28 a28 28 0 0 1 -28 -28z" fill="%s"/>' % (W, height - 28, self.bar))
        self.status()
        if back:
            self.icon('back', 16, 50)
        tx = 64 if back else 20
        if avatar:
            name, ink = avatar
            self.add('<circle cx="%s" cy="62" r="17" fill="%s"/>' % (tx + 17, ink))
            self.text(tx + 17, 68, name[0], 16, 700, '#0B1220', 'middle')
            tx += 44
        if title:
            self.text(tx, 70, title, 20 if back else 22, 700, '#FFFFFF')
        ax = W - 44
        for a in reversed(actions):
            self.icon(a, ax, 50, 24, '#FFFFFF')
            ax -= 44
        if large:
            self.text(20, 112, large, 32, 700, '#FFFFFF', ls='-0.4')
        if sub:
            self.text(20, 138 if large else 96, sub, 14, 400, '#FFFFFF', op='0.82')

    def search(self, y, words):
        self.rect(16, y, W - 32, 52, 26, '#00000040')
        self.icon('search', 34, y + 14, 24, '#FFFFFFC7')
        self.text(70, y + 32, words, 16, 400, '#FFFFFFC7')

    def tabs(self, items, on):
        """The bottom tab bar: the 64 x 32 pill round the chosen tab."""
        y = H - 86
        self.add('<path d="M0 %s a28 28 0 0 1 28 -28 H%s a28 28 0 0 1 28 28 V%s H0z" fill="%s"/>' % (y + 28, W - 28, H, self.bar))
        n = len(items)
        cw = (W - 16) / n
        for i, (lab, ic_) in enumerate(items):
            cx = 8 + cw * i + cw / 2
            if i == on:
                self.rect(round(cx - 32, 1), y + 12, 64, 32, 16, '#FFFFFF2E')
            self.icon(ic_, round(cx - 11, 1), y + 17, 22, '#FFFFFF')
            self.text(round(cx, 1), y + 62, lab, 12.5, 700 if i == on else 400, '#FFFFFF', 'middle', None if i == on else '0.85')

    def card(self, x, y, w, h, fill=SURF1, r=24, extra=''):
        self.rect(x, y, w, h, r, fill, extra)

    def tint(self, pct=16):
        """The accent mixed into the card colour, as --acc-tint does."""
        a = self.acc.lstrip('#'); b = SURF1.lstrip('#')
        mix = ''.join('%02X' % round(int(a[i:i + 2], 16) * pct / 100 + int(b[i:i + 2], 16) * (100 - pct) / 100) for i in (0, 2, 4))
        return '#' + mix

    def line(self, x1, y, x2):
        self.add('<path d="M%s %sH%s" stroke="%s" stroke-width="1"/>' % (x1, y, x2, LINE))

    def avatar(self, cx, cy, r, name, ink):
        self.add('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (cx, cy, r, ink))
        self.text(cx, cy + r * 0.36, name[0], round(r * 0.95), 700, '#0B1220', 'middle')

    def fab(self, icon='plus', y=None, label=None):
        y = y or H - 86 - 80
        if label:
            w = 56 + len(label) * 9
            self.rect(W - 16 - w, y, w, 56, 28, self.acc)
            self.icon(icon, W - 16 - w + 18, y + 16, 24, self.on_acc)
            self.text(W - 16 - w + 50, y + 34, label, 15.5, 600, self.on_acc)
        else:
            self.rect(W - 80, y, 64, 64, 32, self.acc)
            self.icon(icon, W - 60, y + 20, 24, self.on_acc)

    def svg(self, label):
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s" font-family="%s">'
                '<rect width="%d" height="%d" fill="%s"/>%s</svg>\n') % (W, H, W, H, e(label), e(FONT), W, H, PAGE, ''.join(self.p))


PEOPLE = {'Sarah': '#8FB8FF', 'Ben': '#F2A779', 'Ava': '#B9A4FF', 'Noah': '#7FD6C2', 'June': '#FFC8DD', 'Family': '#F5C842'}


def weather():
    s = S('weather', '7:00')
    s.top(176, large='Brisbane', sub='Saturday 9 January, 7:00 am', actions=('search', 'gear'))
    s.card(16, 192, 328, 92, '#3A2F10')
    s.icon('warn', 32, 208, 24, WARN)
    s.text(66, 222, 'Severe thunderstorm warning', 15.5, 700, WARN)
    s.text(66, 244, 'For Brisbane, from 2 pm this afternoon.', 13.5, 400, TEXT)
    s.text(66, 264, 'Damaging winds and large hail are likely.', 13.5, 400, QUIET)
    s.card(16, 298, 328, 188)
    s.icon('sun', 30, 318, 64, s.acc, 1.6)
    s.text(112, 372, '29°', 64, 300, TEXT)
    s.text(228, 338, 'Sunny for now', 15, 600, TEXT)
    s.text(228, 360, 'Feels like 31°', 13.5, 400, QUIET)
    s.text(228, 380, 'Top of 33°', 13.5, 400, QUIET)
    s.line(32, 404, 328)
    for i, (t, deg, ic_) in enumerate([('8 am', '30°', 'sun'), ('10 am', '32°', 'sun'), ('12 pm', '33°', 'sun'), ('2 pm', '27°', 'storm'), ('4 pm', '24°', 'storm')]):
        cx = 52 + i * 64
        s.text(cx, 428, t, 12.5, 400, QUIET, 'middle')
        s.icon(ic_, cx - 11, 436, 22, WARN if ic_ == 'storm' else s.acc)
        s.text(cx, 476, deg, 15, 600, TEXT, 'middle')
    s.card(16, 500, 328, 150)
    rows = [('Rain', '90% chance after 2 pm'), ('Wind', 'Gusts to 90 km/h later'), ('UV', 'Extreme, 10 am to 3 pm')]
    for i, (a, b) in enumerate(rows):
        y = 534 + i * 46
        if i:
            s.line(32, y - 24, 328)
        s.text(32, y, a, 15.5, 500, TEXT)
        s.text(328, y, b, 13.5, 400, QUIET, 'end')
    s.tabs([('Today', 'sun'), ('Hourly', 'hourly'), ('Week', 'week'), ('Radar', 'radar'), ('Alerts', 'bell')], 0)
    return s.svg('Plenty Weather at 7:00 am: Brisbane is 29 degrees and sunny, with a severe thunderstorm warning from 2 pm.')


def talk_sarah():
    s = S('talk', '9:38')
    s.top(96, title='Sarah', back=True, actions=('call', 'more'), avatar=('Sarah', PEOPLE['Sarah']))
    s.text(180, 128, 'Today', 12.5, 600, QUIET, 'middle')
    them = '#33404F'  # Sarah's bubble colour: her ink at 22% on the card
    def me(y, lines, t):
        w = max(len(l) for l in lines) * 8.1 + 30
        h = 24 + len(lines) * 21
        s.rect(W - 16 - w, y, w, h, 22, s.acc)
        for i, l in enumerate(lines):
            s.text(W - 16 - w + 15, y + 26 + i * 21, l, 15.5, 400, s.on_acc)
        s.text(W - 30, y + h - 6, t, 11, 400, s.on_acc, 'end', '0.72')
        return y + h + 10
    def her(y, lines, t):
        w = max(len(l) for l in lines) * 8.1 + 30
        h = 24 + len(lines) * 21
        s.rect(16, y, w, h, 22, them)
        for i, l in enumerate(lines):
            s.text(31, y + 26 + i * 21, l, 15.5, 400, TEXT)
        s.text(16 + w - 14, y + h - 6, t, 11, 400, TEXT, 'end', '0.72')
        return y + h + 10
    y = 146
    y = me(y, ["We're at the café, got a", 'table inside'], '9:12 am')
    y = her(y + 8, ['Running 15 minutes late,', 'sorry!'], '9:37 am')
    y = her(y, ['Can you save me a seat?'], '9:37 am')
    y = me(y + 8, ['Saved you one by the', 'window. See you soon'], '9:38 am')
    s.text(W - 24, y + 8, 'Read 9:38 am', 11.5, 400, QUIET, 'end')
    # the composer
    s.rect(16, H - 76, 44, 44, 22, SURF3)
    s.icon('plus', 26, H - 66, 24, TEXT)
    s.rect(68, H - 78, 220, 48, 24, SURF3)
    s.text(88, H - 48, 'Text message', 16, 400, QUIET)
    s.rect(296, H - 78, 48, 48, 24, s.acc)
    s.icon('mic', 308, H - 66, 24, s.on_acc)
    return s.svg("A Plenty Talk conversation with Sarah at 9:38 am: she's running 15 minutes late and asks you to save her a seat, and you've saved one by the window.")


def wallet():
    s = S('wallet', '12:40', signal=False)
    s.top(96, title='Boarding pass', back=True, actions=('share', 'more'))
    s.card(16, 112, 328, 508)
    s.rect(16, 112, 328, 84, 24, s.acc)
    s.rect(16, 160, 328, 36, 0, s.acc)
    s.icon('plane', 32, 130, 28, s.on_acc)
    s.text(72, 142, 'Flight PS 212', 17, 700, s.on_acc)
    s.text(72, 164, 'Saturday 9 January', 13.5, 500, s.on_acc)
    s.text(40, 250, 'BNE', 40, 700, TEXT)
    s.text(40, 272, 'Brisbane', 13.5, 400, QUIET)
    s.text(320, 250, 'HBA', 40, 700, TEXT, 'end')
    s.text(320, 272, 'Hobart', 13.5, 400, QUIET, 'end')
    s.add('<path d="M132 238H228" stroke="%s" stroke-width="2" stroke-dasharray="4 6"/>' % QUIET)
    s.icon('plane', 168, 226, 24, s.tacc)
    cells = [('Boarding', '12:40 pm'), ('Gate', '12'), ('Seat', '14C'), ('Departs', '1:10 pm')]
    for i, (a, b) in enumerate(cells):
        x = 40 + (i % 2) * 150; y = 316 + (i // 2) * 66
        s.text(x, y, a, 13, 500, QUIET)
        s.text(x, y + 30, b, 24 if a in ('Gate', 'Boarding') else 20, 700, s.tacc if a in ('Gate', 'Boarding') else TEXT)
    s.text(40, 470, 'Passenger', 13, 500, QUIET)
    s.text(40, 494, 'Ben Carter', 17, 600, TEXT)
    # a made-up barcode: stripes, not a real code
    x = 40
    widths = [3, 1, 2, 1, 1, 3, 2, 1, 3, 1, 2, 2, 1, 1, 3, 1, 2, 1, 3, 2, 1, 1, 2, 3, 1, 2, 1, 1, 3, 1, 2, 2, 1, 3, 1, 1, 2, 1, 3, 2, 1, 2, 1, 1, 3, 2, 1, 2]
    bars = []
    for i, wd in enumerate(widths):
        if i % 2 == 0:
            bars.append('M%s 520h%sv64h-%sz' % (x, wd * 2.6, wd * 2.6))
        x += wd * 2.6
    s.rect(32, 512, 296, 80, 12, '#FFFFFF')
    s.add('<path d="%s" fill="#000000"/>' % ''.join(bars))
    s.rect(16, 636, 328, 56, 28, SURF3)
    s.icon('check', 98, 652, 24, OK)
    s.text(130, 670, 'Kept on this phone', 15, 600, TEXT)
    s.text(180, 720, 'No signal? It still opens.', 13.5, 400, QUIET, 'middle')
    return s.svg('A boarding pass in Plenty Wallet at 12:40 pm, with no signal: flight PS 212 from Brisbane to Hobart for Ben Carter, boarding 12:40 pm at gate 12.')


def todo_shopping():
    s = S('to-do', '3:30')
    s.top(156, large='Shopping', sub='Shared with the household', actions=('search', 'gear'))
    todo = ['Lamb shoulder', 'Flatbreads', 'Garlic', 'Tomatoes', 'Cucumber', 'Greek yoghurt']
    s.card(16, 172, 328, 6 * 50 + 8)
    for i, t in enumerate(todo):
        y = 176 + i * 50
        if i:
            s.line(32, y, 328)
        s.rect(34, y + 14, 22, 22, 7, 'none', ' stroke="%s" stroke-width="2"' % QUIET)
        s.text(72, y + 31, t, 16, 500, TEXT)
    s.text(20, 510, 'Ticked', 13.5, 700, QUIET)
    done = [('Milk', 'Ticked by Sarah, 3:28 pm'), ('Apples', 'Ticked by Sarah, 3:29 pm')]
    s.card(16, 522, 328, 2 * 64 + 4)
    for i, (t, who) in enumerate(done):
        y = 524 + i * 64
        if i:
            s.line(32, y, 328)
        s.rect(34, y + 21, 22, 22, 7, s.acc)
        s.icon('check', 36, y + 23, 18, s.on_acc, 2.4)
        s.text(72, y + 30, t, 16, 500, QUIET)
        s.add('<path d="M72 %sH%s" stroke="%s" stroke-width="1.5"/>' % (y + 25, 72 + len(t) * 9, QUIET))
        s.text(72, y + 50, who, 13, 400, QUIET)
    s.tabs([('Today', 'today'), ('Lists', 'list'), ('Shopping', 'cart')], 2)
    return s.svg('The household\'s shared shopping list in Plenty To Do at 3:30 pm: lamb shoulder, flatbreads, garlic, tomatoes, cucumber and Greek yoghurt still to buy, with milk and apples ticked off by Sarah.')


def todo_today():
    s = S('to-do', '8:15')
    s.top(156, large='Today', sub='Saturday 9 January', actions=('search', 'gear'))
    s.text(20, 196, 'Overdue', 13.5, 700, DANGER)
    s.card(16, 208, 328, 64)
    s.rect(34, 229, 22, 22, 7, 'none', ' stroke="%s" stroke-width="2"' % DANGER)
    s.text(72, 236, 'Book the car service', 16, 500, TEXT)
    s.text(72, 256, 'Due Thursday', 13, 400, DANGER)
    s.text(20, 306, 'Today', 13.5, 700, QUIET)
    rows = [('Water the tomatoes', '8:00 am'), ('Pay the swimming fees', '12:00 pm'), ('Call Grandma June', '4:00 pm'), ('Put the bins out', '7:00 pm')]
    s.card(16, 318, 328, len(rows) * 64)
    for i, (t, when) in enumerate(rows):
        y = 318 + i * 64
        if i:
            s.line(32, y, 328)
        s.rect(34, y + 21, 22, 22, 7, 'none', ' stroke="%s" stroke-width="2"' % QUIET)
        s.text(72, y + 30, t, 16, 500, TEXT)
        s.icon('bell', 72, y + 38, 14, QUIET, 1.6)
        s.text(92, y + 50, when, 13, 400, QUIET)
    s.fab()
    s.tabs([('Today', 'today'), ('Lists', 'list'), ('Shopping', 'cart')], 0)
    return s.svg("Today's to-dos in Plenty To Do, overdue first: book the car service, then watering the tomatoes, the swimming fees, calling Grandma June and the bins.")


def recipes_cook():
    s = S('recipes', '6:00')
    s.top(96, title='Lamb shawarma', back=True, actions=('more',))
    s.text(20, 136, 'Step 3 of 6', 14, 700, s.tacc)
    for i in range(6):
        s.rect(20 + i * 54, 148, 48, 6, 3, s.acc if i < 3 else SURF3)
    lines = ['Roast the lamb for', '20 minutes, then rest it', 'under foil while you', 'warm the flatbreads.']
    for i, l in enumerate(lines):
        s.text(20, 206 + i * 38, l, 28, 600, TEXT)
    s.card(16, 380, 328, 112, s.tint(22))
    s.icon('timer', 34, 398, 28, s.tacc)
    s.text(72, 418, 'Lamb in the oven', 15.5, 600, TEXT)
    s.text(72, 470, '18:42', 44, 700, TEXT)
    s.text(196, 470, 'left', 16, 400, QUIET)
    s.rect(256, 444, 72, 36, 18, SURF3)
    s.text(292, 468, 'Stop', 15, 600, TEXT, 'middle')
    s.text(20, 530, 'You need', 13.5, 700, QUIET)
    s.card(16, 542, 328, 96)
    s.text(32, 576, 'Lamb shoulder, 800 g', 15.5, 500, TEXT)
    s.line(32, 592, 328)
    s.text(32, 622, 'Flatbreads, 6', 15.5, 500, TEXT)
    s.rect(16, 668, 156, 56, 28, SURF3)
    s.text(94, 702, 'Back', 16, 600, TEXT, 'middle')
    s.rect(188, 668, 156, 56, 28, s.acc)
    s.text(266, 702, 'Next step', 16, 600, s.on_acc, 'middle')
    return s.svg('Cooking mode in Plenty Recipes at 6:00 pm: step 3 of 6 of lamb shawarma, with the lamb\'s timer showing 18 minutes 42 seconds left.')


def recipes_tonight():
    s = S('recipes', '4:45')
    s.top(156, large='Recipes', sub='42 recipes', actions=('search', 'gear'))
    s.card(16, 172, 328, 168, s.tint(22))
    s.add('<defs><linearGradient id="food" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#E8A05A"/><stop offset="1" stop-color="#8C3B1E"/></linearGradient></defs>')
    s.rect(32, 188, 112, 136, 18, 'url(#food)')
    s.add('<circle cx="88" cy="256" r="34" fill="#F3D9A6" opacity="0.85"/><circle cx="78" cy="248" r="9" fill="#7A9A3A"/><circle cx="98" cy="264" r="8" fill="#C2401F"/>')
    s.text(160, 210, 'Tonight', 13.5, 700, s.tacc)
    s.text(160, 238, 'Lamb shawarma', 19, 700, TEXT)
    s.text(160, 262, '45 min · Serves 4', 13.5, 400, QUIET)
    s.rect(160, 284, 96, 40, 20, s.acc)
    s.text(208, 309, 'Cook', 15, 600, s.on_acc, 'middle')
    s.text(20, 374, 'Quick picks', 13.5, 700, QUIET)
    x = 16
    for c in ['Under 30 min', 'In the fridge', 'Easy']:
        w = len(c) * 7.4 + 26
        s.rect(x, 386, w, 36, 18, SURF3)
        s.text(x + w / 2, 409, c, 13.5, 600, TEXT, 'middle')
        x += w + 8
    s.text(20, 456, 'Every recipe', 13.5, 700, QUIET)
    rows = [('Pumpkin soup', '35 min', '#D9822B'), ('Fish tacos', '25 min', '#4F8A8B'), ('Banana bread', '1 hr 10 min', '#A8763E')]
    s.card(16, 468, 328, len(rows) * 64)
    for i, (t, m, c) in enumerate(rows):
        y = 468 + i * 64
        if i:
            s.line(72, y, 328)
        s.rect(28, y + 12, 40, 40, 12, c)
        s.text(82, y + 30, t, 16, 500, TEXT)
        s.text(82, y + 50, m, 13, 400, QUIET)
    s.tabs([('Recipes', 'recipes'), ('Find', 'find'), ('Plan', 'plan'), ('Books', 'books'), ('Shop', 'cart')], 0)
    return s.svg("Plenty Recipes: tonight's meal is lamb shawarma, with quick picks and every recipe below.")


def music():
    s = S('music', '10:00')
    s.top(96, title='Now playing', back=True, actions=('more',))
    s.add('<defs><linearGradient id="art" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1E2A6E"/><stop offset="0.55" stop-color="#3B2F7A"/><stop offset="1" stop-color="#E0A43A"/></linearGradient></defs>')
    s.rect(40, 116, 280, 280, 28, 'url(#art)')
    s.add('<circle cx="240" cy="196" r="34" fill="#FFE8A6" opacity="0.9"/><path d="M40 330c60-40 120-40 180-10s70 20 100 0V368a28 28 0 0 1-28 28H68a28 28 0 0 1-28-28z" fill="#0B1240" opacity="0.85"/>')
    s.text(40, 440, 'Night Ferry', 24, 700, TEXT)
    s.text(40, 466, 'Juniper Coast · Low Lamps', 15, 400, QUIET)
    s.rect(40, 492, 280, 5, 2.5, SURF3)
    s.rect(40, 492, 118, 5, 2.5, s.acc)
    s.add('<circle cx="158" cy="494.5" r="8" fill="%s"/>' % s.acc)
    s.text(40, 520, '1:42', 12.5, 400, QUIET)
    s.text(320, 520, '4:05', 12.5, 400, QUIET, 'end')
    s.icon('prev', 66, 552, 30, TEXT, 1.9, TEXT)
    s.add('<circle cx="180" cy="567" r="36" fill="%s"/>' % s.acc)
    s.icon('pause', 166, 553, 28, s.on_acc, 3)
    s.icon('next', 264, 552, 30, TEXT, 1.9, TEXT)
    s.rect(40, 634, 280, 52, 26, s.tint(24))
    s.icon('moon', 60, 648, 24, s.tacc)
    s.text(96, 666, 'Sleep timer: end of the album', 14.5, 600, TEXT)
    s.text(180, 722, 'Track 7 of 10 · 3 songs left', 13, 400, QUIET, 'middle')
    return s.svg('Plenty Music at 10:00 pm, playing Night Ferry by Juniper Coast from the album Low Lamps, with the sleep timer set to stop at the end of the album.')


def connect_home():
    s = S('connect', '3:00')
    s.top(156, large='Home', sub='The Carter household', actions=('gear',))
    s.card(16, 172, 328, 132, s.tint(30))
    s.add('<circle cx="52" cy="216" r="20" fill="%s"/>' % s.acc)
    s.icon('check', 40, 204, 24, s.on_acc, 2.4)
    s.text(84, 212, "Everything's in step", 18, 700, TEXT)
    s.text(84, 234, '4 people · 7 phones', 13.5, 400, QUIET)
    s.text(32, 274, 'Backed up tonight at 3:00 am.', 14.5, 500, TEXT)
    s.text(32, 294, 'Everyone is asleep, so nothing is waiting.', 13.5, 400, QUIET)
    s.text(20, 338, 'Server health', 13.5, 700, QUIET)
    rows = [('restore', 'Last backup', 'Tonight, 3:00 am'), ('shield', 'Last test restore', 'Sunday, passed'), ('disk', 'Disk', '62% free'), ('update', 'Plenty Connect', 'Up to date')]
    s.card(16, 350, 328, len(rows) * 62)
    for i, (ic_, a, b) in enumerate(rows):
        y = 350 + i * 62
        if i:
            s.line(72, y, 328)
        s.rect(28, y + 11, 40, 40, 12, s.tint(18))
        s.icon(ic_, 36, y + 19, 24, s.tacc)
        s.text(82, y + 37, a, 15.5, 500, TEXT)
        s.text(328, y + 37, b, 13.5, 400, QUIET, 'end')
    s.text(20, 630, 'Nothing needs you right now.', 13.5, 400, QUIET)
    s.tabs([('Home', 'home'), ('Apps', 'apps'), ('People', 'people'), ('Server', 'server')], 0)
    return s.svg("Plenty Connect's Home at 3:00 am: everything's in step for the household's 4 people and 7 phones, backed up tonight at 3:00 am.")


def talk_calls():
    s = S('talk', '9:05')
    s.top(176, large='Calls', actions=('more',))
    s.search(122, 'Search calls and contacts')
    s.text(20, 204, 'Pinned', 13.5, 700, QUIET)
    for i, n in enumerate(['Sarah', 'Ben', 'Ava', 'June']):
        cx = 52 + i * 86
        s.avatar(cx, 244, 26, n, PEOPLE[n])
        s.text(cx, 292, n, 13, 500, TEXT, 'middle')
    s.text(20, 330, 'Needs you', 13.5, 700, QUIET)
    s.card(16, 342, 328, 68, '#3A2F10')
    s.rect(28, 356, 40, 40, 12, '#5A4715')
    s.icon('warn', 36, 364, 24, WARN)
    s.text(82, 372, 'Unknown number', 16, 500, TEXT)
    s.text(82, 394, 'Missed call · likely a scam', 13, 400, WARN)
    s.text(20, 444, 'Recent', 13.5, 700, QUIET)
    rows = [('Sarah', 'Mobile · outgoing', '8:52 am'), ('Ben', 'Mobile · incoming', 'Yesterday'), ('June', 'Home · missed', 'Yesterday'), ('Ava', 'Mobile · outgoing', 'Thursday')]
    s.card(16, 456, 328, len(rows) * 52 + 8)
    for i, (n, how, when) in enumerate(rows):
        y = 460 + i * 52
        if i:
            s.line(76, y, 328)
        s.avatar(48, y + 26, 18, n, PEOPLE[n])
        s.text(78, y + 22, 'Grandma June' if n == 'June' else n, 15.5, 500, DANGER if 'missed' in how else TEXT)
        s.text(78, y + 41, how, 12.5, 400, QUIET)
        s.text(280, y + 31, when, 12.5, 400, QUIET, 'end')
        s.icon('call', 298, y + 15, 22, s.tacc)
    s.tabs([('Calls', 'call'), ('Messages', 'message'), ('Contacts', 'person')], 0)
    return s.svg("Plenty Talk's Calls tab: pinned people, a missed call from an unknown number flagged as a likely scam, and recent calls, all with made-up names.")


def messages_inbox():
    s = S('messages', '9:40')
    s.top(176, large='Messages', actions=('more',))
    s.search(122, 'Search texts')
    rows = [('Sarah', 'You: Saved you one by the window', '9:38 am', False), ('Family', 'Ben: Dinner at 6? I can bring dessert', '8:10 am', True),
            ('June', 'Thank you for the photos!', 'Yesterday', False), ('Ava', 'See you at swimming', 'Thursday', False),
            ('Noah', 'Footy is on at 4 tomorrow', 'Wednesday', False)]
    s.card(16, 192, 328, len(rows) * 74 + 8)
    for i, (n, last, when, unread) in enumerate(rows):
        y = 196 + i * 74
        if i:
            s.line(84, y, 328)
        s.avatar(52, y + 37, 24, n, PEOPLE[n])
        s.text(90, y + 30, 'Grandma June' if n == 'June' else ('Family' if n == 'Family' else n), 16, 700 if unread else 500, TEXT)
        s.text(90, y + 52, last if len(last) < 30 else last[:28] + '…', 13.5, 600 if unread else 400, TEXT if unread else QUIET)
        s.text(328, y + 30, when, 12.5, 600 if unread else 400, s.tacc if unread else QUIET, 'end')
        if unread:
            s.add('<circle cx="322" cy="%s" r="5" fill="%s"/>' % (y + 48, s.acc))
    s.fab('message', H - 96, 'New text')
    return s.svg('The Plenty Messages inbox: your reply to Sarah saying you saved her a seat, the family group planning dinner, and other made-up conversations below.')


def calendar_month():
    s = S('calendar', '7:30')
    s.top(156, large='January 2027', sub='Family and mine', actions=('search', 'gear'))
    days = ['M', 'T', 'W', 'T', 'F', 'S', 'S']
    for i, dname in enumerate(days):
        s.text(38 + i * 47, 190, dname, 12.5, 600, QUIET, 'middle')
    nums = [28, 29, 30, 31] + list(range(1, 32))
    dots = {4: [s.acc], 9: [s.acc, '#8FB8FF', '#F5C842'], 12: ['#8FB8FF'], 15: [s.acc], 18: ['#F5C842'], 22: [s.acc, '#8FB8FF'], 26: ['#F5C842'], 29: [s.acc]}
    for k, n in enumerate(nums[:35]):
        row, col = divmod(k, 7)
        cx = 38 + col * 47; cy = 222 + row * 50
        faded = k < 4
        if n == 9 and not faded:
            s.add('<circle cx="%s" cy="%s" r="18" fill="%s"/>' % (cx, cy - 5, s.acc))
        s.text(cx, cy, str(n), 15, 700 if n == 9 and not faded else 400, s.on_acc if (n == 9 and not faded) else (QUIET if faded else TEXT), 'middle')
        if not faded:
            for j, c in enumerate(dots.get(n, [])):
                s.add('<circle cx="%s" cy="%s" r="2.6" fill="%s"/>' % (cx - (len(dots[n]) - 1) * 4 + j * 8, cy + 18, c))
    s.text(20, 488, 'Saturday 9 January', 13.5, 700, QUIET)
    ev = [('9:30 am', 'Café with Sarah', '#8FB8FF'), ('1:10 pm', "Ben's flight to Hobart", s.acc), ('6:00 pm', 'Dinner at home', '#F5C842')]
    s.card(16, 500, 328, len(ev) * 60 + 8)
    for i, (t, name, c) in enumerate(ev):
        y = 504 + i * 60
        if i:
            s.line(32, y, 328)
        s.rect(32, y + 14, 5, 32, 2.5, c)
        s.text(50, y + 28, name, 15.5, 500, TEXT)
        s.text(50, y + 47, t, 13, 400, QUIET)
    return s.svg("Plenty Calendar's month view for January 2027, with Saturday 9 January chosen: café with Sarah at 9:30 am, Ben's flight to Hobart at 1:10 pm and dinner at home at 6:00 pm.")


def calendar_event():
    s = S('calendar', '7:32')
    s.top(176, back=True, title='', actions=('more',))
    s.text(20, 112, "Ben's flight to Hobart", 26, 700, '#FFFFFF')
    s.text(20, 140, 'Saturday 9 January', 15, 400, '#FFFFFF', op='0.85')
    s.text(20, 160, '1:10 pm to 3:20 pm', 15, 400, '#FFFFFF', op='0.85')
    x = 16
    for lab, ic_ in [('Maps', 'map'), ('Remind', 'bell'), ('Share', 'share')]:
        s.rect(x, 192, 104, 76, 20, s.tint(22))
        s.icon(ic_, x + 40, 204, 24, s.tacc)
        s.text(x + 52, 252, lab, 13.5, 600, TEXT, 'middle')
        x += 112
    rows = [('map', 'Where', 'Brisbane Airport'), ('bell', 'Reminder', '2 hours before'), ('today', 'Calendar', 'Family'), ('people', 'Who', 'Ben, Sarah')]
    s.card(16, 284, 328, len(rows) * 62)
    for i, (ic_, a, b) in enumerate(rows):
        y = 284 + i * 62
        if i:
            s.line(72, y, 328)
        s.icon(ic_, 36, y + 19, 24, s.tacc)
        s.text(76, y + 28, a, 13, 500, QUIET)
        s.text(76, y + 48, b, 16, 500, TEXT)
    s.text(20, 560, 'Notes', 13.5, 700, QUIET)
    s.card(16, 572, 328, 76)
    s.text(32, 604, 'Boarding at 12:40 pm, gate 12.', 15, 400, TEXT)
    s.text(32, 628, 'The pass is in Plenty Wallet.', 15, 400, QUIET)
    return s.svg("An event's page in Plenty Calendar: Ben's flight to Hobart on Saturday 9 January, 1:10 pm to 3:20 pm, with Maps, Remind and Share.")


SCREENS = {
    'weather-today': weather, 'talk-sarah': talk_sarah, 'wallet-boarding': wallet, 'to-do-shopping': todo_shopping,
    'to-do-today': todo_today, 'recipes-cook': recipes_cook, 'recipes-tonight': recipes_tonight, 'music-sleep': music,
    'connect-home': connect_home, 'talk-calls': talk_calls, 'messages-inbox': messages_inbox, 'calendar-month': calendar_month,
    'calendar-event': calendar_event,
}

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, fn in SCREENS.items():
        open(os.path.join(OUT, name + '.svg'), 'w', encoding='utf-8').write(fn())
    print('drew', len(SCREENS), 'pictures into', os.path.normpath(OUT))
