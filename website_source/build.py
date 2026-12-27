"""python syllabus/build.py -> one offline app and one printable review list."""
import html, json
from pathlib import Path
import balbharati as B
import random
import upper  # adds Std 6-9
from notes import N as NOTES

here = Path(__file__).parent
chapters = B.build()
for c in chapters:
    c["points"], c["example"] = NOTES[(c["std"], c["name"])]
for c in chapters:
    for it in c["items"]:
        it.pop("check"); it.pop("val")
import re
from collect import T, norm
import hi_notes
HI = dict(zip(T, (here / "hi_phrases.txt").read_text(encoding="utf-8").split("\n")))
def tr(x):
    if not re.search(r"[\u0900-\u0963\u0970-\u097f]", x): return x
    nums = iter(re.findall(r"[0-9०-९]+", x))
    return re.sub("#", lambda _: next(nums), HI[norm(x)])
LESSON = {k: l.split("~") for k, l in zip(NOTES, hi_notes.L)}
hindi = []
for c in chapters:
    name, pts, ex = LESSON[(c["std"], c["name"])]
    hindi.append({**c, "name": name, "points": [B.n(v) for v in pts.split(" | ")], "example": [B.n(v) for v in ex.split(" | ")],
                  "items": [{k: ([tr(o) for o in v] if k == "o" else tr(v)) for k, v in i.items()} for i in c["items"]]})
data = json.dumps({"mr": {"ch": chapters, "missing": B.MISSING}, "hi": {"ch": hindi, "missing": {k: [B.n(v) for v in m] for k, m in hi_notes.MISSING.items()}}}, ensure_ascii=False).replace("</", "<\\/")

import subjects
SUB, nch, nq = subjects.build()
subdata = json.dumps(SUB, ensure_ascii=False).replace("</", "<\\/")

