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

# one home per control: LFO 1-2 are edited on the LFO page (PLAY and MOD show them moving, with a link);
# the filter lives on PLAY (the LFO page's copy goes); the PRESET page's extra modulation moves to MOD
s = open(out, encoding='utf8').read()
ONE = r"""<!--F{--><script id="one-home">(function(){
const tab=id=>{const t=document.querySelector('.tabs [data-page="'+id+'"]');if(t)t.click()};
function mirror(panel,where){
  if(!panel||panel.dataset.oneHome)return;panel.dataset.oneHome=1;panel.classList.add('oh-lfo');
  const segs=[...panel.querySelectorAll(':scope > .segs')],kn=panel.querySelector(':scope > .knobs'),link=panel.querySelector(':scope > .lfo-link');
  const info=document.createElement('div');info.className='oh-info';
  const txt=document.createElement('span');txt.className='oh-txt';
  const go=document.createElement('button');go.type='button';go.className='oh-go';go.textContent='EDIT ON LFO PAGE ›';go.title='LFO 1 and 2 are set on the LFO page: shape, rate, morph, fold, routes and steps';go.onclick=()=>tab('lfo');
  info.append(txt,go);(kn||panel.lastElementChild).after(info);
  for(const e of [...segs,kn,link])if(e)e.classList.add('oh-hide');
  const paint=()=>{const w=segs[0]&&segs[0].querySelector('button.on'),k=kn&&kn.querySelector('.kv'),l=link&&link.querySelector('button.on,.on');
    txt.textContent=[w&&w.textContent.trim(),k&&k.textContent.trim()+(/Hz/.test(k.textContent)?'':' Hz'),l?'A + B':''].filter(Boolean).join('  ·  ')};
  paint();setInterval(paint,400)}
function go(){
  const play=document.querySelector('.page-play'),mod=document.querySelector('.page-mod'),lfo=document.querySelector('.page-lfo'),bank=document.querySelector('.page-bank');
  if(!play||!mod||!lfo||!bank)return false;
  // PLAY keeps its full LFO 1-2 editors: they are part of shaping the voice
  const mh=mod.querySelector('.mod-head');if(mh)for(const p of mh.querySelectorAll(':scope > section.panel'))mirror(p,'mod');
  const qf=lfo.querySelector('.lfo-qf');if(qf)qf.classList.add('oh-hide');
  // PRESET's EXTRA MODULATION moves under the matrix, in the same grouped style as SEQ
  const ex=[...bank.querySelectorAll('h4')].find(h=>/EXTRA MODULATION/.test(h.textContent)),mx=mod.querySelector('.matrix');
  if(ex&&mx){const sec=ex.closest('.bk-sec'),q=id=>sec.querySelector('#'+id),knob=l=>[...sec.querySelectorAll('.knob')].find(k=>(k.querySelector('.kl')||{}).textContent===l);
    const parts={L3:q('bkL3'),L3w:q('bkL3w'),L4:q('bkL4'),L4w:q('bkL4w'),Ch:q('bkCh'),FA:q('bkFA'),FB:q('bkFB'),Mpe:q('bkMpe')};
    const ks=['LFO3 RATE','LFO3 DEPTH','LFO4 RATE','LFO4 DEPTH','CHAOS RATE','CHAOS AMT','WAVE POS'].map(knob);
    if(!Object.values(parts).some(x=>!x)&&!ks.some(x=>!x)){
      const note=sec.querySelector('.bk-exp-note');
      const lab=(sel,t)=>{const l=sel.closest('label');if(l){for(const n of [...l.childNodes])if(n.nodeType===3)n.remove();l.title=t;return l}return sel};
      const mpe=parts.Mpe.closest('label');if(mpe)for(const n of [...mpe.childNodes])if(n.nodeType===3&&n.textContent.trim())n.textContent=' MPE';
      const kn=(...k)=>{const d=document.createElement('div');d.className='knobs bk-knobs oh-kn';d.append(...k);return d};
      const G=[['LFO 3',[lab(parts.L3,'LFO 3 destination'),lab(parts.L3w,'LFO 3 wave'),kn(ks[0],ks[1])]],['LFO 4',[lab(parts.L4,'LFO 4 destination'),lab(parts.L4w,'LFO 4 wave'),kn(ks[2],ks[3])]],
        ['CHAOS',[lab(parts.Ch,'Chaos destination'),kn(ks[4],ks[5])]],['FILTER A · B',[lab(parts.FA,'Filter A type'),lab(parts.FB,'Filter B type'),mpe||parts.Mpe]],['WAVE',[kn(ks[6])]]];
      const box=document.createElement('div');box.className='oh-extra';
      const top=document.createElement('div');top.className='mx-top oh-x-top';top.innerHTML='<b>EXTRA MODULATION · THIS PRESET</b>';if(note)top.title=note.textContent.replace('(hover for more)','').trim();
      const row=document.createElement('div');row.className='grp oh-x-row';let first=true;
      for(const [n,els] of G){const g=document.createElement('div');g.className='sq-g'+(first?' first':'');first=false;g.innerHTML='<span class="sq-gl">'+n+'</span><div class="sq-gr"></div>';g.lastChild.append(...els);row.appendChild(g)}
      box.append(top,row);mx.appendChild(box);sec.classList.add('oh-hide')}}
  return true}
const st=document.createElement('style');st.textContent='.oh-hide{display:none!important}.oh-info{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:8px}.oh-txt{font:10px var(--mono,monospace);color:var(--accent,#e2a84a);letter-spacing:.06em}.oh-go{background:#18191b;color:var(--dim,#8a8f98);border:1px solid var(--line-2,#3a3d42);border-radius:5px;padding:4px 8px;font:inherit;font-size:9px;letter-spacing:.1em;cursor:pointer}.oh-go:hover{border-color:var(--accent,#e2a84a);color:var(--text,#e6ebf4)}.page-play .oh-lfo canvas.display{flex:1;min-height:90px}.oh-extra{margin-top:4px;border-top:1px solid #23272e;padding-top:8px}.oh-x-top b{font-size:10px;letter-spacing:.16em;color:var(--accent,#e2a84a);font-weight:600}.oh-x-row{display:flex;flex-wrap:wrap;gap:8px 0;margin-top:6px}.oh-x-row select{background:#090a0c;color:var(--text);border:1px solid var(--line);border-radius:5px;padding:4px 5px;font:inherit;font-size:10px;max-width:110px}.oh-x-row .oh-kn{display:flex;gap:10px;margin:0;padding:0}.oh-x-row label{display:flex;align-items:center;gap:4px;font-size:9px;letter-spacing:.08em;color:var(--dim)}.page-mod .mod-head .oh-lfo{padding-top:6px;padding-bottom:6px}.page-mod .mx-tools{display:flex!important;flex-direction:row!important;flex-wrap:wrap;gap:6px 26px;align-items:center}.page-mod .mx-tools>*{margin:0!important}.oh-info .oh-txt{white-space:nowrap}.page-play .oh-lfo .oh-info{flex-wrap:wrap}';
document.head.appendChild(st);
const iv=setInterval(()=>{try{if(go())clearInterval(iv)}catch(e){clearInterval(iv);console.error('one home:',e)}},300);
})();</script><!--}F-->"""
_b = '<!--F{--><script id="formula-hooks">'
assert s.count(_b) == 1
s = s.replace(_b, ONE + _b)
open(out, 'w', encoding='utf8').write(s)
print('one home added')

