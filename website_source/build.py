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
body{margin:0;font-family:'Nirmala UI','Noto Sans Devanagari',sans-serif;background:#fff8ec;color:#23232f}
main{max-width:720px;margin:auto;padding:16px}h1{font-size:1.5rem;margin:.2em 0}
button{font:inherit;font-size:1.15rem;border:2px solid #e2cfa6;border-radius:14px;background:#fff;padding:14px;margin:6px 0;width:100%;text-align:left;cursor:pointer;color:inherit}
button:focus-visible{outline:4px solid #2456c9}.row{display:flex;gap:10px}.row button{text-align:center;width:auto;flex:1 1 22%;margin:0}
.on{background:#2456c9;color:#fff;border-color:#2456c9}.ok{background:#d8f5dd;border-color:#2e8b45}.no{background:#fde0dc;border-color:#c0392b}
.q{font-size:1.5rem;margin:18px 0}li{font-size:1.15rem;margin:8px 0;line-height:1.6}h2{font-size:1.15rem;margin:18px 0 6px}.ex{font-size:1.25rem;background:#fff;border-left:5px solid #2456c9;padding:12px;margin:8px 0}small{color:#6b6250}footer{margin-top:24px;font-size:.85rem;color:#6b6250}</style>
<main id="m"></main><script>
const SUB=__SUB__, ALL=__DATA__, N=s=>String(s).replace(/[0-9]/g,d=>'०१२३४५६७८९'[d]), m=document.getElementById('m');
let sub='math', std=3, queue, i, score, ch, lang=(()=>{try{return localStorage.psLang==='hi'?'hi':'mr'}catch(e){return 'mr'}})(), DATA=ALL[lang];
const L=(mr,hi)=>lang==='hi'?hi:mr;
function setLang(l){lang=l;DATA=ALL[l];document.documentElement.lang=l;try{localStorage.psLang=l}catch(e){}home()}
const el=(t,txt,cls)=>{const e=document.createElement(t);if(txt!=null)e.textContent=txt;if(cls)e.className=cls;return e};
const mix=a=>{a=[...a];for(let k=a.length-1;k>0;k--){const j=Math.random()*(k+1)|0;[a[k],a[j]]=[a[j],a[k]]}return a};
function btn(txt,fn,cls){const b=el('button',txt,cls);b.onclick=fn;return b}
function home(){m.replaceChildren(el('h1',L('पढाई साथी','पढ़ाई साथी')),el('small',L('बालभारती धड्यांनुसार सराव · सर्व विषय','बालभारती के पाठों के अनुसार अभ्यास · सभी विषय')));
 const lr=el('div',null,'row');for(const [k,t] of [['mr','मराठी'],['hi','हिन्दी']])lr.append(btn(t,()=>setLang(k),k==lang?'on':''));m.append(lr,el('p'));
 if(location.protocol.startsWith('http'))m.append(btn('🧊 '+L('३D वर्ग आणि शिक्षक','3D कक्षा और शिक्षक'),()=>location.href='3d.html','on'),el('p'));
 const r=el('div',null,'row');r.style.flexWrap='wrap';for(const s of [3,4,5,6,7,8,9])r.append(btn(L('इयत्ता ','कक्षा ')+N(s),()=>{std=s;home()},s==std?'on':''));m.append(r);
 const sr=el('div',null,'row');sr.style.flexWrap='wrap';sr.style.marginTop='10px';const books=SUB[lang][std];if(sub!='math'&&!books.some(b=>b.code==sub))sub='math';
 for(const [k,t] of [['math',L('गणित','गणित')],...books.map(b=>[b.code,b.name])])sr.append(btn(t,()=>{sub=k;home()},k==sub?'on':''));m.append(el('h2',L('विषय','विषय')),sr);
 if(sub!='math'){const bk=books.find(b=>b.code==sub),ready=bk.ch.filter(c=>c.items);
  if(ready.reduce((n,c)=>n+c.items.length,0)>=20)m.append(btn('📝 '+L('चाचणी द्या (२० प्रश्न)','परीक्षा दें (२० प्रश्न)'),test,'on'));
  m.append(el('p',N(ready.filter(c=>c.no).length)+' / '+N(bk.ch.filter(c=>c.no).length)+L(' धडे तयार आहेत',' पाठ तैयार हैं')));
  for(const c of bk.ch){const b=btn((c.no?N(c.no)+'. ':'⭐ ')+c.name,()=>lesson(c));if(!c.items){b.disabled=true;b.style.opacity=.55;b.append(el('br'),el('small',L('धडा आणि प्रश्न अजून तयार नाहीत','पाठ और प्रश्न अभी तैयार नहीं हैं')))}m.append(b)}
  m.append(el('footer',L('धडे आणि प्रश्न आमचे स्वतःचे मसुदे आहेत, पुस्तकातून घेतलेले नाहीत. शिक्षक तपासणी बाकी आहे.','पाठ और प्रश्न हमारे अपने मसौदे हैं, किताब से नहीं लिए गए। शिक्षक की जाँच बाकी है।')));return}
 m.append(btn('📝 '+L('इयत्ता ','कक्षा ')+N(std)+L(' चाचणी द्या (२० प्रश्न)',' की परीक्षा दें (२० प्रश्न)'),test,'on'));
 for(const c of DATA.ch.filter(c=>c.std==std)){const b=btn(N(c.no)+'. '+c.name,()=>lesson(c));b.append(el('br'),el('small',L('पाठ्यपुस्तक पान ','पाठ्यपुस्तक पृष्ठ ')+N(c.page)));m.append(b)}
 m.append(el('footer',L('या धड्यांचे प्रश्न अजून नाहीत: ','इन पाठों के प्रश्न अभी नहीं हैं: ')+(DATA.missing[std].join(', ')||L('नाहीत','कोई नहीं'))+L('. प्रश्न आमचे स्वतःचे आहेत, पुस्तकातून घेतलेले नाहीत. शिक्षक तपासणी बाकी आहे.','। प्रश्न हमारे अपने हैं, किताब से नहीं लिए गए। शिक्षक की जाँच बाकी है। पृष्ठ संख्या मराठी पुस्तक की है।')))}
let T;
const chapters=()=>sub=='math'?DATA.ch.filter(c=>c.std==std):SUB[lang][std].find(b=>b.code==sub).ch.filter(c=>c.items);
function test(){const chs=mix(chapters()),qs=[],seen=new Set();
 for(let r=0;qs.length<20&&r<40;r++)for(const c of chs){if(qs.length>=20)break;const it=mix(c.items).find(x=>!seen.has(x.q));if(it){seen.add(it.q);qs.push({it,c,o:mix(it.o)})}}
 T={qs,i:0,std};ask()}
function ask(){if(T.i>=T.qs.length)return result();const x=T.qs[T.i];
 m.replaceChildren(btn(L('← चाचणी सोडा','← परीक्षा छोड़ें'),home),el('small',L('इयत्ता ','कक्षा ')+N(T.std)+L(' चाचणी · प्रश्न ',' परीक्षा · प्रश्न ')+N(T.i+1)+'/'+N(T.qs.length)),el('p',x.it.q,'q'),...x.o.map(o=>btn(o,()=>{x.got=o;T.i++;ask()})))}
function result(){const ok=T.qs.filter(x=>x.got===x.it.a).length;
 m.replaceChildren(el('h1',L('निकाल: ','परिणाम: ')+N(ok)+' / '+N(T.qs.length)),btn(L('पुन्हा चाचणी','फिर परीक्षा'),test,'on'),btn(L('धड्यांची यादी','पाठों की सूची'),home));
 for(const x of T.qs.filter(x=>x.got!==x.it.a)){const d=el('div');d.append(el('small',x.c.name),el('p',x.it.q),el('p',L('तुमचे उत्तर: ','आपका उत्तर: ')+x.got,'no'),el('p',L('बरोबर उत्तर: ','सही उत्तर: ')+x.it.a,'ok'));m.append(d)}}
function lesson(c){ch=c;const u=el('ul');for(const p of c.points)u.append(el('li',p));
 const where=c.page?L(' · पाठ्यपुस्तक पान ',' · पाठ्यपुस्तक पृष्ठ ')+N(c.page):(c.no?' · '+L('धडा ','पाठ ')+N(c.no):'');
 m.replaceChildren(btn(L('← धडे','← पाठ'),home),el('small',L('इयत्ता ','कक्षा ')+N(std)+where),el('h1',c.name),el('h2',L('समजून घ्या','समझो')),u,...(c.example?[el('h2',L('उदाहरण','उदाहरण')),...c.example.map(x=>el('p',x,'ex'))]:[]),btn(L('✏️ सराव सुरू करा','✏️ अभ्यास शुरू करें'),()=>start(c),'on'));scrollTo(0,0)}
function start(c){ch=c;queue=mix(c.items).slice(0,8);i=0;score=0;show()}
function show(){if(i>=queue.length){m.replaceChildren(el('h1',L('शाब्बास!','शाबाश!')),el('p',N(queue.length)+L(' पैकी ',' में से ')+N(score)+L(' बरोबर',' सही'),'q'),btn(L('पुन्हा सराव करा','फिर अभ्यास करें'),()=>start(ch)),btn(L('धडा पुन्हा वाचा','पाठ फिर पढ़ें'),()=>lesson(ch)),btn(L('धड्यांची यादी','पाठों की सूची'),home));return}
 const it=queue[i];let tries=0;
 const note=el('p');note.setAttribute('role','status');
 m.replaceChildren(btn(L('← धडे','← पाठ'),home),el('small',L('इयत्ता ','कक्षा ')+N(std)+' · '+ch.name+' · प्रश्न '+N(i+1)+'/'+N(queue.length)),el('p',it.q,'q'));
 const opts=mix(it.o).map(o=>btn(o,function(){tries++;
  if(o===it.a){this.classList.add('ok');if(tries==1)score++;opts.forEach(x=>x.disabled=true);note.textContent=L('बरोबर!','सही!');next()}
  else{this.classList.add('no');this.disabled=true;
   if(tries==1)note.textContent=L('पुन्हा विचार कर. ','फिर सोचो। ')+it.h;
   else{opts.forEach(x=>{x.disabled=true;if(x.textContent===it.a)x.classList.add('ok')});note.textContent=L('बरोबर उत्तर: ','सही उत्तर: ')+it.a;next()}}}));
 m.append(...opts,note);
 function next(){const b=btn(L('पुढे →','आगे →'),()=>{i++;show()},'on');m.append(b);b.focus()}}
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
    shutil.copy(three, web / "3d.html"); files.append("3d.html")
    page = page.replace("m.append(el('footer',", "if(std<6&&location.protocol!=='file:')m.append(btn('🧊 3D वर्ग (इ. ३ ते ५ प्रात्यक्षिक)',()=>location.href='3d.html'));\n m.append(el('footer',", 1)
page = page.replace("<title>", '<link rel="manifest" href="manifest.json"><link rel="icon" href="icon-192.png"><meta name="theme-color" content="#2456c9"><title>', 1)
page = page.replace("</script>", "if('serviceWorker' in navigator&&location.protocol!=='file:')navigator.serviceWorker.register('sw.js');\n</script>", 1)
(web / "index.html").write_text(page, encoding="utf-8")
for size in (192, 512):
    im = Image.new("RGB", (size, size), "#2456c9"); d = ImageDraw.Draw(im); u = size / 16
    d.polygon([(2*u, 4*u), (8*u, 5*u), (8*u, 13*u), (2*u, 12*u)], fill="#fff8ec")
    d.polygon([(14*u, 4*u), (8*u, 5*u), (8*u, 13*u), (14*u, 12*u)], fill="#ffd66b")
    im.save(web / f"icon-{size}.png")
(web / "manifest.json").write_text(json.dumps({"name": "पढाई साथी", "short_name": "पढाई साथी", "start_url": "./index.html", "display": "standalone",
    "background_color": "#fff8ec", "theme_color": "#2456c9", "lang": "mr",
    "icons": [{"src": f"icon-{s}.png", "sizes": f"{s}x{s}", "type": "image/png"} for s in (192, 512)]}, ensure_ascii=False), encoding="utf-8")
ver = hashlib.sha256(page.encode()).hexdigest()[:10]
(web / "sw.js").write_text(f"const C='ps-{ver}',F={json.dumps(files)};\n"
    "self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.addAll(F)).then(()=>self.skipWaiting())));\n"
    "self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>clients.claim())));\n"
    "self.addEventListener('fetch',e=>e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request))));\n", encoding="utf-8")
(web / "start_website.bat").write_text('@echo off\r\ncd /d "%~dp0"\r\nstart "" http://localhost:8200\r\npy -m http.server 8200 --bind 127.0.0.1\r\n')
print('other subjects:', nch, 'chapters', nq, 'questions')
print(len(chapters), sum(len(c["items"]) for c in chapters))