APP = """<!doctype html><html lang="mr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>पढाई साथी · बालभारती इ. ३ ते ९</title><style>
:root{--bg:#fff3d1;--card:#fff;--ink:#2a1a4a;--soft:#574a70;--line:#e6d3a3;--act:#b5135b;--act-d:#800d40;--sun:#ffc53d;--sub:#1d5fd1;--r:22px;--fs:20px}
body.senior{--bg:#eef0f8;--line:#cfd3e6;--r:12px;--fs:18px;--soft:#4a4d6b}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font-family:'Noto Sans Devanagari','Nirmala UI','Mangal',system-ui,sans-serif;font-size:var(--fs);line-height:1.6;overflow-wrap:break-word}
main{max-width:720px;margin:auto;padding:14px 14px 40px}
h1,h2,p,ul,ol{margin:0}h1{font-size:1.45em;line-height:1.5}h2{font-size:1.1em;line-height:1.5;margin:26px 0 10px}
h1:focus{outline:none}
button,summary{font:inherit;color:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent}
button{display:flex;align-items:center;justify-content:center;gap:10px;min-height:56px;width:100%;border:2px solid var(--line);border-bottom-width:5px;border-radius:var(--r);background:var(--card);padding:8px 16px;line-height:1.5;text-align:center}
button:active:not(:disabled){transform:translateY(2px);border-bottom-width:3px}
button:focus-visible,summary:focus-visible{outline:4px solid #0b57d0;outline-offset:2px}
button:disabled{cursor:default}
.go{background:var(--act);border-color:var(--act-d);color:#fff;font-weight:700;margin-top:12px}
.plain{margin-top:12px}
.start{flex-direction:column;gap:0;min-height:68px;font-size:1.1em}.start small{font-weight:500;font-size:max(16px,.75em)}
.back{width:auto;min-height:48px;justify-content:flex-start}
svg{display:block;flex:none}

/* home */
.top{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap}
.langs{display:flex;gap:6px;margin-left:auto}
.langs button{width:auto;min-height:48px;padding:4px 14px;border-radius:999px}
.langs button[aria-pressed=true]{background:var(--ink);border-color:var(--ink);color:#fff}
.hero{display:flex;align-items:flex-end;gap:10px;margin-top:14px}
.hero .diya{width:104px;height:auto}
.bubble{position:relative;background:var(--card);border:2px solid var(--line);border-radius:var(--r);padding:12px 16px;font-weight:700;line-height:1.55;margin-bottom:22px}
.bubble::before{content:'';position:absolute;left:-9px;bottom:14px;width:14px;height:14px;background:var(--card);border:solid var(--line);border-width:0 0 2px 2px;transform:rotate(45deg)}
.senior .hero{align-items:center}.senior .hero .diya{width:64px}.senior .bubble{margin:0;font-weight:600}.senior .bubble::before{bottom:calc(50% - 7px)}
.classes{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
.classes button{min-height:60px;padding:2px 4px;font-size:1.4em;font-weight:700}
.classes button[aria-pressed=true]{background:var(--sun);border-color:var(--ink)}
.tiles{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.tile{flex-direction:column;justify-content:flex-start;gap:4px;padding:12px 8px;border-color:var(--sub);color:var(--sub);font-weight:700}
.tile svg{width:40px;height:40px}.senior .tile{flex-direction:row;text-align:left}.senior .tile svg{width:30px;height:30px}
.tile[aria-pressed=true]{background:var(--sub);color:#fff;border-color:var(--ink)}

/* chapter path */
.tally{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin:26px 0 12px}
.tally h2{margin:0}
.pill{background:var(--card);border:2px solid var(--line);border-radius:999px;padding:2px 14px;font-weight:700;display:flex;align-items:center;gap:6px}
.pill svg{width:20px;height:20px}
.path{list-style:none;padding:0}
.path li{position:relative;padding-bottom:16px;--x:0px}
.path li:nth-child(4n+2),.path li:nth-child(4n){--x:22px}.path li:nth-child(4n+3){--x:44px}
.path .road{position:absolute;left:0;top:36px;width:112px;height:100%;overflow:visible;pointer-events:none}
.road path{fill:none;stroke:var(--sub);stroke-opacity:.35;stroke-width:10;stroke-linecap:round;stroke-dasharray:2 18}
.senior .road path{stroke-width:5;stroke-dasharray:none;stroke-opacity:.25}
.step{position:relative;align-items:flex-start;justify-content:flex-start;gap:10px;border:0;background:none;padding:0;text-align:left;min-height:72px}
.step:active:not(:disabled){border-width:0}
.stone{margin-left:var(--x);width:64px;height:64px;flex:none;border-radius:50%;background:var(--card);border:4px solid var(--sub);border-bottom-width:8px;color:var(--sub);display:flex;align-items:center;justify-content:center;font-weight:700;font-size:1.15em;line-height:1}
.senior .stone{border-radius:16px}
.done .stone{background:var(--sub);color:#fff;border-color:var(--ink)}
.label{flex:1;min-width:0;background:var(--card);border:2px solid var(--line);border-radius:var(--r);padding:8px 12px;min-height:64px}
.label b{display:block;font-weight:600;line-height:1.55}.label small{display:block;color:var(--soft);font-size:.8em}
.next .label{border:3px solid var(--act)}
.next .label em{display:inline-block;font-style:normal;background:var(--act);color:#fff;border-radius:999px;padding:0 12px;font-size:.8em;font-weight:700;margin-bottom:4px}
.stars{display:flex;gap:2px;justify-content:flex-start}.stars svg{width:22px;height:22px}
.later{margin-top:8px}.later summary{min-height:48px;background:var(--card);border:2px dashed var(--line);border-radius:var(--r);padding:10px 16px}
.later ul{list-style:none;padding:0}.later li{background:var(--card);border-radius:var(--r);padding:10px 14px;margin-top:8px;color:var(--soft)}.later small{display:block;font-size:.8em}
footer{margin-top:28px;font-size:.85rem;color:var(--soft);line-height:1.7}

/* lesson, practice, test, result */
.meta{color:var(--soft);font-size:.85em;margin:14px 0 2px}
.points{list-style:none;padding:0}
.points li,.ex{background:var(--card);border-radius:var(--r);padding:14px 16px;margin:10px 0;line-height:1.7}
.points li{border:2px solid var(--line)}
.ex{border-left:8px solid var(--sub);font-size:1.1em}
.bar{height:14px;background:var(--card);border:2px solid var(--line);border-radius:999px;overflow:hidden;margin-top:14px}
.bar i{display:block;height:100%;background:var(--sub);border-radius:999px;transition:width .4s}
.qrow{display:flex;gap:10px;align-items:flex-start;margin:14px 0}
.qrow .diya{width:58px;height:auto;margin-top:8px}
.q{flex:1;min-width:0;background:var(--card);border-radius:var(--r);border-top:8px solid var(--sub);padding:16px;font-size:1.35em;font-weight:700;line-height:1.6}
.answers{display:grid;gap:10px}
.answers button{min-height:68px;font-size:1.15em}
.answers button.ok,.say.ok{background:#d6f4dc;border-color:#1f7a3a;color:#0f4a22}
.answers button.no,.say.no{background:#fff0c2;border-color:#8a6100;color:#553c00}
.answers button.ok{animation:pop .5s}
.answers button.no{animation:nudge .4s}
.answers button:disabled:not(.ok):not(.no){opacity:.7}
.answers button svg{width:28px;height:28px}
.say{margin-top:12px;border:2px solid;border-radius:var(--r);padding:12px 16px;font-weight:700}.say:empty{display:none}
.burst{position:fixed;pointer-events:none;width:26px;height:26px;margin:-13px;animation:fly .8s ease-out forwards;z-index:9}
.cheer{display:flex;flex-direction:column;align-items:center;text-align:center;gap:8px;background:var(--card);border-radius:var(--r);padding:20px 16px;margin-top:8px}
.cheer .diya{width:110px;height:auto}.senior .cheer .diya{width:72px}
.cheer .stars svg{width:56px;height:56px;animation:pop .6s backwards}.cheer .stars svg:nth-child(2){animation-delay:.15s}.cheer .stars svg:nth-child(3){animation-delay:.3s}
.review{background:var(--card);border-radius:var(--r);padding:14px;margin-top:10px}
.review small{color:var(--soft);font-size:.8em}
.review .say{font-weight:500;margin-top:8px}
.flame{transform-origin:60px 58px;animation:flicker 2.4s ease-in-out infinite}
.senior .flame{animation:none}
@keyframes flicker{50%{transform:scale(1.05,.94) rotate(3deg)}}
@keyframes pop{0%{transform:scale(.7)}60%{transform:scale(1.07)}}
@keyframes nudge{30%{transform:translateX(-6px)}70%{transform:translateX(6px)}}
@keyframes fly{to{transform:translate(var(--dx),var(--dy)) rotate(200deg) scale(.3);opacity:0}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}.burst{display:none}}
.junior .meta,.junior footer,.junior small,.junior .label em,.junior .review small{font-size:18px}
[hidden]{display:none!important}
.meter{margin:10px 0}.mt{display:flex;justify-content:space-between;gap:12px;line-height:1.6}.mb{height:12px;border-radius:8px;background:#e4e2ee;overflow:hidden}.mb span{display:block;height:100%;background:#14703f;border-radius:8px}
.nums{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:12px 0}.nums div{background:#fff;border:2px solid #d5d8ea;border-radius:16px;padding:12px;text-align:center}.nums b{display:block;font-size:28px;color:#b5135b}.nums small{display:block;line-height:1.6}
#m.stats,main.stats{max-width:640px;margin:0 auto}
html{scroll-padding-bottom:96px}
button>svg{width:26px;height:26px}
.name{display:flex;flex-direction:column;min-width:0}
.got{display:flex;align-items:center;gap:4px;font-size:16px;font-weight:600}.got svg{width:18px;height:18px}
.tile{align-items:center}.senior .tile .name,.tile .name{align-items:inherit}
.startline{display:flex;align-items:center;gap:8px}.startline svg{width:20px;height:20px}
.stone svg{width:28px;height:28px}
.dock{position:sticky;bottom:0;z-index:2;background:var(--bg);padding:8px 0;margin-top:8px}.dock button{margin:0}
.hear{width:auto;min-height:48px;margin:0 0 10px auto;border-radius:999px}
.answers button.picked{background:var(--ink);border-color:var(--ink);color:#fff;opacity:1}
dialog{border:0;border-radius:var(--r);padding:20px;width:min(92vw,420px);color:var(--ink);background:var(--card)}
dialog::backdrop{background:rgba(42,26,74,.6)}dialog h2{margin:0 0 4px}
.group{margin-bottom:12px}
.group summary{min-height:56px;display:flex;align-items:center;justify-content:space-between;gap:8px;background:var(--card);border:2px solid var(--line);border-radius:var(--r);padding:8px 16px;font-weight:700;list-style:none}
.group summary::-webkit-details-marker{display:none}
.group summary::before{content:'+';width:20px;text-align:center}.group[open] summary::before{content:'-'}
.group summary>span:first-of-type{margin-right:auto}
.group[open] summary{margin-bottom:12px}
@media (max-width:599px){.tile,.senior .tile{flex-direction:row;justify-content:flex-start;text-align:left;gap:8px;padding:8px;min-height:64px}.tile .name{align-items:flex-start}.tile svg,.senior .tile svg{width:30px;height:30px}.tile .got svg{width:18px;height:18px}}
@media (min-width:600px){main{padding:24px 24px 56px}.classes{grid-template-columns:repeat(7,1fr)}.tiles{grid-template-columns:repeat(3,minmax(0,1fr))}.answers{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (min-width:960px){main.home{max-width:1180px;display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:0 40px;align-items:start}.classes{grid-template-columns:repeat(4,1fr)}.home .side .top{justify-content:flex-start}.home .langs{margin-left:0}.home .way .tally{margin-top:0}}
@media (min-width:960px){.classes,.home .classes{grid-template-columns:repeat(7,1fr)}.classes button{min-height:56px}
.home .side{position:sticky;top:0;max-height:100vh;overflow-y:auto;padding:12px 6px}main.home{padding-top:12px}
.home .hero{margin-top:6px}.home .hero .diya{width:64px}.home .hero .bubble{margin-bottom:8px}.home .side h2{margin:10px 0 6px}
.home .tiles{gap:8px}.home .tile{flex-direction:row;justify-content:flex-start;text-align:left;padding:6px 8px;gap:8px}.home .tile .name{align-items:flex-start}.home .tile svg{width:30px;height:30px}.home .tile .got svg{width:18px;height:18px}
.home .side .go,.home .side .plain{margin-top:8px}.home .start{min-height:60px}}
@media (min-width:1600px){:root,body.senior{--fs:25px}main{max-width:980px}main.home{max-width:1600px}.path .road{top:36px}}
</style>
<main id="m"></main><script>
const SUB=__SUB__, ALL=__DATA__, N=s=>String(s).replace(/[0-9]/g,d=>'०१२३४५६७८९'[d]), m=document.getElementById('m');
const saved=k=>{try{return localStorage[k]}catch(e){}};
let sub=saved('psSub')||'math', std=[3,4,5,6,7,8,9].includes(+saved('psStd'))?+saved('psStd'):3, queue, i, score, ch, lang=(()=>{try{return localStorage.psLang==='hi'?'hi':'mr'}catch(e){return 'mr'}})(), DATA=ALL[lang];
const L=(mr,hi)=>lang==='hi'?hi:mr;
function setLang(l){lang=l;DATA=ALL[l];document.documentElement.lang=l;try{localStorage.psLang=l}catch(e){}home()}
const el=(t,txt,cls)=>{const e=document.createElement(t);if(txt!=null)e.textContent=txt;if(cls)e.className=cls;return e};
const mix=a=>{a=[...a];for(let k=a.length-1;k>0;k--){const j=Math.random()*(k+1)|0;[a[k],a[j]]=[a[j],a[k]]}return a};
function btn(txt,fn,cls){const b=el('button',txt,cls);b.type='button';b.onclick=fn;return b}
const box=(cls,...kids)=>{const d=el('div',null,cls);d.append(...kids);return d};

/* drawings: fixed strings only, never lesson text */
function svg(vb,inner,cls){const t=document.createElement('template');t.innerHTML='<svg viewBox="'+vb+'" aria-hidden="true" focusable="false"'+(cls?' class="'+cls+'"':'')+'>'+inner+'</svg>';return t.content.firstChild}
const STAR='M12 2l2.9 6.2 6.8.8-5 4.700 1.3 6.700L12 17l-6 3.400 1.3-6.700-5-4.700 6.800-.8z';
const star=on=>svg('0 0 24 24','<path d="'+STAR+'" fill="'+(on?'#ffc53d':'none')+'" stroke="'+(on?'#8a5a00':'#8d86a3')+'" stroke-width="1.6" stroke-linejoin="round"/>');
const starRow=n=>{const d=box('stars',star(n>0),star(n>1),star(n>2));d.setAttribute('role','img');d.setAttribute('aria-label',L('तारे: ','तारे: ')+N(n)+'/'+N(3));return d};
function diya(mood){
 const eyes=mood==='joy'?'<path d="M40 83q6-8 12 0M68 83q6-8 12 0" fill="none" stroke="#2a1a4a" stroke-width="4" stroke-linecap="round"/>':'<circle cx="46" cy="81" r="5" fill="#2a1a4a"/><circle cx="74" cy="81" r="5" fill="#2a1a4a"/><circle cx="48" cy="79" r="1.7" fill="#fff"/><circle cx="76" cy="79" r="1.7" fill="#fff"/>';
 const mouth=mood==='think'?'<path d="M52 95q8-3 16 0" fill="none" stroke="#2a1a4a" stroke-width="4" stroke-linecap="round"/>':'<path d="M49 91q11 13 22 0z" fill="#2a1a4a" stroke="#2a1a4a" stroke-width="3" stroke-linejoin="round"/>';
 return svg('0 0 120 120','<g class="flame"><path d="M60 4C76 22 82 34 78 45C74 57 66 60 60 60S44 56 42 45C40 32 52 24 60 4Z" fill="#ff8a1f"/><path d="M60 26C69 36 71 43 68 50Q65 56 60 56T52 49C51 42 56 36 60 26Z" fill="#ffd93d"/></g><path d="M8 62Q60 76 112 62C110 94 90 112 60 112S10 94 8 62Z" fill="#c4552b"/><path d="M8 62Q60 76 112 62Q60 52 8 62Z" fill="#8f3417"/><path d="M24 101q36 14 72 0" fill="none" stroke="#ffc53d" stroke-width="4" stroke-linecap="round" stroke-dasharray="1 9"/>'+eyes+mouth+'<circle cx="33" cy="91" r="5" fill="#ff9d8a"/><circle cx="87" cy="91" r="5" fill="#ff9d8a"/>','diya')}
const ICON={math:'<path d="M5 10h12M11 4v12M23 10h12M7 24l8 10M15 24L7 34M23 26h12M23 33h12"/>',
 v:'<path d="M20 36V18M20 24C10 25 5 18 6 8c10-1 15 5 14 16zM20 19c0-9 6-14 14-13 1 9-4 14-14 13z"/>',
 w:'<circle cx="14" cy="12" r="6"/><circle cx="28" cy="15" r="5"/><path d="M4 35c0-8 4-13 10-13s10 5 10 13M25 25c6-2 11 2 11 9"/>',
 x:'<path d="M5 36V10h6v5h6v-5h6v5h6v-5h6v26zM16 36v-8a4 4 0 018 0v8"/>',
 s:'<path d="M15 5h10M17 5v11L7 33c-1 2 0 3 2 3h22c2 0 3-1 2-3L23 16V5M11 27h18"/>',
 c:'<path d="M5 14L20 5l15 9zM9 18v13M16 18v13M24 18v13M31 18v13M5 35h30"/>',
 g:'<circle cx="20" cy="20" r="15"/><path d="M5 20h30M20 5c-10 9-10 21 0 30M20 5c10 9 10 21 0 30"/>',
 m:'<path d="M20 11C15 7 9 7 4 9v24c5-2 11-2 16 2 5-4 11-4 16-2V9c-5-2-11-2-16 2zM20 11v24"/>',
 e:'<path d="M5 34L13 8l8 26M8 26h10M26 34V8M26 21c3-3 10-2 10 6s-7 9-10 6"/>',
 h:'<path d="M27 5l8 8-20 20-10 3 3-10zM22 10l8 8"/>'};
const COLOR={math:'#1d5fd1',v:'#14703f',w:'#a34a06',x:'#8c3326',s:'#14703f',c:'#8c3326',g:'#0a6b7c',m:'#76288c',e:'#3a47a6',h:'#855000'};
Object.assign(ICON,{paper:'<path d="M9 4h16l7 7v25H9zM25 4v7h7M14 19h13M14 26h13"/>',
 cube:'<path d="M20 4l14 8v16l-14 8-14-8V12zM6 12l14 8 14-8M20 20v16"/>',
 pencil:'<path d="M27 5l8 8-20 20-10 3 3-10zM22 10l8 8"/>',
 play:'<path d="M12 7l20 13-20 13z"/>',
 sound:'<path d="M6 15h7l9-8v26l-9-8H6zM28 14c3 3 3 9 0 12M32 9c6 6 6 16 0 22"/>'});
const kind=code=>code==='math'?code:code.slice(-1);
const icon=code=>svg('0 0 40 40','<g fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">'+(ICON[code]||ICON[kind(code)]||ICON.m)+'</g>');
const iconBtn=(name,text,fn,cls)=>{const b=btn(null,fn,cls);b.append(icon(name),el('span',text));return b};
/* read aloud: only offered when the device has its own voice for that language, and only on tap */
const TTS=window.speechSynthesis;
const voice=code=>TTS&&TTS.getVoices().find(v=>v.localService&&v.lang.toLowerCase().startsWith(code));
function speaker(text){const code=({e:'en',m:'mr',h:'hi'})[sub==='math'?'':kind(sub)]||lang;
 const b=iconBtn('sound',L('ऐका','सुनो'),()=>{TTS.cancel();const u=new SpeechSynthesisUtterance(text);u.voice=voice(code);u.lang=u.voice.lang;u.rate=.9;TTS.speak(u)},'hear');
 b.dataset.lang=code;b.hidden=!voice(code);return b}
if(TTS&&TTS.addEventListener)TTS.addEventListener('voiceschanged',()=>m.querySelectorAll('.hear').forEach(b=>b.hidden=!voice(b.dataset.lang)));
const color=()=>document.body.style.setProperty('--sub',COLOR[kind(sub)]||'#1d5fd1');

/* stars stay on this device */
let STARS={};try{STARS=JSON.parse(localStorage.psStars)||{}}catch(e){}
const key=(c,code=sub)=>std+'-'+code+'-'+c.no;
const listFor=code=>code==='math'?DATA.ch.filter(c=>c.std==std):SUB[lang][std].find(b=>b.code==code).ch.filter(c=>c.items);
const sum=(list,code=sub)=>list.reduce((n,c)=>n+(STARS[key(c,code)]||0),0);
const stone=c=>{const s=el('span',c.no?N(c.no):null,'stone');if(!c.no)s.append(icon('pencil'));return s};
function save(c,n){if(n>(STARS[key(c)]||0)){STARS[key(c)]=n;try{localStorage.psStars=JSON.stringify(STARS)}catch(e){}}}
const rate=(ok,n)=>ok>=n*.85?3:ok>=n*.5?2:1;
const praise=n=>[L('सुरुवात झाली! धडा पुन्हा वाचून परत करूया.','शुरुआत हो गई! पाठ पढ़कर फिर करें।'),L('छान प्रयत्न! थोडा अजून सराव करूया.','अच्छी कोशिश! थोड़ा और अभ्यास करें।'),L('खूप छान! मस्त जमलं.','बहुत बढ़िया! अच्छे से आ गया।')][n-1];

/* progress analytics: stays on this device, no names, nothing is sent anywhere */
let STATS={c:{},t:[]};try{const x=JSON.parse(localStorage.psStats);if(x&&x.c&&Array.isArray(x.t))STATS=x}catch(e){}
function record(k,n,r){const a=STATS.c[k]||[0,0,0];STATS.c[k]=[a[0]+n,a[1]+r,a[2]+1]}
function keep(){try{localStorage.psStats=JSON.stringify(STATS)}catch(e){}}
function meter(label,value,p){const d=el('div',null,'meter'),t=el('div',null,'mt'),b=el('div',null,'mb'),f=el('span');f.style.width=p+'%';b.append(f);t.append(el('span',label),el('b',value));d.append(t,b);return d}
const pct=a=>a[0]?Math.round(100*a[1]/a[0]):0;
function stats(){const books=[['math',L('गणित','गणित')],...SUB[lang][std].map(b=>[b.code,b.name])];let all=[0,0,0],done=0,got=0;const rows=[],weak=[];
 for(const [code,name] of books){const t=[0,0];for(const c of listFor(code)){const a=STATS.c[key(c,code)];got+=STARS[key(c,code)]||0;if(!a)continue;done++;t[0]+=a[0];t[1]+=a[1];all[0]+=a[0];all[1]+=a[1];if(pct(a)<85)weak.push({c,code,name,p:pct(a)})}
  if(t[0])rows.push(meter(name,N(pct(t))+'% · '+N(t[0])+L(' प्रश्न',' प्रश्न'),pct(t)))}
 const tiles=el('div',null,'nums');for(const [v,l] of [[N(all[0]),L('सोडवलेले प्रश्न','हल किए प्रश्न')],[N(pct(all))+'%',L('पहिल्याच प्रयत्नात बरोबर','पहली कोशिश में सही')],[N(done),L('सराव केलेले धडे','अभ्यास किए पाठ')],[N(got),L('तारे','तारे')]]){const d=el('div');d.append(el('b',v),el('small',l));tiles.append(d)}
 const out=[btn(L('← मागे','← पीछे'),goBack,'back'),el('h1',L('माझी प्रगती · इयत्ता ','मेरी प्रगति · कक्षा ')+N(std))];
 if(!all[0])out.push(el('p',L('अजून सराव नाही. एक धडा सोडवा, मग इथे प्रगती दिसेल.','अभी अभ्यास नहीं हुआ। एक पाठ हल करें, फिर यहाँ प्रगति दिखेगी।')));
 else{out.push(tiles,el('h2',L('विषयानुसार','विषय के अनुसार')),...rows);
  if(weak.length){out.push(el('h2',L('पुन्हा सराव करा','फिर अभ्यास करें')));for(const w of weak.sort((a,b)=>a.p-b.p).slice(0,3))out.push(btn(w.c.name+' · '+w.name+' · '+N(w.p)+'%',()=>{sub=w.code;lesson(w.c)},'plain'))}
  const tests=STATS.t.filter(x=>x[0]==std).slice(-5).reverse();
  if(tests.length){out.push(el('h2',L('अलीकडच्या चाचण्या','हाल की परीक्षाएँ')));for(const x of tests)out.push(meter((books.find(b=>b[0]==x[1])||['',x[1]])[1],N(x[2])+' / '+N(x[3]),Math.round(100*x[2]/x[3])))}
  out.push(btn(L('प्रगती पुसा','प्रगति मिटाएँ'),()=>{if(confirm(L('या उपकरणावरील सगळी प्रगती पुसायची?','इस उपकरण की सारी प्रगति मिटाएँ?'))){STATS={c:{},t:[]};keep();stats()}},'plain'))}
 out.push(el('p',L('ही माहिती फक्त या उपकरणावर राहते.','यह जानकारी सिर्फ़ इसी उपकरण पर रहती है।'),'meta'));
 screen('stats',...out);focusHead()}
let deep=false,inTest=false;
function screen(name,...kids){inTest=false;if(TTS)TTS.cancel();if(name!=='home'&&!deep){history.pushState(1,'');deep=true}
 document.querySelectorAll('dialog').forEach(d=>d.remove());document.body.className=std<6?'junior':'senior';color();m.className=name;m.replaceChildren(...kids);scrollTo(0,0)}
function focusHead(){const h=m.querySelector('h1');if(h){h.tabIndex=-1;h.focus({preventScroll:true})}}
const pressed=(b,on)=>{b.setAttribute('aria-pressed',on);return b};

function path(list,small,up){const ol=el('ol',null,'path');
 list.forEach((c,k)=>{const got=STARS[key(c)]||0,li=el('li'),b=btn(null,()=>lesson(c),'step');
  const next=!got&&c===up;if(got)li.className='done';if(next)li.className='next';if(c===ch)b.classList.add('here');
  if(k<list.length-1){const at=j=>32+[0,22,44,22][j%4],a=at(k),z=at(k+1);li.append(svg('0 0 112 100','<path vector-effect="non-scaling-stroke" d="M'+a+' 0C'+a+' 50 '+z+' 50 '+z+' 100"/>','road'));li.lastChild.setAttribute('preserveAspectRatio','none')}
  const label=el('span',null,'label');if(next)label.append(el('em',L('इथून सुरू करा','यहाँ से शुरू करो')));
  label.append(el('b',c.name));if(small(c))label.append(el('small',small(c)));label.append(starRow(got));
  b.append(stone(c),label);li.append(b);ol.append(li)});
 return ol}

function chapterList(list,small){const up=list.find(c=>!STARS[key(c)]);
 if(list.length<=10)return[path(list,small,up)];
 const groups=[];for(let k=0;k<list.length;k+=6)groups.push(list.slice(k,k+6));
 if(groups[groups.length-1].length<3){const last=groups.pop();groups[groups.length-1].push(...last)}
 const open=groups.find(g=>g.includes(ch))||groups.find(g=>g.includes(up))||groups[0];
 return groups.map(g=>{const d=el('details',null,'group'),s=el('summary'),got=el('span',null,'pill');
  got.append(star(true),el('span',N(sum(g))+'/'+N(g.length*3)));
  s.append(el('span',L('धडे ','पाठ ')+N(g[0].no||1)+'–'+N(g[g.length-1].no)),got);d.open=g===open;d.append(s,path(g,small,up));return d})}
function home(){
 const books=SUB[lang][std];if(sub!='math'&&!books.some(b=>b.code==sub))sub='math';
 try{localStorage.psStd=std;localStorage.psSub=sub}catch(e){}
 const langs=box('langs');for(const [k,t] of [['mr','मराठी'],['hi','हिन्दी']]){const b=pressed(btn(t,()=>setLang(k)),k==lang);b.lang=k;langs.append(b)}
 const head=box('top',el('h1',L('पढाई साथी','पढ़ाई साथी')),langs);
 const hero=box('hero',diya(std<6?'joy':'hi'),el('p',std<6?L('नमस्कार! आज काय शिकायचं?','नमस्ते! आज क्या सीखें?'):L('नमस्कार! विषय निवडा आणि पुढे चला.','नमस्ते! विषय चुनो और आगे बढ़ो।'),'bubble'));
 const cls=box('classes');for(const s of [3,4,5,6,7,8,9]){const b=pressed(btn(N(s),()=>{std=s;home();m.querySelector('.classes [aria-pressed=true]').focus({preventScroll:true})}),s==std);b.setAttribute('aria-label',L('इयत्ता ','कक्षा ')+N(s));cls.append(b)}
 const tiles=box('tiles');for(const [k,t] of [['math',L('गणित','गणित')],...books.map(b=>[b.code,b.name])]){const b=pressed(btn(null,()=>{const y=scrollY;sub=k;home();scrollTo(0,y);m.querySelector('.tile[aria-pressed=true]').focus({preventScroll:true})},'tile'),k==sub);b.style.setProperty('--sub',COLOR[kind(k)]||'#1d5fd1');const name=el('span',null,'name'),got=el('small',null,'got'),all=listFor(k);got.append(star(true),el('span',N(sum(all,k))+'/'+N(all.length*3)));name.append(el('span',t),got);b.append(icon(k),name);tiles.append(b)}
 const side=box('side',head,hero,el('h2',L('तुमची इयत्ता','तुम्हारी कक्षा')),cls,el('h2',L('विषय','विषय')),tiles);
 const way=box('way');
 let list,later=[],note,small,canTest=true,count='';
 if(sub!='math'){const bk=books.find(b=>b.code==sub);list=bk.ch.filter(c=>c.items);later=bk.ch.filter(c=>!c.items);
  canTest=list.reduce((n,c)=>n+c.items.length,0)>=20;
  count=N(list.filter(c=>c.no).length)+' / '+N(bk.ch.filter(c=>c.no).length)+L(' धडे तयार आहेत',' पाठ तैयार हैं');
  small=()=>'';
  note=L('धडे आणि प्रश्न आमचे स्वतःचे मसुदे आहेत, पुस्तकातून घेतलेले नाहीत. शिक्षक तपासणी बाकी आहे.','पाठ और प्रश्न हमारे अपने मसौदे हैं, किताब से नहीं लिए गए। शिक्षक की जाँच बाकी है।')}
 else{list=DATA.ch.filter(c=>c.std==std);small=c=>L('पाठ्यपुस्तक पान ','पाठ्यपुस्तक पृष्ठ ')+N(c.page);
  note=L('या धड्यांचे प्रश्न अजून नाहीत: ','इन पाठों के प्रश्न अभी नहीं हैं: ')+(DATA.missing[std].join(', ')||L('नाहीत','कोई नहीं'))+L('. प्रश्न आमचे स्वतःचे आहेत, पुस्तकातून घेतलेले नाहीत. शिक्षक तपासणी बाकी आहे.','। प्रश्न हमारे अपने हैं, किताब से नहीं लिए गए। शिक्षक की जाँच बाकी है। पृष्ठ संख्या मराठी पुस्तक की है।')}
 const up=list.find(c=>!STARS[key(c)])||list[0];
 if(up){const b=btn(null,()=>lesson(up),'go start');const line=el('span',null,'startline');line.append(icon('play'),el('span',up.name));b.append(el('small',L('इथून सुरू करा','यहाँ से शुरू करो')),line);hero.after(b)}
 if(canTest)side.append(iconBtn('paper',(sub=='math'?L('इयत्ता ','कक्षा ')+N(std)+L(' चाचणी द्या (२० प्रश्न)',' की परीक्षा दें (२० प्रश्न)'):L('चाचणी द्या (२० प्रश्न)','परीक्षा दें (२० प्रश्न)')),test,'plain'));
 side.append(iconBtn('paper',L('📊 माझी प्रगती','📊 मेरी प्रगति'),stats,'plain'));
 if(location.protocol.startsWith('http'))side.append(iconBtn('cube',L('३D वर्ग आणि शिक्षक','3D कक्षा और शिक्षक'),()=>location.href='3d.html','plain'));
 const total=sum(list),pill=el('span',null,'pill');pill.append(star(true),el('span',N(total)+' / '+N(list.length*3)));
 way.append(box('tally',el('h2',L('धड्यांची वाट','पाठों की राह')),pill));
 if(count)way.append(el('p',count,'meta'));
 way.append(el('p',L('पहिल्याच प्रयत्नात जवळजवळ सगळी उत्तरे बरोबर आली तर ३ तारे मिळतात.','पहली कोशिश में लगभग सभी जवाब सही हों तो ३ तारे मिलते हैं।'),'meta'),...chapterList(list,small));
 if(later.length){const d=el('details',null,'later'),u=el('ul');d.append(el('summary',L('अजून तयार नसलेले धडे: ','जो पाठ अभी तैयार नहीं हैं: ')+N(later.length)),u);
  for(const c of later){const li=el('li',(c.no?N(c.no)+'. ':'')+c.name);li.append(el('small',L('धडा आणि प्रश्न अजून तयार नाहीत','पाठ और प्रश्न अभी तैयार नहीं हैं')));u.append(li)}way.append(d)}
 way.append(el('footer',note));
 screen('home',side,way)}

const back=()=>{home();const h=m.querySelector('.step.here');if(h)h.scrollIntoView({block:'center'})};
const goBack=()=>deep?history.back():back();
const started=()=>inTest&&T.qs.some(x=>x.got!==undefined);
function askQuit(){const open=document.querySelector('dialog');if(open){open.remove();return}
 const d=el('dialog'),leave=()=>{d.remove();inTest=false;goBack()};
 if(!d.showModal){if(confirm(L('चाचणी सोडायची? दिलेली उत्तरे जातील.','परीक्षा छोड़ें? दिए हुए जवाब मिट जाएँगे।')))leave();return}
 d.append(el('h2',L('चाचणी सोडायची?','परीक्षा छोड़ें?')),el('p',L('दिलेली उत्तरे जातील.','दिए हुए जवाब मिट जाएँगे।')),btn(L('चाचणी पुढे चालू ठेवा','परीक्षा जारी रखें'),()=>d.remove(),'go'),btn(L('सोडा','छोड़ें'),leave,'plain'));
 d.addEventListener('cancel',()=>d.remove());document.body.append(d);d.showModal()}
addEventListener('popstate',()=>{if(!deep)return;if(started()){history.pushState(1,'');askQuit();return}deep=false;back()});
let T;
const chapters=()=>sub=='math'?DATA.ch.filter(c=>c.std==std):SUB[lang][std].find(b=>b.code==sub).ch.filter(c=>c.items);
function test(){const chs=mix(chapters()),qs=[],seen=new Set();
 for(let r=0;qs.length<20&&r<40;r++)for(const c of chs){if(qs.length>=20)break;const it=mix(c.items).find(x=>!seen.has(x.q));if(it){seen.add(it.q);qs.push({it,c,o:mix(it.o)})}}
 T={qs,i:0,std};ask()}
function bar(done,all){const f=el('i');f.style.width=100*done/all+'%';const d=box('bar',f);d.setAttribute('role','progressbar');d.setAttribute('aria-valuemin',0);d.setAttribute('aria-valuemax',all);d.setAttribute('aria-valuenow',done);d.setAttribute('aria-label',L('प्रगती','प्रगति'));return d}
function ask(){if(T.i>=T.qs.length)return result();const x=T.qs[T.i];
 screen('quiz',btn(L('← चाचणी सोडा','← परीक्षा छोड़ें'),()=>started()?askQuit():goBack(),'back'),bar(T.i,T.qs.length),el('p',L('इयत्ता ','कक्षा ')+N(T.std)+L(' चाचणी · प्रश्न ',' परीक्षा · प्रश्न ')+N(T.i+1)+'/'+N(T.qs.length),'meta'),box('qrow',el('h1',x.it.q,'q')),box('answers',...x.o.map(o=>btn(o,function(){if(x.got!==undefined)return;x.got=o;this.classList.add('picked');this.setAttribute('aria-pressed',true);m.querySelectorAll('.answers button').forEach(b=>b.disabled=true);const t=T,n=T.i;setTimeout(()=>{if(T===t&&T.i===n&&inTest){T.i++;ask()}},600)}))));
 inTest=true;if(std<6)m.querySelector('.q').after(speaker(x.it.q));focusHead()}
function result(){const ok=T.qs.filter(x=>x.got===x.it.a).length,wrong=T.qs.filter(x=>x.got!==x.it.a),n=rate(ok,T.qs.length);
 for(const x of T.qs)record(key(x.c),1,x.got===x.it.a?1:0);STATS.t.push([T.std,sub,ok,T.qs.length]);STATS.t=STATS.t.slice(-30);keep();
 const miss=new Map();for(const x of wrong)miss.set(x.c,(miss.get(x.c)||0)+1);
 const weak=[...miss].sort((a,b)=>b[1]-a[1]).slice(0,3).map(a=>a[0]);
 screen('quiz',box('cheer',diya('joy'),el('h1',L('निकाल: ','परिणाम: ')+N(ok)+' / '+N(T.qs.length)),starRow(n),el('p',praise(n))));
 if(weak.length){m.append(el('h2',L('आता याचा सराव करा','अब इनका अभ्यास करो')));for(const c of weak)m.append(btn(c.name,()=>lesson(c),'plain'))}
 m.append(btn(L('पुन्हा चाचणी','फिर परीक्षा'),test,'go'),btn(L('धड्यांची यादी','पाठों की सूची'),goBack,'plain'));
 if(wrong.length)m.append(el('h2',L('पुन्हा पाहूया','फिर से देखें')));
 for(const x of wrong)m.append(box('review',el('small',x.c.name),el('p',x.it.q),el('p',L('तुमचे उत्तर: ','आपका उत्तर: ')+x.got,'say no'),el('p',L('बरोबर उत्तर: ','सही उत्तर: ')+x.it.a,'say ok')));focusHead()}
function lesson(c){ch=c;const u=el('ul',null,'points');for(const p of c.points)u.append(el('li',p));
 const where=c.page?L(' · पाठ्यपुस्तक पान ',' · पाठ्यपुस्तक पृष्ठ ')+N(c.page):(c.no?' · '+L('धडा ','पाठ ')+N(c.no):'');
 screen('read',btn(L('← धडे','← पाठ'),goBack,'back'),el('p',L('इयत्ता ','कक्षा ')+N(std)+where,'meta'),el('h1',c.name),...(std<6?[speaker([c.name,...c.points,...(c.example||[])].join('. '))]:[]),el('h2',L('समजून घ्या','समझो')),u,...(c.example?[el('h2',L('उदाहरण','उदाहरण')),...c.example.map(x=>el('p',x,'ex'))]:[]),box('dock',iconBtn('pencil',L('सराव सुरू करा','अभ्यास शुरू करें'),()=>start(c),'go')));focusHead()}
function start(c){ch=c;queue=mix(c.items).slice(0,8);i=0;score=0;show()}
function burst(from){const r=from.getBoundingClientRect();for(let k=0;k<10;k++){const s=star(true),a=k*Math.PI/5;s.classList.add('burst');s.style.left=r.left+r.width/2+'px';s.style.top=r.top+r.height/2+'px';s.style.setProperty('--dx',Math.cos(a)*120+'px');s.style.setProperty('--dy',Math.sin(a)*90+'px');document.body.append(s);setTimeout(()=>s.remove(),900)}}
function finished(){const n=rate(score,queue.length),list=chapters(),after=list[list.indexOf(ch)+1];save(ch,n);record(key(ch),queue.length,score);keep();
 screen('quiz',box('cheer',diya('joy'),el('h1',L('शाब्बास!','शाबाश!')),starRow(n),el('p',N(queue.length)+L(' पैकी ',' में से ')+N(score)+L(' बरोबर',' सही'),'meta'),el('p',praise(n)),...(n<3?[el('p',L('३ तारांसाठी पहिल्याच प्रयत्नात '+N(queue.length)+' पैकी '+N(Math.ceil(queue.length*.85))+' बरोबर हवीत.','३ तारों के लिए पहली कोशिश में '+N(queue.length)+' में से '+N(Math.ceil(queue.length*.85))+' सही चाहिए।'),'meta')]:[])));
 if(n>1&&after)m.append(el('h2',L('पुढचा धडा','अगला पाठ')),btn(after.name,()=>lesson(after),'go'));
 m.append(btn(L('पुन्हा सराव करा','फिर अभ्यास करें'),()=>start(ch),n>1&&after?'plain':'go'),btn(L('धडा पुन्हा वाचा','पाठ फिर पढ़ें'),()=>lesson(ch),'plain'),btn(L('धड्यांची यादी','पाठों की सूची'),goBack,'plain'));focusHead()}
function show(){if(i>=queue.length)return finished();
 const it=queue[i];let tries=0;
 const note=el('p',null,'say');note.setAttribute('role','status');
 let face=diya('hi');const row=box('qrow',face,el('h1',it.q,'q')),progress=bar(i,queue.length);
 const react=mood=>{const f=diya(mood);face.replaceWith(f);face=f};
 const filled=()=>{progress.firstChild.style.width=100*(i+1)/queue.length+'%';progress.setAttribute('aria-valuenow',i+1)};
 const right=b=>{b.classList.add('ok');b.prepend(svg('0 0 24 24','<path d="M4 13l5 5L20 6" fill="none" stroke="currentColor" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>'))};
 const opts=mix(it.o).map(o=>btn(o,function(){tries++;
  if(o===it.a){right(this);if(tries==1)score++;opts.forEach(x=>x.disabled=true);note.className='say ok';note.textContent=L('बरोबर!','सही!');react('joy');burst(this);next()}
  else{this.classList.add('no');this.disabled=true;note.className='say no';react('think');
   if(tries==1)note.textContent=L('पुन्हा विचार कर. ','फिर सोचो। ')+it.h;
   else{opts.forEach(x=>{x.disabled=true;if(x.textContent===it.a)right(x)});note.textContent=L('बरोबर उत्तर: ','सही उत्तर: ')+it.a;next()}}}));
 screen('quiz',btn(L('← धडे','← पाठ'),goBack,'back'),progress,el('p',L('इयत्ता ','कक्षा ')+N(std)+' · '+ch.name+' · प्रश्न '+N(i+1)+'/'+N(queue.length),'meta'),row,box('answers',...opts),note);if(std<6)row.after(speaker(it.q));focusHead();
 function next(){filled();const b=btn(L('पुढे →','आगे →'),()=>{i++;show()},'go');m.append(box('dock',b));b.focus({preventScroll:true});note.scrollIntoView({block:'nearest'})}}
setLang(lang);
</script></html>"""
(here / "PadhaiSaathi_Balbharati_3to9.html").write_text(APP.replace("__SUB__", subdata).replace("__DATA__", data), encoding="utf-8")

