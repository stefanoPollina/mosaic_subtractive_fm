/* RESONANT ELEMENTS: Mosaic's dry physical-modelling engine.
   One file, three users: the page's AudioWorklet (registered as 'resonant-elements' when loaded in an AudioWorkletGlobalScope),
   the Node renders in formula-lab/elements (require()), and the plugin's C++ port (Source/elements), which follows this code
   line by line and reads the same instrument tables (exported by tools/elements_tables.js).

   Cores
     modal      tuned resonating modes (bowl, gong, handpan, kalimba, tingsha); doublets give the slow beating of real metal
     membrane   drum-skin modes with the pitch drop of a hard hit and the skin's slap (frame / shamanic drum)
     particles  many small random impacts into resonators (ocean drum, rainstick, wind chimes)
   (air column, for the didgeridoo, comes later)

   Excite: strike (one hit: a mallet / hand pulse of force-dependent contact time), rub (continuous friction while held),
   breathe (slow swelling noise while held). Size (bigger = lower and longer), Material (soft / wood .. hard / metal),
   Decay (x1/4 .. x4). Every mode is a rotating complex resonator: per sample 4 mults and 2 adds, stable at any decay.
   Per note the maths that needs exp / cos / pow is done once; per sample only + - * and a tiny integer noise generator. */
