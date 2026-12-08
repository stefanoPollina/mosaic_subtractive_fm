"""Trial 55 = trial 54 + MOD matrix extras (the wavetable in the matrix).

MOD matrix, new entries:
  destination WT SCAN   any source (LFO 1-8, envelopes, Formula, macros' sources ...) moves the WAVE page's scan position
  source      WT SCAN   the wavetable's scan position as it plays (its knob, MOTION and the routes above), -1..1
  source      WT MOTION the WAVE page's MOTION lanes at the playhead, -1..1 (0 when MOTION is off)
  destination AMP / FILTER ATTACK, DECAY, SUSTAIN, RELEASE   per voice, live: times x1/8..x8, sustain +-1
  destination MACRO 1-4 the PERF page's performance macros (bank presets), moved ~15 times a second around their knob
SEQ: Formula's COEF, DEPTH, LEVEL and CYCLE (layers A and B) as automation lanes (the wavetable already has its own).

The wavetable is a second engine beside Mosaic's voices (Web Audio periodic waves on the main thread), so the two meet
through a control-rate bridge (~60 Hz): the voice worklet sums each voice's routes to WT SCAN and posts the newest
voice's sum; the wavetable crossfades between its 17 cached scan frames. The other way, the wavetable posts its scan
and motion values to the worklet, which smooths them per block before they reach any route.

Every addition is a marked block, /*F{*//*MX*/ ... /*}F*/; removing them gives trial 54 byte for byte (checked below).
"""
import pathlib, re, sys

D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-54.html').read_text(encoding='utf-8')
orig = src
JS = lambda body: '/*F{*//*MX*/' + body + '/*}F*/'
NL = '\\n'   # the voice worklet is a JS string: its newlines are written as backslash-n

def after(anchor, add):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:80]!r}')
    src = src.replace(anchor, anchor + add, 1)

def worklet(code):
    if '"' in code or '\n' in code or '\\' in code: sys.exit('worklet code must be one line, single quotes, no backslashes')
    return JS(code)

# ---------- 1. the voice worklet ----------
# sources: WT SCAN and WT MOTION, smoothed values from the main thread
after('function sourceValue(name, voice, l1, l2, wheel, lv) {' + NL,
      worklet("if (name.charCodeAt(0) === 119 && name.charCodeAt(1) === 116) { if (name === 'wtscan') return globalThis.__mxSS || 0; if (name === 'wtmotion') return globalThis.__mxMS || 0; }"))
# envelope times: a per-voice copy of the envelope's settings with the matrix offsets applied
after('function sourceValue(name, voice, l1, l2, wheel, lv) {' + NL + JS("if (name.charCodeAt(0) === 119 && name.charCodeAt(1) === 116) { if (name === 'wtscan') return globalThis.__mxSS || 0; if (name === 'wtmotion') return globalThis.__mxMS || 0; }"), '')
# destination WT SCAN: each voice keeps the sum of its routes to it
i = None
for m in re.finditer(re.escape('for (let s = 0; s < modCount; s++) {'), src):
    if 'sourceValue(slot.src' in src[m.start():m.start() + 900]: i = m.start()