e = html.escape
rows = []
for c in chapters:
    rows.append(f"<h2>इयत्ता {B.n(c['std'])} · {B.n(c['no'])}. {e(c['name'])} (पान {B.n(c['page'])} पासून)</h2>"
                "<p>पातळी योग्य आहे का? ☐ हो ☐ सोपे ☐ अवघड &nbsp; सूचना: ____________________</p>"
                "<p><b>धडा:</b> " + e(" ".join(c["points"])) + "<br><b>उदाहरण:</b> " + e(" · ".join(c["example"])) + "</p><table><tr><th>प्रश्न</th><th>उत्तर</th><th>✓ / ✗</th></tr>"
                + "".join(f"<tr><td>{e(i['q'])}</td><td>{e(i['a'])}</td><td></td></tr>" for i in c["items"]) + "</table>")
(here / "review_list_Balbharati_3to9.html").write_text(
    "<!doctype html><meta charset='utf-8'><title>शिक्षक तपासणी</title><style>body{font-family:'Nirmala UI',sans-serif;max-width:800px;margin:auto;padding:16px}"
    "table{border-collapse:collapse;width:100%}td,th{border:1px solid #888;padding:4px 8px;text-align:left}td:last-child{width:4em}tr{break-inside:avoid}h2{break-after:avoid;margin-bottom:4px}</style>"
    "<h1>शिक्षक तपासणी: गणित इ. ३ ते ९</h1><p>चुकीचा प्रश्न, उत्तर, शब्द किंवा पातळी असेल तर खूण करा. हे मसुदा प्रश्न आहेत.</p>" + "".join(rows), encoding="utf-8")
