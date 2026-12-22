"""Trial 109 = trial 108 + (tag C9): CROSSTALK expanded (owner: exact rhythmic ducking from a step sequencer, and a
deeper shape editor). Everything trial 106 offered stays.
STEPS (new, beside SOUND and PATTERN)
- LISTEN TO: the STEP SEQUENCER (SEQ page) or an LFO lane running as a step sequence (LFO 1-8).
- Every step is its own event, at its exact time: the sequencer's steps arrive with the sample time they play at, and a lane's
  steps are marked by the synth worklet on the sample each new step starts. Off steps and steps that fail their probability
  do not fire.
- Each step plays the drawn STEP SHAPE across its own length (LENGTH: half a step, one step, two, four), at its DEPTH:
  FOLLOW (the step's own velocity or value) or SET (a depth for each step, drawn in the strip). AMOUNT below 0 ducks the
  target, above 0 opens it on the steps.
- The slot shows the source's steps live, with the one playing lit.
- CROSSTALK DYNAMICS following a STEPS slot takes its hits from the steps themselves, not from a threshold.
- Two slots can run against each other (slot 1 from A's sequence into B, slot 2 from B into A).
SHAPE EDITOR (RESPONSE, STEP SHAPE and DUCK SHAPE)
- POINTS 9 / 17 / 33 (the curve is resampled, not reset), CURVE STRAIGHT / SMOOTH / STEPPED, INVERT, SNAP (to eighths),
  RESET; drawing across the editor sets every point the pointer passes. The sound uses the same curve maths as the drawing.
ENGINE
- The trial 106 crosstalk core is replaced by this one (same wiring through MosaicORB.tap; the 106 core steps aside).
- The synth worklet's 4th output carries 4 channels: per slot the lane value or the step mark (1 + depth), and the lane's
  step number on the mark.
Removing the C9 blocks gives trial 108 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-108.html').read_text(encoding='utf-8')
orig = src
TAG = 'C9'
def strip(t):
    for a, b in (('/*F{*//*' + TAG + '*/', '/*}F*/'), ('<!--F{--><!--' + TAG + '-->', '<!--}F-->')):
        out, i = [], 0
        while True:
            j = t.find(a, i)
            if j < 0: out.append(t[i:]); break
            out.append(t[i:j]); k = t.find(b, j)
            if k < 0: sys.exit('unclosed block')
            i = k + len(b)
        t = ''.join(out)
    return t
def at(anchor, add, cut=None):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    i = src.find(anchor) + (len(anchor) if cut is None else cut)
    src = src[:i] + add + src[i:]
B = lambda body: '/*F{*//*' + TAG + '*/' + body + '/*}F*/'
H = lambda body: '<!--F{--><!--' + TAG + '-->' + body + '<!--}F-->'

# ---- 1. synth worklet (inside its source string: one line, single quotes only)
at("if (g >= 0 && g < 8) f0l.push(g, 12 + k, 1); } } }/*}F*/",
   B(" { const X = state.crosstalk; if (X && X.s) for (let k = 0; k < 2; k++) { const q = X.s[k]; if (q && q.on && q.by === 'steps' && q.stepSrc === 'lane') { const g = q.lane | 0; if (g >= 0 && g < 8) f0l.push(g, 12 + k, 1); } } }"))
at(", numberOfOutputs: 4, outputChannelCount: [2, 4, 8, 2]/*}F*/", B(", outputChannelCount: [2, 4, 8, 4]"))
W3 = (" { const X = state.crosstalk, o3 = outputs[3]; if (X && X.s && o3 && o3.length >= 4 && this.sAbs) { if (!this.ct9) this.ct9 = [-1, -1];"
      " for (let k = 0; k < 2; k++) { const q = X.s[k]; o3[2 + k][i] = 0; if (!q || !q.on || q.by !== 'steps' || q.stepSrc !== 'lane') continue;"
      " const g = q.lane | 0, a = this.sAbs[g]; let v = 0; if (a !== this.ct9[k]) { this.ct9[k] = a; const md = this.cMode ? this.cMode[g] : 2, sk = this.sK ? this.sK[g] | 0 : 0;"
      " let d = (md === 1 || md === 2 || md === 6) ? Math.max(0, Math.min(1, this.cV[g])) : 1; if (q.depthMode === 'set' && q.depths && q.depths.length) d = Math.max(0, Math.min(1, +q.depths[sk % q.depths.length] || 0));"
      " if (this.sOk[g] && md !== 4 && d > 0) v = 1 + d; o3[2 + k][i] = sk; } o3[k][i] = v; } } }")
at("o3[0][i] = f0o[12]; o3[1][i] = f0o[13]; } }/*}F*/", B(W3))

# ---- 2. the step sequencer tells crosstalk each step, with the time it plays
at("fire(index, time, interval) {", B(" if (window.MosaicCT && window.MosaicCT.seqStep) { const sq9 = state.seq, st9 = sq9 && sq9.steps && sq9.steps[index]; window.MosaicCT.seqStep(index, time, interval, !!(st9 && st9.on), st9 ? Math.min(127, (st9.vel || 100) + (st9.accent ? 24 : 0)) / 127 : 0); }"))

# ---- 3. the crosstalk core, replacing trial 106's (which steps aside when this one is there)
at("/* CROSSTALK (trial 106): one engine's sound or pattern shapes another engine's level. */\n(function () {", B(" if (window.MosaicCT) return;"))
CORE = r"""<script id="crosstalk-core-109">
/* CROSSTALK (trial 109): one engine's sound, pattern or exact steps shape another engine's level. */
(function () {
  const KEYS = ['m', 'w', 'f', 'e'];
  // one curve maths for the drawing and the sound: points across 0..1, straight / smooth (Catmull-Rom) / stepped
  function ctI(a, x, m) { const n = a.length; if (n < 2) return n ? a[0] : 0; x = x < 0 ? 0 : x > 1 ? 1 : x; const f = x * (n - 1); const j = Math.floor(f); if (j >= n - 1) return a[n - 1]; const u = f - j;
    if (m === 'stepped') return a[j]; if (m !== 'smooth') return a[j] + (a[j + 1] - a[j]) * u;
    const p0 = a[j > 0 ? j - 1 : 0], p1 = a[j], p2 = a[j + 1], p3 = a[j + 2 < n ? j + 2 : n - 1], u2 = u * u, u3 = u2 * u;
    const v = 0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3); return v < 0 ? 0 : v > 1 ? 1 : v; }
  const DUCK = [0, 0.06, 0.22, 0.42, 0.62, 0.8, 0.92, 0.98, 1];
  const STEP = [1, 0.96, 0.88, 0.76, 0.62, 0.49, 0.37, 0.27, 0.19, 0.13, 0.08, 0.05, 0.03, 0.02, 0.01, 0, 0];
  const slot = () => ({ on: false, by: 'sound', src: 'e', lane: 4, stepSrc: 'seq', tgt: 'm', amt: 0, att: 5, rel: 180, thr: -30, heard: true,
    curve: [0, 0.25, 0.5, 0.75, 1], curveMode: 'straight', stepShape: STEP.slice(), stepMode: 'smooth', slen: 1, depthMode: 'follow', depths: new Array(16).fill(1) });
  const dyn = () => ({ on: false, mode: 'duck', follow: '1', range: -18, att: 2, hold: 40, rel: 220, look: 0, knee: 6, sync: '1/8', mix: 1, shape: DUCK.slice(), shapeMode: 'smooth' });
  const arr = (a, d, lo, hi) => (Array.isArray(a) && a.length >= lo && a.length <= hi && a.every((v) => typeof v === 'number' && isFinite(v)) ? a : d.slice());
  function sane(x) {
    const o = { s: [0, 1].map((k) => Object.assign(slot(), (x && x.s && x.s[k]) || {})), dyn: Object.assign(dyn(), (x && x.dyn) || {}) };
    o.s.forEach((q) => { q.curve = arr(q.curve, [0, 0.25, 0.5, 0.75, 1], 2, 65); q.stepShape = arr(q.stepShape, STEP, 2, 65); q.depths = arr(q.depths, new Array(16).fill(1), 16, 16); });
    o.dyn.shape = arr(o.dyn.shape, DUCK, 2, 65);
    return o;
  }
  const PROC = ctI.toString() + `
class MosaicCrosstalk extends AudioWorkletProcessor {
  constructor() { super(); this.x = null; this.bpm = 120; this.pk = new Float64Array(2); this.y = new Float64Array(2); this.ht = new Float64Array([1e9, 1e9]);
    this.arm = [1, 1]; this.cur = new Float64Array([1, 1]); this.hc = new Float64Array(2); this.mk = [0, 0]; this.mr = [1, 1]; this.mb = 0;
    this.q = []; this.stT = new Float64Array([1e9, 1e9]); this.stD = new Float64Array([0.125, 0.125]); this.stA = new Float64Array(2); this.lastT = new Float64Array([-1, -1]); this.idx = [-1, -1]; this.trig = [0, 0];
    this.port.onmessage = (e) => { const d = e.data; if (!d) return; if (d.type === 'p') { this.x = d.x; this.bpm = d.bpm || 120; } else if (d.type === 'st') { this.q.push(d); if (this.q.length > 64) this.q.shift(); this.q.sort((a, b) => a.t - b.t); } }; }
  fire(k, s, depth, dur, index, now) {
    if (s.dm === 'set' && index >= 0 && s.q.depths) depth = +s.q.depths[index % s.q.depths.length] || 0;
    if (!(depth > 0)) return;
    if (!(dur > 0)) dur = this.lastT[k] >= 0 && now - this.lastT[k] > 0.01 && now - this.lastT[k] < 4 ? now - this.lastT[k] : 60 / (this.bpm || 120) / 4;
    this.lastT[k] = now; this.stT[k] = 0; this.stD[k] = Math.max(0.005, dur * s.slen); this.stA[k] = Math.min(1, depth); this.trig[k] = 1; if (index >= 0) this.idx[k] = index;
  }
  process(inputs, outputs) {
    const n = outputs[0] && outputs[0][0] ? outputs[0][0].length : 128, X = this.x, sr = sampleRate;
    const go = [0, 1, 2, 3].map((k) => outputs[k] && outputs[k][0]);
    if (!X || !X.s || !(X.s[0].on || X.s[1].on)) { for (const g of go) if (g) g.fill(0); this.q.length = 0; return true; }
    const Dy = X.dyn || {}, dOn = !!Dy.on, K = ['m', 'w', 'f', 'e'];
    const co = (ms) => 1 - Math.exp(-1 / (Math.max(0.05, ms) * 0.001 * sr));
    const pa = co(1), pr = co(30), ac1 = co(0.7);
    const P = X.s.map((q, k) => ({ q, on: !!q.on, by: q.by, si: K.indexOf(q.src), ti: K.indexOf(q.tgt), seq: q.by === 'steps' && q.stepSrc !== 'lane', dm: q.depthMode,
      a: Math.max(-1, Math.min(1, +q.amt || 0)), ac: co(+q.att || 5), rc: co(+q.rel || 180), thr: Math.min(-1, +q.thr || -30), heard: q.heard !== false,
      cv: q.curve, cm: q.curveMode, sh: q.stepShape, sm: q.stepMode, slen: Math.max(0.25, Math.min(8, +q.slen || 1)),
      fd: dOn && (Dy.follow === 'b' || Dy.follow === String(k + 1)) }));
    const BEAT = { '1/16': 0.25, '1/8': 0.5, '1/4': 1, '1/2': 2, '1/1': 4 };
    const win = Math.max(0.01, (BEAT[Dy.sync] || 0.5) * 60 / (this.bpm || 120)), dsh = Dy.shape || [1, 1], dsm = Dy.shapeMode;
    const range = Math.max(-60, Math.min(0, +Dy.range || -18)), mode = Dy.mode || 'duck', mix = Math.max(0, Math.min(1, Dy.mix == null ? 1 : +Dy.mix));
    const dA = co(+Dy.att || 2), dR = co(+Dy.rel || 220), holdS = Math.max(0, +Dy.hold || 0) * 0.001 * sr;
    const knee = Math.max(0, Math.min(24, +Dy.knee || 6)), hOn = 0.02 + knee / 120, hOff = hOn * 0.5;
    const t0 = currentTime, g = new Float64Array(4), in4 = inputs[4] || [];
    // sequencer steps that were missed (late messages) are dropped, not played late
    while (this.q.length && this.q[0].t < t0 - 0.05) this.q.shift();
    for (let i = 0; i < n; i++) {
      const now = t0 + i / sr;
      while (this.q.length && this.q[0].t <= now) { const e = this.q.shift(); if (e.on) for (let k = 0; k < 2; k++) if (P[k].on && P[k].seq) this.fire(k, P[k], e.v, e.dur, e.i, now); }
      g[0] = g[1] = g[2] = g[3] = 1;
      for (let k = 0; k < 2; k++) { const s = P[k]; if (!s.on || s.ti < 0) continue;
        let x = 0, gk = 1;
        if (s.by === 'steps') {
          if (!s.seq) { const ch = in4[k], v = ch ? ch[i] : 0; if (v >= 1) { const ic = in4[2 + k]; this.fire(k, s, v - 1, 0, ic ? Math.round(ic[i]) : -1, now); } }
          const tt = this.stT[k], D = this.stD[k]; x = tt < D ? ctI(s.sh, tt / D, s.sm) * this.stA[k] : (s.sh.length ? s.sh[s.sh.length - 1] * this.stA[k] : 0);
          this.stT[k] = tt + 1 / sr;
        } else if (s.by === 'pattern') { const ch = in4[k]; const v = ch ? ch[i] : 0; const tn = Math.max(0, Math.min(0.98, (s.thr + 60) / 60)); x = (v - tn) / (1 - tn); }
        else { const inp = inputs[s.si]; let a = 0; if (s.si >= 0 && inp && inp.length) { const l = inp[0] ? Math.abs(inp[0][i]) : 0, r = inp[1] ? Math.abs(inp[1][i]) : l; a = l > r ? l : r; }
          const p = this.pk[k]; this.pk[k] = a > p ? p + (a - p) * pa : p + (a - p) * pr;
          const db = 20 * Math.log10(this.pk[k] + 1e-9), span = Math.max(6, -s.thr); x = (db - s.thr) / span; }
        x = x < 0 ? 0 : x > 1 ? 1 : x;
        if (s.fd) {
          let hit = 0;
          if (s.by === 'steps') { hit = this.trig[k]; } else { if (this.arm[k] && x > hOn) { hit = 1; this.arm[k] = 0; } else if (x < hOff) this.arm[k] = 1; }
          if (hit) this.ht[k] = 0;
          const t = this.ht[k] / win; this.ht[k] += 1 / sr;
          const gs = t < 1 ? ctI(dsh, t, dsm) : (dsh.length ? dsh[dsh.length - 1] : 1);
          const e = 1 - Math.max(0, Math.min(1, gs));
          const tg = mode === 'gate' ? Math.pow(10, range * (1 - e) / 20) : mode === 'swell' ? Math.pow(10, Math.min(6, -range) * e / 20) : Math.pow(10, range * e / 20);
          const c = this.cur[k];
          if (tg < c) { this.cur[k] = c + (tg - c) * dA; this.hc[k] = holdS; } else if (this.hc[k] > 0) this.hc[k]--; else this.cur[k] = c + (tg - c) * dR;
          gk = 1 + mix * (this.cur[k] - 1);
        } else {
          const yr = s.by === 'steps' ? x : ctI(s.cv, x, s.cm);
          const y = this.y[k], up = yr > y; this.y[k] = y + (yr - y) * (s.by === 'steps' ? (up ? Math.max(s.ac, ac1) : s.rc > ac1 ? s.rc : Math.max(s.rc, 0.002)) : (up ? s.ac : s.rc));
          gk = s.a < 0 ? 1 + s.a * this.y[k] : (1 - s.a) + s.a * this.y[k];
        }
        this.trig[k] = 0;
        g[s.ti] *= gk;
        if (!s.heard && s.by === 'sound' && s.si >= 0) g[s.si] = 0;
        if (x > this.mk[k]) this.mk[k] = x; if (gk < this.mr[k]) this.mr[k] = gk;
      }
      for (let k = 0; k < 4; k++) if (go[k]) go[k][i] = g[k] - 1;
    }
    if (++this.mb >= 8) { this.mb = 0; this.port.postMessage({ k: this.mk.slice(), r: this.mr.slice(), i: this.idx.slice() }); this.mk = [0, 0]; this.mr = [1, 1]; }
    return true;
  }
}
registerProcessor('mosaic-crosstalk', MosaicCrosstalk);
`;
  let ctx = null, node = null, starting = null, synth = null, last = null, meter = { k: [0, 0], r: [1, 1], i: [-1, -1] };
  const N = {};
  function nodes(key, c) {
    let n = N[key];
    if (n && n.c === c) return n;
    const d = c.createDelay(0.05), g = c.createGain(); d.delayTime.value = 0; g.gain.value = 1; d.connect(g);
    n = N[key] = { c, d, g, src: [] };
    if (node && ctx === c) node.connect(g.gain, KEYS.indexOf(key));
    return n;
  }
  function post() {
    const s = last; if (!s) return;
    const x = sane(s.crosstalk), bpm = (s.seq && s.seq.bpm) || 120;
    if (node) node.port.postMessage({ type: 'p', x, bpm });
    const look = x.dyn.on ? Math.max(0, Math.min(40, +x.dyn.look || 0)) / 1000 : 0;
    KEYS.forEach((k) => { const n = N[k]; if (!n) return; const use = look && x.s.some((q, i) => q.on && q.tgt === k && (x.dyn.follow === 'b' || x.dyn.follow === String(i + 1)));
      try { n.d.delayTime.setTargetAtTime(use ? look : 0, n.c.currentTime, 0.02); } catch (e) { n.d.delayTime.value = use ? look : 0; } });
  }
  function ensure(c) {
    if (!c || !c.audioWorklet || (ctx === c && (node || starting))) return;
    ctx = c;
    const blob = URL.createObjectURL(new Blob([PROC], { type: 'text/javascript' })), data = 'data:text/javascript;base64,' + btoa(PROC);
    starting = c.audioWorklet.addModule(blob).catch(() => c.audioWorklet.addModule(data)).then(() => {
      node = new AudioWorkletNode(c, 'mosaic-crosstalk', { numberOfInputs: 5, numberOfOutputs: 4, outputChannelCount: [1, 1, 1, 1], channelCount: 4, channelCountMode: 'explicit', channelInterpretation: 'discrete' });
      node.port.onmessage = (e) => { meter = e.data; };
      KEYS.forEach((k, i) => { const n = N[k]; if (!n || n.c !== c) return; node.connect(n.g.gain, i); n.src.forEach((s) => { try { s.connect(node, 0, i); } catch (e) { /* gone */ } }); });
      if (synth) try { synth.connect(node, 3, 4); } catch (e) { /* no pattern output */ }
      post();
    }).catch((e) => console.warn('Crosstalk unavailable', e)).finally(() => { starting = null; URL.revokeObjectURL(blob); });
  }
  function wrap() {
    const O = window.MosaicORB; if (!O || O.__ct) return; O.__ct = true;
    const orig = O.tap;
    O.tap = function (key, src, dest) {
      if (window.MosaicPlugin || !src || !dest || KEYS.indexOf(key) < 0 || !src.context) return orig.apply(this, arguments);
      const c = src.context, n = nodes(key, c);
      try { src.disconnect(dest); } catch (e) { /* not connected there */ }
      orig.call(this, key, src, n.d);
      try { n.g.disconnect(); } catch (e) { /* new */ }
      n.g.connect(dest);
      if (n.src.indexOf(src) < 0) n.src.push(src);
      ensure(c);
      if (node && ctx === c) try { src.connect(node, 0, KEYS.indexOf(key)); } catch (e) { /* not an audio source */ }
    };
  }
  wrap();
  window.MosaicCT = {
    sane, KEYS, interp: ctI, STEP, DUCK,
    set(s) { last = s; post(); },
    pattern(sn) { synth = sn; if (node && sn.context === ctx) try { sn.connect(node, 3, 4); } catch (e) { /* no pattern output */ } },
    seqStep(i, t, dur, on, v) { if (node && t != null) node.port.postMessage({ type: 'st', i, t, dur, on, v }); },
    meter: () => meter,
    ready: () => !!node,
    proc: PROC
  };
})();
</script>"""
at('<!--F{--><!--CT--><script id="crosstalk-core">', H(CORE), cut=0)

# ---- 4. pages: the CROSSTALK slots and the CROSSTALK DYNAMICS panel, rebuilt with STEPS and the deeper shape editor
UI = r"""
      { const t9 = setInterval(() => { /* trial 109: CROSSTALK slots and DYNAMICS panel with STEPS and the deeper shape editor */
        const old = [...document.querySelectorAll('.page-mod .ct-slot')], oldDyn = document.querySelector('.page-fx .ct-dyn');
        if (old.length < 2 || !oldDyn || !window.MosaicCT || !window.MosaicCT.interp) return; clearInterval(t9);
        const CT = window.MosaicCT, I = CT.interp;
        const ENG = [['m', 'Mosaic'], ['w', 'Wavetable'], ['f', 'Formula'], ['e', 'Resonant']];
        const P = (s) => 'crosstalk.' + s;
        const touch = () => { schedule(); paintAll(); };
        const line = (parent, label, ...kids) => { const r = el('div', 'ct-line'); r.append(el('span', 'ct-lab', label)); const c = el('div', 'ct-ctl'); kids.forEach((k) => c.append(k)); r.append(c); parent.append(r); return c; };
        const knobs = (parent, list) => { const k = el('div', 'knobs ct-knobs'); list.forEach((s) => addKnob(k, s)); parent.append(k); return k; };
        const ms = (v) => (v >= 1000 ? (v / 1000).toFixed(2) + ' s' : Math.round(v) + ' ms');
        // a menu whose list and path can change with the slot's mode
        const menu = (parent, get, set, list) => { const s = el('select', 'slim ct-sel'); parent.append(s); let shown = '';
          const fill = () => { const L = list(), key = L.map((o) => o[0]).join(); if (key === shown) return; shown = key; s.innerHTML = ''; L.forEach(([v, t]) => { const o = el('option', '', t); o.value = String(v); s.append(o); }); };
          s.addEventListener('change', () => { set(s.value); touch(); });
          widgets.push({ path: P('s'), paint() { fill(); s.value = String(get()); } }); fill(); return s; };
        // the shape editor: points dragged or drawn across, with POINTS / CURVE / INVERT / SNAP / RESET
        const editor = (parent, path, modePath, label, def, tall) => { const NS = 'http://www.w3.org/2000/svg', wrap = el('div', 'ct-ed'), box = el('div', 'ct-curve' + (tall ? ' ct-tall' : '')), sv = document.createElementNS(NS, 'svg');
          sv.setAttribute('viewBox', '0 0 300 120'); sv.setAttribute('preserveAspectRatio', 'none'); const lab = el('span', 'ct-clab'); box.append(sv, lab); wrap.append(box); parent.append(wrap);
          const grid = document.createElementNS(NS, 'path'); grid.setAttribute('class', 'ct-grid'); sv.append(grid);
          const ln = document.createElementNS(NS, 'polyline'); ln.setAttribute('class', 'ct-pl'); sv.append(ln); const dots = [];
          const pa = () => (typeof path === 'function' ? path() : path), mp = () => (typeof modePath === 'function' ? modePath() : modePath);
          const pts = () => getPath(pa()) || []; const mode = () => getPath(mp()) || 'straight';
          const X = (i, n) => 6 + i * 288 / (n - 1), Y = (v) => 114 - v * 108;
          const paint = () => { const a = pts(), m = mode(); lab.textContent = typeof label === 'function' ? label() : label;
            grid.setAttribute('d', 'M0 60 H300 M0 33 H300 M0 87 H300 ' + [1, 2, 3, 4, 5, 6, 7].map((j) => 'M' + (6 + j * 36) + ' 0 V120').join(' '));
            const S = []; for (let j = 0; j <= 120; j++) { const x = j / 120; S.push((6 + x * 288).toFixed(1) + ',' + Y(I(a, x, m)).toFixed(1)); } ln.setAttribute('points', S.join(' '));
            while (dots.length < a.length) { const c = document.createElementNS(NS, 'circle'); c.setAttribute('class', 'ct-dot'); sv.append(c); dots.push(c); }
            dots.forEach((c, i) => { if (i >= a.length) { c.style.display = 'none'; return; } c.style.display = ''; c.setAttribute('r', a.length > 20 ? '3' : '4.5'); c.setAttribute('cx', X(i, a.length)); c.setAttribute('cy', Y(a[i])); }); };
          let drag = false, lastI = -1;
          const at = (ev) => { const r = sv.getBoundingClientRect(); return [(ev.clientX - r.left) / r.width * 300, (ev.clientY - r.top) / r.height * 120]; };
          const snap = () => wrap.classList.contains('ct-snap');
          const move = (ev) => { if (!drag) return; const a = pts().slice(), n = a.length, [x, y] = at(ev); let v = Math.max(0, Math.min(1, (114 - y) / 108)); v = snap() ? Math.round(v * 8) / 8 : Math.round(v * 100) / 100;
            const i = Math.max(0, Math.min(n - 1, Math.round((x - 6) / 288 * (n - 1)))); const lo = lastI < 0 ? i : Math.min(lastI, i), hi = lastI < 0 ? i : Math.max(lastI, i);
            for (let j = lo; j <= hi; j++) a[j] = v; lastI = i; setPath(pa(), a); touch(); };
          sv.addEventListener('pointerdown', (ev) => { drag = true; lastI = -1; sv.setPointerCapture(ev.pointerId); move(ev); });
          sv.addEventListener('pointermove', move); sv.addEventListener('pointerup', () => { drag = false; lastI = -1; }); sv.addEventListener('pointercancel', () => { drag = false; lastI = -1; });
          const tools = el('div', 'ct-tools'); wrap.append(tools);
          const seg = (opts, cur, pick) => { const g = el('div', 'segs ct-tseg'); opts.forEach(([v, t]) => { const b = el('button', '', t); b.type = 'button'; b.addEventListener('click', () => { pick(v); touch(); }); b.__v = v; g.append(b); }); tools.append(g);
            widgets.push({ path: P('s'), paint() { const c = cur(); [...g.children].forEach((b) => b.classList.toggle('on', b.__v === c)); } }); return g; };
          seg([[9, '9'], [17, '17'], [33, '33']], () => pts().length, (n) => { const a = pts(), m = mode(), b = []; for (let i = 0; i < n; i++) b.push(Math.round(I(a, i / (n - 1), m) * 100) / 100); setPath(pa(), b); });
          seg([['straight', 'STRAIGHT'], ['smooth', 'SMOOTH'], ['stepped', 'STEPPED']], mode, (m) => setPath(mp(), m));
          const tg9 = el('div', 'segs ct-tseg'); tools.append(tg9);
          const btn = (t, fn) => { const b = el('button', 'ct-tb', t); b.type = 'button'; b.addEventListener('click', () => { fn(b); touch(); }); tg9.append(b); return b; };
          btn('INVERT', () => setPath(pa(), pts().map((v) => Math.round((1 - v) * 100) / 100)));
          btn('SNAP', (b) => { wrap.classList.toggle('ct-snap'); b.classList.toggle('on', snap()); });
          btn('RESET', () => { const d = typeof def === 'function' ? def() : def; setPath(pa(), d.slice()); });
          widgets.push({ path: P('s'), paint }); paint(); return wrap; };
        // the source's steps, live; in SET each bar is that step's depth (drag across to draw)
        const strip = (parent, k) => { const p = (s) => P('s.' + k + '.' + s), box = el('div', 'ct-strip'), cells = [];
          for (let i = 0; i < 16; i++) { const c = el('div', 'ct-cell'), f = el('i'); c.append(f); box.append(c); cells.push([c, f]); }
          parent.append(box);
          const src = () => { const q = getPath(P('s.' + k)) || {}; if (q.stepSrc === 'lane') { const L = (state.lfo || [])[q.lane | 0] || {}, sq = L.seq || {}, st = sq.steps || []; const len = Math.max(1, Math.min(16, sq.length || 16));
              return Array.from({ length: 16 }, (_, i) => (i < len ? { on: st[i] ? st[i].m !== 'off' && st[i].p !== 0 : true, v: st[i] && st[i].v != null ? +st[i].v : 1 } : null)); }
            const sq = state.seq || {}, st = sq.steps || [], len = Math.max(1, Math.min(16, sq.length || 16));
            return Array.from({ length: 16 }, (_, i) => (i < len ? { on: !!(st[i] && st[i].on), v: st[i] ? Math.min(127, (st[i].vel || 100) + (st[i].accent ? 24 : 0)) / 127 : 0 } : null)); };
          const paint = () => { const S = src(), q = getPath(P('s.' + k)) || {}, set = q.depthMode === 'set', d = q.depths || [];
            cells.forEach(([c, f], i) => { const s = S[i]; c.classList.toggle('ct-none', !s); c.classList.toggle('ct-off', !!s && !s.on); const h = !s || !s.on ? 0 : set ? (+d[i] || 0) : s.v; f.style.height = Math.round(Math.max(0, Math.min(1, h)) * 100) + '%'; }); box.classList.toggle('ct-set', set); };
          let drag = false;
          const move = (ev) => { if (!drag || (getPath(p('depthMode')) !== 'set')) return; const r = box.getBoundingClientRect(), i = Math.max(0, Math.min(15, Math.floor((ev.clientX - r.left) / r.width * 16))), v = Math.max(0, Math.min(1, (r.bottom - ev.clientY) / r.height));
            const d = (getPath(p('depths')) || new Array(16).fill(1)).slice(); d[i] = Math.round(v * 20) / 20; setPath(p('depths'), d); touch(); };
          box.addEventListener('pointerdown', (ev) => { drag = true; box.setPointerCapture(ev.pointerId); move(ev); }); box.addEventListener('pointermove', move); box.addEventListener('pointerup', () => { drag = false; });
          widgets.push({ path: P('s'), paint }); paint(); return { box, cells }; };
        const strips = [], meters = [];
        const slotUI = (k) => { const p = (s) => P('s.' + k + '.' + s), q = () => getPath(P('s.' + k)) || {};
          const box = el('section', 'panel ct-slot ct9'), h = el('h3', '', 'CROSSTALK ' + (k + 1)), hw = el('div', 'ct-h'); h.append(hw); box.append(h);
          addSwitch(hw, { path: p('on'), label: 'ON', liveLabel: true });
          const body = el('div', 'ct-body'), L = el('div', 'ct-left'), R = el('div', 'ct-right'); body.append(L, R); box.append(body);
          addSegments(line(L, 'BY ITS'), { path: p('by'), options: [['sound', 'SOUND'], ['pattern', 'PATTERN'], ['steps', 'STEPS']] });
          line(L, 'LISTEN TO', menu(L, () => { const x = q(); return x.by === 'steps' ? (x.stepSrc === 'lane' ? 'l' + (x.lane | 0) : 'seq') : x.by === 'pattern' ? 'l' + (x.lane | 0) : x.src; },
            (v) => { const x = q(); if (x.by === 'sound') setPath(p('src'), v); else if (v === 'seq') setPath(p('stepSrc'), 'seq'); else { setPath(p('lane'), Number(v.slice(1))); if (x.by === 'steps') setPath(p('stepSrc'), 'lane'); } },
            () => { const x = q(), lanes = [0, 1, 2, 3, 4, 5, 6, 7].map((g) => ['l' + g, 'LFO ' + (g + 1) + (x.by === 'steps' ? ' · steps' : '')]); return x.by === 'sound' ? ENG : x.by === 'steps' ? [['seq', 'Step sequencer']].concat(lanes) : lanes; }));
          line(L, 'SHAPES', menu(L, () => q().tgt, (v) => setPath(p('tgt'), v), () => ENG.map(([v, t]) => [v, t + ' · level'])));
          addSegments(line(L, 'HEARD'), { path: p('heard'), options: [[true, 'KEY HEARD'], [false, 'KEY SILENT']] });
          const st = el('div', 'ct-steps'); L.append(st);
          addSegments(line(st, 'DEPTH'), { path: p('depthMode'), options: [['follow', 'FOLLOW STEPS'], ['set', 'SET']] });
          strips.push([k, strip(st, k)]);
          addSegments(line(st, 'LENGTH'), { path: p('slen'), options: [[0.5, '½ STEP'], [1, 'STEP'], [2, '× 2'], [4, '× 4']] });
          const mt = el('div', 'ct-meter'), mk = el('i'), mr = el('i'); const r1 = el('div', 'ct-m'), r2 = el('div', 'ct-m'); r1.append(mk); r2.append(mr);
          mt.append(el('span', '', 'KEY'), r1, el('span', '', 'RESULT'), r2); L.append(mt); meters.push([k, mk, mr]);
          const isSt = () => q().by === 'steps';
          editor(R, () => (isSt() ? p('stepShape') : p('curve')), () => (isSt() ? p('stepMode') : p('curveMode')),
            () => (isSt() ? 'STEP SHAPE · HOW MUCH, ACROSS ONE STEP' : 'RESPONSE · KEY STRENGTH → HOW MUCH'), () => (isSt() ? CT.STEP : [0, 0.25, 0.5, 0.75, 1]));
          knobs(R, [{ path: p('amt'), label: 'AMOUNT', min: -1, max: 1, def: 0, step: 0.01, format: (v) => (v > 0 ? '+' : '') + Math.round(v * 100) + '%' },
            { path: p('att'), label: 'ATTACK', min: 0.5, max: 500, def: 5, log: true, format: ms },
            { path: p('rel'), label: 'RELEASE', min: 10, max: 3000, def: 180, log: true, format: ms },
            { path: p('thr'), label: 'THRESHOLD', min: -60, max: 0, def: -30, step: 1, format: (v) => Math.round(v) + ' dB' }]);
          widgets.push({ path: P('s'), paint() { box.classList.toggle('ct-is-steps', isSt()); } });
          return box; };
        old.forEach((o, k) => { const n = slotUI(k); o.replaceWith(n); });
        // CROSSTALK DYNAMICS, with the deeper editor
        const card = el('section', 'panel fx-card fx-full ct-dyn ct9'), h = el('h3', '', 'CROSSTALK DYNAMICS'), hw = el('div', 'ct-h'); h.append(hw); card.append(h);
        addSwitch(hw, { path: P('dyn.on'), label: 'ON', liveLabel: true });
        const body = el('div', 'ct-dbody'), L = el('div', 'ct-left'), R = el('div', 'ct-right'); body.append(L, R); card.append(body);
        editor(L, P('dyn.shape'), P('dyn.shapeMode'), 'DUCK SHAPE · LEVEL ACROSS ONE HIT', CT.DUCK, true);
        const two = el('div', 'ct-two'); L.append(two);
        addSegments(line(two, 'MODE'), { path: P('dyn.mode'), options: [['duck', 'DUCK'], ['gate', 'GATE'], ['swell', 'SWELL']] });
        addSegments(line(two, 'CROSSTALK'), { path: P('dyn.follow'), options: [['1', '1'], ['2', '2'], ['b', 'BOTH']] });
        knobs(R, [{ path: P('dyn.range'), label: 'RANGE', min: -60, max: 0, def: -18, step: 1, format: (v) => Math.round(v) + ' dB' },
          { path: P('dyn.att'), label: 'ATTACK', min: 0.1, max: 200, def: 2, log: true, format: ms },
          { path: P('dyn.hold'), label: 'HOLD', min: 0, max: 500, def: 40, step: 1, format: ms },
          { path: P('dyn.rel'), label: 'RELEASE', min: 10, max: 3000, def: 220, log: true, format: ms }]);
        knobs(R, [{ path: P('dyn.look'), label: 'LOOKAHEAD', min: 0, max: 40, def: 0, step: 1, format: ms },
          { path: P('dyn.knee'), label: 'KNEE', min: 0, max: 24, def: 6, step: 1, format: (v) => (v < 4 ? 'hard' : v > 14 ? 'soft' : Math.round(v) + ' dB') },
          { path: P('dyn.mix'), label: 'MIX', min: 0, max: 1, def: 1, step: 0.01, format: (v) => Math.round(v * 100) + '%' }]);
        addSegments(line(R, 'SYNC'), { path: P('dyn.sync'), options: [['1/16', '1/16'], ['1/8', '1/8'], ['1/4', '1/4'], ['1/2', '1/2'], ['1/1', '1 BAR']] });
        card.append(el('p', 'ct-note', "One engine's rhythm shaping another's level: the good kind of crosstalk ;)"));
        oldDyn.replaceWith(card);
        const pg = document.querySelector('.page-mod'), sum = pg && pg.querySelector('.mx-sum'), nm = (v) => (ENG.find((e) => e[0] === v) || [v, v])[1];
        if (sum) widgets.push({ path: P('s'), paint() { const sp = sum.querySelector('.ct-sum'); if (!sp) return; const X = getPath('crosstalk.s') || [];
          const t = X.map((q, i) => (q && q.on ? 'Crosstalk ' + (i + 1) + ': ' + (q.by === 'steps' ? (q.stepSrc === 'lane' ? 'LFO ' + ((q.lane | 0) + 1) + ' steps' : 'step sequencer') : q.by === 'pattern' ? 'LFO ' + ((q.lane | 0) + 1) + ' pattern' : nm(q.src)) + ' → ' + nm(q.tgt) + ' level ' + (q.amt > 0 ? '+' : '') + Math.round((q.amt || 0) * 100) + '%' : '')).filter(Boolean).join(' · ');
          sp.textContent = t ? ' · ' + t : ''; } });
        const tick = () => { if (pg && pg.classList.contains('on')) { const m = CT.meter() || {};
            meters.forEach(([k, a, b]) => { a.style.width = Math.round(((m.k || [])[k] || 0) * 100) + '%'; b.style.width = Math.round(Math.min(1, Math.max(0, (m.r || [])[k] == null ? 1 : m.r[k])) * 100) + '%'; });
            strips.forEach(([k, s]) => { const ix = (m.i || [])[k]; s.cells.forEach(([c], i) => c.classList.toggle('ct-now', i === ix)); }); }
          requestAnimationFrame(tick); };
        requestAnimationFrame(tick);
        paintAll();
      }, 150); }