if i is None: sys.exit('the matrix loop was not found')
loop_anchor = src[i - 60:i]
after(loop_anchor, worklet('voice.mxScan = 0; if (voice.mxE) voice.mxE.fill(0); if (voice.mxM) voice.mxM.fill(0); '))
after("else if (dest === 'flevel') fxL += a;/*}F*/", worklet(" else if (dest === 'wtscan') voice.mxScan += a; else if (MX_ENV[dest] !== undefined) { (voice.mxE || (voice.mxE = new Float64Array(8)))[MX_ENV[dest]] += a; voice.mxEnvOn = 1; } else if (MX_MAC[dest] !== undefined) (voice.mxM || (voice.mxM = new Float64Array(4)))[MX_MAC[dest]] += a;"))
src = src.replace('function sourceValue(name, voice, l1, l2, wheel, lv) {' + NL, worklet("const MX_ENV = { enva: 0, envd: 1, envs: 2, envr: 3, fena: 4, fend: 5, fens: 6, fenr: 7 }, MX_MAC = { mac1: 0, mac2: 1, mac3: 2, mac4: 3 }; function mxEnvP(v, f, p) { const o = v.mxE, b = f ? 4 : 0; if (!o || !(o[b] || o[b + 1] || o[b + 2] || o[b + 3])) return p; let q = f ? v.mxPF : v.mxPA; if (!q) { q = {}; if (f) v.mxPF = q; else v.mxPA = q; } for (const k in p) q[k] = p[k]; q.a = (p.a || 0) * Math.pow(8, Math.max(-1, Math.min(1, o[b]))); q.d = (p.d || 0) * Math.pow(8, Math.max(-1, Math.min(1, o[b + 1]))); q.s = Math.max(0, Math.min(1, (p.s || 0) + o[b + 2])); q.r = (p.r || 0) * Math.pow(8, Math.max(-1, Math.min(1, o[b + 3]))); return q; } ") + 'function sourceValue(name, voice, l1, l2, wheel, lv) {' + NL, 1)
after('stepEnvV(voice, filt, p, gate) {   // filt: 0 = amp envelope, 1 = filter envelope' + NL, worklet(' if (voice.mxEnvOn) p = mxEnvP(voice, filt, p);'))
# messages: the sources' targets in; which routes need posting
after('onMessage(msg) {' + NL + '    if (!msg) return;',
      worklet(" if (msg.type === 'mxsrc') { globalThis.__mxST = +msg.scan || 0; globalThis.__mxMT = +msg.motion || 0; return; }"))
after('this.cacheRatios(msg.state);',
      worklet(" globalThis.__mxOn = !!(msg.state && Array.isArray(msg.state.mod) && msg.state.mod.some(function (m) { return m && m.amount && (m.dest === 'wtscan' || m.dest === 'mac1' || m.dest === 'mac2' || m.dest === 'mac3' || m.dest === 'mac4'); }));"))
# per block: smooth the sources; every 6th block post the newest voice's WT SCAN sum
after('    this.blocks++;',
      worklet(" { const g = globalThis; g.__mxSS = (g.__mxSS || 0) + ((g.__mxST || 0) - (g.__mxSS || 0)) * 0.3; g.__mxMS = (g.__mxMS || 0) + ((g.__mxMT || 0) - (g.__mxMS || 0)) * 0.3; if (g.__mxOn && this.blocks % 6 === 0) { let nv = null; for (let k = 0; k < MAX_VOICES; k++) { const v = this.voices[k]; if (v.active && (!nv || v.age < nv.age)) nv = v; } this.port.postMessage({ type: 'mx', scan: nv ? (nv.mxScan || 0) : 0, mac: nv && nv.mxM ? Array.from(nv.mxM) : [0, 0, 0, 0], live: !!nv }); } }"))

# TABLE ONLY with a route to WT SCAN: Mosaic's voices run silently, so their LFOs and envelopes exist to drive it
after("if (Rch !== Lch) Rch[i] = dcR === dcR ? dcR : 0;", worklet(" if (globalThis.__mxMute) { Lch[i] = 0; Rch[i] = 0; }"))
after(" if (msg.type === 'mxsrc') { globalThis.__mxST = +msg.scan || 0; globalThis.__mxMT = +msg.motion || 0; return; }/*}F*/",
      worklet(" if (msg.type === 'mxmute') { globalThis.__mxMute = !!msg.on; return; }"))
after("const r=kit", JS("&&!(window.__mxGhost&&window.__mxGhost())"))

# ---------- 2. the engine: pass the worklet's WT SCAN sums to the wavetable ----------
after('const msg = event.data;', JS(" if (msg && msg.type === 'mx') { if (window.__mxWT) window.__mxWT(msg); if (window.__mxMac) window.__mxMac(msg); return; }"))
after('proc.port.postMessage = (msg) => {', JS(" if (msg && msg.type === 'mx') { if (window.__mxWT) window.__mxWT(msg); if (window.__mxMac) window.__mxMac(msg); return; }"))

# ---------- 3. the matrix menus ----------
after("['fwave', 'Formula Wave']);/*}F*/", JS(" DESTS.push(['wtscan', 'WT Scan'], ['enva', 'Amp Attack'], ['envd', 'Amp Decay'], ['envs', 'Amp Sustain'], ['envr', 'Amp Release'], ['fena', 'Filter Attack'], ['fend', 'Filter Decay'], ['fens', 'Filter Sustain'], ['fenr', 'Filter Release'], ['mac1', 'Macro 1'], ['mac2', 'Macro 2'], ['mac3', 'Macro 3'], ['mac4', 'Macro 4']); SOURCES.push(['wtscan', 'WT Scan'], ['wtmotion', 'WT Motion']);"))

