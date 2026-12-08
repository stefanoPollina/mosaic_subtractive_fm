"""Trial 55 = trial 54 + MOD matrix extras (the wavetable in the matrix).

MOD matrix, new entries:
  destination WT SCAN   any source (LFO 1-8, envelopes, Formula, macros' sources ...) moves the WAVE page's scan position
  source      WT SCAN   the wavetable's scan position as it plays (its knob, MOTION and the routes above), -1..1
  source      WT MOTION the WAVE page's MOTION lanes at the playhead, -1..1 (0 when MOTION is off)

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
# destination WT SCAN: each voice keeps the sum of its routes to it
i = None
for m in re.finditer(re.escape('for (let s = 0; s < modCount; s++) {'), src):
    if 'sourceValue(slot.src' in src[m.start():m.start() + 900]: i = m.start()
if i is None: sys.exit('the matrix loop was not found')
loop_anchor = src[i - 60:i]
after(loop_anchor, worklet('voice.mxScan = 0; '))
after("else if (dest === 'flevel') fxL += a;/*}F*/", worklet(" else if (dest === 'wtscan') voice.mxScan += a;"))
# messages: the sources' targets in; which routes need posting
after('onMessage(msg) {' + NL + '    if (!msg) return;',
      worklet(" if (msg.type === 'mxsrc') { globalThis.__mxST = +msg.scan || 0; globalThis.__mxMT = +msg.motion || 0; return; }"))
after('this.cacheRatios(msg.state);',
      worklet(" globalThis.__mxOn = !!(msg.state && Array.isArray(msg.state.mod) && msg.state.mod.some(function (m) { return m && m.dest === 'wtscan' && m.amount; }));"))
# per block: smooth the sources; every 6th block post the newest voice's WT SCAN sum
after('    this.blocks++;',
      worklet(" { const g = globalThis; g.__mxSS = (g.__mxSS || 0) + ((g.__mxST || 0) - (g.__mxSS || 0)) * 0.3; g.__mxMS = (g.__mxMS || 0) + ((g.__mxMT || 0) - (g.__mxMS || 0)) * 0.3; if (g.__mxOn && this.blocks % 6 === 0) { let nv = null; for (let k = 0; k < MAX_VOICES; k++) { const v = this.voices[k]; if (v.active && (!nv || v.age < nv.age)) nv = v; } this.port.postMessage({ type: 'mx', scan: nv ? (nv.mxScan || 0) : 0, live: !!nv }); } }"))

# TABLE ONLY with a route to WT SCAN: Mosaic's voices run silently, so their LFOs and envelopes exist to drive it
after("if (Rch !== Lch) Rch[i] = dcR === dcR ? dcR : 0;", worklet(" if (globalThis.__mxMute) { Lch[i] = 0; Rch[i] = 0; }"))
after(" if (msg.type === 'mxsrc') { globalThis.__mxST = +msg.scan || 0; globalThis.__mxMT = +msg.motion || 0; return; }/*}F*/",
      worklet(" if (msg.type === 'mxmute') { globalThis.__mxMute = !!msg.on; return; }"))
after("const r=kit", JS("&&!(window.__mxGhost&&window.__mxGhost())"))

# ---------- 2. the engine: pass the worklet's WT SCAN sums to the wavetable ----------
after('const msg = event.data;', JS(" if (msg && msg.type === 'mx') { if (window.__mxWT) window.__mxWT(msg); return; }"))
after('proc.port.postMessage = (msg) => {', JS(" if (msg && msg.type === 'mx') { if (window.__mxWT) window.__mxWT(msg); return; }"))

# ---------- 3. the matrix menus ----------
after("['fwave', 'Formula Wave']);/*}F*/", JS(" DESTS.push(['wtscan', 'WT Scan']); SOURCES.push(['wtscan', 'WT Scan'], ['wtmotion', 'WT Motion']);"))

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

# ---------- check: without the MX blocks it is trial 54 ----------
strip = re.sub(r'/\*F\{\*//\*MX\*/.*?/\*\}F\*/', '', src, flags=re.S)
if strip != orig: sys.exit('removing the MX blocks does not give trial 54')
out = D / 'mosaic-formula-trial-55.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes; without the MX blocks: identical to trial 54')
