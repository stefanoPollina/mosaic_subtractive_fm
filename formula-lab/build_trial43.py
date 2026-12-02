"""Trial 43: the Formula trial line plus the Fourier editor from fourier-module.js (fourier-dev), inlined so the roll-out is one file.
usage: python3 build_trial43.py <live index.html> <lab032.html> <lab worklet js> <lab meta json> <fourier-module.js> <out html>
"""
import subprocess, sys
live, labhtml, labw, labmeta, fmod, out = sys.argv[1:7]
subprocess.run(['python3', '/tmp/mh/w43/b36.py', live, labhtml, labw, labmeta, '/tmp/mh/w43/_t36.html'], check=True, capture_output=True)
s = open('/tmp/mh/w43/_t36.html', encoding='utf8').read()

def R(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (a[:80], c); s = s.replace(a, b)

# the Fourier module, inlined before the wavetable core, and its hooks (the same hooks index.html has on fourier-dev)
MOD = open(fmod, encoding='utf8').read()
assert '</script' not in MOD
R('<script id="wt-core">', '<!--F{--><script id="fourier-module">' + MOD + '</script><!--}F--><script id="wt-core">')
R("const E={};", "const E={};/*F{*/if(root.FourierModule)root.FourierModule.engine(E,(A,P)=>fromHarmonics(A,P));/*}F*/")
R("fmRatio:2,motion:null};", "fmRatio:2,motion:null/*F{*/,harm:null/*}F*/};")
R("const waveSignature=()=>JSON.stringify([S.table,S.scan,S.M1,S.M2,S.M3,S.M4]);",
  "const waveSignature=()=>JSON.stringify([S.table,S.scan,S.M1,S.M2,S.M3,S.M4/*F{*/,S.table==='FOURIER'?S.harm:0/*}F*/]);")
R("root.__WT_STARTER_NAMES=new Set(starters.map(s=>s.name));",
  "root.__WT_STARTER_NAMES=new Set(starters.map(s=>s.name));/*F{*/if(root.FourierModule)root.FourierModule.tables({getS:()=>S,D,BANKJSON,bank,starters,starterByName,starterCfg,key:k});/*}F*/")
R("function syncUI(){if(!page)return;",
  "/*F{*/root.__WT_H={S,bank,sync(){syncUI()},changed(light){save();commit('harm');if(light)root.__WT_H.fallLater=true;else dirty=fallDirty=true;rebuildSoon()},fall(){if(root.__WT_H.fallLater){root.__WT_H.fallLater=false;dirty=fallDirty=true}}};/*}F*/function syncUI(){if(!page)return;")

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

# Formula: "Nonexistence — Endless Cascade": NONEXISTENCE's harmonic cascade climbing all the way to H32 (or the highest below Nyquist), then back down to H1, and round again
s = open(out, encoding='utf8').read()
for _a, _b in [(" if(id===14||id===15){const n=Math.floor(b*4)", " if(id===15&&st.aloop){const K=Math.max(2,Math.min(32,Math.floor(sr*.45/Math.max(1,hz)))),L=2*K-2,n=((Math.floor(b*4)%L)+L)%L,k=n<K?n:L-n;return .76*S((k+1)*x)*Math.pow(k+1,-.12)}\n if(id===14||id===15){const n=Math.floor(b*4)"),
               ("else if(m.variant==='alpha'&&m.f<17){y=alphaVoice(st,m.f,", "else if(m.variant==='alpha'&&m.f<17){st.aloop=m.loop?1:0;y=alphaVoice(st,m.f,"),
               ("const alphaPatches=[['startup','Aether Liquid Fractal Rack']].concat(originalNames.slice(0,17).map((n,i)=>['a'+i,tcName(n)]));",
                "const alphaPatches=[['startup','Aether Liquid Fractal Rack']].concat(originalNames.slice(0,17).map((n,i)=>['a'+i,tcName(n)]),[['a15e','Nonexistence \\u2014 Endless Cascade']]);"),
               ("else{const id=+key.slice(1);", "else if(key==='a15e'){wave='formula only';const m=alphaInstance(15,'generation','depth',.8,16);m.loop=true;rack=[m]}else{const id=+key.slice(1);"),
               ("` <small>· ${tcName(originalNames[m.f])}</small>`:''}`;", "` <small>· ${tcName(originalNames[m.f])}${m.loop?' · endless':''}</small>`:''}`;")]:
    assert s.count(_a) == 1, _a
    s = s.replace(_a, _b)
open(out, 'w', encoding='utf8').write(s)
print('endless cascade added')

# a saved or exported Mosaic preset keeps the Formula state (normalize() drops keys it does not know)
s = open(out, encoding='utf8').read()
_a = "  if (input && input.dnbOverlay && input.dnbOverlay.base) n.dnbOverlay = JSON.parse(JSON.stringify(input.dnbOverlay));\n  return n;"
assert s.count(_a) == 1
s = s.replace(_a, "  if (input && input.dnbOverlay && input.dnbOverlay.base) n.dnbOverlay = JSON.parse(JSON.stringify(input.dnbOverlay));/*F{*/if (input && input.formulaLab && typeof input.formulaLab === 'object') n.formulaLab = JSON.parse(JSON.stringify(input.formulaLab));/*}F*/\n  return n;")
open(out, 'w', encoding='utf8').write(s)
print('formula state kept in presets')

# ENGINES row: MOSAIC · WT · FORMULA on the WAVE and FORMULA pages; it drives WAVE's ON + ROUTE and Formula's ON + mode
s = open(out, encoding='utf8').read()
_a = "applyPreset(st){const j=st&&st.formulaLab?"
assert s.count(_a) == 1
s = s.replace(_a, "engine(){return{on:!!FE.on,mode:FE.mode}},async setEngine(on,mode){if(mode)FE.mode=mode;if(!!on!==!!FE.on){FE.on=!!on;if(FE.on)await enable();else{for(const v of voices){v.note=null;v.id=null}held=false;$('hold').classList.remove('active');sync()}}paintEngine();persist()},  " + _a)
ENG = r"""<!--F{--><script id="engines-row">(function(){
/* One row, three engines. Any mix plays: MOSAIC = layers A/B, WT = the wavetable kit, FORMULA = the Formula engine.
   It sets what already exists (WAVE: ON + ROUTE, Formula: ON + mode), so presets saved before it behave as they did. */
const WT=()=>window.MosaicWT, FO=()=>window.MosaicFormula;
const shadow=()=>{for(const e of document.querySelectorAll('*'))if(e.shadowRoot&&e.shadowRoot.getElementById('feMode'))return e.shadowRoot;return null};
function now(){const w=WT().S,f=FO().engine();const solo=f.on&&f.mode==='solo';return{m:!((w.on&&w.mode==='replace')||solo),w:!!w.on&&!solo,f:f.on}}
let busy=false;
async function apply(t){
  busy=true;try{
    const w=WT().S,on=document.getElementById('wt-on'),sel=document.getElementById('wt-mode');
    if(!!w.on!==t.w&&on)on.click();
    if(t.w&&sel){const v=t.m?'blend':'replace';if(sel.value!==v){sel.value=v;sel.dispatchEvent(new Event('change',{bubbles:true}))}}
    await FO().setEngine(t.f,(t.m||t.w)?'blend':'solo');
  }finally{busy=false;paint()}
}
function click(e){const b=e.target.closest('[data-e]');if(!b||busy)return;const t=now(),k=b.dataset.e;t[k]=!t[k];
  if(!t.m&&!t.w&&!t.f){if(k==='m')return;t.m=true}   // never all silent: switching off the last engine brings MOSAIC back
  apply(t)}
const TIP={m:'Mosaic layers A and B',w:'The wavetable kit (WAVE page)',f:'The Formula engine'};
function row(){const r=document.createElement('span');r.className='eng-row';r.title='Engines that play: switch on any mix';
  r.innerHTML='<span class="eng-l">ENGINES</span>'+[['m','MOSAIC'],['w','WT'],['f','FORMULA']].map(([k,n])=>`<button type="button" data-e="${k}" title="${TIP[k]}: on / off">${n}</button>`).join('');
  r.addEventListener('click',click);return r}
const CSS='.eng-row{display:inline-flex;align-items:center;gap:3px}.eng-row .eng-l{font-size:9px;letter-spacing:.14em;color:var(--dim,#8a8f98);margin-right:4px}.eng-row button{background:#18191b;color:var(--dim,#8a8f98);border:1px solid var(--line-2,#3a3d42);border-radius:4px;padding:2px 8px;font:inherit;font-size:9px;letter-spacing:.1em;line-height:14px;cursor:pointer}.eng-row button.on{background:var(--accent,#e2a84a);color:var(--accent-ink,#2a1c08);border-color:var(--accent,#e2a84a)}';
const rows=[];
function paint(){if(!rows.length)return;let t;try{t=now()}catch(e){return}for(const r of rows)for(const b of r.querySelectorAll('[data-e]'))b.classList.toggle('on',!!t[b.dataset.e])}
function build(){
  if(!WT()||!FO()||!FO().engine)return false;
  const sel=document.getElementById('wt-mode'),sr=shadow();if(!sel||!sr)return false;
  const st=document.createElement('style');st.textContent=CSS;document.head.appendChild(st);
  const lab=sel.closest('label');const a=row();(lab||sel).insertAdjacentElement('beforebegin',a);(lab||sel).style.display='none';rows.push(a);
  const fm=sr.getElementById('feMode');const st2=document.createElement('style');st2.textContent=CSS;sr.appendChild(st2);const b=row();fm.insertAdjacentElement('beforebegin',b);fm.style.display='none';rows.push(b);
  paint();setInterval(paint,300);window.__engRow=()=>{const r=row();rows.push(r);paint();return r};return true}
const iv=setInterval(()=>{try{if(build())clearInterval(iv)}catch(e){clearInterval(iv);console.error('engines row:',e)}},300);
})();</script><!--}F-->"""
_b = '<!--F{--><script id="formula-hooks">'
assert s.count(_b) == 1
s = s.replace(_b, ENG + _b)
open(out, 'w', encoding='utf8').write(s)
print('engines row added')

# SEQ header: the same controls in labelled groups (TRANSPORT · PATTERN · EXPORT / GENERATE · AUTOMATION · VIEW)
s = open(out, encoding='utf8').read()
SEQG = r"""<!--F{--><script id="seq-groups">(function(){
function groupArp(){
  const band=document.querySelector('.page-seq .sq-band');if(!band)return null;
  const sec=band.querySelector('.sq-band-sec'),r2=sec&&sec.querySelectorAll(':scope > .bk-r2'),kn=sec&&sec.querySelector(':scope > .knobs'),live=sec&&sec.querySelector(':scope > .ae-live'),bg=[...band.querySelectorAll('.sq-band-row > .sq-bg')];
  if(!sec||!r2||r2.length<2||!kn||!live||bg.length<5)return null;   // not as expected: leave the ARP view as it is
  // the controls keep their own wrappers (and so their own styling); only the group labels are new
  const lab=b=>b.querySelector('.ae-tlab');for(const b of bg){const l=lab(b);if(l)l.classList.add('sq-hide')}
  const G=[['ARPEGGIATOR',[r2[0],r2[1]]],['FEEL',[kn]],['LIVE',[live]],'BR',
    ...bg.map(b=>[(lab(b)||{}).textContent||'',[b]]),'SP',['VIEW',[]]];
  const box=document.createElement('div');box.className='grp sq-arp-head';let first=true,view=null;
  for(const it of G){
    if(it==='BR'||it==='SP'){const d=document.createElement('div');d.className=it==='BR'?'sq-br':'sq-sp';box.appendChild(d);if(it==='BR')first=true;continue}
    const g=document.createElement('div');g.className='sq-g'+(first?' first':'')+(it[0]==='VIEW'?' sq-view':'');first=false;
    g.innerHTML='<span class="sq-gl">'+it[0]+'</span><div class="sq-gr"></div>';for(const e of it[1])g.lastChild.appendChild(e);box.appendChild(g);if(it[0]==='VIEW')view=g.lastChild}
  band.textContent='';band.appendChild(box);band.classList.add('sq-band-grp');
  return view}
function group(){
  const tr=document.querySelector('.page-seq .transport');if(!tr)return false;if(tr.classList.contains('grp'))return true;
  const k=[...tr.children],by=t=>k.find(e=>e.textContent.trim()===t),sel=i=>k.filter(e=>e.tagName==='SELECT')[i];
  const knob=l=>k.find(e=>e.querySelector&&e.querySelector('.kl')&&e.querySelector('.kl').textContent===l);
  const sw=document.querySelector('.page-seq .sq-switch');
  const need=[k[0],by('Stop'),by('Clear'),knob('BPM'),knob('SWING'),sel(0),sel(1),sel(2),sel(3),sel(4),sel(5),sel(6),sel(7),by('AUTO'),by('ARM'),by('CLEAR LANE'),by('LOOP-READY'),by('+MIDI'),by('BOUNCE'),by('↓ .MID'),by('DRIP+LFO'),by('⚡ PSY GEN'),sw];
  if(need.some(x=>!x))return false;   // layout not as expected: leave it untouched
  const G=[['TRANSPORT',[k[0],by('Stop'),by('Clear'),knob('BPM'),knob('SWING')]],
   ['PATTERN',[sel(0),sel(1),sel(2),by('‹'),k.find(e=>e.classList&&e.classList.contains('page-label')),by('›')]],
   ['EXPORT',[by('LOOP-READY'),by('+MIDI'),by('BOUNCE'),by('↓ .MID')]],'BR',
   ['GENERATE',[sel(5),sel(6),sel(7),by('DRIP+LFO'),by('⚡ PSY GEN')]],
   ['AUTOMATION',[by('AUTO'),by('ARM'),sel(3),by('CLEAR LANE'),sel(4)]],'SP',['VIEW',[sw]]];
  const used=new Set(G.flatMap(g=>Array.isArray(g)?g[1]:[]));const rest=k.filter(e=>!used.has(e));
  tr.classList.add('grp');tr.textContent='';let first=true;
  for(const it of G){
    if(it==='BR'||it==='SP'){const d=document.createElement('div');d.className=it==='BR'?'sq-br':'sq-sp';tr.appendChild(d);if(it==='BR')first=true;continue}
    const g=document.createElement('div');g.className='sq-g'+(first?' first':'')+(it[0]==='VIEW'?' sq-view':'');first=false;
    g.innerHTML='<span class="sq-gl">'+it[0]+'</span><div class="sq-gr"></div>';for(const e of it[1])if(e)g.lastChild.appendChild(e);tr.appendChild(g)}
  for(const e of rest)tr.appendChild(e);   // anything not listed stays on the page
  // the ARP view gets the same chassis: grouped header, VIEW in the same place
  const page=document.querySelector('.page-seq'),home=tr.querySelector('.sq-g:last-child .sq-gr'),arpHome=groupArp();
  // STEPS and ARP share one frame: the ARP header takes the exact box of the STEPS header, so switching views never moves anything
  const band=document.querySelector('.page-seq .sq-band');
  const fit=()=>{if(!band||!arpHome)return;band.style.cssText='';tr.style.height='';
    const k=(tr.getBoundingClientRect().width/tr.offsetWidth)||1,cs=getComputedStyle(tr);   // the page is scaled to fit the window: work in its own pixels
    const arp=page.classList.contains('sq-show-arp');
    if(arp){Object.assign(band.style,{boxSizing:'border-box',width:tr.offsetWidth+'px',minHeight:'0',margin:'0',padding:cs.padding,background:cs.backgroundColor,borderColor:cs.borderTopColor,borderRadius:cs.borderRadius})}
    const h=Math.max(tr.offsetHeight,arp?band.offsetHeight:0);tr.style.height=h+'px';
    if(!arp)return;band.style.height=h+'px';
    const t=tr.getBoundingClientRect(),b=band.getBoundingClientRect();
    band.style.position='relative';band.style.left=((t.left-b.left)/k)+'px';band.style.top=((t.top-b.top)/k)+'px'};
  const place=()=>{const arp=page.classList.contains('sq-show-arp');const to=arp?(arpHome||page):home;if(sw.parentElement!==to)to.appendChild(sw);requestAnimationFrame(fit)};
  window.addEventListener('resize',()=>requestAnimationFrame(fit));
  new MutationObserver(place).observe(page,{attributes:true,attributeFilter:['class']});place();
  return true}
const st=document.createElement('style');st.textContent='.page-seq .transport.grp{display:flex!important;flex-wrap:wrap;gap:10px 0;align-items:stretch}.sq-g{display:flex;flex-direction:column;gap:6px;padding:0 14px;border-left:1px solid #2a2e35}.sq-g.first{border-left:0;padding-left:0}.sq-gl{font-size:9px;letter-spacing:.16em;color:var(--dim,#8a8f98)}.sq-gr{display:flex;align-items:center;gap:6px;flex:1;flex-wrap:wrap}.sq-br{flex-basis:100%;height:0}.sq-sp{flex:1}.sq-g select{max-width:150px}.sq-g .sq-switch{position:static!important;transform:none!important;margin:0!important}.page-seq .transport.grp,.sq-band.sq-band-grp{position:relative}.sq-g.sq-view{position:absolute;right:8px;bottom:8px;border-left:0}';
st.textContent+='.sq-band.sq-band-grp{display:block;min-height:0;padding:10px 14px}.sq-arp-head{display:flex;flex-wrap:wrap;gap:10px 0;align-items:stretch}.sq-arp-head .sq-hide{display:none}.sq-arp-head .ae-live{margin-left:0}.sq-arp-head .bk-r2{gap:8px}.sq-arp-head .sq-gr{gap:10px}.sq-arp-head .sq-bg-roll{min-width:150px}.sq-arp-head .ae-roll{width:170px}';
document.head.appendChild(st);
const iv=setInterval(()=>{try{if(group())clearInterval(iv)}catch(e){clearInterval(iv);console.error('seq groups:',e)}},300);
})();</script><!--}F-->"""
_b = '<!--F{--><script id="engines-row">'
assert s.count(_b) == 1
s = s.replace(_b, SEQG + _b)
open(out, 'w', encoding='utf8').write(s)
print('seq groups added')

# names: PLAY's ENGINE panel → FM / PD; MACRO's ENGINE → CHARACTER with TORQUE (was DnB ENGINE) and ATMOS; MACRO's WT ENGINE → the ENGINES row
s = open(out, encoding='utf8').read()
REN = r"""<!--F{--><script id="ui-names">(function(){
function go(){
  const perf=document.querySelector('.page-perf'),play=document.querySelector('.page-play'),dnb=document.getElementById('dnbMode'),atm=document.getElementById('atmosMode');
  if(!perf||!play||!dnb||!atm||!window.__engRow)return false;
  for(const h of play.querySelectorAll('section.panel h3'))if(h.textContent.trim()==='ENGINE')h.textContent='FM / PD';
  for(const e of perf.querySelectorAll('.pf-lab'))if(e.textContent.trim()==='ENGINE')e.textContent='CHARACTER';
  dnb.textContent='TORQUE';atm.textContent='ATMOS';
  const fix=()=>{const t=dnb.title;const n=t.replace('a DnB engine preset','a TORQUE preset').replace('the DnB macros','the TORQUE macros');if(n!==t)dnb.title=n};
  new MutationObserver(fix).observe(dnb,{attributes:true,attributeFilter:['title']});fix();
  const wt=[...perf.querySelectorAll('button')].find(b=>b.textContent.trim()==='WT ENGINE');
  if(wt){const lab=document.createElement('div');lab.className='pf-lab';lab.textContent='ENGINES';const r=window.__engRow();r.classList.add('eng-col');wt.replaceWith(lab);lab.after(r)}
  return true}
const st=document.createElement('style');st.textContent='.eng-row.eng-col{display:grid;grid-template-columns:repeat(3,1fr);gap:4px}.eng-row.eng-col .eng-l{display:none}.eng-row.eng-col button{padding:7px 0;font-size:8px;letter-spacing:.06em}';document.head.appendChild(st);
const iv=setInterval(()=>{try{if(go())clearInterval(iv)}catch(e){clearInterval(iv);console.error('ui names:',e)}},300);
})();</script><!--}F-->"""
_b = '<!--F{--><script id="formula-hooks">'
assert s.count(_b) == 1
s = s.replace(_b, REN + _b)
open(out, 'w', encoding='utf8').write(s)
print('names added')