rnd = random.Random(11)
papers, keys = [], []
for std in range(3, 10):
    pool = [c for c in chapters if c["std"] == std]
    rnd.shuffle(pool)
    qs, seen = [], set()
    while len(qs) < 20:
        for c in pool:
            left = [i for i in c["items"] if i["q"] not in seen]
            if left and len(qs) < 20:
                i = rnd.choice(left); seen.add(i["q"]); o = i["o"][:]; rnd.shuffle(o); qs.append((i, o))
    body = "".join(f"<li><p>{e(i['q'])}</p><p>" + " &nbsp; &nbsp; ".join(f"{l}) {e(x)}" for l, x in zip("अबकड", o)) + "</p></li>" for i, o in qs)
    papers.append(f"<section><h1>गणित चाचणी · इयत्ता {B.n(std)}</h1><p>नाव: ______________ &nbsp; दिनांक: ________ &nbsp; गुण: ____ / २० &nbsp; वेळ: ३० मिनिटे</p><ol>{body}</ol></section>")
    keys.append(f"<h2>इयत्ता {B.n(std)}</h2><p>" + " &nbsp; ".join(f"{B.n(k)}) {'अबकड'[o.index(i['a'])]}" for k, (i, o) in enumerate(qs, 1)) + "</p>")
(here / "test_papers_3to9.html").write_text(
    "<!doctype html><meta charset='utf-8'><title>चाचणी</title><style>body{font-family:'Nirmala UI',sans-serif;max-width:800px;margin:auto;padding:16px}section{break-after:page}li{break-inside:avoid}li p{margin:4px 0}</style>"
    + "".join(papers) + "<h1>उत्तरसूची (शिक्षकांसाठी)</h1>" + "".join(keys), encoding="utf-8")
