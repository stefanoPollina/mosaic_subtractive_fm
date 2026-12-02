/* fourier-module.js — Fourier harmonic editor for Continuum Mosaic's WAVE page.
 *
 * Loaded by index.html before the wavetable core. Three parts:
 *   1. Sound: the "fourier" wavetable engine (16 H-slots, each with its own waveform, level and phase;
 *      frame A morphs to frame B along WAVE's scan), the recipe and shape tables, and their WT presets.
 *      index.html calls FourierModule.engine() and FourierModule.tables() from small marked hooks.
 *   2. Editor: one screen inside WAVE's visual window — layered scope, 16 slot columns,
 *      Table A / Table B + morph + LFO, and the F0 row with an audition oscillator.
 *   3. API: lockPhases('zero'|'grid'), getTelemetry(), setFundamental(hz), LFOModulator.
 */
(function (root) {
'use strict';

const N = 16, WS = ['sine', 'tri', 'square', 'saw'], WN = { sine: 'SIN', tri: 'TRI', square: 'SQR', saw: 'SAW' };
const LETTERS = 'ABCDEFGH', MAXF = 8, TAU = Math.PI * 2;

/* ---------- 1. sound ---------- */

// Fourier series of each slot waveform: k-th partial → [amplitude, phase offset]
function shapeC(s, k) {
  if (s === 'square') return k % 2 ? [1 / k, 0] : null;
  if (s === 'saw') return [1 / k, 0];
  if (s === 'tri') return k % 2 ? [1 / (k * k), ((k - 1) / 2) % 2 ? Math.PI : 0] : null;
  return k === 1 ? [1, 0] : null;
}
// complex spectrum of one frame (slot n at harmonic n·k, phase k·P): [re[], im[]] up to harmonic M
function expC(f, M, only) {
  const re = new Float64Array(M + 1), im = new Float64Array(M + 1), a = (f && f.a) || [], p = (f && f.p) || [], w = (f && f.w) || [];
  for (let n = 1; n <= a.length; n++) {
    if (only && n !== only) continue;
    const A = +a[n - 1] || 0; if (!A) continue;
    const P = +p[n - 1] || 0, sh = w[n - 1] || 'sine';
    for (let k = 1; n * k <= M; k++) {
      if (sh === 'sine' && k > 1) break;
      const c = shapeC(sh, k); if (!c) continue;
      const q = k * P + c[1], h = n * k;
      re[h] += A * c[0] * Math.cos(q); im[h] += A * c[0] * Math.sin(q);
    }
  }
  return [re, im];
}
function lerpC(x, y, t) {
  const M = x[0].length - 1, re = new Float64Array(M + 1), im = new Float64Array(M + 1);
  for (let h = 1; h <= M; h++) { re[h] = x[0][h] + (y[0][h] - x[0][h]) * t; im[h] = x[1][h] + (y[1][h] - x[1][h]) * t; }
  return [re, im];
}
// frame index and blend for a morph position 0..1 across K frames
function framePos(K, m) { const x = Math.max(0, Math.min(1, m)) * (K - 1), i = Math.min(K - 2, Math.max(0, Math.floor(x))); return { i, t: K > 1 ? x - i : 0 }; }

// the wavetable engine: A↔B crossfade of the compiled real/imag arrays
function engine(E, fromHarmonics) {
  E.fourier = (p, m) => {
    const F = (p && p.F && p.F.length) ? p.F : [(p && p.A) || {}, (p && p.B) || {}], K = F.length, M = 256;
    const { i, t } = framePos(K, m), ea = expC(F[i], M), eb = expC(F[Math.min(K - 1, i + 1)], M);
    const A = new Float64Array(M + 2), P = new Float64Array(M + 2); let any = false;
    for (let h = 1; h <= M; h++) {
      const re = ea[0][h] + (eb[0][h] - ea[0][h]) * t, im = ea[1][h] + (eb[1][h] - ea[1][h]) * t;
      A[h] = Math.hypot(re, im); P[h] = Math.atan2(im, re); if (A[h]) any = true;
    }
    if (!any) A[1] = 1e-9;
    return fromHarmonics(A, P);
  };
}

// recipes: [name, [[slot, waveform, level, phase°], …]]
const RECIPES = {
  'sub-saw':       ['Sub-Reinforced Saw',          [[1, 'sine', 1, 0], [2, 'saw', .65, 0], [3, 'saw', .30, 180]]],
  'acid-hollow':   ['Hollow Acid Square',          [[1, 'square', 1, 0], [2, 'tri', .45, 90], [4, 'square', .25, 180]]],
  'pwm-dual':      ['PWM-Style Dual Pulse',        [[1, 'saw', 1, 0], [2, 'saw', .85, 135]]],
  'glass-bell':    ['FM Glass Bell',               [[1, 'sine', 1, 0], [3, 'tri', .55, 45], [7, 'sine', .40, 180]]],
  'rhodes-tine':   ['Electric Tine (Rhodes)',      [[1, 'sine', 1, 0], [2, 'sine', .40, 0], [7, 'tri', .22, 90]]],
  'gamelan':       ['Gamelan / Gong',              [[1, 'tri', .90, 0], [5, 'square', .45, 60], [8, 'saw', .30, 210]]],
  'hammond-organ': ['Hammond Drawbar (888000008)', [[1, 'sine', 1, 0], [2, 'sine', 1, 0], [3, 'sine', 1, 0], [8, 'sine', .85, 0]]],
  'vocal-aah':     ['Vocal “Aah” Formant', [[1, 'saw', .85, 0], [4, 'tri', .70, 0], [6, 'sine', .50, 180]]],
};
// table ids kept from the trials, so saved patches still find their table
const RECIPE_ID = { 'hammond-organ': 'FOURIER-HAMMOND' };
// spectral shapes over the 16 sine slots: n → [level, phase]
const SHAPES = {
  sine:     ['Sine',            n => [n === 1 ? 1 : 0, 0]],
  square:   ['Square',          n => [n % 2 ? 1 / n : 0, 0]],
  sawtooth: ['Saw',             n => [1 / n, 0]],
  triangle: ['Triangle',        n => [n % 2 ? 1 / (n * n) : 0, ((n - 1) / 2) % 2 === 1 ? Math.PI : 0]],
  organ:    ['Organ',           n => [[1, 2, 3, 4, 6, 8].includes(n) ? .8 / Math.sqrt(n) : 0, 0]],
  pulse:    ['Pulse 25%',       n => { const v = Math.sin(n * Math.PI * .25) / n / Math.sin(Math.PI * .25); return [Math.abs(v), v < 0 ? Math.PI : 0]; }],
  even:     ['Even Harmonics',  n => [n === 1 ? 1 : (n % 2 ? 0 : 1 / n), 0]],
  brass:    ['Brass',           n => [Math.pow(n, -.6), 0]],
  reed:     ['Reed',            n => [n % 2 ? 1 / n : .25 / n, 0]],
  vowel:    ['Vowel Formant',   n => [Math.min(1, .55 * Math.exp(-Math.pow(n - 1, 2)) + Math.exp(-Math.pow((n - 5) / 1.6, 2)) + .45 * Math.exp(-Math.pow((n - 11) / 2, 2))), 0]],
  comb:     ['Comb Saw',        n => [n % 3 === 0 ? 0 : 1 / n, 0]],
};
const TABLE_SHAPES = ['organ', 'pulse', 'even', 'brass', 'reed', 'vowel', 'comb'];

function emptyFrame() { return { a: Array(N).fill(0), p: Array(N).fill(0), w: Array(N).fill('sine') }; }
// a frame from a recipe ("r:key") or a shape ("s:key"); src records where it came from
function frameFrom(src) {
  const f = emptyFrame(), [kind, key] = String(src).split(':');
  if (kind === 'r' && RECIPES[key]) for (const [h, w, a, d] of RECIPES[key][1]) { f.a[h - 1] = a; f.p[h - 1] = d * Math.PI / 180; f.w[h - 1] = w; }
  else if (kind === 's' && SHAPES[key]) for (let n = 1; n <= N; n++) { const [a, p] = SHAPES[key][1](n); f.a[n - 1] = a; f.p[n - 1] = p; }
  else return f;
  f.src = src; return f;
}
const DEFAULT = { F: [frameFrom('s:sawtooth'), frameFrom('s:square')] };

// adds Harmonic Draw (the editable table) plus one table and one "WT …" preset per recipe and shape
function tables(c) {
  root.__WT_HARM_DEFAULT = DEFAULT;
  const def = { id: 'FOURIER', name: 'Harmonic Draw', bank: 'Fourier', category: 'Fourier', engine: 'fourier', align: false, frames: 64 };
  Object.defineProperty(def, 'params', { enumerable: true, get() { return c.getS().harm || DEFAULT; } });
  c.BANKJSON.tables.push(def); c.bank.byId.FOURIER = def;
  const add = (id, name, fr) => {
    const d = { id, name, bank: 'Fourier', category: 'Fourier', engine: 'fourier', align: false, frames: 64, params: { F: [fr, JSON.parse(JSON.stringify(fr))] } };
    c.BANKJSON.tables.push(d); c.bank.byId[id] = d;
    const st = Object.assign({ name: 'WT ' + name, table: d }, c.starterCfg(d));
    c.starters.push(st); c.starterByName.set(st.name, st);
    root.__WT_STARTERS_STATES.push({ name: st.name, wtLab: Object.assign({}, c.D, st.cfg, { on: true }), layers: { A: { osc: [{ level: 0 }, { level: 0 }, { level: 0 }] }, B: { enabled: false } } });
    if (st.dest !== 'Signature') root.__WT_STARTERS_DEST[c.key(st.name)] = st.dest;
    root.__WT_STARTER_NAMES.add(st.name);
  };
  for (const k in RECIPES) add(RECIPE_ID[k] || 'FOURIER-' + k.toUpperCase(), RECIPES[k][0], frameFrom('r:' + k));
  for (const k of TABLE_SHAPES) add('FOURIER-' + k.toUpperCase(), SHAPES[k][0], frameFrom('s:' + k));
}

/* ---------- 2. LFO on the morph ---------- */

class LFOModulator {
  constructor() { this.ph = 0; this.held = 0; this.cyc = -1; }
  reset() { this.ph = 0; }
  // cfg {shape: sine|tri|ramp|random, rate Hz, depth 0..1, base 0..1} → morph position 0..1
  next(cfg, dt) {
    this.ph += cfg.rate * dt;
    const c = Math.floor(this.ph), q = this.ph - c; let v;
    if (cfg.shape === 'tri') v = 1 - 4 * Math.abs(Math.round(q - .25) - (q - .25));
    else if (cfg.shape === 'ramp') v = 2 * q - 1;
    else if (cfg.shape === 'random') { if (c !== this.cyc) { this.held = Math.random() * 2 - 1; this.cyc = c; } v = this.held; }
    else v = Math.sin(q * TAU);
    return Math.max(0, Math.min(1, cfg.base + v * cfg.depth * .5));
  }
}

/* ---------- 3. the editor ---------- */

const M = 128, TL = 512, COLS = 12, ROWS = 8;
const SINT = new Float32Array(TL), COST = new Float32Array(TL);
for (let i = 0; i < TL; i++) { SINT[i] = Math.sin(i / TL * TAU); COST[i] = Math.cos(i / TL * TAU); }
function table(c) {
  const out = new Float32Array(TL);
  for (let h = 1; h <= M; h++) { const re = c[0][h], im = c[1][h]; if (!re && !im) continue; for (let i = 0, k = 0; i < TL; i++, k = (k + h) % TL) out[i] += re * SINT[k] + im * COST[k]; }
  return out;
}
const clone = o => JSON.parse(JSON.stringify(o));
const H = () => root.__WT_H, S = () => H() && H().S;

let f0 = 220, spread = true, cycles = 2, speed = 1, grid = true, ghosts = true, motion = true;
let hot = 0, offset = 0, fi = 0, on = false, lastNote = null, T = null, tabsKey = '', seen = '';
let el = null, cv = null, bars = null, tabs = null;
const lfo = new LFOModulator();

function norm(f) {
  f.a = f.a || []; f.p = f.p || []; f.w = f.w || [];
  for (let i = 0; i < N; i++) { f.a[i] = +f.a[i] || 0; f.p[i] = +f.p[i] || 0; f.w[i] = WS.includes(f.w[i]) ? f.w[i] : 'sine'; }
  return f;
}
// the harmonics being edited (WAVE's own state, so they save with every preset)
function harm() {
  const s = S(); if (!s.harm) s.harm = clone(DEFAULT);
  const h = s.harm;
  if (!Array.isArray(h.F)) { h.F = [h.A || clone(DEFAULT.F[0]), h.B || clone(DEFAULT.F[1])]; delete h.A; delete h.B; }
  if (h.F.length < 2) h.F.push(clone(h.F[0] || DEFAULT.F[1]));
  h.F.forEach(norm); if (fi >= h.F.length) fi = h.F.length - 1;
  return h;
}
// what is sounding: a Fourier preset table shows its own frames until the first edit
const srcCache = {};
function src() {
  const s = S(), id = s && s.table;
  if (id && id !== 'FOURIER' && id.indexOf('FOURIER-') === 0) {
    const d = H().bank.byId[id];
    if (d) { if (!srcCache[id]) { srcCache[id] = clone(d.params); srcCache[id].F.forEach(norm); } if (fi >= srcCache[id].F.length) fi = 0; return srcCache[id]; }
  }
  return harm();
}
// the first edit copies a Fourier preset table into Harmonic Draw and switches WAVE to it
function useTable() {
  const s = S(); if (!s || s.table === 'FOURIER') return false;
  const d = H().bank.byId[s.table]; if (d && d.engine === 'fourier') { s.harm = clone(d.params); fi = 0; }
  s.table = 'FOURIER'; const sel = document.getElementById('wt-table'); if (sel) sel.value = 'FOURIER';
  try { H().sync(); } catch (e) { /* WAVE not drawn yet */ }
  return true;
}
function own() { useTable(); return harm(); }
function scan() { const s = S(); return Math.max(0, Math.min(1, +(s && s.scan) || 0)); }
function setScan(v) { const sc = document.getElementById('wt-scan'); if (sc) { sc.value = v; sc.dispatchEvent(new Event('input')); } }
function pos() { const F = src().F, p = framePos(F.length, scan()); return { F, i: p.i, t: p.t }; }
function mix() { const { F, i, t } = pos(); return lerpC(expC(F[i], M), expC(F[i + 1], M), t); }

let pend = 0;
function changed() { paint(); if (!pend) pend = setTimeout(() => { pend = 0; H().changed(on); }, 70); }
// every edit to the frame being edited goes through here; the frame is then "edited", not a named table
function edit(fn) { const f = own().F[fi]; fn(f); delete f.src; changed(); }

function lockPhases(mode) {
  edit(f => { const st = Math.PI / 4; for (let i = 0; i < N; i++) f.p[i] = mode === 'zero' ? 0 : (Math.round(f.p[i] / st) * st) % TAU; });
  if (mode === 'zero') offset = 0;
}
function loadInto(idx, key) {
  const F = own().F; if (!key) return;
  F[idx] = key === 'clear' ? emptyFrame() : frameFrom(key);
  fi = idx; setScan(F.length > 1 ? idx / (F.length - 1) : 0); changed();
}
function getTelemetry() {
  const c = mix(); let sq = 0;
  for (let h = 1; h <= M; h++) sq += c[0][h] * c[0][h] + c[1][h] * c[1][h];
  const rms = Math.sqrt(.5 * sq); let peak = 0;
  if (rms > 1e-4) for (const v of table(c)) peak = Math.max(peak, Math.abs(v));
  const crest = rms > 1e-4 ? peak / rms : 0;
  return { rms, dbfs: rms > 1e-4 ? 20 * Math.log10(rms) : -Infinity, peak, crest, crestDb: crest ? 20 * Math.log10(crest) : -Infinity };
}

/* audition: an oscillator playing the edited wave at F0; F0 changes glide with setTargetAtTime */
const AU = { ctx: null, osc: null, g: null };
function audioCtx() {
  if (typeof engine !== 'undefined' && engine && engine.ctx) return engine.ctx; // eslint-disable-line no-undef
  if (!AU.own) AU.own = new (window.AudioContext || window.webkitAudioContext)();
  return AU.own;
}
function periodic(ctx) {
  const c = mix(), re = new Float32Array(M + 1), im = new Float32Array(M + 1); let any = false;
  for (let h = 1; h <= M; h++) { re[h] = c[1][h]; im[h] = c[0][h]; if (re[h] || im[h]) any = true; } // sin terms → imag, cos terms → real
  if (!any) im[1] = 1e-6;
  return ctx.createPeriodicWave(re, im);
}
function auditionWave() { if (AU.osc) try { AU.osc.setPeriodicWave(periodic(AU.ctx)); } catch (e) { /* closed */ } }
function audition(v) {
  if (v && !AU.osc) {
    const ctx = AU.ctx = audioCtx(); if (ctx.state !== 'running') ctx.resume();
    const o = ctx.createOscillator(), g = ctx.createGain(), t = ctx.currentTime;
    o.setPeriodicWave(periodic(ctx)); o.frequency.value = f0;
    g.gain.value = 0; g.gain.setTargetAtTime(.16, t, .02);
    o.connect(g); g.connect(ctx.destination); o.start();
    AU.osc = o; AU.g = g;
  } else if (!v && AU.osc) {
    const t = AU.ctx.currentTime; AU.g.gain.setTargetAtTime(0, t, .03); AU.osc.stop(t + .25);
    AU.osc = AU.g = null;
  }
  if (el) el.querySelector('#wh-aud').classList.toggle('on', !!AU.osc);
}
function setFundamental(hz, glide) {
  f0 = Math.max(27.5, Math.min(1760, hz));
  if (AU.osc) AU.osc.frequency.setTargetAtTime(f0, AU.ctx.currentTime, glide == null ? .05 : glide);
  f0Paint(); if (el && on) paint();
}
function noteName(hz) { const NN = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'], m = Math.round(12 * Math.log2(hz / 440) + 69); return NN[((m % 12) + 12) % 12] + (Math.floor(m / 12) - 1); }
function f0Paint() {
  if (!el) return;
  el.querySelector('#wh-f0').value = Math.max(55, Math.min(880, f0));
  const t = f0.toFixed(1) + ' Hz (' + noteName(f0) + ')';
  el.querySelector('#wh-f0v').textContent = t; el.querySelector('#wh-f0tag').textContent = t;
}

function lfoCfg() { const h = harm(); if (!h.lfo) h.lfo = { on: false, shape: 'sine', rate: .5, depth: .5, base: .5 }; return h.lfo; }
let lfoLast = performance.now();
function lfoTick(now) {
  requestAnimationFrame(lfoTick);
  const dt = Math.min(.1, (now - lfoLast) / 1000); lfoLast = now;
  const s = S(); if (!s || s.table !== 'FOURIER' || !s.harm || !s.harm.lfo || !s.harm.lfo.on) return;
  const m = lfo.next(s.harm.lfo, dt); if (Math.abs(m - scan()) > .002) setScan(m);
}

/* ---------- painting ---------- */

function readouts() {
  const R = getTelemetry(), q = id => el.querySelector(id);
  q('#wh-rms').textContent = R.rms.toFixed(3);
  q('#wh-db').textContent = '(' + (isFinite(R.dbfs) ? R.dbfs.toFixed(1) : '−∞') + ' dBFS)';
  q('#wh-peak').textContent = R.peak.toFixed(3);
  q('#wh-crest').textContent = R.crest ? R.crest.toFixed(2) + ' (' + R.crestDb.toFixed(1) + ' dB)' : '—';
  const { F, i, t } = pos(), a = F[i], b = F[i + 1], terms = [];
  for (let n = 1; n <= N; n++) {
    const am = a.a[n - 1] + (b.a[n - 1] - a.a[n - 1]) * t, ph = a.p[n - 1] + (b.p[n - 1] - a.p[n - 1]) * t, w = (t < .5 ? a : b).w[n - 1];
    if (am > .005) { const deg = Math.round(ph * 180 / Math.PI); terms.push(am.toFixed(2) + '·' + (w === 'sine' ? 'sin' : w) + '(' + (n === 1 ? 'ωt' : n + 'ωt') + (deg ? ' + ' + deg + '°' : '') + ')'); }
  }
  q('#wh-series').textContent = terms.length ? 'y(t) = ' + terms.join(' + ') : 'y(t) = 0';
}
function drawBars() {
  if (!bars || !bars.offsetParent) return;
  const r = bars.getBoundingClientRect(), dpr = window.devicePixelRatio || 1, W = Math.max(10, Math.round(r.width * dpr)), Hh = Math.max(10, Math.round(r.height * dpr));
  if (bars.width !== W || bars.height !== Hh) { bars.width = W; bars.height = Hh; }
  const g = bars.getContext('2d'), f = src().F[fi], bw = W / N, top = 3 * dpr, bot = Hh - 22 * dpr, span = bot - top;
  g.clearRect(0, 0, W, Hh); g.textAlign = 'center';
  for (let i = 0; i < N; i++) {
    const x = i * bw + 2 * dpr, w = bw - 4 * dpr, v = f.a[i], hue = ((i + 1) * 42) % 360, lit = hot === i + 1;
    g.fillStyle = lit ? '#1b1f27' : '#14171d'; g.fillRect(x, top, w, span);
    g.fillStyle = `hsla(${hue},65%,60%,${lit ? 1 : .85})`; g.fillRect(x, bot - v * span, w, Math.max(v ? 1 : 0, v * span));
    if (v) { g.fillStyle = '#0b0c0e'; g.font = `${8 * dpr}px sans-serif`; if (v * span > 12 * dpr) g.fillText(v.toFixed(2), x + w / 2, bot - 3 * dpr); }
    g.fillStyle = lit ? '#e2a84a' : '#c9ccd2'; g.font = `${9 * dpr}px sans-serif`; g.fillText('H' + (i + 1), x + w / 2, bot + 10 * dpr);
    g.fillStyle = '#7d828b'; g.font = `${8 * dpr}px sans-serif`; g.fillText(Math.round(f0 * (i + 1)) + '', x + w / 2, bot + 20 * dpr);
  }
}
function slotsPaint() {
  const f = src().F[fi];
  el.querySelectorAll('#wh-waves button').forEach((b, i) => { b.textContent = WN[f.w[i]]; b.classList.toggle('alt', f.w[i] !== 'sine'); b.classList.toggle('hot', hot === i + 1); });
  el.querySelectorAll('#wh-phases span').forEach((c, i) => { const d = Math.round(f.p[i] * 180 / Math.PI) % 360; c.textContent = d + '°'; c.classList.toggle('alt', !!d); c.classList.toggle('hot', hot === i + 1); });
}
function framesPaint() {
  const F = src().F, K = F.length, box = el.querySelector('#wh-edit');
  if (box.childElementCount !== K) box.innerHTML = F.map((_, i) => `<button type="button" class="wh-fr" data-frame="${i}" title="Edit frame ${LETTERS[i]} (and hear it: morph moves to ${(K > 1 ? i / (K - 1) : 0).toFixed(2)})"><canvas width="40" height="16"></canvas>${LETTERS[i]}</button>`).join('');
  box.querySelectorAll('button').forEach((b, i) => { b.classList.toggle('on', i === fi); thumb(b.firstChild, F[i], i === fi); });
  el.querySelector('#wh-add').disabled = K >= MAXF; el.querySelector('#wh-del').disabled = K <= 2;
  el.querySelector('#wh-tbl').textContent = 'TABLE ' + LETTERS[K - 1]; el.querySelector('#wh-morphl').textContent = 'MORPH ' + LETTERS[0] + '→' + LETTERS[K - 1];
  const sa = el.querySelector('#wh-ta'), sb = el.querySelector('#wh-tb');
  sa.value = F[0].src || ''; sb.value = F[K - 1].src || '';
  el.querySelector('#wh-morph').value = scan(); el.querySelector('#wh-morph-v').textContent = Math.round(scan() * 100) + '%';
}
function thumb(c, f, lit) {
  const g = c.getContext('2d'), W = c.width, Hh = c.height, tb = table(expC(f, M)); let pk = 1e-6;
  for (const v of tb) pk = Math.max(pk, Math.abs(v));
  g.clearRect(0, 0, W, Hh); g.strokeStyle = lit ? '#2a1c08' : '#e2a84a'; g.lineWidth = 1.2; g.beginPath();
  for (let x = 0; x <= W; x++) { const y = Hh / 2 - tb[Math.floor(x / W * (TL - 1))] / pk * (Hh / 2 - 2); x ? g.lineTo(x, y) : g.moveTo(x, y); }
  g.stroke();
}
function lfoPaint() {
  if (!el) return; const L = lfoCfg();
  el.querySelector('#wh-lfo').classList.toggle('on', L.on);
  for (const b of el.querySelectorAll('[data-lfo]')) b.classList.toggle('on', b.dataset.lfo === L.shape);
  el.querySelector('#wh-lrate').value = L.rate; el.querySelector('#wh-lrate-v').textContent = (+L.rate).toFixed(2) + ' Hz';
  el.querySelector('#wh-ldepth').value = L.depth; el.querySelector('#wh-ldepth-v').textContent = Math.round(L.depth * 100) + '%';
}
function infoPaint() {
  const F = src().F, f = F[fi], k = hot - 1;
  el.querySelector('#wh-where').textContent = hot
    ? `H${hot} · ${Math.round(f0 * hot)} Hz · ${f.a[k].toFixed(2)} · ${WN[f.w[k]]} · ${Math.round(f.p[k] * 180 / Math.PI)}°`
    : `editing ${LETTERS[fi]} · morph ${LETTERS[0]}→${LETTERS[F.length - 1]} ${Math.round(scan() * 100)}%`;
}
function paint() {
  if (!el) return;
  readouts(); slotsPaint(); framesPaint(); infoPaint(); drawBars();
  el.querySelector('#wh-ghost').classList.toggle('on', ghosts);
  el.querySelector('#wh-motion').classList.toggle('on', motion);
  el.querySelector('#wh-grid').classList.toggle('on', grid);
}
function setHot(n) { if (hot === n) return; hot = n; slotsPaint(); infoPaint(); drawBars(); }

/* ---------- the scope ---------- */

function draw() {
  requestAnimationFrame(draw);
  if (!on || !cv || !cv.offsetParent) return;
  if (motion) offset += (f0 / 220) * 0.035 * speed;
  const r = cv.getBoundingClientRect(), dpr = window.devicePixelRatio || 1, W = Math.max(10, Math.round(r.width * dpr)), Hh = Math.max(10, Math.round(r.height * dpr));
  if (cv.width !== W || cv.height !== Hh) { cv.width = W; cv.height = Hh; }
  const s = S(), key = JSON.stringify(src()) + (s && s.table) + scan() + fi;
  if (key !== seen) { seen = key; paint(); }
  if (key !== tabsKey) {
    tabsKey = key; const { F, i, t } = pos();
    T = { frames: F.map(f => table(expC(f, M))), comp: table(mix()), parts: [] };
    for (let n = 1; n <= N; n++) {
      const c = lerpC(expC(F[i], M, n), expC(F[i + 1], M, n), t); let any = false;
      for (let h = 1; h <= M; h++) if (c[0][h] || c[1][h]) { any = true; break; }
      T.parts[n] = any ? table(c) : null;
    }
    auditionWave();
  }
  const g = cv.getContext('2d'), cy = Hh / 2, sy = Hh * .32, step = 2 * dpr;
  g.fillStyle = '#090a0c'; g.fillRect(0, 0, W, Hh);
  if (grid) {
    g.strokeStyle = '#1a1e26'; g.lineWidth = 1; g.beginPath();
    for (let i = 1; i < COLS; i++) { const x = Math.round(i * W / COLS) + .5; g.moveTo(x, 0); g.lineTo(x, Hh); }
    for (let j = 1; j < ROWS; j++) { const y = Math.round(j * Hh / ROWS) + .5; g.moveTo(0, y); g.lineTo(W, y); }
    g.stroke();
  }
  g.strokeStyle = '#2f3540'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(0, cy); g.lineTo(W, cy); g.stroke();
  // phase at screen x for harmonic speed m: n·(t + offset) moves layer n at n× when staggered
  const at = (tb, x, m) => { let th = (x / W * cycles * TAU - offset * (m || 1)) % TAU; if (th < 0) th += TAU; return tb[Math.floor(th / TAU * TL) % TL]; };
  const line = (tb, m) => { g.beginPath(); for (let x = 0; x <= W; x += step) { const y = cy - at(tb, x, m) * sy; x ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); };
  g.lineWidth = dpr; T.frames.forEach((tb, i) => { g.strokeStyle = i === fi ? 'rgba(230,235,244,.30)' : 'rgba(160,165,175,.16)'; line(tb); });
  if (ghosts) for (let n = 1; n <= N; n++) {
    const tb = T.parts[n]; if (!tb) continue;
    g.strokeStyle = hot === n ? `hsl(${(n * 42) % 360},75%,62%)` : `hsla(${(n * 42) % 360},75%,60%,${hot ? .12 : .32})`;
    g.lineWidth = (hot === n ? 2.4 : 1.25) * dpr; line(tb, spread ? n : 1);
  }
  g.strokeStyle = '#e2a84a'; g.lineWidth = 2.5 * dpr; g.lineJoin = 'round'; g.beginPath();
  const lim = cy - 4 * dpr, kq = lim * .9;
  for (let x = 0; x <= W; x += dpr) { let d = at(T.comp, x) * sy; if (Math.abs(d) > kq) d = Math.sign(d) * (kq + (lim - kq) * Math.tanh((Math.abs(d) - kq) / (lim - kq))); x ? g.lineTo(x, cy - d) : g.moveTo(x, cy - d); }
  g.stroke();
}

/* ---------- building the view ---------- */

// the editor fills WAVE's visual window from the wave scope down, but never past what is visible on screen
function scroller(n) { for (n = n && n.parentElement; n && n !== document.body; n = n.parentElement) { const o = getComputedStyle(n).overflowY; if (o === 'auto' || o === 'scroll') return n; } return null; }
// the SCOPE · LANDSCAPE | HARMONICS switch sits centred on the window's title line, between the borders above and below it
function alignTabs() { const vis = tabs && tabs.parentNode, hd = vis && vis.querySelector('.wtp-visual-heading'); if (!hd || !vis.offsetHeight) return; const k = (vis.getBoundingClientRect().height / vis.offsetHeight) || 1, c = (hd.getBoundingClientRect().top + hd.getBoundingClientRect().height / 2 - vis.getBoundingClientRect().top) / k; tabs.style.top = Math.round(c - tabs.offsetHeight / 2) + 'px'; }
function place() {
  const vis = el.parentNode, w = document.getElementById('wt-wave'); if (!vis || !w) return;
  const vr = vis.getBoundingClientRect(), sc = scroller(vis), lim = Math.min(window.innerHeight, sc ? sc.getBoundingClientRect().bottom : Infinity);
  el.style.top = Math.round(w.getBoundingClientRect().top - vr.top) + 'px';
  const cut = Math.round(vr.bottom - lim); el.style.bottom = (cut > 0 ? cut : 8) + 'px';
}
function show(v) {
  on = v; el.hidden = !on; if (!on) { H().fall(); audition(false); }
  for (const t of tabs.children) t.classList.toggle('on', (t.dataset.v === '1') === on);
  if (on) {
    place(); const s = S(); if (useTable()) H().changed(false);
    if (s && !s.on) { const b = document.getElementById('wt-on'); if (b) b.click(); }
    lfoPaint(); f0Paint(); paint();
  }
}
const opts = () => '<option value="">— edited —</option><optgroup label="Recipes">'
  + Object.entries(RECIPES).map(([k, v]) => `<option value="r:${k}">${v[0]}</option>`).join('')
  + '</optgroup><optgroup label="Shapes">' + Object.entries(SHAPES).map(([k, v]) => `<option value="s:${k}">${v[0]}</option>`).join('')
  + '</optgroup><option value="clear">Clear (silent)</option>';

const CSS = `
.page-wt .wtp-head{box-shadow:0 0 0 8px #0e0f11,0 -14px 0 8px #0e0f11}
.wh-tabs{position:absolute;top:5px;right:10px;display:flex;gap:3px;z-index:3}.wh-tabs button{padding:0 8px!important;line-height:14px!important}
.wh-tabs button,.wh button{background:#18191b;color:var(--dim);border:1px solid var(--line-2,#3a3d42);border-radius:4px;padding:2px 7px;font:inherit;font-size:9px;letter-spacing:.1em;line-height:14px;cursor:pointer;white-space:nowrap}
.wh-tabs button.on,.wh button.on{background:var(--accent,#e2a84a);color:var(--accent-ink,#2a1c08);border-color:var(--accent,#e2a84a)}
.wh{position:absolute;left:10px;right:10px;bottom:8px;z-index:2;background:var(--panel,#111214);box-shadow:0 14px 0 var(--panel,#111214);display:flex;flex-direction:column;gap:5px;overflow-y:auto;overscroll-behavior:contain;scrollbar-width:thin;scrollbar-color:#5a6170 transparent;padding-right:2px}
.wh::-webkit-scrollbar{width:8px}.wh::-webkit-scrollbar-thumb{background:#3a3d42;border-radius:4px}.wh[hidden]{display:none}
.wh-scopebox{position:relative;flex:1 0 auto;min-height:150px;border:1px solid #232831;border-radius:4px;overflow:hidden;background:#090a0c}
#wh-scope{position:absolute;inset:0;width:100%;height:100%;display:block}
.wh-ov{position:absolute;display:flex;align-items:center;gap:5px;z-index:1}.wh-ov button{background:rgba(24,25,27,.85)}
.wh-telem{font:10px var(--mono,monospace);color:var(--dim);gap:4px 14px;min-height:16px}.wh-telem b{color:#6ee0d2;font-weight:400}.wh-telem em{font-style:normal}.wh-where{color:var(--accent,#e2a84a)}
.wh-ser{left:8px;right:8px;bottom:6px;opacity:0;transition:opacity .15s;pointer-events:none;font:10px var(--mono,monospace);color:var(--accent,#e2a84a);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;background:rgba(9,10,12,.75);padding:2px 4px}.wh-scopebox:hover .wh-ser{opacity:1}
.wh-l{font-size:9px;letter-spacing:.14em;color:var(--dim);white-space:nowrap}.wh-v{font:10px var(--mono,monospace);color:var(--accent,#e2a84a);font-weight:400;white-space:nowrap}
.wh-seg{display:inline-flex;gap:3px}.wh-sep{width:1px;align-self:stretch;background:#2a2e35;margin:0 3px}.wh-sp{flex:1}
.wh input[type=range]{accent-color:var(--accent,#e2a84a);height:14px;margin:0}
#wh-speed{width:56px}#wh-f0{flex:1;min-width:90px;max-width:220px}#wh-morph{flex:1;min-width:80px}#wh-lrate,#wh-ldepth{width:70px}
.wh select{background:#18191b;color:var(--text,#dfe2e7);border:1px solid var(--line-2,#3a3d42);border-radius:4px;font:inherit;font-size:10px;padding:1px 3px;max-width:140px;min-width:0}
.wh-slots{flex:none;display:flex;flex-direction:column;gap:3px}
#wh-bars{width:100%;height:96px;display:block;cursor:crosshair;touch-action:none}
.wh-row16{display:grid;grid-template-columns:repeat(16,minmax(0,1fr));gap:4px}
#wh-waves button{padding:1px 0;font-size:8px}#wh-waves button.alt{color:#e9edf3;border-color:#5a6170}
#wh-phases span{display:block;text-align:center;font:9px var(--mono,monospace);color:#7d828b;border:1px solid #23272e;border-radius:3px;padding:1px 0;cursor:ns-resize;user-select:none;touch-action:none}
#wh-phases span.alt{color:#e2a84a}#wh-waves button.hot,#wh-phases span.hot{border-color:var(--accent,#e2a84a)}
.wh-g{display:inline-flex;align-items:center;gap:6px}.wh-g:has(#wh-morph){flex:1;min-width:150px}.wh-fr{display:inline-flex;align-items:center;gap:3px;padding:1px 5px!important}.wh-fr canvas{width:40px;height:16px;display:block}.wh button:disabled{opacity:.35;cursor:default}.wh-row{flex:none;display:flex;align-items:center;flex-wrap:wrap;gap:4px 6px;min-height:22px}`;

function build() {
  const vis = document.querySelector('.page-wt .wtp-vis'), w = document.getElementById('wt-wave');
  if (!vis || !w || !H()) return false;
  if (getComputedStyle(vis).position === 'static') vis.style.position = 'relative';
  tabs = document.createElement('div'); tabs.className = 'wh-tabs';
  tabs.innerHTML = '<button type="button" data-v="0" class="on" title="WAVE scope, spectrum and landscape">SCOPE · LANDSCAPE</button><button type="button" data-v="1" id="wt-harm" title="Fourier harmonic editor in this window. Plays through WAVE.">HARMONICS</button>';
  vis.appendChild(tabs); for (const t of tabs.children) t.onclick = () => show(t.dataset.v === '1'); requestAnimationFrame(alignTabs); if (window.ResizeObserver) new ResizeObserver(() => alignTabs()).observe(vis);
  el = document.createElement('div'); el.className = 'wh'; el.hidden = true; vis.appendChild(el);
  const cols = fn => Array.from({ length: N }, (_, i) => fn(i + 1)).join('');
  el.innerHTML = `
<div class="wh-row wh-bar1"><button id="wh-ghost" type="button" title="Show each harmonic as its own wave">GHOSTS</button><button id="wh-motion" type="button" title="Waves travel at a speed set by F0 (off = freeze)">MOTION</button><button id="wh-grid" type="button" title="Reference graticule">GRID</button>
  <span class="wh-seg" id="wh-spd"><button type="button" data-s="1" class="on" title="H1 moves at 1x, H2 at 2x, H3 at 3x… n·(t + offset); the summed wave stays locked">STAGGER</button><button type="button" data-s="0" title="All layers travel together with the summed wave">LOCKED</button></span>
  <span class="wh-seg" id="wh-cyc" title="Cycles shown"><button type="button" data-c="1">1</button><button type="button" data-c="2" class="on">2</button><button type="button" data-c="4">4</button></span>
  <span class="wh-l">SPEED</span><input id="wh-speed" type="range" min="0" max="2" step="0.1" value="1" aria-label="Scope speed"><b id="wh-speed-v" class="wh-v">1.0×</b><span class="wh-sp"></span><span class="wh-v">F0 <span id="wh-f0tag"></span></span></div>
<div class="wh-scopebox"><canvas id="wh-scope" aria-label="Harmonics layered and their sum"></canvas>
 <div class="wh-ov wh-ser"><code id="wh-series">y(t) = 0</code></div></div>
<div class="wh-row wh-telem"><span>RMS <b id="wh-rms">0.000</b> <em id="wh-db">(−∞ dBFS)</em></span><span>PEAK <b id="wh-peak">0.000</b></span><span>CREST <b id="wh-crest">—</b></span><span class="wh-sp"></span><span id="wh-where" class="wh-where"></span></div>
<div class="wh-slots" id="wh-slots">
 <canvas id="wh-bars" aria-label="Slot levels: drag to draw, mouse wheel for fine steps"></canvas>
 <div class="wh-row16" id="wh-waves">${cols(n => `<button type="button" data-n="${n}" title="H${n} waveform: click for next, shift-click for previous">SIN</button>`)}</div>
 <div class="wh-row16" id="wh-phases">${cols(n => `<span data-n="${n}" title="H${n} phase: drag up/down or mouse wheel (shift = 1°); double-click for 0°">0°</span>`)}</div></div>
<div class="wh-row"><span class="wh-l">EDIT</span><span class="wh-seg" id="wh-edit"></span><button type="button" id="wh-add" title="Add a frame after this one (a copy of it), up to 8">+ FRAME</button><button type="button" id="wh-del" title="Remove this frame (at least 2 stay)">− FRAME</button><span class="wh-sep"></span>
 <span class="wh-g"><span class="wh-l">TABLE A</span><select id="wh-ta" aria-label="Table A">${opts()}</select></span>
 <span class="wh-g"><span class="wh-l" id="wh-morphl">MORPH</span><input id="wh-morph" type="range" min="0" max="1" step="0.001" aria-label="WT morph A to B (WAVE scan)"><b id="wh-morph-v" class="wh-v">50%</b></span>
 <span class="wh-g"><span class="wh-l" id="wh-tbl">TABLE B</span><select id="wh-tb" aria-label="Table B">${opts()}</select></span></div>
<div class="wh-row"><button type="button" id="wh-lfo" title="LFO moves the morph around its set position">LFO</button>
 <span class="wh-seg"><button type="button" data-lfo="sine">SIN</button><button type="button" data-lfo="tri">TRI</button><button type="button" data-lfo="ramp">RAMP</button><button type="button" data-lfo="random">S&amp;H</button></span>
 <span class="wh-g"><span class="wh-l">RATE</span><input id="wh-lrate" type="range" min="0.05" max="8" step="0.05" aria-label="LFO rate"><b id="wh-lrate-v" class="wh-v"></b></span>
 <span class="wh-g"><span class="wh-l">DEPTH</span><input id="wh-ldepth" type="range" min="0" max="1" step="0.01" aria-label="LFO depth"><b id="wh-ldepth-v" class="wh-v"></b></span>
 <span class="wh-sp"></span><span class="wh-g"><span class="wh-l">PHASE</span><span class="wh-seg"><button type="button" id="wh-ph0" title="lockPhases('zero'): every phase in this frame to 0°">ZERO</button><button type="button" id="wh-ph45" title="lockPhases('grid'): snap every phase in this frame to 45°">SNAP 45°</button></span></span></div>
<div class="wh-row"><span class="wh-l">F0</span><input id="wh-f0" type="range" min="55" max="880" step="0.5" value="220" aria-label="Fundamental pitch"><b id="wh-f0v" class="wh-v"></b>
 <span class="wh-seg" id="wh-f0s"><button type="button" data-f="0.5" title="Down one octave">−1 OCT</button><button type="button" data-hz="110">A2</button><button type="button" data-hz="220">A3</button><button type="button" data-hz="440">A4</button><button type="button" data-f="2" title="Up one octave">+1 OCT</button></span>
 <span class="wh-sp"></span><button type="button" id="wh-aud" title="Hear the edited wave at F0 (playing the keyboard also sets F0)">▶ AUDITION</button></div>`;
  cv = el.querySelector('#wh-scope'); bars = el.querySelector('#wh-bars');
  const q = id => el.querySelector(id), seg = (box, b) => { for (const x of box.children) x.classList.toggle('on', x === b); };

  // scope
  q('#wh-ghost').onclick = () => { ghosts = !ghosts; paint(); };
  q('#wh-motion').onclick = () => { motion = !motion; paint(); };
  q('#wh-grid').onclick = () => { grid = !grid; paint(); };
  q('#wh-spd').onclick = e => { const b = e.target.closest('[data-s]'); if (!b) return; spread = b.dataset.s === '1'; seg(e.currentTarget, b); };
  q('#wh-cyc').onclick = e => { const b = e.target.closest('[data-c]'); if (!b) return; cycles = +b.dataset.c; seg(e.currentTarget, b); };
  q('#wh-speed').oninput = e => { speed = +e.target.value; q('#wh-speed-v').textContent = speed.toFixed(1) + '×'; };

  // slots: levels (drag to draw, wheel for fine steps)
  {
    let drag = false;
    const at = e => { const r = bars.getBoundingClientRect(), i = Math.max(0, Math.min(N - 1, Math.floor((e.clientX - r.left) / r.width * N))), v = Math.max(0, Math.min(1, 1 - (e.clientY - r.top - 3) / (r.height - 25))); return [i, v]; };
    const set = e => { const [i, v] = at(e); edit(f => { f.a[i] = v < .015 ? 0 : +v.toFixed(3); }); };
    bars.onpointerdown = e => { drag = true; bars.setPointerCapture(e.pointerId); set(e); };
    bars.onpointermove = e => { setHot(at(e)[0] + 1); if (drag) set(e); };
    bars.onpointerup = () => { drag = false; };
    bars.onpointerleave = () => { if (!drag) setHot(0); };
    bars.onwheel = e => { e.preventDefault(); const [i] = at(e), d = (e.deltaY < 0 ? 1 : -1) * (e.shiftKey ? .001 : .01); edit(f => { f.a[i] = Math.max(0, Math.min(1, +(f.a[i] + d).toFixed(3))); }); };
  }
  // slots: waveform per slot
  q('#wh-waves').onclick = e => { const b = e.target.closest('[data-n]'); if (!b) return; const i = +b.dataset.n - 1; edit(f => { f.w[i] = WS[(WS.indexOf(f.w[i]) + (e.shiftKey ? 3 : 1)) % 4]; }); };
  // slots: phase per slot
  {
    let drag = null;
    const box = q('#wh-phases'), nudge = (i, deg) => edit(f => { f.p[i] = (((f.p[i] + deg * Math.PI / 180) % TAU) + TAU) % TAU; });
    box.onpointerdown = e => { const c = e.target.closest('[data-n]'); if (!c) return; drag = { i: +c.dataset.n - 1, y: e.clientY }; c.setPointerCapture(e.pointerId); };
    box.onpointermove = e => { const c = e.target.closest('[data-n]'); if (c && !drag) setHot(+c.dataset.n); if (!drag) return; const dy = drag.y - e.clientY; if (Math.abs(dy) >= 2) { nudge(drag.i, Math.round(dy / 2) * 5); drag.y = e.clientY; } };
    box.onpointerup = () => { drag = null; };
    box.onwheel = e => { const c = e.target.closest('[data-n]'); if (!c) return; e.preventDefault(); nudge(+c.dataset.n - 1, (e.deltaY < 0 ? 1 : -1) * (e.shiftKey ? 1 : 15)); };
    box.ondblclick = e => { const c = e.target.closest('[data-n]'); if (c) { const i = +c.dataset.n - 1; edit(f => { f.p[i] = 0; }); } };
  }
  for (const id of ['#wh-waves', '#wh-phases']) {
    q(id).onmouseover = e => { const c = e.target.closest('[data-n]'); if (c) setHot(+c.dataset.n); };
    q(id).onmouseleave = () => setHot(0);
  }

  // frames, tables, morph
  q('#wh-edit').onclick = e => { const b = e.target.closest('[data-frame]'); if (!b) return; fi = +b.dataset.frame; const K = src().F.length; setScan(K > 1 ? fi / (K - 1) : 0); paint(); };
  q('#wh-add').onclick = () => { const F = own().F; if (F.length >= MAXF) return; F.splice(fi + 1, 0, clone(F[fi])); fi++; setScan(fi / (F.length - 1)); changed(); };
  q('#wh-del').onclick = () => { const F = own().F; if (F.length <= 2) return; F.splice(fi, 1); fi = Math.min(fi, F.length - 1); setScan(fi / (F.length - 1)); changed(); };
  q('#wh-ta').onchange = e => loadInto(0, e.target.value);
  q('#wh-tb').onchange = e => loadInto(own().F.length - 1, e.target.value);
  q('#wh-morph').oninput = e => { const L = lfoCfg(); if (L.on) L.base = +e.target.value; setScan(e.target.value); paint(); };

  // LFO
  q('#wh-lfo').onclick = () => { const L = lfoCfg(); L.on = !L.on; if (L.on) { L.base = scan(); lfo.reset(); lfoLast = performance.now(); } else setScan(L.base); H().changed(); lfoPaint(); };
  for (const b of el.querySelectorAll('[data-lfo]')) b.onclick = () => { lfoCfg().shape = b.dataset.lfo; H().changed(); lfoPaint(); };
  q('#wh-lrate').oninput = e => { lfoCfg().rate = +e.target.value; lfoPaint(); }; q('#wh-lrate').onchange = () => H().changed();
  q('#wh-ldepth').oninput = e => { lfoCfg().depth = +e.target.value; lfoPaint(); }; q('#wh-ldepth').onchange = () => H().changed();

  // phase lock, F0, audition
  q('#wh-ph0').onclick = () => lockPhases('zero');
  q('#wh-ph45').onclick = () => lockPhases('grid');
  q('#wh-f0').oninput = e => setFundamental(+e.target.value);
  q('#wh-f0s').onclick = e => { const b = e.target.closest('button'); if (b) setFundamental(Math.max(55, Math.min(880, b.dataset.hz ? +b.dataset.hz : f0 * +b.dataset.f)), .08); };
  q('#wh-aud').onclick = () => audition(!AU.osc);

  window.addEventListener('resize', () => { alignTabs(); if (on) { place(); paint(); } });
  { const sc = scroller(vis); if (sc) sc.addEventListener('scroll', () => { if (on) place(); }, { passive: true }); }
  const st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
  requestAnimationFrame(draw); requestAnimationFrame(lfoTick);
  return true;
}

// keys played on Mosaic set F0 (with WAVE's octave), so the scope speed and Hz tags follow the note
function hookNotes() {
  if (typeof Engine === 'undefined') return false; // eslint-disable-line no-undef
  const P = Engine.prototype, o = P.noteOn; // eslint-disable-line no-undef
  P.noteOn = function (id, note) {
    if (Number.isFinite(note) && id !== 'boot') { lastNote = note; const s = S(); setFundamental(440 * Math.pow(2, (note + ((s && s.octave) || 0) * 12 - 69) / 12)); }
    return o.apply(this, arguments);
  };
  return true;
}

function start() {
  let hooked = false;
  const iv = setInterval(() => {
    try { if (!hooked) hooked = hookNotes(); if (hooked && build()) clearInterval(iv); }
    catch (e) { clearInterval(iv); console.error('fourier-module:', e); }
  }, 300);
}
if (typeof document !== 'undefined') start();

root.FourierModule = { engine, tables, expC, recipes: RECIPES, shapes: SHAPES, frameFrom, LFOModulator, lockPhases, getTelemetry, setFundamental, audition };
})(typeof window !== 'undefined' ? window : globalThis);