(function (root) {
  'use strict';
  const TAU = 2 * Math.PI;
  const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
  const num = (v, d) => (typeof v === 'number' && isFinite(v) ? v : d);

  /* ---------------- instruments ----------------
     group.modes: [ratio, amp, t60 scale, doublet split Hz] ; group.base: 'note' (ratios x the note's frequency x mul) or a
     frequency in Hz that follows the note by `follow` (0 = fixed body, 1 = fully). */
  const BESSEL = [[1.000, 1.00, 1.00], [1.594, 0.55, 0.80], [2.136, 0.45, 0.70], [2.296, 0.35, 0.55], [2.653, 0.30, 0.60], [2.918, 0.25, 0.50],
    [3.156, 0.22, 0.50], [3.501, 0.16, 0.45], [3.600, 0.14, 0.40], [3.652, 0.14, 0.45], [4.060, 0.10, 0.40], [4.154, 0.10, 0.40],
    [4.230, 0.08, 0.35], [4.601, 0.07, 0.35], [4.650, 0.07, 0.35], [4.832, 0.05, 0.30]];
  // deterministic table maker (the tables are exported with their final numbers, so the C++ never re-derives them)
  function lcg(seed) { let s = seed >>> 0; return () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; }; }
  function gongModes() {
    const r = lcg(7), m = [];
    for (let n = 0; n < 28; n++) {
      const ratio = n === 0 ? 1 : 1 + 0.56 * Math.pow(n, 1.28) * (0.94 + 0.12 * r());
      const amp = (n < 4 ? 1 - n * 0.1 : 0.75 / (1 + 0.12 * n)) * (0.75 + 0.5 * r());
      m.push([+ratio.toFixed(4), +amp.toFixed(3), +(0.7 + 0.6 * r()).toFixed(3), n % 3 === 1 ? +(0.3 + 1.2 * r()).toFixed(2) : 0]);
    }
    return m;
  }
  function pings(count, lo, hi, tLo, tHi, seed) {   // particle resonators: one mode per group, spread lo..hi Hz
    const r = lcg(seed), g = [];
    for (let i = 0; i < count; i++) {
      const hz = lo * Math.pow(hi / lo, (i + 0.5 * r()) / count);
      g.push({ base: +hz.toFixed(1), follow: 0.35, t1: +(tLo + (tHi - tLo) * r()).toFixed(3), modes: [[1, 1, 1, 0]], pan: +(r() * 2 - 1).toFixed(3) });
    }
    return g;
  }
  const TUBE = [[1, 1, 1, 0], [2.756, 0.45, 0.55, 0], [5.404, 0.22, 0.35, 0], [8.933, 0.1, 0.25, 0]];

  const INSTRUMENTS = {
    bowl: { name: 'Singing Bowl', core: 'modal', transpose: 24, gain: 5.45, width: 0.35, sizeSemis: 12, sizeDecay: 0.8,
      t1: 18, slope: [1.3, 0.45], stretch: 0.02, contact: [0.014, 0.003], strikeNoise: 0.05,
      groups: [{ base: 'note', modes: [[1, 1, 1, 0.9], [2.76, 0.55, 0.8, 2.1], [5.15, 0.32, 0.6, 3.3], [8.23, 0.18, 0.45, 4.6], [12.05, 0.1, 0.35, 6], [16.5, 0.05, 0.28, 7.5]] }],
      rub: { attack: 1.6, release: 0.25, rot: 1.1, rotDepth: 0.55, lp: 900, tilt: 1.6, gain: 0.0942 },
      breathe: { attack: 2.2, release: 0.6, period: 7, depth: 0.5, lp: 3000, tilt: 0.6, gain: 0.103, air: 0.03 },
      defaults: { excite: 'strike', force: 0.45, size: 0.5, material: 0.7, decay: 0.6 } },
    gong: { name: 'Gong', core: 'modal', transpose: 12, gain: 2.47, width: 0.6, sizeSemis: 12, sizeDecay: 0.9,
      t1: 14, slope: [1.0, 0.25], stretch: 0.04, contact: [0.03, 0.006], strikeNoise: 0.02,
      groups: [{ base: 'note', modes: gongModes() }],
      bloom: { from: 8, ta: 0.4, td: 3.0, amt: 0.07 },
      rub: { attack: 1.0, release: 0.4, rot: 0.4, rotDepth: 0.4, lp: 500, tilt: 0.4, gain: 0.112 },
      breathe: { attack: 2.5, release: 1.0, period: 9, depth: 0.6, lp: 2500, tilt: 0.2, gain: 0.119, air: 0.02 },
      defaults: { excite: 'strike', force: 0.5, size: 0.55, material: 0.65, decay: 0.6 } },
    framedrum: { name: 'Frame / Shamanic Drum', core: 'membrane', transpose: 12, gain: 1.92, width: 0.3, sizeSemis: 9, sizeDecay: 0.7,
      t1: 0.9, slope: [1.6, 0.8], stretch: 0, contact: [0.012, 0.0025], strikeNoise: 0.08,
      groups: [{ base: 'note', modes: BESSEL.map((m) => [m[0], m[1], m[2], 0]) }],
      glide: { amt: 0.06, tau: 0.09, modes: 4 }, slap: { level: 0.25, hp: 900, decay: 0.025 },
      rub: { attack: 0.08, release: 0.15, rot: 0, rotDepth: 0, lp: 2500, tilt: 0, gain: 0.0727 },
      breathe: { attack: 0.4, release: 0.3, period: 2.5, depth: 0.7, lp: 6000, tilt: 0, gain: 0.0946, air: 0.2 },
      defaults: { excite: 'strike', force: 0.6, size: 0.55, material: 0.4, decay: 0.5 } },
    oceandrum: { name: 'Ocean Drum', core: 'particles', transpose: 24, gain: 1.26, width: 0.7, sizeSemis: 7, sizeDecay: 0.5,
      t1: 0.5, slope: [1.4, 0.8], stretch: 0, contact: [0.004, 0.001], strikeNoise: 0,
      groups: [{ base: 'note', mul: 0.4, modes: BESSEL.slice(0, 8).map((m) => [m[0], m[1], m[2], 0]) }].concat(pings(10, 2200, 8500, 0.02, 0.05, 11)),
      particle: { rate: 1800, body: 0.25, hiss: 0.25, hissHp: 1500, hissLp: 9000, strike: { ta: 0.6, td: 1.1 }, flutter: 0.3 },
      rub: { attack: 0.3, release: 0.5, gain: 2.41 }, breathe: { attack: 1.0, release: 1.2, period: 7, gain: 2.65 },
      defaults: { excite: 'strike', force: 0.55, size: 0.5, material: 0.5, decay: 0.5 } },
    rainstick: { name: 'Rainstick', core: 'particles', transpose: 24, gain: 2.94, width: 0.6, sizeSemis: 7, sizeDecay: 0.5,
      t1: 0.25, slope: [1.2, 0.6], stretch: 0, contact: [0.003, 0.0008], strikeNoise: 0,
      groups: [{ base: 'note', modes: [[1, 0.5, 1, 0], [2, 0.3, 0.9, 0], [3, 0.2, 0.8, 0], [4, 0.1, 0.7, 0]] }].concat(pings(14, 1500, 7000, 0.03, 0.09, 23)),
      particle: { rate: 900, body: 0.15, hiss: 0.08, hissHp: 2000, hissLp: 10000, strike: { ta: 0.08, td: 1.8 }, flutter: 0.4 },
      rub: { attack: 0.2, release: 0.4, gain: 2.53 }, breathe: { attack: 0.8, release: 1.0, period: 5, gain: 2.45 },
      defaults: { excite: 'strike', force: 0.5, size: 0.5, material: 0.5, decay: 0.5 } },
    handpan: { name: 'Handpan', core: 'modal', transpose: 24, gain: 6.2, width: 0.3, sizeSemis: 5, sizeDecay: 0.6,
      t1: 4.5, slope: [1.2, 0.5], stretch: 0, contact: [0.006, 0.0018], strikeNoise: 0.1,
      groups: [{ base: 'note', modes: [[1, 1, 1, 0.25], [2, 0.5, 0.7, 0.6], [3, 0.35, 0.55, 0.9], [4.95, 0.08, 0.3, 0], [6.1, 0.05, 0.25, 0]] }],
      rub: { attack: 0.5, release: 0.3, rot: 0.8, rotDepth: 0.3, lp: 1500, tilt: 1, gain: 0.0399 },
      breathe: { attack: 1.2, release: 0.6, period: 5, depth: 0.5, lp: 4000, tilt: 0.5, gain: 0.0619, air: 0.04 },
      defaults: { excite: 'strike', force: 0.45, size: 0.5, material: 0.6, decay: 0.5 } },
    kalimba: { name: 'Kalimba', core: 'modal', transpose: 36, gain: 5.32, width: 0.2, sizeSemis: 5, sizeDecay: 0.5,
      t1: 1.8, slope: [1.5, 0.7], stretch: 0, contact: [0.004, 0.0012], strikeNoise: 0.06,
      groups: [{ base: 'note', modes: [[1, 1, 1, 0], [5.95, 0.22, 0.3, 0], [16, 0.07, 0.15, 0]] },
        { base: 240, follow: 0, t1: 0.12, exc: 0.35, modes: [[1, 1, 1, 0], [2.17, 0.55, 0.65, 0], [4.8, 0.28, 0.4, 0]] }],
      rub: { attack: 0.2, release: 0.15, rot: 0, rotDepth: 0, lp: 3000, tilt: 0.5, gain: 0.038 },
      breathe: { attack: 0.8, release: 0.4, period: 4, depth: 0.5, lp: 5000, tilt: 0.5, gain: 0.0444, air: 0.05 },
      defaults: { excite: 'strike', force: 0.5, size: 0.5, material: 0.55, decay: 0.5 } },
    chimes: { name: 'Wind Chimes', core: 'particles', transpose: 36, gain: 4.26, width: 0.8, sizeSemis: 7, sizeDecay: 0.6,
      t1: 5, slope: [1.1, 0.4], stretch: 0.01, contact: [0.0015, 0.0004], strikeNoise: 0,
      groups: [1, 9 / 8, 5 / 4, 3 / 2, 5 / 3, 2].map((r, i) => ({ base: 'note', mul: r, modes: TUBE, pan: [-0.8, 0.5, -0.3, 0.8, -0.6, 0.2][i] })),
      particle: { rate: 9, body: 0, hiss: 0, hissHp: 2000, hissLp: 9000, strike: { ta: 0.05, td: 1.4 }, flutter: 0.6, all: true },
      rub: { attack: 0.6, release: 0.8, gain: 1.25 }, breathe: { attack: 1.5, release: 1.5, period: 6, gain: 1.63 },
      defaults: { excite: 'strike', force: 0.5, size: 0.5, material: 0.7, decay: 0.5 } },
    tingsha: { name: 'Tingsha', core: 'modal', transpose: 48, gain: 2.9, width: 0.5, sizeSemis: 7, sizeDecay: 0.6,
      t1: 9, slope: [0.9, 0.25], stretch: 0.02, contact: [0.0008, 0.0003], strikeNoise: 0.25, double: [0.004, 0.6],
      groups: [{ base: 'note', modes: [[1, 1, 1, 4], [1.59, 0.6, 0.8, 6], [2.33, 0.45, 0.7, 9], [2.93, 0.35, 0.6, 11], [3.62, 0.25, 0.5, 14], [4.41, 0.18, 0.45, 17], [5.27, 0.12, 0.4, 20], [6.2, 0.08, 0.35, 24]] }],
      rub: { attack: 0.8, release: 0.4, rot: 2.0, rotDepth: 0.4, lp: 4000, tilt: 0.5, gain: 0.114 },
      breathe: { attack: 1.5, release: 0.8, period: 6, depth: 0.5, lp: 8000, tilt: 0.3, gain: 0.174, air: 0.02 },
      defaults: { excite: 'strike', force: 0.5, size: 0.5, material: 0.7, decay: 0.5 } }
  };
  const EXCITES = ['strike', 'rub', 'breathe'];
  const DEFAULT_PARAMS = { inst: 'bowl', excite: 'strike', force: 0.45, size: 0.5, material: 0.7, decay: 0.6, level: 0.8, voices: 6 };

  /* ---------------- the noise generator (32-bit integer, identical in C++) ---------------- */
  function rngStep(s) { return (Math.imul(s, 1664525) + 1013904223) >>> 0; }

  /* ---------------- one voice ---------------- */
  const MAXM = 64, MAXG = 16;
  function Voice() {
    this.re = new Float64Array(MAXM); this.im = new Float64Array(MAXM);
    this.c = new Float64Array(MAXM); this.s = new Float64Array(MAXM); this.R = new Float64Array(MAXM); this.w = new Float64Array(MAXM);
    this.gi = new Float64Array(MAXM); this.gn = new Float64Array(MAXM); this.gb = new Float64Array(MAXM);
    this.pl = new Float64Array(MAXM); this.pr = new Float64Array(MAXM); this.grp = new Int32Array(MAXM);
    this.gimp = new Float64Array(MAXG); this.glp = new Float64Array(MAXG); this.ga = new Float64Array(MAXG); this.gx = new Float64Array(MAXG);
    this.n = 0; this.ng = 0; this.active = false; this.fade = 0; this.gainNow = 1;
  }

  function RECore(sr, seed) {
    this.sr = sr; this.rng = (seed >>> 0) || 1;
    this.p = Object.assign({}, DEFAULT_PARAMS);
    this.voices = []; for (let i = 0; i < 10; i++) this.voices.push(new Voice());
    this.age = 0; this.sustainOn = false; this.level = this.p.level;
  }
  RECore.INSTRUMENTS = INSTRUMENTS; RECore.EXCITES = EXCITES; RECore.DEFAULT_PARAMS = DEFAULT_PARAMS;

  RECore.prototype.setParams = function (p) {
    const q = this.p;
    if (p.inst && INSTRUMENTS[p.inst]) q.inst = p.inst;
    if (EXCITES.indexOf(p.excite) >= 0) q.excite = p.excite;
    q.force = clamp(num(p.force, q.force), 0, 1); q.size = clamp(num(p.size, q.size), 0, 1);
    q.material = clamp(num(p.material, q.material), 0, 1); q.decay = clamp(num(p.decay, q.decay), 0, 1);
    q.level = clamp(num(p.level, q.level), 0, 1.5); q.voices = clamp(Math.round(num(p.voices, q.voices)), 1, 8);
  };

  RECore.prototype.nextRand = function () { this.rng = rngStep(this.rng); return this.rng / 4294967296; };

  // a free voice (or the oldest sounding one, which is cut)
  RECore.prototype.alloc = function () {
    let count = 0, oldest = null;
    for (const v of this.voices) if (v.active && !(v.fade > 0)) { count++; if (!oldest || v.age < oldest.age) oldest = v; }
    if (count >= this.p.voices && oldest) oldest.fade = 1 - Math.exp(-1 / (0.005 * this.sr));   // stolen: fades out over ~5 ms
    for (const v of this.voices) if (!v.active) return v;
    let any = null; for (const v of this.voices) if (v.fade > 0 && (!any || v.age < any.age)) any = v;   // every slot busy: reuse a fading one
    return any || oldest;
  };

  RECore.prototype.noteOn = function (id, note, vel) {
    const P = this.p, I = INSTRUMENTS[P.inst], sr = this.sr;
    const v01 = clamp(num(vel, 100) / 127, 0, 1);
    // the same key on the same instrument plays the resonator that is already ringing (as a real bowl or drum would)
    let v = null;
    for (const x of this.voices) if (x.active && !(x.fade > 0) && x.note === note && x.inst === P.inst && x.excite === P.excite) { v = x; break; }
    const fresh = !v;
    if (fresh) v = this.alloc();
    v.id = id; v.note = note; v.age = ++this.age; v.held = true; v.sustained = false; v.inst = P.inst; v.excite = P.excite;
    v.vrng = rngStep(this.rng ^ (Math.imul(note + 1, 0x9e3779b1) >>> 0)); this.rng = rngStep(this.rng);
    const force = P.force, hard = clamp(force * (0.55 + 0.45 * v01) + (P.material - 0.5) * 0.3, 0, 1);
    const amp = I.gain * (0.15 + 0.85 * force) * Math.pow(0.2 + 0.8 * v01, 1.3);
    const sizeOct = (0.5 - P.size) * 2 * I.sizeSemis / 12;
    const fNote = 440 * Math.pow(2, (note + I.transpose - 69) / 12 + sizeOct);
    const tune = fNote / (440 * Math.pow(2, (60 - 69) / 12));
    const tMul = Math.pow(2, (P.decay - 0.5) * 4) * Math.pow(2, (P.size - 0.5) * 2 * I.sizeDecay);
    const slope = I.slope[0] + (I.slope[1] - I.slope[0]) * P.material;
    const stretch = 1 + I.stretch * (P.material - 0.5) * 2;
    const ex = P.excite, X = ex === 'rub' ? I.rub : ex === 'breathe' ? I.breathe : null;
    if (fresh) {
      // ---- the modes, for this note, size, material and decay
      let n = 0;
      I.groups.forEach((g, gi) => {
        if (gi >= MAXG) return;
        const f0 = g.base === 'note' ? fNote * (g.mul || 1) : g.base * Math.pow(tune, g.follow || 0);
        const t1 = (g.t1 || I.t1) * tMul;
        const gExc = g.exc == null ? 1 : g.exc, gPan = g.pan || 0;
        g.modes.forEach((m, k) => {
          const ratio = m[0] > 1 ? Math.pow(m[0], stretch) : m[0];
          const pairs = m[3] > 0 ? 2 : 1;
          for (let d = 0; d < pairs; d++) {
            if (n >= MAXM) return;
            const f = f0 * ratio + (d ? m[3] * (0.5 + 0.5 * P.material) : 0);
            if (f >= 0.45 * sr || f <= 10) continue;
            const T = clamp(t1 * m[2] * Math.pow(ratio, -slope) * (d ? 0.9 : 1), 0.005, 120);
            const R = Math.exp(-6.907755278982137 / (T * sr)), w = TAU * f / sr;
            v.R[n] = R; v.w[n] = w; v.c[n] = R * Math.cos(w); v.s[n] = R * Math.sin(w);
            const a = m[1] * (pairs === 2 ? (d ? 0.45 : 0.55) : 1) * gExc;
            v.gi[n] = a;
            const tilt = X && X.tilt ? Math.pow(1 / (k + 1), X.tilt) : 1;
            v.gn[n] = a * Math.sqrt(1 - R * R) * tilt * 40;
            v.gb[n] = I.bloom && k >= I.bloom.from ? a * Math.sqrt(1 - R * R) * 40 : 0;
            const pp = clamp(gPan + I.width * (((n * 0.6180339887498949) % 1) * 2 - 1) * (gPan ? 0.3 : 1), -1, 1);
            v.pl[n] = Math.sqrt(0.5 * (1 - pp)); v.pr[n] = Math.sqrt(0.5 * (1 + pp));
            v.grp[n] = gi; v.re[n] = 0; v.im[n] = 0; n++;
          }
        });
        v.ga[gi] = 1 - Math.exp(-TAU * (2000 + 12000 * hard) / sr);   // the mallet / bead hardness on impacts
        v.gimp[gi] = 0; v.glp[gi] = 0;
      });
      v.n = n; v.ng = Math.min(I.groups.length, MAXG);
      v.nlp = 0; v.nenv = 0; v.phc = 1; v.phs = 0; v.lfc = 1; v.lfs = 0; v.hlp1 = 0; v.hlp2 = 0; v.slp = 0;
    }
    v.amp = amp; v.active = true; v.fade = 0; v.gainNow = 1;
    // ---- the excitation
    // contact time: soft .. hard mallet, never longer than a third of the lowest mode's period (a longer pulse cancels it)
    const f1 = I.groups[0].base === 'note' ? fNote * (I.groups[0].mul || 1) : I.groups[0].base;
    const contact = Math.min(I.contact[0] + (I.contact[1] - I.contact[0]) * hard, (0.33 / f1) * (1 - 0.85 * hard));   // harder = shorter = brighter
    v.pulseN = Math.max(2, Math.round(contact * sr)); v.pulseI = 0; v.pulseAmp = amp * (ex === 'strike' && I.core !== 'particles' ? 1 : 0);
    v.pc = Math.cos(TAU / v.pulseN); v.ps = Math.sin(TAU / v.pulseN); v.pxr = 1; v.pxi = 0;   // the pulse's cosine, by rotation
    v.pulse2 = I.double ? Math.round(I.double[0] * sr) : -1; v.pulse2Amp = I.double ? I.double[1] : 0;
    v.strikeNoise = I.strikeNoise;
    // rub / breathe noise
    v.noiseOn = !!X && I.core !== 'particles'; v.nTarget = v.noiseOn ? 1 : 0;
    if (X && I.core !== 'particles') {
      v.nAtk = 1 - Math.exp(-1 / (X.attack * sr)); v.nRel = 1 - Math.exp(-1 / (X.release * sr));
      v.nlpA = 1 - Math.exp(-TAU * X.lp * (0.6 + 0.8 * P.material) / sr); v.nGain = amp * X.gain * (0.4 + 0.6 * force);
      const rot = ex === 'rub' ? X.rot : 1 / X.period;
      v.rotDepth = ex === 'rub' ? X.rotDepth : X.depth; v.rc = Math.cos(TAU * rot / sr); v.rs = Math.sin(TAU * rot / sr);
      v.air = ex === 'breathe' ? (X.air || 0) * amp : 0;
    } else { v.nGain = 0; v.rotDepth = 0; v.rc = 1; v.rs = 0; v.air = 0; }
    // gong bloom (the shimmer that swells after the hit)
    if (I.bloom && ex === 'strike') {
      const ta = I.bloom.ta, td = I.bloom.td * Math.pow(2, (P.size - 0.5)), tp = Math.log(td / ta) * ta * td / (td - ta);
      v.b1 = 1; v.b2 = 1; v.bd1 = Math.exp(-1 / (td * sr)); v.bd2 = Math.exp(-1 / (ta * sr));
      v.bAmp = amp * I.bloom.amt * force * force / (Math.exp(-tp / td) - Math.exp(-tp / ta));
    } else { v.b1 = 0; v.b2 = 0; v.bd1 = 0; v.bd2 = 0; v.bAmp = 0; }
    // membrane: pitch drop and skin slap
    if (I.glide && ex === 'strike') {
      v.gl = I.glide.amt * force * (0.4 + 0.6 * v01); v.glN = Math.min(I.glide.modes, v.n); v.glDec = Math.exp(-32 / (I.glide.tau * sr)); v.glCount = 0;
    } else { v.gl = 0; v.glN = 0; }
    if (I.slap && ex === 'strike') {
      v.slap = I.slap.level * amp * (0.3 + 0.7 * hard) * 4; v.slapDec = Math.exp(-1 / (I.slap.decay * sr)); v.slapA = 1 - Math.exp(-TAU * I.slap.hp / sr);
    } else { v.slap = 0; v.slapDec = 0; v.slapA = 0; }
    // particles: impact density
    if (I.core === 'particles') {
      const Q = I.particle, sz = Math.pow(2, (P.size - 0.5) * 1.2);
      v.part = true; v.pRate = Q.rate * (0.2 + 0.8 * force) / sr; v.pBody = Q.body; v.pAll = !!Q.all;
      v.pAmp = amp; v.hiss = Q.hiss * amp; v.hA1 = 1 - Math.exp(-TAU * Q.hissHp / sr); v.hA2 = 1 - Math.exp(-TAU * Q.hissLp / sr);
      v.flutter = Q.flutter; v.pFirst = ex === 'strike' && !!Q.all;   // chimes: the first clapper hit sounds at once
      v.pMode = ex;
      if (ex === 'strike') {
        const ta = Q.strike.ta * sz, td = Q.strike.td * sz, tp = Math.log(td / ta) * ta * td / (td - ta);
        v.g1 = 1; v.g2 = 1; v.gd1 = Math.exp(-1 / (td * sr)); v.gd2 = Math.exp(-1 / (ta * sr)); v.gNorm = 1 / (Math.exp(-tp / td) - Math.exp(-tp / ta));
      } else {
        const X2 = ex === 'rub' ? I.rub : I.breathe;
        v.pAmp *= X2.gain || 1; v.hiss *= X2.gain || 1;
        v.g1 = 0; v.g2 = 0; v.nTarget = 1; v.nAtk = 1 - Math.exp(-1 / (X2.attack * sr)); v.nRel = 1 - Math.exp(-1 / (X2.release * sr));
        const per = ex === 'breathe' ? I.breathe.period * sz : 1 / 0.9;
        v.rc = Math.cos(TAU / (per * sr)); v.rs = Math.sin(TAU / (per * sr));
      }
      v.lc = Math.cos(TAU * 0.37 / sr); v.ls = Math.sin(TAU * 0.37 / sr);
    } else v.part = false;
  };

  RECore.prototype.noteOff = function (id) {
    for (const v of this.voices) if (v.active && v.id === id && v.held) { if (this.sustainOn) v.sustained = true; else this.release(v); }
  };
  RECore.prototype.release = function (v) { v.held = false; v.sustained = false; v.nTarget = 0; };
  RECore.prototype.sustain = function (on) {
    this.sustainOn = !!on;
    if (!on) for (const v of this.voices) if (v.active && v.sustained) this.release(v);
  };
  RECore.prototype.panic = function () { for (const v of this.voices) v.active = false; };
  RECore.prototype.activeVoices = function () { let n = 0; for (const v of this.voices) if (v.active) n++; return n; };

  // soft ceiling: untouched below 0.7, then a smooth knee towards 1
  function soft(x) { const a = x < 0 ? -x : x; if (a <= 0.7) return x; const u = (a - 0.7) / 0.3, y = 0.7 + 0.3 * u / (1 + u); return x < 0 ? -y : y; }

  /* render frames [off, off + n) of L and R (written, not added) */
  RECore.prototype.render = function (L, R, off, n) {
    for (let i = 0; i < n; i++) { L[off + i] = 0; R[off + i] = 0; }
    for (const v of this.voices) if (v.active) this.renderVoice(v, L, R, off, n);
    const g = this.p.level;
    for (let i = off; i < off + n; i++) { L[i] = soft(L[i] * g); R[i] = soft(R[i] * g); }
  };

  RECore.prototype.renderVoice = function (v, L, R, off, n) {
    const N = v.n, G = v.ng, re = v.re, im = v.im, c = v.c, s = v.s, gi = v.gi, gn = v.gn, gb = v.gb, pl = v.pl, pr = v.pr, grp = v.grp;
    const gimp = v.gimp, glp = v.glp, ga = v.ga, gx = v.gx;
    let rng = v.vrng, energy = 0, busy = false;
    for (let i = 0; i < n; i++) {
      // ---- membrane pitch drop: the lowest modes' frequency, every 32 samples
      if (v.glN > 0) {
        if (v.glCount === 0) {
          const m = 1 + v.gl;
          for (let k = 0; k < v.glN; k++) { const w = v.w[k] * m; c[k] = v.R[k] * Math.cos(w); s[k] = v.R[k] * Math.sin(w); }
          v.gl *= v.glDec;
          if (v.gl < 1e-5) { v.gl = 0; for (let k = 0; k < v.glN; k++) { c[k] = v.R[k] * Math.cos(v.w[k]); s[k] = v.R[k] * Math.sin(v.w[k]); } v.glN = 0; }
        }
        v.glCount = (v.glCount + 1) & 31;
      }
      // ---- noise
      rng = rngStep(rng); const nz = rng / 2147483648 - 1;
      // ---- the strike pulse (raised cosine, area 1) plus a little contact noise
      let pulse = 0;
      if (v.pulseI < 0) v.pulseI++;   // the gap before a second hit (tingsha's clash)
      else if (v.pulseI < v.pulseN) {
        const shape = (1 - v.pxr) / v.pulseN;
        pulse = v.pulseAmp * shape * (1 + v.strikeNoise * nz * 4);
        const xr = v.pxr * v.pc - v.pxi * v.ps; v.pxi = v.pxr * v.ps + v.pxi * v.pc; v.pxr = xr;
        v.pulseI++;
        if (v.pulseI === v.pulseN && v.pulse2 > 0) { v.pulseI = -v.pulse2; v.pulse2 = -1; v.pulseAmp *= v.pulse2Amp; v.pxr = 1; v.pxi = 0; }
      }
      // ---- rub / breathe noise, with its slow rotation or swell
      let exN = 0, air = 0;
      if (v.nGain > 0) {
        v.nenv += (v.nTarget - v.nenv) * (v.nTarget > v.nenv ? v.nAtk : v.nRel);
        v.nlp += (nz - v.nlp) * v.nlpA;
        const pr2 = v.phc * v.rc - v.phs * v.rs; v.phs = v.phc * v.rs + v.phs * v.rc; v.phc = pr2;
        const mod = v.excite === 'rub' ? 1 + v.rotDepth * v.phs : 1 - v.rotDepth * (0.5 + 0.5 * v.phc);
        exN = v.nGain * v.nenv * v.nlp * mod;
        air = v.air * v.nenv * mod * (nz - v.nlp);
      }
      // ---- gong bloom
      let bl = 0;
      if (v.bAmp > 0) { v.b1 *= v.bd1; v.b2 *= v.bd2; bl = v.bAmp * (v.b1 - v.b2) * nz; }
      // ---- particles
      let hiss = 0;
      if (v.part) {
        let dens;
        if (v.pMode === 'strike') { v.g1 *= v.gd1; v.g2 *= v.gd2; dens = (v.g1 - v.g2) * v.gNorm; if (dens < 0.03 && v.g2 < v.g1 * 0.5) { dens = 0; v.g1 = 0; } }   // the gesture ends: no stray late grains
        else {
          v.nenv += (v.nTarget - v.nenv) * (v.nTarget > v.nenv ? v.nAtk : v.nRel);
          const pr2 = v.phc * v.rc - v.phs * v.rs; v.phs = v.phc * v.rs + v.phs * v.rc; v.phc = pr2;
          const lr = v.lfc * v.lc - v.lfs * v.ls; v.lfs = v.lfc * v.ls + v.lfs * v.lc; v.lfc = lr;
          if (v.pMode === 'breathe') { const h = 0.5 - 0.5 * v.phc; dens = v.nenv * h * h; }
          else dens = v.nenv * (1 - v.flutter * (0.5 + 0.25 * v.phs + 0.25 * v.lfs));
        }
        if (dens > 0.002 || v.pFirst) {
          rng = rngStep(rng);
          if (rng / 4294967296 < v.pRate * dens || v.pFirst) {
            v.pFirst = false;
            rng = rngStep(rng); const u = rng / 4294967296; rng = rngStep(rng); const u2 = rng / 4294967296;
            const A = v.pAmp * (0.25 + 0.75 * u * u);
            if (v.pAll) gimp[Math.min(G - 1, Math.floor(u2 * G))] += A;
            else { gimp[1 + Math.min(G - 2, Math.floor(u2 * (G - 1)))] += A; gimp[0] += A * v.pBody; }
          }
          v.hlp1 += (nz - v.hlp1) * v.hA1; const hp = nz - v.hlp1; v.hlp2 += (hp - v.hlp2) * v.hA2;
          hiss = v.hiss * dens * v.hlp2;
          busy = true;
        }
      }
      for (let g = 0; g < G; g++) { glp[g] += (gimp[g] - glp[g]) * ga[g]; gimp[g] = 0; gx[g] = glp[g]; }
      // ---- the modes
      let l = 0, r = 0;
      for (let k = 0; k < N; k++) {
        const x = gi[k] * (pulse + gx[grp[k]]) + gn[k] * exN + gb[k] * bl;
        const a = re[k], b = im[k];
        re[k] = c[k] * a - s[k] * b + x; const y = s[k] * a + c[k] * b; im[k] = y;
        l += y * pl[k]; r += y * pr[k];
      }
      // ---- skin slap
      if (v.slap > 1e-6) { v.slp += (nz - v.slp) * v.slapA; const sl = v.slap * (nz - v.slp); l += sl; r += sl; v.slap *= v.slapDec; }
      l += air + hiss; r += air + hiss * 0.8;
      if (v.fade > 0) { v.gainNow -= v.gainNow * v.fade; l *= v.gainNow; r *= v.gainNow; }
      L[off + i] += l * 0.25; R[off + i] += r * 0.25;
    }
    v.vrng = rng;
    for (let k = 0; k < N; k++) energy += (re[k] < 0 ? -re[k] : re[k]) + (im[k] < 0 ? -im[k] : im[k]);
    for (let g = 0; g < G; g++) energy += glp[g] < 0 ? -glp[g] : glp[g];
    const exciting = v.pulseI < v.pulseN || v.held || v.nenv > 1e-4 || (v.bAmp > 0 && v.b1 > 1e-4) || (v.part && v.pMode === 'strike' && v.g1 > 1e-4) || busy;
    if ((!exciting && energy < 3e-5) || (v.fade > 0 && v.gainNow < 1e-3)) { v.active = false; v.fade = 0; }
  };

  /* ---------------- AudioWorklet ---------------- */
  if (typeof AudioWorkletProcessor !== 'undefined' && typeof registerProcessor === 'function') {
    class ResonantElements extends AudioWorkletProcessor {
      constructor() {
        super(); this.core = new RECore(sampleRate, 0x5eed1234); this.q = [];
        this.port.onmessage = (e) => {
          const m = e.data || {};
          if (m.type === 'params') this.core.setParams(m.p || {});
          else if (m.type === 'panic') { this.q.length = 0; this.core.panic(); }
          else { this.q.push(m); this.q.sort((a, b) => (a.time || 0) - (b.time || 0)); }
        };
      }
      process(inputs, outputs) {
        const o = outputs[0], L = o[0], R = o[1] || o[0], n = L.length, f0 = currentFrame;
        let pos = 0;
        while (this.q.length) {
          const at = Math.round((this.q[0].time || 0) * sampleRate) - f0;
          if (at >= n) break;
          const k = Math.max(pos, at);
          if (k > pos) { this.core.render(L, R, pos, k - pos); pos = k; }
          const m = this.q.shift();
          if (m.type === 'on') this.core.noteOn(m.id, m.note, m.vel);
          else if (m.type === 'off') this.core.noteOff(m.id);
          else if (m.type === 'sustain') this.core.sustain(m.on);
        }
        if (pos < n) {
          if (this.core.activeVoices() === 0) { L.fill(0, pos); if (R !== L) R.fill(0, pos); }
          else this.core.render(L, R, pos, n - pos);
        }
        return true;
      }
    }
    registerProcessor('resonant-elements', ResonantElements);
  }
  if (typeof module !== 'undefined' && module.exports) module.exports = { RECore, INSTRUMENTS, EXCITES, DEFAULT_PARAMS };
  else root.ResonantElementsDSP = { RECore, INSTRUMENTS, EXCITES, DEFAULT_PARAMS };
})(typeof globalThis !== 'undefined' ? globalThis : this);
