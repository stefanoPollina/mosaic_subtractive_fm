"""Trial 36 (built on trial 35): the complete Formula | Theorem engine inside Mosaic, wired like WAVE (TABLE).
Builds trial 34 (layer source + matrix) from the live page, then adds the full lab engine and its Lab 032 interface.
Every addition is inside Formula markers.
usage: python3 build_trial35.py <live index.html> <lab032.html> <lab worklet js> <lab meta json> <out html>
"""
import json, re, subprocess, sys
live, labhtml, labw, labmeta, out = sys.argv[1:6]
subprocess.run(['python3', '/tmp/mh/build_formula_trial.py', live, labw, labmeta, '/tmp/mh/w39/_t34.html'], check=True, capture_output=True)
s = open('/tmp/mh/w39/_t34.html', encoding='utf8').read()
lab = open(labhtml, encoding='utf8').read()

def R(text, a, b, n=1):
    c = text.count(a); assert c == n, (a[:80], c); return text.replace(a, b)

# ---------------- Formula page interface (trial 36): Mosaic's panels, buttons and type; nothing that duplicates Mosaic ----------------
css = re.findall(r'<style>(.*?)</style>', lab, re.S)[0]
css = R(css, ':root{', ':host{')
css = R(css, 'html,body{background:#0b0c0e}body{margin:0;color:var(--text);font:12px var(--font)}', ':host{display:block;height:100%;color:var(--text);font:12px var(--font)}')
lb = lab[lab.index('<main class=plugin>'):lab.index('</main>')]
def G(p): return re.search(p, lb, re.S).group(0)
SEL = G(r'<select id=presetChoice.*?</select>')
INV = G(r'<div class=knob[^>]*title="Shared inversion[^"]*">.*?<input id=inversion[^>]*></div>')
VOL = G(r'<div class=knob tabindex=0 data-def=\.18 data-fmt=vol>.*?<input id=volume[^>]*></div>').replace('<span class=kl>VOL</span>', '<span class=kl>LEVEL</span>')
BPM = G(r'<label class=bpm>.*?</label>')
AUD = G(r'<div class=segs data-for=audition>.*?</select>')
MIX = G(r'<div class=segs data-for=mix.*?</select>')
WAVE = G(r'<select id=wave>.*?</select>')
DRY = G(r'<label class=pill title="Dry audition[^"]*"><input type=checkbox id=dry hidden>DRY</label>')
CAT = G(r'<select id=libraryCategory></select>'); FAM = G(r'<select id=libraryFamily></select>'); SRCH = G(r'<input id=librarySearch[^>]*>')
PSY = G(r'<div class=segs><label class=segbtn.*?</div><small id=psyLockNote></small>')
ROOT = G(r'<select id=root>.*?</select>')
ROUTE = G(r'<details class="inspector" style="margin-top:10px"><summary>ROUTING NOTES</summary>.*?</details>')
REFS = lab[lab.index('<section id="master-models"'):]
REFS = REFS[:REFS.index('</section>') + len('</section>')]
REFS = R(REFS, '<section id="master-models" class="card refs"><h2>MASTER MATHEMATICAL SYNTHESIS EQUATION REFERENCE (MODELS 1–18)</h2>', '<details id="master-models" class="card refs fp-fold"><summary>Master mathematical synthesis equations <small>18 models · reference</small></summary>')
REFS = R(REFS, 'Reference models are separate from the 126 executable library entries.', 'Reference models are separate from the 214 Formula presets.')
REFS = REFS[:-len('</section>')] + '</details>'
SEG = lambda i, items: '<div class=segs id=' + i + '>' + ''.join('<button data-v="%s" title="%s">%s</button>' % it for it in items) + '</div>'
body = f'''<main class=fp>
<div class=fp-hide>{BPM}<div id=status></div>{SEL}<input id=file type=file accept=.json hidden><small id=libraryCount></small></div>
<div class=fp-grid>
 <div class=fp-col>
  <section class="card fp-main">
   <div class=ch><h3>Formula</h3><span class=r><button id=start class=switch title="Formula engine on / off. Off: Mosaic plays as normal.">ON</button></span></div>
   {SEG('feMode', [('solo', "Only Formula is heard: Mosaic's layer A, layer B and WAVE are silent", 'FORMULA ONLY'), ('blend', "Formula plays together with Mosaic's own layers", '+ MOSAIC')])}
   <div class=fp-pair><span class=lbl>FX</span>{SEG('feBus', [('false', "Dry, as in the lab, straight to Mosaic's master volume", 'DRY'), ('true', "Through Mosaic's FX page: drive, delay, reverb, chorus, compressor, limiter", 'MOSAIC')])}<span class=lbl>Keys</span>{SEG('feKeys', [('root', "Each preset's home note sits on C, as on the lab's keyboard", 'ROOT'), ('abs', 'Every key plays its own pitch', 'PLAYED')])}</div>
   <small class=fp-msg id=feMsg hidden></small><small id=feState hidden></small>
  </section>
  <section class="card fp-lib" id=library>
   <div class=ch><h3>Formula presets</h3><span class=r><button id=previousPreset class=fp-nav title="Previous">◀</button><button id=nextPreset class=fp-nav title="Next">▶</button></span></div>
   <div class=fp-two>{CAT}{FAM}</div>
   {SRCH}
   <div class=fp-list id=fpList role=listbox aria-label="Formula presets"></div>
   <div class=fp-kv><span class=lbl>Psy</span>{PSY}</div>
   <div class="sub detail" id=libraryDetail></div>
   <div class=fp-file><button id=save title="Download the Formula rack as JSON">EXPORT</button><button id=load title="Load a Formula rack from a JSON file">IMPORT</button></div>
  </section>
 </div>
 <div class="fp-col fp-mid">
  <section class=card>
   <div class=ch><h3>Formula rack</h3><span class=r><button id=test class=pill title="440 Hz test tone">TEST</button><button id=hold class=pill title="Hold the root note">HOLD</button><button id=stop class=pill title="Release every Formula voice">PANIC</button><span class=fp-gap></span><button id=restart class=pill>RESTART CYCLE</button><button id=add class=pill>+ INSTANCE</button></span></div>
   <div class=fp-hg>
    <span class=lbl>Audition</span><div class=fp-cell>{AUD}</div><span class=lbl>Mix</span><div class=fp-cell>{MIX}</div><div class="knobs fp-knobs">{INV}{VOL}</div>
    <span class=lbl>Notes</span><div class=fp-cell>{SEG('feFollow', [('A', 'Formula plays the notes Mosaic sends to layer A', 'LAYER A'), ('B', 'Formula plays the notes Mosaic sends to layer B', 'LAYER B'), ('A+B', 'Formula plays the notes of both layers', 'A + B')])}</div><span class=lbl>Voices</span><div class=fp-cell>{SEG('feVoices', [(str(n), str(n) + (' voice' if n == 1 else ' voices'), str(n)) for n in (1, 2, 4, 6, 8)])}</div>
    <span class=lbl>Source</span><div class="fp-cell fp-src">{WAVE}{DRY}</div><span class=lbl>Root</span><div class=fp-cell>{ROOT}</div>
   </div>
  </section>
  <div id=rack></div>
  {ROUTE}
  {REFS}
 </div>
 <div class=fp-col>
  <section class=card><div class=ch><h3>Waveform</h3></div><canvas id=scope width=600 height=110></canvas></section>
  <section class=card><div class=ch><h3>Spectrum</h3></div><canvas id=spectrum width=600 height=110></canvas></section>
  <section class=card><div class=ch><h3>Spectrogram</h3><span class=r><small>newest at right</small></span></div><canvas id=spectrogram width=300 height=120></canvas></section>
  <section class=card><div class=ch><h3>Trajectory</h3><span class=r><small id=temporalLabel>Trajectory</small></span></div><canvas id=trajectory width=600 height=130></canvas></section>
 </div>
</div>
</main>'''
css += r'''
.fp{display:block;height:100%}.fp-hide{display:none!important}
.fp-grid{display:grid;grid-template-columns:264px minmax(0,1fr) 300px;gap:8px;height:100%}
.fp-col{display:flex;flex-direction:column;gap:8px;min-height:0;overflow:auto;scrollbar-width:thin;scrollbar-color:#3a3d42 transparent}
.card{background:linear-gradient(180deg,#17181a,#101113);border:1px solid var(--line);border-radius:10px;box-shadow:inset 0 1px 0 rgba(255,255,255,.04);padding:7px 10px 10px;gap:7px}
.ch{min-height:20px}.ch h3{font-size:10px;letter-spacing:.16em;color:var(--accent);font-weight:700}
.segs{display:flex;gap:3px}.segs button,.segs .segbtn{flex:1;min-width:0;border:1px solid #343c4e;background:#111214;color:var(--dim);border-radius:4px;font-size:9px;letter-spacing:.08em;padding:4px 2px}
.segs button.on,.segs button.active,.segs .segbtn:has(input:checked){color:var(--accent-ink);background:var(--accent);border-color:var(--accent);font-weight:700}
.pill,details.inspector button,.fp-file button,.fp-nav{display:inline-flex;align-items:center;background:#18191b;color:var(--text);border:1px solid var(--line-2);border-radius:5px;padding:4px 7px;font-size:9px;letter-spacing:.1em;cursor:pointer;white-space:nowrap}
.pill:hover,details.inspector button:hover,.fp-file button:hover,.fp-nav:hover{border-color:var(--accent);color:var(--text)}
.pill.on,.pill:has(input:checked){background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}
.switch{border:1px solid #3a4254;background:#111214;color:var(--dim);border-radius:99px;min-width:34px;height:22px;padding:0 9px;letter-spacing:.08em;font-size:10px;font-weight:700;cursor:pointer}
.switch.on{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}
select,input[type=search]{background:#090a0c;color:var(--text);border:1px solid var(--line);border-radius:5px;padding:4px 6px;font-size:10px;letter-spacing:.04em;min-width:0}
.fp-kv{display:grid;grid-template-columns:46px minmax(0,1fr) auto;gap:6px;align-items:center}.fp-kv>.segs{grid-column:2/-1}
.fp-kv select{width:100%}
.fp-pair{display:grid;grid-template-columns:auto minmax(0,1fr) auto minmax(0,1fr);gap:5px;align-items:center}
.fp-msg{font:9px var(--mono);color:var(--dim);line-height:1.4}
.fp-lib{flex:1;min-height:300px}.fp-two{display:grid;grid-template-columns:1fr 1fr;gap:6px}.fp-lib input[type=search]{width:100%}
.fp-list{flex:1;min-height:150px;overflow:auto;border:1px solid var(--line);border-radius:6px;background:#090a0c;scrollbar-width:thin;scrollbar-color:#3a3d42 transparent}
.fp-h{position:sticky;top:0;z-index:1;padding:5px 8px 3px;font-size:9px;letter-spacing:.14em;color:#d9a441;font-weight:700;background:#10141c;border-bottom:1px solid #2a3142;text-transform:uppercase}
.fp-it{display:block;width:100%;text-align:left;padding:3px 8px;font-size:11px;border:0;border-bottom:1px solid #171c28;background:none;color:var(--text);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;cursor:pointer}
.fp-it:hover{background:#14161a}.fp-it.on{color:var(--accent);background:rgba(226,168,74,.12)}
.fp-file{display:flex;gap:4px}
.fp-lib .detail{max-height:30px;overflow:hidden;font-size:9px;line-height:1.35}
.fp-ctl{display:flex;align-items:center;gap:6px;flex-wrap:wrap}.fp-ctl .segs{flex:1;min-width:150px}.fp-ctl select{flex:none;width:auto}.fp-gap{width:10px;display:inline-block}.module>.ch{flex-wrap:nowrap;gap:8px}.module>.ch h3{font-size:9px;letter-spacing:.1em;min-width:0;flex:0 1 auto;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.module>.ch h3 small{font-size:8px}.module>.ch>.tag{flex:0 1 auto;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.module>.ch>.r{flex:none;margin-left:auto}.module .row{flex-wrap:wrap;row-gap:6px}.module .row>.tag:not(:first-child){margin-left:8px}.module select.fp-sm{width:auto;max-width:150px;padding:3px 5px;font-size:9px}.refs.fp-fold>summary,.fp-fold>summary{list-style:none;cursor:pointer;font-size:9px;letter-spacing:.14em;color:var(--accent);font-weight:700;text-transform:uppercase;padding:2px 0}.fp-fold>summary::-webkit-details-marker{display:none}.fp-fold>summary::before{content:'▸ ';color:var(--dim)}.fp-fold[open]>summary::before{content:'▾ '}.fp-fold>summary small{color:var(--dim);font-weight:400;letter-spacing:.08em;text-transform:none;margin-left:6px}.fp-hg{display:grid;grid-template-columns:auto minmax(0,1fr) auto minmax(0,1fr) auto;gap:6px 8px;align-items:center}.fp-hg>.lbl{text-align:right}.fp-hg .fp-knobs{grid-column:5;grid-row:1/4;align-self:center}.fp-cell>.segs{width:100%}.fp-src{display:flex;gap:6px;align-items:center}.fp-hg select{width:auto}.fp-main .fp-msg{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.fp-knobs{flex:none;gap:4px}.fp-knobs .knob{width:46px}.fp-knobs .knob svg{width:30px;height:30px}
.fp-mid #rack{gap:8px}
.refs{margin:0}
#scope{height:84px}#spectrum{height:72px}#spectrogram{height:104px}#trajectory{height:86px}.fp-col:last-child .ch{min-height:16px}.fp-col:last-child .ch .r{min-width:0;overflow:hidden}.fp-col:last-child .ch small{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:150px}
'''
# ---------------- lab script: scoped to the shadow root, driven by Mosaic ----------------
js = re.findall(r'<script>(.*?)</script>', lab, re.S)[-1]
js = R(js, 'const $=id=>document.getElementById(id)', 'const $=id=>root.getElementById(id)')
js = js.replace('document.querySelectorAll(', 'root.querySelectorAll(').replace('document.querySelector(', 'root.querySelector(').replace('document.activeElement', 'root.activeElement')
js = R(js, "registerProcessor('lab',Lab)", "registerProcessor('formula-lab',Lab)")
# the lab's own piano keys and computer keyboard: Mosaic plays the notes now
i = js.index("for(let i=0;i<13;i++){let key=document.createElement('button')"); j = js.index('function draw(){', i)
js = js[:i] + js[j:]
js = js.replace('document.addEventListener(', 'root.addEventListener(')
# audio: Mosaic's context, voices, output into Mosaic's FX bus
i = js.index('async function enable(){'); j = js.index('\n', i)
TOP = r"""var FE={on:false,follow:'A',mode:'solo',voices:1,bus:false,keys:'root'},voices=[],lastVoice=null,moduleReady=null,lastApplied='';function paintEngine(){{const tb=document.querySelector('.tabs [data-page="formula"]');if(tb)tb.classList.toggle('fe-live',!!FE.on)}for(const [id,k] of [['feFollow','follow'],['feMode','mode'],['feVoices','voices'],['feBus','bus'],['feKeys','keys']])for(const b of $(id).children)b.classList.toggle('on',String(FE[k])===b.dataset.v);$('feState').textContent=FE.on?(voices.length+' voice'+(voices.length===1?'':'s')):'off';const msg=FE.err?FE.err:!FE.on?'Off — Mosaic plays as normal':(FE.mode==='solo'?'You hear Formula only':'You hear Formula and Mosaic')+' · notes from layer '+FE.follow+' · '+(FE.bus?'Mosaic FX':'dry');$('status').textContent=msg;$('feMsg').textContent=msg;$('start').classList.toggle('on',FE.on);}
var feOut=null;function route(){if(!an)return;if(!feOut){const g=ctx.createGain();g.gain.value=3;const l=ctx.createDynamicsCompressor();l.threshold.value=-3;l.knee.value=0;l.ratio.value=20;l.attack.value=.002;l.release.value=.12;g.connect(l);feOut={g,l}}try{an.disconnect()}catch(e){}try{feOut.l.disconnect()}catch(e){}an.connect(feOut.g);feOut.l.connect(FE.bus?bridge.output():bridge.master())}
function ready(){return !!(voices.length&&ctx&&ctx.state==='running'&&an)}
function mapKey(n){return FE.keys==='root'?+$('root').value+(n-bridge.keyBase()):n}
function follows(layer){return FE.follow==='A+B'||FE.follow===(layer||'A')}
function startNote(id,n){if(!FE.on)return;let v=voices.find(x=>x.note===null)||voices.slice().sort((a,b)=>a.t-b.t)[0];if(!v)return;v.note=n;v.id=id;v.reset++;v.t=performance.now();lastVoice=v;note=n;sync()}
function endNote(id){const v=voices.find(x=>x.id===id);if(!v)return;v.note=null;v.id=null;note=lastVoice&&lastVoice.note!==null?lastVoice.note:null;sync()}
function at(time,fn){const d=ctx&&time?Math.max(0,(time-ctx.currentTime)*1000):0;d>1?setTimeout(fn,d):fn()}
function labState(){return {on:FE.on,follow:FE.follow,mode:FE.mode,voices:FE.voices,bus:FE.bus,keys:FE.keys,rack,audition:$('audition').value,wave:$('wave').value,inversion:+$('inversion').value,mix:$('mix').value,psyPat:psyLocked,psySeed,volume:+$('volume').value,dry:$('dry').checked,root:+$('root').value}}
function persist(){if(!FE.on&&!lastApplied)return;const j=JSON.stringify(labState());if(j===lastApplied)return;lastApplied=j;bridge.write(JSON.parse(j))}
function applyLab(a){FE.on=!!a.on;FE.follow=['A','B','A+B'].includes(a.follow)?a.follow:'A';FE.mode=a.mode==='blend'?'blend':'solo';FE.voices=[1,2,4,6,8].includes(+a.voices)?+a.voices:1;FE.bus=!!a.bus;FE.keys=a.keys==='abs'?'abs':'root';route();if(Array.isArray(a.rack)&&a.rack.length&&a.rack.length<=8&&a.rack.every(m=>Number.isInteger(m.f)&&m.f>=0&&m.f<names.length)){rack=a.rack;serial=Math.max(0,...rack.map(m=>m.id))}for(const k of ['audition','wave','mix'])if(a[k]!=null)$(k).value=a[k];$('inversion').value=Number.isFinite(+a.inversion)?+a.inversion:0;if(Number.isFinite(+a.volume))$('volume').value=+a.volume;$('dry').checked=!!a.dry;if(Number.isFinite(+a.root))$('root').value=+a.root;psyLocked=Array.isArray(a.psyPat)?a.psyPat:null;$('psyLock').checked=!!psyLocked;psySeed=+a.psySeed||0;for(const v of voices){v.note=null;v.id=null}note=null;reset++;if(FE.on)enable();render();paintEngine()}

function makeVoice(){const n=new AudioWorkletNode(ctx,'formula-lab',{outputChannelCount:[2]}),v={node:n,note:null,id:null,reset:0,t:0};n.onprocessorerror=()=>{$('status').textContent='Formula voice stopped — switch the engine off and on';};n.port.onmessage=e=>{if(v===lastVoice||!lastVoice){liveBeat=e.data.beat||0;trajLive(e.data.probes)}};n.connect(master);return v}
function ensureVoices(){if(!ctx||!master||!moduleReady)return;while(voices.length<FE.voices)voices.push(makeVoice());while(voices.length>FE.voices){const v=voices.pop();try{v.node.port.postMessage({note:null});setTimeout(()=>{try{v.node.disconnect()}catch(e){}},400)}catch(e){}if(lastVoice===v)lastVoice=null}}
"""
js = js[:i] + r"""async function enable(){if(starting)return starting;starting=(async()=>{try{await bridge.ensureAudio();ctx=bridge.ctx();if(!ctx)throw Error('Mosaic audio is not running');if(!ctx.audioWorklet)throw Error('this browser has no AudioWorklet');if(!master){master=ctx.createGain();master.gain.value=0;an=ctx.createAnalyser();an.fftSize=2048;master.connect(an);route()}if(!moduleReady){moduleReady=(async()=>{const blob=URL.createObjectURL(new Blob([worklet],{type:'text/javascript'})),data='data:text/javascript;base64,'+btoa(unescape(encodeURIComponent(worklet)));let err=null;try{for(const url of [blob,data]){try{await ctx.audioWorklet.addModule(url);return true}catch(e){err=e}}}finally{URL.revokeObjectURL(blob)}moduleReady=null;throw err})()}await moduleReady;FE.err='';engineName='Formula engine';ensureVoices();if(!drawing){drawing=true;draw()}sync();paintEngine();return true}catch(e){FE.err='Formula audio could not start: '+e.message;paintEngine();return false}})();try{return await starting}finally{starting=null}}
""" + js[j:]
js = R(js, "function sync(){if(node)node.port.postMessage({rack:rack.map(m=>({...m,expression:isTemporal(m.f)?(m.expression??equations[m.f]):undefined,...trajRates(m)})),reset,audition:$('audition').value,bpm:Math.max(40,Math.min(220,+$('bpm').value||140)),note,wave:$('wave').value,inversion:+$('inversion').value,mix:$('mix').value,psyPat:psyLocked,psySeed,dry:$('dry').checked});if(master)master.gain.setTargetAtTime(+$('volume').value,ctx.currentTime,.03)}",
       "function sync(){const base={rack:rack.map(m=>({...m,expression:isTemporal(m.f)?(m.expression??equations[m.f]):undefined,...trajRates(m)})),audition:$('audition').value,bpm:Math.max(40,Math.min(220,bridge.getBpm())),wave:$('wave').value,inversion:+$('inversion').value,mix:$('mix').value,psyPat:psyLocked,psySeed,dry:$('dry').checked};for(const v of voices)v.node.port.postMessage(Object.assign({},base,{note:v.note,reset:reset*64+v.reset}));if(master)master.gain.setTargetAtTime(FE.on?+$('volume').value:0,ctx.currentTime,.03);persist()}")
