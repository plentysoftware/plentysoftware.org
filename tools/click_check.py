#!/usr/bin/env python3
"""Finds links and buttons that can't be pressed, on every built page, at each width and in each theme.

    python3 tools/click_check.py [public] [WIDTHS…]        (default widths: 1920 1440 1024 768 390 320)

How: the same way as overflow_check.py. A small check page opens the built pages in frames at the full window width,
and headless Firefox opens it, a few pages at a time, once per width and theme. Each page is checked with every folded
answer open, then in each feature pop-up, then (on the first page of a batch) in the menu drawer and the look panel.
Rules, for every link, button, folded answer's opener and form field that can be seen:
  (6) covered: scrolled to the middle of the window, the thing found under its middle is something else (another box
      drawn over it, the way the hero once sat over the Help and Docs section links);
  (7) switched off by mistake: pointer-events none on it or above it, with no disabled or aria-disabled to say so;
  (8) faded by mistake: drawn at less than half strength (opacity) with no disabled or aria-disabled to say so;
  (9) too small to press: smaller than 24 by 24 px (WCAG 2.2, 2.5.8), unless it's a link inside a line of words;
 (10) buttons on top of each other: two buttons, chips or tabs that overlap;
 (11) a link to a place on the page (#name) with nothing of that name on the page;
 (13) a drawn phone (.dev) cut off: part of it is past the edge of a box above it that hides what overflows (a
      sideways-scrolling strip may hide it to the side, never at the top or bottom);
 (14) things drawn on top of each other: the words of one block over the words or box of another, or two boxes (cards,
      chips, buttons, pictures) overlapping, where neither holds the other. Only the part of each that can be seen counts
      (a box that hides what overflows cuts it). Layering that's meant, like the fan of phones, is marked in the page
      with data-layer on the element or a box around it, and is left alone;
 (12) a sub-menu (.subnav) outside the page's hero, where a strip of the hero would show above it and the hero could be
      drawn over it. Its links are checked by (6) at every width, like every other link.
Exit code 1 if anything is found, or if a page couldn't be checked.
"""
import functools, http.server, json, os, re, shutil, subprocess, sys, tempfile, threading, time