# ---------- 4. the wavetable ----------
# MOTION's own scan steps include the matrix offset
after('Math.round(Math.max(0,Math.min(1,S.scan+o.scan', JS('+mxOff'))
# a knob change rebuilds the waves at the knob's scan: the matrix frame is applied again on the next tick
after('v.pairSide=next;', JS('v.frame=undefined;'))
wt = r"""
/* MOD matrix bridge: WT SCAN as a destination (the worklet's route sums) and WT SCAN / WT MOTION as sources */
let mxOff=0,mxWarm=false,mxSrcT=0;
function mxWarmCache(){if(mxWarm)return;const e=E();if(!e||!e.ctx)return;mxWarm=true;let i=0;const step=()=>{try{frameWave(e.ctx,i)}catch(x){return}if(++i<=GRID)setTimeout(step,8)};step()}
function mxApply(){const e=E();if(!e||!e.ctx)return;const ctx=e.ctx,now=ctx.currentTime,scanOn=S.motion&&S.motion.on&&usesScan(),idx=Math.round(Math.max(0,Math.min(1,S.scan+mxOff))*GRID);
 for(const v of voices.values()){if(v.rel||(v.mot&&scanOn))continue;if(v.frame===undefined&&!mxOff)continue;if(idx===v.frame||now<v.xEnd)continue;
  const fw=frameWave(ctx,idx),fade=.012,side=1-v.pairSide,t=now+.002;
  for(const pair of v.pairs){pair.oscs[side].setPeriodicWave(pair.role==='R'&&fw.R?fw.R:fw.L);for(let z=0;z<2;z++){const p=pair.gains[z].gain;p.cancelScheduledValues(t);p.setValueAtTime(z===side?0:1,t);p.linearRampToValueAtTime(z===side?1:0,t+fade)}}
  v.pairSide=side;v.frame=idx;v.xEnd=t+fade+.002}}
root.__mxWT=msg=>{mxOff=msg.live?Math.max(-1,Math.min(1,+msg.scan||0)):0;mxWarmCache();try{mxApply()}catch(x){}};
function mxSources(){const st=bridge&&bridge.get&&bridge.get(),mod=st&&Array.isArray(st.mod)?st.mod:[],need=mod.some(m=>m&&m.amount&&(m.src==='wtscan'||m.src==='wtmotion'));
 if(!need)return;const e=E();let scan=S.scan+mxOff,motion=0;
 if(S.motion&&S.motion.on&&e&&e.ctx){const g=grid(e.ctx),n=firstStep(g,e.ctx.currentTime)-1,o=stepMods(n);if(usesScan())scan+=o.scan;
  const M=S.motion,w=laneWeights(M),k=((n%16)+16)%16;let sum=0,wt=0;M.lanes.forEach((L,i)=>{if(w[i]<=0)return;const s=L.steps[k],v=s===R?hash01(n,i):Math.min(1,L.unit==='st'?s/12:s/10);sum+=v*w[i];wt+=w[i]});if(wt)motion=2*sum/wt-1}
 scan=2*Math.max(0,Math.min(1,scan))-1;globalThis.__mxST=scan;globalThis.__mxMT=motion;
 if(e&&e.node&&e.node.port)try{e.node.port.postMessage({type:'mxsrc',scan,motion})}catch(x){}}
const mxRoutesToScan=()=>{const st=bridge&&bridge.get&&bridge.get();return !!(st&&Array.isArray(st.mod)&&st.mod.some(m=>m&&m.amount&&m.dest==='wtscan'))};
root.__mxGhost=()=>S.on&&S.mode==='replace'&&mxRoutesToScan();
let mxMuted=false;function mxMute(){const on=root.__mxGhost(),e=E();if(on===mxMuted)return;mxMuted=on;globalThis.__mxMute=on;if(e&&e.node&&e.node.port)try{e.node.port.postMessage({type:'mxmute',on})}catch(x){}}
mxSrcT=setInterval(()=>{try{mxMute();if(mxOff&&!mxRoutesToScan()){mxOff=0;mxApply()}mxSources()}catch(x){}},16);
"""
for bad in ('/*}F*/', '</script', '/*F{*/'):
    if bad in wt: sys.exit(f'wavetable block contains {bad!r}')