# PLAY fits the window: the displays give way so the MACROS strip is always fully visible; DRIP becomes a view inside the FILTER panel
s = open(out, encoding='utf8').read()
FIT = r"""<!--F{--><script id="play-fit">(function(){
function go(){
  const play=document.querySelector('.page-play'),drip=play&&play.querySelector(':scope > .drip-strip');
  const fp=play&&[...play.querySelectorAll('section.panel.filter-panel')][0];if(!play||!drip||!fp)return false;
  const h3=fp.querySelector(':scope > h3');if(!h3)return false;
  const filt=[...fp.children].filter(e=>e!==h3);
  const tabs=document.createElement('span');tabs.className='pf-tabs';
  tabs.innerHTML='<button type="button" data-v="f" class="on" title="Filter type, cutoff, resonance and the rest">FILTER</button><button type="button" data-v="d" title="DRIP: the droplet / rain resonator for this layer">DRIP<i class="pf-dot"></i></button>';
  h3.classList.add('pf-h3');h3.appendChild(tabs);
  const view=document.createElement('div');view.className='pf-drip';view.hidden=true;view.appendChild(drip);fp.appendChild(view);
  const show=v=>{for(const b of tabs.children)b.classList.toggle('on',b.dataset.v===v);for(const e of filt)e.classList.toggle('oh-hide',v==='d');view.hidden=v!=='d'};
  tabs.addEventListener('click',e=>{const b=e.target.closest('[data-v]');if(b)show(b.dataset.v)});
  // LFO 1-2 on PLAY: LINK A+B moves up beside the title, so the editor fits with its RETRIG
  for(const p of play.querySelectorAll('section.panel')){const t=p.querySelector(':scope > h3'),lk=p.querySelector(':scope > .lfo-link');
    if(t&&lk&&/^LFO [12]$/.test(t.textContent.trim())){t.classList.add('pf-h3');lk.classList.add('pf-link');
      // RETRIG moves up between the title and LINK A+B; both use the small FILTER | DRIP button size
      const rs=[...p.querySelectorAll(':scope > .segs')].find(g=>/^RETRIG$/.test(g.textContent.trim()));
      const grp=document.createElement('span');grp.className='pf-tabs pf-lfo-btns';if(rs){rs.classList.add('pf-retrig');grp.appendChild(rs)}grp.appendChild(lk);t.appendChild(grp);p.classList.add('pf-lfo')}}
  // the LFO pictures match the ADSR pictures beside them
  const env=play.querySelector('.env-row canvas.display.env');
  const match=()=>{if(!env||!env.offsetHeight)return;const h=env.offsetHeight,k=(env.getBoundingClientRect().height/h)||1;
    for(const c of play.querySelectorAll('.pf-lfo canvas.display')){if(c.style.height!==h+'px')c.style.setProperty('height',h+'px','important');
      // same line as the ADSR picture: nudge by the difference in tops (in the page's own pixels)
      const d=(env.getBoundingClientRect().top-c.getBoundingClientRect().top)/k;if(Math.abs(d)>.5){const m=(parseFloat(getComputedStyle(c).marginTop)||0)+d;c.style.setProperty('margin-top',m+'px','important')}}};
  match();if(env&&window.ResizeObserver)new ResizeObserver(()=>requestAnimationFrame(match)).observe(env);window.addEventListener('resize',()=>requestAnimationFrame(match));
  const dot=tabs.querySelector('.pf-dot'),onBtn=drip.querySelector('.drip-on');
  setInterval(()=>{dot.classList.toggle('live',!drip.classList.contains('is-off'))},400);
  return true}
const st=document.createElement('style');st.textContent=
 '.page-play{height:100%!important;min-height:0!important;grid-template-rows:minmax(0,1.2fr) minmax(0,1fr) auto!important}'+
 '.page-play > .voice{padding-top:2px!important;padding-bottom:2px!important}.page-play .knob svg{width:30px!important;height:30px!important}.page-play .osc-row .knobs2 .knob svg,.page-play .filter-row2 .knob svg,.page-play .env-grid .knob svg{width:26px!important;height:26px!important}'+
 '.page-play section.panel canvas.display{flex:1 1 0!important;min-height:22px!important;height:auto!important}'+
 '.pf-h3{display:flex;align-items:center;justify-content:space-between}.pf-tabs{display:inline-flex;gap:3px}'+
 '.pf-tabs button{position:relative;background:#18191b;color:var(--dim,#8a8f98);border:1px solid var(--line-2,#3a3d42);border-radius:4px;padding:1px 8px;font:inherit;font-size:9px;letter-spacing:.12em;cursor:pointer}'+
 '.pf-tabs button.on{background:var(--accent,#e2a84a);color:var(--accent-ink,#2a1c08);border-color:var(--accent,#e2a84a)}'+
 '.pf-dot{display:none;position:absolute;top:-3px;right:-3px;width:6px;height:6px;border-radius:50%;background:var(--accent,#e2a84a);box-shadow:0 0 6px var(--accent,#e2a84a)}.pf-dot.live{display:block}'+
 '.pf-drip{flex:1;display:flex;flex-direction:column;min-height:0}.pf-drip[hidden]{display:none}'+
 '.pf-link,.pf-retrig{display:inline-flex!important;align-items:center;margin:0!important;padding:0!important;border:0!important;background:none!important;width:auto!important}.pf-link>:not(button){display:none!important}'+
 '.pf-lfo-btns button{position:relative;background:#18191b!important;color:var(--dim,#8a8f98)!important;border:1px solid var(--line-2,#3a3d42)!important;border-radius:4px!important;padding:0 8px!important;font:inherit!important;font-size:9px!important;letter-spacing:.12em!important;line-height:14px!important;min-width:0!important;height:auto!important;box-shadow:none!important;cursor:pointer}'+
 '.pf-lfo-btns button.on{background:var(--accent,#e2a84a)!important;color:var(--accent-ink,#2a1c08)!important;border-color:var(--accent,#e2a84a)!important}'+
 '.page-play .pf-h3{position:relative}.page-play .pf-h3>.pf-tabs{position:absolute;right:0;top:50%;transform:translateY(calc(-50% + 3px))}.page-play section.panel.pf-lfo canvas.display{flex:none!important}.page-play .pf-lfo{justify-content:space-between}.page-play .pf-h3{margin-top:0!important;margin-bottom:0!important}.pf-lfo-btns,.pf-tabs{line-height:14px}'+
 '.pf-drip .drip-strip{display:flex!important;flex-wrap:wrap;align-content:flex-start;gap:8px 12px;border:0!important;background:none!important;padding:6px 0 0!important;margin:0!important;max-height:none!important;overflow:visible!important}'+
 '.pf-drip .drip-strip .group{border:0!important;padding:0!important;margin:0!important}.pf-drip .drip-head{display:flex!important;flex-direction:row!important;align-items:center;gap:8px}.pf-drip .drip-title{display:none!important}.pf-drip .drip-strip{gap:4px 12px!important;padding-top:2px!important}.pf-drip .drip-pattern{display:flex!important;flex-direction:row!important;align-items:center;gap:8px}'+
 '.pf-drip .drip-strip .group:nth-child(3),.pf-drip .drip-strip .group:nth-child(4){display:flex;width:100%;justify-content:space-between}'+
 '.pf-drip .drip-strip{flex:1 1 auto!important;align-content:space-evenly!important;padding:8px 0 4px!important}';
document.head.appendChild(st);
const iv=setInterval(()=>{try{if(go())clearInterval(iv)}catch(e){clearInterval(iv);console.error('play fit:',e)}},300);
})();</script><!--}F-->"""
_b = '<!--F{--><script id="formula-hooks">'
assert s.count(_b) == 1
s = s.replace(_b, FIT + _b)
open(out, 'w', encoding='utf8').write(s)
print('play fit added')

