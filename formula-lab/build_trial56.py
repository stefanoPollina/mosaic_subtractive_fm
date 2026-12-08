"""Trial 56 = trial 55 + route 11: the MOD matrix reaches Resonant Elements and the rest of the wavetable.

MOD matrix, new entries:
  destinations EL FORCE, POSITION, DAMP, WATER, CUTOFF, RESO, MATERIAL, SIZE, DECAY, BEAT
               Resonant Elements' knobs, +-1 around where they are set, about 60 times a second; the knobs stay put
  destinations WT MOVEMENT, AGGRESSION, RESONANCE, WIDTH (the WAVE page's macros M1-M4), WT CUTOFF, WT RES, WT LEVEL
               written around their knob about 15 times a second, as SEQ's automation lanes move them
  source       EL LEVEL   how loud Resonant Elements is playing, 0..1 (an envelope follower on its output)
TABLE ONLY or Elements SOLO with a route to these: Mosaic's voices run silently, so their LFOs and envelopes exist to drive them
(as trial 55 does for WT SCAN).

The two engines meet the voice worklet through the same control-rate bridge as trial 55: the worklet sums each voice's routes
and posts the newest voice's sums; the main thread posts Elements' level back.

Every addition is a marked block, /*F{*//*XI*/ ... /*}F*/ (and <!--F{--><!--XI--> ... <!--}F--> in HTML); removing them gives
trial 55 byte for byte (checked below).
"""
import pathlib, re, sys

D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-55.html').read_text(encoding='utf-8')
orig = src
JS = lambda body: '/*F{*//*XI*/' + body + '/*}F*/'
HT = lambda body: '<!--F{--><!--XI-->' + body + '<!--}F-->'
NL = '\\n'

def after(anchor, add):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    src = src.replace(anchor, anchor + add, 1)

def before(anchor, add):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    src = src.replace(anchor, add + anchor, 1)

def mx(start):
    """the trial-55 block that starts with this text (its whole marked block, used as an anchor)"""
    i = src.find('/*F{*//*MX*/' + start)
    if i < 0 or src.count('/*F{*//*MX*/' + start) != 1: sys.exit(f'MX block not found once: {start[:60]!r}')
    return src[i:src.index('/*}F*/', i) + 6]

def worklet(code):
    if '"' in code or '\n' in code or '\\' in code: sys.exit('worklet code must be one line, single quotes, no backslashes')
    return JS(code)

EL = ['force', 'position', 'damp', 'water', 'cutoff', 'reso', 'material', 'size', 'decay', 'beat']
EL_D = ['elforce', 'elpos', 'eldamp', 'elwater', 'elcut', 'elreso', 'elmat', 'elsize', 'eldecay', 'elbeat']
WT_D = ['wtm1', 'wtm2', 'wtm3', 'wtm4', 'wtcut', 'wtres', 'wtlevel']
XI_D = '{ ' + ', '.join(f'{k}: {i}' for i, k in enumerate(EL_D + WT_D)) + ' }'
N = len(EL_D) + len(WT_D)

# ---------- 1. the voice worklet ----------
before('function sourceValue(name, voice, l1, l2, wheel, lv) {' + NL, worklet(f'const XI_D = {XI_D}; '))
after(mx("if (name.charCodeAt(0) === 119"), worklet("if (name === 'ellevel') return globalThis.__xiES || 0;"))
after(mx('voice.mxScan = 0;'), worklet('if (voice.mxX) voice.mxX.fill(0); '))
after(mx(" else if (dest === 'wtscan')"), worklet(f" else if (XI_D[dest] !== undefined) (voice.mxX || (voice.mxX = new Float64Array({N})))[XI_D[dest]] += a;"))
after(mx(" if (msg.type === 'mxmute')"), worklet(" if (msg.type === 'xisrc') { globalThis.__xiET = +msg.el || 0; return; }"))
after(mx(' globalThis.__mxOn ='), worklet(" globalThis.__xiOn = !!(msg.state && Array.isArray(msg.state.mod) && msg.state.mod.some(function (m) { return m && m.amount && XI_D[m.dest] !== undefined; }));"))
after(mx(' { const g = globalThis; g.__mxSS'),
      worklet(" { const g = globalThis; g.__xiES = (g.__xiES || 0) + ((g.__xiET || 0) - (g.__xiES || 0)) * 0.3; if (g.__xiOn && this.blocks % 6 === 0) { let nv = null; for (let k = 0; k < MAX_VOICES; k++) { const v = this.voices[k]; if (v.active && (!nv || v.age < nv.age)) nv = v; } this.port.postMessage({ type: 'mxx', x: nv && nv.mxX ? Array.from(nv.mxX) : null, live: !!nv }); } }"))