# transport: ON = engine on/off, HOLD = hold the root on one voice, PANIC = release every voice; never suspend Mosaic's audio
i = js.index("$('start').onclick=enable;"); j = js.index("function draw(){", i)
js = js[:i] + r"""$('start').onclick=async()=>{FE.on=!FE.on;if(FE.on){await enable()}else{for(const v of voices){v.note=null;v.id=null}held=false;$('hold').classList.remove('active');sync()}paintEngine();persist()};
$('test').onclick=async()=>{if(!FE.on){FE.on=true;paintEngine()}if(!await enable())return;const o=ctx.createOscillator(),g=ctx.createGain(),t=ctx.currentTime;o.frequency.value=440;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.08,t+.03);g.gain.setValueAtTime(.08,t+.45);g.gain.linearRampToValueAtTime(0,t+.55);o.connect(g).connect(an);o.start(t);o.stop(t+.56)};
$('hold').onclick=async()=>{held=!held;$('hold').classList.toggle('active',held);if(held){if(!FE.on){FE.on=true;paintEngine()}await enable();startNote('hold',+$('root').value)}else endNote('hold')};
$('stop').onclick=()=>{held=false;$('hold').classList.remove('active');for(const v of voices){v.note=null;v.id=null}note=null;sync()};
for(let id of ['volume','wave','dry','root','inversion','mix'])$(id).oninput=()=>{if(held){const v=voices.find(x=>x.id==='hold');if(v){v.note=+$('root').value;v.reset++}}sync()};
$('bpm').oninput=()=>bridge.setTempo(+$('bpm').value);
root.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('#feFollow button,#feMode button,#feVoices button,#feBus button,#feKeys button');if(!b)return;const k={feFollow:'follow',feMode:'mode',feVoices:'voices',feBus:'bus',feKeys:'keys'}[b.parentNode.id];FE[k]=k==='voices'?+b.dataset.v:k==='bus'?b.dataset.v==='true':b.dataset.v;if(k==='voices')ensureVoices();if(k==='bus')route();for(const v of voices){v.note=null;v.id=null}sync();paintEngine()});
""" + js[j:]
js = R(js, 'function draw(){requestAnimationFrame(draw);', "function draw(){requestAnimationFrame(draw);fpMark();if(document.activeElement!==root.host&&$('bpm')!==root.activeElement)$('bpm').value=bridge.getBpm();if(!root.host.offsetParent)return;")
# presets set Mosaic's tempo, as loading a Mosaic preset does
js = R(js, "$('bpm').value=tempo;", "$('bpm').value=tempo;bridge.setTempo(tempo);")
js = R(js, "$('bpm').value=124;", "$('bpm').value=124;bridge.setTempo(124);")
js = R(js, "const st=$('start');if(st)st.classList.toggle('on',!!(typeof ctx!=='undefined'&&ctx&&ctx.state==='running'));", "")
# Alpha 001 patches: an extension of the preset list, numbered on from the last preset, with their own names
js = R(js, "const alphaPatches=[['startup','Alpha 001 · Start-up patch']].concat(originalNames.slice(0,17).map((n,i)=>['a'+i,'Alpha 001 · Audition '+String(i+1).padStart(3,'0')+' '+n]));",
       "const tcName=n=>n.replace(/\\b[A-Z][A-Z]+\\b/g,w=>w[0]+w.slice(1).toLowerCase());const alphaPatches=[['startup','Aether Liquid Fractal Rack']].concat(originalNames.slice(0,17).map((n,i)=>['a'+i,tcName(n)]));")
