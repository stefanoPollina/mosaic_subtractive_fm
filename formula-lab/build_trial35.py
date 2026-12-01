"""Trial 35: the complete Formula | Theorem engine inside Mosaic, wired like WAVE (TABLE).
Builds trial 34 (layer source + matrix) from the live page, then adds the full lab engine and its Lab 032 interface.
Every addition is inside Formula markers.
usage: python3 build_trial35.py <live index.html> <lab032.html> <lab worklet js> <lab meta json> <out html>
"""
import json, re, subprocess, sys
live, labhtml, labw, labmeta, out = sys.argv[1:6]
subprocess.run(['python3', '/tmp/mh/build_formula_trial.py', live, labw, labmeta, '/tmp/mh/_t34.html'], check=True, capture_output=True)
s = open('/tmp/mh/_t34.html', encoding='utf8').read()
lab = open(labhtml, encoding='utf8').read()

def R(text, a, b, n=1):
    c = text.count(a); assert c == n, (a[:80], c); return text.replace(a, b)

# ---------------- lab interface: markup and styles (rendered inside a shadow root) ----------------
css = re.findall(r'<style>(.*?)</style>', lab, re.S)[0]
css = R(css, ':root{', ':host{')
css = R(css, 'html,body{background:#0b0c0e}body{margin:0;color:var(--text);font:12px var(--font)}', ':host{display:block;color:var(--text);font:12px var(--font)}')
css += '.logo b{white-space:nowrap;font-size:12px}.logo i{white-space:nowrap}.pbar{margin-left:14px}.pbar select{width:300px}.plugin{max-width:none;margin:0;border-radius:10px}.top{height:50px}.engine-card .segs{flex-wrap:wrap}.engine-card .segs button{flex:1}'
body = lab[lab.index('<main class=plugin>'):lab.index('</main>') + len('</main>')]
body = R(body, '<i>LAB 032 · CONTINUUM MOSAIC</i>', '<i>ENGINE</i>')
keys = re.search(r'  <div class=card>\n   <div class=ch><h3>Keys</h3>.*?</p>\n  </div>\n', body, re.S).group(0)
root_sel = re.search(r'<select id=root>.*?</select>', keys, re.S).group(0)
ENGINE_CARD = f'''  <div class="card engine-card">
   <div class=ch><h3>Engine</h3><span class=r><small id=feState style="font:9px var(--mono)"></small></span></div>
   <span class=lbl>Takes notes from layer</span><div class=segs id=feFollow><button data-v=A>A</button><button data-v=B>B</button><button data-v=A+B>A + B</button></div>
   <span class=lbl>Voices</span><div class=segs id=feVoices><button data-v=1>1</button><button data-v=2>2</button><button data-v=4>4</button><button data-v=6>6</button><button data-v=8>8</button></div>
   <div class=ch><span class=lbl>Hold root</span><span class=r>{root_sel}</span></div>
   <p class=note>Plays from Mosaic's keyboard, MIDI, SEQ and arpeggiator at Mosaic's tempo, through Mosaic's FX bus and master. Saved with the Mosaic preset. Each voice is a complete Formula engine, so every preset keeps its own behaviour.</p>
  </div>
'''
body = R(body, keys, ENGINE_CARD)
body = R(body, '<button id=start title="Enable audio">ON</button>', '')
FEBAR = """<div class=fe-bar>
 <button id=start class=fe-power title="Formula engine on / off. Off: Mosaic plays as normal.">FORMULA <b>OFF</b></button>
 <div class=fe-grp><span>SOUND</span><div class=segs id=feMode><button data-v=solo title="Only Formula is heard: Mosaic's layer A, layer B and WAVE are silent">FORMULA ONLY</button><button data-v=blend title="Formula plays together with Mosaic's own layers">FORMULA + MOSAIC</button></div></div>
 <div class=fe-grp><span>EFFECTS</span><div class=segs id=feBus><button data-v=false title="Dry, exactly as in the lab, straight to Mosaic's master volume">DRY</button><button data-v=true title="Through Mosaic's FX page: drive, delay, reverb, chorus, compressor, limiter">MOSAIC FX</button></div></div>
 <div class=fe-grp><span>KEYS</span><div class=segs id=feKeys><button data-v=root title="Each preset's home note sits on C, as on the lab's keyboard">PRESET ROOT</button><button data-v=abs title="Every key plays its own pitch">AS PLAYED</button></div></div>
 <span class=fe-msg id=feMsg></span>
</div>
"""
body = R(body, '<div class=strip>', FEBAR + '<div class=strip>')
css += ('.fe-bar{display:flex;align-items:center;gap:18px;padding:10px 16px;border-bottom:1px solid var(--line);background:rgba(232,169,72,.05);flex-wrap:wrap}'
 '.fe-power{height:34px;padding:0 16px;font:600 11px var(--font);letter-spacing:.14em;border-radius:17px}.fe-power b{margin-left:6px}.fe-power.on{background:var(--accent);color:#16120a;border-color:var(--accent)}'
 '.fe-grp{display:flex;align-items:center;gap:8px}.fe-grp>span{font:600 9px var(--font);letter-spacing:.16em;color:var(--dim,#8b8f96)}.fe-grp .segs button{height:30px;padding:0 12px;font-size:10px}'
 '.fe-msg{margin-left:auto;font:10px var(--mono);color:var(--dim,#8b8f96)}')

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
TOP = r"""var FE={on:false,follow:'A',mode:'solo',voices:1,bus:false,keys:'root'},voices=[],lastVoice=null,moduleReady=null,lastApplied='';function paintEngine(){for(const [id,k] of [['feFollow','follow'],['feMode','mode'],['feVoices','voices'],['feBus','bus'],['feKeys','keys']])for(const b of $(id).children)b.classList.toggle('on',String(FE[k])===b.dataset.v);$('feState').textContent=FE.on?(voices.length+' voice'+(voices.length===1?'':'s')):'off';const msg=FE.err?FE.err:!FE.on?'Off — Mosaic plays as normal':(FE.mode==='solo'?'You hear Formula only':'You hear Formula and Mosaic')+' · notes from layer '+FE.follow+' · '+(FE.bus?'Mosaic FX':'dry');$('status').textContent=msg;$('feMsg').textContent=msg;$('start').classList.toggle('on',FE.on);$('start').lastChild.textContent=FE.on?'ON':'OFF'}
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
js = R(js, 'function draw(){requestAnimationFrame(draw);', "function draw(){requestAnimationFrame(draw);if(document.activeElement!==root.host&&$('bpm')!==root.activeElement)$('bpm').value=bridge.getBpm();if(!root.host.offsetParent)return;")
# presets set Mosaic's tempo, as loading a Mosaic preset does
js = R(js, "$('bpm').value=tempo;", "$('bpm').value=tempo;bridge.setTempo(tempo);")
js = R(js, "$('bpm').value=124;", "$('bpm').value=124;bridge.setTempo(124);")
js = R(js, "const st=$('start');if(st)st.classList.toggle('on',!!(typeof ctx!=='undefined'&&ctx&&ctx.state==='running'));", "")
# Alpha 001 patches: an extension of the preset list, numbered on from the last preset, with their own names
js = R(js, "const alphaPatches=[['startup','Alpha 001 · Start-up patch']].concat(originalNames.slice(0,17).map((n,i)=>['a'+i,'Alpha 001 · Audition '+String(i+1).padStart(3,'0')+' '+n]));",
       "const alphaPatches=[['startup','Alpha: Aether Liquid Fractal Rack']].concat(originalNames.slice(0,17).map((n,i)=>['a'+i,'Alpha: '+n]));")
js = R(js, "`<option value=\"${i}\">${escapeNote(alphaPatches.find(p=>'p:'+p[0]===i)[1])}</option>`",
       "`<option value=\"${i}\">${names.length+alphaPatches.findIndex(p=>'p:'+p[0]===i)+1} · ${escapeNote(alphaPatches.find(p=>'p:'+p[0]===i)[1])}</option>`")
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
s = R(s, "    pageNode.append(grid);\n", r"""    const views = el('div', 'fx-formula-views');
    const bE = el('button', 'switch on', 'ENGINE'), bL = el('button', 'switch', 'LAYER SOURCE'); bE.type = bL.type = 'button';
    bE.title = 'The complete Formula | Theorem engine: every preset, the rack, temporal and psy engines, visualisers';
    bL.title = 'A Formula oscillator inside each layer, before the layer filter and envelopes, with matrix routing';
    const host = el('div', 'fl-host'); const sr = host.attachShadow({ mode: 'open' });
    sr.innerHTML = '<style>' + FORMULA_LAB_CSS + '</style>' + FORMULA_LAB_HTML;
    try { window.MosaicFormula = initFormulaLab(sr, formulaBridge()); } catch (err) { console.error('Formula engine failed to build; Mosaic continues without it.', err); }
    grid.hidden = true;
    const show = (eng) => { host.hidden = !eng; grid.hidden = eng; bE.classList.toggle('on', eng); bL.classList.toggle('on', !eng); };
    bE.addEventListener('click', () => show(true)); bL.addEventListener('click', () => show(false));
    views.append(bE, bL);
    pageNode.append(views, host, grid);
""")
s = R(s, "  function buildFormulaPage() {", r"""  function formulaBridge() {
    return { ensureAudio: () => engine.ensure(state), ctx: () => engine.ctx, output: () => engine.gate, master: () => engine.master, keyBase: () => 12 * (octave + 1),
      getBpm: () => (state.seq && state.seq.bpm) || 120,
      setTempo: (v) => { if (!state.seq || !Number.isFinite(v)) return; const b = clamp(Math.round(v), 60, 180); if (state.seq.bpm === b) return; state.seq.bpm = b; schedule(); paintAll(); bankArpPaint(); },   // the same steps as Mosaic's own BPM buttons
      write: (o) => { state.formulaLab = o; schedule(); } };
  }
  function buildFormulaPage() {""")
s = R(s, ".page-formula .fx-formula-note{", ".page-formula .fx-formula-views{display:flex;gap:6px;margin:0 0 8px}.page-formula .fl-host{display:block}.page-formula .fl-host[hidden],.page-formula .fx-formula-grid[hidden]{display:none}\n.page-formula .fx-formula-note{")
open(out, 'w', encoding='utf8').write(s)
print('built', out, len(s))
