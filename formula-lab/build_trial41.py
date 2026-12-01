"""Trial 39 (built on trial 38): trial 36 plus a Fourier harmonic editor in WAVE (from the user's Fourier Synthesizer Engine file).
The editor writes a WAVE table (FOURIER · Harmonic Draw); frames A and B morph along WAVE's SCAN.
Every addition is inside Formula markers, so the live page is unchanged outside them.
usage: python3 build_trial37.py <live index.html> <lab032.html> <lab worklet js> <lab meta json> <out html>
"""
import subprocess, sys
live, labhtml, labw, labmeta, out = sys.argv[1:6]
subprocess.run(['python3', '/tmp/mh/w41/b36.py', live, labhtml, labw, labmeta, '/tmp/mh/w41/_t36.html'], check=True, capture_output=True)
s = open('/tmp/mh/w41/_t36.html', encoding='utf8').read()

def R(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (a[:80], c); s = s.replace(a, b)

# 1. a WAVE engine for drawn harmonics: level and phase per harmonic, frame A to frame B along the scan position
R("const E={};", "const E={};/*F{*/const fxShapeC=(s,k)=>s==='square'?(k%2?[1/k,0]:null):s==='saw'?[1/k,0]:s==='tri'?(k%2?[1/(k*k),((k-1)/2)%2?Math.PI:0]:null):(k===1?[1,0]:null);const fxExpC=(f,M)=>{const re=new Float64Array(M+1),im=new Float64Array(M+1),a=(f&&f.a)||[],p=(f&&f.p)||[],w=(f&&f.w)||[];for(let n=1;n<=a.length;n++){const A=+a[n-1]||0;if(!A)continue;const P=+p[n-1]||0,sh=w[n-1]||'sine';for(let k=1;n*k<=M;k++){if(sh==='sine'&&k>1)break;const c=fxShapeC(sh,k);if(!c)continue;const q=k*P+c[1],h=n*k;re[h]+=A*c[0]*Math.cos(q);im[h]+=A*c[0]*Math.sin(q)}}return[re,im]};E.fourier=(p,m)=>{const F=(p&&p.F&&p.F.length)?p.F:[(p&&p.A)||{},(p&&p.B)||{}],K=F.length,x=Math.max(0,Math.min(1,m))*(K-1),i=Math.min(K-2,Math.max(0,Math.floor(x))),t=K>1?x-i:0,M=256,ea=fxExpC(F[i],M),eb=fxExpC(F[Math.min(K-1,i+1)],M),A=new Float64Array(M+2),P=new Float64Array(M+2);let any=false;for(let h=1;h<=M;h++){const re=ea[0][h]+(eb[0][h]-ea[0][h])*t,im=ea[1][h]+(eb[1][h]-ea[1][h])*t;A[h]=Math.hypot(re,im);P[h]=Math.atan2(im,re);if(A[h])any=true}if(!any)A[1]=1e-9;return fromHarmonics(A,P)};/*}F*/")
# 2. the harmonics are saved with WAVE's settings (and so with each Mosaic preset)
R("fmRatio:2,motion:null};", "fmRatio:2,motion:null/*F{*/,harm:null/*}F*/};")
R("const waveSignature=()=>JSON.stringify([S.table,S.scan,S.M1,S.M2,S.M3,S.M4]);",
  "const waveSignature=()=>JSON.stringify([S.table,S.scan,S.M1,S.M2,S.M3,S.M4/*F{*/,S.table==='FOURIER'?S.harm:0/*}F*/]);")
# 3. the table itself, added after the starter presets are made (so no new preset appears)
R("root.__WT_STARTER_NAMES=new Set(starters.map(s=>s.name));",
  "root.__WT_STARTER_NAMES=new Set(starters.map(s=>s.name));/*F{*/{const HD=n=>({a:Array.from({length:16},(_,i)=>n==='sq'?((i+1)%2?1/(i+1):0):1/(i+1)),p:Array(16).fill(0)});root.__WT_HARM_DEFAULT={F:[HD('saw'),HD('sq')]};const def={id:'FOURIER',name:'Harmonic Draw',bank:'Fourier',category:'Fourier',engine:'fourier',align:false,frames:64};Object.defineProperty(def,'params',{enumerable:true,get(){return S.harm||root.__WT_HARM_DEFAULT}});BANKJSON.tables.push(def);bank.byId.FOURIER=def;const RC={'sub-saw':['Sub-Reinforced Saw','SUB SAW',[[1,'sine',1,0],[2,'saw',.65,0],[3,'saw',.30,180]]],'acid-hollow':['Hollow Acid Square','ACID',[[1,'square',1,0],[2,'tri',.45,90],[4,'square',.25,180]]],'pwm-dual':['PWM-Style Dual Pulse','PWM',[[1,'saw',1,0],[2,'saw',.85,135]]],'glass-bell':['FM Glass Bell','GLASS BELL',[[1,'sine',1,0],[3,'tri',.55,45],[7,'sine',.40,180]]],'rhodes-tine':['Electric Tine (Rhodes)','TINE',[[1,'sine',1,0],[2,'sine',.40,0],[7,'tri',.22,90]]],'gamelan':['Gamelan / Gong','GAMELAN',[[1,'tri',.90,0],[5,'square',.45,60],[8,'saw',.30,210]]],'hammond':['Hammond Drawbar (888000008)','HAMMOND',[[1,'sine',1,0],[2,'sine',1,0],[3,'sine',1,0],[8,'sine',.85,0]]],'vocal-aah':['Vocal “Aah” Formant','AAH',[[1,'saw',.85,0],[4,'tri',.70,0],[6,'sine',.50,180]]]};root.__WT_FX_RECIPES=RC;const SH={organ:['Organ',n=>[[1,2,3,4,6,8].includes(n)?.8/Math.sqrt(n):0,0]],pulse:['Pulse 25%',n=>{const v=Math.sin(n*Math.PI*.25)/n/Math.sin(Math.PI*.25);return[Math.abs(v),v<0?Math.PI:0]}],even:['Even Harmonics',n=>[n===1?1:(n%2?0:1/n),0]],brass:['Brass',n=>[Math.pow(n,-.6),0]],reed:['Reed',n=>[n%2?1/n:.25/n,0]],vowel:['Vowel Formant',n=>[Math.min(1,.55*Math.exp(-Math.pow(n-1,2))+Math.exp(-Math.pow((n-5)/1.6,2))+.45*Math.exp(-Math.pow((n-11)/2,2))),0]],comb:['Comb Saw',n=>[n%3===0?0:1/n,0]]};const add=(id,name,fr)=>{const d={id,name,bank:'Fourier',category:'Fourier',engine:'fourier',align:false,frames:64,params:{F:[fr,JSON.parse(JSON.stringify(fr))]}};BANKJSON.tables.push(d);bank.byId[id]=d;const st=Object.assign({name:'WT '+name,table:d},starterCfg(d));starters.push(st);starterByName.set(st.name,st);root.__WT_STARTERS_STATES.push({name:st.name,wtLab:Object.assign({},D,st.cfg,{on:true}),layers:{A:{osc:[{level:0},{level:0},{level:0}]},B:{enabled:false}}});if(st.dest!=='Signature')root.__WT_STARTERS_DEST[k(st.name)]=st.dest;root.__WT_STARTER_NAMES.add(st.name)};for(const k in RC){const fr={a:Array(16).fill(0),p:Array(16).fill(0),w:Array(16).fill('sine')};for(const[h,w,a,dg]of RC[k][2]){fr.a[h-1]=a;fr.p[h-1]=dg*Math.PI/180;fr.w[h-1]=w}add('FOURIER-'+k.toUpperCase(),RC[k][0],fr)}for(const k in SH){const fr={a:[],p:[],w:Array(16).fill('sine')};for(let n=1;n<=16;n++){const[a,ph]=SH[k][1](n);fr.a.push(a);fr.p.push(ph)}add('FOURIER-'+k.toUpperCase(),SH[k][0],fr)}}/*}F*/")
R("function syncUI(){if(!page)return;",
  "/*F{*/root.__WT_H={S,bank,changed(light){save();commit('harm');if(light)root.__WT_H.fallLater=true;else dirty=fallDirty=true;rebuildSoon()},fall(){if(root.__WT_H.fallLater){root.__WT_H.fallLater=false;dirty=fallDirty=true}}};/*}F*/function syncUI(){if(!page)return;")

# 4. the editor on the WAVE page
UI = r"""<!--F{--><script id="wave-harmonics">/* WAVE · HARMONICS: the Fourier Synthesizer Engine as a WAVE table editor, shown as a second view inside WAVE's visual window. */
(function(){
const N=16,COLS=12,ROWS=8,MAXF=8,L='ABCDEFGH';let lastNote=null;
{const P=Engine.prototype,o=P.noteOn;P.noteOn=function(id,note){if(Number.isFinite(note)){lastNote=note;const s=window.__WT_H&&window.__WT_H.S;f0=440*Math.pow(2,(note+((s&&s.octave)||0)*12-69)/12);f0Paint()}return o.apply(this,arguments)}}
const WS=['sine','tri','square','saw'],WN={sine:'SINE',tri:'TRI',square:'SQR',saw:'SAW'},M=128,TL=512;
const shapeC=(s,k)=>s==='square'?(k%2?[1/k,0]:null):s==='saw'?[1/k,0]:s==='tri'?(k%2?[1/(k*k),((k-1)/2)%2?Math.PI:0]:null):(k===1?[1,0]:null);
function expC(f,only){const re=new Float64Array(M+1),im=new Float64Array(M+1);for(let n=1;n<=N;n++){if(only&&n!==only)continue;const A=f.a[n-1];if(!A)continue;const P=f.p[n-1],sh=f.w[n-1]||'sine';for(let k=1;n*k<=M;k++){if(sh==='sine'&&k>1)break;const c=shapeC(sh,k);if(!c)continue;const q=k*P+c[1],h=n*k;re[h]+=A*c[0]*Math.cos(q);im[h]+=A*c[0]*Math.sin(q)}}return[re,im]}
function lerpC(x,y,t){const re=new Float64Array(M+1),im=new Float64Array(M+1);for(let h=1;h<=M;h++){re[h]=x[0][h]+(y[0][h]-x[0][h])*t;im[h]=x[1][h]+(y[1][h]-x[1][h])*t}return[re,im]}
const SINT=new Float32Array(TL),COST=new Float32Array(TL);for(let i=0;i<TL;i++){SINT[i]=Math.sin(i/TL*Math.PI*2);COST[i]=Math.cos(i/TL*Math.PI*2)}
function table(c){const out=new Float32Array(TL);for(let h=1;h<=M;h++){const re=c[0][h],im=c[1][h];if(!re&&!im)continue;for(let i=0,k=0;i<TL;i++,k=(k+h)%TL)out[i]+=re*SINT[k]+im*COST[k]}return out}
function pos(){const F=harm().F,K=F.length,x=scan()*(K-1),i=Math.min(K-2,Math.floor(x));return{F,i,t:x-i}}
const H=()=>window.__WT_H,S=()=>H()&&H().S,clone=o=>JSON.parse(JSON.stringify(o));
const SHAPES={sine:n=>[n===1?1:0,0],square:n=>[n%2?1/n:0,0],sawtooth:n=>[1/n,0],triangle:n=>[n%2?1/(n*n):0,((n-1)/2)%2===1?Math.PI:0],organ:n=>[[1,2,3,4,6,8].includes(n)?.8/Math.sqrt(n):0,0],pulse:n=>{const v=Math.sin(n*Math.PI*.25)/n/Math.sin(Math.PI*.25);return[Math.abs(v),v<0?Math.PI:0]},even:n=>[n===1?1:(n%2?0:1/n),0],brass:n=>[Math.pow(n,-.6),0],reed:n=>[n%2?1/n:.25/n,0],vowel:n=>[Math.min(1,.55*Math.exp(-Math.pow(n-1,2))+Math.exp(-Math.pow((n-5)/1.6,2))+.45*Math.exp(-Math.pow((n-11)/2,2))),0],comb:n=>[n%3===0?0:1/n,0],none:()=>[0,0]};
let pane='levels',bars=null,f0=220,spread=false,cycles=2,speed=1,sel=0,tabsKey='',T=null,seen='',fi=0,on=false,ghosts=true,motion=true,hot=0,offset=0,root=null,cv=null,tabs=null;
function harm(){const s=S();if(!s.harm)s.harm=clone(window.__WT_HARM_DEFAULT);const h=s.harm;if(!Array.isArray(h.F)){h.F=[h.A||clone(window.__WT_HARM_DEFAULT.F[0]),h.B||clone(window.__WT_HARM_DEFAULT.F[1])];delete h.A;delete h.B}for(const f of h.F){f.a=f.a||[];f.p=f.p||[];f.w=f.w||[];for(let i=0;i<N;i++){f.a[i]=+f.a[i]||0;f.p[i]=+f.p[i]||0;f.w[i]=WS.includes(f.w[i])?f.w[i]:'sine'}}if(fi>=h.F.length)fi=h.F.length-1;return h}
function hz(){return f0}
function f0Paint(){const r=document.getElementById('wh-f0');if(!r)return;r.value=Math.max(55,Math.min(880,f0));const NN=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'],m=Math.round(12*Math.log2(f0/440)+69);document.getElementById('wh-f0v').textContent=f0.toFixed(1)+' Hz ('+NN[((m%12)+12)%12]+(Math.floor(m/12)-1)+')'}
function scan(){const s=S();return Math.max(0,Math.min(1,+(s&&s.scan)||0))}
function mix(){const{F,i,t}=pos();const c=lerpC(expC(F[i]),expC(F[i+1]),t),A=new Float64Array(M+1),P=new Float64Array(M+1);for(let h=1;h<=M;h++){A[h]=Math.hypot(c[0][h],c[1][h]);P[h]=Math.atan2(c[1][h],c[0][h])}return{A,P,c}}
function useTable(){const sel=document.getElementById('wt-table');if(!sel||sel.value==='FOURIER')return;const d=H().bank.byId[sel.value];if(d&&d.engine==='fourier'&&sel.value!=='FOURIER'){const s=S();s.harm=clone(d.params);fi=0}sel.value='FOURIER';sel.dispatchEvent(new Event('change'))}
function setScan(v){const sc=document.getElementById('wt-scan');if(sc){sc.value=v;sc.dispatchEvent(new Event('input'))}}
let pend=0;function changed(){useTable();paint();if(!pend)pend=setTimeout(()=>{pend=0;H().changed(on)},70)}
function clearShape(){for(const y of root.querySelectorAll('[data-shape],[data-recipe]'))y.classList.remove('on')}
function shape(k){for(const y of root.querySelectorAll('[data-recipe]'))y.classList.remove('on');const f=harm().F[fi];for(let n=1;n<=N;n++){const[a,p]=SHAPES[k](n);f.a[n-1]=a;f.p[n-1]=p;f.w[n-1]='sine'}for(const b of root.querySelectorAll('[data-shape]'))b.classList.toggle('on',b.dataset.shape===k);changed()}
const RECIPES=Object.fromEntries(Object.entries(window.__WT_FX_RECIPES||{}).map(([k,v])=>[k,[v[0],v[2].map(([h,w,a,d])=>[h,w,a,d]),v[1]]]));
function recipe(k){const r=RECIPES[k];if(!r)return;const f=harm().F[fi];for(let i=0;i<N;i++){f.a[i]=0;f.p[i]=0;f.w[i]='sine'}for(const[h,w,a,d]of r[1]){f.a[h-1]=a;f.p[h-1]=d*Math.PI/180;f.w[h-1]=w}for(const y of root.querySelectorAll('[data-shape]'))y.classList.remove('on');changed()}
function lfoCfg(){const h=harm();if(!h.lfo)h.lfo={on:false,shape:'sine',rate:.5,depth:.5,base:.5};return h.lfo}
let lfoPh=0,lfoLast=performance.now(),lfoHeld=0,lfoCyc=0;
function lfoTick(now){requestAnimationFrame(lfoTick);const dt=Math.min(.1,(now-lfoLast)/1000);lfoLast=now;const s=S();if(!s||s.table!=='FOURIER'||!s.harm||!s.harm.lfo||!s.harm.lfo.on)return;const L=s.harm.lfo;lfoPh+=L.rate*dt;const c=Math.floor(lfoPh),q=lfoPh-c;let v=0;if(L.shape==='sine')v=Math.sin(q*Math.PI*2);else if(L.shape==='tri')v=1-4*Math.abs(Math.round(q-.25)-(q-.25));else if(L.shape==='ramp')v=2*q-1;else{if(c!==lfoCyc){lfoHeld=Math.random()*2-1;lfoCyc=c}v=lfoHeld}const m=Math.max(0,Math.min(1,L.base+v*L.depth*.5));if(Math.abs(m-scan())>.002)setScan(m)}
function lfoPaint(){if(!root)return;const L=lfoCfg();root.querySelector('#wh-lfo').classList.toggle('on',L.on);for(const b of root.querySelectorAll('[data-lfo]'))b.classList.toggle('on',b.dataset.lfo===L.shape);root.querySelector('#wh-lrate').value=L.rate;root.querySelector('#wh-lrate-v').textContent=(+L.rate).toFixed(2)+' Hz';root.querySelector('#wh-ldepth').value=L.depth;root.querySelector('#wh-ldepth-v').textContent=Math.round(L.depth*100)+'%'}
function setWave(w){const f=harm().F[fi];f.w[sel]=w;clearShape();changed()}
function readouts(){const{A}=mix(),{F,i,t}=pos(),a=F[i],b=F[i+1];let sq=0;for(let h=1;h<=M;h++)sq+=A[h]*A[h];const terms=[];for(let n=1;n<=N;n++){const am=a.a[n-1]+(b.a[n-1]-a.a[n-1])*t,ph=a.p[n-1]+(b.p[n-1]-a.p[n-1])*t,w=(t<.5?a:b).w[n-1];if(am>0.005){const deg=Math.round(ph*180/Math.PI);terms.push(am.toFixed(2)+'·'+(w==='sine'?'sin':w)+'('+(n===1?'ωt':n+'ωt')+(deg?' + '+deg+'°':'')+')')}}const rms=Math.sqrt(.5*sq);let pk=0;if(rms>1e-4)for(const v of table(mix().c))pk=Math.max(pk,Math.abs(v));const cr=rms>1e-4?pk/rms:0;root.querySelector('#wh-peak').textContent=pk.toFixed(3);root.querySelector('#wh-crest').textContent=cr?cr.toFixed(2)+' ('+(20*Math.log10(cr)).toFixed(1)+' dB)':'—';root.querySelector('#wh-rms').textContent=rms.toFixed(3);root.querySelector('#wh-db').textContent='('+(rms>1e-4?(20*Math.log10(rms)).toFixed(1):'−∞')+' dBFS)';root.querySelector('#wh-series').textContent=terms.length?'y(t) = '+terms.join(' + '):'y(t) = 0'}
function wave(f,t){return 0}
function thumb(c,f,on){const g=c.getContext('2d'),W=c.width,Hh=c.height,tb=table(expC(f));g.clearRect(0,0,W,Hh);let pk=1e-6;for(const v of tb)pk=Math.max(pk,Math.abs(v));g.strokeStyle=on?'#2a1c08':'#e2a84a';g.lineWidth=1.3;g.beginPath();for(let x=0;x<=W;x++){const v=tb[Math.floor(x/W*(TL-1))],y=Hh/2-v/pk*(Hh/2-2);x?g.lineTo(x,y):g.moveTo(x,y)}g.stroke()}
function frames(){const F=harm().F,K=F.length,box=root.querySelector('#wh-frames'),sig=K+':'+fi;if(box.dataset.sig!==sig){box.dataset.sig=sig;requestAnimationFrame(fit);let html='';for(let i=0;i<K;i++)html+=`<button type="button" data-frame="${i}" class="wh-fr ${i===fi?'on':''}" title="Edit frame ${L[i]} (scan ${(K>1?i/(K-1):0).toFixed(2)})"><canvas width="44" height="18"></canvas><span>${L[i]}</span></button>`;box.innerHTML=html;root.querySelector('#wh-add').disabled=K>=MAXF;root.querySelector('#wh-del').disabled=K<=2;root.querySelector('#wh-span').textContent='SCAN '+L[0]+'→'+L[K-1]}box.querySelectorAll('canvas').forEach((c,i)=>thumb(c,F[i],i===fi))}
function drawBars(){if(!bars||!bars.offsetParent)return;const r=bars.getBoundingClientRect(),dpr=window.devicePixelRatio||1,W=Math.max(10,Math.round(r.width*dpr)),Hh=Math.max(10,Math.round(r.height*dpr));if(bars.width!==W||bars.height!==Hh){bars.width=W;bars.height=Hh}
 const g=bars.getContext('2d'),f=harm().F[fi],bw=W/N,top=6*dpr,bot=Hh-12*dpr,span=bot-top,ph=pane==='phase';g.clearRect(0,0,W,Hh);
 for(let i=0;i<N;i++){const x=i*bw+2*dpr,w=bw-4*dpr,v=ph?f.p[i]/(Math.PI*2):f.a[i];g.fillStyle='#14171d';g.fillRect(x,top,w,span);
  const hue=((i+1)*42)%360;g.fillStyle=ph?`hsla(${hue},55%,55%,.8)`:(i===sel?'#e2a84a':`hsla(${hue},65%,60%,.85)`);
  if(ph){const y=bot-v*span;g.fillRect(x,y-2*dpr,w,4*dpr)}else g.fillRect(x,bot-v*span,w,Math.max(1,v*span));
  if(i===sel){g.strokeStyle='#e2a84a';g.lineWidth=1.5*dpr;g.strokeRect(x+.5,top+.5,w-1,span-1)}
  g.fillStyle=i===sel?'#e2a84a':'#8b8f96';g.font=`${9*dpr}px sans-serif`;g.textAlign='center';g.fillText(String(i+1),x+w/2,Hh-1*dpr);
  if(f.w[i]!=='sine'&&!ph){g.fillStyle='#c0c6d0';g.font=`${7*dpr}px sans-serif`;g.fillText({tri:'TRI',square:'SQR',saw:'SAW'}[f.w[i]],x+w/2,top+9*dpr)}}}
function info(){if(!root)return;const f=harm().F[fi],k=hot?hot-1:sel;root.querySelector('#wh-info').innerHTML=`<b>H${k+1}</b>${k===sel?'':' (hover)'} · ${Math.round(hz()*(k+1))} Hz · level <b>${f.a[k].toFixed(2)}</b> · phase <b>${Math.round(f.p[k]*180/Math.PI)}°</b> · ${WN[f.w[k]]}`}
function paint(){if(!root)return;readouts();frames();const f=harm().F[fi],base=hz(),K=harm().F.length;
 for(const b of root.querySelectorAll('#wh-ptabs [data-p]'))b.classList.toggle('on',b.dataset.p===pane);
 for(const p of root.querySelectorAll('.wh-pane'))p.classList.toggle('on',p.dataset.pane.split(' ').includes(pane));
 for(const p of root.querySelectorAll('.wh-pfoot'))p.classList.toggle('on',p.dataset.only===pane);
 info();
 root.querySelectorAll('.wh-wcol').forEach((c,i)=>{for(const b of c.querySelectorAll('[data-hw]'))b.classList.toggle('on',b.dataset.hw===f.w[i]);c.classList.toggle('sel',i===sel)});
 root.querySelector('#wh-where').textContent='frame '+L[fi]+' of '+L[0]+'–'+L[K-1]+' · scan '+scan().toFixed(2);
 root.querySelector('#wh-ghost').classList.toggle('on',ghosts);root.querySelector('#wh-motion').classList.toggle('on',motion);
 root.querySelector('#wh-morph').value=scan();root.querySelector('#wh-morph-v').textContent=scan().toFixed(2);drawBars()}
function fit(){}
function place(){const vis=root.parentNode,w=document.getElementById('wt-wave');if(!vis||!w)return;const vr=vis.getBoundingClientRect(),wr=w.getBoundingClientRect();root.style.top=Math.round(wr.top-vr.top)+'px'}
function show(v){on=v;root.hidden=!on;if(!on)H().fall();for(const t of tabs.children)t.classList.toggle('on',(t.dataset.v==='1')===on);if(on){place();requestAnimationFrame(fit);const s=S();useTable();if(s&&!s.on){const b=document.getElementById('wt-on');if(b)b.click()}paint()}}
function build(){const vis=document.querySelector('.page-wt .wtp-vis'),w=document.getElementById('wt-wave');if(!vis||!w||!H())return false;
 if(getComputedStyle(vis).position==='static')vis.style.position='relative';
 tabs=document.createElement('div');tabs.className='wh-tabs';tabs.innerHTML='<button type="button" data-v="0" class="on" title="WAVE scope, spectrum and landscape">SCOPE · LANDSCAPE</button><button type="button" data-v="1" id="wt-harm" title="Fourier harmonic editor in this window. Plays through WAVE.">HARMONICS</button>';vis.appendChild(tabs);for(const t of tabs.children)t.onclick=()=>show(t.dataset.v==='1');
 root=document.createElement('div');root.className='wh';root.hidden=true;vis.appendChild(root);
 let waves='';for(let n=1;n<=N;n++)waves+=`<div class="wh-wcol" data-n="${n}"><b>H${n}</b>${WS.map(w=>`<button type="button" data-hw="${w}" title="H${n}: ${w}">${{sine:'SIN',tri:'TRI',square:'SQR',saw:'SAW'}[w]}</button>`).join('')}</div>`;
 root.innerHTML=`<div class="wh-scopebox"><canvas id="wh-scope" aria-label="Harmonics layered and their sum"></canvas>
  <div class="wh-ov wh-tl"><button id="wh-ghost" type="button" title="Show each harmonic as its own wave">HARMONICS</button><button id="wh-motion" type="button" title="Waves travel at the speed of the note">MOTION</button><span class="wh-seg" id="wh-spd"><button type="button" data-s="0" class="on" title="All harmonics travel together, as in the sound (H2 cycles 2x, H3 3x…)">LOCKED</button><button type="button" data-s="1" title="Each harmonic slides at its own speed across the screen">SPREAD</button></span><span class="wh-seg" id="wh-cyc" title="Cycles shown"><button type="button" data-c="1">1</button><button type="button" data-c="2" class="on">2</button><button type="button" data-c="4">4</button></span><span class="wh-l">SPEED</span><input id="wh-speed" type="range" min="0" max="2" step="0.1" value="1" aria-label="Scope speed"><b id="wh-speed-v" class="wh-v">1.0×</b></div>
  <div class="wh-ov wh-tr"><span class="wh-l">F0</span><input id="wh-f0" type="range" min="55" max="880" step="0.5" value="220" aria-label="Fundamental pitch for the scope and Hz labels"><b id="wh-f0v" class="wh-v">220.0 Hz (A3)</b><span class="wh-seg" id="wh-f0s"><button type="button" data-f="0.5" title="Down one octave">−OCT</button><button type="button" data-hz="110">A2</button><button type="button" data-hz="220">A3</button><button type="button" data-hz="440">A4</button><button type="button" data-f="2" title="Up one octave">+OCT</button></span></div>
  <div class="wh-ov wh-bl"><span>RMS <b id="wh-rms">0.000</b> <em id="wh-db">(−∞ dBFS)</em></span><span>PEAK <b id="wh-peak">0.000</b></span><span>CREST <b id="wh-crest">—</b></span></div>
  <div class="wh-ov wh-br" id="wh-where"></div>
  <div class="wh-ov wh-ser"><code id="wh-series">y(t) = 0</code></div></div>
 <div class="wh-strip">
  <div class="wh-ptabs" id="wh-ptabs"><button type="button" data-p="levels" class="on">LEVELS</button><button type="button" data-p="phase">PHASE</button><button type="button" data-p="wave">WAVE</button><button type="button" data-p="frames">FRAMES · LFO</button><button type="button" data-p="shapes">SHAPES</button><span class="wh-sp"></span><span class="wh-info" id="wh-info"></span></div>
  <div class="wh-pane" data-pane="levels phase"><canvas id="wh-bars" aria-label="Harmonic levels: drag to draw"></canvas><div class="wh-pfoot" data-only="phase"><span class="wh-l">PHASE</span><span class="wh-seg"><button type="button" id="wh-ph0" title="Set every harmonic in this frame to 0° (peaks line up)">ZERO</button><button type="button" id="wh-ph45" title="Snap every phase in this frame to the nearest 45°">SNAP 45°</button></span><small>Drag up or down on a bar to set its phase (0–360°)</small></div><div class="wh-pfoot" data-only="levels"><small>Drag across the bars to draw · click to select · mouse wheel over a bar for fine steps (shift = finer)</small></div></div>
  <div class="wh-pane" data-pane="wave"><div class="wh-wgrid" id="wh-wave">${waves}</div></div>
  <div class="wh-pane" data-pane="frames"><div class="wh-bar"><span class="wh-l">FRAMES</span><span class="wh-seg" id="wh-frames"></span><button type="button" id="wh-add" title="Add a frame after this one (a copy of it), up to 8">+ FRAME</button><button type="button" id="wh-del" title="Remove this frame (at least 2 stay)">− FRAME</button><span class="wh-sp"></span><span class="wh-l" id="wh-span">SCAN A→B</span><input id="wh-morph" type="range" min="0" max="1" step="0.001" aria-label="Scan across the frames (WAVE scan position)"><b id="wh-morph-v" class="wh-v"></b></div>
   <div class="wh-bar"><button type="button" id="wh-lfo" title="LFO sweeps the scan around its set position">LFO</button><span class="wh-seg"><button type="button" data-lfo="sine">SIN</button><button type="button" data-lfo="tri">TRI</button><button type="button" data-lfo="ramp">RAMP</button><button type="button" data-lfo="random">S&amp;H</button></span><span class="wh-l">RATE</span><input id="wh-lrate" type="range" min="0.05" max="8" step="0.05" aria-label="LFO rate"><b id="wh-lrate-v" class="wh-v"></b><span class="wh-l">DEPTH</span><input id="wh-ldepth" type="range" min="0" max="1" step="0.01" aria-label="LFO depth"><b id="wh-ldepth-v" class="wh-v"></b></div></div>
  <div class="wh-pane" data-pane="shapes"><div class="wh-bar"><span class="wh-seg"><button type="button" data-shape="sine">SINE</button><button type="button" data-shape="square">SQUARE</button><button type="button" data-shape="sawtooth">SAW</button><button type="button" data-shape="triangle">TRI</button><button type="button" data-shape="organ">ORGAN</button><button type="button" data-shape="pulse" title="25% pulse">PULSE</button><button type="button" data-shape="even" title="Fundamental plus even harmonics">EVEN</button><button type="button" data-shape="brass" title="Every harmonic, gently falling">BRASS</button><button type="button" data-shape="reed" title="Odd harmonics with a little even">REED</button><button type="button" data-shape="vowel" title="Formant peaks around the 5th and 11th harmonics">VOWEL</button><button type="button" data-shape="comb" title="Saw with every third harmonic removed">COMB</button></span><button type="button" class="wh-clear" data-shape="none">CLEAR</button></div><small>Loads into the frame you are editing. The layered wavetables are in the table list and the PRESET bank.</small></div>
 </div>`;
 cv=root.querySelector('#wh-scope');bars=root.querySelector('#wh-bars');
 root.querySelector('#wh-ptabs').onclick=e=>{const b=e.target.closest('[data-p]');if(!b)return;pane=b.dataset.p;paint()};
 root.querySelector('#wh-lfo').onclick=()=>{const L=lfoCfg();L.on=!L.on;if(L.on){L.base=scan();lfoPh=0;lfoLast=performance.now()}else setScan(L.base);H().changed();lfoPaint()};
 for(const b of root.querySelectorAll('[data-lfo]'))b.onclick=()=>{lfoCfg().shape=b.dataset.lfo;H().changed();lfoPaint()};
 root.querySelector('#wh-lrate').oninput=e=>{lfoCfg().rate=+e.target.value;lfoPaint()};root.querySelector('#wh-lrate').onchange=()=>H().changed();
 root.querySelector('#wh-ldepth').oninput=e=>{lfoCfg().depth=+e.target.value;lfoPaint()};root.querySelector('#wh-ldepth').onchange=()=>H().changed();
 root.querySelector('#wh-ph0').onclick=()=>{const f=harm().F[fi];for(let i=0;i<N;i++)f.p[i]=0;offset=0;clearShape();changed()};root.querySelector('#wh-ph45').onclick=()=>{const f=harm().F[fi],st=Math.PI/4;for(let i=0;i<N;i++)f.p[i]=(Math.round(f.p[i]/st)*st)%(Math.PI*2);clearShape();changed()};
 root.querySelector('#wh-spd').onclick=e=>{const b=e.target.closest('[data-s]');if(!b)return;spread=b.dataset.s==='1';for(const x of e.currentTarget.children)x.classList.toggle('on',x===b)};
 root.querySelector('#wh-f0').oninput=e=>{f0=+e.target.value;f0Paint();paint()};root.querySelector('#wh-f0s').onclick=e=>{const b=e.target.closest('button');if(!b)return;f0=Math.max(55,Math.min(880,b.dataset.hz?+b.dataset.hz:f0*+b.dataset.f));f0Paint();paint()};
 root.querySelector('#wh-cyc').onclick=e=>{const b=e.target.closest('[data-c]');if(!b)return;cycles=+b.dataset.c;for(const x of e.currentTarget.children)x.classList.toggle('on',x===b)};
 root.querySelector('#wh-speed').oninput=e=>{speed=+e.target.value;root.querySelector('#wh-speed-v').textContent=speed.toFixed(1)+'×'};
 root.querySelector('#wh-ghost').onclick=()=>{ghosts=!ghosts;paint()};root.querySelector('#wh-motion').onclick=()=>{motion=!motion;paint()};
 root.querySelector('#wh-frames').onclick=e=>{const b=e.target.closest('[data-frame]');if(!b)return;fi=+b.dataset.frame;clearShape();const K=harm().F.length;setScan(K>1?fi/(K-1):0);paint()};
 root.querySelector('#wh-add').onclick=()=>{const F=harm().F;if(F.length>=MAXF)return;F.splice(fi+1,0,clone(F[fi]));fi++;clearShape();changed();setScan(fi/(F.length-1))};
 root.querySelector('#wh-del').onclick=()=>{const F=harm().F;if(F.length<=2)return;F.splice(fi,1);fi=Math.min(fi,F.length-1);clearShape();changed();setScan(fi/(F.length-1))};
 for(const x of root.querySelectorAll('[data-shape]'))x.onclick=()=>shape(x.dataset.shape);
 root.querySelector('#wh-morph').oninput=e=>{useTable();const L=lfoCfg();if(L.on)L.base=+e.target.value;setScan(e.target.value);paint()};
 root.querySelector('#wh-wave').onclick=e=>{const b=e.target.closest('[data-hw]');if(!b)return;sel=+b.parentNode.dataset.n-1;setWave(b.dataset.hw)};
 root.querySelector('#wh-wave').onmouseover=e=>{const c=e.target.closest('.wh-wcol');hot=c?+c.dataset.n:0};root.querySelector('#wh-wave').onmouseleave=()=>{hot=0};
 {let drag=false,moved=false;const at=e=>{const r=bars.getBoundingClientRect(),i=Math.max(0,Math.min(N-1,Math.floor((e.clientX-r.left)/r.width*N))),v=Math.max(0,Math.min(1,1-(e.clientY-r.top-6)/(r.height-18)));return[i,v]};
  const set=e=>{const[i,v]=at(e),f=harm().F[fi];if(pane==='phase')f.p[i]=v*Math.PI*2;else f.a[i]=v<.015?0:v;sel=i;clearShape();changed()};
  bars.onpointerdown=e=>{drag=true;moved=false;bars.setPointerCapture(e.pointerId);sel=at(e)[0];paint()};
  bars.onpointermove=e=>{const[i]=at(e);if(hot!==i+1){hot=i+1;info()}if(drag){moved=true;set(e)}};
  bars.onwheel=e=>{e.preventDefault();const[i]=at(e),f=harm().F[fi],d=(e.deltaY<0?1:-1)*(e.shiftKey?.001:.01);if(pane==='phase')f.p[i]=((f.p[i]+d*Math.PI*2*(e.shiftKey?1:2.5))%(Math.PI*2)+Math.PI*2)%(Math.PI*2);else f.a[i]=Math.max(0,Math.min(1,+(f.a[i]+d).toFixed(3)));sel=i;clearShape();changed()};
  bars.onpointerup=e=>{if(drag&&!moved&&e.detail>1)set(e);drag=false};bars.ondblclick=e=>set(e);bars.onpointerleave=()=>{if(!drag){hot=0;info()}}}
 window.addEventListener('resize',()=>{if(on){place();paint()}});
 const st=document.createElement('style');st.textContent=`
.page-wt .wtp-head{box-shadow:0 0 0 8px #0e0f11,0 -14px 0 8px #0e0f11}
.wh-tabs{position:absolute;top:5px;right:10px;display:flex;gap:3px;z-index:3}
.wh-tabs button,.wh button{background:#18191b;color:var(--dim);border:1px solid var(--line-2,#3a3d42);border-radius:4px;padding:2px 7px;font:inherit;font-size:9px;letter-spacing:.1em;line-height:14px;cursor:pointer}
.wh-tabs button.on,.wh button.on{background:var(--accent,#e2a84a);color:var(--accent-ink,#2a1c08);border-color:var(--accent,#e2a84a)}
.wh button:disabled{opacity:.35;cursor:default}
.wh{position:absolute;left:10px;right:10px;bottom:8px;z-index:2;background:var(--panel,#111214);display:flex;flex-direction:column;gap:6px}.wh[hidden]{display:none}
.wh-scopebox{position:relative;flex:1;min-height:120px;border:1px solid #232831;border-radius:4px;overflow:hidden;background:#090a0c}
#wh-scope{position:absolute;inset:0;width:100%;height:100%;display:block}
.wh-ov{position:absolute;display:flex;align-items:center;gap:5px;z-index:1}.wh-ov button{background:rgba(24,25,27,.85)}
.wh-tl{top:6px;left:6px}.wh-tr{top:6px;right:6px}.wh-bl{bottom:6px;left:8px;gap:14px;font:10px var(--mono,monospace);color:var(--dim)}.wh-bl b{color:#6ee0d2;font-weight:400}.wh-bl em{font-style:normal}
.wh-br{bottom:6px;right:8px;font:10px var(--mono,monospace);color:var(--accent,#e2a84a)}
.wh-ser{left:8px;right:8px;bottom:24px;opacity:0;transition:opacity .15s;pointer-events:none;font:10px var(--mono,monospace);color:var(--accent,#e2a84a);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;background:rgba(9,10,12,.75);padding:2px 4px}.wh-scopebox:hover .wh-ser{opacity:1}
.wh-l{font-size:9px;letter-spacing:.14em;color:var(--dim)}.wh-v{font:10px var(--mono,monospace);color:var(--accent,#e2a84a);font-weight:400;white-space:nowrap}.wh-seg{display:inline-flex;gap:3px;flex-wrap:wrap}.wh-sp{flex:1}
#wh-speed{width:60px;accent-color:var(--accent,#e2a84a)}#wh-f0{width:64px;accent-color:var(--accent,#e2a84a)}#wh-f0v{min-width:88px}#wh-f0s button{padding:2px 5px}
.wh-strip{flex:none;height:150px;display:flex;flex-direction:column;gap:5px}
.wh-ptabs{display:flex;align-items:center;gap:3px}.wh-info{font:10px var(--mono,monospace);color:var(--dim);white-space:nowrap}.wh-info b{color:var(--accent,#e2a84a);font-weight:400}
.wh-pane{display:none;flex:1;min-height:0;flex-direction:column;gap:6px}.wh-pane.on{display:flex}
#wh-bars{flex:1;min-height:0;width:100%;display:block;cursor:crosshair;touch-action:none}
.wh-pfoot{display:none;align-items:center;gap:6px}.wh-pfoot.on{display:flex}.wh small{color:var(--dim);font-size:9px}
.wh-wgrid{display:grid;grid-template-columns:repeat(16,minmax(0,1fr));gap:4px;flex:1}
.wh-wcol{display:flex;flex-direction:column;gap:3px;align-items:stretch}.wh-wcol b{font-size:9px;text-align:center;color:var(--accent,#e2a84a);font-weight:400}.wh-wcol button{padding:2px 0;font-size:8px}
.wh-bar{display:flex;align-items:center;gap:6px;flex-wrap:wrap}.wh-fr{display:inline-flex;align-items:center;gap:3px;padding:1px 5px!important}.wh-fr canvas{width:44px;height:18px;display:block}
#wh-morph{width:120px;accent-color:var(--accent,#e2a84a)}#wh-lrate,#wh-ldepth{width:80px;accent-color:var(--accent,#e2a84a)}
.wh .wh-clear{color:#e07a7a;border-color:#6b2c2c}.wh .wh-clear:hover{background:#6b2c2c;color:#fff}`;
 document.head.appendChild(st);requestAnimationFrame(draw);requestAnimationFrame(lfoTick);lfoPaint();f0Paint();return true}
function draw(){requestAnimationFrame(draw);if(!on||!cv||!cv.offsetParent)return;
 if(motion)offset+=(hz()/220)*0.035*speed
 const r=cv.getBoundingClientRect(),dpr=window.devicePixelRatio||1,W=Math.max(10,Math.round(r.width*dpr)),Hh=Math.max(10,Math.round(r.height*dpr));if(cv.width!==W||cv.height!==Hh){cv.width=W;cv.height=Hh}
 {const k=JSON.stringify(harm())+lastNote+scan()+(S()&&S().octave)+fi;if(k!==seen){seen=k;paint()}}
 const g=cv.getContext('2d'),cy=Hh/2,sy=Hh*.32,cyc=cycles;
 g.fillStyle='#090a0c';g.fillRect(0,0,W,Hh);g.strokeStyle='#1a1e26';g.lineWidth=1;g.beginPath();for(let i=1;i<COLS;i++){const x=Math.round(i*W/COLS)+.5;g.moveTo(x,0);g.lineTo(x,Hh)}for(let j=1;j<ROWS;j++){const y=Math.round(j*Hh/ROWS)+.5;g.moveTo(0,y);g.lineTo(W,y)}g.stroke();
 g.strokeStyle='#2f3540';g.lineWidth=1.5;g.beginPath();g.moveTo(0,cy);g.lineTo(W,cy);g.stroke();
 const step=2*dpr;
 {const kk=JSON.stringify(harm())+scan();if(kk!==tabsKey){tabsKey=kk;const{F,i,t}=pos();T={frames:F.map(f=>table(expC(f))),comp:table(mix().c),parts:[]};for(let n=1;n<=N;n++){const pa=expC(F[i],n),pb=expC(F[i+1],n),c=lerpC(pa,pb,t);let any=false;for(let h=1;h<=M;h++)if(c[0][h]||c[1][h]){any=true;break}T.parts[n]=any?table(c):null}}}
 const at=(tb,x,m,o)=>{let th=(x/W*cyc*Math.PI*2-(o==null?offset:o)*(m||1))%(Math.PI*2);if(th<0)th+=Math.PI*2;return tb[Math.floor(th/(Math.PI*2)*TL)%TL]};
 g.lineWidth=1*dpr;T.frames.forEach((tb,i)=>{g.strokeStyle=i===fi?'rgba(230,235,244,.30)':'rgba(160,165,175,.16)';g.beginPath();for(let x=0;x<=W;x+=step){const y=cy-at(tb,x)*sy;x?g.lineTo(x,y):g.moveTo(x,y)}g.stroke()});
 if(ghosts)for(let n=1;n<=N;n++){const tb=T.parts[n];if(!tb)continue;const hl=hot===n||(!hot&&sel+1===n&&false);g.strokeStyle=hot===n?`hsl(${(n*42)%360},75%,62%)`:`hsla(${(n*42)%360},75%,60%,${hot?.12:.32})`;g.lineWidth=(hot===n?2.4:1.25)*dpr;g.beginPath();for(let x=0;x<=W;x+=step){const y=cy-at(tb,x,spread?n:1)*sy;x?g.lineTo(x,y):g.moveTo(x,y)}g.stroke()}
 g.strokeStyle='#e2a84a';g.lineWidth=2.5*dpr;g.lineJoin='round';g.beginPath();const lim=cy-4*dpr,kq=lim*.9;
 for(let x=0;x<=W;x+=dpr){let d=at(T.comp,x)*sy;if(Math.abs(d)>kq)d=Math.sign(d)*(kq+(lim-kq)*Math.tanh((Math.abs(d)-kq)/(lim-kq)));x?g.lineTo(x,cy-d):g.moveTo(x,cy-d)}g.stroke()}
const iv=setInterval(()=>{try{if(build())clearInterval(iv)}catch(e){clearInterval(iv);console.error('WAVE harmonics:',e)}},300);
})();</script><!--}F-->"""
R('<script id="user-safety">', UI + '<script id="user-safety">')
# ON/OFF switches keep one width, so the controls beside them do not shift when clicked
SW = """<!--F{--><script id="switch-steady">(function(){function fix(){for(const s of document.querySelectorAll('.switch')){if(s.dataset.steady)continue;const t=s.textContent.trim();if(t==='ON'||t==='OFF'){s.dataset.steady='1';s.style.minWidth='43px'}}}document.addEventListener('click',()=>setTimeout(fix,0),true);window.addEventListener('load',()=>setTimeout(fix,500));setTimeout(fix,1500)})();</script><!--}F-->"""
R('<script id="user-safety">', SW + '<script id="user-safety">')

# the remaining visible "Alpha" wording in the Formula page (preset names were done in the page build)
_i = s.index('<script id="formula-engine">'); _j = s.index('</script>', _i)
_blk = s[_i:_j]
for _a, _b in [("Average (Alpha 001)", "Average"),
               ("Average: Alpha 001 carrier-plus-formula averaging", "Average: carrier-plus-formula averaging"),
               ("Average: Alpha 001 \\u2014 the carrier", "Average: the carrier"),
               ("Average = Alpha 001 carrier-plus-formula averaging", "Average = carrier-plus-formula averaging"),
               ("Cross-functional destinations (Alpha 001):", "Cross-functional destinations:"),
               ("<small>Alpha 001 patches / Patches</small>", "<small>Rack patches</small>"),
               ("['alpha','ALPHA']", "['alpha','CROSS']")]:
    assert _blk.count(_a) >= 1, _a
    _blk = _blk.replace(_a, _b)
s = s[:_i] + _blk + s[_j:]

open(out, 'w', encoding='utf8').write(s)
print('built', out, len(s))