js = R(js, "`<option value=\"${i}\">${escapeNote(alphaPatches.find(p=>'p:'+p[0]===i)[1])}</option>`",
       "`<option value=\"${i}\">${names.length+alphaPatches.findIndex(p=>'p:'+p[0]===i)+1} · ${escapeNote(alphaPatches.find(p=>'p:'+p[0]===i)[1])}</option>`")
FPLIST = r"""
function fpList(){const s=$('presetChoice'),L=$('fpList');L.textContent='';const add=(o)=>{const b=document.createElement('button');b.type='button';b.className='fp-it';b.dataset.v=o.value;b.textContent=o.textContent;b.title=o.textContent;L.appendChild(b)};for(const c of s.children){if(c.tagName==='OPTGROUP'){const h=document.createElement('div');h.className='fp-h';h.textContent=c.label+'  '+c.children.length;L.appendChild(h);for(const o of c.children)add(o)}else add(c)}fpMark(true)}
var fpV=null;function fpMark(force){const s=$('presetChoice');if(!force&&s.value===fpV)return;fpV=s.value;const L=$('fpList');let on=null;for(const b of L.querySelectorAll('.fp-it')){const m=b.dataset.v===fpV;b.classList.toggle('on',m);if(m)on=b}if(on){const t=on.offsetTop-L.offsetTop,h=on.offsetHeight;if(t<L.scrollTop+20||t+h>L.scrollTop+L.clientHeight)L.scrollTop=t-L.clientHeight/3}}
$('fpList').addEventListener('click',e=>{const b=e.target.closest('.fp-it');if(!b)return;const s=$('presetChoice');s.value=b.dataset.v;s.dispatchEvent(new Event('change'));fpMark(true)});
new MutationObserver(()=>fpList()).observe($('presetChoice'),{childList:true,subtree:true});fpList();
"""
js = js + FPLIST
js = R(js, "const title=`${m.id} · ${escapeNote(names[m.f])}${m.variant==='alpha'&&m.f<17?` <small>· Alpha: ${originalNames[m.f]}</small>`:''}`;", "const title=`${escapeNote(names[m.f])}${m.variant==='alpha'&&m.f<17?` <small>· ${tcName(originalNames[m.f])}</small>`:''}`;")
js = R(js, "${segs(m,'variant',[['027','027'],['alpha','ALPHA']])}`:''}</div>\n<div class=row><label class=fld><span class=lbl>Destination</span><select data-id=${m.id} data-key=dest>", "${segs(m,'variant',[['027','027'],['alpha','ALPHA']])}`:''}<span class=tag>Dest</span><select class=fp-sm data-id=${m.id} data-key=dest>")
js = R(js, "</select></label><label class=fld><span class=lbl>Target instance</span><select data-id=${m.id} data-key=target><option value=0>All generators</option>${rack.filter(x=>x.id!==m.id).map(x=>`<option value=${x.id} ${m.target===x.id?'selected':''}>${x.id}</option>`).join('')}</select></label></div>", "</select><span class=tag>Target</span><select class=fp-sm data-id=${m.id} data-key=target title=\"Target instance\"><option value=0>All generators</option>${rack.filter(x=>x.id!==m.id).map(x=>`<option value=${x.id} ${m.target===x.id?'selected':''}>${escapeNote(names[x.f])}</option>`).join('')}</select></div>")
js = js.replace("'Alpha 001 patches'", "'Rack patches'")
js = R(js, "function drawTemporal(){let cv=$('spectrogram'),g=cv.getContext('2d'),now=performance.now();if(an&&now-lastSpectral>45){lastSpectral=now;let a=new Uint8Array(an.frequencyBinCount);an.getByteFrequencyData(a);g.drawImage(cv,-1,0);for(let y=0;y<cv.height;y++){let v=a[Math.floor((1-y/cv.height)*(a.length-1))];g.fillStyle=`rgb(${v},${Math.round(v*.7)},${Math.round(v*.35)})`;g.fillRect(cv.width-1,y,1,1)}}drawTrajectory();}",
  "var sgFull=false,sgQuiet=0,sgFill=0;function drawTemporal(){let cv=$('spectrogram'),g=cv.getContext('2d'),now=performance.now();const W=Math.round(cv.clientWidth);if(W>20&&cv.width!==W){cv.width=W;g.fillStyle='#090a0c';g.fillRect(0,0,W,cv.height);sgFull=false}if(an&&now-lastSpectral>45){lastSpectral=now;let a=new Uint8Array(an.frequencyBinCount);an.getByteFrequencyData(a);let pk=0;for(let i=0;i<a.length;i++)if(a[i]>pk)pk=a[i];if(pk<8){if(++sgQuiet>22)sgFull=false}else sgQuiet=0;g.drawImage(cv,-1,0);for(let y=0;y<cv.height;y++){let v=a[Math.floor((1-y/cv.height)*(a.length-1))];g.fillStyle=`rgb(${v},${Math.round(v*.7)},${Math.round(v*.35)})`;g.fillRect(cv.width-1,y,1,1)}if(!sgFull&&pk>=8){sgFull=true;sgFill=12}if(sgFill>0){sgFill--;g.drawImage(cv,cv.width-1,0,1,cv.height,0,0,cv.width-1,cv.height)}}drawTrajectory();}")