# ---------- 2. the engine passes the sums on ----------
hand = JS(" if (msg && msg.type === 'mxx') { if (window.__xiX) window.__xiX(msg); return; }")
mxh = "/*F{*//*MX*/ if (msg && msg.type === 'mx') { if (window.__mxWT) window.__mxWT(msg); if (window.__mxMac) window.__mxMac(msg); return; }/*}F*/"
after('const msg = event.data;' + mxh, hand)
after('proc.port.postMessage = (msg) => {' + mxh, hand)

# ---------- 3. the matrix menus ----------
labels = ['Elements Force', 'Elements Position', 'Elements Damp', 'Elements Water', 'Elements Cutoff', 'Elements Reso', 'Elements Material',
          'Elements Size', 'Elements Decay', 'Elements Beat', 'WT Movement', 'WT Aggression', 'WT Resonance', 'WT Width', 'WT Cutoff', 'WT Res', 'WT Level']
after(mx(" DESTS.push(['wtscan'"), JS(' DESTS.push(' + ', '.join(f"['{k}', '{l}']" for k, l in zip(EL_D + WT_D, labels)) + "); SOURCES.push(['ellevel', 'Elements Level']);"))

# ---------- 4. Elements SOLO with a route to Elements: Mosaic's own voices run (silently) to drive it ----------
before('<script id="wt-late">', HT('<script>window.__xiRawOn = Engine.prototype.noteOn;</script>'))
after('P.noteOn=function(id,note,vel,opts){const r=E.replaces()?undefined',
      JS('||(window.__xiElGhost&&window.__xiElGhost()&&window.__xiRawOn?window.__xiRawOn.apply(this,arguments):undefined)'))