# PLAY waveform colours (waveform lines only, muted): OSC cyan, FILTER amber, ADSR emerald, LFO violet
s = open(out, encoding='utf8').read()
WFC = r"""<!--F{--><script id="wave-colours">(function(){
const C={osc:'#5fb4c2',filter:'#d0924a',env:'#5bb889',lfo:'#a57bcf'};
function tint(canvas,col){
  if(!canvas||canvas.__wfc)return;const g=canvas.getContext('2d');if(!g)return;canvas.__wfc=1;
  const P=Object.getOwnPropertyDescriptor(CanvasRenderingContext2D.prototype,'strokeStyle');
  const acc=String(getComputedStyle(document.querySelector('.plugin')||document.body).getPropertyValue('--accent')).trim().toLowerCase();
  const swap=new Set(['#e2a84a','#6ee0d2',acc]);
  Object.defineProperty(g,'strokeStyle',{configurable:true,get(){return P.get.call(this)},set(v){P.set.call(this,(typeof v==='string'&&swap.has(v.trim().toLowerCase()))?col:v)}})}
function go(){
  const play=document.querySelector('.page-play');if(!play)return false;let n=0;
  for(const p of play.querySelectorAll('section.panel')){const h=((p.querySelector(':scope > h3')||{}).firstChild||{}).textContent||'';let k=null;
    if(/^OSC/.test(h))k='osc';else if(/^FILTER ENV/.test(h)||/^AMP ENV/.test(h))k='env';else if(/^FILTER/.test(h))k='filter';else if(/^LFO/.test(h))k='lfo';
    if(k){tint(p.querySelector('canvas.display'),C[k]);n++}}
  if(n<8)return false;window.dispatchEvent(new Event('resize'));return true}
const iv=setInterval(()=>{try{if(go())clearInterval(iv)}catch(e){clearInterval(iv);console.error('wave colours:',e)}},300);
})();</script><!--}F-->"""
_b = '<!--F{--><script id="formula-hooks">'
assert s.count(_b) == 1
s = s.replace(_b, WFC + _b)
open(out, 'w', encoding='utf8').write(s)
print('wave colours added')

