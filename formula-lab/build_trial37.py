"""Trial 37: trial 36 plus a Fourier harmonic editor in WAVE (from the user's Fourier Synthesizer Engine file).
The editor writes a WAVE table (FOURIER · Harmonic Draw); frames A and B morph along WAVE's SCAN.
Every addition is inside Formula markers, so the live page is unchanged outside them.
usage: python3 build_trial37.py <live index.html> <lab032.html> <lab worklet js> <lab meta json> <out html>
"""
import subprocess, sys
live, labhtml, labw, labmeta, out = sys.argv[1:6]
subprocess.run(['python3', '/tmp/mh/build_trial36.py', live, labhtml, labw, labmeta, '/tmp/mh/_t36.html'], check=True, capture_output=True)
s = open('/tmp/mh/_t36.html', encoding='utf8').read()

def R(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (a[:80], c); s = s.replace(a, b)

# 1. a WAVE engine for drawn harmonics: level and phase per harmonic, frame A to frame B along the scan position
R("const E={};", "const E={};/*F{*/E.fourier=(p,m)=>{const a=(p&&p.A)||{},b=(p&&p.B)||{},n=Math.min(MAXH,Math.max((a.a||[]).length,(b.a||[]).length)),A=new Float64Array(n+2),P=new Float64Array(n+2);for(let h=1;h<=n;h++){const aa=+(a.a||[])[h-1]||0,ab=+(b.a||[])[h-1]||0,pa=+(a.p||[])[h-1]||0,pb=+(b.p||[])[h-1]||0;A[h]=aa+(ab-aa)*m;P[h]=pa+(pb-pa)*m}let any=false;for(let h=1;h<=n;h++)if(A[h])any=true;if(!any)A[1]=1e-9;return fromHarmonics(A,P)};/*}F*/")
# 2. the harmonics are saved with WAVE's settings (and so with each Mosaic preset)
R("fmRatio:2,motion:null};", "fmRatio:2,motion:null/*F{*/,harm:null/*}F*/};")
R("const waveSignature=()=>JSON.stringify([S.table,S.scan,S.M1,S.M2,S.M3,S.M4]);",
  "const waveSignature=()=>JSON.stringify([S.table,S.scan,S.M1,S.M2,S.M3,S.M4/*F{*/,S.table==='FOURIER'?S.harm:0/*}F*/]);")
# 3. the table itself, added after the starter presets are made (so no new preset appears)
R("root.__WT_STARTER_NAMES=new Set(starters.map(s=>s.name));",
  "root.__WT_STARTER_NAMES=new Set(starters.map(s=>s.name));/*F{*/{const HD=n=>({a:Array.from({length:16},(_,i)=>n==='sq'?((i+1)%2?1/(i+1):0):1/(i+1)),p:Array(16).fill(0)});root.__WT_HARM_DEFAULT={A:HD('saw'),B:HD('sq')};const def={id:'FOURIER',name:'Harmonic Draw',bank:'Fourier',category:'Fourier',engine:'fourier',align:false,frames:64};Object.defineProperty(def,'params',{enumerable:true,get(){return S.harm||root.__WT_HARM_DEFAULT}});BANKJSON.tables.push(def);bank.byId.FOURIER=def}/*}F*/")
R("function syncUI(){if(!page)return;",
  "/*F{*/root.__WT_H={S,changed(){save();commit('harm');dirty=fallDirty=true;rebuildSoon()}};/*}F*/function syncUI(){if(!page)return;")

# 4. the editor on the WAVE page
UI = r"""<!--F{--><script id="wave-harmonics">/* WAVE · HARMONICS: the Fourier Synthesizer Engine as a WAVE table editor. */
(function(){
const N=16,COLS=12,ROWS=8;let lastNote=null;
{const P=Engine.prototype,o=P.noteOn;P.noteOn=function(id,note){if(Number.isFinite(note))lastNote=note;return o.apply(this,arguments)}}
const H=()=>window.__WT_H,S=()=>H()&&H().S;
const clone=o=>JSON.parse(JSON.stringify(o));
const SHAPES={sine:n=>[n===1?1:0,0],square:n=>[n%2?1/n:0,0],sawtooth:n=>[1/n,0],triangle:n=>[n%2?1/(n*n):0,((n-1)/2)%2===1?Math.PI:0],organ:n=>[[1,2,3,4,6,8].includes(n)?.8/Math.sqrt(n):0,0],none:()=>[0,0]};
let seen='',frame='A',on=false,ghosts=true,motion=true,hot=0,offset=0,last=performance.now(),root=null,cv=null;
function harm(){const s=S();if(!s.harm)s.harm=clone(window.__WT_HARM_DEFAULT);return s.harm}
function hz(){const s=S(),n=lastNote==null?57:lastNote;return 440*Math.pow(2,(n+((s&&s.octave)||0)*12-69)/12)}
function useTable(){const sel=document.getElementById('wt-table');if(sel&&sel.value!=='FOURIER'){sel.value='FOURIER';sel.dispatchEvent(new Event('change'))}}
function changed(){useTable();H().changed();paint()}
function shape(k){const h=harm(),f=h[frame];for(let n=1;n<=N;n++){const[a,p]=SHAPES[k](n);f.a[n-1]=a;f.p[n-1]=p}for(const b of root.querySelectorAll('[data-shape]'))b.classList.toggle('on',b.dataset.shape===k);changed()}
function readouts(){const h=harm(),s=S(),m=Math.max(0,Math.min(1,+(s&&s.scan)||0));let sq=0;const terms=[];for(let n=1;n<=N;n++){const a0=+h.A.a[n-1]||0,a1=+h.B.a[n-1]||0,p0=+h.A.p[n-1]||0,p1=+h.B.p[n-1]||0,a=a0+(a1-a0)*m,ph=p0+(p1-p0)*m;if(a>0.005){sq+=a*a;const deg=Math.round(ph*180/Math.PI);terms.push(a.toFixed(2)+'·sin('+(n===1?'ωt':n+'ωt')+(deg?' + '+deg+'°':'')+')')}}const rms=Math.sqrt(.5*sq);root.querySelector('#wh-rms').textContent=rms.toFixed(3);root.querySelector('#wh-db').textContent='('+(rms>1e-4?(20*Math.log10(rms)).toFixed(1):'−∞')+' dBFS)';root.querySelector('#wh-series').textContent=terms.length?'y(t) = '+terms.join(' + '):'y(t) = 0'}
function paint(){if(!root)return;readouts();const h=harm(),f=h[frame],base=hz();
 root.querySelectorAll('.wh-card').forEach((c,i)=>{const a=+f.a[i]||0,p=+f.p[i]||0;c.querySelector('[data-k=a]').value=a;c.querySelector('[data-k=p]').value=p;c.querySelector('.wh-av').textContent=a.toFixed(2);c.querySelector('.wh-pv').textContent=Math.round(p*180/Math.PI)+'°';c.querySelector('.wh-hz').textContent=Math.round(base*(i+1))+' Hz'});
 for(const b of root.querySelectorAll('[data-frame]'))b.classList.toggle('on',b.dataset.frame===frame);
 root.querySelector('#wh-ghost').classList.toggle('on',ghosts);root.querySelector('#wh-motion').classList.toggle('on',motion);
 const sc=document.getElementById('wt-scan');if(sc){root.querySelector('#wh-morph').value=sc.value;root.querySelector('#wh-morph-v').textContent=(+sc.value).toFixed(2)}}
function show(v){on=v;root.hidden=!on;{const q=document.getElementById('wt-harm-open');if(q)q.classList.toggle('on',on)}document.getElementById('wt-harm').textContent=(on?'▾':'▸')+' HARMONICS · FOURIER EDITOR';
 if(on){const s=S();useTable();if(s&&!s.on){const b=document.getElementById('wt-on');if(b)b.click()}paint();setTimeout(()=>{const pg=document.querySelector('.page-wt'),f=root.parentNode,hd=document.querySelector('.page-wt .wtp-head');if(pg&&f){const top=f.getBoundingClientRect().top-pg.getBoundingClientRect().top+pg.scrollTop-(hd?hd.offsetHeight+44:0);pg.scrollTo({top:Math.max(0,top),behavior:'smooth'})}},30)}}
function build(){const head=document.querySelector('.page-wt .wtp-head'),vis=document.querySelector('.page-wt .wtp-vis'),body=document.querySelector('.page-wt .wtp-body');if(!head||!vis||!body||!H())return false;
 const fold=document.createElement('div');fold.className='wh-fold wtp-card';const b=document.createElement('button');b.id='wt-harm';b.type='button';b.textContent='▸ HARMONICS · FOURIER EDITOR';b.title='Fourier harmonic editor: draw the level and phase of each harmonic. Plays through WAVE.';fold.appendChild(b);b.onclick=()=>show(!on);
 root=document.createElement('div');root.className='wh';root.hidden=true;fold.appendChild(root);
 let cards='';for(let n=1;n<=N;n++)cards+=`<div class="wh-card" data-n="${n}"><div class="wh-top"><b>H${n} · ${n}f</b><span class="wh-hz"></span></div><div class="wh-row"><span>LVL</span><input type="range" min="0" max="1" step="0.01" data-k="a" aria-label="Harmonic ${n} level"><span class="wh-av"></span></div><div class="wh-row"><span>PH</span><input type="range" min="0" max="6.28318" step="0.01" data-k="p" aria-label="Harmonic ${n} phase"><span class="wh-pv"></span></div></div>`;
 root.innerHTML=`<div class="wh-bar"><h4>HARMONICS · FOURIER</h4><button id="wh-ghost" type="button" title="Show each harmonic as its own wave">SHOW HARMONICS</button><button id="wh-motion" type="button" title="Waves travel at the speed of the note">MOTION</button><span class="wh-sp"></span><span class="wh-l">FRAME</span><span class="wh-seg"><button type="button" data-frame="A">A</button><button type="button" data-frame="B">B</button></span><span class="wh-l">MORPH A→B</span><input id="wh-morph" type="range" min="0" max="1" step="0.001" aria-label="Morph from frame A to frame B (WAVE scan position)"><b id="wh-morph-v"></b></div>
 <canvas id="wh-scope" aria-label="Harmonics layered and their sum"></canvas>
 <div class="wh-read"><span><i>WAVE ENERGY (RMS)</i> <b id="wh-rms">0.000</b> <em id="wh-db">(−∞ dBFS)</em></span><span class="wh-ser"><i>SERIES</i> <code id="wh-series">y(t) = 0</code></span></div>
 <div class="wh-bar"><span class="wh-l">START</span><span class="wh-seg"><button type="button" data-shape="sine">SINE</button><button type="button" data-shape="square">SQUARE</button><button type="button" data-shape="sawtooth">SAW</button><button type="button" data-shape="triangle">TRI</button><button type="button" data-shape="organ">ORGAN</button></span><button type="button" class="wh-clear" data-shape="none">CLEAR</button><span class="wh-sp"></span><small>Plays through WAVE: keys, SEQ, filter, envelopes and FX</small></div>
 <div class="wh-grid">${cards}</div>`;
 body.after(fold);{const card=document.querySelector('.page-wt .wtp-table');if(card){card.style.position=card.style.position||'relative';const q=document.createElement('button');q.type='button';q.id='wt-harm-open';q.textContent='HARMONICS';q.title='Open the Fourier harmonic editor (below)';q.onclick=()=>{show(true)};card.appendChild(q)}}cv=root.querySelector('#wh-scope');
 root.querySelector('#wh-ghost').onclick=()=>{ghosts=!ghosts;paint()};root.querySelector('#wh-motion').onclick=()=>{motion=!motion;paint()};
 for(const x of root.querySelectorAll('[data-frame]'))x.onclick=()=>{frame=x.dataset.frame;for(const y of root.querySelectorAll('[data-shape]'))y.classList.remove('on');paint()};
 for(const x of root.querySelectorAll('[data-shape]'))x.onclick=()=>shape(x.dataset.shape);
 root.querySelector('#wh-morph').oninput=e=>{useTable();const sc=document.getElementById('wt-scan');if(sc){sc.value=e.target.value;sc.dispatchEvent(new Event('input'))}paint()};
 root.querySelectorAll('.wh-card').forEach((c,i)=>{c.onmouseenter=()=>{hot=i+1;c.classList.add('hot')};c.onmouseleave=()=>{hot=0;c.classList.remove('hot')};
  c.oninput=e=>{const k=e.target.dataset.k;if(!k)return;harm()[frame][k][i]=+e.target.value;for(const y of root.querySelectorAll('[data-shape]'))y.classList.remove('on');changed()}});
 const st=document.createElement('style');st.textContent=`
.wh{display:flex;flex-direction:column;gap:6px;margin-top:6px}.wh[hidden]{display:none}
.wh h4{margin:0 6px 0 0}.wh-bar{display:flex;align-items:center;gap:6px;flex-wrap:wrap}.wh-sp{flex:1}.wh-l{font-size:9px;letter-spacing:.14em;color:var(--dim)}
.wh-bar>button,.wh-seg button{background:#18191b;color:var(--dim);border:1px solid var(--line-2,#3a3d42);border-radius:4px;padding:3px 8px;font-size:9px;letter-spacing:.1em;cursor:pointer}
.wh-bar>button.on,.wh-seg button.on,
.wh-seg{display:inline-flex;gap:3px}.wh-fold{margin-top:8px}#wt-harm-open{position:absolute;top:6px;right:8px;background:#18191b;color:var(--text);border:1px solid var(--line-2,#3a3d42);border-radius:4px;padding:2px 7px;font:inherit;font-size:9px;letter-spacing:.12em;cursor:pointer}#wt-harm-open:hover,#wt-harm-open.on{border-color:var(--accent,#e2a84a);color:var(--accent,#e2a84a)}#wt-harm{background:none;border:0;padding:2px 0;color:var(--dim);font:inherit;font-size:10px;font-weight:600;letter-spacing:.14em;cursor:pointer}#wt-harm:hover{color:var(--text)}.wh .wh-clear{color:#e07a7a;border-color:#6b2c2c}.wh .wh-clear:hover{background:#6b2c2c;color:#fff}
.wh small{color:var(--dim);font-size:9px}#wh-morph{width:120px;accent-color:var(--accent,#e2a84a)}#wh-morph-v{font:10px var(--mono,monospace);color:var(--accent,#e2a84a);min-width:30px}
#wh-scope{width:100%;height:170px;display:block;background:#090a0c;border:1px solid #232831;border-radius:4px}
.wh-read{display:flex;gap:18px;align-items:center;padding:5px 8px;border:1px solid var(--line);border-radius:4px;background:#0c0d0f;font:10px var(--mono,monospace);white-space:nowrap}.wh-read i{font-style:normal;color:var(--dim);letter-spacing:.1em;font-size:9px;font-family:var(--font,sans-serif)}.wh-read b{color:#6ee0d2}.wh-read em{font-style:normal;color:var(--dim)}.wh-ser{flex:1;min-width:0;overflow-x:auto;scrollbar-width:thin}.wh-ser code{color:var(--accent,#e2a84a);font:inherit}
.wh-grid{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:8px}
.wh-card{background:#0c0d0f;border:1px solid var(--line);border-radius:4px;padding:6px 8px 8px}.wh-card.hot{border-color:var(--accent,#e2a84a)}
.wh-top{display:flex;justify-content:space-between;font-size:9px;letter-spacing:.06em}.wh-top b{color:var(--accent,#e2a84a)}.wh-hz{color:var(--dim)}
.wh-row{display:grid;grid-template-columns:20px minmax(0,1fr) 32px;gap:6px;align-items:center;margin-top:7px;font-size:8px;letter-spacing:.1em;color:var(--dim)}.wh-row span:last-child{font-family:var(--mono,monospace);color:var(--text);text-align:right}
.wh-card input{width:100%;margin:0;accent-color:var(--accent,#e2a84a);height:16px}`;
 document.head.appendChild(st);requestAnimationFrame(draw);return true}
function draw(now){requestAnimationFrame(draw);const dt=Math.min(.1,(now-last)/1000);last=now;if(!on||!cv||!cv.offsetParent)return;
 if(motion){let f=hz();while(f<220)f*=2;while(f>=440)f/=2;offset+=(f/220)*0.035}
 const r=cv.getBoundingClientRect(),dpr=window.devicePixelRatio||1,W=Math.max(10,Math.round(r.width*dpr)),Hh=Math.max(10,Math.round(r.height*dpr));if(cv.width!==W||cv.height!==Hh){cv.width=W;cv.height=Hh}
 const g=cv.getContext('2d'),cy=Hh/2,sy=Hh*.34,cyc=2,h=harm(),s=S(),m=Math.max(0,Math.min(1,+(s&&s.scan)||0)),A=new Float64Array(N+1),P=new Float64Array(N+1);
 {const k=JSON.stringify(h)+lastNote+(s&&s.scan)+(s&&s.octave);if(k!==seen){seen=k;paint()}}
 for(let n=1;n<=N;n++){const a0=+h.A.a[n-1]||0,a1=+h.B.a[n-1]||0,p0=+h.A.p[n-1]||0,p1=+h.B.p[n-1]||0;A[n]=a0+(a1-a0)*m;P[n]=p0+(p1-p0)*m}
 g.fillStyle='#090a0c';g.fillRect(0,0,W,Hh);g.strokeStyle='#1a1e26';g.lineWidth=1;g.beginPath();for(let i=1;i<COLS;i++){const x=Math.round(i*W/COLS)+.5;g.moveTo(x,0);g.lineTo(x,Hh)}for(let j=1;j<ROWS;j++){const y=Math.round(j*Hh/ROWS)+.5;g.moveTo(0,y);g.lineTo(W,y)}g.stroke();
 g.strokeStyle='#2f3540';g.lineWidth=1.5;g.beginPath();g.moveTo(0,cy);g.lineTo(W,cy);g.stroke();
 const step=2*dpr;
 if(ghosts)for(let n=1;n<=N;n++){if(A[n]<=.005)continue;const hl=hot===n;g.strokeStyle=hl?`hsl(${(n*32)%360},75%,62%)`:`hsla(${(n*32)%360},75%,60%,${hot?.12:.28})`;g.lineWidth=(hl?2.4:1.25)*dpr;g.beginPath();for(let x=0;x<=W;x+=step){const t=x/W*cyc*Math.PI*2,y=cy-A[n]*Math.sin(n*t+P[n]+-n*offset)*sy;x?g.lineTo(x,y):g.moveTo(x,y)}g.stroke()}
 g.strokeStyle='#e2a84a';g.lineWidth=3*dpr;g.lineJoin='round';g.beginPath();const lim=cy-4*dpr;
 for(let x=0;x<=W;x+=dpr){const t=x/W*cyc*Math.PI*2;let v=0;for(let n=1;n<=N;n++)if(A[n])v+=A[n]*Math.sin(n*t+P[n]+-n*offset);let d=v*sy;const k=lim*.9;if(Math.abs(d)>k)d=Math.sign(d)*(k+(lim-k)*Math.tanh((Math.abs(d)-k)/(lim-k)));x?g.lineTo(x,cy-d):g.moveTo(x,cy-d)}g.stroke()}
const iv=setInterval(()=>{try{if(build())clearInterval(iv)}catch(e){clearInterval(iv);console.error('WAVE harmonics:',e)}},300);
})();</script><!--}F-->"""
R('<script id="user-safety">', UI + '<script id="user-safety">')
open(out, 'w', encoding='utf8').write(s)
print('built', out, len(s))