# ---- the same file as a website that installs like an app (needs https or localhost to install)
import hashlib, shutil
from PIL import Image, ImageDraw
web = here / "website"; web.mkdir(exist_ok=True)
page = (here / "PadhaiSaathi_Balbharati_3to9.html").read_text(encoding="utf-8")
three = here.parent / "threed" / "PadhaiSaathi_3D.html"
files = ["./", "index.html", "manifest.json", "icon-192.png", "icon-512.png"]
if three.exists():
    shutil.copy(three, web / "3d.html")
if (web / "3d.html").exists():
    files.append("3d.html")
page = page.replace("<title>", '<link rel="manifest" href="manifest.json"><link rel="icon" href="icon-192.png"><meta name="theme-color" content="#b5135b"><title>', 1)
page = page.replace("</script>", "if('serviceWorker' in navigator&&location.protocol!=='file:')navigator.serviceWorker.register('sw.js');\n</script>", 1)
(web / "index.html").write_text(page, encoding="utf-8")
for size in (192, 512):
    im = Image.new("RGB", (size * 4, size * 4), "#2a1a4a"); d = ImageDraw.Draw(im); u = size * 4 / 120
    P = lambda pts: [(x * u, y * u) for x, y in pts]
    d.polygon(P([(60, 14), (72, 30), (78, 43), (75, 55), (68, 62), (60, 64), (52, 62), (45, 55), (42, 44), (48, 31)]), fill="#ff8a1f")
    d.polygon(P([(60, 34), (68, 46), (67, 54), (60, 59), (53, 54), (52, 46)]), fill="#ffd93d")
    d.chord(P([(16, 30), (104, 106)]), 0, 180, fill="#c4552b"); d.ellipse(P([(16, 62), (104, 74)]), fill="#8f3417")
    for x in (48, 72): d.ellipse(P([(x - 4, 80), (x + 4, 88)]), fill="#2a1a4a")
    d.arc(P([(50, 82), (70, 96)]), 30, 150, fill="#2a1a4a", width=int(3.5 * u))
    im.resize((size, size), Image.LANCZOS).save(web / f"icon-{size}.png")
(web / "manifest.json").write_text(json.dumps({"name": "पढाई साथी", "short_name": "पढाई साथी", "start_url": "./index.html", "display": "standalone",
    "background_color": "#fff3d1", "theme_color": "#b5135b", "lang": "mr",
    "icons": [{"src": f"icon-{s}.png", "sizes": f"{s}x{s}", "type": "image/png"} for s in (192, 512)]}, ensure_ascii=False), encoding="utf-8")
ver = hashlib.sha256(page.encode() + ((web / "3d.html").read_bytes() if (web / "3d.html").exists() else b"")).hexdigest()[:10]
(web / "sw.js").write_text(f"const C='ps-{ver}',F={json.dumps(files)};\n"
    "self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.addAll(F)).then(()=>self.skipWaiting())));\n"
    "self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>clients.claim())));\n"
    "self.addEventListener('fetch',e=>e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request))));\n", encoding="utf-8")
(web / "start_website.bat").write_text('@echo off\r\ncd /d "%~dp0"\r\nstart "" http://localhost:8200\r\npy -m http.server 8200 --bind 127.0.0.1\r\n')
print('other subjects:', nch, 'chapters', nq, 'questions')
print(len(chapters), sum(len(c["items"]) for c in chapters))