# MACRO page fits the window: the help line moves up into the title row (opens as a popover), tighter row gaps, so the MACROS dials are fully visible
s = open(out, encoding='utf8').read()
MF = r"""<!--F{--><script id="macro-fit">(function(){
function go(){const sec=document.querySelector('.page-perf section.pf'),h=sec&&sec.querySelector(':scope > h3'),help=sec&&sec.querySelector('.pf-help');
  if(!sec||!h||!help)return false;h.classList.add('mf-h3');help.hidden=true;help.style.display='none';   // kept out for now: the instruction manual will be its own page
  if(false){h.appendChild(help);help.classList.add('mf-help');
  const body=document.createElement('div');body.className='mf-body';for(const n of [...help.childNodes])if(!(n.nodeType===1&&n.tagName==='SUMMARY'))body.appendChild(n);help.appendChild(body);}
  const w=document.createTreeWalker(help,NodeFilter.SHOW_TEXT);for(let n;(n=w.nextNode());)n.textContent=n.textContent.replace('ENGINE: DnB and ATMOS','CHARACTER: TORQUE and ATMOS').replace('WT switches the wavetable kit, as on the WAVE page.','ENGINES switches Mosaic, the wavetable kit and Formula, as on the WAVE and FORMULA pages.');
  return true}
const st=document.createElement('style');st.textContent=
 '.page-perf section.pf>h3.mf-h3{z-index:40;position:relative!important;align-self:stretch!important;width:auto!important;white-space:nowrap;overflow:visible!important}'+
 '.page-perf .mf-help{position:absolute!important;right:0;top:-3px;z-index:8;margin:0!important;padding:0!important;border:0!important;background:none!important;font-weight:400;text-align:right;white-space:normal}'+
 '.page-perf .mf-help>summary{display:inline-block;width:auto!important;margin:0!important;white-space:nowrap;cursor:pointer}'+
 '.page-perf .mf-help .mf-body{position:absolute;right:0;top:calc(100% + 6px);width:min(1100px,88vw);text-align:left;background:var(--panel,#121316);border:1px solid var(--line-2,#3a3d42);border-radius:8px;padding:8px 14px 10px;box-shadow:0 8px 24px rgba(0,0,0,.55);max-height:60vh;overflow:auto;z-index:41}.page-perf .mf-help:not([open]) .mf-body{display:none}'+
 '.page-perf .pf-stage{row-gap:6px!important}.page-perf .pf-unders .knob svg{width:34px!important;height:34px!important}.page-perf .pf-strip .sc-win canvas{max-height:46px!important}';
document.head.appendChild(st);
const iv=setInterval(()=>{try{if(go())clearInterval(iv)}catch(e){clearInterval(iv);console.error('macro fit:',e)}},300);
})();</script><!--}F-->"""
_b = '<!--F{--><script id="formula-hooks">'
assert s.count(_b) == 1
s = s.replace(_b, MF + _b)
open(out, 'w', encoding='utf8').write(s)
print('macro fit added')