"""
at("ln.style.display = ln.__src.style.display; }) });\n        }\n      });\n/*}F*/", B(UI))

CSS = (
  ".ct9 .ct-steps{display:none;flex-direction:column;gap:6px}.ct9.ct-is-steps .ct-steps{display:flex}"
  ".ct-strip{display:grid;grid-template-columns:repeat(16,minmax(0,1fr));gap:3px;height:44px;touch-action:none}"
  ".ct-cell{position:relative;border:1px solid rgba(255,255,255,.1);border-radius:3px;background:rgba(0,0,0,.25);display:flex;align-items:flex-end;overflow:hidden}"
  ".ct-cell>i{display:block;width:100%;background:var(--accent,#e0a43a);opacity:.85}.ct-cell.ct-off>i{opacity:0}.ct-cell.ct-off{border-style:dashed}.ct-cell.ct-none{opacity:.25}"
  ".ct-cell.ct-now{border-color:#e2624a;box-shadow:0 0 0 1px #e2624a inset}.ct-strip.ct-set{cursor:ns-resize}"
  ".ct-ed{display:flex;flex-direction:column;gap:5px}.ct-tools{display:flex;gap:4px;flex-wrap:wrap;align-items:center}"
  ".ct-tseg{display:flex;gap:2px}.ct-tseg>button,.ct-tb{height:22px;padding:0 7px;font-size:9px;letter-spacing:.1em}"
  ".ct-tb.on{background:var(--accent,#e0a43a);color:#2b1c00;border-color:var(--accent,#e0a43a)}"
  ".ct-curve.ct-tall{height:150px}.ct-dyn.ct9 .ct-curve{height:150px}"
)
at(".orb-cards{display:grid;", B(CSS), cut=0)

if strip(src) != orig: sys.exit('CHECK FAILED: trial 109 without its C9 blocks differs from trial 108')
out = D / 'mosaic-formula-trial-109.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/') + src.count('<!--F{--><!--' + TAG + '-->'), 'C9 blocks; without them: identical to trial 108')
