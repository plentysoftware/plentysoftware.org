/* plentysoftware.org: the one script. Look and accessibility choices (kept on this device only, never sent anywhere),
   the menu, the larger picture view, the feature pop-ups, the app, help and docs searches, and the F-Droid links.
   It is loaded in the <head> so the saved theme is set before the page is drawn; the rest waits for the page. */
(function(){
"use strict";
var d=document,root=d.documentElement,store={};
try{store=window.localStorage}catch(e){}
function get(k){try{return store.getItem("plenty-"+k)}catch(e){return null}}
function put(k,v){try{v==null?store.removeItem("plenty-"+k):store.setItem("plenty-"+k,v)}catch(e){}}
var sysLight=false; /* dark first; set to matchMedia("(prefers-color-scheme: light)").matches to follow the device instead */
var prefs={theme:get("theme")||(sysLight?"light":"dark"),size:get("size")||"standard",contrast:get("contrast"),motion:get("motion"),links:get("links"),lines:get("lines")};
/* ?static shows everything at once with no motion, and ?theme=light picks a theme for this visit (for pictures and checks) */
root.classList.add("js"); /* pieces only start hidden, to slide in, when this script is running */
if(get("topnote")==="google-2027")root.classList.add("topnote-off"); /* the top notice, once hidden on this device */
var qs=location.search||"";
/* an old link written the one-page way (plentysoftware.org/#/apps/talk) goes to the page itself */
var oh=location.hash.match(/^#(\/[a-z0-9\/-]*)$/);if(oh)location.replace(oh[1].replace(/\/?$/,"/"));
if(qs.indexOf("static")>=0)root.classList.add("static");
var tm=qs.match(/theme=(dark|black|light)/);if(tm)prefs.theme=tm[1];
function apply(){
  root.dataset.theme=prefs.theme;root.dataset.size=prefs.size;
  ["contrast","motion","links","lines"].forEach(function(k){if(prefs[k])root.dataset[k]=prefs[k];else delete root.dataset[k]});
  d.querySelectorAll("[data-set]").forEach(function(b){var p=b.dataset.set.split(":");b.setAttribute("aria-pressed",String(prefs[p[0]]===p[1]))});
  d.querySelectorAll("[data-toggle]").forEach(function(c){var p=c.dataset.toggle.split(":");c.checked=prefs[p[0]]===p[1]});
}
apply();
function ready(){
apply();
var lb=d.getElementById("lb"),lbset=[],lbi=0;
function lbshow(i){lbi=i;var b=lbset[i],s=d.getElementById("lbshot"),im=b.querySelector("img");
  s.removeAttribute("srcset");s.src=im.getAttribute("src");if(im.getAttribute("srcset"))s.setAttribute("srcset",im.getAttribute("srcset"));s.alt=b.dataset.note;
  s.parentNode.className="dev"+(b.classList.contains("real")?" real":"");
  d.getElementById("lbcap").textContent=b.dataset.cap+" ("+(i+1)+" of "+lbset.length+")";d.getElementById("lbnote").textContent=b.dataset.note;
  lb.querySelectorAll("[data-lb='-1'],[data-lb='1']").forEach(function(x){x.hidden=lbset.length<2})}
d.addEventListener("click",function(e){
  var tn=e.target.closest("[data-dismiss='topnote']");if(tn){put("topnote","google-2027");root.classList.add("topnote-off")}
  var b=e.target.closest("[data-set]");if(b){var p=b.dataset.set.split(":");prefs[p[0]]=p[1];put(p[0],p[1]);apply();}
  var o=e.target.closest("[data-open]");if(o){if(o.tagName==="A")e.preventDefault();var t=d.getElementById(o.dataset.open);var open=!t.classList.contains("open");t.classList.toggle("open",open);
    d.querySelectorAll("[data-open='"+o.dataset.open+"'][aria-expanded]").forEach(function(x){x.setAttribute("aria-expanded",String(open))});if(open){var f=t.querySelector("button,a,input");f&&f.focus()}}
  var r=e.target.closest("[data-reset]");if(r){["theme","size","contrast","motion","links","lines"].forEach(function(k){put(k,null)});prefs={theme:sysLight?"light":"dark",size:"standard"};apply()}
  var g=e.target.closest("button[data-shot]");if(g&&lb){lbset=[].slice.call(g.closest(".shots").querySelectorAll("button[data-shot]"));lbshow(lbset.indexOf(g));lb.showModal()}
  var n=e.target.closest("[data-lb]");if(n&&lb){var st=+n.dataset.lb;if(st)lbshow((lbi+st+lbset.length)%lbset.length);else lb.close()}
  if(lb&&(e.target===lb||(e.target.parentNode===lb&&e.target.tagName==="DIV")))lb.close();
  var dg=e.target.closest("[data-dialog]");if(dg){var dl=d.getElementById(dg.dataset.dialog);if(dl&&dl.showModal){dl.showModal();var bd=dl.querySelector(".fdlg-body");if(bd)bd.scrollTop=0}}
  var cl=e.target.closest("[data-close]");if(cl){cl.closest("dialog").close()}
  if(e.target.tagName==="DIALOG"&&e.target.classList.contains("fdlg"))e.target.close(); /* a tap on the backdrop */
  var cp=e.target.closest("[data-copy]");if(cp){var inp=d.getElementById(cp.dataset.copy),msg=d.getElementById("copied");
    var done=function(ok){if(msg)msg.textContent=ok?"Copied. Paste it into your news app as a new feed.":"Select the address and copy it."};
    inp.select();if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(inp.value).then(function(){done(true)},function(){done(false)})}else{try{done(d.execCommand("copy"))}catch(x){done(false)}}}
  var f=e.target.closest("[data-filter]");if(f){var v=f.dataset.filter;f.parentNode.querySelectorAll("button").forEach(function(x){x.setAttribute("aria-pressed",String(x===f))});d.querySelectorAll("[data-cat]").forEach(function(c){c.hidden=!(v==="all"||c.dataset.cat===v)})}
});
d.addEventListener("change",function(e){var c=e.target.closest("[data-toggle]");if(c){var p=c.dataset.toggle.split(":");prefs[p[0]]=c.checked?p[1]:null;put(p[0],prefs[p[0]]);apply()}});
d.addEventListener("keydown",function(e){if(lb&&lb.open&&(e.key==="ArrowLeft"||e.key==="ArrowRight")){lbshow((lbi+(e.key==="ArrowLeft"?-1:1)+lbset.length)%lbset.length)}
  if(e.key==="Escape"){d.querySelectorAll(".panel.open,.drawer.open").forEach(function(p){p.classList.remove("open");d.querySelectorAll("[data-open='"+p.id+"'][aria-expanded]").forEach(function(x){x.setAttribute("aria-expanded","false")})})}});
/* F-Droid: Android phones get the link that opens F-Droid */
/* Plenty Connect's storage calculator: without JavaScript the table above it is all there is */
var sc=d.getElementById("storage-calc");if(sc){sc.hidden=false;var calc=function(){var n=function(id,lo,hi,def){var v=parseInt(d.getElementById(id).value,10);return isNaN(v)?def:Math.min(hi,Math.max(lo,v))};
  var gb=1+n("calc-people",1,50,4)*n("calc-years",1,30,3)*8.6*(1+31*n("calc-months",1,36,3))/1000;gb=gb<10?Math.ceil(gb*2)/2:Math.ceil(gb);
  d.getElementById("calc-result").textContent=gb+" GB"};sc.addEventListener("input",calc);calc()}
if(/Android/i.test(navigator.userAgent))d.querySelectorAll("a[data-fdroid]").forEach(function(a){a.href=a.dataset.fdroid});
/* app search */
var q=d.getElementById("appsearch");
if(q)q.addEventListener("input",function(){var v=q.value.trim().toLowerCase(),n=0;d.querySelectorAll("#route-apps .filters button").forEach(function(x){x.setAttribute("aria-pressed",String(x.dataset.filter==="all"))});
  d.querySelectorAll("#route-apps .acard").forEach(function(t){t.hidden=!!v&&(t.textContent+" "+(t.dataset.k||"")).toLowerCase().indexOf(v)<0;if(!t.hidden)n++});
  d.querySelectorAll("#route-apps [data-cat]").forEach(function(c){c.hidden=!c.querySelector(".acard:not([hidden])")});d.getElementById("appnone").hidden=n>0});
/* help search */
var hq=d.getElementById("helpsearch");
if(hq)hq.addEventListener("input",function(){var v=hq.value.trim().toLowerCase(),n=0;
  d.querySelectorAll("#route-help .qa details").forEach(function(t){t.hidden=!!v&&t.textContent.toLowerCase().indexOf(v)<0;if(!t.hidden)n++});
  d.querySelectorAll("#route-help .qa-group").forEach(function(c){if(c.querySelector(".qa"))c.hidden=!c.querySelector("details:not([hidden])")});d.getElementById("helpnone").hidden=n>0});
/* docs search: the words of every doc come in /docs/search-index.js, a file of this site's own, and are searched here in the browser */
var ds=d.getElementById("docsearch"),dr=d.getElementById("docresults");
if(ds)ds.addEventListener("input",function(){
  var docs=window.PLENTY_DOCS||[],v=ds.value.trim();dr.textContent="";if(v.length<2)return;var lv=v.toLowerCase(),n=0;
  docs.forEach(function(o){var i=o.x.toLowerCase().indexOf(lv);if(i<0||n>9)return;n++;
    var a=d.createElement("a");a.href=o.r;var b=d.createElement("b");b.textContent=o.t;var s=d.createElement("span");
    var pre=o.x.slice(Math.max(0,i-60),i),hit=o.x.slice(i,i+v.length),post=o.x.slice(i+v.length,i+v.length+80);
    s.append((i>60?"…":"")+pre);var m=d.createElement("mark");m.textContent=hit;s.append(m,post+"…");a.append(b,s);dr.append(a)});
  if(!n){var p=d.createElement("p");p.className="quiet";p.textContent="Nothing found for “"+v+"”. Try fewer words.";dr.append(p)}
});
/* the not-found page: "Were you looking for…?", from the words in the address asked for, matched against every page's
   title, address and other names (the hidden #nfall list, written by build_site.py). Nothing is sent anywhere. */
var nfall=d.getElementById("nfall"),nfl=d.getElementById("nflist");
if(nfall&&nfl){
  var asked=location.pathname+" "+location.hash;try{asked=decodeURIComponent(asked)}catch(x){}
  var ask=asked.toLowerCase().replace(/\.html?$/,"").split(/[^a-z0-9]+/).filter(function(w){return w.length>1&&["www","html","index","plenty","org","plentysoftware","the","and","app","apps","page","no","not","such","of","to","in","on","my","is","it","for","you","your","with","this","that"].indexOf(w)<0});
  var joined=[];for(var j=0;j+1<ask.length;j++)joined.push(ask[j]+" "+ask[j+1]);
  function near(a,b){if(Math.abs(a.length-b.length)>2)return 9;var p=[],i,k;for(k=0;k<=b.length;k++)p[k]=k;
    for(i=1;i<=a.length;i++){var c=[i];for(k=1;k<=b.length;k++)c[k]=Math.min(p[k]+1,c[k-1]+1,p[k-1]+(a[i-1]===b[k-1]?0:1));p=c}return p[b.length]}
  var scored=[];
  nfall.querySelectorAll("a").forEach(function(a,idx){
    var text=" "+a.dataset.k+" ",keys=a.dataset.k.split(" "),s=0;
    joined.forEach(function(w){if(text.indexOf(" "+w+" ")>=0)s+=4});
    ask.forEach(function(w){var best=0;keys.forEach(function(k){if(!k)return;var v=0;
      if(k===w)v=3;else if(w.length>2&&(k.indexOf(w)===0||w.indexOf(k)===0)&&k.length>2)v=2;else if(w.length>3&&near(w,k)<=(w.length>6?2:1))v=1.5;if(v>best)best=v});s+=best});
    if(s>0)scored.push({a:a,s:s-idx/1e4})});
  scored.sort(function(x,y){return y.s-x.s});
  /* only the close ones: at least half as good a match as the best */
  if(scored.length)scored=scored.filter(function(x){return x.s>=scored[0].s/2});
  scored.slice(0,4).forEach(function(x){var li=d.createElement("li"),a=d.createElement("a");a.href=x.a.getAttribute("href");
    var b=d.createElement("b");b.textContent=x.a.textContent;var sp=d.createElement("span");sp.textContent="plentysoftware.org"+x.a.getAttribute("href");
    a.append(b,sp);li.append(a);nfl.append(li)});
  if(scored.length)d.getElementById("nfsugg").hidden=false;
}
/* pieces slide in as they come into view, unless motion is reduced */
var io=("IntersectionObserver" in window)&&!root.classList.contains("static")?new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add("in");io.unobserve(e.target)}})},{rootMargin:"0px 0px -8% 0px"}):null;
d.querySelectorAll(".reveal").forEach(function(r){if(io)io.observe(r);else r.classList.add("in")});
/* Your day on the home page: a time, or Earlier and Later, shows that time's panel */
function day(i){var w=d.querySelector(".yday");if(!w)return;var n=w.querySelectorAll("[data-daypanel]").length;i=(i+n)%n;
w.querySelectorAll("[data-daypanel]").forEach(function(p){p.classList.toggle("on",+p.dataset.daypanel===i)});
w.querySelectorAll("[data-day]").forEach(function(b){b.setAttribute("aria-pressed",String(+b.dataset.day===i))})}
d.addEventListener("click",function(e){
var t=e.target.closest("[data-day]");if(t)day(+t.dataset.day);
var s=e.target.closest("[data-daystep]");if(s){day(+s.closest("[data-daypanel]").dataset.daypanel+(+s.dataset.daystep));
var nb=d.querySelector(".ypanel.on [data-daystep='"+s.dataset.daystep+"']");if(nb)nb.focus({preventScroll:true})}
});
/* a link to a place on the page (such as the install card) opens any folded answer it sits in */
function place(){var h=location.hash.slice(1);if(!h)return;var el;try{el=d.getElementById(decodeURIComponent(h))}catch(x){}if(el){var dt=el.closest("details");if(dt)dt.open=true}}
window.addEventListener("hashchange",place);place();
if(qs.indexOf("popup")>=0){var pg=d.querySelector("dialog.fdlg");if(pg)pg.showModal()}
}
if(d.readyState==="loading")d.addEventListener("DOMContentLoaded",ready);else ready();
})();