# no layout jump on load: the pages stay hidden until every layout script has run (a 3 s safety net shows them regardless);
# the scripts check every 30 ms instead of every 300 ms
import re as _re
s = open(out, encoding='utf8').read()
_pat = _re.compile(r"const iv=setInterval\(\(\)=>\{try\{if\((\w+)\(\)\)clearInterval\(iv\)\}catch\(e\)\{clearInterval\(iv\);console\.error\('([^']*)',e\)\}\},300\);")
_n = len(_pat.findall(s)); assert _n == 7, _n
s = _pat.sub(lambda m: "window.__mfWait&&window.__mfWait.add('%s');const iv=setInterval(()=>{try{if(%s()){clearInterval(iv);window.__mfWait&&window.__mfWait.done('%s')}}catch(e){clearInterval(iv);window.__mfWait&&window.__mfWait.done('%s');console.error('%s',e)}},30);" % (m.group(2), m.group(1), m.group(2), m.group(2), m.group(2)), s)
WAIT = r"""<!--F{--><style id="mf-wait-css">html.mf-wait .plugin .pages,html.mf-wait .plugin .tabs{visibility:hidden}</style><script id="mf-wait">(function(){
const d=document.documentElement,left=new Set();d.classList.add('mf-wait');
const show=()=>d.classList.remove('mf-wait');setTimeout(show,3000);
window.__mfWait={left,add(n){left.add(n)},done(n){left.delete(n);if(!left.size)requestAnimationFrame(show)}};
})();</script><!--}F-->"""
_h = '<head>'
assert s.count(_h) >= 1
s = s.replace(_h, _h + WAIT, 1)
open(out, 'w', encoding='utf8').write(s)
print('no-jump load added')

