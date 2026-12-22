"""Trial 106 = trial 105 + (tag CT): CROSSTALK, one engine's rhythm shaping another (engine modulation).
ENGINE
- Every engine (Mosaic, Wavetable, Formula, Resonant) already reaches the bus through its ORB gain (MosaicORB.tap). Crosstalk
  adds, per engine, a delay (for lookahead) and a gain after it, and listens to each engine before its own gain.
- A small worklet (mosaic-crosstalk) follows the keys and writes each engine's gain, sample by sample:
  key = an engine's SOUND (peak follower, in dB above THRESHOLD) or a PATTERN (LFO lane 1-8 value, sent from the synth
  worklet on a 4th output), then the drawn RESPONSE curve, ATTACK / RELEASE smoothing, and AMOUNT
  (below 0 the target ducks, above 0 it follows the key, 0 = no effect). KEY SILENT mutes the key engine itself.
- CROSSTALK DYNAMICS (FX page): for the slots it follows, each key hit plays a drawn DUCK SHAPE over SYNC length;
  MODE duck / gate / swell, RANGE, ATTACK, HOLD, RELEASE, LOOKAHEAD (delays the target engine), KNEE (hit sensitivity), MIX.
- All off by default; a preset without crosstalk stays as it was.
PAGES
- MOD: two sides, MOD MATRIX 1 (LFO 1, rows 1-4, CROSSTALK 1) and MOD MATRIX 2 (LFO 2, rows 5-8, CROSSTALK 2), each scrolling
  in its own panel; QUICK ROUTES, WHAT'S MOVING and EXTRA MODULATION stay fixed underneath.
- FX: a DYNAMICS row with the CROSSTALK DYNAMICS panel.
Removing the CT blocks gives trial 105 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-105.html').read_text(encoding='utf-8')
orig = src
TAG = 'CT'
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

# ---- 1. synth worklet (inside its source string: one line, single quotes only): pattern keys on a 4th output
W1 = " { const X = state.crosstalk; if (X && X.s) for (let k = 0; k < 2; k++) { const q = X.s[k]; if (q && q.on && q.by === 'pattern') { const g = q.lane | 0; if (g >= 0 && g < 8) f0l.push(g, 12 + k, 1); } } }"
at("} } this.f0L = f0l;", B(W1), cut=4)
at("this.f0O = new Float64Array(12);/*}F*/", B(" this.f0O = new Float64Array(14);"))
at("o2[7][i] = gq > 0 ? 0 : gq < -1 ? -1 : gq; } }/*}F*/", B(" { const o3 = outputs[3]; if (o3 && o3.length >= 2) { o3[0][i] = f0o[12]; o3[1][i] = f0o[13]; } }"))
# the f0 loop only runs when some lane is routed; crosstalk pattern routes count (they are in f0l)
for a in ["/*F{*//*EL*/, numberOfOutputs: 3, outputChannelCount: [2, 4, 8]/*}F*/"]:
    at(a, B(", numberOfOutputs: 4, outputChannelCount: [2, 4, 8, 2]"))
at("/*F{*//*OR*/ if (window.MosaicORB) window.MosaicORB.tap('m', node, this.gate);/*}F*/", B(" if (window.MosaicCT) window.MosaicCT.pattern(node);"))
at("if (s.lfoB) o.lfoB = s.lfoB;", B(" if (s.crosstalk) o.crosstalk = s.crosstalk; if (window.MosaicCT) window.MosaicCT.set(s);"))
G = " if (path.startsWith('crosstalk.') && window.MosaicCT && !(state.crosstalk && state.crosstalk.s && state.crosstalk.dyn)) state.crosstalk = window.MosaicCT.sane(state.crosstalk);"
at("function setPath(path, value) {", B(G))
at("function getPath(path) {", B(G))

# ---- 2. the crosstalk core (after the ORB controller, so MosaicORB.tap exists to wrap)
CORE = r"""<script id="crosstalk-core">
/* CROSSTALK (trial 106): one engine's sound or pattern shapes another engine's level. */
(function () {
  const KEYS = ['m', 'w', 'f', 'e'];
  const SHAPE = [0, 0.06, 0.22, 0.42, 0.62, 0.8, 0.92, 0.98, 1];
  const slot = () => ({ on: false, by: 'sound', src: 'e', lane: 4, tgt: 'm', amt: 0, att: 5, rel: 180, thr: -30, heard: true, curve: [0, 0.25, 0.5, 0.75, 1] });
  const dyn = () => ({ on: false, mode: 'duck', follow: '1', range: -18, att: 2, hold: 40, rel: 220, look: 0, knee: 6, sync: '1/8', mix: 1, shape: SHAPE.slice() });
  function sane(x) {
    const o = { s: [0, 1].map((k) => Object.assign(slot(), (x && x.s && x.s[k]) || {})), dyn: Object.assign(dyn(), (x && x.dyn) || {}) };
    o.s.forEach((q) => { if (!Array.isArray(q.curve) || q.curve.length !== 5) q.curve = [0, 0.25, 0.5, 0.75, 1]; });
    if (!Array.isArray(o.dyn.shape) || o.dyn.shape.length !== 9) o.dyn.shape = SHAPE.slice();
    return o;
  }
  const PROC = `
class MosaicCrosstalk extends AudioWorkletProcessor {
  constructor() { super(); this.x = null; this.bpm = 120; this.pk = new Float64Array(2); this.y = new Float64Array(2); this.ht = new Float64Array([1e9, 1e9]);
    this.arm = [1, 1]; this.cur = new Float64Array([1, 1]); this.hc = new Float64Array(2); this.mk = [0, 0]; this.mr = [1, 1]; this.mb = 0;
    this.port.onmessage = (e) => { const d = e.data; if (d && d.type === 'p') { this.x = d.x; this.bpm = d.bpm || 120; } }; }
  process(inputs, outputs) {
    const n = outputs[0] && outputs[0][0] ? outputs[0][0].length : 128, X = this.x, sr = sampleRate;
    const go = [0, 1, 2, 3].map((k) => outputs[k] && outputs[k][0]);
    if (!X || !X.s || !(X.s[0].on || X.s[1].on)) { for (const g of go) if (g) g.fill(0); return true; }
    const Dy = X.dyn || {}, dOn = !!Dy.on, K = ['m', 'w', 'f', 'e'];
    const co = (ms) => 1 - Math.exp(-1 / (Math.max(0.05, ms) * 0.001 * sr));
    const pa = co(1), pr = co(30);
    const P = X.s.map((q, k) => ({ q, on: !!q.on, pat: q.by === 'pattern', si: K.indexOf(q.src), ti: K.indexOf(q.tgt), ln: k,
      a: Math.max(-1, Math.min(1, +q.amt || 0)), ac: co(+q.att || 5), rc: co(+q.rel || 180), thr: Math.min(-1, +q.thr || -30), heard: q.heard !== false,
      cv: q.curve, fd: dOn && (Dy.follow === 'b' || Dy.follow === String(k + 1)) }));
    const BEAT = { '1/16': 0.25, '1/8': 0.5, '1/4': 1, '1/2': 2, '1/1': 4 };
    const win = Math.max(0.01, (BEAT[Dy.sync] || 0.5) * 60 / (this.bpm || 120)), sh = Dy.shape || [1, 1, 1, 1, 1, 1, 1, 1, 1];
    const range = Math.max(-60, Math.min(0, +Dy.range || -18)), mode = Dy.mode || 'duck', mix = Math.max(0, Math.min(1, Dy.mix == null ? 1 : +Dy.mix));
    const dA = co(+Dy.att || 2), dR = co(+Dy.rel || 220), holdS = Math.max(0, +Dy.hold || 0) * 0.001 * sr;
    const knee = Math.max(0, Math.min(24, +Dy.knee || 6)), hOn = 0.02 + knee / 120, hOff = hOn * 0.5;
    const g = new Float64Array(4);
    for (let i = 0; i < n; i++) {
      g[0] = g[1] = g[2] = g[3] = 1;
      for (let k = 0; k < 2; k++) { const s = P[k]; if (!s.on || s.ti < 0) continue;
        let x = 0;
        if (s.pat) { const ch = inputs[4] && inputs[4][k]; const v = ch ? ch[i] : 0; const tn = Math.max(0, Math.min(0.98, (s.thr + 60) / 60)); x = (v - tn) / (1 - tn); }
        else { const inp = inputs[s.si]; let a = 0; if (inp && inp.length) { const l = inp[0] ? Math.abs(inp[0][i]) : 0, r = inp[1] ? Math.abs(inp[1][i]) : l; a = l > r ? l : r; }
          const p = this.pk[k]; this.pk[k] = a > p ? p + (a - p) * pa : p + (a - p) * pr;
          const db = 20 * Math.log10(this.pk[k] + 1e-9), span = Math.max(6, -s.thr); x = (db - s.thr) / span; }
        x = x < 0 ? 0 : x > 1 ? 1 : x;
        let gk = 1;
        if (s.fd) {
          if (this.arm[k] && x > hOn) { this.ht[k] = 0; this.arm[k] = 0; } else if (x < hOff) this.arm[k] = 1;
          const t = this.ht[k] / win; this.ht[k] += 1 / sr;
          let gs = 1; if (t < 1) { const f = t * 8, j = Math.floor(f), u = f - j; gs = sh[j] + (sh[Math.min(8, j + 1)] - sh[j]) * u; }
          const e = 1 - Math.max(0, Math.min(1, gs));
          const tg = mode === 'gate' ? Math.pow(10, range * (1 - e) / 20) : mode === 'swell' ? Math.pow(10, Math.min(6, -range) * e / 20) : Math.pow(10, range * e / 20);
          const c = this.cur[k];
          if (tg < c) { this.cur[k] = c + (tg - c) * dA; this.hc[k] = holdS; } else if (this.hc[k] > 0) this.hc[k]--; else this.cur[k] = c + (tg - c) * dR;
          gk = 1 + mix * (this.cur[k] - 1);
        } else {
          const f = x * 4, j = Math.min(3, Math.floor(f)), u = f - j, yr = s.cv[j] + (s.cv[j + 1] - s.cv[j]) * u;
          const y = this.y[k]; this.y[k] = y + (yr - y) * (yr > y ? s.ac : s.rc);
          gk = s.a < 0 ? 1 + s.a * this.y[k] : (1 - s.a) + s.a * this.y[k];
        }
        g[s.ti] *= gk;
        if (!s.heard && !s.pat && s.si >= 0) g[s.si] = 0;
        if (x > this.mk[k]) this.mk[k] = x; if (gk < this.mr[k]) this.mr[k] = gk;
      }
      for (let k = 0; k < 4; k++) if (go[k]) go[k][i] = g[k] - 1;
    }
    if (++this.mb >= 8) { this.mb = 0; this.port.postMessage({ k: this.mk.slice(), r: this.mr.slice() }); this.mk = [0, 0]; this.mr = [1, 1]; }
    return true;
  }
}
registerProcessor('mosaic-crosstalk', MosaicCrosstalk);
`;
  let ctx = null, node = null, starting = null, synth = null, last = null, meter = { k: [0, 0], r: [1, 1] };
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
    // lookahead: the engines CROSSTALK DYNAMICS shapes play a little late, so the duck can start before the hit
    const look = x.dyn.on ? Math.max(0, Math.min(40, +x.dyn.look || 0)) / 1000 : 0;
    KEYS.forEach((k) => { const n = N[k]; if (!n) return; const use = look && x.s.some((q, i) => q.on && q.tgt === k && (x.dyn.follow === 'b' || x.dyn.follow === String(i + 1)));
      try { n.d.delayTime.setTargetAtTime(use ? look : 0, n.c.currentTime, 0.02); } catch (e) { n.d.delayTime.value = use ? look : 0; } });
  }
  function ensure(c) {
    if (!c || !c.audioWorklet || (ctx === c && (node || starting))) return;
    ctx = c;
    const blob = URL.createObjectURL(new Blob([PROC], { type: 'text/javascript' })), data = 'data:text/javascript;base64,' + btoa(PROC);
    starting = c.audioWorklet.addModule(blob).catch(() => c.audioWorklet.addModule(data)).then(() => {
      node = new AudioWorkletNode(c, 'mosaic-crosstalk', { numberOfInputs: 5, numberOfOutputs: 4, outputChannelCount: [1, 1, 1, 1], channelCount: 2, channelCountMode: 'explicit', channelInterpretation: 'discrete' });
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
    sane, KEYS,
    set(s) { last = s; post(); },
    pattern(sn) { synth = sn; if (node && sn.context === ctx) try { sn.connect(node, 3, 4); } catch (e) { /* no pattern output */ } },
    meter: () => meter,
    ready: () => !!node,
    proc: PROC
  };
})();
</script>"""
at("window.MosaicORB = O;\n})();\n</script><!--}F-->", H(CORE))

# ---- 3. pages (inside the page builder's scope: el, addKnob, addSwitch, addSegments, widgets, getPath, setPath, schedule, paintAll)
UI = r"""
      queueMicrotask(() => { /* trial 106: CROSSTALK on the MOD page (two sides) and the FX page (CROSSTALK DYNAMICS) */
        if (!window.MosaicCT) return;
        const ENG = [['m', 'Mosaic'], ['w', 'Wavetable'], ['f', 'Formula'], ['e', 'Resonant']];
        const LANES = [0, 1, 2, 3, 4, 5, 6, 7].map((g) => [g, 'LFO ' + (g + 1)]);
        const P = (s) => 'crosstalk.' + s;
        const touch = () => { schedule(); paintAll(); };
        const sel = (parent, path, list) => { const s = el('select', 'slim ct-sel'); parent.append(s); let shown = '';
          const fill = () => { const L = list(), key = L.map((o) => o[0]).join(); if (key === shown) return; shown = key; s.innerHTML = ''; L.forEach(([v, t]) => { const o = el('option', '', t); o.value = String(v); s.append(o); }); };
          s.addEventListener('change', () => { const p = path(), cur = getPath(p); setPath(p, typeof cur === 'number' ? Number(s.value) : s.value); touch(); });
          widgets.push({ path: P('s'), paint() { fill(); s.value = String(getPath(path())); } }); fill(); return s; };
        const line = (parent, label, ...kids) => { const r = el('div', 'ct-line'); r.append(el('span', 'ct-lab', label)); const c = el('div', 'ct-ctl'); kids.forEach((k) => c.append(k)); r.append(c); parent.append(r); return c; };
        // a drawn curve: points at equal steps across, each dragged up or down
        const curve = (parent, path, label, top) => { const NS = 'http://www.w3.org/2000/svg', box = el('div', 'ct-curve'), sv = document.createElementNS(NS, 'svg');
          sv.setAttribute('viewBox', '0 0 300 120'); sv.setAttribute('preserveAspectRatio', 'none'); box.append(sv, el('span', 'ct-clab', label)); parent.append(box);
          const grid = document.createElementNS(NS, 'path'); grid.setAttribute('d', 'M0 60 H300 M75 0 V120 M150 0 V120 M225 0 V120'); grid.setAttribute('class', 'ct-grid'); sv.append(grid);
          const ln = document.createElementNS(NS, 'polyline'); ln.setAttribute('class', 'ct-pl'); sv.append(ln); const dots = [];
          const pts = () => getPath(path) || []; const X = (i, n) => 6 + i * 288 / (n - 1), Y = (v) => 114 - v * 108;
          const paint = () => { const a = pts(); while (dots.length < a.length) { const c = document.createElementNS(NS, 'circle'); c.setAttribute('r', '4.5'); c.setAttribute('class', 'ct-dot'); sv.append(c); dots.push(c); }
            ln.setAttribute('points', a.map((v, i) => X(i, a.length) + ',' + Y(v)).join(' ')); a.forEach((v, i) => { dots[i].setAttribute('cx', X(i, a.length)); dots[i].setAttribute('cy', Y(v)); }); };
          let dragI = -1;
          const at = (ev) => { const r = sv.getBoundingClientRect(); return [(ev.clientX - r.left) / r.width * 300, (ev.clientY - r.top) / r.height * 120]; };
          const move = (ev) => { if (dragI < 0) return; const a = pts().slice(), [, y] = at(ev); a[dragI] = Math.round(Math.max(0, Math.min(1, (114 - y) / 108)) * 100) / 100; setPath(path, a); touch(); };
          sv.addEventListener('pointerdown', (ev) => { const a = pts(); if (!a.length) return; const [x] = at(ev); let b = 0, bd = 1e9; a.forEach((v, i) => { const d = Math.abs(X(i, a.length) - x); if (d < bd) { bd = d; b = i; } }); dragI = b; sv.setPointerCapture(ev.pointerId); move(ev); });
          sv.addEventListener('pointermove', move); sv.addEventListener('pointerup', () => { dragI = -1; });
          widgets.push({ path, paint }); paint(); return box; };
        const knobs = (parent, list) => { const k = el('div', 'knobs ct-knobs'); list.forEach((s) => addKnob(k, s)); parent.append(k); return k; };
        const ms = (v) => (v >= 1000 ? (v / 1000).toFixed(2) + ' s' : Math.round(v) + ' ms');
        const meters = [];
        // ---- one CROSSTALK slot
        const slotUI = (k) => { const p = (s) => P('s.' + k + '.' + s), box = el('section', 'panel ct-slot'), h = el('h3', '', 'CROSSTALK ' + (k + 1)), hw = el('div', 'ct-h'); h.append(hw); box.append(h);
          addSwitch(hw, { path: p('on'), label: 'ON', liveLabel: true });
          const body = el('div', 'ct-body'), L = el('div', 'ct-left'), R = el('div', 'ct-right'); body.append(L, R); box.append(body);
          line(L, 'LISTEN TO', sel(L, () => (getPath(p('by')) === 'pattern' ? p('lane') : p('src')), () => (getPath(p('by')) === 'pattern' ? LANES : ENG)));
          addSegments(line(L, 'BY ITS'), { path: p('by'), options: [['sound', 'SOUND'], ['pattern', 'PATTERN']] });
          line(L, 'SHAPES', sel(L, () => p('tgt'), () => ENG.map(([v, t]) => [v, t + ' · level'])));
          addSegments(line(L, 'HEARD'), { path: p('heard'), options: [[true, 'KEY HEARD'], [false, 'KEY SILENT']] });
          const mt = el('div', 'ct-meter'), mk = el('i'), mr = el('i'); const r1 = el('div', 'ct-m'), r2 = el('div', 'ct-m'); r1.append(mk); r2.append(mr);
          mt.append(el('span', '', 'KEY'), r1, el('span', '', 'RESULT'), r2); L.append(mt); meters.push([k, mk, mr]);
          curve(R, p('curve'), 'RESPONSE · DRAW');
          knobs(R, [{ path: p('amt'), label: 'AMOUNT', min: -1, max: 1, def: 0, step: 0.01, format: (v) => (v > 0 ? '+' : '') + Math.round(v * 100) + '%' },
            { path: p('att'), label: 'ATTACK', min: 0.5, max: 500, def: 5, log: true, format: ms },
            { path: p('rel'), label: 'RELEASE', min: 10, max: 3000, def: 180, log: true, format: ms },
            { path: p('thr'), label: 'THRESHOLD', min: -60, max: 0, def: -30, step: 1, format: (v) => Math.round(v) + ' dB' }]);
          return box; };
        // ---- MOD page: two sides
        const pg = document.querySelector('.page-mod');
        const modSides = (tries) => { /* the MOD page tidies its matrix a moment after it is built: wait for it */
          const head = pg && pg.querySelector('.mod-head'), mx = pg && pg.querySelector('.matrix');
          const lf = head ? [...head.querySelectorAll(':scope > .oh-lfo')] : [], cols = mx ? [...mx.querySelectorAll('.mx-cols > .mx-col')] : [];
          if (!(lf.length === 2 && cols.length === 2)) { if (tries < 100) setTimeout(() => modSides(tries + 1), 100); return; }
          const sides = el('div', 'ct-sides'); pg.insertBefore(sides, head);
          [0, 1].forEach((i) => { const sd = el('section', 'panel ct-side'); sd.append(el('h3', 'ct-sh', 'MOD MATRIX ' + (i + 1)), lf[i], cols[i], slotUI(i)); sides.append(sd); });
          head.remove(); const mc = mx.querySelector('.mx-cols'); if (mc) mc.remove(); pg.classList.add('ct-mod'); paintAll();
          const sum = mx.querySelector('.mx-sum'), nm = (v) => (ENG.find((e) => e[0] === v) || [v, v])[1];
          if (sum) widgets.push({ path: P('s'), paint() { let sp = sum.querySelector('.ct-sum'); const X = getPath('crosstalk.s') || [];
            const t = X.map((q, i) => (q && q.on ? 'Crosstalk ' + (i + 1) + ': ' + (q.by === 'pattern' ? 'LFO ' + ((q.lane | 0) + 1) + ' pattern' : nm(q.src)) + ' → ' + nm(q.tgt) + ' level ' + (q.amt > 0 ? '+' : '') + Math.round((q.amt || 0) * 100) + '%' : '')).filter(Boolean).join(' · ');
            if (!t) { if (sp) sp.remove(); return; } if (!sp) { sp = el('span', 'ct-sum'); sum.append(sp); } sp.textContent = ' · ' + t; } });
        };
        if (pg) modSides(0);
        // ---- FX page: DYNAMICS
        const fx = document.querySelector('.page-fx'), grp = fx && fx.querySelector('.fx-group');
        if (fx && grp) {
          const g = grp.cloneNode(true); g.textContent = 'DYNAMICS'; const sect = el('div', 'fx-sect ct-sect');
          const card = el('section', 'panel fx-card fx-full ct-dyn'), h = el('h3', '', 'CROSSTALK DYNAMICS'), hw = el('div', 'ct-h'); h.append(hw); card.append(h);
          addSwitch(hw, { path: P('dyn.on'), label: 'ON', liveLabel: true });
          const body = el('div', 'ct-dbody'), L = el('div', 'ct-left'), R = el('div', 'ct-right'); body.append(L, R); card.append(body);
          curve(L, P('dyn.shape'), 'DUCK SHAPE · DRAW · ONE KEY HIT');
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
          sect.append(card); fx.append(g, sect);
        }
        // meters: key and result, while the MOD page shows
        const tick = () => { if (pg && pg.classList.contains('on')) { const m = window.MosaicCT.meter() || {}; meters.forEach(([k, a, b]) => { a.style.width = Math.round(((m.k || [])[k] || 0) * 100) + '%'; b.style.width = Math.round(Math.min(1, Math.max(0, (m.r || [])[k] == null ? 1 : m.r[k])) * 100) + '%'; }); } requestAnimationFrame(tick); };
        requestAnimationFrame(tick);
        paintAll();
      });
"""
at("ln.style.display = ln.__src.style.display; }) });\n        }\n      });\n/*}F*/", B(UI))

CSS = (
  # MOD page: two sides that scroll in place, the rest fixed underneath
  ".page-mod.ct-mod.on{display:flex!important;flex-direction:column;gap:8px;overflow:hidden!important}"
  ".page-mod.ct-mod>.ct-sides{flex:1 1 0;min-height:0;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:8px}"
  ".page-mod.ct-mod>.matrix{flex:0 0 auto;margin:0!important}"
  ".page-mod .ct-side{min-height:0;overflow-y:auto;display:flex;flex-direction:column;gap:8px;scrollbar-width:thin}"
  ".page-mod .ct-side>.oh-lfo{border:0!important;background:none!important;padding:0!important;margin:0!important;box-shadow:none!important;flex:0 0 auto;display:grid!important;grid-template-columns:64px minmax(0,1fr) auto;align-items:center;gap:12px;height:auto!important;min-height:0!important}"
  ".page-mod .ct-side>.oh-lfo>*{margin:0!important;min-width:0;grid-row:1;grid-column:2}.page-mod .ct-side>.oh-lfo>h3{grid-column:1}.page-mod .ct-side>.oh-lfo>.oh-info{grid-column:3}.page-mod .ct-side>.oh-lfo>canvas,.page-mod .ct-side>.oh-lfo>svg{height:44px!important;width:100%!important}"
  ".page-mod .ct-side>.mx-col{flex:0 0 auto;width:auto!important}"
  ".page-mod .ct-side>.ct-sh{margin:0}"
  ".ct-slot{flex:0 0 auto;margin:0!important;border-left:0!important;border-right:0!important;border-bottom:0!important;border-radius:0!important;background:none!important;padding:10px 12px 2px!important}"
  ".ct-slot>h3,.ct-dyn>h3{display:flex;justify-content:space-between;align-items:center;min-height:26px}"
  ".ct-h{display:flex;gap:5px}.ct-h>.switch{min-width:64px}"
  ".ct-body{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:14px;align-items:start}"
  ".ct-left,.ct-right{display:flex;flex-direction:column;gap:8px;min-width:0}"
  ".ct-line{display:grid;grid-template-columns:78px minmax(0,1fr);gap:8px;align-items:center}"
  ".ct-lab{font-size:10px;letter-spacing:.14em;color:var(--muted,#8d8f94)}"
  ".ct-ctl{display:flex;gap:4px;min-width:0}.ct-ctl>*{flex:1 1 0;min-width:0}.ct-ctl>.segs{display:flex;gap:3px}.ct-ctl>.segs>button{flex:1 1 0;min-width:0}"
  ".ct-sel{width:100%;height:26px}"
  ".ct-meter{display:grid;grid-template-columns:52px 1fr;gap:5px 8px;align-items:center;font-size:10px;letter-spacing:.14em;color:var(--muted,#8d8f94)}"
  ".ct-m{height:6px;border-radius:3px;background:rgba(255,255,255,.06);overflow:hidden}.ct-m>i{display:block;height:6px;width:0;border-radius:3px;background:#e2624a;transition:width .06s linear}"
  ".ct-meter>.ct-m:last-child>i{background:var(--accent,#e0a43a)}"
  ".ct-curve{position:relative;height:118px;border:1px solid rgba(255,255,255,.07);border-radius:4px;background:rgba(0,0,0,.25);touch-action:none;cursor:ns-resize}"
  ".ct-curve>svg{position:absolute;inset:0;width:100%;height:100%}.ct-clab{position:absolute;left:8px;top:5px;font-size:9px;letter-spacing:.14em;color:#6d7076;pointer-events:none}"
  ".ct-grid{stroke:rgba(255,255,255,.05);fill:none}.ct-pl{fill:none;stroke:var(--accent,#e0a43a);stroke-width:2.5;vector-effect:non-scaling-stroke}.ct-dot{fill:var(--accent,#e0a43a)}"
  ".page-mod .mx-sum .ct-sum{font-size:13px;letter-spacing:0;color:inherit;text-transform:none}"
  ".ct-knobs{display:flex!important;justify-content:space-around;flex-wrap:nowrap;gap:4px}"
  # FX page: CROSSTALK DYNAMICS
  ".ct-dbody{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:18px;align-items:start}"
  ".ct-dyn .ct-curve{height:150px}.ct-two{display:grid;grid-template-columns:1fr 1fr;gap:12px}"
  ".ct-note{margin:8px 0 0;padding-top:8px;border-top:1px solid rgba(255,255,255,.06);font-size:12px;color:var(--muted,#8d8f94)}"
)
at(".orb-cards{display:grid;", B(CSS), cut=0)

if strip(src) != orig: sys.exit('CHECK FAILED: trial 106 without its CT blocks differs from trial 105')
out = D / 'mosaic-formula-trial-106.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/') + src.count('<!--F{--><!--' + TAG + '-->'), 'CT blocks; without them: identical to trial 105')
