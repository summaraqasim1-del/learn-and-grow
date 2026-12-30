"""Builds the learning games in games/: a hub page and one page per game.
Every page is self-contained (no libraries), works on phones, and needs no login.
Run: python3 tools/build_games.py
"""
import os, json, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "games")
SITE = "https://summaraqasim1-del.github.io/learn-and-grow/"
os.makedirs(OUT, exist_ok=True)
E = html.escape

CSS = """
*{box-sizing:border-box;margin:0}[hidden]{display:none!important}
:root{--ink:#1d2b5c;--sun:#ffd23f;--sky:#e8f6fd;--ok:#2e9d5b;--bad:#d64545;--card:#fff;--line:#d6e4ef}
body{font-family:"Trebuchet MS",Verdana,system-ui,sans-serif;background:var(--sky);color:var(--ink);min-height:100vh;display:flex;flex-direction:column}
a{color:var(--ink)}
.top{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:12px 18px;background:#fff;border-bottom:2px solid var(--line)}
.top a{text-decoration:none;font-weight:800}
.top .back{background:var(--sun);border-radius:999px;padding:8px 16px}
main{flex:1;width:100%;max-width:860px;margin:0 auto;padding:22px 16px 40px}
h1{font-size:clamp(1.6rem,5vw,2.4rem);line-height:1.15;margin-bottom:6px}
.lead{font-size:1.05rem;margin-bottom:18px;color:#3d4a73}
.tag{display:inline-block;background:#fff;border:2px solid var(--line);border-radius:999px;padding:3px 12px;font-size:.85rem;font-weight:700;margin:0 6px 14px 0}
.card{background:var(--card);border-radius:18px;padding:20px;box-shadow:0 3px 0 var(--line)}
button{font:inherit;color:inherit;border:0;cursor:pointer;touch-action:manipulation}
button:focus-visible{outline:4px solid var(--ink);outline-offset:3px}
.btn{background:var(--ink);color:#fff;border-radius:999px;padding:12px 26px;font-weight:800;font-size:1.05rem}
.btn.light{background:var(--sun);color:var(--ink)}
.row{display:flex;flex-wrap:wrap;gap:10px;justify-content:center}
.choice{background:#fff;border:3px solid var(--line);border-radius:14px;padding:14px 18px;font-size:1.25rem;font-weight:800;min-width:120px}
.choice.ok{border-color:var(--ok);background:#e3f6ea}.choice.bad{border-color:var(--bad);background:#fde8e8}
.bar{height:14px;background:#fff;border-radius:999px;overflow:hidden;border:2px solid var(--line)}
.bar i{display:block;height:100%;background:var(--ok);width:0;transition:width .3s}
.stats{display:flex;justify-content:space-between;gap:10px;font-weight:800;margin:10px 0 16px}
.center{text-align:center}
.big{font-size:clamp(2.4rem,9vw,4rem);font-weight:900;margin:10px 0}
.msg{min-height:1.6em;font-weight:800;margin:12px 0}
.msg.ok{color:var(--ok)}.msg.bad{color:var(--bad)}
.more{margin-top:28px}.more h2{font-size:1.2rem;margin-bottom:10px}
.more ul{padding-left:20px;line-height:1.9}
footer{text-align:center;padding:18px;font-size:.9rem;color:#56628a}
"""

GA = """<script async src="https://www.googletagmanager.com/gtag/js?id=G-N8PBNEYY7B"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag('js',new Date());gtag('config','G-N8PBNEYY7B');</script>"""

SAFE_STORE = """
const store={get(k){try{return localStorage.getItem(k)}catch(e){return null}},set(k,v){try{localStorage.setItem(k,v)}catch(e){}}};
function shuffle(a){a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}
function say(t){try{const u=new SpeechSynthesisUtterance(t);u.lang='en-GB';u.rate=.85;speechSynthesis.cancel();speechSynthesis.speak(u)}catch(e){}}
"""


