"""Draws the home page's phone pictures as SVG files in public/img/drawn/, in the Plenty look (Standard 5, look book 2.0.1):
True black page, the app's own bar and accent colours, 24 px cards, 28 px bar corners, the 64 x 32 tab pill.

They are drawn, not taken on a phone, so every name, time and word matches the words beside it on the page. Made-up people
and places only (one made-up family on one Saturday, 9 January 2027). Run: python3 -I tools/draw_screens.py (from the repo),
then commit public/img/drawn/. Each picture is 360 x 760, the screen inside the site's phone frame (.dev)."""
import os, re
from xml.sax.saxutils import escape

W, H = 360, 760
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'img', 'drawn')
FONT = "Roboto, 'Noto Sans', 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
PAGE, SURF1, SURF2, SURF3 = '#000000', '#1C1C1E', '#26272A', '#303135'
TEXT, QUIET, LINE = '#F2F5F9', '#9A9C9F', '#FFFFFF14'
WARN, INFO, DANGER, OK = '#F5C451', '#4DA3FF', '#FF6B6B', '#5FD08F'

# the app's bar and accent (look book 2.0.1, "every app's bar, accent, words-on-accent and accent-word")
APP = {  # bar, accent, words on the accent, accent as words (dark themes), accent as words (Light)
    'talk': ('#13233F', '#17A35B', '#000000', '#17A35B', '#138149'),
    'phone': ('#0E4A4A', '#FFD166', '#000000', '#FFD166', '#856E38'),
    'messages': ('#1E4FB3', '#FFB703', '#000000', '#FFB703', '#8D6703'),
    'contacts': ('#C0265E', '#FFC23D', '#000000', '#FFC23D', '#856723'),
    'connect': ('#0F1F3A', '#0B6E4F', '#FFFFFF', '#4A927B', '#0B6E4F'),
    'calendar': ('#2E2A6B', '#FF6B5B', '#000000', '#FF6B5B', '#B24C41'),
    'notes': ('#3D1F5C', '#F2B705', '#000000', '#F2B705', '#866705'),
    'to-do': ('#2A2823', '#F5C842', '#000000', '#F5C842', '#806926'),
    'budget': ('#6E1F33', '#F2B33D', '#000000', '#F2B33D', '#8E6A27'),
    'clock': ('#3B4A57', '#FFC23D', '#000000', '#FFC23D', '#856723'),
    'calculator': ('#B3471D', '#FF8A4C', '#000000', '#FF8A4C', '#A85D34'),
    'voice-recorder': ('#8C1D2C', '#FF5A4E', '#000000', '#FF5A4E', '#BD443C'),
    'wallet': ('#5C3A21', '#F5B841', '#000000', '#F5B841', '#886727'),
    'files': ('#8A5A14', '#1E6B47', '#FFFFFF', '#589076', '#1E6B47'),
    'music': ('#1D4ED8', '#FACC15', '#000000', '#FACC15', '#826B10'),
    'recipes': ('#2E4A2A', '#C2401F', '#FFFFFF', '#CE684E', '#C2401F'),
    'weather': ('#1D5FA6', '#F5B82E', '#000000', '#F5B82E', '#88671D'),
    'warranty': ('#A9481F', '#2F5D50', '#FFFFFF', '#6D8D83', '#2F5D50'),
    'gallery': ('#2A2F36', '#E0603F', '#000000', '#E0603F', '#B14D33'),
    'plants': ('#2D6A45', '#B04F2C', '#FFFFFF', '#C07358', '#B04F2C'),
    'camera': ('#000000', '#F5B33A', '#000000', '#F5B33A', '#906A25'),
    'bookmarks': ('#0F766E', '#F7C948', '#000000', '#F7C948', '#816A29'),
    'code-scanner': ('#5E35B1', '#4DD0E1', '#000000', '#4DD0E1', '#2F7B84'),
    'find': ('#C2452D', '#5CC8FF', '#000000', '#5CC8FF', '#397695'),
    'news': ('#2F4A5E', '#F0A93B', '#000000', '#F0A93B', '#8D6425'),
    'health': ('#0F7A6C', '#FF8A65', '#000000', '#FF8A65', '#9E5840'),
    'price-tracker': ('#0A6661', '#FFC93C', '#000000', '#FFC93C', '#856A22'),
    'little-joey': ('#B95B3F', '#F2A779', '#000000', '#F2A779', '#8E6349'),
    'refuel': ('#164E7A', '#FF8A3D', '#000000', '#FF8A3D', '#A85D2B'),
    'mail': ('#0B6E99', '#F5B82E', '#000000', '#F5B82E', '#88671D'),
    'maps': ('#37653F', '#588157', '#000000', '#6B8F6A', '#537A52'),
    'browser': ('#0B5C7A', '#FF8F70', '#000000', '#FF8F70', '#A4492F'),  # the Browser design: petrol and coral
    'watch': ('#1B3278', '#F4B942', '#000000', '#F4B942', '#846424'),  # the Watch design: screen navy and gold
    'office': ('#852F7A', '#7CC8F8', '#000000', '#7CC8F8', '#2C6E96'),  # Plenty Office (handover, 2 Jan 2027)
    'create': ('#1F2A44', '#FF7A45', '#000000', '#FF7A45', '#B2552F'),  # Plenty Create, first pick
    'grapheneos': ('#000000', '#8AB4F8', '#000000', '#8AB4F8', '#1A56C4'),  # a phone running GrapheneOS: plain black and white, as it starts
    'photo-editor': ('#123B4A', '#5EEAD4', '#000000', '#5EEAD4', '#1F7A6E'),  # Plenty Photo Editor, first pick
}
LIGHT_TACC = {k: v[4] for k, v in APP.items()}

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
    'book': '<path d="M4 5.5c2.5-1 5.5-1 8 .5v14c-2.5-1.5-5.5-1.5-8-.5zM20 5.5c-2.5-1-5.5-1-8 .5v14c2.5-1.5 5.5-1.5 8-.5z"/>',
    'mail': '<rect x="3.5" y="5.5" width="17" height="13" rx="3"/><path d="M4 7.5l8 6 8-6"/>',
    'star': '<path d="M12 3.8l2.5 5.2 5.6.7-4.1 3.9 1 5.6-5-2.7-5 2.7 1-5.6-4.1-3.9 5.6-.7z"/>',
    'bolt': '<path d="M13 3L5.5 13.5H12L11 21l7.5-10.5H12z"/>',
    'plants': '<path d="M12 21v-8M12 13c0-4 3-7 7.5-7 0 4.5-3 7-7.5 7zM12 15c0-3-2.5-5.5-6.5-5.5 0 3.5 2.5 5.5 6.5 5.5z"/>',
    'phone': '<rect x="7" y="3" width="10" height="18" rx="2.5"/><path d="M11 18h2"/>',
    'chev': '<path d="M9.5 6l6 6-6 6"/>',
    'folder': '<path d="M3.5 7.5a2 2 0 012-2h4l2 2.5h7a2 2 0 012 2v7.5a2 2 0 01-2 2h-13a2 2 0 01-2-2z"/>',
    'image': '<rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><circle cx="9" cy="10" r="1.8"/><path d="M4 18l5.5-5.5 4 4 2.5-2.5 4 4"/>',
    'download': '<path d="M12 4v11M7.5 10.5L12 15l4.5-4.5M5 19.5h14"/>',
    'edit': '<path d="M4.5 19.5l1-4.5L15.5 5a2.1 2.1 0 013 3l-10 10z"/><path d="M13.5 7l3 3"/>',
    'sync': '<path d="M20 12a8 8 0 01-13.7 5.6M4 12a8 8 0 0113.7-5.6"/><path d="M18 3v4h-4M6 21v-4h4"/>',
    'cloud': '<path d="M7 18.5h10.5a4 4 0 00.6-8 6 6 0 00-11.5 1.6A3.3 3.3 0 007 18.5z"/>',
    'crop': '<path d="M6 3v13.5a1.5 1.5 0 001.5 1.5H21M3 6h13.5A1.5 1.5 0 0118 7.5V21"/>',
    'adjust': '<path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="17" r="2"/>',
    'text': '<path d="M5 6V4.5h14V6M12 4.5v15M9 19.5h6"/>',
    'layers': '<path d="M12 4l8.5 4.5L12 13 3.5 8.5z"/><path d="M3.5 12.5L12 17l8.5-4.5M3.5 16.5L12 21l8.5-4.5"/>',
    'note': '<rect x="5" y="4" width="14" height="16" rx="2.5"/><path d="M8.5 9h7M8.5 13h7M8.5 17h4"/>',
    'sign': '<path d="M3.5 17c2.5-6 4.5-9 6-9 2.5 0-1.5 8 1 8 1.5 0 2.5-3 4-3s1 3 2.5 3H21"/>',
    'turnr': '<path d="M7 21V12a4 4 0 014-4h8M15 4l4 4-4 4"/>',
}


def e(s):
    return escape(s, {'"': '&quot;'})


class S:
    """One screen being drawn."""

    def __init__(self, app, time, dark_status=False, signal=True, theme='black'):
        self.bar, self.acc, self.on_acc, self.tacc = APP[app][:4]
        self.light = theme == 'light'
        if self.light:
            self.P, self.S1, self.S3, self.T, self.Q, self.L = '#F4F6F9', '#FFFFFF', '#E9EDF2', '#13233F', '#5B6678', '#13233F14'
            self.tacc = LIGHT_TACC.get(app, self.tacc)
        else:
            self.P, self.S1, self.S3, self.T, self.Q, self.L = PAGE, SURF1, SURF3, TEXT, QUIET, LINE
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

    def card(self, x, y, w, h, fill=None, r=24, extra=''):
        self.rect(x, y, w, h, r, fill or self.S1, extra)

    def tint(self, pct=16):
        """The accent mixed into the card colour, as --acc-tint does."""
        a = self.acc.lstrip('#'); b = self.S1.lstrip('#')
        mix = ''.join('%02X' % round(int(a[i:i + 2], 16) * pct / 100 + int(b[i:i + 2], 16) * (100 - pct) / 100) for i in (0, 2, 4))
        return '#' + mix

    def line(self, x1, y, x2):
        self.add('<path d="M%s %sH%s" stroke="%s" stroke-width="1"/>' % (x1, y, x2, self.L))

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
                '<rect width="%d" height="%d" fill="%s"/>%s</svg>\n') % (W, H, W, H, e(label), e(FONT), W, H, self.P, ''.join(self.p))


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

# ==================================================================== the app pages' pictures
# One made-up family, the Carters: Alex (you), Sarah, Ben, Ava and Noah, and Grandma June. Saturday 9 January 2027
# where a day shows. Each picture draws what its caption in tools/shots.json says, with the app's own tabs.

ME = 'Alex Carter'


def sect(s, y, label, colour=None, right=None):
    s.text(20, y, label, 13.5, 700, colour or s.Q)
    if right:
        s.text(340, y, right, 13.5, 600, s.tacc, 'end')
    return y + 12


def lead(s, kind, x, cy):
    if not kind:
        return 0
    k = kind[0]
    if k == 'av':
        s.avatar(x + 20, cy, 20, kind[1], PEOPLE.get(kind[1].split()[0], kind[2] if len(kind) > 2 else '#8FB8FF'))
    elif k == 'tile':
        s.rect(x, cy - 20, 40, 40, 12, kind[2] if len(kind) > 2 else s.tint(18))
        s.icon(kind[1], x + 8, cy - 12, 24, kind[3] if len(kind) > 3 else s.tacc)
    elif k == 'sq':
        s.rect(x, cy - 20, 40, 40, 12, kind[1])
    elif k == 'check':
        if kind[1]:
            s.rect(x + 9, cy - 11, 22, 22, 7, s.acc)
            s.icon('check', x + 11, cy - 9, 18, s.on_acc, 2.4)
        else:
            s.rect(x + 9, cy - 11, 22, 22, 7, 'none', ' stroke="%s" stroke-width="2"' % (kind[2] if len(kind) > 2 else s.Q))
    elif k == 'ic':
        s.icon(kind[1], x + 8, cy - 12, 24, kind[2] if len(kind) > 2 else s.tacc)
    elif k == 'bar':
        s.rect(x + 16, cy - 16, 5, 32, 2.5, kind[1])
        return 30
    return 52


def rows(s, y, items, rh=60, x=16, w=328):
    """Rows in one card: (lead, title, sub, right, right colour). Lines start after the lead."""
    s.card(x, y, w, len(items) * rh + 8)
    for i, it in enumerate(items):
        it = list(it) + [None] * (5 - len(it))
        ld, title, sub, right, rcol = it[:5]
        top = y + 4 + i * rh
        cy = top + rh / 2
        lw = lead(s, ld, x + 12, cy)
        tx = x + 16 + lw
        if i:
            s.line(tx, top, x + w - 16)
        tcol = s.T
        if isinstance(title, tuple):
            title, tcol = title
        if sub:
            s.text(tx, cy - 3, title, 15.5, 500, tcol)
            scol = s.Q
            if isinstance(sub, tuple):
                sub, scol = sub
            s.text(tx, cy + 17, sub, 13, 400, scol)
        else:
            s.text(tx, cy + 5, title, 15.5, 500, tcol)
        if isinstance(right, tuple) and right[0] == 'ic':
            s.icon(right[1], x + w - 40, cy - 12, 24, right[2] if len(right) > 2 else s.tacc)
        elif right:
            s.text(x + w - 16, cy - 3 if sub else cy + 5, right, 13, 600 if rcol else 400, rcol or s.Q, 'end')
    return y + len(items) * rh + 8


def chips(s, y, labels, on=0, x=16, top=False):
    for i, c in enumerate(labels):
        w = len(c) * 7.6 + 30
        if top:
            fill = '#FFFFFF' if i == on else 'none'
            s.rect(x, y, w, 36, 18, fill, '' if i == on else ' stroke="#FFFFFF80" stroke-width="1.5"')
            s.text(x + w / 2, y + 23, c, 13.5, 600, s.bar if i == on else '#FFFFFF', 'middle')
        else:
            s.rect(x, y, w, 36, 18, s.acc if i == on else s.S3)
            s.text(x + w / 2, y + 23, c, 13.5, 600, s.on_acc if i == on else s.T, 'middle')
        x += w + 8
    return y + 36


def tiles(s, y, items, h=76):
    n = len(items)
    w = (328 - (n - 1) * 8) / n
    for i, (lab, ic_) in enumerate(items):
        x = 16 + i * (w + 8)
        s.rect(round(x, 1), y, round(w, 1), h, 20, s.tint(22))
        s.icon(ic_, round(x + w / 2 - 12, 1), y + 12, 24, s.tacc)
        s.text(round(x + w / 2, 1), y + 58, lab, 13, 600, s.T, 'middle')
    return y + h


def btn(s, x, y, w, label, main=True, h=52):
    s.rect(x, y, w, h, h / 2, s.acc if main else s.S3)
    s.text(x + w / 2, y + h / 2 + 6, label, 15.5, 600, s.on_acc if main else s.T, 'middle')


def para(s, x, y, lines, size=15, col=None, lh=22, weight=400):
    for i, l in enumerate(lines):
        s.text(x, y + i * lh, l, size, weight, col or s.T)
    return y + len(lines) * lh