# ---------- 5. the main thread: Elements' offsets, the wavetable's knobs, Elements' level, the ghost voices ----------
main = r"""
  /* MOD matrix, route 11: Resonant Elements' knobs and the wavetable's macros, filter and level as destinations, Elements' level as a source */
  const XI_EL = %s, XI_WT = [['wtLab.M1', 0, 1], ['wtLab.M2', 0, 1], ['wtLab.M3', 0, 1], ['wtLab.M4', 0, 1], ['wtLab.cutoff', 80, 16000, true], ['wtLab.res', 0.1, 14], ['wtLab.level', 0, 1]];
  const xiUses = (re, key) => (state.mod || []).some((r) => r && r.amount && re.test(r[key || 'dest']));
  let xiEl = XI_EL.map(() => 0), xiElBase = null, xiNode = null, xiLevel = 0;
  // Elements' worklet node: the settings its controller posts pass here, so the matrix offsets ride on them (its knobs stay put)
  if (window.AudioWorkletNode && !window.MosaicPlugin) {
    const AWN = window.AudioWorkletNode;
    window.AudioWorkletNode = class extends AWN { constructor(ctx, name, opts) { super(ctx, name, opts); if (name === 'resonant-elements') xiHook(this); } };
  }
  function xiHook(node) {
    const port = node.port, send = port.postMessage.bind(port); xiNode = { send };
    port.postMessage = (m) => { if (m && m.type === 'params' && m.p) { xiElBase = Object.assign({}, m.p); return send({ type: 'params', p: xiElParams() }); } return send(m); };
    try { const an = node.context.createAnalyser(); an.fftSize = 1024; node.connect(an); xiNode.an = an; xiNode.buf = new Float32Array(1024); } catch (e) { /* no level */ }
  }
  function xiElParams() { const p = Object.assign({}, xiElBase); XI_EL.forEach((k, i) => { if (xiEl[i] && typeof p[k] === 'number') p[k] = clamp(p[k] + xiEl[i], 0, 1); }); return p; }
  const xiRead = (p) => { try { const v = Number(getPath(p)); return isFinite(v) ? v : null; } catch (e) { return null; } };
  let xiWtBase = null, xiWtSet = XI_WT.map(() => null), xiWtLast = 0, xiWtOn = XI_WT.map(() => false);
  const xiWtVal = (i, b, o) => { const [, lo, hi, lg] = XI_WT[i]; return lg ? clamp(b * Math.pow(hi / lo, o), lo, hi) : clamp(b + o * (hi - lo), lo, hi); };
  function xiWtWrite(vals) {
    XI_WT.forEach(([p], i) => { if (!xiWtOn[i]) return; setPath(p, vals[i]); xiWtSet[i] = vals[i]; try { bank.autoApplied(p, vals[i]); } catch (e) { /* not a bank preset */ } });
    if (engine.ready) engine.setState(state);
  }
  function xiWt(off) {
    const now = performance.now(); if (now - xiWtLast < 66) return; xiWtLast = now;
    const active = off.some((x) => Math.abs(x) > 1e-4);
    if (!xiWtBase) { if (!active) return; xiWtBase = XI_WT.map(([p]) => xiRead(p)); if (xiWtBase.some((v) => v === null)) { xiWtBase = null; return; } }
    XI_WT.forEach(([p], i) => { const cur = xiRead(p); if (xiWtSet[i] !== null && cur !== null && Math.abs(cur - xiWtSet[i]) > 1e-6) xiWtBase[i] = cur; if (Math.abs(off[i]) > 1e-4) xiWtOn[i] = true; });   // a knob turned meanwhile is the new centre
    xiWtWrite(xiWtBase.map((b, i) => xiWtVal(i, b, off[i])));
    if (!active) { xiWtBase = null; xiWtSet = XI_WT.map(() => null); xiWtOn = XI_WT.map(() => false); }
  }
  window.__xiX = (msg) => {
    const x = (msg && msg.live && msg.x) || null, el = XI_EL.map((_, i) => (x ? x[i] : 0));
    if (el.some((v, i) => Math.abs(v - xiEl[i]) > 1e-4)) { xiEl = el; if (xiNode && xiElBase) xiNode.send({ type: 'params', p: xiElParams() }); }
    xiWt(XI_WT.map((_, i) => (x ? x[XI_EL.length + i] : 0)));
  };
  // TABLE ONLY / Elements SOLO with a route here: Mosaic's voices run, silently (trial 55's ghost voices, widened)
  window.__xiElGhost = () => !!(window.MosaicElements && window.MosaicElements.replaces() && xiUses(/^el(?!level)/));
  { const g0 = window.__mxGhost; window.__mxGhost = () => !!((g0 && g0()) || (window.MosaicWT && MosaicWT.S && MosaicWT.S.on && MosaicWT.S.mode === 'replace' && xiUses(/^wt(m[1-4]|cut|res|level)$/)) || window.__xiElGhost()); }
  setInterval(() => {
    try {
      // routes gone: back to the knobs
      if (xiEl.some((v) => v) && !xiUses(/^el(?!level)/)) { xiEl = XI_EL.map(() => 0); if (xiNode && xiElBase) xiNode.send({ type: 'params', p: xiElParams() }); }
      if (xiWtBase && !xiUses(/^wt(m[1-4]|cut|res|level)$/)) { xiWtLast = 0; xiWt(XI_WT.map(() => 0)); }
      // EL LEVEL: a peak follower on Elements' output (fast up, ~150 ms down), to the voice worklet
      if (!xiNode || !xiNode.an || !engine.node || !xiUses(/^ellevel$/, 'src')) { if (xiLevel) { xiLevel = 0; if (engine.node) engine.node.port.postMessage({ type: 'xisrc', el: 0 }); } return; }
      xiNode.an.getFloatTimeDomainData(xiNode.buf); let pk = 0; for (let i = 0; i < xiNode.buf.length; i++) { const a = Math.abs(xiNode.buf[i]); if (a > pk) pk = a; }
      pk = Math.min(1, pk); xiLevel = pk > xiLevel ? pk : xiLevel * 0.9;
      engine.node.port.postMessage({ type: 'xisrc', el: xiLevel });
    } catch (e) { /* the page is still starting */ }
  }, 16);
""" % repr(EL)
for bad in ('/*}F*/', '</script', '/*F{*/'):
    if bad in main: sys.exit(f'main block contains {bad!r}')
before('  function applyAuto(index) {', JS(main))

# ---------- check: without the XI blocks it is trial 55 ----------
strip = re.sub(r'/\*F\{\*//\*XI\*/.*?/\*\}F\*/', '', src, flags=re.S)
strip = re.sub(r'<!--F\{--><!--XI-->.*?<!--\}F-->', '', strip, flags=re.S)
if strip != orig: sys.exit('removing the XI blocks does not give trial 55')
out = D / 'mosaic-formula-trial-56.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*XI*/') + src.count('<!--F{--><!--XI-->'), 'XI blocks; without them: identical to trial 55')