js = R(js, "for(let id of ['scope','spectrum']){let cv=$(id),g=cv.getContext('2d'),a=new Uint8Array(id==='scope'?an.fftSize:an.frequencyBinCount);id==='scope'?an.getByteTimeDomainData(a):an.getByteFrequencyData(a);g.fillStyle='#090a0c';g.fillRect(0,0,cv.width,cv.height);g.strokeStyle='#6ee0d2';g.beginPath();for(let i=0;i<a.length;i++){let x=i/(a.length-1)*cv.width,y=cv.height*(1-a[i]/255);i?g.lineTo(x,y):g.moveTo(x,y)}g.stroke()}", "{const cv=$('scope'),g=cv.getContext('2d'),a=new Float32Array(an.fftSize);an.getFloatTimeDomainData(a);g.fillStyle='#090a0c';g.fillRect(0,0,cv.width,cv.height);const hz=note!=null?440*Math.pow(2,(note-69)/12):110,n=Math.max(64,Math.min(a.length>>1,Math.round(ctx.sampleRate/hz*3)));let st=0;for(let i=1;i<a.length-n;i++)if(a[i-1]<0&&a[i]>=0){st=i;break}let pk=0;for(let i=st;i<st+n;i++)pk=Math.max(pk,Math.abs(a[i]));const k=.42*cv.height/Math.max(pk,.05);g.strokeStyle='#6ee0d2';g.lineWidth=1.6;g.beginPath();for(let i=0;i<n;i++){const x=i/(n-1)*cv.width,y=cv.height/2-a[st+i]*k;i?g.lineTo(x,y):g.moveTo(x,y)}g.stroke()}{const cv=$('spectrum'),g=cv.getContext('2d'),a=new Uint8Array(an.frequencyBinCount);an.getByteFrequencyData(a);g.fillStyle='#090a0c';g.fillRect(0,0,cv.width,cv.height);g.strokeStyle='#6ee0d2';g.beginPath();for(let i=0;i<a.length;i++){let x=i/(a.length-1)*cv.width,y=cv.height*(1-a[i]/255);i?g.lineTo(x,y):g.moveTo(x,y)}g.stroke()}")
API = r"""
return {noteOn(e,id,n,vel,opts){if(!FE.on||!follows(opts&&opts.layer))return;const go=()=>startNote(id,mapKey(n));if(!ctx){enable().then(go);return}at(opts&&opts.time,go)},
 noteOff(e,id,time){if(!voices.some(v=>v.id===id))return;at(time,()=>endNote(id))},
 panic(){for(const v of voices){v.note=null;v.id=null}note=null;if(voices.length)sync()},
 replaces(e,opts){if(FE.on&&!ready())enable();return FE.on&&FE.mode==='solo'&&ready()},
 applyPreset(st){const j=st&&st.formulaLab?JSON.stringify(st.formulaLab):'';if(!j||j===lastApplied)return;lastApplied=j;applyLab(JSON.parse(j))},
 tempo(){if(voices.length)sync()}};
"""
LABFN = 'function initFormulaLab(root, bridge) {\n' + TOP + '\n' + js + API + '}\n'
assert '</script' not in LABFN.lower()