def photo(s, x, y, w, h, n, r=8):
    """A made-up photo: a sky, a sun or moon, and hills, in one of a few palettes."""
    pals = [('#7CB7E8', '#F6E7A8', '#3F7A4A', '#2E5C38'), ('#F4A36C', '#FFE1A8', '#8C5A3C', '#5E3B28'), ('#2B3A67', '#E9EEFA', '#1E2A4A', '#141C33'),
            ('#9AD0C2', '#FFF4C2', '#4E8F7A', '#2F6656'), ('#E8C6D9', '#FFFFFF', '#A77C9A', '#7A5672'), ('#5FA8D3', '#FFFFFF', '#E7D3A1', '#C9B27A')]
    sky, sun, h1, h2 = pals[n % len(pals)]
    cid = 'c%d_%d_%d' % (x, y, n)
    s.add('<clipPath id="%s"><rect x="%s" y="%s" width="%s" height="%s" rx="%s"/></clipPath><g clip-path="url(#%s)">' % (cid, x, y, w, h, r, cid))
    s.rect(x, y, w, h, 0, sky)
    s.add('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (x + w * (0.25 + 0.5 * ((n * 37) % 10) / 10), y + h * 0.32, max(4, w * 0.11), sun))
    s.add('<path d="M%s %s Q%s %s %s %s T%s %s V%s H%s z" fill="%s"/>' % (x, y + h * 0.7, x + w * 0.3, y + h * 0.45, x + w * 0.55, y + h * 0.66, x + w, y + h * 0.58, y + h, x, h1))
    s.add('<path d="M%s %s Q%s %s %s %s V%s H%s z" fill="%s"/>' % (x, y + h * 0.85, x + w * 0.5, y + h * 0.7, x + w, y + h * 0.88, y + h, x, h2))
    s.add('</g>')


def grid(s, x, y, cols, n, size, gap=4, start=0, r=6):
    for k in range(n):
        row, col = divmod(k, cols)
        photo(s, x + col * (size + gap), y + row * (size + gap), size, size, start + k, r)
    return y + ((n + cols - 1) // cols) * (size + gap)


def bars(s, x, y, w, h, vals, labels, colour=None, hi=None):
    n = len(vals)
    bw = w / n * 0.56
    top = max(vals)
    for i, v in enumerate(vals):
        cx = x + w / n * (i + 0.5)
        bh = max(4, h * v / top)
        s.rect(round(cx - bw / 2, 1), round(y + h - bh, 1), round(bw, 1), round(bh, 1), 6, (colour or s.acc) if hi is None or i == hi else s.tint(40))
        s.text(round(cx, 1), y + h + 20, labels[i], 12, 500, s.Q, 'middle')


def line_chart(s, x, y, w, h, vals, colour=None):
    lo, hi_ = min(vals), max(vals)
    pts = ['%.1f %.1f' % (x + w * i / (len(vals) - 1), y + h - (h * (v - lo) / ((hi_ - lo) or 1))) for i, v in enumerate(vals)]
    s.add('<path d="M%s" fill="none" stroke="%s" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>' % (' L'.join(pts), colour or s.acc))
    for p_ in pts[-1:]:
        a, b = p_.split()
        s.add('<circle cx="%s" cy="%s" r="5" fill="%s"/>' % (a, b, colour or s.acc))


def ring(s, cx, cy, r, frac, colour=None, w=10):
    import math
    s.add('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="%s" stroke-width="%s"/>' % (cx, cy, r, s.S3, w))
    a = 2 * math.pi * min(frac, 0.999)
    x2, y2 = cx + r * math.sin(a), cy - r * math.cos(a)
    s.add('<path d="M%s %s A%s %s 0 %d 1 %.1f %.1f" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round"/>' % (
        cx, cy - r, r, r, 1 if frac > 0.5 else 0, x2, y2, colour or s.acc, w))


def mapbg(s, y0, y1, light=None):
    light = s.light if light is None else light
    land, road, water, park = ('#EEF1F4', '#FFFFFF', '#BFD9F2', '#CFE8C9') if light else ('#1A1F26', '#2E3540', '#14304A', '#1E3325')
    s.rect(0, y0, W, y1 - y0, 0, land)
    s.add('<path d="M0 %s C80 %s 120 %s 200 %s S320 %s 360 %s V%s H0z" fill="%s"/>' % (y1 - 120, y1 - 150, y1 - 90, y1 - 110, y1 - 160, y1 - 140, y1, water))
    s.rect(230, y0 + 60, 90, 70, 18, park)
    s.rect(30, y0 + 190, 70, 60, 16, park)
    for d in ['M0 %s L360 %s' % (y0 + 150, y0 + 120), 'M120 %s L160 %s' % (y0, y1), 'M260 %s L210 %s' % (y0, y1 - 100), 'M0 %s L360 %s' % (y0 + 300, y0 + 330)]:
        s.add('<path d="%s" stroke="%s" stroke-width="9" stroke-linecap="round"/>' % (d, road))
    for d in ['M40 %s L330 %s' % (y0 + 60, y0 + 230), 'M300 %s L330 %s' % (y0 + 20, y1 - 120)]:
        s.add('<path d="%s" stroke="%s" stroke-width="4"/>' % (d, road))


def pin(s, x, y, colour, label=None, person=None):
    if person:
        s.add('<circle cx="%s" cy="%s" r="22" fill="#FFFFFF"/>' % (x, y))
        s.avatar(x, y, 19, person, PEOPLE.get(person, '#8FB8FF'))
    else:
        s.add('<path d="M%s %s c-11 0-18 8-18 17 0 12 18 27 18 27s18-15 18-27c0-9-7-17-18-17z" fill="%s" stroke="#FFFFFF" stroke-width="2"/>' % (x, y - 22, colour))
    if label:
        w = len(label) * 7.4 + 20
        s.rect(x - w / 2, y + 26, w, 26, 13, '#FFFFFF' if not s.light else '#13233F')
        s.text(x, y + 44, label, 12.5, 700, '#13233F' if not s.light else '#FFFFFF', 'middle')


def qr(s, x, y, size, seed=7):
    """A made-up QR-like pattern: the three corner squares and a scatter, not a code anything can read."""
    n = 25
    c = size / n
    s.rect(x - 8, y - 8, size + 16, size + 16, 12, '#FFFFFF')
    cells = []
    v = seed
    for i in range(n):
        for j in range(n):
            v = (v * 1103515245 + 12345) & 0x7FFFFFFF
            corner = (i < 8 and j < 8) or (i < 8 and j > n - 9) or (i > n - 9 and j < 8)
            if not corner and v % 100 < 45:
                cells.append('M%.1f %.1fh%.1fv%.1fh-%.1fz' % (x + j * c, y + i * c, c, c, c))
    s.add('<path d="%s" fill="#000000"/>' % ''.join(cells))
    for (cx, cy) in [(x, y), (x + (n - 7) * c, y), (x, y + (n - 7) * c)]:
        s.rect(cx, cy, 7 * c, 7 * c, c, '#000000')
        s.rect(cx + c, cy + c, 5 * c, 5 * c, c * 0.6, '#FFFFFF')
        s.rect(cx + 2 * c, cy + 2 * c, 3 * c, 3 * c, c * 0.4, '#000000')


def barcode(s, x, y, w, h, seed=3):
    s.rect(x - 12, y - 10, w + 24, h + 20, 10, '#FFFFFF')
    v, cx, d = seed, x, []
    while cx < x + w - 4:
        v = (v * 1103515245 + 12345) & 0x7FFFFFFF
        bw = 1.4 + (v % 3) * 1.3
        if (v >> 3) % 2:
            d.append('M%.1f %sh%.1fv%sh-%.1fz' % (cx, y, bw, h, bw))
        cx += bw + 1.2
    s.add('<path d="%s" fill="#000000"/>' % ''.join(d))


def keypad(s, y, keys, h=62, gap=10, x=16, w=328, style=None):
    cols = len(keys[0])
    kw = (w - (cols - 1) * gap) / cols
    for r, row in enumerate(keys):
        for c, k in enumerate(row):
            kx = x + c * (kw + gap); ky = y + r * (h + gap)
            fill, col = (style(k) if style else (s.S3, s.T))
            s.rect(round(kx, 1), ky, round(kw, 1), h, h / 2 if h < 70 else 22, fill)
            s.text(round(kx + kw / 2, 1), ky + h / 2 + 9, k, 24 if len(k) < 3 else 17, 500, col, 'middle')
    return y + len(keys) * (h + gap)


def bubble(s, y, lines, t, me=False, ink='#8FB8FF', name=None, pic=None):
    w = max(len(l) for l in lines) * 8.1 + 30
    h = 34 + len(lines) * 21
    x = W - 16 - w if me else (60 if pic else 16)
    if name and not me:
        s.text(x + 14, y - 6, name, 12.5, 700, ink)
    fill = s.acc if me else mixc(ink, 0.22, s.S1)
    s.rect(x, y, w, h, 22, fill)
    for i, l in enumerate(lines):
        s.text(x + 15, y + 26 + i * 21, l, 15.5, 400, s.on_acc if me else s.T)
    s.text(x + w - 14, y + h - 9, t, 11, 400, s.on_acc if me else s.T, 'end', '0.72')
    if pic and not me:
        s.avatar(34, y + h - 16, 16, pic, ink)
    return y + h + (22 if name else 10)


def mixc(a, pa, b):
    a = a.lstrip('#'); b = b.lstrip('#')
    return '#' + ''.join('%02X' % round(int(a[i:i + 2], 16) * pa + int(b[i:i + 2], 16) * (1 - pa)) for i in (0, 2, 4))


def composer(s, words='Text message'):
    s.rect(16, H - 76, 44, 44, 22, s.S3)
    s.icon('plus', 26, H - 66, 24, s.T)
    s.rect(68, H - 78, 220, 48, 24, s.S3)
    s.text(88, H - 48, words, 16, 400, s.Q)
    s.rect(296, H - 78, 48, 48, 24, s.acc)
    s.icon('mic', 308, H - 66, 24, s.on_acc)


def header_card(s, y, title, sub, pic=None, ink=None, h=96):
    s.card(16, y, 328, h)
    if pic:
        s.avatar(60, y + h / 2, 28, pic, ink or PEOPLE.get(pic, '#8FB8FF'))
        tx = 104
    else:
        tx = 32
    s.text(tx, y + h / 2 - 2, title, 19, 700, s.T)
    s.text(tx, y + h / 2 + 20, sub, 13.5, 400, s.Q)
    return y + h


# ------------------------------------------------------------------ Talk, Phone, Messages, Contacts
TALK_TABS = [('Calls', 'call'), ('Messages', 'message'), ('Contacts', 'person')]


def talk_1():
    s = S('talk', '9:05')
    s.top(176, large='Calls', actions=('more',))
    s.search(122, 'Search calls and contacts')
    chips(s, 192, ['All', 'Missed', 'Voicemail', 'Blocked'])
    y = sect(s, 254, 'Today')
    y = rows(s, y, [(('av', 'Sarah'), 'Sarah', 'Mobile · outgoing, 4 min', '8:52 am'), (('av', 'Ben'), 'Ben', 'Mobile · incoming, 12 min', '8:10 am')], 60)
    y = sect(s, y + 26, 'Yesterday')
    rows(s, y, [(('av', 'June'), ('Grandma June', DANGER), 'Home · missed', '5:41 pm'), (('av', 'Ava'), 'Ava', 'Mobile · outgoing, 2 min', '3:15 pm'),
                (('av', 'Noah'), 'Noah', 'Mobile · incoming, 6 min', '11:02 am')], 60)
    s.tabs(TALK_TABS, 0)
    return s.svg("Plenty Talk's Calls tab: search, the All, Missed, Voicemail and Blocked filters, and recent calls with Sarah, Ben, Grandma June, Ava and Noah, all made-up names.")


def talk_2():
    s = S('talk', '9:40')
    s.top(176, large='Messages', actions=('more',))
    s.search(122, 'Search texts')
    rows(s, 192, [(('av', 'Sarah'), ('Sarah', s.T), 'You: Saved you one by the window', '9:38 am'),
                  (('av', 'Family', '#F5C842'), 'Family', ('Ben: Dinner at 6? I can bring…', s.T), '8:10 am', s.tacc),
                  (('av', 'June'), 'Grandma June', 'Thank you for the photos!', 'Fri'), (('av', 'Ava'), 'Ava', 'See you at swimming', 'Thu'),
                  (('av', 'Noah'), 'Noah', 'Footy is on at 4 tomorrow', 'Wed')], 72)
    s.fab('message', H - 86 - 76, 'New text')
    s.tabs(TALK_TABS, 1)
    return s.svg("Plenty Talk's Messages tab: conversations with Sarah, the family group, Grandma June, Ava and Noah, all made-up people.")


def talk_3():
    s = S('talk', '10:20')
    s.top(176, large='Contacts', actions=('more',))
    s.search(122, 'Search contacts')
    rows(s, 192, [(('av', ME, '#5FD08F'), ('My card', s.T), ME + ' · mobile', ('ic', 'share'))], 68)
    y = sect(s, 292, 'Family')
    y = rows(s, y, [(('av', 'Sarah'), 'Sarah Carter', 'Mobile'), (('av', 'Ben'), 'Ben Carter', 'Mobile'), (('av', 'June'), 'Grandma June', 'Home and mobile')], 60)
    y = sect(s, y + 26, 'A')
    rows(s, y, [(('av', 'Ava'), 'Ava Carter', 'Mobile')], 60)
    s.tabs(TALK_TABS, 2)
    return s.svg("Plenty Talk's Contacts tab, with My card first (Alex Carter), then the family: Sarah, Ben and Grandma June, all made-up names.")


def talk_4():
    s = S('talk', '9:38')
    s.top(96, title='Sarah', back=True, actions=('call', 'more'), avatar=('Sarah', PEOPLE['Sarah']))
    s.text(180, 128, 'Today', 12.5, 600, s.Q, 'middle')
    y = bubble(s, 146, ["We're at the café, got a", 'table inside'], '9:12 am', True)
    y = bubble(s, y + 8, ['Running 15 minutes late,', 'sorry!'], '9:37 am', ink=PEOPLE['Sarah'])
    y = bubble(s, y, ['Can you save me a seat?'], '9:37 am', ink=PEOPLE['Sarah'])
    y = bubble(s, y + 8, ['Saved you one by the', 'window. See you soon'], '9:38 am', True)
    composer(s)
    return s.svg("A conversation in Plenty Talk with Sarah, a made-up person, her bubbles in her own blue: she's running late and asks you to save her a seat.")


def talk_5():
    s = S('talk', '6:20')
    s.top(176, back=True, title='', actions=('more',))
    s.avatar(48, 118, 26, 'June', PEOPLE['June'])
    s.text(88, 116, 'Grandma June', 22, 700, '#FFFFFF')
    s.text(88, 140, 'Home and mobile', 14, 400, '#FFFFFF', op='0.82')
    tiles(s, 192, [('Call', 'call'), ('Text', 'message'), ('Contact', 'person')])
    y = sect(s, 300, 'Yesterday')
    s.card(16, y, 328, 74)
    s.icon('call', 32, y + 14, 22, DANGER)
    s.text(64, y + 30, 'Missed call', 15.5, 500, DANGER)
    s.text(64, y + 52, 'Home · 5:41 pm', 13, 400, s.Q)
    y += 84
    s.card(16, y, 328, 100)
    s.icon('voicemail', 32, y + 14, 22, s.tacc)
    s.text(64, y + 30, 'Voicemail, 0:24', 15.5, 500, s.T)
    para(s, 64, y + 54, ['"Hi love, ring me back when', 'you can. Nothing urgent."'], 13.5, s.Q, 20)
    y += 110
    y = bubble(s, y, ['Sorry I missed you! Ringing', 'now'], '5:58 pm', True)
    bubble(s, y, ['Thank you for the photos!'], '6:12 pm', ink=PEOPLE['June'])
    return s.svg('Everything with Grandma June on one timeline: a missed call, her voicemail written out in words, and your texts, all made up.')


PHONE_TABS = [('Calls', 'call'), ('Contacts', 'person')]


def phone_1():
    s = S('phone', '9:05')
    s.top(156, large='Recents', actions=('search', 'more'))
    y = sect(s, 190, 'Today')
    y = rows(s, y, [(('av', 'Sarah'), 'Sarah', 'Mobile · outgoing', '8:52 am'), (('av', 'Ben'), 'Ben', 'Mobile · incoming', '8:10 am')], 60)
    y = sect(s, y + 26, 'Yesterday')
    y = rows(s, y, [(('av', 'June'), ('Grandma June', DANGER), 'Home · missed', '5:41 pm'), (('av', 'Ava'), 'Ava', 'Mobile · outgoing', '3:15 pm')], 60)
    y = sect(s, y + 26, 'Thursday')
    rows(s, y, [(('av', 'Noah'), 'Noah', 'Mobile · incoming', '7:30 pm')], 60)
    s.tabs(PHONE_TABS, 0)
    return s.svg("Plenty Phone's Recents in true black, grouped by day (today, yesterday, Thursday), with made-up names.")


def phone_2():
    s = S('phone', '9:06')
    s.top(96, title='Dial pad', back=True, actions=('more',))
    s.text(180, 196, 'Enter a number', 24, 400, s.Q, 'middle')
    s.line(40, 230, 320)
    keys = [['1', '2', '3'], ['4', '5', '6'], ['7', '8', '9'], ['*', '0', '#']]
    sub = {'2': 'ABC', '3': 'DEF', '4': 'GHI', '5': 'JKL', '6': 'MNO', '7': 'PQRS', '8': 'TUV', '9': 'WXYZ', '0': '+'}
    for r, row in enumerate(keys):
        for c, k in enumerate(row):
            cx = 84 + c * 96; cy = 300 + r * 88
            s.add('<circle cx="%s" cy="%s" r="36" fill="%s"/>' % (cx, cy, s.S3))
            s.text(cx, cy + 6, k, 28, 500, s.T, 'middle')
            if k in sub:
                s.text(cx, cy + 24, sub[k], 10, 600, s.Q, 'middle')
    s.add('<circle cx="180" cy="672" r="36" fill="%s"/>' % s.bar)
    s.icon('call', 166, 658, 28, '#FFFFFF')
    return s.svg("Plenty Phone's dial pad with nothing typed yet: the number field above the keys, and the call button.")


def phone_3():
    s = S('phone', '6:00')
    s.top(156, large='Voicemail', sub='3 messages', actions=('search', 'more'))
    items = [('June', 'Grandma June', 'Yesterday, 5:41 pm · 0:24', ['"Hi love, ring me back when you can.', 'Nothing urgent."']),
             ('Ben', 'Ben', 'Thursday, 2:10 pm · 0:31', ['"Running late at work, I\'ll grab', 'the bread on the way home."']),
             ('Noah', 'Noah', 'Monday, 4:05 pm · 0:12', ['"Footy finished early, can you', 'pick me up?"'])]
    y = 172
    for p, n, when, words in items:
        s.card(16, y, 328, 150)
        s.avatar(48, y + 36, 20, p, PEOPLE[p])
        s.text(80, y + 32, n, 15.5, 600, s.T)
        s.text(80, y + 52, when, 12.5, 400, s.Q)
        para(s, 32, y + 88, words, 14, s.T, 20)
        s.icon('play', 300, y + 22, 24, s.tacc, 1.9, s.tacc)
        y += 160
    return s.svg("Plenty Phone's voicemail with each message written out in words: Grandma June, Ben and Noah, all made up.")


def phone_4():
    s = S('phone', '7:15')
    s.top(156, large='Statistics', sub='This month', actions=('more',))
    chips(s, 172, ['Week', 'Month', 'Year'], 1)
    s.card(16, 224, 328, 96)
    s.text(32, 258, 'Time on calls', 13.5, 600, s.Q)
    s.text(32, 296, '6 h 42 min', 28, 700, s.T)
    s.text(328, 296, '94 calls', 14, 500, s.Q, 'end')
    y = sect(s, 352, 'Who you talk to most')
    y = rows(s, y, [(('av', 'Sarah'), 'Sarah', '31 calls', '2 h 10 min'), (('av', 'June'), 'Grandma June', '14 calls', '1 h 35 min'), (('av', 'Ben'), 'Ben', '22 calls', '1 h 02 min')], 60)
    sect(s, y + 26, 'When you call')
    bars(s, 30, y + 52, 300, 70, [2, 6, 9, 5, 7, 12, 4], ['M', 'T', 'W', 'T', 'F', 'S', 'S'], hi=5)
    return s.svg('Call statistics in Plenty Phone for this month: 6 hours 42 minutes on calls, who you talk to most (Sarah, Grandma June, Ben), and which days.')


def settings_screen(app, time, title, extra):
    s = S(app, time)
    s.top(156, large='Settings', actions=('search',))
    rowsd = [('tile', 'server'), ('tile', 'people'), ('tile', 'shield'), ('tile', 'gear'), ('tile', 'bell'), ('tile', 'apps'), ('tile', 'book')]
    names = [('Plenty Connect', 'Joined · in step'), ('Your data', 'Export, import and backups'), ('Privacy and security', 'App lock, screenshots'),
             (extra[0], extra[1]), ('Notifications', 'What lets you know'), ('Make it yours', 'Theme, colours, widgets'), ('Help and About', 'Questions, feedback, version')]
    rows(s, 172, [(rowsd[i], n, sub, ('ic', 'chev', s.Q)) for i, (n, sub) in enumerate(names)], 64)
    return s


def phone_5():
    s = settings_screen('phone', '7:20', 'Settings', ('Calls and dial pad', 'Blocking, voicemail, ringing'))
    s.add('')
    return s.svg("Plenty Phone's Settings in the same order as every Plenty app: Plenty Connect, Your data, Privacy and security, Calls and dial pad, Notifications, Make it yours, then Help and About.")


MSG_TABS = [('Messages', 'message'), ('Contacts', 'person')]


def messages_1():
    s = S('messages', '9:40')
    s.top(176, large='Messages', actions=('more',))
    s.search(122, 'Search texts')
    y = sect(s, 208, 'Pinned')
    for i, n in enumerate(['Sarah', 'Ben', 'June']):
        cx = 52 + i * 86
        s.avatar(cx, 248, 26, n, PEOPLE[n])
        s.text(cx, 296, 'Grandma June' if n == 'June' else n, 13, 500, s.T, 'middle')
    rows(s, 316, [(('av', 'Family', '#F5C842'), 'Family', ('Ben: Dinner at 6? I can bring…', s.T), '8:10 am', s.tacc),
                  (('av', 'Ava'), 'Ava', 'See you at swimming', 'Thu'), (('av', 'Noah'), 'Noah', 'Footy is on at 4 tomorrow', 'Wed')], 72)
    s.fab('message', H - 86 - 76, 'New text')
    s.tabs(MSG_TABS, 0)
    return s.svg('The Plenty Messages inbox: Sarah, Ben and Grandma June pinned at the top, then the family group, Ava and Noah, all made-up names.')


def messages_2():
    s = S('messages', '8:15')
    s.top(96, title='Ava', back=True, actions=('call', 'more'), avatar=('Ava', PEOPLE['Ava']))
    s.text(180, 128, 'Thursday', 12.5, 600, s.Q, 'middle')
    y = bubble(s, 146, ['Can you drop my goggles', 'at the pool?'], '4:02 pm', ink=PEOPLE['Ava'])
    y = bubble(s, y, ['On my way, 10 minutes'], '4:05 pm', True)
    y = bubble(s, y, ['Thank you!! See you at', 'swimming'], '4:06 pm', ink=PEOPLE['Ava'])
    s.text(180, y + 18, 'Today', 12.5, 600, s.Q, 'middle')
    bubble(s, y + 36, ['Lesson is at 11 today'], '8:14 am', True)
    composer(s)
    return s.svg('A conversation in Plenty Messages with Ava, a made-up person, about swimming.')


def messages_3():
    s = S('messages', '8:12')
    s.top(96, title='Family', back=True, actions=('call', 'more'), avatar=('Family', '#F5C842'))
    s.text(180, 128, 'Today', 12.5, 600, s.Q, 'middle')
    y = bubble(s, 160, ['Dinner at 6? I can bring', 'dessert'], '8:10 am', ink=PEOPLE['Ben'], name='Ben', pic='Ben')
    y = bubble(s, y, ["Yes! Lamb shawarma", "tonight"], '8:11 am', ink=PEOPLE['Sarah'], name='Sarah', pic='Sarah')
    y = bubble(s, y, ['Can I have a friend over?'], '8:11 am', ink=PEOPLE['Noah'], name='Noah', pic='Noah')
    bubble(s, y + 6, ["Sure, I'll add more", 'flatbreads to the list'], '8:12 am', True)
    composer(s)
    return s.svg("A group text in Plenty Messages, the made-up Carter family, with each person's name and picture on their bubbles: Ben, Sarah and Noah planning dinner at 6.")


def messages_4():
    s = S('messages', '10:05')
    s.top(176, back=True, title='Search', actions=())
    s.search(112, 'swimming')
    chips(s, 184, ['Photos', 'Links', 'Dates', 'From Ava'], top=False)
    y = sect(s, 252, 'Recent searches')
    y = rows(s, y, [(('ic', 'hourly', s.Q), 'pool'), (('ic', 'hourly', s.Q), 'flatbreads'), (('ic', 'hourly', s.Q), 'Hobart')], 54)
    y = sect(s, y + 26, 'Results')
    rows(s, y, [(('av', 'Ava'), 'Ava', 'See you at swimming', 'Thu'), (('av', 'Ava'), 'Ava', 'Lesson is at 11 today', '8:14 am')], 64)
    return s.svg('Search in Plenty Messages, with filters first (photos, links, dates, a person), recent searches, then the texts that match.')


def messages_5():
    s = S('messages', '6:30')
    s.top(96, title='Photos and links', back=True, actions=('more',))
    chips(s, 112, ['Photos', 'Links', 'Files'], 0)
    y = sect(s, 176, 'January')
    y = grid(s, 16, y, 4, 8, 78, 5, 0)
    y = sect(s, y + 22, 'December')
    grid(s, 16, y, 4, 12, 78, 5, 3)
    return s.svg('Every photo from a conversation in Plenty Messages, in a grid by month (January, then December).')


def contacts_1():
    s = S('contacts', '10:20')
    s.top(176, large='Contacts', actions=('more',))
    s.search(122, 'Search contacts')
    rows(s, 192, [(('av', ME, '#5FD08F'), 'My card', ME, ('ic', 'share'))], 68)
    y = sect(s, 292, 'Family')
    y = rows(s, y, [(('av', 'Sarah'), 'Sarah Carter', 'Mobile'), (('av', 'Ben'), 'Ben Carter', 'Mobile'), (('av', 'June'), 'Grandma June', 'Home and mobile')], 58)
    y = sect(s, y + 26, 'Favourites')
    rows(s, y, [(('av', 'Ava'), 'Ava Carter', 'Mobile'), (('av', 'Noah'), 'Noah Carter', 'Mobile')], 58)
    s.fab('plus', H - 96)
    return s.svg('The Plenty Contacts list: My card (Alex Carter), the family and favourites, all made-up names.')


def contacts_2():
    s = S('contacts', '10:22')
    s.top(156, large='All contacts', sub='48 people', actions=('search', 'more'))
    names = [('A', [('Ava Carter', 'Ava'), ('Amir Haddad', None)]), ('B', [('Ben Carter', 'Ben'), ('Bella Nguyen', None)]), ('C', [('Chloe Park', None)]), ('D', [('Dev Patel', None)])]
    y = 172
    cols = ['#F2A779', '#7FD6C2', '#B9A4FF', '#FFC8DD']
    k = 0
    for letter, ppl in names:
        y = sect(s, y + 18, letter)
        items = []
        for n, p in ppl:
            items.append((('av', n, cols[k % 4]), n))
            k += 1
        y = rows(s, y, items, 54, 16, 304)
    for i, l in enumerate('ABCDEFGHIJKLMNOPRSTWZ'):
        s.text(344, 186 + i * 25, l, 11, 700, s.tacc if l in 'ABCD' else s.Q, 'middle')
    return s.svg('The whole Plenty Contacts list from A to Z, with the letters down the side, all made-up names.')


def contacts_3():
    s = S('contacts', '11:00')
    s.top(156, large='Tidy up', sub='5 things to look at', actions=('more',))
    y = sect(s, 190, 'Look doubled up')
    s.card(16, y, 328, 118)
    s.avatar(52, y + 36, 20, 'Ben', PEOPLE['Ben'])
    s.text(84, y + 32, 'Ben Carter', 15.5, 600, s.T)
    s.text(84, y + 52, 'and "Ben C", same mobile', 13, 400, s.Q)
    btn(s, 32, y + 66, 140, 'Merge', True, 40)
    btn(s, 184, y + 66, 140, 'Not the same', False, 40)
    y = sect(s, y + 146, 'Missing details')
    rows(s, y, [(('tile', 'warn', s.tint(18), WARN), 'Chloe Park', 'Number has no country code', ('ic', 'chev', s.Q)),
                (('tile', 'person'), 'No name', 'A number with no name', ('ic', 'chev', s.Q)),
                (('tile', 'warn', s.tint(18), WARN), 'Dev Patel', "A number that can't be right", ('ic', 'chev', s.Q))], 64)
    return s.svg('Tidy up in Plenty Contacts: doubled-up contacts to merge, and missing details to review, with made-up names.')


def contacts_4():
    s = S('contacts', '9:00')
    s.top(156, large='Dates', sub='Birthdays and anniversaries', actions=('more',))
    y = sect(s, 190, 'Coming up')
    y = rows(s, y, [(('av', 'Noah'), 'Noah', 'Birthday, turns 12 · Thu 14 Jan', 'In 5 days', s.tacc),
                    (('av', 'June'), 'Grandma June', 'Birthday · Tue 26 Jan', 'In 17 days')], 64)
    y = sect(s, y + 26, 'Later this year')
    rows(s, y, [(('av', 'Sarah'), 'Sarah and Alex', 'Anniversary · 20 March', 'Mar'), (('av', 'Ava'), 'Ava', 'Birthday, turns 9 · 2 June', 'Jun'),
                (('av', 'Ben'), 'Ben', 'Birthday · 18 September', 'Sep')], 64)
    return s.svg("Every birthday and anniversary in one place in Plenty Contacts: Noah's birthday in 5 days, then Grandma June, Sarah and Alex's anniversary, Ava and Ben.")


def contacts_5():
    s = S('contacts', '4:00')
    s.top(176, back=True, title='', actions=('more',))
    s.rect(20, 92, 52, 52, 16, '#FFFFFF2E')
    s.icon('people', 34, 106, 24, '#FFFFFF')
    s.text(88, 116, 'Swimming parents', 22, 700, '#FFFFFF')
    s.text(88, 140, '6 people', 14, 400, '#FFFFFF', op='0.82')
    tiles(s, 192, [('Text all', 'message'), ('Email all', 'mail'), ('Share', 'share')])
    y = sect(s, 300, 'People')
    rows(s, y, [(('av', 'Amir Haddad', '#7FD6C2'), 'Amir Haddad', 'Mobile'), (('av', 'Bella Nguyen', '#B9A4FF'), 'Bella Nguyen', 'Mobile'),
                (('av', 'Chloe Park', '#FFC8DD'), 'Chloe Park', 'Mobile'), (('av', 'Sarah'), 'Sarah Carter', 'Mobile')], 60)
    return s.svg('A group of contacts with its own page in Plenty Contacts: Swimming parents, 6 made-up people, with Text all, Email all and Share.')


# ------------------------------------------------------------------ Connect
CONNECT_TABS = [('Home', 'home'), ('Apps', 'apps'), ('People', 'people'), ('Server', 'server')]


def connect_1():
    s = S('connect', '7:30')
    s.top(156, large='Home', sub='The Carter household', actions=('gear',))
    s.card(16, 172, 328, 100, s.tint(30))
    s.add('<circle cx="52" cy="212" r="20" fill="%s"/>' % s.acc)
    s.icon('check', 40, 200, 24, s.on_acc, 2.4)
    s.text(84, 208, "Everything's in step", 18, 700, s.T)
    s.text(84, 230, '4 people · 7 phones', 13.5, 400, s.Q)
    s.text(32, 258, 'Backed up tonight at 3:00 am.', 14, 500, s.T)
    y = sect(s, 304, 'Server health')
    y = rows(s, y, [(('tile', 'restore'), 'Last backup', None, 'Today, 3:00 am'), (('tile', 'disk'), 'Space', None, '62% free'), (('tile', 'update'), 'Plenty Connect', None, 'Up to date')], 56)
    y = sect(s, y + 26, 'Waiting for you')
    rows(s, y, [(('av', 'Noah'), 'Noah asks to join Music', 'Teen · needs an adult', 'Allow', s.tacc)], 64)
    s.tabs(CONNECT_TABS, 0)
    return s.svg("Plenty Connect's Home for an admin: everything's in step, backups, space, and what's waiting (Noah asking to join Music).")


def connect_2():
    s = S('connect', '7:32')
    s.top(156, large='People', sub='The Carter household', actions=('plus',))
    rows(s, 172, [(('av', ME, '#5FD08F'), ME, '2 phones', 'Admin', s.tacc), (('av', 'Sarah'), 'Sarah Carter', '2 phones', 'Admin', s.tacc),
                  (('av', 'Ben'), 'Ben Carter', '1 phone', 'Adult'), (('av', 'Ava'), 'Ava Carter', '1 tablet', 'Child'),
                  (('av', 'Noah'), 'Noah Carter', '1 phone', 'Teen'), (('av', 'June'), 'Grandma June', 'Visits on weekends', 'Carer')], 66)
    s.tabs(CONNECT_TABS, 2)
    return s.svg('The People tab in Plenty Connect: everyone in a made-up household with their roles: Alex and Sarah are admins, Ben is an adult, Ava a child, Noah a teen and Grandma June a carer.')


def connect_3():
    s = S('connect', '7:35')
    s.top(96, title='Backups', back=True, actions=('more',))
    s.card(16, 112, 328, 132, s.tint(30))
    s.icon('shield', 32, 130, 28, s.tacc)
    s.text(72, 148, 'Backed up and checked', 18, 700, s.T)
    s.text(72, 170, 'Last night at 3:00 am', 13.5, 400, s.Q)
    s.text(32, 204, 'Test restore passed on Sunday.', 14, 500, s.T)
    s.text(32, 226, 'A copy also goes to your USB drive.', 13.5, 400, s.Q)
    btn(s, 16, 260, 328, 'Back up now')
    y = sect(s, 344, 'Nightly copies')
    rows(s, y, [(('tile', 'restore'), 'Saturday 9 January', '3:00 am · 1.8 GB'), (('tile', 'restore'), 'Friday 8 January', '3:00 am · 1.8 GB'),
                (('tile', 'restore'), 'Thursday 7 January', '3:00 am · 1.7 GB'), (('tile', 'restore'), 'Wednesday 6 January', '3:00 am · 1.7 GB')], 60)
    return s.svg("Plenty Connect's server backups: one status card (backed up last night at 3:00 am and checked), with the nightly copies below.")


def connect_4():
    s = S('connect', '7:40')
    s.top(96, title='Plenty Calendar', back=True, actions=('more',))
    header_card(s, 112, 'Calendar', 'Switched on · 5 people use it')
    y = sect(s, 236, 'What it keeps in step')
    y = rows(s, y, [(('tile', 'today'), 'Calendars and events', '4 calendars · 312 events'), (('tile', 'share'), 'Shared calendars', 'Family, School terms')], 62)
    y = sect(s, y + 26, 'Who has it switched on')
    rows(s, y, [(('av', ME, '#5FD08F'), ME, None, ('ic', 'check', OK)), (('av', 'Sarah'), 'Sarah Carter', None, ('ic', 'check', OK)),
                (('av', 'Ben'), 'Ben Carter', None, ('ic', 'check', OK)), (('av', 'Ava'), 'Ava Carter', None, ('ic', 'check', OK))], 54)
    return s.svg("One app's page in Plenty Connect, Plenty Calendar: what it syncs (calendars and events, shared calendars) and who has it switched on.")


def connect_5():
    s = S('connect', '7:45')
    s.top(96, title="Ben's devices", back=True, actions=('more',))
    rows(s, 112, [(('tile', 'phone'), "Ben's phone", 'Synced 2 min ago', ('ic', 'check', OK)),
                  (('tile', 'apps'), 'Tablet', 'Synced yesterday', ('ic', 'check', OK))], 66)
    y = sect(s, 272, 'Tidy up old ones', WARN)
    s.card(16, y, 328, 128)
    s.icon('warn', 32, y + 18, 24, WARN)
    s.text(66, y + 36, 'Old phone', 15.5, 600, s.T)
    s.text(66, y + 56, 'Not seen for 94 days', 13, 400, s.Q)
    btn(s, 32, y + 72, 140, 'Disconnect', True, 40)
    btn(s, 184, y + 72, 140, 'Keep', False, 40)
    return s.svg("One person's phones and tablets in Plenty Connect (Ben's), with a tidy-up for an old phone not seen for 94 days.")


# ------------------------------------------------------------------ Calendar
def cal_month(s, y0, light=False):
    for i, dname in enumerate(['M', 'T', 'W', 'T', 'F', 'S', 'S']):
        s.text(38 + i * 47, y0, dname, 12.5, 600, s.Q, 'middle')
    nums = [28, 29, 30, 31] + list(range(1, 32))
    dots = {4: [s.acc], 9: [s.acc, '#8FB8FF', '#F5C842'], 12: ['#8FB8FF'], 14: ['#B9A4FF'], 15: [s.acc], 18: ['#F5C842'], 22: [s.acc, '#8FB8FF'], 26: ['#FFC8DD'], 29: [s.acc]}
    for k, n in enumerate(nums[:35]):
        row, col = divmod(k, 7)
        cx = 38 + col * 47; cy = y0 + 32 + row * 50
        faded = k < 4
        on = n == 9 and not faded
        if on:
            s.add('<circle cx="%s" cy="%s" r="18" fill="%s"/>' % (cx, cy - 5, s.acc))
        s.text(cx, cy, str(n), 15, 700 if on else 400, s.on_acc if on else (s.Q if faded else s.T), 'middle')
        if not faded:
            for j, c in enumerate(dots.get(n, [])):
                s.add('<circle cx="%s" cy="%s" r="2.6" fill="%s"/>' % (cx - (len(dots[n]) - 1) * 4 + j * 8, cy + 18, c))
    return y0 + 32 + 5 * 50


def calendar_1():
    s = S('calendar', '7:30')
    s.top(156, large='January 2027', sub='Family and mine', actions=('search', 'gear'))
    y = cal_month(s, 190)
    y = sect(s, y + 8, 'Saturday 9 January')
    rows(s, y, [(('bar', '#8FB8FF'), 'Café with Sarah', '9:30 am'), (('bar', s.acc), "Ben's flight to Hobart", '1:10 pm'), (('bar', '#F5C842'), 'Dinner at home', '6:00 pm')], 58)
    return s.svg("Plenty Calendar's month view for January 2027, with the family's events in colour, and Saturday 9 January's three events below.")


def calendar_2():
    s = S('calendar', '7:32')
    s.top(176, back=True, title='', actions=('more',))
    s.text(20, 112, "Ben's flight to Hobart", 26, 700, '#FFFFFF')
    s.text(20, 140, 'Saturday 9 January', 15, 400, '#FFFFFF', op='0.85')
    s.text(20, 160, '1:10 pm to 3:20 pm', 15, 400, '#FFFFFF', op='0.85')
    tiles(s, 192, [('Maps', 'map'), ('Remind', 'bell'), ('Share', 'share')])
    y = rows(s, 284, [(('ic', 'map'), 'Brisbane Airport', 'Where'), (('ic', 'bell'), '2 hours before', 'Reminder'), (('ic', 'today'), 'Family', 'Calendar'), (('ic', 'people'), 'Ben, Sarah', 'Who')], 62)
    return s.svg("An event's page in Plenty Calendar with Maps, Remind and Share: Ben's flight to Hobart on Saturday 9 January, 1:10 pm to 3:20 pm.")


def calendar_3():
    s = S('calendar', '7:34')
    s.top(156, large='This week', sub='6 to 10 January', actions=('search', 'gear'))
    days = ['Wed 6', 'Thu 7', 'Fri 8', 'Sat 9', 'Sun 10']
    x0 = 52; cw = 58
    for i, d in enumerate(days):
        s.text(x0 + i * cw + cw / 2, 190, d, 12, 700 if i == 3 else 500, s.tacc if i == 3 else s.Q, 'middle')
    for h in range(7):
        y = 210 + h * 64
        s.text(44, y + 4, ['8 am', '9 am', '10 am', '11 am', '12 pm', '1 pm', '2 pm'][h], 11, 400, s.Q, 'end')
        s.line(50, y, 344)
    ev = [(0, 2, 1.5, '#B9A4FF', 'Swimming', 'Ava, 10 am'), (1, 3.5, 1, '#FFC8DD', 'Lunch', 'with June'), (2, 0.5, 1, '#8FB8FF', 'Bins', '8:30 am'),
          (2, 4, 2, s.acc, 'Work', 'from home'), (3, 1.5, 1, '#8FB8FF', 'Café', 'Sarah, 9:30'), (3, 5.17, 1.83, s.acc, 'Flight', 'Ben, 1:10')]
    for d, st, ln, c, a, b in ev:
        x = x0 + d * cw + 2; y = 210 + st * 64
        s.rect(x, y + 2, cw - 4, ln * 64 - 4, 10, mixc(c, 0.3, s.S1))
        s.rect(x, y + 2, 4, ln * 64 - 4, 2, c)
        s.text(x + 9, y + 20, a, 11.5, 700, s.T)
        s.text(x + 9, y + 35, b, 10.5, 400, s.Q)
    s.card(16, 668, 328, 60)
    s.text(32, 704, 'Days shown', 14, 500, s.T)
    s.rect(140, 696, 150, 6, 3, s.S3)
    s.rect(140, 696, 100, 6, 3, s.acc)
    s.add('<circle cx="240" cy="699" r="10" fill="%s"/>' % s.acc)
    s.text(328, 704, '5', 14, 700, s.T, 'end')
    return s.svg("Plenty Calendar's week view by the hour, Wednesday 6 to Sunday 10 January, with a slider for how many days to show (5). Saturday has the café with Sarah at 9:30 and Ben's flight at 1:10.")


def calendar_4():
    s = S('calendar', '7:36')
    s.top(156, large='Agenda', sub='Coming up', actions=('search', 'gear'))
    y = sect(s, 190, 'Saturday 9 January')
    y = rows(s, y, [(('bar', '#8FB8FF'), 'Café with Sarah', '9:30 am'), (('bar', s.acc), "Ben's flight to Hobart", '1:10 pm'), (('bar', '#F5C842'), 'Dinner at home', '6:00 pm')], 56)
    y = sect(s, y + 26, 'Sunday 10 January')
    y = rows(s, y, [(('bar', '#B9A4FF'), 'Footy: Noah', '4:00 pm')], 56)
    y = sect(s, y + 26, 'Tuesday 12 January')
    rows(s, y, [(('bar', '#8FB8FF'), 'Dentist: Ava', '9:00 am'), (('bar', s.acc), 'Pay the swimming fees', 'All day')], 56)
    return s.svg("Plenty Calendar's agenda, grouped by day: Saturday 9, Sunday 10 and Tuesday 12 January.")


def calendar_5():
    s = S('calendar', '7:30', theme='light')
    s.top(156, large='January 2027', sub='Family and mine', actions=('search', 'gear'))
    y = cal_month(s, 190)
    y = sect(s, y + 8, 'Saturday 9 January')
    rows(s, y, [(('bar', '#5B8DEF'), 'Café with Sarah', '9:30 am'), (('bar', s.acc), "Ben's flight to Hobart", '1:10 pm'), (('bar', '#D9A400'), 'Dinner at home', '6:00 pm')], 58)
    return s.svg("Plenty Calendar's month view for January 2027 in the light theme.")


# ------------------------------------------------------------------ Bookmarks
BM_TABS = [('Links', 'list'), ('Folders', 'books'), ('Reading list', 'book' if 'book' in ICON else 'books'), ('Browsers', 'discover')]


def bm_rows(s, y, light=False):
    y = sect(s, y, 'Today')
    y = rows(s, y, [(('sq', '#4F8A8B'), 'Slow-cooked lamb shawarma', 'recipes.example · 8 min read'), (('sq', '#C58B3C'), 'Balcony herbs for beginners', 'garden.example · 6 min read')], 66)
    y = sect(s, y + 26, 'Yesterday')
    return rows(s, y, [(('sq', '#5C6BC0'), 'Hobart in three days', 'travel.example · 11 min read'), (('sq', '#8C5A3C'), 'Kids\' swimming: what to pack', 'family.example · 4 min read')], 66)


def bookmarks_1():
    s = S('bookmarks', '8:40')
    s.top(176, large='Links', actions=('more',))
    s.search(122, 'Search links')
    chips(s, 190, ['All', 'Unread', 'Favourites', 'Recipes'])
    bm_rows(s, 252)
    s.tabs([('Links', 'list'), ('Folders', 'books'), ('Reading', 'book' if 'book' in ICON else 'books'), ('Browsers', 'discover')], 0)
    return s.svg('Saved links in Plenty Bookmarks grouped by day (today and yesterday), with search and filters. The sites are made up.')


def bookmarks_2():
    s = S('bookmarks', '8:42')
    s.top(96, title='', back=True, actions=('more',))
    s.rect(16, 112, 328, 170, 24, '#4F8A8B')
    photo(s, 16, 112, 328, 170, 1, 24)
    s.text(20, 318, 'Slow-cooked lamb shawarma', 21, 700, s.T)
    s.text(20, 344, 'recipes.example · 8 min read', 13.5, 400, s.Q)
    para(s, 20, 380, ['Saved today at 7:55 am, in Recipes.', 'Sarah added a note: "For Saturday".'], 14, s.Q, 21)
    tiles(s, 432, [('Open', 'discover'), ('Read', 'books'), ('Share', 'share'), ('Favourite', 'star' if 'star' in ICON else 'bell')])
    rows(s, 530, [(('ic', 'books'), 'Folder', None, 'Recipes'), (('ic', 'list'), 'Tags', None, 'dinner, lamb')], 56)
    return s.svg('One saved link in Plenty Bookmarks with Open, Read, Share and Favourite: a made-up lamb shawarma recipe page.')


def bookmarks_3():
    s = S('bookmarks', '8:45')
    s.top(96, title='Reader', back=True, actions=('more',))
    s.text(20, 146, 'Slow-cooked lamb', 26, 700, s.T)
    s.text(20, 178, 'shawarma', 26, 700, s.T)
    s.text(20, 206, 'recipes.example · 8 min read', 13.5, 400, s.Q)
    para(s, 20, 252, ['Rub the lamb with garlic, cumin,', 'paprika and a little cinnamon the', 'night before, so the flavour goes', 'all the way through.', '', 'Roast it low and slow, then rest', 'it under foil while you warm the', 'flatbreads and make the garlic', 'yoghurt.'], 17, s.T, 28)
    return s.svg('A saved page in the clean reader view in Plenty Bookmarks: a made-up recipe with big, easy-to-read words and nothing else.')


def bookmarks_4():
    s = S('bookmarks', '8:40', theme='light')
    s.top(176, large='Links', actions=('more',))
    s.search(122, 'Search links')
    items = [('Slow-cooked lamb shawarma', 'recipes.example'), ("Balcony herbs for beginners", 'garden.example'), ('Hobart in three days', 'travel.example'),
             ("Kids' swimming: what to pack", 'family.example'), ('Fixing a dripping tap', 'home.example'), ('Banana bread that works', 'recipes.example'), ('School term dates', 'school.example')]
    rows(s, 192, [(None, a, b) for a, b in items], 58)
    s.tabs([('Links', 'list'), ('Folders', 'books'), ('Reading', 'books'), ('Browsers', 'discover')], 0)
    return s.svg('The compact list of saved links in Plenty Bookmarks in the light theme, with made-up sites.')


# ------------------------------------------------------------------ Budget
BUDGET_TABS = [('Home', 'home'), ('Activity', 'list'), ('Scan', 'radar'), ('Budget', 'week'), ('Insights', 'hourly')]


def budget_home(s, over=False):
    s.top(156, large='January', sub='Household budget', actions=('search', 'gear'))
    dz = '#B3261E' if s.light else DANGER
    s.card(16, 172, 328, 150, mixc(DANGER, 0.14, s.S1) if over else s.tint(22))
    s.text(32, 206, 'Overspent this month' if over else 'Left to spend this month', 13.5, 600, dz if over else s.tacc)
    s.text(32, 252, '−$146' if over else '$1,284', 40, 700, s.T)
    s.text(32, 280, 'of $4,200 planned', 13.5, 400, s.Q)
    s.rect(32, 298, 296, 8, 4, s.S3)
    s.rect(32, 298, 296 if over else 200, 8, 4, dz if over else s.acc)
    y = sect(s, 354, 'Accounts')
    rows(s, y, [(('tile', 'disk'), 'Everyday', None, '$2,310.40'), (('tile', 'shield'), 'Savings', None, '$8,920.00'), (('tile', 'disk'), 'Credit card', None, '−$412.15', dz)], 58)
    s.tabs(BUDGET_TABS, 0)


def budget_1():
    s = S('budget', '9:00')
    budget_home(s)
    return s.svg("Plenty Budget's Home: $1,284 left to spend this month, and each account's balance, with made-up amounts.")


def budget_2():
    s = S('budget', '9:02')
    s.top(156, large='Budget', sub='January', actions=('gear',))
    s.text(160, 190, 'Planned', 12.5, 600, s.Q, 'end'); s.text(246, 190, 'Spent', 12.5, 600, s.Q, 'end'); s.text(328, 190, 'Left', 12.5, 600, s.Q, 'end')
    cats = [('Groceries', 900, 612), ('Fuel', 300, 188), ('Eating out', 250, 231), ('Kids', 400, 355), ('Bills', 1200, 940), ('Fun', 200, 90)]
    s.card(16, 204, 328, len(cats) * 56 + 8)
    for i, (c, pl, sp) in enumerate(cats):
        y = 208 + i * 56
        if i:
            s.line(32, y, 328)
        s.text(32, y + 24, c, 15, 500, s.T)
        s.rect(32, y + 36, 110, 5, 2.5, s.S3)
        s.rect(32, y + 36, 110 * sp / pl, 5, 2.5, s.acc if sp / pl < 0.9 else WARN)
        s.text(160, y + 32, '$%d' % pl, 13.5, 400, s.Q, 'end')
        s.text(246, y + 32, '$%d' % sp, 13.5, 400, s.T, 'end')
        s.text(328, y + 32, '$%d' % (pl - sp), 13.5, 700, s.tacc if sp / pl < 0.9 else WARN, 'end')
    s.tabs(BUDGET_TABS, 3)
    return s.svg("Plenty Budget's budget table for January: planned, spent and left for groceries, fuel, eating out, kids, bills and fun, with made-up amounts.")


def budget_3():
    s = S('budget', '9:05')
    s.top(176, large='Activity', actions=('more',))
    s.search(122, 'Search transactions')
    y = sect(s, 208, 'Today')
    y = rows(s, y, [(('tile', 'cart'), 'Groceries', 'Everyday · 3:32 pm', '−$86.40'), (('tile', 'recipes'), 'Café', 'Credit card · 9:50 am', '−$24.50')], 60)
    y = sect(s, y + 26, 'Friday 8 January')
    rows(s, y, [(('tile', 'disk'), 'Pay', 'Everyday', '+$2,140.00', OK), (('tile', 'bolt' if 'bolt' in ICON else 'update'), 'Electricity', 'Everyday', '−$212.60'),
                (('tile', 'cart'), 'Chemist', 'Credit card', '−$18.95')], 60)
    s.tabs(BUDGET_TABS, 1)
    return s.svg('Every transaction in Plenty Budget, newest first, with made-up amounts.')


def budget_4():
    s = S('budget', '9:00', theme='light')
    budget_home(s, over=True)
    return s.svg("Plenty Budget's Home in the light theme when the month is overspent: $146 over the $4,200 planned, with made-up amounts.")


# ------------------------------------------------------------------ Calculator
def calc_top(s, mode):
    s.top(96, title=mode, actions=('hourly', 'more'))


def calculator_1():
    s = S('calculator', '3:40')
    calc_top(s, 'Basic')
    s.text(340, 196, '86.40 + 24.50 × 2', 24, 400, s.Q, 'end')
    s.text(340, 262, '135.40', 56, 600, s.T, 'end')
    keys = [['C', '( )', '%', '÷'], ['7', '8', '9', '×'], ['4', '5', '6', '−'], ['1', '2', '3', '+'], ['±', '0', '.', '=']]
    keypad(s, 330, keys, 70, 10, style=lambda k: (s.acc, s.on_acc) if k == '=' else ((s.tint(30), s.tacc) if k in '÷×−+%( )C' else (s.S3, s.T)))
    return s.svg('The basic calculator in Plenty Calculator, showing the answer (135.40) as you type the sum.')


def calculator_2():
    s = S('calculator', '3:42')
    calc_top(s, 'Scientific')
    s.text(340, 180, 'sin(30) + √16', 22, 400, s.Q, 'end')
    s.text(340, 236, '4.5', 48, 600, s.T, 'end')
    keys = [['sin', 'cos', 'tan', 'π', 'e'], ['ln', 'log', 'x²', '√', 'xʸ'], ['(', ')', '!', 'deg', 'C'], ['7', '8', '9', '÷', '×'], ['4', '5', '6', '−', '+'], ['1', '2', '3', '0', '=']]
    keypad(s, 280, keys, 60, 8, style=lambda k: (s.acc, s.on_acc) if k == '=' else ((s.S3, s.T) if k.isdigit() else (s.tint(24), s.tacc)))
    return s.svg('The scientific keys in Plenty Calculator: sin, cos, tan, logs, powers and roots.')


def calculator_3():
    s = S('calculator', '3:45')
    s.top(96, title='History', back=True, actions=('more',))
    y = sect(s, 136, 'Pinned')
    y = rows(s, y, [(('ic', 'star' if 'star' in ICON else 'check'), '4,200 ÷ 12', '= 350', None)], 62)
    y = sect(s, y + 26, 'Today')
    y = rows(s, y, [(None, '86.40 + 24.50 × 2', '= 135.40'), (None, '62 × 1.1', '= 68.2'), (None, '900 − 612', '= 288')], 62)
    y = sect(s, y + 26, 'Yesterday')
    rows(s, y, [(None, '45 × 4', '= 180'), (None, '2,140 × 0.1', '= 214')], 62)
    return s.svg('Past sums in Plenty Calculator, pinned first, then by day.')


def calculator_4():
    s = S('calculator', '3:48')
    s.top(96, title='Converter', actions=('hourly', 'more'))
    chips(s, 112, ['Length', 'Weight', 'Temperature'])
    s.card(16, 168, 328, 110)
    s.text(32, 200, 'Centimetres', 13.5, 600, s.Q)
    s.text(32, 252, '172', 42, 600, s.T)
    s.card(16, 290, 328, 110, s.tint(22))
    s.text(32, 322, 'Feet and inches', 13.5, 600, s.tacc)
    s.text(32, 374, "5 ft 7.7 in", 38, 600, s.T)
    keys = [['7', '8', '9'], ['4', '5', '6'], ['1', '2', '3'], ['.', '0', '⌫']]
    keypad(s, 420, keys, 62, 10)
    return s.svg('Converting centimetres to feet in Plenty Calculator: 172 centimetres is 5 feet 7.7 inches.')


# ------------------------------------------------------------------ Camera
def cam_frame(s, mode, i):
    photo(s, 0, 0, W, 600, 3, 0)
    s.status()
    s.rect(0, 600, W, 160, 0, '#000000')
    modes = ['Photo', 'Video', 'Scan', 'Pro']
    for k, m in enumerate(modes):
        x = 60 + k * 80
        s.text(x, 630, m, 14, 700 if k == i else 500, s.acc if k == i else '#FFFFFF', 'middle')
    s.add('<circle cx="180" cy="694" r="34" fill="#FFFFFF"/><circle cx="180" cy="694" r="28" fill="none" stroke="#000" stroke-width="3"/>')
    s.rect(46, 674, 40, 40, 12, '#333')
    photo(s, 46, 674, 40, 40, 1, 12)
    s.add('<circle cx="294" cy="694" r="22" fill="#333"/>')
    s.icon('restore', 282, 682, 24, '#FFFFFF')


def camera_1():
    s = S('camera', '11:10')
    cam_frame(s, 'Photo', 0)
    for i, l in enumerate(['1×', '2×', '5×']):
        s.add('<circle cx="%s" cy="560" r="18" fill="#00000080"/>' % (140 + i * 40))
        s.text(140 + i * 40, 565, l, 12, 700, s.acc if i == 0 else '#FFFFFF', 'middle')
    return s.svg('Plenty Camera in Photo mode: the picture fills the screen, with zoom, the shutter and the last photo.')


def camera_2():
    s = S('camera', '11:12')
    cam_frame(s, 'Scan', 2)
    s.add('<path d="M90 150h-30v30M270 150h30v30M90 390h-30v-30M270 390h30v-30" stroke="%s" stroke-width="5" fill="none" stroke-linecap="round"/>' % s.acc)
    qr(s, 110, 200, 140, 11)
    s.rect(16, 440, 328, 140, 24, SURF2)
    s.text(32, 474, 'A link', 13.5, 600, s.tacc)
    s.text(32, 500, 'plentysoftware.org', 17, 600, TEXT)
    for i, (lab, ic_) in enumerate([('Share', 'share'), ('Copy', 'apps'), ('Open', 'discover')]):
        x = 32 + i * 102
        s.rect(x, 520, 94, 44, 22, SURF3)
        s.text(x + 47, 548, lab, 14, 600, TEXT, 'middle')
    return s.svg('Scanning a QR code in Plenty Camera (a made-up pattern here), with Share, Copy and Open for the link it found.')


def camera_3():
    s = S('camera', '11:15')
    cam_frame(s, 'Pro', 3)
    s.rect(16, 440, 328, 140, 24, '#000000B3')
    for i, (lab, val, frac) in enumerate([('Shutter', '1/250', 0.6), ('ISO', '200', 0.3), ('Focus', 'Auto', 0.8)]):
        y = 470 + i * 38
        s.text(32, y + 5, lab, 13.5, 600, '#FFFFFF')
        s.rect(110, y, 170, 5, 2.5, '#FFFFFF40')
        s.rect(110, y, 170 * frac, 5, 2.5, s.acc)
        s.add('<circle cx="%s" cy="%s" r="8" fill="%s"/>' % (110 + 170 * frac, y + 2.5, s.acc))
        s.text(328, y + 5, val, 13.5, 700, '#FFFFFF', 'end')
    return s.svg('Pro mode in Plenty Camera with shutter speed, ISO and focus controls.')


# ------------------------------------------------------------------ Clock
CLOCK_TABS = [('Alarms', 'bell'), ('World', 'discover'), ('Timer', 'timer'), ('Stopwatch', 'hourly')]


def alarm_rows(s, y, pinned=False):
    def sw(x, y_, on):
        s.rect(x, y_, 52, 32, 16, s.acc if on else s.S3)
        s.add('<circle cx="%s" cy="%s" r="12" fill="%s"/>' % (x + (36 if on else 16), y_ + 16, s.on_acc if on else s.Q))
    groups = ([('Pinned', [('6:30', 'am', 'Work days', True), ('7:30', 'am', 'School run, weekdays', True)])] if pinned else [('Weekdays', [('6:30', 'am', 'Mon to Fri', True)])]) + [
        ('Weekend', [('8:00', 'am', 'Sat and Sun', True), ('9:30', 'pm', 'Bins out, Sun', True)])]
    for g, items in groups:
        y = sect(s, y + 22, g)
        s.card(16, y, 328, len(items) * 76 + 8)
        for i, (tm, ap, lab, on) in enumerate(items):
            top = y + 4 + i * 76
            if i:
                s.line(32, top, 328)
            s.text(32, top + 46, tm, 34, 400 if on else 300, s.T if on else s.Q)
            s.text(32 + len(tm) * 19 + 8, top + 46, ap, 15, 500, s.Q)
            s.text(32, top + 66, lab, 13, 400, s.Q)
            sw(276, top + 26, on)
        y += len(items) * 76 + 8
    return y


def clock_1():
    s = S('clock', '9:10')
    s.top(156, large='Alarms', sub='Next: tomorrow at 8:00 am', actions=('plus', 'more'))
    alarm_rows(s, 170)
    s.tabs(CLOCK_TABS, 0)
    return s.svg('Alarms in Plenty Clock in groups (weekdays and weekend), with the next alarm, tomorrow at 8:00 am, at the top.')


def clock_2():
    s = S('clock', '9:12')
    s.top(96, title='New alarm', back=True, actions=())
    for i, (h, on) in enumerate([('5', False), ('6', False), ('7', True), ('8', False), ('9', False)]):
        s.text(120, 190 + i * 56, h, 40 if on else 28, 600 if on else 400, s.T if on else s.Q, 'middle')
    for i, (m, on) in enumerate([('20', False), ('25', False), ('30', True), ('35', False), ('40', False)]):
        s.text(210, 190 + i * 56, m, 40 if on else 28, 600 if on else 400, s.T if on else s.Q, 'middle')
    s.text(280, 302, 'am', 22, 600, s.tacc, 'middle')
    s.rect(60, 262, 240, 60, 20, 'none', ' stroke="%s" stroke-width="2"' % s.acc)
    for i, d in enumerate('MTWTFSS'):
        on = i < 5
        s.add('<circle cx="%s" cy="490" r="19" fill="%s"/>' % (40 + i * 47, s.acc if on else s.S3))
        s.text(40 + i * 47, 496, d, 14, 700, s.on_acc if on else s.T, 'middle')
    rows(s, 530, [(('ic', 'bell'), 'Sound', None, 'Morning birds'), (('ic', 'list'), 'Label', None, 'School run')], 56)
    btn(s, 16, 676, 328, 'Save')
    return s.svg('Setting a new alarm in Plenty Clock: 7:30 am on weekdays, labelled School run.')


def clock_3():
    s = S('clock', '7:30')
    s.rect(0, 0, W, H, 0, s.bar)
    s.status()
    s.text(180, 150, 'Monday 11 January', 16, 500, '#FFFFFF', 'middle', '0.85')
    s.text(180, 250, '7:30', 96, 300, '#FFFFFF', 'middle')
    s.text(180, 296, 'School run', 20, 600, '#FFFFFF', 'middle')
    btn(s, 60, 420, 240, 'Snooze 10 min', False, 60)
    s.rect(40, 600, 280, 72, 36, '#FFFFFF26')
    s.add('<circle cx="76" cy="636" r="30" fill="%s"/>' % s.acc)
    s.icon('chev', 64, 624, 24, s.on_acc, 2.6)
    s.text(196, 643, 'Slide to stop', 17, 600, '#FFFFFF', 'middle')
    return s.svg('An alarm ringing in Plenty Clock at 7:30 on Monday, labelled School run, with Snooze and Slide to stop.')


def clock_4():
    s = S('clock', '9:14')
    s.top(156, large='Alarms', sub='Next: tomorrow at 8:00 am', actions=('plus', 'more'))
    alarm_rows(s, 170, pinned=True)
    s.tabs(CLOCK_TABS, 0)
    return s.svg('Alarms in Plenty Clock with two pinned alarms (work days and the school run) at the top, then the weekend ones.')


# ------------------------------------------------------------------ Code Scanner (Scan)
SCAN_TABS = [('Scan', 'radar'), ('History', 'hourly'), ('Make', 'plus')]


def code_scanner_1():
    s = S('code-scanner', '4:05')
    photo(s, 0, 0, W, H - 86, 5, 0)
    s.rect(0, 0, W, H - 86, 0, '#00000066')
    s.status()
    s.add('<path d="M70 250h-30v30M290 250h30v30M70 420h-30v-30M290 420h30v-30" stroke="%s" stroke-width="5" fill="none" stroke-linecap="round"/>' % s.acc)
    barcode(s, 80, 300, 200, 80, 5)
    s.add('<path d="M40 340H320" stroke="%s" stroke-width="2"/>' % DANGER)
    s.text(180, 480, 'Point at a barcode or QR code', 15, 600, '#FFFFFF', 'middle')
    s.tabs(SCAN_TABS, 0)
    return s.svg('Scanning a barcode in Plenty Scan, with the scan frame round it (a made-up barcode).')


def code_scanner_2():
    s = S('code-scanner', '4:06')
    s.top(96, title='A link', back=True, actions=('more',))
    s.card(16, 112, 328, 150, mixc(OK, 0.12, s.S1))
    s.icon('shield', 32, 130, 28, OK)
    s.text(72, 150, 'Checked before you open it', 16, 700, s.T)
    para(s, 32, 192, ['Secure address (https), and it goes', 'where it says. Nothing was sent to check.'], 13.5, s.Q, 20)
    s.card(16, 276, 328, 80)
    s.text(32, 306, 'Goes to', 13, 500, s.Q)
    s.text(32, 334, 'plentysoftware.org/apps', 17, 600, s.T)
    tiles(s, 372, [('Open', 'discover'), ('Copy', 'apps'), ('Share', 'share')])
    return s.svg('A scanned link in Plenty Scan, checked before you open it: a secure address that goes where it says.')


def code_scanner_3():
    s = S('code-scanner', '4:10')
    s.top(156, large='Make', sub='QR codes, barcodes and more', actions=('more',))
    qr(s, 105, 200, 150, 21)
    s.text(180, 390, 'Wi-Fi: Carter home', 15, 600, s.T, 'middle')
    rows(s, 416, [(('tile', 'discover'), 'A link'), (('tile', 'radar'), 'Wi-Fi'), (('tile', 'person'), 'A contact'), (('tile', 'list'), 'Text or a barcode')], 56)
    s.tabs(SCAN_TABS, 2)
    return s.svg('Making codes in Plenty Scan: a QR code for the made-up Carter home Wi-Fi, with links, contacts, text and barcodes to make.')


def code_scanner_4():
    s = S('code-scanner', '4:12', theme='light')
    s.top(176, large='History', actions=('more',))
    s.search(122, 'Search codes')
    y = sect(s, 208, 'Today')
    y = rows(s, y, [(('tile', 'discover'), 'plentysoftware.org/apps', 'Scanned · QR code · 4:06 pm'), (('tile', 'cart'), 'Rolled oats, 750 g', 'Scanned · barcode · 11:20 am')], 64)
    y = sect(s, y + 26, 'Made')
    rows(s, y, [(('tile', 'radar'), 'Wi-Fi: Carter home', 'Made · QR code'), (('tile', 'person'), "Alex Carter's card", 'Made · QR code')], 64)
    s.tabs(SCAN_TABS, 1)
    return s.svg('Scanned and made codes in Plenty Scan in the light theme.')


# ------------------------------------------------------------------ Files
FILES_TABS = [('Clean', 'restore'), ('Browse', 'books'), ('Scan', 'radar'), ('Share', 'share')]


def files_1():
    s = S('files', '2:00')
    s.top(176, large='Browse', actions=('more',))
    s.search(122, 'Search files')
    y = sect(s, 208, 'Categories')
    for i, (lab, ic_, n) in enumerate([('Photos', 'sun', '1,204'), ('Documents', 'books', '86'), ('Downloads', 'update', '31'), ('Audio', 'mic', '42')]):
        x = 16 + (i % 2) * 168; yy = y + (i // 2) * 84
        s.card(x, yy, 160, 76)
        s.icon(ic_, x + 16, yy + 16, 24, s.tacc)
        s.text(x + 16, yy + 60, lab, 15, 600, s.T)
        s.text(x + 146, yy + 30, n, 12.5, 400, s.Q, 'end')
    y = sect(s, y + 190, 'Collections')
    y = rows(s, y, [(('tile', 'star' if 'star' in ICON else 'check'), 'Tax 2026', '14 files'), (('tile', 'plane'), 'Hobart trip', '6 files')], 58)
    s.card(16, y + 14, 328, 68)
    s.text(32, y + 42, 'Storage', 14, 600, s.T)
    s.text(328, y + 42, '41 GB free of 128 GB', 13, 400, s.Q, 'end')
    s.rect(32, y + 56, 296, 8, 4, s.S3)
    s.rect(32, y + 56, 200, 8, 4, s.acc)
    s.tabs(FILES_TABS, 1)
    return s.svg('Plenty Files: categories (photos, documents, downloads, audio), collections and storage, with made-up files.')


def files_2():
    s = S('files', '2:05')
    s.top(96, title='Lease renewal.pdf', back=True, actions=('share', 'more'))
    s.rect(32, 116, 296, 440, 6, '#FFFFFF')
    for i in range(12):
        s.rect(56, 150 + i * 22, 248 - (i % 3) * 40, 8, 4, '#C9CED6')
    s.text(56, 460, 'Signed', 11, 600, '#5B6678')
    s.add('<path d="M60 500c20-30 30 10 45-10s20-25 30 0 25-20 40-5 20 10 35-10" stroke="#1F3A8A" stroke-width="2.5" fill="none" stroke-linecap="round"/>')
    s.add('<path d="M56 512H250" stroke="#8A93A3" stroke-width="1"/>')
    s.text(56, 530, 'Alex Carter · 9 Jan 2027', 11, 400, '#5B6678')
    chips(s, 580, ['Draw', 'Highlight', 'Type', 'Sign'], 3)
    btn(s, 16, 640, 328, 'Save a copy')
    return s.svg('A PDF in Plenty Files with a signature added (a made-up lease), with Draw, Highlight, Type and Sign.')


def files_3():
    s = S('files', '2:10')
    s.top(156, large='Share', sub='To devices nearby', actions=('more',))
    y = sect(s, 190, 'Sending')
    y = rows(s, y, [(('tile', 'books'), 'Hobart trip', '6 files · 24 MB')], 64)
    y = sect(s, y + 26, 'Nearby')
    rows(s, y, [(('av', 'Sarah'), "Sarah's phone", 'Ready', ('ic', 'share')), (('av', 'Ben'), "Ben's phone", 'Ready', ('ic', 'share')), (('tile', 'apps'), 'Family tablet', 'Asleep', None)], 64)
    s.card(16, 560, 328, 76)
    s.icon('shield', 32, 580, 24, s.tacc)
    para(s, 66, 592, ['Straight from phone to phone,', 'encrypted. Nothing goes online.'], 13.5, s.Q, 20)
    s.tabs(FILES_TABS, 3)
    return s.svg("Sending files to devices nearby in Plenty Files: the Hobart trip folder to Sarah's or Ben's phone, straight from phone to phone.")


def files_4():
    s = S('files', '2:15', theme='light')
    s.top(96, title='Hobart trip', back=True, actions=('search', 'more'))
    labels = ['Boarding pass.pdf', 'Hotel.pdf', 'Map.png', 'Packing list.txt', 'Harbour.jpg', 'Markets.jpg']
    for i, l in enumerate(labels):
        x = 16 + (i % 2) * 168; y = 112 + (i // 2) * 190
        s.card(x, y, 160, 180)
        if l.endswith('.jpg') or l.endswith('.png'):
            photo(s, x + 10, y + 10, 140, 120, i, 14)
        else:
            s.rect(x + 10, y + 10, 140, 120, 14, s.S3)
            s.icon('books', x + 64, y + 56, 30, s.tacc)
        s.text(x + 14, y + 158, l, 13.5, 600, s.T)
    s.tabs(FILES_TABS, 1)
    return s.svg('A folder as a grid in Plenty Files in the light theme: the made-up Hobart trip folder.')


# ------------------------------------------------------------------ Find
FIND_TABS = [('Map', 'map'), ('People', 'people'), ('Places', 'home')]


def find_1():
    s = S('find', '1:05')
    mapbg(s, 0, H - 86)
    s.status('#13233F' if s.light else '#FFFFFF')
    s.rect(16, 44, 328, 52, 26, s.S1)
    s.icon('search', 34, 58, 24, s.Q)
    s.text(70, 76, 'Search people and places', 16, 400, s.Q)
    pin(s, 110, 250, None, 'Sarah · café', 'Sarah')
    pin(s, 250, 340, None, 'Ben · airport', 'Ben')
    pin(s, 160, 470, None, 'Home', 'Ava')
    s.rect(16, 560, 328, 96, 24, s.S1)
    s.icon('shield', 32, 580, 24, s.tacc)
    para(s, 66, 594, ['Each person chooses who sees', 'where they are, and for how long.'], 13.5, s.Q, 20)
    s.tabs(FIND_TABS, 0)
    return s.svg('The family on a map in Plenty Find (Sarah at the café, Ben at the airport, Ava at home), each person choosing who sees what. The map is made up.')


def find_2():
    s = S('find', '1:06')
    mapbg(s, 0, 300)
    s.status()
    s.icon('back', 16, 50, 24, '#FFFFFF')
    pin(s, 180, 180, None, None, 'Ben')
    s.rect(0, 280, W, H - 280, 0, s.P)
    s.text(20, 330, 'Ben Carter', 24, 700, s.T)
    s.text(20, 356, 'Brisbane Airport · 2 min ago', 14, 400, s.Q)
    tiles(s, 380, [('Directions', 'map'), ('Call', 'call'), ('Text', 'message'), ('Ring', 'bell')])
    rows(s, 480, [(('ic', 'shield'), 'Sharing with you', 'Until he lands'), (('ic', 'hourly'), 'Battery', '64%')], 62)
    return s.svg("One person's page in Plenty Find, Ben at the airport, with Directions, Call, Text and Ring.")


def find_3():
    s = S('find', '1:08')
    mapbg(s, 0, 300)
    s.status()
    pin(s, 90, 150, None, None, 'Sarah'); pin(s, 250, 200, None, None, 'Ben'); pin(s, 160, 250, None, None, 'Ava')
    s.rect(0, 290, W, H - 290, 0, s.P)
    y = sect(s, 322, 'Everyone')
    rows(s, y, [(('av', 'Sarah'), 'Sarah', 'Riverside café · now'), (('av', 'Ben'), 'Ben', 'Brisbane Airport · 2 min ago'), (('av', 'Ava'), 'Ava', 'Home · now'),
                (('av', 'Noah'), 'Noah', 'Not sharing right now')], 62)
    s.tabs(FIND_TABS, 1)
    return s.svg('Everyone in the made-up household in Plenty Find, with the map above: Sarah, Ben and Ava sharing, and Noah not sharing right now.')


# ------------------------------------------------------------------ Gallery
GAL_TABS = [('Photos', 'sun'), ('Albums', 'books'), ('Favourites', 'star' if 'star' in ICON else 'check')]


def gallery_1():
    s = S('gallery', '5:00')
    s.top(156, large='Photos', actions=('search', 'more'))
    s.rect(16, 172, 328, 120, 24, s.S1)
    photo(s, 16, 172, 328, 120, 1, 24)
    s.rect(16, 240, 328, 52, 0, '#00000066')
    s.text(32, 272, 'A year ago: the beach', 16, 700, '#FFFFFF')
    y = sect(s, 320, 'Today')
    y = grid(s, 16, y, 4, 4, 78, 5, 2)
    y = sect(s, y + 22, 'Friday 8 January')
    grid(s, 16, y, 4, 8, 78, 5, 0)
    s.tabs(GAL_TABS, 0)
    return s.svg('Photos by day in Plenty Gallery, with a memory from a year ago at the top. The photos are drawn.')


def gallery_2():
    s = S('gallery', '5:02')
    s.rect(0, 0, W, H, 0, '#000000')
    photo(s, 0, 150, W, 420, 0, 0)
    s.status()
    s.icon('back', 16, 50, 24, '#FFFFFF')
    s.text(56, 68, 'Today, 11:20 am', 15, 600, '#FFFFFF')
    for i, ic_ in enumerate(['share', 'star' if 'star' in ICON else 'check', 'gear', 'more']):
        s.icon(ic_, 50 + i * 80, 680, 26, '#FFFFFF')
    return s.svg('One photo open in Plenty Gallery, taken today at 11:20 am, with Share, Favourite, Edit and more below. The photo is drawn.')


def gallery_3():
    s = S('gallery', '5:05')
    s.rect(0, 0, W, H, 0, '#000000')
    s.status()
    s.icon('back', 16, 50, 24, '#FFFFFF')
    s.text(180, 68, 'Edit', 17, 700, '#FFFFFF', 'middle')
    s.text(340, 68, 'Save', 15, 700, s.acc, 'end')
    photo(s, 20, 100, 320, 360, 1, 16)
    chips(s, 484, ['Light', 'Colour', 'Crop', 'Filters'], 0)
    for i, (lab, frac) in enumerate([('Brightness', 0.6), ('Contrast', 0.45), ('Warmth', 0.7)]):
        y = 560 + i * 52
        s.text(20, y, lab, 14, 600, '#FFFFFF')
        s.rect(130, y - 5, 190, 5, 2.5, '#FFFFFF40')
        s.rect(130, y - 5, 190 * frac, 5, 2.5, s.acc)
        s.add('<circle cx="%s" cy="%s" r="9" fill="%s"/>' % (130 + 190 * frac, y - 2.5, s.acc))
    return s.svg("Editing a photo's light and colour in Plenty Gallery: brightness, contrast and warmth.")


def gallery_4():
    s = S('gallery', '5:08')
    s.top(156, large='Albums', actions=('plus', 'more'))
    albums = [('Camera', '1,204'), ('Hobart trip', '48'), ('Shared with me', '312'), ('Screenshots', '90')]
    for i, (a, n) in enumerate(albums):
        x = 16 + (i % 2) * 168; y = 172 + (i // 2) * 230
        photo(s, x, y, 160, 160, i + 2, 20)
        s.text(x + 4, y + 188, a, 15.5, 600, s.T)
        s.text(x + 4, y + 208, n + ' photos', 13, 400, s.Q)
    s.tabs(GAL_TABS, 1)
    return s.svg('Albums in Plenty Gallery, including Shared with me. The photos are drawn.')


# ------------------------------------------------------------------ Health
HEALTH_TABS = [('Today', 'sun'), ('Food', 'recipes'), ('Move', 'discover'), ('Sleep', 'moon'), ('Trends', 'hourly')]


def health_1():
    s = S('health', '4:30')
    s.top(156, large='Today', sub='Saturday 9 January', actions=('gear',))
    ring(s, 96, 256, 56, 0.72, s.acc, 14)
    s.text(96, 256, '7,240', 20, 700, s.T, 'middle')
    s.text(96, 276, 'steps', 12.5, 400, s.Q, 'middle')
    s.text(180, 226, 'Goal 10,000', 13, 500, s.Q)
    s.text(180, 256, 'Moving: 48 min', 15, 600, s.T)
    s.text(180, 282, 'Water: 1.4 of 2 L', 15, 600, s.T)
    rows(s, 340, [(('tile', 'recipes'), 'Food', '5,320 of 8,700 kJ'), (('tile', 'moon'), 'Sleep', '7 h 20 min last night'), (('tile', 'hourly'), 'Weight', '72.4 kg · this morning')], 64)
    s.tabs(HEALTH_TABS, 0)
    return s.svg('Today in Plenty Health: 7,240 steps, 48 minutes moving, water, food, last night\'s sleep and this morning\'s weight, all made up.')


def health_2():
    s = S('health', '4:32')
    s.top(156, large='Food', sub='Saturday 9 January', actions=('plus',))
    s.card(16, 172, 328, 96, s.tint(22))
    s.text(32, 206, 'Kilojoules left', 13.5, 600, s.tacc)
    s.text(32, 248, '3,380 kJ', 32, 700, s.T)
    s.text(328, 248, 'of 8,700', 13.5, 400, s.Q, 'end')
    y = sect(s, 296, 'Breakfast')
    y = rows(s, y, [(None, 'Porridge with banana', '1 bowl', '1,420 kJ')], 52)
    y = sect(s, y + 24, 'Lunch')
    y = rows(s, y, [(None, 'Chicken salad wrap', '1 wrap', '2,100 kJ'), (None, 'Apple', '1 medium', '340 kJ')], 52)
    y = sect(s, y + 24, 'Snacks')
    rows(s, y, [(None, 'Flat white', '1 cup', '560 kJ'), (None, 'Banana bread', '1 slice', '900 kJ')], 52)
    s.tabs(HEALTH_TABS, 1)
    return s.svg('Food for the day in Plenty Health, with 3,380 kilojoules left, all made up.')


def health_3():
    s = S('health', '4:35')
    s.top(156, large='Trends', sub='This week', actions=('more',))
    s.card(16, 172, 328, 170)
    s.text(32, 204, 'Steps', 14, 600, s.T)
    bars(s, 30, 220, 300, 80, [8200, 9100, 6400, 10300, 7800, 11200, 7240], ['S', 'M', 'T', 'W', 'T', 'F', 'S'], hi=6)
    s.card(16, 354, 328, 150)
    s.text(32, 386, 'Weight', 14, 600, s.T)
    s.text(328, 386, '72.4 kg', 14, 600, s.tacc, 'end')
    line_chart(s, 32, 410, 296, 70, [73.1, 73.0, 72.8, 72.9, 72.6, 72.5, 72.4])
    s.card(16, 516, 328, 124)
    s.text(32, 548, 'Water', 14, 600, s.T)
    bars(s, 30, 560, 300, 40, [1.8, 2.1, 1.6, 2.0, 1.9, 2.2, 1.4], ['S', 'M', 'T', 'W', 'T', 'F', 'S'], hi=6)
    s.tabs(HEALTH_TABS, 4)
    return s.svg('Steps, weight and water over a week in Plenty Health, all made up.')


# ------------------------------------------------------------------ Mail
def mail_inbox(s):
    s.top(176, large='Inbox', actions=('more',))
    s.search(122, 'Search mail')
    y = sect(s, 208, 'Today')
    y = rows(s, y, [(('av', 'Swim School', '#7FD6C2'), ('Riverside Swim School', s.T), ('Term 1 lessons start on Monday', s.T), '8:20 am', s.tacc),
                    (('av', 'Travel', '#8FB8FF'), 'Trip booking', 'Your Hobart trip: flight PS 212', '7:02 am')], 68)
    y = sect(s, y + 26, 'Yesterday')
    rows(s, y, [(('av', 'June'), 'Grandma June', 'Photos from Christmas', 'Fri'), (('av', 'Energy', '#F5C842'), 'Power bill', 'Your bill for December', 'Fri')], 68)


def mail_1():
    s = S('mail', '9:00')
    mail_inbox(s)
    s.fab('plus', H - 96, 'Write')
    return s.svg('All accounts in one inbox in Plenty Mail, with made-up senders.')


def mail_2():
    s = S('mail', '9:02')
    s.top(96, title='', back=True, actions=('bell', 'more'))
    s.text(20, 140, 'Term 1 lessons start', 22, 700, s.T)
    s.text(20, 168, 'on Monday', 22, 700, s.T)
    s.avatar(40, 212, 20, 'Swim', '#7FD6C2')
    s.text(72, 208, 'Riverside Swim School', 15, 600, s.T)
    s.text(72, 228, 'to Alex · 8:20 am', 13, 400, s.Q)
    para(s, 20, 280, ['Hi Alex,', '', 'Ava\'s lessons start on Monday 11', 'January at 4:00 pm at the Riverside', 'pool, 14 River Street.', '', 'Please bring goggles and a towel.'], 15, s.T, 23)
    s.text(20, 470, 'Found in this email', 13.5, 700, s.Q)
    rows(s, 482, [(('tile', 'today'), 'Add to Calendar', 'Monday 11 January, 4:00 pm'), (('tile', 'map'), 'Open in Maps', '14 River Street'), (('tile', 'check'), 'Add to To Do', 'Bring goggles and a towel')], 62)
    return s.svg('An email in Plenty Mail with Add to Calendar, Open in Maps and Add to To Do for what it found: a made-up swim school email.')


def mail_3():
    s = S('mail', '9:00', theme='light')
    mail_inbox(s)
    return s.svg("One account's inbox in Plenty Mail in the light theme, with made-up senders.")


def mail_4():
    s = S('mail', '9:05')
    s.top(156, large='Newsletters', sub='Kept together, out of the inbox', actions=('more',))
    rows(s, 172, [(('sq', '#4F8A8B'), 'Weekend recipes', 'Five dinners under 30 minutes', 'Sat'), (('sq', '#C58B3C'), 'Garden notes', 'What to plant in January', 'Fri'),
                  (('sq', '#5C6BC0'), 'Local council', 'Bin days over the holidays', 'Thu'), (('sq', '#8C5A3C'), 'Book club', 'February\'s pick', 'Wed'),
                  (('sq', '#2F6656'), 'Bike shop', 'Summer service special', 'Mon')], 68)
    return s.svg('Newsletters kept together in Plenty Mail, out of the inbox, with made-up senders.')


# ------------------------------------------------------------------ Maps
def maps_explore(s):
    mapbg(s, 0, H)
    s.status('#13233F' if s.light else '#FFFFFF')
    s.rect(16, 44, 328, 52, 26, s.S1)
    s.icon('search', 34, 58, 24, s.Q)
    s.text(70, 76, 'Search places', 16, 400, s.Q)
    chips(s, 108, ['Food', 'Fuel', 'Parks', 'Chemists'])
    pin(s, 150, 300, s.acc)
    pin(s, 260, 420, s.acc)
    s.add('<circle cx="180" cy="520" r="12" fill="#4DA3FF" stroke="#FFFFFF" stroke-width="4"/>')
    s.rect(290, 640, 54, 54, 27, s.S1)
    s.icon('discover', 305, 655, 24, s.tacc)


def maps_1():
    s = S('maps', '11:30')
    maps_explore(s)
    return s.svg('The map in Plenty Maps with search and quick filters (food, fuel, parks, chemists). The map is made up.')


def maps_2():
    s = S('maps', '11:32', theme='light')
    mapbg(s, 0, 260)
    s.status('#13233F')
    s.icon('back', 16, 50, 24, '#13233F')
    pin(s, 180, 150, s.acc)
    s.rect(0, 250, W, H - 250, 0, s.P)
    s.text(20, 300, 'Riverside Park', 24, 700, s.T)
    s.text(20, 326, 'Park · 1.2 km · open all day', 14, 400, s.Q)
    tiles(s, 350, [('Directions', 'map'), ('Save', 'star' if 'star' in ICON else 'check'), ('Share', 'share')])
    rows(s, 446, [(('ic', 'map'), 'River Street', 'Address'), (('ic', 'hourly'), 'Open all day', 'Hours'), (('ic', 'people'), 'Toilets, playground, barbecues', 'Has')], 62)
    return s.svg("A place's page in Plenty Maps in the light theme: a made-up Riverside Park with Directions, Save and Share.")


def maps_3():
    s = S('maps', '11:40')
    mapbg(s, 0, H)
    s.add('<path d="M180 700 L180 480 L260 380 L260 200" stroke="%s" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round"/>' % '#4DA3FF')
    s.add('<circle cx="180" cy="620" r="12" fill="#4DA3FF" stroke="#FFFFFF" stroke-width="4"/>')
    s.rect(0, 0, W, 150, 0, s.bar)
    s.status()
    s.icon('turnr', 20, 62, 48, '#FFFFFF', 2.6)
    s.text(88, 86, 'In 300 m', 24, 700, '#FFFFFF')
    s.text(88, 116, 'Turn right onto River Street', 15, 500, '#FFFFFF', op='0.9')
    s.rect(16, 650, 328, 80, 24, s.S1)
    s.text(32, 684, '6 min', 20, 700, s.tacc)
    s.text(32, 708, '2.1 km · arrive 11:46 am', 13.5, 400, s.Q)
    btn(s, 236, 666, 92, 'End', False, 48)
    return s.svg('Turn-by-turn directions in Plenty Maps: in 300 metres turn right onto River Street, 6 minutes to go. The map is made up.')


def maps_4():
    s = S('maps', '11:30', theme='light')
    maps_explore(s)
    return s.svg('The map in Plenty Maps in the light theme, with search and quick filters. The map is made up.')


# ------------------------------------------------------------------ Music
MUSIC_TABS = [('Home', 'home'), ('Search', 'search'), ('Library', 'library'), ('Discover', 'discover')]


def art(s, x, y, size, n, r=16):
    pals = [('#1E2A6E', '#E0A43A'), ('#7A2E4E', '#F4B183'), ('#1F5E4A', '#C9E4A6'), ('#3B2F7A', '#9AD0F5'), ('#5C3A21', '#F5D08A'), ('#0F3B57', '#F28C6A')]
    a, b = pals[n % len(pals)]
    gid = 'g%d_%d' % (x, y)
    s.add('<defs><linearGradient id="%s" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs>' % (gid, a, b))
    s.rect(x, y, size, size, r, 'url(#%s)' % gid)
    s.add('<circle cx="%s" cy="%s" r="%s" fill="#FFFFFF" opacity="0.25"/>' % (x + size * 0.68, y + size * 0.34, size * 0.16))


def music_1():
    s = S('music', '4:00')
    s.top(156, large='Home', actions=('gear',))
    y = sect(s, 190, 'Pinned playlists')
    for i, (n, c) in enumerate([('Sunday cook-up', 0), ('Car trips', 1), ('Quiet hours', 2)]):
        art(s, 16 + i * 112, y, 104, c)
        s.text(16 + i * 112, y + 124, n, 13, 600, s.T)
    y = sect(s, y + 160, 'Carry on')
    y = rows(s, y, [(('sq', '#3B2F7A'), 'Low Lamps', 'Juniper Coast · album · track 4')], 64)
    y = sect(s, y + 26, 'Jump back in')
    for i, (n, c) in enumerate([('Harbour Days', 3), ('Paper Moons', 4), ('Bright Lines', 5)]):
        art(s, 16 + i * 112, y, 104, c)
        s.text(16 + i * 112, y + 124, n, 13, 600, s.T)
    s.tabs(MUSIC_TABS, 0)
    return s.svg("Plenty Music's Home: pinned playlists, carry on with Low Lamps, and albums to jump back in to. The music is made up.")


def music_2():
    s = S('music', '10:00')
    s.top(96, title='Now playing', back=True, actions=('more',))
    art(s, 90, 112, 180, 0, 24)
    s.text(40, 330, 'Night Ferry', 22, 700, s.T)
    s.text(40, 354, 'Juniper Coast · Low Lamps', 14, 400, s.Q)
    s.rect(40, 374, 280, 5, 2.5, s.S3); s.rect(40, 374, 118, 5, 2.5, s.acc)
    s.icon('prev', 86, 396, 26, s.T, 1.9, s.T)
    s.add('<circle cx="180" cy="409" r="28" fill="%s"/>' % s.acc)
    s.icon('pause', 168, 397, 24, s.on_acc, 3)
    s.icon('next', 250, 396, 26, s.T, 1.9, s.T)
    s.card(16, 456, 328, 120)
    s.text(32, 486, 'Lyrics', 13.5, 700, s.tacc)
    para(s, 32, 516, ['The last boat leaves at ten,', 'lights along the water again'], 16, s.T, 24)
    y = sect(s, 604, 'Up next')
    rows(s, y, [(('sq', '#7A2E4E'), 'Slow Tide Home', 'Juniper Coast · 3:48')], 60)
    return s.svg('A song playing in Plenty Music, Night Ferry by Juniper Coast, with its lyrics and what\'s up next. The music is made up.')


def music_3():
    s = S('music', '4:05')
    s.top(176, large='Albums', actions=('more',))
    s.search(122, 'Search your library')
    albums = [('Bright Lines', 'The Kites Club'), ('Harbour Days', 'Coastal Radio'), ('Low Lamps', 'Juniper Coast'), ('Paper Moons', 'Ada Vale')]
    for i, (a, b) in enumerate(albums):
        x = 16 + (i % 2) * 168; y = 196 + (i // 2) * 224
        art(s, x, y, 160, i + 5)
        s.text(x + 2, y + 184, a, 15, 600, s.T)
        s.text(x + 2, y + 204, b, 13, 400, s.Q)
    s.tabs(MUSIC_TABS, 2)
    return s.svg("The library's albums in Plenty Music, A to Z. The music is made up.")


# ------------------------------------------------------------------ News
NEWS_TABS = [('Today', 'sun'), ('Feeds', 'list'), ('Saved', 'books'), ('History', 'hourly')]


def news_1():
    s = S('news', '7:10')
    s.top(156, large='Today', sub='Saturday 9 January', actions=('search', 'gear'))
    s.rect(16, 172, 328, 150, 24, s.S1)
    photo(s, 16, 172, 328, 150, 5, 24)
    s.text(20, 352, 'Council opens three new river walks', 17, 700, s.T)
    s.text(20, 374, 'Local news · 20 min ago · 4 min read', 13, 400, s.Q)
    rows(s, 394, [(('sq', '#4F8A8B'), 'Storm season: how to prepare', 'Weather desk · 1 h ago'), (('sq', '#C58B3C'), 'Five easy summer salads', 'Food feed · 2 h ago'),
                  (('sq', '#5C6BC0'), 'School term dates for 2027', 'Education · 3 h ago')], 72)
    s.tabs(NEWS_TABS, 0)
    return s.svg("Today's stories in Plenty News from your feeds, with made-up headlines.")


def news_2():
    s = S('news', '7:12')
    s.top(96, title='', back=True, actions=('share', 'more'))
    s.text(20, 146, 'Council opens three', 26, 700, s.T)
    s.text(20, 178, 'new river walks', 26, 700, s.T)
    s.text(20, 206, 'Local news · 4 min read', 13.5, 400, s.Q)
    photo(s, 16, 226, 328, 160, 0, 20)
    para(s, 20, 420, ['Three new walking paths along the', 'river open this weekend, with shade,', 'water stations and places to sit.', '', 'The longest loop takes about an', 'hour at an easy pace.'], 17, s.T, 28)
    return s.svg('A made-up story in the clean reader view in Plenty News.')


def news_3():
    s = S('news', '7:10', theme='light')
    s.top(156, large='Today', sub='Saturday 9 January', actions=('search', 'gear'))
    items = [('Council opens three new river walks', 'Local news · 20 min'), ('Storm season: how to prepare', 'Weather desk · 1 h'), ('Five easy summer salads', 'Food feed · 2 h'),
             ('School term dates for 2027', 'Education · 3 h'), ('Cheaper ways to cool your home', 'Home feed · 4 h'), ('Weekend markets near you', 'Local news · 5 h'), ('A short guide to tide times', 'Outdoors · 6 h')]
    rows(s, 172, [(None, a, b) for a, b in items], 62)
    s.tabs(NEWS_TABS, 0)
    return s.svg('The compact list of stories in Plenty News in the light theme, with made-up headlines.')


# ------------------------------------------------------------------ Notes
NOTES_TABS = [('Notes', 'books'), ('Folders', 'list'), ('Tags', 'apps')]


def note_page(s):
    s.top(96, title='', back=True, actions=('share', 'more'))
    s.text(20, 146, 'Hobart trip', 26, 700, s.T)
    s.text(20, 172, 'Edited 8:05 am · Travel', 13, 400, s.Q)
    y = 206
    for done, t in [(True, 'Book the airport parking'), (True, 'Print the hotel booking'), (False, 'Pack the warm jacket'), (False, 'Charge the power bank')]:
        lead(s, ('check', done), 12, y)
        s.text(64, y + 6, t, 16, 400, s.Q if done else s.T)
        y += 40
    y += 10
    s.rect(16, y, 328, 140, 14, 'none', ' stroke="%s" stroke-width="1.5"' % s.Q)
    for i, (a, b) in enumerate([('Day', 'Plan'), ('Sat', 'Fly down, markets'), ('Sun', 'Mountain walk'), ('Mon', 'Fly home')]):
        yy = y + 30 + i * 32
        s.text(32, yy, a, 14.5, 700 if i == 0 else 400, s.T)
        s.text(110, yy, b, 14.5, 700 if i == 0 else 400, s.T)
        if i < 3:
            s.line(16, yy + 11, 344)
    y += 152
    rows(s, y, [(('tile', 'books'), 'Boarding pass.pdf', '84 KB'), (('tile', 'sun'), 'Hotel map.png', '1.2 MB')], 58)


def notes_1():
    s = S('notes', '8:10')
    s.top(176, large='Notes', actions=('more',))
    s.search(122, 'Search notes')
    y = sect(s, 208, 'Pinned')
    y = rows(s, y, [(('ic', 'star' if 'star' in ICON else 'check'), 'Hobart trip', 'Book the airport parking…'), (('ic', 'star' if 'star' in ICON else 'check'), 'Wi-Fi and codes', 'Locked')], 62)
    y = sect(s, y + 26, 'Recent')
    rows(s, y, [(None, 'Birthday ideas for Noah', 'Footy boots, a book…'), (None, 'Garden jobs', 'Prune the lemon tree'), (None, 'Recipe to try', 'Lamb shawarma from Sarah')], 62)
    s.fab()
    s.tabs(NOTES_TABS, 0)
    return s.svg('Pinned and recent notes in Plenty Notes, all made up.')


def notes_2():
    s = S('notes', '8:12')
    note_page(s)
    return s.svg('A note in Plenty Notes with a checklist, a table and files: a made-up Hobart trip plan.')


def notes_3():
    s = S('notes', '8:12', theme='light')
    note_page(s)
    return s.svg('The same Hobart trip note in Plenty Notes in the light theme, with its checklist, table and files.')


def notes_4():
    s = S('notes', '8:14', theme='light')
    s.top(156, large='Notes', actions=('search', 'more'))
    cards = [('Hobart trip', ['Book the airport', 'parking', 'Pack the jacket'], '#FFE8A6'), ('Birthday ideas', ['Footy boots', 'A book'], '#CDE8FF'),
             ('Garden jobs', ['Prune the lemon', 'tree'], '#D6F0D2'), ('Recipe to try', ['Lamb shawarma', 'from Sarah'], '#FFD9D2')]
    for i, (t, ls, c) in enumerate(cards):
        x = 16 + (i % 2) * 168; y = 172 + (i // 2) * 200
        s.rect(x, y, 160, 188, 20, c)
        s.text(x + 16, y + 34, t, 15.5, 700, '#13233F')
        para(s, x + 16, y + 64, ls, 13.5, '#3A4556', 20)
    s.tabs(NOTES_TABS, 0)
    return s.svg('Notes as cards in Plenty Notes in the light theme, all made up.')


# ------------------------------------------------------------------ Plants
PLANT_TABS = [('Today', 'sun'), ('Plants', 'list'), ('Scan', 'radar'), ('Tools', 'gear')]


def plants_1():
    s = S('plants', '7:45')
    s.top(156, large='Today', sub='Saturday 9 January', actions=('gear',))
    s.card(16, 172, 328, 86, mixc('#F5B82E', 0.16, s.S1))
    s.icon('sun', 32, 190, 28, '#F5B82E')
    s.text(72, 204, '33° and a storm later', 16, 600, s.T)
    s.text(72, 226, 'Water the balcony pots this morning.', 13, 400, s.Q)
    y = sect(s, 290, 'Water today')
    y = rows(s, y, [(('check', False), 'Basil', 'Balcony · every 2 days'), (('check', False), 'Tomatoes', 'Garden bed · daily in the heat'), (('check', True), 'Monstera', 'Lounge room · done 7:30 am')], 62)
    y = sect(s, y + 26, 'This week')
    rows(s, y, [(('ic', 'plants' if 'plants' in ICON else 'sun'), 'Feed the lemon tree', 'Wednesday')], 62)
    s.tabs(PLANT_TABS, 0)
    return s.svg("Today's care in Plenty Plants, with the weather: 33° and a storm later, so water the balcony pots this morning.")


def plants_2():
    s = S('plants', '7:47')
    s.top(176, large='Plants', actions=('more',))
    s.search(122, 'Search plants')
    for i, (n, where, k) in enumerate([('Basil', 'Balcony', 3), ('Tomatoes', 'Garden bed', 0), ('Monstera', 'Lounge room', 3), ('Lemon tree', 'Backyard', 0)]):
        x = 16 + (i % 2) * 168; y = 196 + (i // 2) * 228
        s.card(x, y, 160, 216)
        photo(s, x + 8, y + 8, 144, 140, k + i, 16)
        s.text(x + 14, y + 176, n, 15.5, 600, s.T)
        s.text(x + 14, y + 198, where, 13, 400, s.Q)
    s.tabs(PLANT_TABS, 1)
    return s.svg('Every plant in Plenty Plants as cards: basil, tomatoes, a monstera and a lemon tree, all made up.')


def plants_3():
    s = S('plants', '7:50')
    s.top(96, title='Tomatoes', back=True, actions=('more',))
    photo(s, 16, 112, 328, 160, 0, 24)
    tiles(s, 288, [('Water', 'sun'), ('Feed', 'plus'), ('Note', 'list')])
    y = sect(s, 396, 'Care')
    y = rows(s, y, [(('ic', 'sun'), 'Water', 'Daily in the heat', 'Today', s.tacc), (('ic', 'plus'), 'Feed', 'Every 2 weeks', 'Wed')], 60)
    y = sect(s, y + 26, 'Progress')
    s.card(16, y, 328, 100)
    line_chart(s, 32, y + 20, 296, 50, [10, 18, 26, 38, 52, 60, 71])
    s.text(32, y + 90, 'Planted in October · now 71 cm', 13, 400, s.Q)
    return s.svg("One plant's page in Plenty Plants, the tomatoes, with care (water and feed) and progress.")


# ------------------------------------------------------------------ Price Tracker
PT_TABS = [('Watching', 'radar'), ('Archive', 'books')]


def pt_list(s):
    s.top(156, large='Watching', sub='7 things', actions=('search', 'plus'))
    y = sect(s, 190, 'Price dropped', OK if not s.light else '#1E7A46')
    y = rows(s, y, [(('sq', '#5C6BC0'), 'Kids\' bike helmet', 'Lowest at 2 shops', '$49', OK if not s.light else '#1E7A46'), (('sq', '#8C5A3C'), 'Coffee machine', 'Down $60 this week', '$329', OK if not s.light else '#1E7A46')], 64)
    y = sect(s, y + 26, 'No change')
    rows(s, y, [(('sq', '#4F8A8B'), 'Tent, 4 person', 'Same for 3 weeks', '$219'), (('sq', '#A8763E'), 'Air fryer', 'Same for 2 weeks', '$139'), (('sq', '#2F6656'), 'Walking shoes', 'Same this week', '$160')], 64)
    s.tabs(PT_TABS, 0)


def price_tracker_1():
    s = S('price-tracker', '10:00')
    pt_list(s)
    return s.svg("Prices you're watching in Plenty Price Tracker, grouped by what changed, with made-up prices and no real shops.")


def price_tracker_2():
    s = S('price-tracker', '10:02')
    s.top(96, title="Kids' bike helmet", back=True, actions=('more',))
    s.card(16, 112, 328, 210)
    s.text(32, 146, 'Lowest now', 13.5, 600, s.tacc)
    s.text(32, 184, '$49', 34, 700, s.T)
    s.text(328, 184, 'was $69', 14, 400, s.Q, 'end')
    line_chart(s, 32, 210, 296, 90, [69, 69, 65, 65, 59, 55, 49])
    y = sect(s, 352, 'Across shops')
    rows(s, y, [(('tile', 'cart'), 'Shop A', 'Updated today', '$49', OK), (('tile', 'cart'), 'Shop B', 'Updated today', '$49', OK), (('tile', 'cart'), 'Shop C', 'Updated yesterday', '$64')], 60)
    return s.svg("One item's price history across shops in Plenty Price Tracker: a kids' bike helmet down from $69 to $49. The shops and prices are made up.")


def price_tracker_3():
    s = S('price-tracker', '10:00', theme='light')
    pt_list(s)
    return s.svg("The watch list in Plenty Price Tracker in the light theme, with made-up prices and no real shops.")


# ------------------------------------------------------------------ Recipes (the app page's four)
RECIPE_TABS = [('Recipes', 'recipes'), ('Find', 'find'), ('Plan', 'plan'), ('Books', 'books'), ('Shop', 'cart')]


def recipes_2():
    s = S('recipes', '4:50')
    s.top(96, title='', back=True, actions=('more',))
    s.add('<defs><linearGradient id="food2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#E8A05A"/><stop offset="1" stop-color="#8C3B1E"/></linearGradient></defs>')
    s.rect(16, 112, 328, 160, 24, 'url(#food2)')
    s.add('<circle cx="180" cy="192" r="52" fill="#F3D9A6" opacity="0.85"/><circle cx="164" cy="180" r="12" fill="#7A9A3A"/><circle cx="196" cy="204" r="11" fill="#C2401F"/>')
    s.text(20, 310, 'Lamb shawarma', 24, 700, s.T)
    s.text(20, 334, '45 min · Serves 4 · From Sarah', 13.5, 400, s.Q)
    tiles(s, 356, [('Cook', 'recipes'), ('Plan', 'plan'), ('List', 'cart'), ('Share', 'share')])
    y = sect(s, 460, 'You need')
    rows(s, y, [(None, 'Lamb shoulder', None, '800 g'), (None, 'Flatbreads', None, '6'), (None, 'Garlic', None, '4 cloves'), (None, 'Greek yoghurt', None, '1 cup')], 52)
    return s.svg('One recipe in Plenty Recipes, lamb shawarma, with Cook, Plan, List and Share.')


def recipes_4():
    s = S('recipes', '4:55')
    s.top(156, large='Plan', sub='This week', actions=('more',))
    days = [('Sat 9', 'Lamb shawarma'), ('Sun 10', 'Leftover wraps'), ('Mon 11', 'Pumpkin soup'), ('Tue 12', 'Fish tacos'), ('Wed 13', 'Pasta bake'), ('Thu 14', "Noah's pick: burgers"), ('Fri 15', 'Takeaway night')]
    rows(s, 172, [(None, b, a) for a, b in days], 62)
    s.tabs(RECIPE_TABS, 2)
    return s.svg("The week's meal plan in Plenty Recipes, Saturday 9 to Friday 15 January.")


# ------------------------------------------------------------------ Refuel
REFUEL_TABS = [('Map', 'map'), ('Nearby', 'list'), ('Saved', 'star' if 'star' in ICON else 'check'), ('Trends', 'hourly'), ('Fill-ups', 'disk')]


def refuel_map(s):
    mapbg(s, 0, H - 86)
    s.status('#13233F' if s.light else '#FFFFFF')
    chips(s, 48, ['U91', 'E10', 'Diesel', 'LPG'])
    for x, y, p, best in [(110, 240, '178.9', True), (250, 300, '184.5', False), (160, 430, '181.9', False), (280, 520, '189.9', False)]:
        w = 70
        s.rect(x - w / 2, y - 18, w, 34, 17, s.acc if best else s.S1)
        s.text(x, y + 5, p, 14, 700, s.on_acc if best else s.T, 'middle')
    s.tabs(REFUEL_TABS, 0)


def refuel_1():
    s = S('refuel', '2:30')
    refuel_map(s)
    return s.svg('Fuel prices on the map in Plenty Refuel, U91 in cents a litre, the cheapest highlighted. The map, stations and prices are made up.')


def refuel_2():
    s = S('refuel', '2:32')
    s.top(156, large='Station 14', sub='River Street · 1.4 km', actions=('more',))
    rows(s, 172, [(('tile', 'disk'), 'U91', 'Updated 20 min ago', '178.9', s.tacc), (('tile', 'disk'), 'E10', 'Updated 20 min ago', '176.9'),
                  (('tile', 'disk'), 'U98', 'Updated 20 min ago', '199.9'), (('tile', 'disk'), 'Diesel', 'Updated 1 h ago', '186.5')], 64)
    tiles(s, 456, [('Directions', 'map'), ('Save', 'star' if 'star' in ICON else 'check'), ('Share', 'share')])
    s.text(20, 576, "Prices come from the state's own price scheme.", 13, 400, s.Q)
    return s.svg("One station's prices in Plenty Refuel (U91, E10, U98 and diesel) in cents a litre, with Directions, Save and Share. The station and prices are made up.")


def refuel_3():
    s = S('refuel', '2:34')
    s.top(156, large='Nearby', sub='U91 · what a 50 L fill costs', actions=('more',))
    rows(s, 172, [(('tile', 'disk'), 'Station 14', '1.4 km · 178.9', '$89.45', s.tacc), (('tile', 'disk'), 'Station 7', '2.2 km · 181.9', '$90.95'),
                  (('tile', 'disk'), 'Station 22', '3.0 km · 184.5', '$92.25'), (('tile', 'disk'), 'Station 3', '4.1 km · 189.9', '$94.95')], 66)
    s.text(20, 470, 'Saving $5.50 on a fill at the cheapest.', 14, 600, s.tacc)
    s.tabs(REFUEL_TABS, 1)
    return s.svg('The cheapest fuel nearby in Plenty Refuel, with what a 50 litre fill costs. The stations and prices are made up.')


def refuel_4():
    s = S('refuel', '2:30', theme='light')
    refuel_map(s)
    return s.svg('The fuel price map in Plenty Refuel in the light theme. The map, stations and prices are made up.')


# ------------------------------------------------------------------ To Do (the app page's four)
TODO_TABS = [('Today', 'today'), ('Lists', 'list'), ('Shopping', 'cart')]


def todo_sticky():
    s = S('to-do', '8:20')
    s.top(156, large='Lists', sub='Sticky notes', actions=('search', 'more'))
    notes = [('Shopping', ['Lamb shoulder', 'Flatbreads', 'Garlic'], '#FFE8A6'), ('Hobart trip', ['Parking', 'Jacket'], '#CDE8FF'),
             ('House', ['Fix the tap', 'Bins Sunday'], '#D6F0D2'), ('Kids', ['Swimming fees', 'Goggles'], '#FFD9D2')]
    for i, (t, ls, c) in enumerate(notes):
        x = 16 + (i % 2) * 168; y = 172 + (i // 2) * 204
        s.add('<g transform="rotate(%s %s %s)">' % (-2 if i % 2 == 0 else 2, x + 80, y + 95))
        s.rect(x, y, 160, 190, 8, c)
        s.text(x + 16, y + 34, t, 16, 700, '#13233F')
        for k, l in enumerate(ls):
            s.rect(x + 16, y + 56 + k * 30, 14, 14, 4, 'none', ' stroke="#3A4556" stroke-width="1.6"')
            s.text(x + 40, y + 68 + k * 30, l, 13.5, 500, '#3A4556')
        s.add('</g>')
    s.tabs(TODO_TABS, 1)
    return s.svg('Lists as sticky notes in Plenty To Do: shopping, the Hobart trip, the house and the kids.')


def todo_planner():
    s = S('to-do', '8:22')
    s.top(156, large='Lists', sub='Planner', actions=('search', 'more'))
    items = [('Shopping', '6 to buy · shared', '#F5C842'), ('Hobart trip', '2 left · Ben and you', '#8FB8FF'), ('House', '2 left', '#5FD08F'), ('Kids', '2 left · shared', '#FFC8DD'), ('Work', '4 left', '#B9A4FF')]
    s.card(16, 172, 328, len(items) * 72 + 8)
    for i, (t, sub, c) in enumerate(items):
        y = 176 + i * 72
        if i:
            s.line(32, y, 328)
        s.rect(32, y + 16, 40, 40, 12, mixc(c, 0.25, s.S1))
        s.icon('list', 40, y + 24, 24, c)
        s.text(86, y + 32, t, 16, 600, s.T)
        s.text(86, y + 54, sub, 13, 400, s.Q)
        s.rect(250, y + 30, 78, 6, 3, s.S3)
        s.rect(250, y + 30, 78 * (0.3 + 0.13 * i), 6, 3, c)
    s.fab()
    s.tabs(TODO_TABS, 1)
    return s.svg('Lists in the Planner look in Plenty To Do, each with how much is left: shopping, the Hobart trip, the house, the kids and work.')


def todo_today_light():
    s = S('to-do', '8:15', theme='light')
    s.top(156, large='Today', sub='Saturday 9 January', actions=('search', 'gear'))
    s.text(20, 196, 'Overdue', 13.5, 700, '#B3261E')
    rows(s, 208, [(('check', False, '#B3261E'), 'Book the car service', ('Due Thursday', '#B3261E'))], 64)
    y = sect(s, 306, 'Today')
    rows(s, y, [(('check', False), 'Water the tomatoes', '8:00 am'), (('check', False), 'Pay the swimming fees', '12:00 pm'), (('check', False), 'Call Grandma June', '4:00 pm'), (('check', False), 'Put the bins out', '7:00 pm')], 64)
    s.fab()
    s.tabs(TODO_TABS, 0)
    return s.svg("Today in Plenty To Do in the light theme, overdue first: book the car service, then the day's to-dos.")


# ------------------------------------------------------------------ Voice Recorder
VR_TABS = [('Recordings', 'list'), ('Record', 'mic'), ('Starred', 'star' if 'star' in ICON else 'check')]


def vr_list(s, starred=False):
    s.top(176, large='Starred' if starred else 'Recordings', actions=('more',))
    s.search(122, 'Search recordings and words')
    if starred:
        rows(s, 192, [(('tile', 'mic'), 'Ideas for the garden', '2:14 · Thursday'), (('tile', 'mic'), "Noah's school concert", '6:40 · December'), (('tile', 'mic'), 'Recipe from Grandma June', '4:02 · December')], 66)
    else:
        y = sect(s, 208, 'Today')
        y = rows(s, y, [(('tile', 'mic'), 'Note to self', '0:42 · 8:30 am · written out'), (('tile', 'mic'), 'Shopping list', '0:18 · 7:55 am')], 66)
        y = sect(s, y + 26, 'Thursday')
        rows(s, y, [(('tile', 'mic'), 'Ideas for the garden', '2:14 · 6:10 pm · written out'), (('tile', 'mic'), 'Meeting notes', '12:05 · 10:00 am')], 66)
    s.tabs(VR_TABS, 2 if starred else 0)


def voice_recorder_1():
    s = S('voice-recorder', '8:40')
    vr_list(s)
    return s.svg('Recordings by day in Plenty Voice Recorder (today and Thursday), all made up.')


def voice_recorder_2():
    s = S('voice-recorder', '8:42')
    s.top(96, title='Note to self', back=True, actions=('share', 'more'))
    s.card(16, 112, 328, 120)
    for i in range(48):
        h = 10 + ((i * 37) % 11) * 5
        s.rect(30 + i * 6.2, 162 - h / 2, 3.4, h, 1.7, s.acc if i < 20 else s.S3)
    s.text(32, 218, '0:17', 12.5, 400, s.Q); s.text(328, 218, '0:42', 12.5, 400, s.Q, 'end')
    s.add('<circle cx="180" cy="274" r="28" fill="%s"/>' % s.acc)
    s.icon('pause', 168, 262, 24, s.on_acc, 3)
    y = sect(s, 330, 'Written out on this phone')
    s.card(16, y, 328, 200)
    para(s, 32, y + 34, ['Remember to ring Grandma June', 'this afternoon about Sunday lunch,', 'and pick up more flatbreads on the', 'way home. Ask Ben if he needs a', 'lift to the airport.'], 15, s.T, 24)
    return s.svg('One recording in Plenty Voice Recorder with its words written out on the phone: a made-up note to self.')


def voice_recorder_3():
    s = S('voice-recorder', '8:44', theme='light')
    vr_list(s, starred=True)
    return s.svg('Starred recordings in Plenty Voice Recorder in the light theme, all made up.')


# ------------------------------------------------------------------ Wallet (the app page's three)
def wallet_1():
    s = S('wallet', '11:00')
    s.top(176, large='Wallet', actions=('more',))
    s.search(122, 'Search cards and passes')
    chips(s, 192, ['All', 'Loyalty', 'Tickets', 'Passes'])
    y = sect(s, 256, 'Coming up')
    s.card(16, y, 328, 80, s.tint(30))
    s.icon('plane', 32, y + 20, 28, s.tacc)
    s.text(72, y + 34, 'Flight PS 212 to Hobart', 16, 600, s.T)
    s.text(72, y + 56, 'Today · boarding 12:40 pm, gate 12', 13, 400, s.Q)
    y = sect(s, y + 110, 'Cards')
    for i, (n, c) in enumerate([('Library card', '#2F6656'), ('Pool pass', '#1D5FA6'), ('Café stamps', '#8C3B1E'), ('Hardware club', '#5E35B1')]):
        x = 16 + (i % 2) * 168; yy = y + (i // 2) * 112
        s.rect(x, yy, 160, 100, 18, c)
        s.text(x + 16, yy + 30, n, 15, 700, '#FFFFFF')
        s.text(x + 16, yy + 84, 'Tap to show', 12, 500, '#FFFFFF', op='0.8')
    return s.svg("Cards and passes in Plenty Wallet, with what's coming up: today's flight to Hobart, then made-up cards with no real brands.")


def wallet_2():
    s = S('wallet', '10:30')
    s.top(96, title='Café stamps', back=True, actions=('share', 'more'))
    s.rect(16, 112, 328, 180, 24, '#8C3B1E')
    s.text(36, 152, 'Café stamps', 22, 700, '#FFFFFF')
    s.text(36, 178, 'Alex Carter', 14, 500, '#FFFFFF', op='0.85')
    for i in range(10):
        s.add('<circle cx="%s" cy="246" r="11" fill="%s"/>' % (48 + i * 29, '#FFFFFF' if i < 7 else '#FFFFFF40'))
    barcode(s, 52, 340, 256, 110, 9)
    s.text(180, 490, '7 of 10 stamps', 15, 600, s.T, 'middle')
    s.text(180, 514, 'Screen turned up bright for the scanner', 13, 400, s.Q, 'middle')
    return s.svg("A loyalty card's barcode in Plenty Wallet, ready at the till: made-up café stamps, 7 of 10.")


def wallet_3():
    s = S('wallet', '11:05')
    s.top(156, large='Family', sub='4 cards', actions=('more',))
    for i, (n, who, c) in enumerate([('Library card', 'Ava', '#2F6656'), ('Pool pass', 'Family', '#1D5FA6'), ('Medicare', 'Family', '#13233F'), ('Footy club', 'Noah', '#5E35B1')]):
        y = 172 + i * 116
        s.rect(16, y, 328, 104, 20, c)
        s.text(36, y + 38, n if n != 'Medicare' else 'Health card', 17, 700, '#FFFFFF')
        s.text(36, y + 62, who, 13.5, 500, '#FFFFFF', op='0.85')
    return s.svg('A group of cards in Plenty Wallet: the made-up family group, with a library card, a pool pass, a health card and a footy club card.')


# ------------------------------------------------------------------ Warranty
WAR_TABS = [('Warranties', 'shield'), ('Claims', 'list'), ('Receipts', 'books'), ('Stats', 'hourly')]


def war_list(s):
    s.top(176, large='Warranties', actions=('more',))
    s.search(122, 'Search warranties')
    y = sect(s, 208, 'Ending soon', WARN if not s.light else '#8A5A00')
    y = rows(s, y, [(('tile', 'disk'), 'Dishwasher', 'Ends 28 February', '7 weeks', WARN if not s.light else '#8A5A00')], 64)
    y = sect(s, y + 26, 'Covered')
    rows(s, y, [(('tile', 'disk'), 'Fridge', 'Ends March 2029', '2 years'), (('tile', 'apps'), 'Laptop', 'Ends June 2028', '1 year'), (('tile', 'discover'), "Kids' bike", 'Ends December 2027', '11 months'),
                (('tile', 'sun'), 'Air conditioner', 'Ends 2031', '5 years')], 64)
    s.tabs(WAR_TABS, 0)


def warranty_1():
    s = S('warranty', '3:00')
    war_list(s)
    return s.svg('Warranties in Plenty Warranty, ending soon first: the dishwasher ends in 7 weeks, then everything still covered. All made up.')


def warranty_2():
    s = S('warranty', '3:02')
    s.top(156, large='Dishwasher', sub='Bought 28 February 2025', actions=('more',))
    s.card(16, 172, 328, 96, mixc(WARN, 0.14, s.S1))
    s.text(32, 206, 'Ends 28 February', 17, 700, WARN)
    s.text(32, 230, 'A reminder comes 2 weeks before.', 13.5, 400, s.Q)
    tiles(s, 284, [('Claim', 'list'), ('Receipt', 'books'), ('Calendar', 'today')])
    rows(s, 376, [(('ic', 'cart'), 'Bought from', None, 'Appliance shop'), (('ic', 'disk'), 'Price', None, '$899'), (('ic', 'shield'), 'Cover', None, '2 years'), (('ic', 'list'), 'Serial number', None, 'DW-48213')], 56)
    return s.svg('One warranty in Plenty Warranty, a made-up dishwasher, with Claim, Receipt and Calendar.')


def warranty_3():
    s = S('warranty', '3:05')
    s.top(96, title='Scanned receipt', back=True, actions=('more',))
    s.rect(60, 112, 240, 250, 8, '#FFFFFF')
    for i in range(9):
        s.rect(80, 140 + i * 22, 200 - (i % 3) * 50, 7, 3.5, '#C9CED6')
    s.card(16, 380, 328, 48, mixc(OK, 0.14, s.S1))
    s.icon('check', 32, 392, 22, OK, 2.4)
    s.text(64, 410, 'Read on this phone. Check the details.', 13.5, 600, s.T)
    rows(s, 440, [(None, 'Shop', None, 'Appliance shop'), (None, 'Date', None, '28 February 2025'), (None, 'Item', None, 'Dishwasher'), (None, 'Total', None, '$899.00')], 52)
    btn(s, 16, 676, 328, 'Save')
    return s.svg('Details read from a receipt on the phone in Plenty Warranty: a made-up shop, date, item and total to check before saving.')


def warranty_4():
    s = S('warranty', '3:00', theme='light')
    war_list(s)
    return s.svg('Warranties in Plenty Warranty in the light theme, ending soon first. All made up.')


# ------------------------------------------------------------------ Weather (the app page's three)
def weather_1():
    return weather_screen('7:00', 'Brisbane', 29, True)


def weather_screen(time, place, deg, warn):
    s = S('weather', time)
    s.top(176, large=place, sub='Saturday 9 January, ' + time + (' am' if int(time.split(':')[0]) < 12 else ' pm'), actions=('search', 'gear'))
    y = 192
    if warn:
        s.card(16, y, 328, 80, '#3A2F10')
        s.icon('warn', 32, y + 16, 24, WARN)
        s.text(66, y + 30, 'Severe thunderstorm warning', 15.5, 700, WARN)
        s.text(66, y + 52, 'For Brisbane, from 2 pm.', 13.5, 400, s.T)
        y += 94
    s.card(16, y, 328, 150)
    s.icon('sun', 30, y + 24, 60, s.acc, 1.6)
    s.text(108, y + 76, '%d°' % deg, 60, 300, s.T)
    s.text(228, y + 44, 'Sunny', 15, 600, s.T)
    s.text(228, y + 66, 'Feels like %d°' % (deg + 2), 13.5, 400, s.Q)
    s.text(228, y + 86, 'Top of %d°' % (deg + 4), 13.5, 400, s.Q)
    s.text(32, y + 130, 'UV extreme from 10 am' if warn else 'UV high from 11 am', 13.5, 500, s.Q)
    y += 164
    s.card(16, y, 328, 118)
    s.text(32, y + 30, 'Rain in the next two hours', 14, 600, s.T)
    s.text(328, y + 30, 'None expected', 13, 400, s.Q, 'end')
    for i in range(12):
        s.rect(32 + i * 25, y + 80, 16, 6, 3, s.S3)
    s.text(32, y + 106, 'Now', 12, 400, s.Q); s.text(328, y + 106, '2 hours', 12, 400, s.Q, 'end')
    s.tabs([('Today', 'sun'), ('Hourly', 'hourly'), ('Week', 'week'), ('Radar', 'radar'), ('Alerts', 'bell')], 0)
    return s


def weather_1_svg():
    s = weather_screen('7:00', 'Brisbane', 29, True)
    return s.svg("Today's weather in Plenty Weather for Brisbane: 29° and sunny, a severe thunderstorm warning from 2 pm, and no rain in the next two hours.")


def weather_2():
    s = S('weather', '7:05')
    photo(s, 0, 0, W, H, 0, 0)
    s.rect(0, 0, W, H, 0, '#00000030')
    s.status()
    # on the app colour, with the next five days
    s.rect(20, 64, 320, 200, 28, s.bar)
    s.text(44, 100, 'Brisbane', 16, 600, '#FFFFFF')
    s.text(44, 160, '29°', 52, 300, '#FFFFFF')
    s.icon('sun', 262, 84, 50, s.acc, 1.6)
    s.text(316, 158, 'Top of 33°', 13, 600, '#FFFFFF', 'end')
    for i, (d, hi) in enumerate([('Sun', '31°'), ('Mon', '30°'), ('Tue', '32°'), ('Wed', '29°'), ('Thu', '30°')]):
        cx = 52 + i * 64
        s.text(cx, 204, d, 12.5, 600, '#FFFFFF', 'middle', '0.85')
        s.icon('sun', cx - 10, 212, 20, s.acc, 1.8)
        s.text(cx, 252, hi, 14, 700, '#FFFFFF', 'middle')
    # dark, now only
    s.rect(20, 284, 150, 150, 28, '#101418')
    s.text(40, 320, 'Brisbane', 13, 600, '#FFFFFF')
    s.text(40, 384, '29°', 40, 300, '#FFFFFF')
    s.text(40, 412, 'Sunny', 13, 500, '#FFFFFF', op='0.85')
    # light, now only
    s.rect(190, 284, 150, 150, 28, '#F4F6F9')
    s.text(210, 320, 'Hobart', 13, 600, '#13233F')
    s.text(210, 384, '21°', 40, 300, '#13233F')
    s.text(210, 412, 'Sunny', 13, 500, '#5B6678')
    # see-through
    s.rect(20, 454, 320, 96, 28, '#FFFFFF33', ' stroke="#FFFFFF66" stroke-width="1"')
    s.icon('warn', 40, 478, 24, '#FFFFFF')
    s.text(76, 494, 'Storm warning from 2 pm', 15, 700, '#FFFFFF')
    s.text(76, 518, 'Brisbane · 29° now', 13, 500, '#FFFFFF')
    return s.svg("Plenty Weather's home-screen widgets: on the app colour with the next five days, dark and light ones with now only, and a see-through one with Brisbane's storm warning.")


def weather_3():
    s = weather_screen('10:00', 'Hobart', 21, False)
    return s.svg('A sunny day in another place in Plenty Weather: Hobart, 21° and sunny, with no rain in the next two hours.')


# ------------------------------------------------------------------ Little Joey
LJ_TABS = [('Today', 'sun'), ('Timeline', 'list'), ('Trends', 'week'), ('More', 'apps')]


def little_joey_1():
    s = S('little-joey', '1:40')
    s.top(156, large='Today', sub='Saturday 9 January · Poppy', actions=('gear',))
    s.card(16, 172, 328, 130, s.tint(30))
    s.icon('moon', 32, 192, 28, s.tacc)
    s.text(72, 212, 'Asleep', 18, 700, s.T)
    s.text(72, 284, '0:42:18', 40, 700, s.T)
    btn(s, 236, 250, 92, 'Wake', True, 40)
    rows(s, 318, [(('tile', 'recipes'), 'Last feed', 'Left side, 14 min', '12:30 pm'), (('tile', 'moon'), 'Last sleep', '1 h 10 min', '10:05 am'), (('tile', 'restore'), 'Last nappy', 'Wet', '12:20 pm')], 66)
    s.tabs(LJ_TABS, 0)
    return s.svg("Little Joey's Today: the sleep timer running for Poppy, a made-up baby, and the last feed, sleep and nappy.")


def little_joey_2():
    s = S('little-joey', '1:45')
    s.top(156, large='Trends', sub='This week', actions=('more',))
    for k, (t, vals) in enumerate([('Sleep, hours a day', [13, 14, 12, 15, 14, 13, 14]), ('Feeds a day', [9, 8, 9, 10, 8, 9, 7])]):
        y = 172 + k * 170
        s.card(16, y, 328, 160)
        s.text(32, y + 32, t, 14, 600, s.T)
        bars(s, 30, y + 48, 300, 70, vals, ['S', 'M', 'T', 'W', 'T', 'F', 'S'], hi=6)
    rows(s, 516, [(('tile', 'recipes'), 'Bottles', '3 a day, 120 mL each'), (('tile', 'restore'), 'Nappies', '7 a day on average')], 62)
    s.tabs(LJ_TABS, 2)
    return s.svg('Sleep, feeds, bottles and nappies over a week in Little Joey, all made up.')


def little_joey_3():
    s = S('little-joey', '2:15')
    s.rect(0, 0, W, H, 0, '#0B0806')
    s.status('#C9A58A')
    s.text(180, 140, 'Feeding · right side', 17, 600, '#C9A58A', 'middle')
    ring(s, 180, 300, 110, 0.55, '#8E5A3C', 14)
    s.text(180, 300, '11:24', 48, 600, '#E7C8AE', 'middle')
    s.text(180, 334, 'minutes', 14, 500, '#C9A58A', 'middle')
    s.rect(40, 480, 130, 56, 28, '#2A1D14'); s.text(105, 514, 'Switch', 16, 600, '#E7C8AE', 'middle')
    s.rect(190, 480, 130, 56, 28, '#8E5A3C'); s.text(255, 514, 'Stop', 16, 700, '#0B0806', 'middle')
    s.text(180, 600, 'The night look stays dim, for 3 am.', 13.5, 400, '#8A6E5A', 'middle')
    return s.svg('The darker night look in Little Joey, with a feed timer running at 2:15 am.')


def little_joey_4():
    s = S('little-joey', '2:10')
    s.top(156, large='Today', sub='Saturday 9 January · Poppy', actions=('gear',))
    rows(s, 172, [(('tile', 'recipes'), 'Last feed', 'Left side, 14 min', '11:05 pm'), (('tile', 'moon'), 'Asleep', 'Since 11:30 pm')], 62)
    s.rect(0, 0, W, H, 0, '#000000A6')
    s.rect(0, 316, W, H - 316, 32, s.S1)
    s.rect(160, 328, 40, 5, 2.5, s.Q)
    s.text(20, 370, 'Feed', 20, 700, s.T)
    opts = [('Left', 'back'), ('Right', 'next'), ('Bottle', 'recipes'), ('Pump', 'timer'), ('Solids', 'recipes')]
    for i, (lab, ic_) in enumerate(opts):
        x = 16 + (i % 3) * 112; y = 392 + (i // 3) * 108
        s.rect(x, y, 104, 96, 22, s.tint(26))
        s.icon(ic_, x + 40, y + 20, 24, s.tacc)
        s.text(x + 52, y + 76, lab, 14.5, 600, s.T, 'middle')
    btn(s, 16, 626, 328, 'Start a feed')
    return s.svg('The quick feed panel in Little Joey, opened over Today: left, right, bottle, pump or solids.')


# ------------------------------------------------------------------ Browser and Watch (coming later)
def browser_1():
    s = S('browser', '9:15')
    s.top(110, actions=())
    s.rect(16, 46, 328, 48, 24, '#00000040')
    s.icon('search', 32, 58, 24, '#FFFFFFC7')
    s.text(66, 76, 'Search or type an address', 15, 400, '#FFFFFFC7')
    y = sect(s, 150, 'Shortcuts')
    for i, (n, c) in enumerate([('Library', '#2F6656'), ('School', '#5C6BC0'), ('Bank', '#13233F'), ('Council', '#8C5A3C')]):
        x = 30 + i * 80
        s.rect(x, y, 56, 56, 16, c)
        s.text(x + 28, y + 36, n[0], 20, 700, '#FFFFFF', 'middle')
        s.text(x + 28, y + 76, n, 12, 500, s.T, 'middle')
    y = sect(s, y + 110, 'Jump back in')
    y = rows(s, y, [(('sq', '#4F8A8B'), 'Slow-cooked lamb shawarma', 'recipes.example'), (('sq', '#5C6BC0'), 'Hobart in three days', 'travel.example')], 62)
    y = sect(s, y + 26, 'Bookmarks')
    rows(s, y, [(('ic', 'books'), 'Recipes', '12 links'), (('ic', 'books'), 'Travel', '6 links')], 58)
    return s.svg("Plenty Browser's home: shortcuts, jump back in and bookmarks, with made-up sites. It's designed, and coming later.")


def browser_2():
    s = S('browser', '9:18')
    s.top(110, actions=())
    s.rect(16, 46, 270, 48, 24, '#00000040')
    s.icon('shield', 30, 58, 22, s.acc)
    s.text(60, 76, 'recipes.example', 15, 500, '#FFFFFF')
    s.rect(294, 50, 50, 40, 20, s.acc)
    s.text(319, 76, '14', 15, 700, s.on_acc, 'middle')
    photo(s, 16, 128, 328, 170, 1, 20)
    s.text(20, 332, 'Slow-cooked lamb shawarma', 21, 700, s.T)
    para(s, 20, 370, ['Rub the lamb with garlic, cumin and', 'paprika the night before, then roast', 'it low and slow.'], 15.5, s.T, 24)
    s.card(16, 470, 328, 60, s.tint(22))
    s.text(32, 506, '14 ads and trackers blocked on this page', 13.5, 600, s.T)
    return s.svg("A made-up web page in Plenty Browser with the address bar and the count of what was blocked (14). It's designed, and coming later.")


def browser_3():
    s = S('browser', '9:20')
    s.top(96, title='This site', back=True, actions=())
    header_card(s, 112, 'recipes.example', 'Secure connection')
    y = sect(s, 236, 'Blocked here')
    y = rows(s, y, [(('tile', 'shield'), 'Trackers', None, '9'), (('tile', 'shield'), 'Ads', None, '5'), (('tile', 'shield'), 'Cookie pop-ups', None, '1')], 56)
    y = sect(s, y + 26, "This site's settings")
    rows(s, y, [(('ic', 'shield'), 'Blocking', None, 'On'), (('ic', 'map'), 'Location', None, 'Ask'), (('ic', 'bell'), 'Notifications', None, 'Blocked')], 56)
    return s.svg("What was blocked on a made-up site in Plenty Browser, and the site's settings. It's designed, and coming later.")


def watch_home(s):
    s.top(156, large='Home', sub='Your Jellyfin server', actions=('search', 'gear'))
    for k, (t, items) in enumerate([('Continue watching', ['The Long Coast', 'Harbour Lights']), ('Ready to watch', ['Paper Moons', 'Night Ferry', 'Bright Lines']), ('Recently added', ['Slow Tide', 'River Walk', 'Lamplight'])]):
        y = sect(s, 192 + k * 182, t)
        for i, n in enumerate(items):
            x = 16 + i * 114
            photo(s, x, y, 106, 118, i + k * 2, 14)
            s.text(x + 2, y + 138, n, 12.5, 600, s.T)
            if k == 0:
                s.rect(x, y + 110, 106, 5, 2.5, '#FFFFFF40'); s.rect(x, y + 110, 60, 5, 2.5, s.acc)


def watch_1():
    s = S('watch', '8:00')
    watch_home(s)
    return s.svg("Plenty Watch's home: continue watching, ready to watch and recently added, from your own Jellyfin server, with made-up titles. It's designed, and coming later.")


def watch_2():
    s = S('watch', '8:02')
    photo(s, 0, 0, W, 330, 2, 0)
    s.status()
    s.icon('back', 16, 50, 24, '#FFFFFF')
    s.text(20, 370, 'The Long Coast', 26, 700, s.T)
    s.text(20, 398, '2025 · 1 h 52 min · PG', 14, 400, s.Q)
    btn(s, 16, 420, 328, 'Carry on from 48:10')
    tiles(s, 488, [('Trailer', 'play'), ('Download', 'update'), ('More', 'more')])
    para(s, 20, 600, ['Two sisters drive the coast road', 'home for one last summer.'], 15, s.Q, 22)
    return s.svg("A made-up movie's page in Plenty Watch with Carry on, Trailer and Download. It's designed, and coming later.")


def watch_3():
    s = S('watch', '8:00', theme='light')
    watch_home(s)
    return s.svg("Plenty Watch's home in the light theme, with made-up titles. It's designed, and coming later.")


def watch_4():
    s = S('watch', '8:05')
    s.top(176, large='Movies', actions=('more',))
    s.search(122, 'Search movies')
    names = ['Bright Lines', 'Harbour Lights', 'Lamplight', 'The Long Coast', 'Night Ferry', 'Paper Moons']
    for i, n in enumerate(names):
        x = 16 + (i % 3) * 114; y = 196 + (i // 3) * 190
        photo(s, x, y, 106, 150, i, 14)
        s.text(x + 2, y + 170, n, 12.5, 600, s.T)
    return s.svg("The movie library in Plenty Watch, with made-up titles. It's designed, and coming later.")


# ------------------------------------------------------------------ Plenty Office and Plenty Create: sketches of the homes
# On a computer (960 x 600, half the 1920 x 1200 design sketches 03 and 04 of 2 January 2027). Planned, not built: the
# pages label them as sketches. Made-up files and people only.
DW, DH = 960, 600


def _dt(x, y, s, size=13, weight=400, fill='#FFFFFF', anchor='start', op=None):
    return '<text x="%s" y="%s" font-size="%s" font-weight="%s" fill="%s" text-anchor="%s"%s>%s</text>' % (
        x, y, size, weight, fill, anchor, ' opacity="%s"' % op if op else '', e(s))


def _dicon(name, x, y, size, colour, width=1.9):
    k = size / 24
    return '<g transform="translate(%s %s) scale(%s)" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round">%s</g>' % (
        x, y, round(k, 4), colour, round(width / k, 3), ICON[name])


def _kind(x, y, size, kind):
    """A file's small tile: a page in the kind's colour, with its mark (lines, bars, a slide, a PDF band)."""
    col = {'doc': '#2F6FD0', 'sheet': '#217C4F', 'slide': '#B85410', 'pdf': '#2A7886'}[kind]
    k = size / 36
    g = ['<rect x="0" y="0" width="36" height="36" rx="9" fill="%s"/>' % col, '<path d="M11 7h10l5 5v16a2 2 0 01-2 2H11a2 2 0 01-2-2V9a2 2 0 012-2z" fill="#FFFFFF"/>']
    if kind == 'doc':
        g.append('<path d="M12.5 16h10M12.5 20h10M12.5 24h6" stroke="%s" stroke-width="2" stroke-linecap="round"/>' % col)
    elif kind == 'sheet':
        g.append('<path d="M13 26v-4M17.5 26v-8M22 26v-6" stroke="%s" stroke-width="2.6" stroke-linecap="round"/>' % col)
    elif kind == 'slide':
        g.append('<circle cx="17.5" cy="20" r="3.6" fill="%s"/>' % col)
    else:
        g.append('<rect x="11.5" y="18" width="12" height="6" rx="1.5" fill="%s"/>' % col)
    return '<g transform="translate(%s %s) scale(%s)">%s</g>' % (x, y, round(k, 4), ''.join(g))


def _desk(bar, acc, label, items, search, nav, dh=DH):
    """The shared frame: the coloured rail on the left, Home, the search box and the sync pill."""
    p = ['<rect width="%d" height="%d" fill="#000000"/>' % (DW, dh),
         '<path d="M0 0H56a16 16 0 0 1 16 16V%sa16 16 0 0 1-16 16H0z" fill="%s"/>' % (dh - 16, bar),
         '<rect x="9" y="15" width="54" height="46" rx="12" fill="#FFFFFF2E"/>']
    for i, (lab, icn) in enumerate(nav):
        y = 22 + i * 50
        p.append(_dicon(icn, 27, y, 18, '#FFFFFF'))
        p.append(_dt(36, y + 31, lab, 9, 600, '#FFFFFF', 'middle'))
    p.append(_dicon('gear', 27, dh - 44, 18, '#FFFFFF'))
    p.append(_dt(96, 44, 'Home', 24, 700))
    p.append('<rect x="526" y="16" width="240" height="34" rx="17" fill="#1C1D21"/>')
    p.append(_dicon('search', 540, 24, 18, '#9AA0AA'))
    p.append(_dt(566, 38, search, 12.5, 400, '#9AA0AA'))
    p.append('<rect x="778" y="20" width="158" height="26" rx="13" fill="#1C1D21"/>')
    p.append(_dicon('sync', 790, 26, 14, '#C9CDD4'))
    p.append(_dt(810, 37, 'Synced 2 minutes ago', 10.5, 400, '#C9CDD4'))
    p += items
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s" font-family="%s">%s</svg>\n') % (
        DW, dh, DW, dh, e(label), e(FONT), ''.join(p))


def _connect_card(acc, count):
    return ['<rect x="711" y="66" width="225" height="118" rx="16" fill="#16171B"/>',
            _dicon('sync', 727, 80, 16, acc), _dt(749, 93, 'Plenty Connect', 13, 700),
            _dt(727, 116, 'Synced 2 minutes ago · %s' % count, 10.5, 400, '#C9CDD4'),
            _dt(727, 132, "This computer and Alex's phone", 10.5, 400, '#C9CDD4'),
            '<rect x="727" y="146" width="194" height="5" rx="2.5" fill="#2A2C33"/>', '<rect x="727" y="146" width="31" height="5" rx="2.5" fill="%s"/>' % acc,
            _dt(727, 168, '3.2 GB of 20 GB used', 10.5, 400, '#C9CDD4')]


def office_home():
    acc = '#7CC8F8'
    it = [_dt(96, 76, 'START SOMETHING NEW', 10, 700, '#C9CDD4')]
    for i, (name, sub, kind) in enumerate([('Write', 'A new document', 'doc'), ('Sheets', 'A new sheet', 'sheet'), ('Slides', 'New slides', 'slide'), ('PDF', 'Open or sign a PDF', 'pdf')]):
        x = 96 + i * 152
        it += ['<rect x="%s" y="88" width="142" height="84" rx="16" fill="#16171B"/>' % x, _kind(x + 12, 98, 30, kind),
               _dt(x + 12, 146, name, 13, 700), _dt(x + 12, 162, sub, 9.5, 400, '#C9CDD4')]
    it += [_dt(96, 200, 'RECENT', 10, 700, '#C9CDD4'), '<rect x="96" y="212" width="596" height="296" rx="16" fill="#16171B"/>']
    files = [('Letter to the council.odt', 'Edited today, 3:12 pm', 'doc', True), ('Market stall budget 2027.xlsx', 'Edited today, 11:40 am · shared with Sam', 'sheet', True),
             ('Spring menu.pptx', 'Edited yesterday', 'slide', False), ('Lease agreement, signed.pdf', 'Opened 30 December 2026', 'pdf', False),
             ('Staff roster January.xlsx', 'Edited 29 December 2026 · shared with Jordan and Riley', 'sheet', False), ('Quote for the new awning.docx', 'Edited 28 December 2026', 'doc', False)]
    for i, (n, sub, kind, star) in enumerate(files):
        y = 222 + i * 47.5
        it += [_kind(112, y + 6, 30, kind), _dt(154, y + 19, n, 11.5, 600), _dt(154, y + 34, sub, 10, 400, '#C9CDD4'),
               _dicon('star', 660, y + 10, 18, acc if star else '#6B7080')]
        if i:
            it.append('<path d="M110 %sH678" stroke="#FFFFFF14"/>' % (y - 1))
    it += _connect_card(acc, '214 files')
    it += ['<rect x="711" y="196" width="225" height="134" rx="16" fill="#16171B"/>', _dt(727, 222, 'Shared with you', 13, 700),
           _kind(727, 238, 26, 'sheet'), _dt(763, 249, 'Fete roster.xlsx', 11, 600), _dt(763, 263, 'From June · can edit', 9.5, 400, '#C9CDD4'),
           '<path d="M727 277H921" stroke="#FFFFFF14"/>',
           _kind(727, 287, 26, 'doc'), _dt(763, 298, 'Holiday plans.odt', 11, 600), _dt(763, 312, 'From Sam · view only', 9.5, 400, '#C9CDD4')]
    return _desk('#852F7A', acc, 'A sketch of the planned Plenty Office home on a computer, with made-up files.', it, 'Search your files',
                 [('Home', 'home'), ('Folders', 'folder'), ('Shared', 'people'), ('Starred', 'star')])


def create_home():
    acc = '#FF7A45'
    it = [_dt(96, 76, 'START SOMETHING NEW', 10, 700, '#C9CDD4')]
    for i, (name, sub, icn) in enumerate([('Edit a photo', 'Opens Photo Editor', 'image'), ('New picture', 'A blank canvas', 'plus'), ('Import photos', 'From this computer', 'download')]):
        x = 96 + i * 152
        it += ['<rect x="%s" y="88" width="142" height="84" rx="16" fill="#16171B"/>' % x, '<rect x="%s" y="98" width="30" height="30" rx="8" fill="%s"/>' % (x + 12, acc),
               _dicon(icn, x + 19, 105, 16, '#1A0E08', 2.2), _dt(x + 12, 146, name, 13, 700), _dt(x + 12, 162, sub, 9.5, 400, '#C9CDD4')]
    x = 96 + 3 * 152
    it += ['<rect x="%s" y="88" width="142" height="84" rx="16" fill="#0E0F12"/>' % x, '<rect x="%s" y="98" width="30" height="30" rx="8" fill="#1C1D21"/>' % (x + 12),
           _dicon('edit', x + 19, 105, 16, '#6B7080'), _dt(x + 12, 146, 'More apps', 13, 700, '#8A8F99'), _dt(x + 12, 162, 'Coming later', 9.5, 400, '#8A8F99')]
    it.append(_dt(96, 200, 'RECENT', 10, 700, '#C9CDD4'))
    pics = [('Market poster.psd', 'Edited today, 4:05 pm', ('#3B4E6B', '#F4C86A', '#2E4A3A')), ('Shop front.jpg', 'Edited yesterday', ('#7FA3BA', '#F5B82E', '#1E2A33')),
            ('Menu cover.png', 'Edited 30 December 2026', ('#F3E0D2', '#B85410', '#1E2A33')), ('Logo draft.psd', 'Edited 28 December 2026', ('#2A7886', '#5EEAD4', '#1E2A33'))]
    for i, (n, sub, (sky, sun, hill)) in enumerate(pics):
        x = 96 + i * 152
        it += ['<rect x="%s" y="212" width="142" height="150" rx="16" fill="#16171B"/>' % x,
               '<clipPath id="cp%d"><rect x="%s" y="220" width="126" height="84" rx="10"/></clipPath>' % (i, x + 8),
               '<g clip-path="url(#cp%d)"><rect x="%s" y="220" width="126" height="84" fill="%s"/><circle cx="%s" cy="240" r="15" fill="%s"/>'
               '<path d="M%s 304l38-32 22 16 20-14 46 30z" fill="%s"/></g>' % (i, x + 8, sky, x + 104, sun, x + 8, hill),
               _dt(x + 10, 324, n, 11.5, 600), _dt(x + 10, 340, sub, 9.5, 400, '#C9CDD4')]
    it += _connect_card(acc, '86 pictures')
    return _desk('#1F2A44', acc, 'A sketch of the planned Plenty Create home on a computer, with made-up pictures.', it, 'Search your pictures',
                 [('Home', 'home'), ('Projects', 'folder'), ('Shared', 'people'), ('Starred', 'star')], 420)


# ------------------------------------------------------------------ Plenty Office and Plenty Create on a phone, and saving on a computer
# From the handover's sketches 05 and 08 to 15 (2 January 2027). Planned, not built: the pages label them as sketches.
def _kindtile(s, x, y, size, kind):
    s.add(_kind(x, y, size, kind))


def _sheetbar(s, y, items, on=None):
    """A row of small tool buttons near the bottom, as the sketches draw them."""
    x = 16
    for i, lab in enumerate(items):
        w = 18 + len(lab) * 7.4
        hi = lab == on
        s.rect(x, y, w, 34, 10, s.acc if hi else SURF2)
        s.text(x + w / 2, y + 22, lab, 12.5, 600, s.on_acc if hi else s.T, 'middle')
        x += w + 8


def office_phone_home():
    s = S('office', '9:41')
    s.top(104, title='Home', actions=('search', 'gear'))
    for i, (n, k) in enumerate([('Write', 'doc'), ('Sheets', 'sheet'), ('Slides', 'slide'), ('PDF', 'pdf')]):
        x = 16 + (i % 2) * 168; y = 120 + (i // 2) * 64
        s.card(x, y, 160, 56, r=18)
        _kindtile(s, x + 12, y + 12, 32, k)
        s.text(x + 56, y + 34, n, 15.5, 600, s.T)
    s.text(16, 272, 'RECENT', 12, 700, s.Q, ls='0.6')
    files = [('Letter to the council.odt', 'Edited today, 3:12 pm', 'doc', True), ('Market stall budget.xlsx', 'Edited today, 11:40 am', 'sheet', True),
             ('Spring menu.pptx', 'Edited yesterday', 'slide', False), ('Lease agreement.pdf', 'Opened 30 December 2026', 'pdf', False)]
    s.card(16, 284, 328, 4 * 60 + 8)
    for i, (n, sub, k, star) in enumerate(files):
        cy = 288 + i * 60 + 30
        if i: s.line(68, cy - 30, 328)
        _kindtile(s, 28, cy - 16, 32, k)
        s.text(72, cy - 3, n, 14.5, 500, s.T); s.text(72, cy + 15, sub, 12.5, 400, s.Q)
        s.icon('star', 304, cy - 11, 22, s.acc if star else '#6B7080')
    s.icon('sync', 16, 546, 16, s.Q); s.text(38, 559, 'Synced 2 minutes ago · 214 files', 12.5, 400, s.Q)
    s.fab()
    s.tabs([('Home', 'home'), ('Folders', 'folder'), ('Shared', 'people'), ('Starred', 'star')], 0)
    return s.svg('A sketch of the planned Plenty Office home on a phone, with made-up files: Write, Sheets, Slides and PDF, and recent files.')


def office_phone_write():
    s = S('office', '9:42')
    s.top(96, title='Council letter', back=True, actions=('restore', 'share'))
    s.icon('sync', 16, 106, 15, s.Q); s.text(36, 118, 'Saved · synced with Plenty Connect', 12.5, 400, s.Q)
    s.rect(16, 132, 328, 470, 6, '#FFFFFF')
    s.text(32, 168, 'The footpath outside the shop', 17, 700, '#13233F')
    para(s, 32, 198, ['Dear Council,'], 14, '#13233F')
    s.rect(30, 261, 250, 21, 3, '#CFE0FA')
    para(s, 32, 232, ['I am writing about the footpath', 'outside our shop, which has been', 'cracked and lifting since the storm', 'in November. Two customers have', 'tripped on it this month.'], 14, '#13233F', 22)
    s.text(32, 362, 'What we are asking for', 15, 700, '#13233F')
    para(s, 32, 390, ['Could the path be inspected before', 'the market weekend?'], 14, '#13233F', 22)
    s.rect(176, 397, 2, 18, 1, '#2F6FD0')
    _sheetbar(s, 624, ['B', 'I', 'U', '11', 'A+'])
    _sheetbar(s, 670, ['Inter', 'Body text', 'List', 'Left'])
    return s.svg('A sketch of planned Plenty Write on a phone: a made-up letter to the council, with the formatting buttons below.')


def office_phone_sheets():
    s = S('office', '9:43')
    s.top(96, title='Stall budget', back=True, actions=('restore', 'share'))
    s.rect(16, 108, 44, 36, 10, SURF2); s.text(38, 131, 'F9', 13, 700, s.T, 'middle')
    s.rect(68, 108, 276, 36, 10, SURF2); s.text(80, 131, '=SUM(F3:F8)', 13.5, 500, s.T)
    rows_ = [('Item', 'January', 'Total'), ('Stall fee', '180.00', '540.00'), ('Produce', '412.50', '1,265.70'), ('Packaging', '64.00', '193.50'),
             ('Fuel', '92.30', '278.65'), ('Signage', '120.00', '120.00'), ('Card reader', '29.00', '87.00'), ('Total', '897.80', '2,484.85')]
    y0 = 156
    for i, (a, b, c) in enumerate(rows_):
        y = y0 + i * 40
        head = i == 0
        s.rect(16, y, 328, 39, 0, '#217C4F' if head else SURF1)
        s.text(24, y + 25, str(i + 2), 11, 400, s.Q)
        w = 700 if head or a == 'Total' else 400
        col = '#FFFFFF' if head else s.T
        s.text(48, y + 25, a, 13.5, w, col)
        s.text(246, y + 25, b, 13.5, w, col, 'end')
        s.text(334, y + 25, c, 13.5, w, col, 'end')
    s.rect(256, y0 + 7 * 40, 88, 39, 0, 'none', ' stroke="#5FD08F" stroke-width="2"')
    chips(s, 492, ['Budget', 'Takings', 'Summary'])
    _sheetbar(s, 670, ['Sum', '$', '%', 'B', 'Sort', '+ Row'])
    return s.svg('A sketch of planned Plenty Sheets on a phone: a made-up market stall budget with a total.')


def office_phone_slides():
    s = S('office', '9:44')
    s.top(96, title='Spring menu', back=True, actions=('restore', 'share'))
    s.rect(16, 110, 328, 184, 14, '#FFFFFF')
    s.text(34, 150, 'Spring menu', 24, 700, '#B85410')
    s.text(34, 172, 'New dishes from 1 March', 12.5, 400, '#5B6678')
    for i, t in enumerate(['Three new plates', 'Two come off the menu', 'Tasting night for staff']):
        s.text(34, 204 + i * 22, '•  ' + t, 13.5, 400, '#13233F')
    for i, t in enumerate(['Spring menu', 'In season', 'New plates']):
        x = 16 + i * 86
        s.rect(x, 310, 78, 46, 8, '#FFFFFF', ' stroke="%s" stroke-width="%s"' % ('#F08A3C' if i == 0 else '#FFFFFF', 2.5 if i == 0 else 0))
        s.text(x + 8, 326, t, 8.5, 600, '#13233F')
        s.text(x + 39, 374, str(i + 1), 11, 400, s.Q, 'middle')
    s.card(16, 392, 328, 92, r=18)
    s.text(32, 418, 'Notes', 12, 400, s.Q)
    para(s, 32, 442, ['Start with the tasting night date,', 'then hand to Sam for prices.'], 13.5, s.T, 20)
    _sheetbar(s, 624, ['Edit words', 'Picture', '+ Slide'])
    s.rect(16, 670, 110, 34, 10, '#F08A3C'); s.icon('play', 28, 678, 18, '#000000'); s.text(80, 692, 'Present', 12.5, 600, '#000000', 'middle')
    return s.svg('A sketch of planned Plenty Slides on a phone: a made-up spring menu, the slides in order, and notes.')


def office_phone_pdf():
    s = S('office', '9:45')
    s.top(96, title='Lease agreement', back=True, actions=('search', 'share'))
    s.text(16, 118, 'Page 1 of 3 · 1 highlight · 1 note', 12.5, 400, s.Q)
    s.rect(16, 132, 328, 470, 6, '#FFFFFF')
    s.text(32, 168, 'Lease agreement', 17, 700, '#13233F')
    para(s, 32, 196, ['This agreement is made on', '30 December 2026 between the owner', 'of the premises and the tenant', 'named below, for the shop at', '12 Example Street, Canberra.'], 13.5, '#13233F', 21)
    s.rect(30, 304, 300, 44, 3, '#FBE68A')
    para(s, 32, 320, ['The term is two years from 1 February', '2027, with an option to renew.'], 13.5, '#13233F', 21)
    para(s, 32, 378, ['The tenant keeps the premises clean', 'and in good repair.'], 13.5, '#13233F', 21)
    s.rect(32, 430, 296, 52, 10, 'none', ' stroke="#2A7886" stroke-width="2" stroke-dasharray="6 5"')
    s.text(180, 461, 'Tap to sign here', 14, 600, '#2A7886', 'middle')
    _sheetbar(s, 624, ['Highlight', 'Note', 'Sign'])
    _sheetbar(s, 670, ['Fill in', 'Edit the words', 'Pages'])
    return s.svg('A sketch of planned Plenty PDF on a phone: a made-up lease with a highlight and a place to sign.')


def office_phone_save():
    s = S('office', '9:46')
    s.top(96, title='Council letter', back=True, actions=('restore', 'share'))
    s.rect(16, 132, 328, 300, 6, '#FFFFFF')
    s.rect(0, 0, W, H, 0, '#000000A6')
    s.add('<path d="M0 330a28 28 0 0 1 28-28H332a28 28 0 0 1 28 28V760H0z" fill="%s"/>' % SURF1)
    s.rect(156, 314, 48, 5, 2.5, '#FFFFFF40')
    s.text(20, 358, 'Save document', 22, 700, s.T)
    s.text(20, 388, 'Name', 12.5, 400, s.Q)
    s.rect(20, 398, 320, 44, 12, SURF2); s.text(34, 425, 'Letter to the council', 14.5, 400, s.T)
    opts = [('Plenty Connect', 'Kept in Plenty Office and on your own server.', True), ('This phone only', 'Not synced and not backed up by Plenty.', False),
            ('Export a copy', 'PDF, .docx or .odt, to send to someone.', False)]
    for i, (t, sub, on) in enumerate(opts):
        y = 458 + i * 70
        s.rect(20, y, 320, 60, 14, s.tint(22) if on else SURF2)
        s.add('<circle cx="42" cy="%s" r="8" fill="none" stroke="%s" stroke-width="2"/>' % (y + 30, s.acc if on else '#FFFFFF'))
        if on: s.add('<circle cx="42" cy="%s" r="4" fill="%s"/>' % (y + 30, s.acc))
        s.text(62, y + 26, t, 14.5, 600, s.T); s.text(62, y + 45, sub, 12, 400, s.Q)
    s.rect(20, 678, 320, 50, 25, s.acc); s.text(180, 709, 'Save', 16, 700, s.on_acc, 'middle')
    return s.svg('A sketch of planned saving on a phone: Plenty Connect is picked already, with "This phone only" and "Export a copy" as the other choices.')


def create_phone_home():
    s = S('create', '9:41')
    s.top(104, title='Home', actions=('search', 'gear'))
    for i, (n, ic_) in enumerate([('Edit a photo', 'image'), ('New picture', 'plus'), ('Import photos', 'download'), ('From Connect', 'cloud')]):
        x = 16 + (i % 2) * 168; y = 120 + (i // 2) * 64
        s.card(x, y, 160, 56, r=18)
        s.rect(x + 12, y + 12, 32, 32, 9, s.acc); s.icon(ic_, x + 18, y + 18, 20, '#1A0E08', 2.2)
        s.text(x + 54, y + 34, n, 14, 600, s.T)
    s.text(16, 272, 'RECENT', 12, 700, s.Q, ls='0.6')
    pics = [('Market poster.psd', ('#3B4E6B', '#F4C86A', '#2E4A3A')), ('Shop front.jpg', ('#7FA3BA', '#F5B82E', '#1E2A33')),
            ('Menu cover.png', ('#F3E0D2', '#B85410', '#1E2A33')), ('Logo draft.psd', ('#2A7886', '#5EEAD4', '#1E2A33'))]
    for i, (n, (sky, sun, hill)) in enumerate(pics):
        x = 16 + (i % 2) * 168; y = 284 + (i // 2) * 134
        s.card(x, y, 160, 126, r=18)
        s.add('<clipPath id="pc%d"><rect x="%s" y="%s" width="144" height="84" rx="12"/></clipPath>' % (i, x + 8, y + 8))
        s.add('<g clip-path="url(#pc%d)"><rect x="%s" y="%s" width="144" height="84" fill="%s"/><circle cx="%s" cy="%s" r="16" fill="%s"/><path d="M%s %sl44-34 24 18 22-16 54 32z" fill="%s"/></g>' % (
            i, x + 8, y + 8, sky, x + 122, y + 32, sun, x + 8, y + 92, hill))
        s.text(x + 12, y + 112, n, 13, 600, s.T)
    s.icon('sync', 16, 560, 16, s.Q); s.text(38, 573, 'Synced 2 minutes ago · 86 pictures', 12.5, 400, s.Q)
    s.fab()
    s.tabs([('Home', 'home'), ('Projects', 'folder'), ('Shared', 'people'), ('Starred', 'star')], 0)
    return s.svg('A sketch of the planned Plenty Create home on a phone, with made-up pictures.')


def photo_editor_phone():
    s = S('photo-editor', '9:47')
    s.top(96, title='Market poster', actions=())
    s.icon('restore', 214, 50, 24, '#FFFFFF')
    s.rect(258, 50, 80, 34, 17, s.acc); s.text(298, 72, 'Save', 14, 700, s.on_acc, 'middle')
    s.add('<clipPath id="pe"><rect x="16" y="112" width="328" height="300" rx="18"/></clipPath>')
    s.add('<g clip-path="url(#pe)"><rect x="16" y="112" width="328" height="300" fill="#3B4E6B"/><rect x="16" y="112" width="328" height="150" fill="#E59A5C" opacity=".55"/>'
          '<circle cx="290" cy="190" r="30" fill="#FBE3A6"/><path d="M16 330l90-80 60 44 60-50 118 86V412H16z" fill="#2E4A3A"/>'
          '<rect x="40" y="300" width="70" height="56" fill="#C8662A"/><path d="M34 302l41-30 41 30z" fill="#E59A5C"/>'
          '<rect x="140" y="292" width="84" height="64" fill="#2A7886"/><path d="M132 294l50-34 50 34z" fill="#5EEAD4"/>'
          '<rect x="250" y="304" width="70" height="52" fill="#8E3F86"/><path d="M244 306l41-28 41 28z" fill="#E7A6DE"/></g>')
    s.text(36, 396, 'Spring Market', 22, 700, '#FFFFFF')
    chips(s, 432, ['Brightness', 'Contrast', 'Warmth'])
    s.text(20, 508, 'Brightness', 13, 400, s.T); s.text(340, 508, '+12', 13, 400, s.Q, 'end')
    s.rect(20, 520, 320, 5, 2.5, SURF3); s.rect(20, 520, 196, 5, 2.5, s.acc); s.add('<circle cx="216" cy="522.5" r="9" fill="#FFFFFF"/>')
    s.icon('sync', 16, 556, 15, s.Q); s.text(36, 568, 'Kept on this phone · synced with Plenty Connect', 12, 400, s.Q)
    s.tabs([('Crop', 'crop'), ('Adjust', 'adjust'), ('Draw', 'edit'), ('Text', 'text'), ('Layers', 'layers')], 1)
    return s.svg('A sketch of planned Plenty Photo Editor on a phone: a made-up market poster, with brightness being adjusted.')


def office_save_desktop():
    """Saving on a computer (sketch 05): the home, dimmed, with the save window over it."""
    svg = office_home()
    box = ['<rect width="%d" height="%d" fill="#000000B8"/>' % (DW, DH),
           '<rect x="220" y="70" width="520" height="420" rx="22" fill="#1C1D21"/>', _kind(244, 92, 30, 'doc'), _dt(286, 113, 'Save document', 17, 700),
           _dt(244, 146, 'Name', 11, 400, '#C9CDD4'), '<rect x="244" y="154" width="472" height="34" rx="10" fill="#2A2C33"/>', _dt(256, 176, 'Letter to the council', 12.5)]
    opts = [('Plenty Connect', 'Kept in Plenty Office and on your own server. Shows on your other devices.', True),
            ('This computer only', 'You choose the folder. Not synced and not backed up by Plenty.', False),
            ('Export a copy', 'PDF, .docx or .odt, to send to someone.', False)]
    for i, (t, sub, on) in enumerate(opts):
        y = 222 + i * 52
        box += ['<rect x="244" y="%s" width="472" height="44" rx="12" fill="%s"/>' % (y, '#24384A' if on else '#2A2C33'),
                '<circle cx="264" cy="%s" r="7" fill="none" stroke="%s" stroke-width="2"/>' % (y + 22, '#7CC8F8' if on else '#FFFFFF')]
        if on: box.append('<circle cx="264" cy="%s" r="3.5" fill="#7CC8F8"/>' % (y + 22))
        box += [_dt(282, y + 19, t, 12, 700), _dt(282, y + 34, sub, 10, 400, '#C9CDD4')]
    box += [_dt(244, 396, 'Folder', 11, 400, '#C9CDD4'), '<rect x="244" y="404" width="230" height="32" rx="10" fill="#2A2C33"/>', _dt(256, 425, 'Plenty Office › Documents', 11.5),
            _dt(486, 396, 'Kind of file', 11, 400, '#C9CDD4'), '<rect x="486" y="404" width="230" height="32" rx="10" fill="#2A2C33"/>', _dt(498, 425, 'OpenDocument (.odt)', 11.5),
            '<rect x="568" y="448" width="70" height="30" rx="15" fill="#7CC8F8"/>', _dt(603, 468, 'Save', 12, 700, '#000000', 'middle'), _dt(676, 468, 'Cancel', 12, 600, '#FFFFFF', 'middle')]
    svg = svg.replace('</svg>', ''.join(box) + '</svg>')
    return re.sub(r'aria-label="[^"]*"', 'aria-label="%s"' % e('A sketch of planned saving on a computer: Plenty Connect is picked already, with "This computer only" and "Export a copy" as the other choices.'), svg, count=1)


# ------------------------------------------------------------------ a phone running GrapheneOS (Privacy Tools, 2 January 2027)
# Drawn from the settings as GrapheneOS shows them, in its plain black look, with made-up people. No GrapheneOS logo.
def _g_head(s, title, back=True):
    if back: s.icon('back', 16, 54, 24, '#FFFFFF')
    s.text(56 if back else 20, 74, title, 22, 500, '#FFFFFF')


def _g_row(s, y, title, sub=None, on=None, h=None):
    h = h or (68 if sub else 52)
    s.text(20, y + (26 if sub else 31), title, 15.5, 400, '#FFFFFF')
    if sub: s.text(20, y + 48, sub, 12.5, 400, '#A8ADB4')
    if on is not None:
        s.rect(292, y + h / 2 - 14, 48, 28, 14, '#8AB4F8' if on else '#3A3D42')
        s.add('<circle cx="%s" cy="%s" r="10" fill="%s"/>' % (326 if on else 306, y + h / 2, '#0B2A5C' if on else '#9A9EA5'))
    return y + h


def _g_radio(s, y, title, sub, on=False):
    s.add('<circle cx="32" cy="%s" r="9" fill="none" stroke="%s" stroke-width="2"/>' % (y + 20, '#8AB4F8' if on else '#A8ADB4'))
    if on: s.add('<circle cx="32" cy="%s" r="4.5" fill="#8AB4F8"/>' % (y + 20))
    s.text(56, y + 25, title, 15, 400, '#FFFFFF')
    yy = y + 46
    for l in sub:
        s.text(56, yy, l, 12.5, 400, '#A8ADB4'); yy += 18
    return yy + 14


def graphene_usb():
    s = S('grapheneos', '10:24')
    s.rect(0, 0, W, H, 0, '#000000'); s.status()
    _g_head(s, 'USB-C port')
    y = 112
    for t, sub, on in [('Off', ['Turns off the USB-C port.'], False), ('Charging-only', ['Turns off everything but charging.'], False),
                       ('Charging-only when locked', ['Only charges while the phone is locked,', 'and works as normal once it\'s unlocked.'], True),
                       ('Charging-only when locked, except', ['before first unlock'], False), ('On', ['Adds no limits.'], False)]:
        y = _g_radio(s, y, t, sub, on)
    return s.svg('A drawing of the USB-C port setting on a phone running GrapheneOS, with "Charging-only when locked" picked.')


def graphene_install():
    s = S('grapheneos', '10:24')
    s.rect(0, 0, W, H, 0, '#000000'); s.status()
    s.rect(24, 250, 312, 236, 28, '#1F2124')
    s.rect(160, 274, 40, 40, 12, '#F4B942'); s.icon('sun', 168, 282, 24, '#1A1204')
    s.text(180, 340, 'Super Torch', 18, 600, '#FFFFFF', 'middle')
    s.text(180, 366, 'Do you want to install this app?', 14, 400, '#C9CDD4', 'middle')
    s.rect(44, 384, 20, 20, 4, 'none', ' stroke="#A8ADB4" stroke-width="2"')
    s.text(76, 399, 'Allow Network permission', 14.5, 400, '#FFFFFF')
    s.text(210, 458, 'Cancel', 14.5, 600, '#8AB4F8', 'middle'); s.text(290, 458, 'Install', 14.5, 600, '#8AB4F8', 'middle')
    s.text(180, 540, 'Leave the box empty, and the app', 13.5, 400, '#A8ADB4', 'middle')
    s.text(180, 560, 'can\'t use the internet at all.', 13.5, 400, '#A8ADB4', 'middle')
    return s.svg('A drawing of installing a made-up torch app on GrapheneOS: the "Allow Network permission" box is left empty.')


def graphene_scopes():
    s = S('grapheneos', '10:24')
    s.rect(0, 0, W, H, 0, '#000000'); s.status()
    _g_head(s, 'Contact Scopes')
    s.rect(16, 104, 328, 64, 18, '#1F2124')
    s.text(32, 130, 'Chatterbox', 15.5, 600, '#FFFFFF'); s.text(32, 152, 'Thinks it can see all your contacts', 12.5, 400, '#A8ADB4')
    s.text(20, 204, 'It can see', 13, 600, '#8AB4F8')
    y = 216
    for n, sub in [('Mum', 'One contact'), ('Netball team', 'A label · 12 contacts')]:
        s.add('<circle cx="40" cy="%s" r="18" fill="#3A3D42"/>' % (y + 26)); s.text(40, y + 31, n[0], 14, 600, '#FFFFFF', 'middle')
        s.text(72, y + 22, n, 15.5, 400, '#FFFFFF'); s.text(72, y + 42, sub, 12.5, 400, '#A8ADB4'); y += 64
    s.rect(20, y + 10, 120, 40, 20, 'none', ' stroke="#8AB4F8" stroke-width="1.5"'); s.icon('plus', 34, y + 18, 22, '#8AB4F8'); s.text(92, y + 35, 'Add', 14, 600, '#8AB4F8', 'middle')
    s.text(20, y + 96, 'Everyone else stays hidden. The app', 13.5, 400, '#A8ADB4')
    s.text(20, y + 116, 'just sees a short contacts list.', 13.5, 400, '#A8ADB4')
    return s.svg('A drawing of Contact Scopes on GrapheneOS: a made-up chat app can see only Mum and the netball team.')


def graphene_duress():
    s = S('grapheneos', '10:24')
    s.rect(0, 0, W, H, 0, '#000000'); s.status()
    _g_head(s, 'Duress password')
    s.rect(16, 112, 328, 56, 18, '#1F2124'); s.icon('plus', 32, 128, 24, '#8AB4F8'); s.text(68, 146, 'Add duress PIN and password', 15, 500, '#FFFFFF')
    para(s, 20, 210, ['A duress PIN can be typed instead of', 'your real PIN, anywhere it asks for it.'], 14, '#C9CDD4', 22)
    para(s, 20, 272, ['Typing it wipes the phone at once:', 'everything on it is gone for good,', 'and eSIMs are deleted too.'], 14, '#C9CDD4', 22)
    s.rect(16, 360, 328, 86, 18, '#3A1F1F')
    para(s, 32, 390, ['It can\'t be undone. Know the law', 'where you are before you use it.'], 13.5, '#FFD7D2', 20)
    return s.svg('A drawing of the duress PIN setting on GrapheneOS, with a warning that it wipes the phone for good.')


DESKTOP = {'office/home': office_home, 'create/home': create_home, 'office/save': office_save_desktop}
PHONE_SKETCHES = {'office/phone-home': office_phone_home, 'office/phone-write': office_phone_write, 'office/phone-sheets': office_phone_sheets,
                  'office/phone-slides': office_phone_slides, 'office/phone-pdf': office_phone_pdf, 'office/phone-save': office_phone_save,
                  'create/phone-home': create_phone_home, 'create/phone-photo-editor': photo_editor_phone,
                  'grapheneos/usb': graphene_usb, 'grapheneos/install': graphene_install, 'grapheneos/scopes': graphene_scopes, 'grapheneos/duress': graphene_duress}


# the app pages' pictures: public/img/drawn/<folder>/<n>.svg, one for each entry in tools/shots.json
APP_SCREENS = {
    'talk': [talk_1, talk_2, talk_3, talk_4, talk_5],
    'phone': [phone_1, phone_2, phone_3, phone_4, phone_5],
    'messages': [messages_1, messages_2, messages_3, messages_4, messages_5],
    'contacts': [contacts_1, contacts_2, contacts_3, contacts_4, contacts_5],
    'connect': [connect_1, connect_2, connect_3, connect_4, connect_5],
    'calendar': [calendar_1, calendar_2, calendar_3, calendar_4, calendar_5],
    'bookmarks': [bookmarks_1, bookmarks_2, bookmarks_3, bookmarks_4],
    'budget': [budget_1, budget_2, budget_3, budget_4],
    'calculator': [calculator_1, calculator_2, calculator_3, calculator_4],
    'camera': [camera_1, camera_2, camera_3],
    'clock': [clock_1, clock_2, clock_3, clock_4],
    'code-scanner': [code_scanner_1, code_scanner_2, code_scanner_3, code_scanner_4],
    'files': [files_1, files_2, files_3, files_4],
    'find': [find_1, find_2, find_3],
    'gallery': [gallery_1, gallery_2, gallery_3, gallery_4],
    'health': [health_1, health_2, health_3],
    'mail': [mail_1, mail_2, mail_3, mail_4],
    'maps': [maps_1, maps_2, maps_3, maps_4],
    'music': [music_1, music_2, music_3],
    'news': [news_1, news_2, news_3],
    'notes': [notes_1, notes_2, notes_3, notes_4],
    'plants': [plants_1, plants_2, plants_3],
    'price-tracker': [price_tracker_1, price_tracker_2, price_tracker_3],
    'recipes': [lambda: recipes_tonight(), recipes_2, lambda: recipes_cook(), recipes_4],
    'refuel': [refuel_1, refuel_2, refuel_3, refuel_4],
    'to-do': [lambda: todo_today(), todo_sticky, todo_planner, todo_today_light],
    'voice-recorder': [voice_recorder_1, voice_recorder_2, voice_recorder_3],
    'wallet': [wallet_1, wallet_2, wallet_3],
    'warranty': [warranty_1, warranty_2, warranty_3, warranty_4],
    'weather': [weather_1_svg, weather_2, weather_3],
    'little-joey': [little_joey_1, little_joey_2, little_joey_3, little_joey_4],
    'browser': [browser_1, browser_2, browser_3],
    'watch': [watch_1, watch_2, watch_3, watch_4],
}


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, fn in SCREENS.items():
        open(os.path.join(OUT, name + '.svg'), 'w', encoding='utf-8').write(fn())
    n = len(SCREENS)
    for slug, fns in APP_SCREENS.items():
        os.makedirs(os.path.join(OUT, slug), exist_ok=True)
        for i, fn in enumerate(fns, 1):
            open(os.path.join(OUT, slug, '%d.svg' % i), 'w', encoding='utf-8').write(fn())
            n += 1
    for name, fn in list(DESKTOP.items()) + list(PHONE_SKETCHES.items()):
        os.makedirs(os.path.join(OUT, os.path.dirname(name)), exist_ok=True)
        open(os.path.join(OUT, name + '.svg'), 'w', encoding='utf-8').write(fn())
        n += 1
    print('drew', n, 'pictures into', os.path.normpath(OUT))