def page(slug, title, desc, h1, lead, tags, body, script, more, extra_css=""):
    url = SITE + "games/" + slug
    ld = {"@context": "https://schema.org", "@type": "LearningResource", "name": h1, "description": desc,
          "url": url, "isAccessibleForFree": True, "learningResourceType": "Game", "inLanguage": "en",
          "educationalLevel": ", ".join(tags), "provider": {"@type": "Organization", "name": "Learn & Grow Academy", "url": SITE}}
    tag_html = "".join(f'<span class="tag">{E(t)}</span>' for t in tags)
    more_html = "".join(f'<li><a href="{E(h)}">{E(t)}</a></li>' for t, h in more)
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
{GA}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}og-image.png"><meta property="og:type" content="website">
<script type="application/ld+json">{json.dumps(ld)}</script>
<style>{CSS}{extra_css}</style>
</head>
<body>
<div class="top"><a href="../index.html">Learn &amp; Grow Academy</a><a class="back" href="index.html">All games</a></div>
<main>
<h1>{E(h1)}</h1>
<p class="lead">{lead}</p>
<div>{tag_html}</div>
{body}
<section class="more"><h2>Keep practising</h2><ul>{more_html}</ul></section>
</main>
<footer>Free to play, no login, no ads. Made by Learn &amp; Grow Academy, Karachi.</footer>
<script>{SAFE_STORE}{script}</script>
</body>
</html>
"""
    open(os.path.join(OUT, slug), "w", encoding="utf-8").write(doc)
    return slug


# ------------------------------------------------------------------ 1. Spelling Match
SPELL_WORDS = {
    "easy": [("🐱", "cat"), ("🐶", "dog"), ("☀️", "sun"), ("🚌", "bus"), ("🐷", "pig"), ("🎩", "hat"), ("🛏️", "bed"), ("🦊", "fox"),
             ("🥚", "egg"), ("🐜", "ant"), ("🍵", "cup"), ("🗺️", "map"), ("🥅", "net"), ("🐀", "rat"), ("🐝", "bee"), ("👁️", "eye")],
    "harder": [("🐟", "fish"), ("🦆", "duck"), ("🐸", "frog"), ("⭐", "star"), ("🌳", "tree"), ("🚢", "ship"), ("🦁", "lion"), ("🍎", "apple"),
               ("🏠", "house"), ("🪑", "chair"), ("🐴", "horse"), ("🦓", "zebra"), ("🍋", "lemon"), ("🍞", "bread"), ("🐍", "snake"), ("☁️", "cloud")],
}
spell_body = """
<div class="card center" id="setup">
  <div style="font-size:3.4rem;margin-bottom:6px" aria-hidden="true">🐱 🐶 ☀️ 🐟 🍎</div><p style="font-size:1.1rem;margin-bottom:14px">You will see a picture like these. Tap the letters in order to spell it.<br><b>Choose a level to start:</b></p>
  <div class="row"><button class="btn" data-level="easy">3-letter words</button><button class="btn light" data-level="harder">4 and 5-letter words</button></div>
</div>
<div class="card center" id="game" hidden>
  <div class="stats"><span id="round"></span><span id="stars"></span></div>
  <div class="bar"><i id="prog"></i></div>
  <div class="pic" id="pic" aria-hidden="true"></div>
  <button class="choice" id="hear" style="min-width:0;font-size:1rem">🔊 Hear the word</button>
  <div class="slots" id="slots" aria-live="polite"></div>
  <div class="row" id="tiles"></div>
  <div class="msg" id="msg"></div>
  <div class="row"><button class="choice" id="undo" style="min-width:0;font-size:1rem">↩ Undo</button></div>
</div>
<div class="card center" id="done" hidden>
  <div class="big">🌟 Well done!</div><p id="final" style="font-size:1.2rem"></p><br>
  <div class="row"><button class="btn" id="again">Play again</button></div>