# PLAY waveform palette (lines only): OSC white, FILTER radiant amber, ADSR warm ivory, LFO muted coral
s = open(out, encoding='utf8').read()
_a = "const C={osc:'#5fb4c2',filter:'#d0924a',env:'#5bb889',lfo:'#a57bcf'};"
assert s.count(_a) == 1
s = s.replace(_a, "const C={osc:'#FFFFFF',filter:'#FF9E00',env:'#FDE68A',lfo:'#E8836B'};")
open(out, 'w', encoding='utf8').write(s)
print('palette: white / amber / ivory / tangerine')

# tidy batch: XLFO naming, WAVE header groups + one FILE menu, PRESET page balance
s = open(out, encoding='utf8').read()
TIDY = r"""<!--F{--><script id="tidy-batch">(function(){
const mk=(t,c,h)=>{const e=document.createElement(t);if(c)e.className=c;if(h!=null)e.innerHTML=h;return e};
// a small menu button holding several existing buttons (their own handlers are kept)
function menu(label,items,title){const w=mk('span','tb-menu'),b=mk('button','tb-mbtn',label+' ▾'),m=mk('div','tb-mlist');b.type='button';if(title)b.title=title;m.hidden=true;
  for(const it of items){if(it){it.classList.add('tb-mitem');m.appendChild(it);it.addEventListener('click',()=>{m.hidden=true})}}
  b.onclick=e=>{e.stopPropagation();m.hidden=!m.hidden};document.addEventListener('pointerdown',e=>{if(!w.contains(e.target))m.hidden=true});w.append(b,m);return w}
function xlfo(){ // the preset-level LFO 3 / LFO 4 (not the LFO page's LFO 3 / 4) become XLFO 1 / XLFO 2
  const ex=document.querySelector('.oh-extra');if(!ex)return false;
  for(const l of ex.querySelectorAll('.sq-gl'))l.textContent=l.textContent.replace(/^LFO 3$/,'XLFO 1').replace(/^LFO 4$/,'XLFO 2');
  for(const k of ex.querySelectorAll('.kl'))k.textContent=k.textContent.replace(/^LFO3 /,'XLFO1 ').replace(/^LFO4 /,'XLFO2 ');
  for(const o of document.querySelectorAll('.page-seq .transport option'))if(/^LFO [34] (RATE|DEPTH|DESTINATION|WAVEFORM)$/.test(o.textContent))o.textContent=o.textContent.replace('LFO 3','XLFO 1').replace('LFO 4','XLFO 2');
  return true}
function wave(){
  const h=document.querySelector('.page-wt .wtp-head'),acts=document.querySelector('.page-wt .wtp-actions');if(!h||!acts)return false;
  const j1=document.getElementById('wt-bank-json'),j2=document.getElementById('wt-copy-json');if(!j1||!j2)return false;
  const at=document.getElementById('wt-auto-target'),bank=document.getElementById('wt-presets'),eng=h.querySelector('.eng-row');
  for(const el of [at,bank,eng])if(el){const d=mk('span','tb-div');el.before(d)}
  acts.appendChild(menu('JSON',[j1,j2],'Table bank and table data as JSON (for development and sharing)'));
  return true}
function preset(){
  const page=document.querySelector('.page-bank'),file=page&&page.querySelector('.bk-file');if(!page||!file)return false;
  const ex=file.querySelector('#bkExpPreset'),eu=file.querySelector('#bkExpUser'),im=file.querySelector('#bkImport');if(!ex||!eu||!im)return false;
  file.appendChild(menu('FILE',[ex,eu,im],'Export this preset, export your user bank, or import'));
  page.classList.add('tb-bank');
  return true}
const done={};
function go(){for(const [k,f] of [['x',xlfo],['w',wave],['p',preset]])if(!done[k])done[k]=f();return done.x&&done.w&&done.p}
const st=document.createElement('style');st.textContent=
 '.tb-menu{position:relative;display:inline-block}.tb-mbtn{background:#18191b;color:var(--text,#e6ebf4);border:1px solid var(--line-2,#3a3d42);border-radius:5px;padding:4px 8px;font:inherit;font-size:9px;letter-spacing:.1em;cursor:pointer}'+
 '.tb-mlist{position:absolute;z-index:30;left:0;top:calc(100% + 3px);display:flex;flex-direction:column;gap:3px;min-width:150px;padding:5px;background:var(--panel,#121316);border:1px solid var(--line-2,#3a3d42);border-radius:6px;box-shadow:0 8px 20px rgba(0,0,0,.5)}.tb-mlist[hidden]{display:none}.tb-mlist .tb-mitem{width:100%;text-align:left}'+
 '.page-wt .wtp-head .tb-div{width:1px;align-self:stretch;background:#2a2e35;margin:3px 0;flex:none}.page-wt .wtp-head #wt-state{flex:1 1 0;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}'+
 '.page-bank.tb-bank{grid-template-columns:minmax(0,1.6fr) minmax(0,1fr)!important}'+
 '.page-bank.tb-bank .bk-browser{display:flex;flex-direction:column}.page-bank.tb-bank #bkList{flex:1 1 0;max-height:none!important;min-height:0}'+
 '.page-bank.tb-bank .bk-sim>div,.page-bank.tb-bank #bkSim{display:flex!important;flex-direction:column!important;align-items:stretch;gap:4px}.page-bank.tb-bank .bk-simb{text-align:left;padding:7px 10px;font-size:10px}';
document.head.appendChild(st);
window.__mfWait&&window.__mfWait.add('tidy');
const iv=setInterval(()=>{try{if(go()){clearInterval(iv);window.__mfWait&&window.__mfWait.done('tidy')}}catch(e){clearInterval(iv);window.__mfWait&&window.__mfWait.done('tidy');console.error('tidy:',e)}},30);
})();</script><!--}F-->"""
_b = '<!--F{--><script id="formula-hooks">'
assert s.count(_b) == 1
s = s.replace(_b, TIDY + _b)
open(out, 'w', encoding='utf8').write(s)
print('tidy batch added')