args = sys.argv[1:]
ROOT = os.path.abspath(args.pop(0) if args and not args[0].isdigit() else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public'))
widths = [int(w) for w in args] or [1920, 1440, 1024, 768, 390, 320]
THEMES = os.environ.get('THEMES', 'dark light').split()
BATCH = 12
pages = []
for d, _, files in os.walk(ROOT):
    for name in files:
        if name.endswith('.html'):
            rel = '/' + os.path.relpath(os.path.join(d, name), ROOT)
            pages.append(rel[:-len('index.html')] if rel.endswith('/index.html') else rel)
pages.sort()
if os.environ.get('ONLY'):  # for looking at a few pages by hand
    pages = [p for p in pages if any(o in p for o in os.environ['ONLY'].split(','))]

CHECK = r'''
function run(win,route,first){
var d=win.document,root=d.documentElement,out=[],seen={},gcs=win.getComputedStyle.bind(win);
root.classList.add("static");
function path(el){var p=[];while(el&&el.nodeType===1&&p.length<4){var c=(typeof el.className==="string"&&el.className)?"."+el.className.trim().split(/\s+/).slice(0,2).join("."):(el.id?"#"+el.id:"");p.unshift(el.tagName.toLowerCase()+c);el=el.parentElement}return p.join(">")}
function add(where,rule,el,txt,by){var k=where+"|"+rule+"|"+path(el)+"|"+txt;if(seen[k])return;seen[k]=1;out.push({route:where,rule:rule,el:path(el),text:(txt||"").replace(/\s+/g," ").trim().slice(0,70),by:by||""})}
function label(el){return (el.getAttribute("aria-label")||el.textContent||el.value||el.getAttribute("placeholder")||"").trim()}
function off(el){return el.disabled||el.getAttribute("aria-disabled")==="true"||!!el.closest("[aria-disabled=true],[inert]")}
var SEL="a[href],button,summary,input:not([type=hidden]),select,textarea,[role=button],[role=tab]";
var SKIP=".skip,.sr,.marquee,.track";  /* the skip link shows only when it has the keyboard; the moving strip isn't for pressing */
function shown(el){if(el.closest(SKIP))return false;if(el.checkVisibility&&!el.checkVisibility({visibilityProperty:true}))return false;
  var r=el.getBoundingClientRect();return r.width>0&&r.height>0}
function hitOK(el,h){if(!h)return false;if(h===el||el.contains(h))return true;
  if(h.tagName==="LABEL"&&(h.contains(el)||(h.htmlFor&&h.htmlFor===el.id)))return true;
  return false}

/* (14) overlaps */
function vis(el,r){var a=el.parentElement,x={l:r.left,t:r.top,r:r.right,b:r.bottom};
  while(a&&a!==d.documentElement){var c=gcs(a);if(c.overflowX!=="visible"||c.overflowY!=="visible"){var b=a.getBoundingClientRect();
    if(c.overflowX!=="visible"){x.l=Math.max(x.l,b.left);x.r=Math.min(x.r,b.right)}if(c.overflowY!=="visible"){x.t=Math.max(x.t,b.top);x.b=Math.min(x.b,b.bottom)}}
    a=a.parentElement}
  return x.r-x.l>1&&x.b-x.t>1?x:null}
function boxy(el,c){if(c.display==="inline"||c.display==="contents")return false;
  var bg=c.backgroundColor!=="rgba(0, 0, 0, 0)"&&c.backgroundColor!=="transparent",bi=c.backgroundImage!=="none",bd=parseFloat(c.borderTopWidth)>0&&c.borderTopStyle!=="none"&&parseFloat(c.borderLeftWidth)>0;
  return bg||bd||bi||/^(IMG|SVG|VIDEO|CANVAS)$/i.test(el.tagName)}
function overlaps(where,scope){
  var items=[],sx=win.scrollX,sy=win.scrollY;
  scope.querySelectorAll("*").forEach(function(el){
    if(el.closest("svg")&&el.tagName.toLowerCase()!=="svg")return;
    if(el.closest(SKIP+",[data-layer],script,style,head,dialog:not([open]),.drawer:not(.open),.panel:not(.open)"))return;
    if(el.parentElement&&el.parentElement.closest(".dev"))return;   /* inside a drawn phone: a picture, often tilted, not page layout */
    var c=gcs(el);if(c.display==="none"||c.visibility==="hidden"||parseFloat(c.opacity)===0)return;
    if(el.checkVisibility&&!el.checkVisibility({opacityProperty:true,visibilityProperty:true}))return;
    var own="";for(var n=el.firstChild;n;n=n.nextSibling)if(n.nodeType===3)own+=n.nodeValue;
    var rs=[],kind=null,PILLS=".chip,.kicker,.badge,.newpill,.pill";
    if(el.matches(PILLS)&&c.display!=="inline"){var pb=el.getBoundingClientRect();if(pb.width>2&&pb.height>2){rs=[pb];kind="box"}}
    else if(own.trim()){var rg=d.createRange();for(var n2=el.firstChild;n2;n2=n2.nextSibling)if(n2.nodeType===3&&n2.nodeValue.trim()){rg.selectNodeContents(n2);[].forEach.call(rg.getClientRects(),function(q){if(q.width>0.5&&q.height>0.5)rs.push(q)})}kind="words"}
    if(!rs.length&&boxy(el,c)){var b=el.getBoundingClientRect();if(b.width>2&&b.height>2){rs=[b];kind="box"}}
    if(!rs.length)return;
    /* words are measured inside their block's own box: a big font's letter box reaches past its line, but the letters don't */
    if(kind==="words"){var blk=el;while(blk&&/^(inline|contents)$/.test(gcs(blk).display))blk=blk.parentElement;
      if(blk){var bb=blk.getBoundingClientRect();rs=rs.map(function(q){return{left:q.left,right:q.right,top:Math.max(q.top,bb.top),bottom:Math.min(q.bottom,bb.bottom)}}).filter(function(q){return q.bottom-q.top>1})}
      if(!rs.length)return}
    var fx=c.position==="fixed"||c.position==="sticky"||!!el.closest(".nav");
    rs.forEach(function(q){var v=vis(el,q);if(v)items.push({el:el,k:kind,l:v.l+sx,t:v.t+sy,r:v.r+sx,b:v.b+sy,fixed:fx})})});
  items.sort(function(a,b){return a.t-b.t});
  /* (15) */
  var PILL=".chip,.kicker,.badge,.newpill,.tag-pill,.pill";
  items.forEach(function(A){if(A.k!=="box"||!A.el.matches(PILL))return;
    items.forEach(function(B){if(B.k!=="words"||B.fixed!==A.fixed||A.el.contains(B.el)||B.el.contains(A.el)||B.el.closest(PILL))return;
      var ox=Math.min(A.r,B.r)-Math.max(A.l,B.l);if(ox<=4)return;
      var gap=B.t>=A.b-2?B.t-A.b:A.t>=B.b-2?A.t-B.b:null;
      if(gap!==null&&gap<6&&gap>-2)add(where,"too close",A.el,(A.el.textContent||"").trim().slice(0,30)+" / "+path(B.el)+" "+(B.el.textContent||"").trim().slice(0,30),Math.round(gap)+"px")})});
  for(var i=0;i<items.length;i++){var A=items[i];
    for(var j=i+1;j<items.length;j++){var B=items[j];if(B.t>=A.b-2)break;
      if(A.fixed!==B.fixed)continue;   /* the floating menu and sticky bars are meant to pass over the page */
      if(A.el.contains(B.el)||B.el.contains(A.el))continue;
      var ox=Math.min(A.r,B.r)-Math.max(A.l,B.l),oy=Math.min(A.b,B.b)-Math.max(A.t,B.t);
      if(ox>2&&oy>(A.k==="words"&&B.k==="words"?3:2)&&(A.k==="words"||B.k==="words"||Math.min(ox,oy)>4))
        add(where,A.k==="words"&&B.k==="words"?"words over words":A.k==="box"&&B.k==="box"?"boxes overlap":"words over a box",A.el,((A.el.textContent||"").trim().slice(0,30))+" / "+path(B.el)+" "+((B.el.textContent||"").trim().slice(0,30)),Math.round(ox)+"x"+Math.round(oy)+(win.CHECKDBG?" "+[A.l,A.t,A.r,A.b,B.l,B.t,B.r,B.b].map(Math.round).join(","):""))}}
}
function check(where,scope){
  var els=[].filter.call(scope.querySelectorAll(SEL),shown),btns=[];
  var live=[];
  els.forEach(function(el){
    if(off(el))return;
    var txt=label(el);
    /* (7) and (8) */
    var a=el,op=1,pe=false;while(a&&a.nodeType===1){var c=gcs(a);op*=parseFloat(c.opacity);if(a===el&&c.pointerEvents==="none")pe=true;a=a.parentElement}
    if(gcs(el).pointerEvents==="none")pe=true;
    if(pe){add(where,"switched off by mistake",el,txt);return}
    if(op<0.5){add(where,"faded by mistake",el,txt,Math.round(op*100)+"%");return}
    /* (9) */
    var r=el.getBoundingClientRect(),lab=el.closest("label");if(lab&&/INPUT|SELECT|TEXTAREA/.test(el.tagName))r=lab.getBoundingClientRect();  /* the words around a field are part of what you press */
    var inline=el.tagName==="A"&&gcs(el).display==="inline";
    if(!inline&&(r.width<24||r.height<24))add(where,"too small to press",el,txt,Math.round(r.width)+"x"+Math.round(r.height));
    live.push([el,txt]);
    if(!inline&&(el.tagName==="BUTTON"||el.matches(".btn,.chip,[role=tab]")))btns.push([el,{left:r.left+win.scrollX,right:r.right+win.scrollX,top:r.top+win.scrollY,bottom:r.bottom+win.scrollY}]);
  });
  live.forEach(function(p){var el=p[0],txt=p[1];
    /* (6) */
    el.scrollIntoView({block:"center",inline:"nearest",behavior:"instant"});
    var rs=el.getClientRects(),rr=rs[0];for(var i=0;i<rs.length;i++)if(rs[i].width*rs[i].height>rr.width*rr.height)rr=rs[i];
    var x=rr.left+rr.width/2,y=rr.top+rr.height/2,vw=root.clientWidth,vh=win.innerHeight;
    if(x<0||y<0||x>vw||y>vh)return;  /* a strip that scrolls sideways, still off to one side */
    var h=d.elementFromPoint(x,y);
    if(!hitOK(el,h)){
      /* only count it if it's covered at a second point too, a little in from the left */
      var h2=d.elementFromPoint(Math.min(rr.left+Math.min(12,rr.width/4),vw-1),y);
      if(!hitOK(el,h2))add(where,"covered",el,txt,h?path(h):"nothing")}
  });
  win.scrollTo(0,0);
  /* (10) */
  for(var i=0;i<btns.length;i++)for(var j=i+1;j<btns.length;j++){var A=btns[i],B=btns[j];if(A[0].contains(B[0])||B[0].contains(A[0]))continue;
    var ox=Math.min(A[1].right,B[1].right)-Math.max(A[1].left,B[1].left),oy=Math.min(A[1].bottom,B[1].bottom)-Math.max(A[1].top,B[1].top);
    if(ox>1&&oy>1)add(where,"buttons on top of each other",A[0],label(A[0])+" / "+label(B[0]),Math.round(ox)+"x"+Math.round(oy))}
  /* (11) */
  scope.querySelectorAll("a[href^='#']").forEach(function(a){var id=decodeURIComponent(a.getAttribute("href").slice(1));
    if(id&&!d.getElementById(id)&&!d.getElementsByName(id).length)add(where,"link to a missing place",a,label(a),"#"+id)});
}
d.querySelectorAll(".reveal").forEach(function(r){r.classList.add("in")});
d.querySelectorAll("details").forEach(function(x){x.open=true});
/* (12) */
d.querySelectorAll(".subnav").forEach(function(sn){var hero=d.querySelector("main .hero,main .apphero");
  if(hero&&!hero.contains(sn))add(route,"sub-menu outside the hero",sn,sn.textContent);
  if(!sn.querySelectorAll("a[href]").length)add(route,"sub-menu with no links",sn,"")});
check(route,d.body);
win.scrollTo(0,0);overlaps(route,d.body);
/* (13) */
d.querySelectorAll("main .dev").forEach(function(dv){if(!shown(dv)&&!dv.closest(".track,.marquee"))return;if(dv.closest(".track,.marquee"))return;
  var r=dv.getBoundingClientRect(),a=dv.parentElement;
  while(a&&a!==d.body){var c=gcs(a),ox=c.overflowX,oy=c.overflowY,b=a.getBoundingClientRect();
    var cutY=oy!=="visible"&&oy!=="auto"&&oy!=="scroll"?Math.max(b.top-r.top,r.bottom-b.bottom):0;
    var cutX=ox!=="visible"&&ox!=="auto"&&ox!=="scroll"?Math.max(b.left-r.left,r.right-b.right):0;
    if(cutY>1||cutX>1){add(route,"phone cut off",dv,(dv.querySelector("img")||{}).alt||"",Math.round(Math.max(cutX,cutY))+"px by "+path(a));break}
    a=a.parentElement}});
d.querySelectorAll("dialog.fdlg").forEach(function(g){g.showModal();check(route+" (pop-up)",g);overlaps(route+" (pop-up)",g);g.close()});
if(first){["drawer","lookpanel"].forEach(function(id){var p=d.getElementById(id);if(!p)return;p.classList.add("open");check(route+" ("+id+")",p);p.classList.remove("open")})}
return {found:out,width:root.clientWidth,theme:root.dataset.theme};
}
window.addEventListener("load",function(){
  var res=[],frames=document.querySelectorAll("iframe");
  for(var i=0;i<frames.length;i++){var f=frames[i],r;
    try{r=run(f.contentWindow,f.dataset.page,i===0)}catch(e){r={found:[],error:String(e)}}
    r.page=f.dataset.page;res.push(r)}
  var x=new XMLHttpRequest();x.open("POST","/__found",false);x.setRequestHeader("Content-Type","text/plain");
  try{x.send(JSON.stringify(res))}catch(e){}
});
'''

got = []


class Handler(http.server.SimpleHTTPRequestHandler):
    batch = []
    theme = 'dark'

    def do_GET(self):
        if self.path.startswith('/__check'):
            frames = ''.join('<iframe data-page="%s" src="%s?static&theme=%s"></iframe>' % (p, p, Handler.theme) for p in Handler.batch)
            body = ('<!DOCTYPE html><html><head><meta charset="utf-8"><style>html,body{margin:0}iframe{display:block;border:0;width:100vw;height:900px}</style>'
                    '</head><body>%s<script>%s</script></body></html>' % (frames, CHECK)).encode()
            self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(body))); self.end_headers()
            self.wfile.write(body)
        else:
            super().do_GET()

    def do_POST(self):
        got.extend(json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0)))))
        self.send_response(200); self.end_headers(); self.wfile.write(b'ok')

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def log_message(self, *a):
        pass