</div>
"""
spell_css = """.pic{font-size:clamp(5rem,22vw,8rem);margin:14px 0 6px;line-height:1.1}
.slots{display:flex;justify-content:center;gap:8px;margin:16px 0}
.slots span{width:56px;height:64px;border-bottom:5px solid var(--ink);font-size:2.4rem;font-weight:900;display:flex;align-items:center;justify-content:center;text-transform:lowercase}
.tile{width:64px;height:64px;border-radius:14px;background:var(--sun);font-size:2rem;font-weight:900;box-shadow:0 4px 0 #d8ac10}
.tile:disabled{opacity:.25}
"""
spell_js = "const WORDS=" + json.dumps(SPELL_WORDS, ensure_ascii=False) + """;
const $=id=>document.getElementById(id);let list=[],i=0,typed=[],used=[],stars=0,tries=0;
document.querySelectorAll('[data-level]').forEach(b=>b.onclick=()=>start(b.dataset.level));
function start(l){list=shuffle(WORDS[l]).slice(0,10);i=0;stars=0;$('setup').hidden=true;$('done').hidden=true;$('game').hidden=false;show()}
function show(){const [p,w]=list[i];typed=[];used=[];tries=0;$('pic').textContent=p;$('round').textContent='Word '+(i+1)+' of '+list.length;
 $('stars').textContent='⭐ '+stars;$('prog').style.width=(i/list.length*100)+'%';$('msg').textContent='';$('msg').className='msg';
 let letters=w.split('');const extra='aeioubcdmst'.split('').filter(c=>!letters.includes(c));letters=shuffle(letters.concat(shuffle(extra).slice(0,2)));
 $('tiles').innerHTML='';letters.forEach((c,k)=>{const b=document.createElement('button');b.className='tile';b.textContent=c;b.setAttribute('aria-label','letter '+c);b.onclick=()=>pick(c,b);$('tiles').appendChild(b)});
 draw();say(w)}
function draw(){const w=list[i][1];$('slots').innerHTML=w.split('').map((_,k)=>'<span>'+(typed[k]||'')+'</span>').join('')}
function pick(c,b){const w=list[i][1];if(typed.length>=w.length)return;typed.push(c);used.push(b);b.disabled=true;draw();
 if(typed.length===w.length){if(typed.join('')===w){if(tries===0)stars++;$('msg').textContent='Yes! '+w;$('msg').className='msg ok';say('Well done! '+w);
   setTimeout(()=>{i++;i<list.length?show():finish()},1300)}else{tries++;$('msg').textContent='Not quite, try again';$('msg').className='msg bad';
   setTimeout(()=>{typed=[];used.forEach(x=>x.disabled=false);used=[];draw();$('msg').textContent=tries>=2?'Hint: it starts with '+w[0]:'';$('msg').className='msg'},900)}}}
$('undo').onclick=()=>{if(!used.length)return;typed.pop();used.pop().disabled=false;draw()};
$('hear').onclick=()=>say(list[i][1]);
function finish(){$('game').hidden=true;$('done').hidden=false;$('final').textContent='You spelt all '+list.length+' words and got '+stars+' stars on the first try!'}
$('again').onclick=()=>{$('done').hidden=true;$('setup').hidden=false};
"""

# ------------------------------------------------------------------ 2. Times-Tables Race
tt_body = """
<div class="card center" id="setup">
  <p style="font-size:1.1rem;margin-bottom:12px">Pick the tables you want, then answer as many as you can in 60 seconds.</p>
  <div class="row" id="pickers"></div><br>
  <div class="row"><button class="btn" id="go">Start the race</button></div>
  <p id="best" style="margin-top:12px"></p>
</div>
<div class="card center" id="game" hidden>
  <div class="stats"><span>⏱ <b id="time">60</b>s</span><span>✅ <b id="score">0</b></span></div>
  <div class="track"><span id="car">🏎️</span><span class="flag">🏁</span></div>
  <div class="big" id="q"></div>
  <div class="row" id="opts"></div>
  <div class="msg" id="msg"></div>
</div>
<div class="card center" id="done" hidden>
  <div class="big" id="result"></div><p id="final" style="font-size:1.15rem"></p>
  <div id="review" style="margin:14px 0;line-height:1.8"></div>
  <div class="row"><button class="btn" id="again">Race again</button></div>
</div>
"""
tt_css = """.pk{width:56px;height:52px;border-radius:12px;background:#fff;border:3px solid var(--line);font-weight:900;font-size:1.2rem}
.pk.on{background:var(--sun);border-color:#d8ac10}
.track{position:relative;height:46px;background:repeating-linear-gradient(90deg,#fff 0 18px,#eef3f8 18px 36px);border-radius:12px;margin:6px 0 4px;border:2px solid var(--line)}
#car{position:absolute;left:0;top:4px;font-size:30px;transition:left .3s;transform:scaleX(-1)}.flag{position:absolute;right:6px;top:6px;font-size:28px}
"""
tt_js = """const $=id=>document.getElementById(id);let on=new Set([2,3,4,5]),score=0,t=60,timer=null,cur=null,wrong=[];
for(let n=2;n<=12;n++){const b=document.createElement('button');b.className='pk'+(on.has(n)?' on':'');b.textContent='×'+n;b.setAttribute('aria-pressed',on.has(n));
 b.onclick=()=>{on.has(n)?on.delete(n):on.add(n);b.classList.toggle('on');b.setAttribute('aria-pressed',on.has(n))};$('pickers').appendChild(b)}
function bestKey(){return 'lg-tt-best-'+[...on].sort((a,b)=>a-b).join('-')}
function showBest(){const b=store.get('lg-tt-best');$('best').textContent=b?'Your best score: '+b:''}showBest();
$('go').onclick=()=>{if(!on.size){alertBox();return}score=0;t=60;wrong=[];$('setup').hidden=true;$('game').hidden=false;$('score').textContent=0;$('time').textContent=60;next();
 timer=setInterval(()=>{t--;$('time').textContent=t;if(t<=0)end()},1000)};
function alertBox(){$('best').textContent='Pick at least one table first.'}
function next(){const tabs=[...on];const a=tabs[Math.floor(Math.random()*tabs.length)],b=1+Math.floor(Math.random()*12);cur={a,b,ans:a*b};
 $('q').textContent=b+' × '+a+' = ?';const s=new Set([cur.ans]);while(s.size<4){const d=cur.ans+[-a,a,-1,1,-b,b,2*a,-2][Math.floor(Math.random()*8)];if(d>0)s.add(d)}
 $('opts').innerHTML='';shuffle([...s]).forEach(v=>{const o=document.createElement('button');o.className='choice';o.textContent=v;o.onclick=()=>answer(v,o);$('opts').appendChild(o)});
 $('car').style.left=Math.min(score*3,88)+'%'}
function answer(v,o){if(v===cur.ans){score++;$('score').textContent=score;o.classList.add('ok');$('msg').textContent='';setTimeout(next,180)}
 else{o.classList.add('bad');$('msg').textContent=cur.b+' × '+cur.a+' = '+cur.ans;$('msg').className='msg bad';wrong.push(cur.b+' × '+cur.a+' = '+cur.ans);setTimeout(()=>{$('msg').textContent='';next()},900)}}
function end(){clearInterval(timer);$('game').hidden=true;$('done').hidden=false;const best=+(store.get('lg-tt-best')||0);
 if(score>best)store.set('lg-tt-best',score);$('result').textContent=score>best?'🏆 New best!':'🏁 '+score+' correct';
 $('final').textContent='You answered '+score+' correctly in 60 seconds.'+(score>best?'':' Your best is '+best+'.');
 $('review').innerHTML=wrong.length?'<b>Practise these:</b><br>'+[...new Set(wrong)].join('<br>'):'No mistakes. Brilliant!'}
$('again').onclick=()=>{$('done').hidden=true;$('setup').hidden=false;showBest()};
"""

# ------------------------------------------------------------------ 3. Periodic Table Quiz (first 20 elements)
EL = [(1, "H", "Hydrogen", 1, 1), (2, "He", "Helium", 1, 18), (3, "Li", "Lithium", 2, 1), (4, "Be", "Beryllium", 2, 2), (5, "B", "Boron", 2, 13),
      (6, "C", "Carbon", 2, 14), (7, "N", "Nitrogen", 2, 15), (8, "O", "Oxygen", 2, 16), (9, "F", "Fluorine", 2, 17), (10, "Ne", "Neon", 2, 18),
      (11, "Na", "Sodium", 3, 1), (12, "Mg", "Magnesium", 3, 2), (13, "Al", "Aluminium", 3, 13), (14, "Si", "Silicon", 3, 14), (15, "P", "Phosphorus", 3, 15),
      (16, "S", "Sulphur", 3, 16), (17, "Cl", "Chlorine", 3, 17), (18, "Ar", "Argon", 3, 18), (19, "K", "Potassium", 4, 1), (20, "Ca", "Calcium", 4, 2)]
pt_body = """
<div class="card center" id="setup">
  <p style="font-size:1.1rem;margin-bottom:12px">10 questions on the first 20 elements. Choose what to practise:</p>
  <div class="row">
    <button class="btn" data-mode="sym">Symbol → Name</button>
    <button class="btn" data-mode="name">Name → Symbol</button>
    <button class="btn light" data-mode="num">Atomic number</button>
    <button class="btn light" data-mode="mix">Mixed</button>
  </div>
</div>
<div class="card center" id="game" hidden>
  <div class="stats"><span id="round"></span><span id="sc"></span></div>
  <div class="bar"><i id="prog"></i></div>
  <p class="msg" id="ask" style="font-size:1.2rem;color:var(--ink)"></p>
  <div class="big" id="q"></div>
  <div class="row" id="opts"></div>
  <div class="msg" id="msg"></div>
</div>
<div class="card center" id="done" hidden>
  <div class="big" id="result"></div><p id="final" style="font-size:1.15rem;margin-bottom:12px"></p>
  <div class="row"><button class="btn" id="again">Play again</button></div>
</div>
<div class="card" style="margin-top:16px">
  <p style="font-weight:800;margin-bottom:8px">The first 20 elements. Elements you answer correctly light up green.</p>
  <div class="pt" id="pt"></div>
</div>
"""
pt_css = """.pt{display:grid;grid-template-columns:repeat(18,1fr);gap:3px}
.el{aspect-ratio:1;border-radius:6px;background:#eef3f8;border:2px solid var(--line);display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:clamp(.5rem,1.8vw,.95rem);font-weight:900;line-height:1}
.el small{font-size:.65em;font-weight:700}.el.got{background:#cdeedb;border-color:var(--ok)}.el.now{background:var(--sun);border-color:#d8ac10}
"""
pt_js = "const EL=" + json.dumps(EL) + """;
const $=id=>document.getElementById(id);let qs=[],i=0,score=0,mode='sym';
EL.forEach(([n,s,nm,p,g])=>{const d=document.createElement('div');d.className='el';d.id='e'+n;d.style.gridRow=p;d.style.gridColumn=g;d.title=nm;d.innerHTML='<small>'+n+'</small>'+s;$('pt').appendChild(d)});
document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>start(b.dataset.mode));
function start(m){mode=m;qs=shuffle(EL).slice(0,10);i=0;score=0;$('setup').hidden=true;$('done').hidden=true;$('game').hidden=false;
 document.querySelectorAll('.el').forEach(e=>e.classList.remove('got','now'));show()}
function show(){const e=qs[i];const m=mode==='mix'?['sym','name','num'][i%3]:mode;let ask,q,ans,pool;
 if(m==='sym'){ask='What is the name of this element?';q=e[1];ans=e[2];pool=EL.map(x=>x[2])}
 else if(m==='name'){ask='What is the symbol for this element?';q=e[2];ans=e[1];pool=EL.map(x=>x[1])}
 else{ask='What is the atomic number of '+e[2]+'?';q=e[1];ans=String(e[0]);pool=EL.map(x=>String(x[0]))}
 $('round').textContent='Question '+(i+1)+' of 10';$('sc').textContent='Score '+score;$('prog').style.width=(i*10)+'%';$('ask').textContent=ask;$('q').textContent=q;$('msg').textContent='';
 document.querySelectorAll('.el.now').forEach(x=>x.classList.remove('now'));
 const opts=shuffle([ans,...shuffle(pool.filter(x=>x!==ans)).slice(0,3)]);$('opts').innerHTML='';
 opts.forEach(v=>{const o=document.createElement('button');o.className='choice';o.textContent=v;o.onclick=()=>pick(v,o,ans,e);$('opts').appendChild(o)})}
function pick(v,o,ans,e){document.querySelectorAll('#opts button').forEach(b=>{b.disabled=true;if(b.textContent===ans)b.classList.add('ok')});
 if(v===ans){score++;$('msg').textContent='Correct!';$('msg').className='msg ok';$('e'+e[0]).classList.add('got')}
 else{o.classList.add('bad');$('msg').textContent=e[2]+' is '+e[1]+', atomic number '+e[0]+'.';$('msg').className='msg bad';$('e'+e[0]).classList.add('now')}
 setTimeout(()=>{i++;i<10?show():finish()},1500)}
function finish(){$('game').hidden=true;$('done').hidden=false;$('result').textContent=(score>=8?'🏆 ':score>=5?'👍 ':'💪 ')+score+' / 10';
 $('final').textContent=score>=8?'Excellent! You know your elements.':score>=5?'Good work. Play again to learn the rest.':'Keep practising, you will get there.'}
$('again').onclick=()=>{$('done').hidden=true;$('setup').hidden=false};
"""

# ------------------------------------------------------------------ 4. Label the Heart
# Schematic front view of the heart (the person's right side is on the viewer's left, as in textbooks).
HEART_SVG = """<svg viewBox="0 0 500 540" class="heart" role="img" aria-label="Diagram of the human heart, front view in section, with numbered parts">
<defs><style>
.m{fill:#c25a5e;stroke:#5b1f2a;stroke-width:3;stroke-linejoin:round}
.b{fill:#5d82cf;stroke:#1d2b5c;stroke-width:3;stroke-linejoin:round}
.r{fill:#e0574f;stroke:#7a1f1c;stroke-width:3;stroke-linejoin:round}
.bn{fill:#5d82cf}.rn{fill:#e0574f}
.lf{fill:#fffaf2;stroke:#5b1f2a;stroke-width:2;stroke-linejoin:round}
.ch{stroke:#fffaf2;stroke-width:1.6;fill:none}
.pm{fill:#a84a4f;stroke:#5b1f2a;stroke-width:2}
</style></defs>
<path class="r" d="M418 210 L496 206 L496 228 L418 232 Z"/><path class="r" d="M418 246 L496 250 L496 272 L418 268 Z"/>
<path class="b" d="M8 150 L236 150 L236 176 L8 176 Z"/>
<path class="m" d="M118 205 C108 262 104 330 150 400 C190 456 250 494 300 516 C362 480 422 430 441 360 C456 300 450 240 425 205 Q402 186 360 190 L172 190 Q132 190 118 205 Z"/>

<path class="b" d="M106 286 L106 538 L142 538 L142 286 Z"/>
<path class="b" d="M134 214 Q134 202 148 202 L216 202 L216 298 L142 298 Q130 288 132 258 Z"/>
<path class="r" d="M306 204 L404 204 Q426 204 428 226 L428 278 L306 278 Z"/>
<path class="b" d="M142 320 L258 320 L262 344 L268 468 Q212 440 172 400 Q142 366 142 334 Z"/>
<path class="r" d="M286 300 L404 300 Q410 342 390 392 Q362 440 300 478 L296 400 Z"/>
<rect class="bn" x="150" y="294" width="62" height="30"/>
<rect class="rn" x="316" y="274" width="84" height="30"/>
<rect class="bn" x="109" y="276" width="30" height="20"/>
<rect class="rn" x="410" y="212" width="22" height="18"/><rect class="rn" x="410" y="248" width="22" height="18"/>
<ellipse class="pm" cx="190" cy="408" rx="13" ry="9"/><ellipse class="pm" cx="352" cy="408" rx="13" ry="9"/>
<path class="ch" d="M160 344 L186 400 M176 342 L190 400 M196 342 L194 400 M208 344 L198 401"/>
<path class="ch" d="M330 326 L348 400 M346 326 L352 400 M372 326 L356 400 M388 326 L360 401"/>
<path class="lf" d="M150 314 L162 314 L170 346 Z"/><path class="lf" d="M170 314 L192 314 L182 348 Z"/><path class="lf" d="M196 314 L212 314 L206 346 Z"/>
<path class="lf" d="M316 294 L356 294 L336 328 Z"/><path class="lf" d="M360 294 L400 294 L382 328 Z"/>
<path class="r" d="M296 54 L296 14 L314 14 L314 52 Z"/><path class="r" d="M326 50 L326 8 L344 8 L344 50 Z"/><path class="r" d="M358 54 L358 16 L376 16 L376 58 Z"/>
<path class="r" d="M262 306 L262 112 Q262 50 334 50 Q406 50 406 116 L406 196 L370 196 L370 120 Q368 88 334 88 Q298 88 298 118 L298 306 Z"/>
<rect class="rn" x="265" y="286" width="30" height="24"/>
<path class="lf" d="M266 298 Q273 288 280 298 Z M280 298 Q287 288 294 298 Z"/>
<path class="b" d="M222 332 L222 168 Q222 128 260 128 L496 128 L496 156 L268 156 Q262 156 262 170 L262 332 Z"/>
<rect class="bn" x="225" y="316" width="34" height="20"/>
<path class="lf" d="M224 326 Q232 314 241 326 Z M241 326 Q250 314 259 326 Z"/>
<path class="r" d="M370 126 L406 126 L406 158 L370 158 Z" style="stroke:none"/>
<path d="M370 126 L370 158 M406 126 L406 158" stroke="#7a1f1c" stroke-width="3"/>
<path class="b" d="M140 0 L180 0 L180 206 L140 206 Z"/>
<rect class="bn" x="143" y="194" width="34" height="18"/>
</svg>"""
HEART_PARTS = [
    ("Superior vena cava", 160, 40, "brings deoxygenated blood from the head and arms to the right atrium"),
    ("Aorta", 334, 68, "carries oxygenated blood from the left ventricle to the body"),
    ("Pulmonary artery", 242, 232, "carries deoxygenated blood from the right ventricle to the lungs"),
    ("Pulmonary veins", 472, 217, "bring oxygenated blood from the lungs to the left atrium"),
    ("Right atrium", 176, 248, "receives deoxygenated blood from the body"),
    ("Left atrium", 367, 240, "receives oxygenated blood from the lungs"),
    ("Tricuspid valve", 181, 330, "stops blood flowing back from the right ventricle to the right atrium"),
    ("Bicuspid (mitral) valve", 358, 312, "stops blood flowing back from the left ventricle to the left atrium"),
    ("Right ventricle", 222, 372, "pumps deoxygenated blood to the lungs"),
    ("Left ventricle", 380, 362, "has the thickest wall and pumps oxygenated blood to the whole body"),
    ("Septum", 281, 440, "wall that keeps oxygenated and deoxygenated blood apart"),
    ("Inferior vena cava", 124, 500, "brings deoxygenated blood from the lower body to the right atrium"),
]
heart_body = """
<div class="card">
  <p style="margin-bottom:10px"><b>How to play:</b> tap a label, then tap the number it belongs to. On a computer you can also drag a label onto a number. Front view of the heart cut open. The right side of the heart is on your left, as in your textbook. Blue shows deoxygenated blood and red shows oxygenated blood.</p>
  <div class="hwrap">
    <div class="hpic" id="hpic">HEART</div>
    <div><div class="labels" id="labels"></div>
      <div class="msg" id="msg"></div>
      <div class="row"><button class="btn light" id="reset">Start again</button><button class="btn" id="show">Show answers</button></div>
    </div>
  </div>
</div>
<div class="card" id="facts" style="margin-top:16px" hidden><b>What each part does</b><ol id="factlist" style="margin-top:8px;line-height:1.7;padding-left:22px"></ol></div>
""".replace("HEART", HEART_SVG)
heart_css = """.hwrap{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:18px;align-items:start}
@media(max-width:700px){.hwrap{grid-template-columns:1fr}}
.hpic{position:relative}.heart{width:100%;height:auto}
.pin{position:absolute;transform:translate(-50%,-50%);width:34px;height:34px;border-radius:50%;background:var(--sun);border:3px solid var(--ink);font-weight:900;font-size:.95rem;display:flex;align-items:center;justify-content:center}
.pin.done{background:var(--ok);color:#fff}.pin.drop{outline:4px dashed var(--ink)}
.labels{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:10px}
.lab{background:#fff;border:3px solid var(--line);border-radius:12px;padding:8px 12px;font-weight:800;font-size:.95rem;user-select:none}
.lab.sel{border-color:var(--ink);background:var(--sun)}.lab.used{opacity:.35;text-decoration:line-through;pointer-events:none}
.tagline{position:absolute;transform:translate(-50%,0);background:#fff;border:2px solid var(--ok);border-radius:8px;padding:1px 6px;font-size:.7rem;font-weight:800;white-space:nowrap;pointer-events:none}
"""
heart_js = "const PARTS=" + json.dumps(HEART_PARTS) + """;
const $=id=>document.getElementById(id);let sel=null,done=0;const order=shuffle(PARTS.map((_,k)=>k));
function build(){$('hpic').querySelectorAll('.pin,.tagline').forEach(x=>x.remove());$('labels').innerHTML='';done=0;sel=null;$('msg').textContent='';$('facts').hidden=true;
 order.forEach((k,n)=>{const [name,x,y]=PARTS[k];const p=document.createElement('button');p.className='pin';p.textContent=n+1;p.dataset.k=k;
  p.style.left=(x/500*100)+'%';p.style.top=(y/540*100)+'%';p.setAttribute('aria-label','Part '+(n+1));p.onclick=()=>drop(p);
  p.ondragover=e=>{e.preventDefault();p.classList.add('drop')};p.ondragleave=()=>p.classList.remove('drop');
  p.ondrop=e=>{e.preventDefault();p.classList.remove('drop');const b=document.querySelector('.lab[data-k="'+e.dataTransfer.getData('text')+'"]');if(b){choose(b);drop(p)}};$('hpic').appendChild(p)});
 shuffle(PARTS.map((_,k)=>k)).forEach(k=>{const b=document.createElement('button');b.className='lab';b.textContent=PARTS[k][0];b.dataset.k=k;b.draggable=true;
  b.onclick=()=>choose(b);b.ondragstart=e=>{e.dataTransfer.setData('text',k);choose(b)};$('labels').appendChild(b)})}
function choose(b){document.querySelectorAll('.lab.sel').forEach(x=>x.classList.remove('sel'));sel=b;b.classList.add('sel');$('msg').textContent='Now tap the number for: '+b.textContent;$('msg').className='msg'}
function place(p,k){p.classList.add('done');p.disabled=true;const t=document.createElement('span');t.className='tagline';t.textContent=PARTS[k][0];
 const px=PARTS[k][1]/500;t.style.left=p.style.left;t.style.top='calc('+p.style.top+' + 18px)';if(px>.8)t.style.top='calc('+p.style.top+' - 42px)';t.style.transform=px>.8?'translate(-100%,0)':px<.2?'translate(-12px,0)':'translate(-50%,0)';$('hpic').appendChild(t)}
function drop(p){if(!sel){$('msg').textContent='Tap a label first.';$('msg').className='msg';return}
 if(sel.dataset.k===p.dataset.k){const k=+p.dataset.k;place(p,k);sel.classList.remove('sel');sel.classList.add('used');done++;
  $('msg').textContent='Correct! The '+PARTS[k][0].toLowerCase()+' '+PARTS[k][3]+'.';$('msg').className='msg ok';sel=null;
  if(done===PARTS.length){$('msg').textContent='🏆 You labelled the whole heart! Read what each part does below.';showFacts()}}
 else{$('msg').textContent='Not that one. Try another number.';$('msg').className='msg bad'}}
function showFacts(){$('factlist').innerHTML=PARTS.map(p=>'<li><b>'+p[0]+'</b>: '+p[3]+'.</li>').join('');$('facts').hidden=false}
$('reset').onclick=build;
$('show').onclick=()=>{document.querySelectorAll('.pin:not(.done)').forEach(p=>place(p,+p.dataset.k));document.querySelectorAll('.lab').forEach(b=>b.classList.add('used'));showFacts();$('msg').textContent='Here are all the answers. Press Start again to try yourself.';$('msg').className='msg'};
build();
"""

GAMES = [
    ("spelling-match.html", "Spelling Match", "Free Spelling Game for Grade 1 and 2 Kids: Picture Word Match | Learn & Grow",
     "Free online spelling game for Grade 1 and 2: look at the picture, hear the word and tap the letters to spell it. CVC and 4–5 letter words. No login.",
     "Look at the picture, listen to the word and spell it with the letter tiles.", ["Grade 1–2", "English", "Phonics"],
     spell_body, spell_js, spell_css,
     [("Phonics CVC Words worksheet (Grade 1–2)", "../pages/grade-1-2-worksheets.html"), ("Nursery and KG letter games", "../kids-games.html")], "🔤"),
    ("times-tables-race.html", "Times-Tables Race", "Times Tables Game Online Free: 60-Second Race (Grade 3–5) | Learn & Grow",
     "Free times tables game for Grade 3, 4 and 5. Pick tables 2 to 12 and answer as many as you can in 60 seconds. Shows the facts to practise. No login.",
     "Choose your tables and race the clock. Every right answer moves your car closer to the flag.", ["Grade 3–5", "Maths", "Times tables 2–12"],
     tt_body, tt_js, tt_css,
     [("Times Tables 2, 5 and 10 worksheet", "../pages/grade-3-5-worksheets.html"), ("Multiplication and Division worksheet", "../pages/grade-3-5-worksheets.html")], "✖️"),
    ("periodic-table-quiz.html", "Periodic Table Quiz", "Periodic Table Quiz: First 20 Elements, Symbols and Atomic Numbers | Learn & Grow",
     "Free periodic table quiz on the first 20 elements: symbols, names and atomic numbers. For Grade 7–8, Class 9 Chemistry (Sindh, Punjab, FBISE) and O Level. No login.",
     "Learn the symbols, names and atomic numbers of the first 20 elements, and watch the table fill up as you get them right.",
     ["Grade 7–8", "Class 9 Chemistry", "O Level / IGCSE"], pt_body, pt_js, pt_css,
     [("Atoms, Elements and Compounds worksheet (Grade 8)", "../pages/grade-6-8-worksheets.html"), ("Class 9 Chemistry chapter tests and quizzes", "../pages/index.html")], "⚗️"),
    ("label-the-heart.html", "Label the Heart", "Label the Heart Game: Parts of the Human Heart Quiz (Class 9–10 Biology) | Learn & Grow",
     "Free label-the-heart game: match 12 parts of the human heart, including chambers, valves, aorta, vena cava and pulmonary vessels. For Grade 7–8, Class 9–10 Biology and O Level. No login.",
     "Put the 12 labels in the right places on the heart, then read what each part does.", ["Grade 7–8", "Class 9–10 Biology", "O Level / IGCSE"],
     heart_body, heart_js, heart_css,
     [("Class 10 Biology chapter tests (Sindh Board)", "../pages/index.html"), ("Human Digestive System worksheet (Grade 7)", "../pages/grade-6-8-worksheets.html")], "❤️"),
]

for slug, name, title, desc, lead, tags, body, js, css, more, icon in GAMES:
    page(slug, title, desc, name, E(lead), tags, body, js, more, css)

# ------------------------------------------------------------------ hub
cards = [("../kids-games.html", "🧸", "Nursery and KG Games", "Counting, colours, shapes, English letters and Urdu letters", "Ages 3–5")] + \
        [(g[0], g[10], g[1], g[4], ' · '.join(g[5][:2]) if 'Grade' in g[5][0] and 'Class' in g[5][1] else g[5][0]) for g in GAMES]
hub_body = '<div class="grid">' + "".join(
    f'<a class="game" href="{E(h)}"><span class="ic">{ic}</span><b>{E(n)}</b><span>{E(d)}</span><em>{E(lv)}</em></a>' for h, ic, n, d, lv in cards) + "</div>"
hub_css = """.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px}
.game{display:flex;flex-direction:column;gap:6px;background:#fff;border-radius:18px;padding:18px;text-decoration:none;box-shadow:0 3px 0 var(--line);border:3px solid transparent}
.game:hover{border-color:var(--sun)}.game .ic{font-size:2.6rem}.game b{font-size:1.2rem}.game em{font-style:normal;font-weight:800;background:var(--sky);border-radius:999px;padding:2px 10px;align-self:flex-start;font-size:.85rem}
"""
page("index.html", "Free Learning Games for Kids and Students in Pakistan | Learn & Grow Academy",
     "Free online learning games: spelling, times tables, periodic table and label the heart, plus Nursery and KG games. For Grade 1 to Class 10. No login, no ads.",
     "Learning Games", "Free games to practise what you learn in class. Pick one and play.", ["Nursery to Class 10", "Free", "No login"],
     hub_body, "", [("All worksheets and pages", "../pages/index.html"), ("Exam prep: chapter tests and model papers", "../index.html#exam-prep")], hub_css)
print("games built:", ", ".join(g[0] for g in GAMES), "+ index.html")