# Layer B gets its own cool palette, mirroring Layer A's warm one (lines only)
s = open(out, encoding='utf8').read()
_a = "const C={osc:'#FFFFFF',filter:'#FF9E00',env:'#FDE68A',lfo:'#E8836B'};"
assert s.count(_a) == 1
s = s.replace(_a, "const CA={osc:'#FFFFFF',filter:'#FF9E00',env:'#FDE68A',lfo:'#E8836B',fm:'#e2a84a'},CB={osc:'#C4DCFF',filter:'#8EB7FF',env:'#6F9BE8',lfo:'#E6E8EC',fm:'#8EB7FF'},C=CA;const plugEl=()=>document.querySelector('.plugin');const isB=()=>{const p=plugEl();return !!p&&p.classList.contains('layer-b')};")
_a = "  const swap=new Set(['#e2a84a','#6ee0d2',acc]);"
assert s.count(_a) == 1
s = s.replace(_a, "  const swap=new Set(['#e2a84a','#6ee0d2','#8eb7ff',acc]);")
_a = "set(v){P.set.call(this,(typeof v==='string'&&swap.has(v.trim().toLowerCase()))?col:v)}"
assert s.count(_a) == 1
s = s.replace(_a, "set(v){P.set.call(this,(typeof v==='string'&&swap.has(v.trim().toLowerCase()))?(isB()?CB:CA)[col]:v)}")
_a = "if(k){tint(p.querySelector('canvas.display'),C[k]);n++}}"
assert s.count(_a) == 1
s = s.replace(_a, "if(!k&&/^FM \\/ PD|^ENGINE/.test(h))k='fm';if(k){tint(p.querySelector('canvas.display'),k);n++}}")
open(out, 'w', encoding='utf8').write(s)
print('layer B palette added')
