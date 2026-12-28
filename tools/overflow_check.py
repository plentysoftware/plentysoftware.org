#!/usr/bin/env python3
"""Finds words that run past their box, on every built page, at each width.

    python3 tools/overflow_check.py [public] [WIDTHS…]        (default widths: 1440 1024 768 390 360)

How: a small check page opens the built pages in frames at the full window width, measures each one, and posts what it
found to a listener on this computer (127.0.0.1 only). Headless Firefox opens the check page, a few pages at a time,
once per width. Needs Firefox. One Firefox at a time; where `sensors` exists it waits while the processor is at 70 C or more.
Rules: (1) anything wider than the page; (2) text whose line runs past the nearest box around it (a card, chip, button,
or a container that clips); (3) diagram labels that run past the box they sit in; (4) boxes whose content is wider than
they are and can't scroll; (5) short values that break onto a second line: a fact's value (unless it's marked as a
phrase, class w), a chip of 30 letters or fewer, or an app card's version line. Every folded answer is opened, and each feature pop-up is opened and measured too.
Exit code 1 if anything is found, or if a page couldn't be measured.
"""
import functools, http.server, json, os, re, shutil, subprocess, sys, tempfile, threading, time

args = sys.argv[1:]
ROOT = os.path.abspath(args.pop(0) if args and not args[0].isdigit() else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public'))
widths = [int(w) for w in args] or [1440, 1024, 768, 390, 360]
BATCH = 12
pages = []
for d, _, files in os.walk(ROOT):
    for name in files:
        if name.endswith('.html'):
            rel = '/' + os.path.relpath(os.path.join(d, name), ROOT)
            pages.append(rel[:-len('index.html')] if rel.endswith('/index.html') else rel)
pages.sort()

# the measuring, run inside each page
MEASURE = r'''
function run(win,route,first){
var d=win.document,root=d.documentElement,out=[],seen={},getComputedStyle=win.getComputedStyle.bind(win),NodeFilter=win.NodeFilter;
root.classList.add("static");
function path(el){var p=[];while(el&&el.nodeType===1&&p.length<4){var c=(typeof el.className==="string"&&el.className)?"."+el.className.trim().split(/\s+/).slice(0,2).join("."):"";p.unshift(el.tagName.toLowerCase()+c);el=el.parentElement}return p.join(">")}
function add(route,rule,el,txt,by){var k=rule+"|"+path(el)+"|"+txt;if(seen[route+k])return;seen[route+k]=1;out.push({route:route,rule:rule,el:path(el),text:txt.slice(0,70),by:Math.round(by)})}
var OKCLIP=".marquee,.sr,.skip,.fan,.track,.lb";
function measure(route,scope){
  var W=root.clientWidth;
  scope.querySelectorAll("*").forEach(function(el){
    if(el.closest("svg")&&el.tagName!=="svg")return;
    var cs=getComputedStyle(el);if(cs.display==="none"||cs.visibility==="hidden")return;
    var r=el.getBoundingClientRect();if(!r.width&&!r.height)return;
    /* (1) wider than the page, unless something above it clips or scrolls */
    if(r.right>W+1||r.left<-1){var a=el.parentElement,clipped=false;while(a&&a!==d.body){var o=getComputedStyle(a).overflowX;if(o!=="visible"){clipped=true;break}a=a.parentElement}
      if(!clipped&&!el.closest(OKCLIP)&&cs.position!=="fixed")add(route,"wider than the page",el,(el.textContent||"").trim(),Math.max(r.right-W,-r.left))}
    /* (4) content wider than its box, and it can't scroll */
    if((cs.overflowX==="hidden"||cs.overflowX==="clip")&&el.scrollWidth>el.clientWidth+1&&!el.closest(OKCLIP)&&!el.matches(".hero,.apphero,.b,.acard,.cta,.dev,.shot,.spot-vis,.statrow,.diagram,body,.fdlg")){
      /* decorative glows don't count: only flag when a child with words sticks out */
      var kid=[].some.call(el.querySelectorAll("*"),function(c){if(!c.textContent.trim()||c.children.length)return false;var cr=c.getBoundingClientRect();return cr.width&&cr.right>r.right+1});
      if(kid)add(route,"content cut off",el,(el.textContent||"").trim(),el.scrollWidth-el.clientWidth)}
  });
  /* (2) text past its box */
  var tw=d.createTreeWalker(scope,NodeFilter.SHOW_TEXT),n,rg=d.createRange();
  while((n=tw.nextNode())){
    if(!n.nodeValue.trim())continue;var pe=n.parentElement;if(!pe||pe.closest("svg,script,style,"+OKCLIP))continue;
    var pcs=getComputedStyle(pe);if(pcs.display==="none"||pcs.visibility==="hidden")continue;
    rg.selectNodeContents(n);var rects=rg.getClientRects();if(!rects.length)continue;
    var a=pe,box=null,scrolls=false;
    while(a&&a!==d.body){var c=getComputedStyle(a);
      if(c.overflowX==="auto"||c.overflowX==="scroll"){scrolls=true;break}
      var hasBox=c.overflowX!=="visible"||(c.backgroundColor!=="rgba(0, 0, 0, 0)"&&c.backgroundColor!=="transparent")||parseFloat(c.borderLeftWidth)>0||parseFloat(c.borderRightWidth)>0;
      if(hasBox&&c.display!=="inline"){box=a;break}a=a.parentElement}
    if(scrolls)continue;
    var br=box?box.getBoundingClientRect():{left:0,right:W,top:-1e9,bottom:1e9};
    for(var i=0;i<rects.length;i++){var t=rects[i];if(!t.width)continue;
      var by=Math.max(t.right-br.right,br.left-t.left,t.right-W);
      var vby=box&&getComputedStyle(box).overflowY!=="visible"?0:Math.max(t.bottom-br.bottom,br.top-t.top);
      if(by>1.5){add(route,"words past their box",box||pe,n.nodeValue.trim(),by);break}
      if(box&&vby>3&&box.clientHeight>0){add(route,"words below their box",box,n.nodeValue.trim(),vby);break}}
  }
  /* (3) diagram labels */
  scope.querySelectorAll("svg text").forEach(function(t){var svg=t.ownerSVGElement;if(!svg.getBoundingClientRect().width)return;
    var tr=t.getBoundingClientRect(),best=null;
    svg.querySelectorAll("rect").forEach(function(rc){var r=rc.getBoundingClientRect();if(tr.left>=r.left-1&&tr.top>=r.top-1&&tr.top<=r.bottom&&tr.left<=r.right&&(!best||r.width*r.height<best.width*best.height))best=r});
    var sr=svg.getBoundingClientRect(),lim=best?best.right-3:sr.right;
    if(tr.right>lim+0.5)add(route,"diagram label past its box",svg.parentElement,t.textContent,tr.right-lim)});
  /* (5) short values on two lines: the middle of each piece of text, grouped into lines */
  scope.querySelectorAll(".facts dd:not(.w),.chip,.acard .v").forEach(function(el){
    var cs=getComputedStyle(el);if(cs.display==="none"||!el.textContent.trim()||!el.getBoundingClientRect().width)return;
    if(!el.matches(".facts dd")&&el.textContent.trim().length>30)return;  /* a long chip is a phrase, and may wrap */
    var fs=parseFloat(cs.fontSize)||16,r2=d.createRange(),mids=[];r2.selectNodeContents(el);
    [].forEach.call(r2.getClientRects(),function(t){if(t.width>=1&&t.height>=fs*0.6)mids.push((t.top+t.bottom)/2)});
    mids.sort(function(a,b){return a-b});var lines=mids.length?1:0;
    for(var i=1;i<mids.length;i++)if(mids[i]-mids[i-1]>fs*0.8)lines++;
    if(lines>1)add(route,"short value on two lines",el,el.textContent.trim(),lines)});
}
d.querySelectorAll(".reveal").forEach(function(r){r.classList.add("in")});
d.querySelectorAll("details").forEach(function(x){x.open=true});
measure(route,d.querySelector("main"));
d.querySelectorAll("dialog.fdlg").forEach(function(g){g.show();measure(route+" (pop-up)",g);g.close()});
if(first){measure("header and footer",d.querySelector("header.nav"));measure("header and footer",d.querySelector("footer"));
  var dr=d.getElementById("drawer");dr.classList.add("open");measure("menu drawer",dr);dr.classList.remove("open")}
return {found:out,width:root.clientWidth,fonts:d.fonts?d.fonts.status:"?",words:d.querySelector("main").textContent.length};
}
window.addEventListener("load",function(){
  var res=[],frames=document.querySelectorAll("iframe");
  for(var i=0;i<frames.length;i++){var f=frames[i],r;
    try{r=run(f.contentWindow,f.dataset.page,FIRST&&i===0)}catch(e){r={found:[],error:String(e)}}
    r.page=f.dataset.page;res.push(r)}
  var x=new XMLHttpRequest();x.open("POST","/__found",false);x.setRequestHeader("Content-Type","text/plain");
  try{x.send(JSON.stringify(res))}catch(e){}
});
'''

got = []


class Handler(http.server.SimpleHTTPRequestHandler):
    batch = []
    first = False

    def do_GET(self):
        if self.path.startswith('/__check'):
            frames = ''.join('<iframe data-page="%s" src="%s?static"></iframe>' % (p, p) for p in Handler.batch)
            body = ('<!DOCTYPE html><html><head><meta charset="utf-8"><style>html,body{margin:0}iframe{display:block;border:0;width:100vw;height:900px}</style>'
                    '</head><body>%s<script>var FIRST=%s;%s</script></body></html>' % (frames, 'true' if Handler.first else 'false', MEASURE)).encode()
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
profile = tempfile.mkdtemp(prefix='overflow-firefox-')
shot = os.path.join(profile, 'shot.png')
total = 0
problems = []
for w in widths:
    found = []
    measured = 0
    for i in range(0, len(pages), BATCH):
        while hot():
            time.sleep(30)
        Handler.batch, Handler.first = pages[i:i + BATCH], i == 0
        del got[:]
        subprocess.run(['firefox', '--headless', '--no-remote', '--profile', profile, '--window-size', '%d,1000' % w, '--screenshot', shot,
                        'http://127.0.0.1:%d/__check' % srv.server_address[1]], capture_output=True, timeout=600)
        for r in got:
            if r.get('error') or not r.get('words'):
                problems.append('width %d: %s could not be measured (%s)' % (w, r['page'], r.get('error', 'empty page')))
            elif abs(r['width'] - w) > 20:
                problems.append('width %d: %s was measured at %d px' % (w, r['page'], r['width']))
            else:
                measured += 1
                found += [dict(f, page=r['page']) for f in r['found']]
        missing = set(Handler.batch) - {r['page'] for r in got}
        problems += ['width %d: no result for %s' % (w, p) for p in sorted(missing)]
    print('width %d: %d of %d pages measured, %d found' % (w, measured, len(pages), len(found)))
    for f in found[:int(os.environ.get('SHOW', '60'))]:
        print('   %-30s %-26s +%dpx  %s  | %s' % (f['route'][:30], f['rule'], f['by'], f['el'][-70:], f['text'][:50]))
    total += len(found)
shutil.rmtree(profile, ignore_errors=True)
for p in problems:
    print('::error::' + p)
print('TOTAL', total)
sys.exit(1 if total or problems else 0)