def hot():
    try:
        m = re.search(r'Tctl:\s*\+([\d.]+)', subprocess.run(['sensors'], capture_output=True, text=True).stdout)
        return bool(m) and float(m.group(1)) >= 70
    except OSError:
        return False


srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Handler, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
profile = tempfile.mkdtemp(prefix='click-firefox-')
shot = os.path.join(profile, 'shot.png')
total = 0
problems = []
for theme in THEMES:
    for w in widths:
        found = []
        checked = 0
        for i in range(0, len(pages), BATCH):
            while hot():
                time.sleep(30)
            Handler.batch, Handler.theme = pages[i:i + BATCH], theme
            del got[:]
            subprocess.run(['firefox', '--headless', '--no-remote', '--profile', profile, '--window-size', '%d,1000' % w, '--screenshot', shot,
                            'http://127.0.0.1:%d/__check' % srv.server_address[1]], capture_output=True, timeout=600)
            for r in got:
                if r.get('error'):
                    problems.append('%s, width %d: %s could not be checked (%s)' % (theme, w, r['page'], r['error']))
                elif abs(r['width'] - w) > 20:
                    problems.append('%s, width %d: %s was checked at %d px' % (theme, w, r['page'], r['width']))
                else:
                    checked += 1
                    found += [dict(f, page=r['page']) for f in r['found']]
            missing = set(Handler.batch) - {r['page'] for r in got}
            problems += ['%s, width %d: no result for %s' % (theme, w, p) for p in sorted(missing)]
        print('%s, width %d: %d of %d pages checked, %d found' % (theme, w, checked, len(pages), len(found)))
        for f in found[:int(os.environ.get('SHOW', '60'))]:
            print('   %-30s %-28s %-10s %s  | %s' % (f['route'][:30], f['rule'], f['by'], f['el'][-70:], f['text'][:50]))
        total += len(found)
shutil.rmtree(profile, ignore_errors=True)
for p in problems:
    print('::error::' + p)
print('TOTAL', total)
sys.exit(1 if total or problems else 0)