HEAD = ('<!--F{--><script id="formula-engine">/* FORMULA | THEOREM engine: the Lab 032 engine and interface, run inside Mosaic. */\n'
        'const FORMULA_LAB_CSS = ' + json.dumps(css) + ';\nconst FORMULA_LAB_HTML = ' + json.dumps(body) + ';\n' + LABFN + '</script><!--}F-->')
s = R(s, '</head>', HEAD + '</head>')
# notes, panic and preset changes reach the engine the way they reach WAVE (installed after WAVE's own hooks)
HOOKS = r"""<!--F{--><script id="formula-hooks">(function(){const P=Engine.prototype,o={noteOn:P.noteOn,noteOff:P.noteOff,panic:P.panic,setState:P.setState};const F=()=>window.MosaicFormula;
 P.noteOn=function(id,note,vel,opts){let rep=false;try{rep=!!(F()&&F().replaces(this,opts||{}))}catch(e){}const r=rep?undefined:o.noteOn.apply(this,arguments);try{F()&&F().noteOn(this,id,note,vel===undefined?100:vel,opts||{})}catch(e){console.error('Formula engine:',e)}return r};
 P.noteOff=function(id,time){const r=o.noteOff.apply(this,arguments);try{F()&&F().noteOff(this,id,time)}catch(e){console.error('Formula engine:',e)}return r};
 P.panic=function(){const r=o.panic.apply(this,arguments);try{F()&&F().panic()}catch(e){}return r};
 P.setState=function(s){try{F()&&F().applyPreset(s)}catch(e){console.error('Formula engine:',e)}const r=o.setState.apply(this,arguments);try{F()&&F().tempo()}catch(e){}return r};
})();</script><!--}F-->"""
s = R(s, '<script id="user-safety">', HOOKS + '<script id="user-safety">')
# the FORMULA page: ENGINE (the full lab) and LAYER SOURCE (trial 34's per-layer source)
s = R(s, "    pageNode.append(grid);\n", r"""    const host = el('div', 'fl-host'); const sr = host.attachShadow({ mode: 'open' });
    sr.innerHTML = '<style>' + FORMULA_LAB_CSS + '</style>' + FORMULA_LAB_HTML;
    try { window.MosaicFormula = initFormulaLab(sr, formulaBridge()); } catch (err) { console.error('Formula engine failed to build; Mosaic continues without it.', err); }
    grid.hidden = true;
    pageNode.append(host, grid);
""")
s = R(s, "  function buildFormulaPage() {", r"""  function formulaBridge() {
    return { ensureAudio: () => engine.ensure(state), ctx: () => engine.ctx, output: () => engine.gate, master: () => engine.master, keyBase: () => 12 * (octave + 1),
      getBpm: () => (state.seq && state.seq.bpm) || 120,
      setTempo: (v) => { if (!state.seq || !Number.isFinite(v)) return; const b = clamp(Math.round(v), 60, 180); if (state.seq.bpm === b) return; state.seq.bpm = b; schedule(); paintAll(); bankArpPaint(); },   // the same steps as Mosaic's own BPM buttons
      write: (o) => { state.formulaLab = o; schedule(); } };
  }
  function buildFormulaPage() {""")
