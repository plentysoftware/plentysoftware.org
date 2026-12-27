"""Checks the site's colour pairs (tools/site.css's tokens, in all three themes, and every app-coloured card) reach 4.5 to 1.

    python3 tools/contrast.py ../plenty-fdroid

Run it after changing a colour in site.css (and change the same token here). Exit code 1 if any pair is below 4.5."""
import json
def rgb(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
def mix(a,pa,b): a,b=rgb(a) if isinstance(a,str) else a, rgb(b) if isinstance(b,str) else b; return tuple(a[i]*pa+b[i]*(1-pa) for i in range(3))
def lum(c):
    c=rgb(c) if isinstance(c,str) else c
    f=lambda v:(v/255/12.92) if v/255<=0.03928 else ((v/255+0.055)/1.055)**2.4
    return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])
def cr(a,b): la,lb=lum(a),lum(b); return (max(la,lb)+.05)/(min(la,lb)+.05)
T={'dark':dict(page='#0F1724',s1='#1B2433',s2='#232E40',s3='#2D394D',text='#F2F5F9',quiet='#A3ABB7',ta='#3DD184',info='#4DA3FF',warn='#F5C451',later='#CDB4FF',danger='#FF6B6B',tint=.30),
   'black':dict(page='#000000',s1='#161618',s2='#1F2023',s3='#2B2C30',text='#F2F5F9',quiet='#A0A3A8',ta='#3DD184',info='#4DA3FF',warn='#F5C451',later='#CDB4FF',danger='#FF6B6B',tint=.30),
   'light':dict(page='#F4F6F9',s1='#FFFFFF',s2='#FFFFFF',s3='#E6EBF1',text='#13233F',quiet='#515C6E',ta='#12693B',info='#1F6FD1',infochip='#195CB0',warn='#7A4F00',later='#55279F',danger='#B3261E',tint=.13)}
import os, runpy, sys
FD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'plenty-fdroid')
A = runpy.run_path(os.path.join(FD, 'tools', 'apps.py'))['APPS']
# the apps in development have their cards too (content.py DEVELOPING)
A = A + [dict(slug=s, colour=c['colour']) for s, c in runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'content.py'))['DEVELOPING'].items()]
bad=0
for n,t in T.items():
    P=[('quiet/page',t['quiet'],t['page']),('quiet/s1',t['quiet'],t['s1']),('quiet/s2',t['quiet'],t['s2']),('quiet/s3 (.fp)',t['quiet'],t['s3']),
       ('accent text/page',t['ta'],t['page']),('accent text/s1',t['ta'],t['s1']),('accent/band',t['ta'],mix(t['s1'],.7,t['page'])),
       ('chip ok',t['ta'],mix('#2FBF71',.17,t['s1'])),('chip info',t.get('infochip',t['info']),mix(t['info'],.12,t['s1'])),('chip warn',t['warn'],mix(t['warn'],.17,t['s1'])),
       ('chip later',t['later'],mix('#B58CFF',.18,t['s1'])),('info link/s1',t['info'],t['s1']),('on-accent/accent','#04130B','#2FBF71'),('text/s3 chip',t['text'],t['s3']),
       ('filter pressed',t['page'],t['text']),('infocard text',t['text'],mix(t['info'],.10,t['s1'])),('quiet on dg-acc',t['quiet'],mix('#2FBF71',.12,t['s2'])),
       ('quiet on dg-gold',t['quiet'],mix('#F5C451',.09,t['s2'])),('quiet on dg-info',t['quiet'],mix(t['info'],.12,t['s2'])),('danger/s1',t['danger'],t['s1']),
       ('icotile gold',t['warn'],mix('#F5C451',.18,t['s1'])),('term accent/s2',t['ta'],t['s2'] if n!='light' else t['s3']),('term info/s2',t.get('infochip',t['info']),t['s2'] if n!='light' else t['s3']),('quiet/term',t['quiet'],t['s2'] if n!='light' else t['s3'])]
    sub=mix(t['s1'],.5,t['page']); in2=t['s2'] if n!='light' else t['s3']
    P+=[('dev banner white/red','#FFFFFF','#B3261E'),('sub-nav link',mix(t['text'],.82,sub),sub),('sub-nav current',t['page'],t['text']),
        ('available now/tile',t['ta'],in2),('coming soon/tile',t['quiet'],in2),('look name/tile',t['text'],in2),('meet small/tile',t['quiet'],in2),
        ('standout words/s1',t['quiet'],t['s1']),('pop-up group/s1',t['ta'],t['s1']),('pop-up card words',t['quiet'],in2),('feed address',t['text'],t['s3']),
        ('urgent link/s1',t['ta'],t['s1']),('chip warn Beta',t['warn'],mix(t['warn'],.17,t['s1'])),('chip In development','#FFFFFF','#B3261E'),
        ('not-found title',t['text'],t['s1']),('not-found address',t['quiet'],t['s1'])]
    for a in A:
        bg=mix(a['colour'],t['tint'],t['s1'])
        P.append(('acard quiet '+a['slug'],t['quiet'],bg)); P.append(('acard tagline '+a['slug'],mix(t['text'],.74,bg),bg)); P.append(('acard dot/accent '+a['slug'],t['text'],bg))
    for k,fg,bg in P:
        r=cr(fg,bg)
        if r<4.5: bad+=1; print(n,k,'%.2f'%r)
print('below 4.5:',bad)
sys.exit(1 if bad else 0)