after('function motionRun(){if(S.motion.on&&!mTimer)mTimer=setInterval(motionTick,12);if(!S.motion.on&&mTimer){clearInterval(mTimer);mTimer=0}if(S.motion.on)warmCache()}', JS(wt))

# ---------- 5. performance macros as destinations (main thread, beside SEQ's automation) ----------
mac = r"""
  /* MOD matrix -> MACRO 1-4: the worklet's sums move the PERF macros around their knob, ~15 times a second */
  let mxMacBase = null, mxMacLast = 0, mxMacOff = [0, 0, 0, 0], mxMacSet = [0, 0, 0, 0];
  const MX_MAC_PATHS = [0, 1, 2, 3].map((i) => 'professionalPerformance.macros.' + i);
  const mxMacRead = (p) => { try { const v = Number(getPath(p)); return isFinite(v) ? v : null; } catch (e) { return null; } };
  function mxMacWrite(vals) {
    MX_MAC_PATHS.forEach((p, i) => { setPath(p, vals[i]); mxMacSet[i] = vals[i]; try { bank.autoApplied(p, vals[i]); } catch (e) { /* not a bank preset */ } });
    widgets.forEach((w) => { if (w.path && w.path.indexOf('professionalPerformance.macros') === 0) w.paint(); });
    if (engine.ready) engine.setState(state);
  }
  window.__mxMac = (msg) => {
    const now = performance.now(); if (now - mxMacLast < 66) return; mxMacLast = now;
    const m = (msg && msg.live && msg.mac) || [0, 0, 0, 0], active = m.some((x) => Math.abs(x) > 1e-4);
    if (mxMacRead(MX_MAC_PATHS[0]) === null) return;
    if (!mxMacBase) { if (!active) return; mxMacBase = MX_MAC_PATHS.map(mxMacRead); }
    MX_MAC_PATHS.forEach((p, i) => { const cur = mxMacRead(p); if (cur !== null && Math.abs(cur - mxMacSet[i]) > 1e-6) mxMacBase[i] = clamp(cur - mxMacOff[i], 0, 1); });   // the knob was turned meanwhile
    mxMacOff = m.slice(0, 4); mxMacWrite(mxMacBase.map((b, i) => clamp(b + mxMacOff[i], 0, 1)));
    if (!active) mxMacBase = null;
  };
  setInterval(() => { if (!mxMacBase) return; const used = (state.mod || []).some((r) => r && r.amount && /^mac[1-4]$/.test(r.dest)); if (!used) { mxMacOff = [0, 0, 0, 0]; mxMacWrite(mxMacBase); mxMacBase = null; } }, 200);
"""
for bad in ('/*}F*/', '</script', '/*F{*/'):
    if bad in mac: sys.exit(f'macro block contains {bad!r}')
n = src.count('  function applyAuto(index) {')
if n != 1: sys.exit('applyAuto anchor')
src = src.replace('  function applyAuto(index) {', JS(mac) + '  function applyAuto(index) {', 1)
lanes = """
AUTO_DESTS.push(...['A', 'B'].flatMap((L) => [['coef', 'COEF', 0, 1], ['depth', 'DEPTH', 0, 1], ['level', 'LEVEL', 0, 1.6], ['cycle', 'CYCLE', 0.25, 64, true]]
  .map(([k, label, min, max, log]) => Object.assign({ path: 'layers.' + L + '.formula.' + k, label: L + ' FORMULA ' + label, min, max, group: 'Formula' }, log ? { log: true } : {}))));"""
after("  { path: 'master', label: 'VOLUME', min: 0, max: 1 }\n];", JS(lanes))

# ---------- check: without the MX blocks it is trial 54 ----------
strip = re.sub(r'/\*F\{\*//\*MX\*/.*?/\*\}F\*/', '', src, flags=re.S)
if strip != orig: sys.exit('removing the MX blocks does not give trial 54')
out = D / 'mosaic-formula-trial-55.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes; without the MX blocks: identical to trial 54')