s = R(s, ".page-formula .fx-formula-note{", ".tabs [data-page=\"formula\"]{position:relative}.tabs [data-page=\"formula\"].fe-live::after{content:\"●\";position:absolute;right:4px;top:50%;transform:translateY(-50%);color:var(--amber);font-size:8px;pointer-events:none}.page-formula.on{display:block;overflow:hidden}.page-formula .fl-host{display:block;height:100%}.page-formula .fl-host[hidden],.page-formula .fx-formula-grid[hidden]{display:none}\n.page-formula .fx-formula-note{")
# FORMULA beside WAVE in the tabs (REC stays last); the logo badge shows the current page
s = R(s, "['rec', 'REC']/*F{*/, ['formula', 'FORMULA']/*}F*/].forEach", "['rec', 'REC']].forEach")
s = R(s, "['wt', 'TABLE'], ['bank', 'BANK']", "['wt', 'TABLE'], /*F{*/['formula', 'FORMULA'], /*}F*/['bank', 'BANK']")
ICONS = {
 'mod': '<circle cx="10" cy="10" r="1.7"/><circle cx="18" cy="10" r="1.7"/><circle cx="26" cy="10" r="1.7"/><circle cx="10" cy="18" r="1.7"/><circle cx="26" cy="18" r="1.7"/><circle cx="10" cy="26" r="1.7"/><circle cx="18" cy="26" r="1.7"/><circle cx="26" cy="26" r="1.7"/><path d="M11.4 11.4 L24.6 24.6 M18 11.7 V24.3"/>',
 'lfo': '<path d="M6 18 C8.5 8 12 8 14 18 S19.5 28 22 18 S27.5 8 30 18"/>',
 'fx': '<circle cx="18" cy="19" r="8"/><path d="M18 19 L23 14"/><path d="M8.5 27.5 L7 29 M27.5 27.5 L29 29 M18 8 V6"/>',
 'seq': '<path d="M8 28 V16 M13 28 V20 M18 28 V10 M23 28 V22 M28 28 V14"/>',
 'wt': '<path d="M6 25 C8 20 10 20 12 25 S16 30 18 25"/><path d="M11 19 C13 14 15 14 17 19 S21 24 23 19"/><path d="M16 13 C18 8 20 8 22 13 S26 18 28 13"/>',
 'formula': '<text x="18" y="25.5" text-anchor="middle" font-family="Georgia, \'Times New Roman\', serif" font-style="italic" font-size="21" fill="#e2a84a" stroke="none">f</text>',
 'bank': '<rect x="9" y="8" width="18" height="20" rx="2"/><path d="M13 14 H23 M13 18.5 H23 M13 23 H19"/>',
 'perf': '<rect x="8" y="8" width="20" height="20" rx="2"/><path d="M18 8 V28 M8 18 H28" stroke-dasharray="1.5 2"/><circle cx="23" cy="13" r="2.2"/>',
 'rec': '<circle cx="18" cy="18" r="9"/><circle cx="18" cy="18" r="3.6"/>',
}
PAGEICON = ('/*F{*/function pageIcon(id) { const svg = document.querySelector(\'.brand svg\'); if (!svg) return; const wave = svg.querySelector(\':scope > path\'); let g = svg.querySelector(\'.pg-ico\');'
  ' if (!g) { g = document.createElementNS(\'http://www.w3.org/2000/svg\', \'g\'); g.setAttribute(\'class\', \'pg-ico\'); g.setAttribute(\'fill\', \'none\'); g.setAttribute(\'stroke\', \'#e2a84a\'); g.setAttribute(\'stroke-width\', \'1.4\'); g.setAttribute(\'stroke-linecap\', \'round\'); g.setAttribute(\'stroke-linejoin\', \'round\'); svg.appendChild(g); }'
  ' const icons = ' + json.dumps(ICONS) + '; const icon = icons[id]; if (wave) wave.style.display = icon ? \'none\' : \'\'; g.innerHTML = icon || \'\'; }\n  /*}F*/')
s = R(s, "  function showPage(id) {\n    page = id;\n", "  " + PAGEICON + "function showPage(id) {\n    page = id;/*F{*/ pageIcon(id);/*}F*/\n")
open(out, 'w', encoding='utf8').write(s)

print('built', out, len(s))
