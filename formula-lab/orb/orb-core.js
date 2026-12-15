/* ORB core (trial 60): where the point is, and how much of each engine it plays. The page and the plugin use the same
   arithmetic (own sine and exp; no Math.sin / Math.random), so a path at a given beat lands on the same spot in both.
   Corners: 0 top left, 1 top right, 2 bottom left, 3 bottom right (y = 0 at the top).
   A path is a curve in 3D (x, y across the pad, z into it): the flat ones have z = 0; the helix, the attractors and the wavetable
   are seen tilted (TILT turns them toward you), then turned (ROTATE) and scaled (SIZE) around the X / Y point.
   MOTION: SMOOTH follows the curve; SEQ STEPS lands on the curve once per SEQ step and glides (GLIDE) to the next, until the loop
   comes round again. One loop of the curve = DIVISION. */
(function (root) {
  'use strict';
  const PI = 3.141592653589793, TAU = 6.283185307179586, HPI = 1.5707963267948966, LN2 = 0.6931471805599453;
  function sin(x) {
    const k = Math.floor(x / TAU + 0.5); let r = x - k * TAU;
    if (r > HPI) r = PI - r; else if (r < -HPI) r = -PI - r;
    const z = r * r;
    return r * (1 + z * (-1 / 6 + z * (1 / 120 + z * (-1 / 5040 + z * (1 / 362880 + z * (-1 / 39916800 + z * (1 / 6227020800 + z * (-1 / 1307674368000))))))));
  }
  const cos = (x) => sin(x + HPI);
  function exp(x) {
    if (x < -700) return 0; if (x > 700) x = 700;
    const k = Math.floor(x / LN2 + 0.5), r = x - k * LN2;
    let p = 1; for (let i = 14; i >= 1; i--) p = 1 + r * p / i;
    if (k > 0) for (let i = 0; i < k; i++) p *= 2; else for (let i = 0; i < -k; i++) p *= 0.5;
    return p;
  }
  function log(x) {
    if (!(x > 0)) return -745; let k = 0; while (x > 2) { x *= 0.5; k++; } while (x < 1) { x *= 2; k--; }
    const t = (x - 1) / (x + 1), z = t * t; let p = 1 / 19; for (let i = 17; i >= 1; i -= 2) p = 1 / i + z * p;
    return k * LN2 + 2 * t * p;
  }
  const rngStep = (s) => (Math.imul(s, 1664525) + 1013904223) >>> 0;
  const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
  const num = (v, d) => (typeof v === 'number' && isFinite(v) ? v : d);

  const SHAPES = ['circle', 'figure8', 'lissajous', 'star', 'rose', 'archimedean', 'fermat', 'vogel', 'doyle', 'hyperbolic', 'logarithmic', 'helix',
    'nielsen', 'doppler', 'galactic', 'lorenz', 'rossler', 'aizawa', 'thomas', 'chaos', 'drawn', 'wavetable', 'oscillator'];
  const SHAPE_NAMES = ['CIRCLE', 'FIGURE 8', 'LISSAJOUS 3:2', 'STAR', 'ROSE', 'ARCHIMEDEAN SPIRAL', 'FERMAT SPIRAL', 'VOGEL SPIRAL (SUNFLOWER)', 'DOYLE SPIRAL',
    'HYPERBOLIC SPIRAL', 'LOGARITHMIC SPIRAL', 'HELIX', 'NIELSEN SPIRAL', 'DOPPLER SPIRAL', 'GALACTIC SPIRAL', 'LORENZ ATTRACTOR', 'RÖSSLER ATTRACTOR',
    'AIZAWA ATTRACTOR', 'THOMAS ATTRACTOR', 'CHAOS', 'DRAWN', 'WAVETABLE', 'OSCILLATOR'];
  const GROUPS = [['SHAPES', [0, 1, 2, 3, 4]], ['SPIRALS', [5, 6, 7, 8, 9, 10, 11, 12, 13, 14]], ['ATTRACTORS', [15, 16, 17, 18, 19]], ['YOURS', [20, 21, 22]]];
  const ATT = [15, 16, 17, 18], DEEP = [11, 15, 16, 17, 18, 21];   // the attractors; the shapes seen in 3D
  const CHAOS = 19, DRAWN = 20, WAVE = 21, OSC = 22;
  const OSC_WAVES = ['sine', 'triangle', 'saw', 'square'], OSC_DEF = { wave: 0, ratio: 2, index: 0, pd: 0, fold: 0, xmod: 0, sub: 0, phase: 0.25, link: '' };
  const DIRS = ['forward', 'reverse', 'pingpong'];
  const DIVS = [16, 8, 4, 2, 1, 0.5, 0.25], DIV_NAMES = ['16 BARS', '8 BARS', '4 BARS', '2 BARS', '1 BAR', '1/2', '1/4'];   // one loop
  const STEPS = [1, 0.5, 0.25, 0.125], STEP_NAMES = ['1/4', '1/8', '1/16', '1/32'];   // SEQ STEPS: beats per step
  const MAXP = 64, MAXW = 256, ATT_N = 256, TAB = 512;   // drawn points; wavetable path points; attractor steps per loop; curve table points
  const ENGINES = ['m', 'w', 'f', 'e'], ENGINE_NAMES = { m: 'MOSAIC', w: 'WT', f: 'FORMULA', e: 'ELEMENTS' };
  const DEF = { on: false, x: 0.5, y: 0.5, orbit: false, shape: 0, dir: 0, div: 3, motion: 0, step: 2, size: 1, rot: 0, tilt: 0, chaos: 0, glide: 0.3, focus: 0.5,
    draw: [], wt: '', path: [], osc: OSC_DEF, corners: ['m', 'w', 'f', 'e'], view: 'star', repeats: 4 };

  // a number in -1..1 for step i >= 0 (salt: which use)
  function hash(i, salt) { let u = (Math.imul(i + 1, 0x9e3779b1) ^ Math.imul(salt + 3, 0x85ebca6b)) >>> 0; u = rngStep(rngStep(u)); return u / 2147483648 - 1; }
  // smooth noise at s >= 0 (in steps): cosine between hashed steps
  function noise(s, salt) { const i = Math.floor(s), f = s - i, e = 0.5 - 0.5 * cos(PI * f), a = hash(i, salt); return a + (hash(i + 1, salt) - a) * e; }

  /* ---- the curves, built once from their formulas (u: 0..1 along the curve), then fitted into -1..1 keeping their shape ---- */
  function fit(P, n) {   // P: x y z triplets
    let m = 1e-9; for (let i = 0; i < 3 * n; i++) { const a = P[i] < 0 ? -P[i] : P[i]; if (a > m) m = a; }
    for (let i = 0; i < 3 * n; i++) P[i] /= m; return P;
  }
  function curve(fn, n) { const P = new Float64Array(3 * n), o = [0, 0, 0]; for (let i = 0; i < n; i++) { fn(i / (n - 1), o, i); P[3 * i] = o[0]; P[3 * i + 1] = o[1]; P[3 * i + 2] = o[2]; } return fit(P, n); }
  // the sine and cosine integrals by Simpson steps from t = 1.5 (Si(1.5), Ci(1.5) known), for Nielsen's spiral x = ci(t), y = si(t)
  function nielsen() {
    const n = TAB, t0 = 1.5, t1 = 30, h = (t1 - t0) / (n - 1), sub = 8, P = new Float64Array(3 * n);
    let si = 1.3246835311721528 - HPI, ci = 0.4703563171953999, t = t0;
    for (let i = 0; i < n; i++) {
      P[3 * i] = ci; P[3 * i + 1] = -si; P[3 * i + 2] = 0;
      const d = h / sub;
      for (let k = 0; k < sub; k++) { const a = t, m = t + d / 2, b = t + d;
        ci += d / 6 * (cos(a) / a + 4 * cos(m) / m + cos(b) / b); si += d / 6 * (sin(a) / a + 4 * sin(m) / m + sin(b) / b); t = b; }
    }
    return fit(P, n);   // it winds in to the centre (ci, si -> 0)
  }
  const GOLD = PI * (3 - Math.sqrt(5));
  const TABLES = {
    5: curve((u, o) => { const th = u * 6 * TAU; o[0] = u * sin(th); o[1] = -u * cos(th); o[2] = 0; }, TAB),                                        // r = a θ
    6: curve((u, o) => { const v = 2 * u - 1, a = v < 0 ? -v : v, r = Math.sqrt(a), th = a * 5 * TAU, s = v < 0 ? -1 : 1; o[0] = s * r * sin(th); o[1] = -s * r * cos(th); o[2] = 0; }, TAB),   // r² = a² θ, both arms
    7: curve((u, o, i) => { const a = Math.floor(i / 6), j = a % 2 ? 5 - i % 6 : i % 6, n = a + 21 * j, r = Math.sqrt((n + 0.5) / 126), th = n * GOLD; o[0] = r * sin(th); o[1] = -r * cos(th); o[2] = 0; }, 126),   // seed n at r = √n, n × golden angle, along its 21 arms
    8: curve((u, o, i) => { const j = Math.floor(i / 11), k = j % 2 ? 10 - i % 11 : i % 11, r = exp(0.24 * (k - 10)), th = k * 0.42 + j * TAU / 7; o[0] = r * sin(th); o[1] = -r * cos(th); o[2] = 0; }, 77),   // circles packed on 7 log-spiral arms, out along one, in along the next
    9: curve((u, o) => { const th = 1.5 + u * 4 * TAU, r = 1.5 / th; o[0] = r * sin(th); o[1] = -r * cos(th); o[2] = 0; }, TAB),                       // r = a / θ
    10: curve((u, o) => { const th = (u - 1) * 5 * TAU, r = exp(0.09 * th); o[0] = r * sin(th); o[1] = -r * cos(th); o[2] = 0; }, TAB),                // r = e^(b θ)
    11: curve((u, o) => { const th = u * 6 * TAU; o[0] = 2 * u - 1; o[1] = 0.45 * sin(th); o[2] = 0.45 * cos(th); }, TAB),                             // a coil along the pad
    12: nielsen(),
    13: curve((u, o) => { const t = u * 6 * TAU; o[0] = t * cos(t) + 1.25 * t; o[1] = t * sin(t); o[2] = 0; }, TAB),                                  // a spiral drifting as it grows
    14: curve((u, o) => { const arm = u < 0.5 ? 0 : 1, v = arm ? 2 * u - 1 : 1 - 2 * u, th = v * 1.6 * TAU, r = 0.12 + exp(0.18 * th) * 0.04;
      const a = th + arm * PI; o[0] = r * sin(a); o[1] = -r * cos(a) * 0.82; o[2] = 0; }, TAB)                                                        // two arms: in along one, out along the other
  };
  // Doppler: centre the drift on the pad
  { const T = TABLES[13], n = T.length / 3; let lo = 1e9, hi = -1e9; for (let i = 0; i < n; i++) { lo = Math.min(lo, T[3 * i]); hi = Math.max(hi, T[3 * i]); } for (let i = 0; i < n; i++) T[3 * i] -= (lo + hi) / 2; fit(T, n); }

  // the settings, made safe (what a patch carries)
  function sane(o) {
    const q = Object.assign({}, DEF, o || {});
    q.on = !!q.on; q.orbit = !!q.orbit; q.x = clamp(num(+q.x, 0.5), 0, 1); q.y = clamp(num(+q.y, 0.5), 0, 1);
    q.shape = clamp(Math.round(num(+q.shape, 0)), 0, SHAPES.length - 1); q.dir = clamp(Math.round(num(+q.dir, 0)), 0, 2);
    q.div = clamp(Math.round(num(+q.div, 3)), 0, DIVS.length - 1); q.step = clamp(Math.round(num(+q.step, 2)), 0, STEPS.length - 1); q.motion = q.motion ? 1 : 0;
    q.size = clamp(num(+q.size, 1), 0, 1); q.rot = clamp(num(+q.rot, 0), -180, 180); q.tilt = clamp(num(+q.tilt, 0), -90, 90);
    q.chaos = clamp(num(+q.chaos, 0), 0, 1); q.glide = clamp(num(+q.glide, 0.3), 0, 1); q.focus = clamp(num(+q.focus, 0.5), 0, 1);
    const arr = (a, n, m) => { const r = Array.isArray(a) ? a.slice(0, n * m).map((v) => clamp(num(+v, 0), -1, 1)) : []; r.length -= r.length % m; return r; };
    { const s = Object.assign({}, OSC_DEF, q.osc && typeof q.osc === 'object' ? q.osc : {}); s.wave = clamp(Math.round(num(+s.wave, 0)), 0, 3); s.ratio = clamp(num(+s.ratio, 2), 0.25, 8);
      s.index = clamp(num(+s.index, 0), 0, 8); s.pd = clamp(num(+s.pd, 0), 0, 1); s.fold = clamp(num(+s.fold, 0), 0, 1); s.xmod = clamp(num(+s.xmod, 0), 0, 1); s.sub = clamp(num(+s.sub, 0), 0, 1);
      s.phase = clamp(num(+s.phase, 0.25), 0, 1); s.link = s.link === 'A' || s.link === 'B' ? s.link : ''; q.osc = s; }
    q.draw = arr(q.draw, MAXP, 2); q.path = arr(q.path, MAXW, 3); q.wt = typeof q.wt === 'string' ? q.wt.slice(0, 40) : '';
    if (!Array.isArray(q.corners) || q.corners.length !== 4 || q.corners.some((c) => ENGINES.indexOf(c) < 0) || new Set(q.corners).size !== 4) q.corners = DEF.corners.slice();
/*F{*//*Q4*/    q.skin = q.skin === 'spiral4' ? 'spiral4' : 'grid';
/*}F*//*F{*//*SL*/    q.bloom = clamp(num(+q.bloom, 0.5), 0, 1); q.breathe = clamp(num(+q.breathe, 0), 0, 1); q.petals = q.petals >= 3 ? clamp(Math.round(num(+q.petals, 0)), 3, 8) : 0;
/*}F*//*F{*//*S8*/    const kal = q.view === 'kaleido' || q.view === 'dust' ? q.view : '';
/*}F*/    if (['star', 'rings', 'off'].indexOf(q.view) < 0) q.view = 'star';/*F{*//*S8*/
    // trial 68: the STAR view as the SOLAR SPECTROSCOPE (WAVE, SPIN, DEPTH); the eye at ETHER
    if (kal) q.view = kal; q.dSharp = clamp(num(+q.dSharp, 0.28), 0.2, 0.55); q.dSpread = clamp(num(+q.dSpread, 1.05), 0.4, 2.2); q.dNest = q.dNest !== false;   // DUST
    q.kFolds = [4, 8, 12].indexOf(+q.kFolds) >= 0 ? +q.kFolds : 8; q.kDepth = clamp(num(+q.kDepth, 0.55), 0.2, 0.9); q.kTrails = q.kTrails !== false;   // KALEIDO
    q.stWave = clamp(num(+q.stWave, 0.5), 0, 1); q.stSpin = clamp(num(+q.stSpin, 0), 0, 1); q.stDepth = clamp(num(+q.stDepth, 0.54), 0.3, 0.85); q.eye = q.eye !== false;
/*}F*/ q.repeats = clamp(Math.round(num(+q.repeats, 4)), 1, 16);
    return q;
  }

  /* ---- the path ---- */
  function Orbit() {
    this.dx = new Float64Array(MAXP); this.dy = new Float64Array(MAXP); this.dn = 0;
    this.w = new Float64Array(3 * MAXW); this.wn = 0;
    this.ox = 0; this.oy = 0; this.oz = 0; this.out = new Float64Array(2); this.a = new Float64Array(3); this.b = new Float64Array(3);
    this.px0 = 0; this.py0 = 0; this.pz0 = 0; this.px1 = 0; this.py1 = 0; this.pz1 = 0;
    this.reset();
  }
  Orbit.prototype.reset = function () { this.s0 = 1; this.s1 = 1; this.s2 = 1; this.done = 0; this.shapeWas = -1; this.stepWas = -2; };
  Orbit.prototype.setDraw = function (d) { this.dn = 0; if (d) for (let i = 0; i + 1 < d.length && this.dn < MAXP; i += 2) { this.dx[this.dn] = d[i]; this.dy[this.dn] = d[i + 1]; this.dn++; } };
  Orbit.prototype.setPath = function (p) { this.wn = 0; if (p) for (let i = 0; i + 2 < p.length && this.wn < MAXW; i += 3) { this.w[3 * this.wn] = p[i]; this.w[3 * this.wn + 1] = p[i + 1]; this.w[3 * this.wn + 2] = p[i + 2]; this.wn++; } };
  // along a table of n points at phase p (closed: the last point joins the first)
  Orbit.prototype.along = function (P, n, p, closed) {
    const m = closed ? n : n - 1, s = p * m, j = Math.floor(s) % m, f = s - Math.floor(s), j2 = closed ? (j + 1) % n : j + 1;
    this.ox = P[3 * j] + (P[3 * j2] - P[3 * j]) * f; this.oy = P[3 * j + 1] + (P[3 * j2 + 1] - P[3 * j + 1]) * f; this.oz = P[3 * j + 2] + (P[3 * j2 + 2] - P[3 * j + 2]) * f;
  };
  // a curve at phase p (0..1)
  Orbit.prototype.shape = function (k, p) {
    const th = TAU * p; this.oz = 0;
    if (k === 0) { this.ox = sin(th); this.oy = -cos(th); }
    else if (k === 1) { this.ox = sin(th); this.oy = sin(2 * th); }
    else if (k === 2) { this.ox = sin(3 * th); this.oy = sin(2 * th); }
    else if (k === 3) { const s = p * 5, j = Math.floor(s), f = s - j, a0 = -HPI + j * 4 * PI / 5, a1 = a0 + 4 * PI / 5;
      const x0 = cos(a0), y0 = sin(a0); this.ox = x0 + (cos(a1) - x0) * f; this.oy = y0 + (sin(a1) - y0) * f; }
    else if (k === 4) { const r = cos(3 * th); this.ox = r * sin(th); this.oy = -r * cos(th); }
    else if (TABLES[k]) { const T = TABLES[k]; this.along(T, T.length / 3, p, k === 7 || k === 8); }
    else if (k === DRAWN && this.dn >= 2) { const n = this.dn, s = p * n, j = Math.floor(s) % n, f = s - Math.floor(s), j2 = (j + 1) % n;
      this.ox = this.dx[j] + (this.dx[j2] - this.dx[j]) * f; this.oy = this.dy[j] + (this.dy[j2] - this.dy[j]) * f; }
    else if (k === WAVE && this.wn >= 2) this.along(this.w, this.wn, p, false);
    else { this.ox = 0; this.oy = 0; }
  };
  /* the OSCILLATOR path: X is one oscillator, Y another at RATIO (an oscilloscope's picture of the two), at phase t (in cycles,
     unwrapped, so a ratio that is not whole keeps drifting instead of jumping). PD bends the phase, FM INDEX lets X push Y's phase,
     XMOD lets Y push X back, FOLD folds both, SUB mixes in a loop an octave down (so the picture takes two cycles to close). */
  function oscWave(w, ph, pd) {
    let f = ph - Math.floor(ph);
    if (pd > 0) { const m = 0.5 - 0.45 * pd; f = f < m ? f * 0.5 / m : 0.5 + (f - m) * 0.5 / (1 - m); }
    if (w === 0) return sin(TAU * f);
    if (w === 1) return f < 0.25 ? 4 * f : f < 0.75 ? 2 - 4 * f : 4 * f - 4;
    if (w === 2) return 2 * f - 1;
    const v = 3 * sin(TAU * f); return v > 1 ? 1 : v < -1 ? -1 : v;   // a square with rounded edges (the point does not teleport)
  }
  const fold = (v, a) => (a > 0 ? sin(HPI * v * (1 + 4 * a)) : v);
  Orbit.prototype.osc = function (q, t) {
    const yb = oscWave(q.wave, q.ratio * t + q.phase + q.index * 0.25 * sin(TAU * t) / TAU * 2, q.pd);
    let x = oscWave(q.wave, t + q.xmod * 0.25 * yb, q.pd), y = oscWave(q.wave, q.ratio * t + q.phase + q.index * 0.25 * sin(TAU * t + q.xmod * yb) / TAU * 2, q.pd);
    if (q.sub > 0) { x = (1 - q.sub) * x + q.sub * sin(PI * t); y = (1 - q.sub) * y + q.sub * cos(PI * t); }
    this.ox = fold(x, q.fold); this.oy = -fold(y, q.fold); this.oz = 0;
  };

  // LINK: the oscillator settings of MOSAIC layer A or B (wave, FM ratio and index, PD depth, fold, xmod, sub), live
  function linkOsc(q, st) {
    if (!q.link || !st || !st.layers || !st.layers[q.link]) return q;
    const L = st.layers[q.link], o = (L.osc && L.osc[0]) || {}, w = String(o.wave || 'sine');
    return Object.assign({}, q, { wave: w === 'triangle' ? 1 : w === 'saw' ? 2 : w === 'square' || w === 'pulse' ? 3 : 0, ratio: clamp(num(+L.fmRatio, q.ratio), 0.25, 8),
      index: clamp(num(+L.fmIndex, q.index), 0, 8), pd: clamp(num(+L.pdDepth, q.pd), 0, 1), fold: clamp(num(+o.fold, 0), 0, 1), xmod: clamp(num(+o.xmod, 0), 0, 1), sub: clamp(num(+o.sub, 0), 0, 1) });
  }

  // the attractors' rates of change
  function att(k, x, y, z, o) {
    if (k === 15) { o[0] = 10 * (y - x); o[1] = x * (28 - z) - y; o[2] = x * y - 8 / 3 * z; }
    else if (k === 16) { o[0] = -y - z; o[1] = x + 0.2 * y; o[2] = 0.2 + z * (x - 5.7); }
    else if (k === 17) { o[0] = (z - 0.7) * x - 3.5 * y; o[1] = 3.5 * x + (z - 0.7) * y; o[2] = 0.6 + 0.95 * z - z * z * z / 3 - (x * x + y * y) * (1 + 0.25 * z) + 0.1 * z * x * x * x; }
    else { o[0] = sin(y) - 0.208186 * x; o[1] = sin(z) - 0.208186 * y; o[2] = sin(x) - 0.208186 * z; }
  }
  const ATT_T = { 15: 1.6, 16: 6.1, 17: 5, 18: 40 }, ATT_SETTLE = 32;   // time for one loop; loops run before it starts (so it begins on its shape)   // the attractor's time for one loop
  Orbit.prototype.attStep = function (k) {   // one step of 1/ATT_N loop (midpoint)
    const h = ATT_T[k] / ATT_N, x = this.s0, y = this.s1, z = this.s2, d = this.a, e = this.b;
    att(k, x, y, z, d); att(k, x + 0.5 * h * d[0], y + 0.5 * h * d[1], z + 0.5 * h * d[2], e);
    this.s0 = x + h * e[0]; this.s1 = y + h * e[1]; this.s2 = z + h * e[2];
  };
  Orbit.prototype.attStart = function (k) {
    if (k === 15) { this.s0 = 1; this.s1 = 1; this.s2 = 20; } else if (k === 16) { this.s0 = 1; this.s1 = 1; this.s2 = 0; }
    else if (k === 17) { this.s0 = 0.1; this.s1 = 0; this.s2 = 0; } else { this.s0 = 1.1; this.s1 = 1.1; this.s2 = -0.01; }
    for (let i = 0; i < ATT_SETTLE * ATT_N; i++) this.attStep(k);
  };
  Orbit.prototype.attPos = function (k) {
    const x = this.s0, y = this.s1, z = this.s2;
    if (k === 15) { this.ox = x / 20; this.oy = -(z - 24) / 20; this.oz = y / 27; }
    else if (k === 16) { this.ox = x / 11; this.oy = -y / 11; this.oz = z / 12 - 0.5; }
    else if (k === 17) { this.ox = x / 1.6; this.oy = -(z - 0.6) / 1.5; this.oz = y / 1.6; }
    else { this.ox = x / 4; this.oy = -y / 4; this.oz = z / 4; }
    this.ox = clamp(this.ox, -1.3, 1.3); this.oy = clamp(this.oy, -1.3, 1.3); this.oz = clamp(this.oz, -1.3, 1.3);
  };
  // the attractor at loop step `target` (it runs on from where it was; a new shape, a jump back or a long jump runs the last 64 loops again)
  Orbit.prototype.attAt = function (k, target) {
    if (k !== this.shapeWas || target < this.done || target - this.done > 64 * ATT_N) { this.attStart(k); this.done = target > 64 * ATT_N ? target - 64 * ATT_N : 0; this.shapeWas = k; }
    while (this.done < target) { this.attStep(k); this.done++; }
    this.attPos(k);
  };
  // the curve (before X / Y, size and turn) at a beat, into ox oy oz
  Orbit.prototype.raw = function (o, beat) {
    const k = o.shape, ph = beat / (4 * DIVS[o.div]);
    if (ATT.indexOf(k) >= 0) this.attAt(k, Math.floor(ph * ATT_N));
    else if (k === OSC) this.osc(o.osc, o.dir === 1 ? -ph : o.dir === 2 ? (ph / 2 - Math.floor(ph / 2) < 0.5 ? 2 * (ph / 2 - Math.floor(ph / 2)) : 2 - 2 * (ph / 2 - Math.floor(ph / 2))) : ph);
    else if (k === CHAOS) { this.ox = 0.75 * noise(ph * 4, 21) + 0.35 * noise(ph * 9.3 + 0.37, 23); this.oy = 0.75 * noise(ph * 4.6 + 0.5, 22) + 0.35 * noise(ph * 10.1 + 0.71, 24); this.oz = 0; }   // two wanderings each way: it never repeats, and it curves
    else { let p = ph - Math.floor(ph); if (o.dir === 1) p = 1 - p; else if (o.dir === 2) { const q = ph / 2 - Math.floor(ph / 2); p = q < 0.5 ? 2 * q : 2 - 2 * q; } /*F{*//*SL*/if (k >= SACRED0) this.sacred(o, k, p, ph); else /*}F*/this.shape(k, p); }
  };
  Orbit.prototype.at = function (o, beat) {
    let px = o.x, py = o.y;
    if (o.orbit) {
      let ox, oy, oz;
      if (o.motion) {   // SEQ STEPS: on the curve at each step, gliding from the last
        const sb = STEPS[o.step], q = Math.floor(beat / sb), f = beat / sb - q;
        if (q !== this.stepWas || o.shape !== this.stepShape) {
          if (q === this.stepWas + 1 && o.shape === this.stepShape) { this.px0 = this.px1; this.py0 = this.py1; this.pz0 = this.pz1; }
          else { this.raw(o, q > 0 ? (q - 1) * sb : 0); this.px0 = this.ox; this.py0 = this.oy; this.pz0 = this.oz; }
          this.raw(o, q * sb); this.px1 = this.ox; this.py1 = this.oy; this.pz1 = this.oz; this.stepWas = q; this.stepShape = o.shape;
        }
        const g = o.glide, e = g <= 0 || f >= g ? 1 : 0.5 - 0.5 * cos(PI * f / g);
        ox = this.px0 + (this.px1 - this.px0) * e; oy = this.py0 + (this.py1 - this.py0) * e; oz = this.pz0 + (this.pz1 - this.pz0) * e;
      } else { this.raw(o, beat); ox = this.ox; oy = this.oy; oz = this.oz; }
      const ph = beat / (4 * DIVS[o.div]);
      if (o.chaos > 0) { ox += o.chaos * noise(ph * 8, 31); oy += o.chaos * noise(ph * 8, 32); }
      return this.place(o, ox, oy, oz);
    }
    this.out[0] = clamp(px, 0, 1); this.out[1] = clamp(py, 0, 1); return this.out;
  };
  // a curve point onto the pad: seen in 3D (the deep shapes a little from the side and above, then TILT), turned, sized, around X / Y
  Orbit.prototype.place = function (o, ox, oy, oz) {
    if (DEEP.indexOf(o.shape) >= 0) { const yw = 0.45, a = ox * cos(yw) + oz * sin(yw); oz = oz * cos(yw) - ox * sin(yw); ox = a; }
    const tl = (o.tilt + (DEEP.indexOf(o.shape) >= 0 ? 28 : 0)) * PI / 180, ct = cos(tl), st = sin(tl), yy = oy * ct - oz * st;
    const r = o.rot * PI / 180, cr = cos(r), sr = sin(r);
    this.out[0] = clamp(o.x + 0.5 * o.size * (ox * cr - yy * sr), 0, 1); this.out[1] = clamp(o.y + 0.5 * o.size * (ox * sr + yy * cr), 0, 1); return this.out;
  };
  // an attractor's whole form (for the picture): `loops` loops from where it settles, every `every` steps, as pad points x y ...
  Orbit.prototype.form = function (o, loops, every) {
    const k = o.shape, out = []; if (ATT.indexOf(k) < 0) return out;
    this.attStart(k); const n = loops * ATT_N;
    for (let i = 0; i < n; i++) { this.attStep(k); if (i % every === 0) { this.attPos(k); const p = this.place(o, this.ox, this.oy, this.oz); out.push(p[0], p[1]); } }
    this.shapeWas = -1; return out;
  };

  /* how much of each engine: bilinear weights at the point, sharpened by FOCUS (each weight to the power 1 + 4 x FOCUS: 0 is
     the gentle blend, 1 lets the nearest corner take over), shared out over the corners whose engine is on (equal power, so the
     loudness stays even); g[k] is the gain for corner k. With no engine on in reach, the ones that are on share equally. */
  function gains(x, y, active, g, focus) {
    const e = 1 + 4 * (focus === undefined ? 0 : focus), pw = (w) => (w <= 0 ? 0 : exp(e * log(w)));
    const w0 = pw((1 - x) * (1 - y)), w1 = pw(x * (1 - y)), w2 = pw((1 - x) * y), w3 = pw(x * y); let s = 0, n = 0;
    g[0] = active[0] ? w0 : 0; g[1] = active[1] ? w1 : 0; g[2] = active[2] ? w2 : 0; g[3] = active[3] ? w3 : 0;
    for (let k = 0; k < 4; k++) { s += g[k]; if (active[k]) n++; }
    for (let k = 0; k < 4; k++) g[k] = s > 1e-9 ? Math.sqrt(g[k] / s) : active[k] ? Math.sqrt(1 / n) : 0;
    return g;
  }

  /* a wavetable as a path: `frames` of its frames, each read across in `points` points and stacked into the pad (a waterfall),
     back and forth so the path is continuous. frame(m) gives the wave at morph m (0..1). */
  function wavePath(frame, frames, points) {
    frames = frames || 12; points = points || Math.floor(MAXW / frames); const out = [];
    for (let f = 0; f < frames; f++) {
      const w = frame(f / (frames - 1)), N = w.length, z = 2 * f / (frames - 1) - 1;
      for (let i = 0; i < points; i++) { const j = f % 2 ? points - 1 - i : i, u = j / (points - 1), v = w[Math.min(N - 1, Math.floor(u * (N - 1)))];
        out.push(+(2 * u - 1).toFixed(4), +(-0.55 * clamp(v, -1, 1)).toFixed(4), +z.toFixed(4)); }
    }
    return out;
  }

/*F{*//*SL*/
  /* trial 66: the SACRED shapes, each from its exact construction; the point runs only along the figure's own circles, arcs and lines
     (from one part to the next along arcs that are part of the figure: no added strokes, no jumps). BLOOM 50 % is the figure as drawn;
     BREATHE swings BLOOM once per loop; PETALS sets the count where a figure has one (0 = its own). Six spirals are off the menu (VOGEL,
     DOYLE, HYPERBOLIC, HELIX, NIELSEN, DOPPLER: too alike); a patch that has one still shows and plays it.
     SEED OF LIFE: the centre circle r and six of r centred on it at θ = i·60° (BLOOM: every circle's radius about its own centre).
     FLOWER OF LIFE: the same rule two rings out (19 circles) and the circle round them. METATRON'S CUBE: 13 touching circles (centres at
     2r and 4r, θ = i·60° − 90°) and the 78 lines between the centres, each line once (every centre has 12: an Euler circuit).
     NESTED VESICA: concentric 1.5 2.5 3.5 4.5; pairs centred ±1.5 above and below with radius 1 2 3 (each touches a concentric circle
     from inside). VESICA CHAIN: five circles through each other's centres. ROSETTE: the centre circle r held by circles of 2r centred r
     away on the diagonals. PINWHEEL: R, R/2, R/4 circles; each arm half an R/2 out to the rim, half an R/4 back, half an R/4 home.
     GOLDEN MANDALA: arms of golden quarter arcs (×φ each) out to the
     circle round them. WHIRLPOOL: golden log spirals (r = φ^(−2θ/π)) in from the rim. TWISTED TORUS: ellipses with one long radius,
     the short one easing in, each turned 1/28 of a half turn further (BLOOM: the hollow). RIBBON WAVE: 24 contour lines of a tapering
     wave, all from one top point to one bottom point: down one, up the next (BLOOM: the width).
     The CELESTIAL EYE is an emblem to look at, never a path: EMBLEMS.eye() gives its lines for the pad to draw. */
  const SACRED_NAMES = ['SEED OF LIFE', 'FLOWER OF LIFE', "METATRON'S CUBE", 'NESTED VESICA', 'VESICA CHAIN', 'ROSETTE', 'PINWHEEL', 'GOLDEN MANDALA', 'WHIRLPOOL', 'TWISTED TORUS', 'RIBBON WAVE'];
  const SACRED0 = SHAPES.length, SACRED = SACRED_NAMES.map((_, i) => SACRED0 + i), RETIRED = [7, 8, 9, 11, 12, 13];
  SHAPES.push('seed', 'flower', 'metatron', 'nestedvesica', 'vesicachain', 'rosette', 'pinwheel', 'goldenmandala', 'whirlpool', 'torus', 'ribbon');
  SHAPE_NAMES.push(...SACRED_NAMES);
  GROUPS[1][1] = GROUPS[1][1].filter((k) => RETIRED.indexOf(k) < 0); GROUPS.splice(1, 0, ['SACRED', SACRED.slice()]);
  Object.assign(DEF, { bloom: 0.5, breathe: 0, petals: 0 });
  const PET_DEF = [6, 0, 0, 0, 0, 4, 4, 4, 5, 0, 0], SC_N = 1024, PHI = (1 + Math.sqrt(5)) / 2;
  const sPt = (c, a) => [c.x + c.r * cos(a), c.y + c.r * sin(a)], sAng = (c, p) => Math.atan2(p[1] - c.y, p[0] - c.x);
  const sShort = (a0, a1) => { let d = a1 - a0; while (d > PI) d -= TAU; while (d < -PI) d += TAU; return a0 + d; };
  function sArc(out, c, a0, a1, n) { n = n || Math.max(8, Math.ceil(Math.abs(a1 - a0) / TAU * 160)); for (let i = 1; i <= n; i++) out.push(sPt(c, a0 + (a1 - a0) * i / n)); }
  function sLine(out, p, q, n) { for (let i = 1; i <= n; i++) out.push([p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n]); }
  function sMeet(c1, c2) {   // where two circles cross, or touch (one point, from inside or outside)
    const dx = c2.x - c1.x, dy = c2.y - c1.y, d = Math.hypot(dx, dy); if (d < 1e-9) return null;
    if (Math.abs(d - Math.abs(c1.r - c2.r)) < 1e-6) { const big = c1.r > c2.r ? c1 : c2, sg = big === c1 ? 1 : -1, q = [big.x + sg * dx / d * big.r, big.y + sg * dy / d * big.r]; return [q, q]; }
    if (Math.abs(d - c1.r - c2.r) < 1e-6) { const q = [c1.x + dx / d * c1.r, c1.y + dy / d * c1.r]; return [q, q]; }
    if (d > c1.r + c2.r || d < Math.abs(c1.r - c2.r)) return null;
    const a = (c1.r * c1.r - c2.r * c2.r + d * d) / (2 * d), h = Math.sqrt(Math.max(0, c1.r * c1.r - a * a)), mx = c1.x + a * dx / d, my = c1.y + a * dy / d;
    return [[mx + h * dy / d, my - h * dx / d], [mx - h * dy / d, my + h * dx / d]];
  }
  // crossing circles, each once round from a point it shares with the circle before it; between circles only along arcs of them
  function circleTour(C) {
    const out = [], seen = new Set();
    const visit = (i, start) => {
      seen.add(i); const c = C[i], a0 = sAng(c, start); out.push(start); sArc(out, c, a0, a0 + TAU);
      const nb = []; C.forEach((d, j) => { if (seen.has(j)) return; const m = sMeet(c, d); if (m) nb.push([j, m[0]]); });
      nb.sort((x, y) => (((sAng(c, x[1]) - a0) % TAU + TAU) % TAU) - (((sAng(c, y[1]) - a0) % TAU + TAU) % TAU));
      for (const [j, q] of nb) { if (seen.has(j)) continue; const aq = sAng(c, q); sArc(out, c, a0, sShort(a0, aq)); visit(j, q); sArc(out, c, aq, sShort(aq, a0)); }
    };
    visit(0, sPt(C[0], -HPI)); return seen.size === C.length ? out : null;
  }
  const goldArm = (turns, r0) => { const arm = [[r0, 0]]; let cx = 0, cy = 0, a = 0, r = r0;   // quarter arcs, each φ times the last, carrying on from each other
    for (let k = 0; k < turns; k++) { if (k) { const px = cx + r * cos(a), py = cy + r * sin(a); r *= PHI; cx = px - r * cos(a); cy = py - r * sin(a); } sArc(arm, { x: cx, y: cy, r }, a, a + HPI, 30); a += HPI; } return arm; };
  function sacredPts(j, b, pet) {
    const f = 0.6 + 0.8 * b;   // a circle's radius about its own centre (1 at 50 %)
    const hexC = (rings) => { const C = []; for (let q = -rings; q <= rings; q++) for (let w = -rings; w <= rings; w++) { const v = -q - w; if (Math.max(Math.abs(q), Math.abs(w), Math.abs(v)) > rings) continue; C.push({ x: q + w / 2, y: w * Math.sqrt(3) / 2, r: f }); }
      return C.sort((a, c) => Math.hypot(a.x, a.y) - Math.hypot(c.x, c.y) || Math.atan2(a.y, a.x) - Math.atan2(c.y, c.x)); };
    if (j === 0) { const C = [{ x: 0, y: 0, r: f }]; for (let i = 0; i < pet; i++) C.push({ x: cos(i * TAU / pet), y: sin(i * TAU / pet), r: f }); return circleTour(C); }
    if (j === 1) { const C = hexC(2); C.push({ x: 0, y: 0, r: 2 + f }); return circleTour(C); }
    if (j === 2) {
      const P = [[0, 0]]; for (let k = 0; k < 6; k++) { const a = k * PI / 3 - HPI; P.push([2 * cos(a), 2 * sin(a)], [4 * cos(a), 4 * sin(a)]); }
      const used = new Set(), key = (a, c) => (a < c ? a + ',' + c : c + ',' + a), st = [0], circ = [];
      while (st.length) { const v = st[st.length - 1]; let u = -1; for (let q = 0; q < 13; q++) if (q !== v && !used.has(key(v, q))) { u = q; break; } if (u < 0) circ.push(st.pop()); else { used.add(key(v, u)); st.push(u); } }
      const out = [P[circ[0]].slice()], done = new Set(), r = Math.min(1.4, f);
      for (let i = 1; i < circ.length; i++) { const v = circ[i - 1], a = P[v], c = P[circ[i]], L = Math.hypot(c[0] - a[0], c[1] - a[1]);
        if (!done.has(v)) { done.add(v); const e = [a[0] + (c[0] - a[0]) * r / L, a[1] + (c[1] - a[1]) * r / L]; sLine(out, a, e, 4); const cc = { x: a[0], y: a[1], r }, a0 = sAng(cc, e); sArc(out, cc, a0, a0 + TAU); sLine(out, e, c, 24); }
        else sLine(out, a, c, 28); }
      return out; }
    if (j === 3) { const C = [1.5, 2.5, 3.5, 4.5].map((r) => ({ x: 0, y: 0, r })); [1, 2, 3].forEach((r) => C.push({ x: 0, y: -1.5, r: r * f }, { x: 0, y: 1.5, r: r * f })); return circleTour(C); }
    if (j === 4) return circleTour([0, -1, 1, -2, 2].map((x) => ({ x, y: 0, r: f })));
    if (j === 5) { const C = [{ x: 0, y: 0, r: f }]; for (let k = 0; k < pet; k++) { const a = PI / pet + k * TAU / pet; C.push({ x: cos(a), y: sin(a), r: 1 + f }); } return circleTour(C); }
    if (j === 6) { const out = [[0, 0]], h = 0.3 + 0.4 * b, semi = (q0, q1, sg) => { const c = { x: (q0[0] + q1[0]) / 2, y: (q0[1] + q1[1]) / 2, r: Math.hypot(q1[0] - q0[0], q1[1] - q0[1]) / 2 }, a0 = sAng(c, q0); sArc(out, c, a0, a0 + sg * PI, 90); };
      for (let k = 0; k < pet; k++) { const a = k * TAU / pet - HPI, u = [cos(a), sin(a)], m = [u[0] * h, u[1] * h]; semi([0, 0], u, -1); semi(u, m, -1); semi(m, [0, 0], 1); } return out; }
    if (j === 7 || j === 8) {   // arms in from the circle round them, along the circle to the next
      let arm;
      if (j === 7) arm = goldArm(14, 0.004);
      else { const k = Math.log(PHI) / HPI, th1 = Math.log(1 / 0.02) / k; arm = []; for (let q = 0; q <= 240; q++) { const th = th1 * (1 - q / 240), r = Math.exp(-k * th); arm.push([r * cos(-th), r * sin(-th)]); } }
      const e = arm[arm.length - 1], sc = 1 / Math.hypot(e[0], e[1]), ea = Math.atan2(e[1], e[0]), out = [];
      for (let k = 0; k < pet; k++) { const t = k * TAU / pet - HPI - ea, ct = cos(t), st = sin(t), A = arm.map((q) => [sc * (q[0] * ct - q[1] * st), sc * (q[0] * st + q[1] * ct)]);
        out.push(...A.slice().reverse(), ...A); sArc(out, { x: 0, y: 0, r: 1 }, k * TAU / pet - HPI, (k + 1) * TAU / pet - HPI, 60); }
      return out; }
    if (j === 9) {   // the twisted torus: 29 ellipses (yours), each from its long end, along the outer circle to the next
      const n = 28, a = 1, bmin = 0.9 - 0.84 * b, tilt = -PI / 5, out = [];
      for (let i = 0; i <= n; i++) { const t = i / n, bb = a - (a - bmin) * sin(t * HPI), rot = tilt + t * PI, cr = cos(rot), sr = sin(rot);
        if (i) sArc(out, { x: 0, y: 0, r: a }, tilt + (t - 1 / n) * PI, rot, 6);
        for (let q = 0; q <= 160; q++) { const u = TAU * q / 160, x = a * cos(u), y = bb * sin(u); out.push([x * cr - y * sr, x * sr + y * cr]); } }
      sArc(out, { x: 0, y: 0, r: a }, tilt + PI, tilt + TAU, 40); return out; }
    if (j === 'eye') {   // the celestial eye (yours): the circle R with its 8 concave rays (out and back from the circle), the almond eye whose corners sit on
      // the circle at (±R, 0), the iris (a hair inside the lids: the step across is under 2 % of R), the pupil filled by a spiral (one hop in to it)
      const R = 1, out = [], q2 = (p0, c, p1, n) => { for (let i = 1; i <= n; i++) { const t = i / n, u = 1 - t; out.push([u * u * p0[0] + 2 * u * t * c[0] + t * t * p1[0], u * u * p0[1] + 2 * u * t * c[1] + t * t * p1[1]]); } };
      const circ = { x: 0, y: 0, r: R }, h = 0.45 * R, ar = (R * R + h * h) / (2 * h), off = ar - h, sa = Math.asin(R / ar), iris = h * 0.96, pupil = iris * 0.46 * (0.4 + 1.2 * b);
      const ray = (i) => { const th = i * PI / 4 - HPI, card = i % 2 === 0, tip = R * (card ? 2.15 : 1.68), hb = card ? 0.27 : 0.24, cd = R + (tip - R) * 0.36, cs = hb * 0.22;
        const x1 = sPt(circ, th - hb), x2 = sPt(circ, th + hb), T = [tip * cos(th), tip * sin(th)]; out.push(x1); q2(x1, [cd * cos(th - cs), cd * sin(th - cs)], T, 40); q2(T, [cd * cos(th + cs), cd * sin(th + cs)], x2, 40); return th + hb; };
      const eye = () => {
        const up = { x: 0, y: off, r: ar }, lo = { x: 0, y: -off, r: ar };
        sArc(out, up, -HPI + sa, -HPI - sa, 80); sArc(out, lo, HPI + sa, HPI - sa, 80);            // (R, 0) over the top to (-R, 0), under the bottom back
        sArc(out, up, -HPI + sa, -HPI, 40); out.push([0, -iris]);                                  // to the top of the lid, across to the iris
        sArc(out, { x: 0, y: 0, r: iris }, -HPI, -HPI + TAU, 120); out.push([0, -pupil]);          // the iris, then in to the pupil
        for (let k = 0; k <= 160; k++) { const t = k / 160, r = pupil * (1 - t), a = -HPI + t * 6 * TAU; out.push([r * cos(a), r * sin(a)]); }   // the pupil, filled
        for (let k = 160; k >= 0; k--) { const t = k / 160, r = pupil * (1 - t), a = -HPI + t * 6 * TAU; out.push([r * cos(a), r * sin(a)]); }
        out.push([0, -iris]); out.push([0, -h]); sArc(out, up, -HPI, -HPI + sa, 40); };            // back to the lid, along it to (R, 0)
      let a = -HPI - 0.27; for (let i = 0; i < 8; i++) { const th = i * PI / 4 - HPI, hb = i % 2 === 0 ? 0.27 : 0.24;
        sArc(out, circ, a, th - hb, 30); if (i === 2) { sArc(out, circ, th - hb, 0, 8); eye(); sArc(out, circ, 0, th - hb, 8); } a = ray(i); }
      sArc(out, circ, a, -HPI - 0.27 + TAU, 30); return out; }
    // the ribbon wave (yours): 24 lines from the top point to the bottom point; down one, up the next
    const env = (t) => Math.pow(sin(PI * t), 0.75) * (0.55 + 0.25 * sin(t * PI * 5 + 0.4) + 0.2 * cos(t * PI * 11 - 0.8)), out = [], W = 340 / 315 * f;
    for (let i = 0; i < 24; i++) { const p = i / 23 * 2 - 1, line = [];
      for (let q = 0; q <= 600; q++) { const t = q / 600, cv = sin(t * PI * 11); line.push([cv * W * env(t) * (0.65 + 0.35 * p), 2 * t - 1 + p * 22 / 315 * Math.abs(cv) * sin(PI * t)]); }
      out.push(...(i % 2 ? line.reverse() : line)); }
    return out;
  }
  // into a table: centred, the larger side to -1..1, spaced evenly along the whole length (an even speed), closed
  function sacredTable0(j, b, pet) {
    let pts = sacredPts(j, b, pet); if (!pts) pts = sacredPts(j, 0.5, pet);   // a BLOOM that pulls a figure apart: as drawn
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const q of pts) { if (q[0] < x0) x0 = q[0]; if (q[0] > x1) x1 = q[0]; if (q[1] < y0) y0 = q[1]; if (q[1] > y1) y1 = q[1]; }
    const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, m = Math.max(x1 - x0, y1 - y0) / 2 || 1, n = pts.length, L = new Float64Array(n);
    for (let i = 1; i < n; i++) L[i] = L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    const N = j === 10 || j === 2 || j === 1 ? 4 * SC_N : SC_N, T = new Float64Array(3 * N), tot = L[n - 1] || 1; let k = 0;
    for (let i = 0; i < N; i++) { const t = tot * i / N; while (k < n - 2 && L[k + 1] < t) k++; const sg = L[k + 1] - L[k], fr = sg > 1e-12 ? (t - L[k]) / sg : 0;
      T[3 * i] = (pts[k][0] + (pts[k + 1][0] - pts[k][0]) * fr - cx) / m; T[3 * i + 1] = (pts[k][1] + (pts[k + 1][1] - pts[k][1]) * fr - cy) / m; T[3 * i + 2] = 0; }
    return T;
  }
  const SCACHE = new Map();
  function sacredTable(j, b, pet) { const key = j + ':' + b + ':' + pet; let T = SCACHE.get(key); if (!T) { if (SCACHE.size > 300) SCACHE.clear(); T = sacredTable0(j, b, pet); SCACHE.set(key, T); } return T; }
  const EMBLEMS = { eye: () => sacredPts('eye', 0.5, 0) };   // pictures, not paths
  Orbit.prototype.sacred = function (o, k, p, ph) {
    const j = k - SACRED0, b = Math.round(clamp((o.bloom === undefined ? 0.5 : o.bloom) + 0.5 * (o.breathe || 0) * sin(TAU * ph), 0, 1) * 50) / 50;
    const pet = PET_DEF[j] ? (o.petals >= 3 ? Math.round(o.petals) : PET_DEF[j]) : 0, T = sacredTable(j, b, pet);
    this.along(T, T.length / 3, p, true);
  };
/*}F*//*F{*//*Q4*/
  /* trial 67: the QUADRUPLE SPIRAL pad (SKIN). The pad turned 45°: the four corners become four wells, NORTH (corner 1), EAST (2),
     WEST (3), SOUTH (4), each the eye of a spiral; the blend is ORB's own corner blend on the turned point. Toward a well's eye is
     DEPTH (that element's intensity); the small diamond in the middle is ETHER (all four equally). */
  const WELL_R = 0.3, WELL_POS = [[0.5, 0.5 - WELL_R], [0.5 + WELL_R, 0.5], [0.5 - WELL_R, 0.5], [0.5, 0.5 + WELL_R]], WELL_NAMES = ['NORTH', 'EAST', 'WEST', 'SOUTH'], ETHER_R = 0.07;
  DEF.skin = 'grid';
  const wellMap = (x, y) => { const dx = x - 0.5, dy = y - 0.5; return [clamp(0.5 + dx + dy, 0, 1), clamp(0.5 + dy - dx, 0, 1)]; };   // N -> top left, E -> top right, W -> bottom left, S -> bottom right
  const wellDepth = (x, y, k) => clamp(1 - Math.hypot(x - WELL_POS[k][0], y - WELL_POS[k][1]) / WELL_R, 0, 1);
  const inEther = (x, y) => Math.abs(x - 0.5) + Math.abs(y - 0.5) < ETHER_R;
/*}F*//*F{*//*S8*/
  // trial 68: the STAR view's SOLAR SPECTROSCOPE: one star layer of rays per corner (outer to inner by colour: cream 8 points, gold 12, tangerine 16,
  // crimson 4: every count a multiple of 4, so every star has its tips on the X and Y axes, top / bottom / left / right), each grown and waved by its
  // engine; starR is a straight-edged regular star's outline (tips at 1, valleys at `inner`)
  const SOLAR = { '#efe2c4': { pts: 8, rays: 160, maxR: 1, width: 1.5, freq: 16, dir: 1 }, '#e2a84a': { pts: 12, rays: 144, maxR: 0.817, width: 2, freq: 12, dir: -1 },
    '#f08a3c': { pts: 16, rays: 128, maxR: 0.63, width: 2.4, freq: 16, dir: 1 }, '#e0503c': { pts: 4, rays: 76, maxR: 0.447, width: 2.8, freq: 8, dir: -1 } };
  Object.assign(DEF, { stWave: 0.5, stSpin: 0, stDepth: 0.54, eye: true, kFolds: 8, kDepth: 0.55, kTrails: true, dSharp: 0.28, dSpread: 1.05, dNest: true });
  function starR(th, n, inner) { const sec = TAU / n, half = sec / 2, l = Math.abs((((th % sec) + sec) % sec) - half); return inner / (inner * cos(l) + ((1 - inner * cos(half)) / sin(half)) * sin(l)); }
/*}F*//*F{*//*Q9*/
  /* trial 69: the QUADRUPLE SPIRAL as a path (a SACRED shape): the same four arms as the pad's skin, the point coiling from the middle into each
     well's eye (NORTH, EAST, SOUTH, WEST: deeper into each element) and unwinding back out through ETHER to the next. At SIZE 100 % and the
     point in the middle it lies exactly on the skin (pad coordinates, not fitted). */
  const QUAD = SHAPES.length; SHAPES.push('quadspiral'); SHAPE_NAMES.push('QUADRUPLE SPIRAL'); SACRED.push(QUAD); GROUPS[1][1].push(QUAD);
  const quadTable = (() => { const pts = [];
    for (const k of [0, 1, 3, 2]) { const ex = WELL_POS[k][0], ey = WELL_POS[k][1], a0 = Math.atan2(0.5 - ey, 0.5 - ex), arm = [];
      for (let i = 0; i <= 240; i++) { const t = i / 240, r = WELL_R * Math.pow(1 - t, 1.1) + 0.012 * t, a = a0 + 1.35 * TAU * t; arm.push([2 * (ex + r * cos(a) - 0.5), 2 * (ey + r * sin(a) - 0.5)]); }
      pts.push(...arm, ...arm.slice().reverse()); }
    const n = pts.length, L = new Float64Array(n); for (let i = 1; i < n; i++) L[i] = L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    const N = 2048, T = new Float64Array(3 * N), tot = L[n - 1]; let j = 0;
    for (let i = 0; i < N; i++) { const t = tot * i / N; while (j < n - 2 && L[j + 1] < t) j++; const g = L[j + 1] - L[j], f = g > 1e-12 ? (t - L[j]) / g : 0;
      T[3 * i] = pts[j][0] + (pts[j + 1][0] - pts[j][0]) * f; T[3 * i + 1] = pts[j][1] + (pts[j + 1][1] - pts[j][1]) * f; }
    return T; })();
  /* the SACRED figures as their true primitives (circles, arcs, lines, ellipses), for the pad to draw exactly at any size: the same figures as
     the paths (the same BLOOM and PETALS), in the same frame (centred, the larger side to -1..1). null for the ones drawn from their curve. */
  function sacredFigure(k, o) {
    const j = k - SACRED0, b = o.bloom === undefined ? 0.5 : o.bloom, f = 0.6 + 0.8 * b, pdef = [6, 0, 0, 0, 0, 4, 4, 4, 5, 0, 0][j], pet = pdef ? (o.petals >= 3 ? Math.round(o.petals) : pdef) : 0, P = [];
    const C0 = (x, y, r) => P.push({ c: [x, y, r] }), A0 = (x, y, r, a0, a1) => P.push({ a: [x, y, r, a0, a1] }), L0 = (x0, y0, x1, y1) => P.push({ l: [x0, y0, x1, y1] }), E0 = (x, y, rx, ry, rot) => P.push({ e: [x, y, rx, ry, rot] });
    if (j === 0) { C0(0, 0, f); for (let i = 0; i < pet; i++) C0(cos(i * TAU / pet), sin(i * TAU / pet), f); }
    else if (j === 1) { for (let q = -2; q <= 2; q++) for (let w = -2; w <= 2; w++) { if (Math.max(Math.abs(q), Math.abs(w), Math.abs(q + w)) > 2) continue; C0(q + w / 2, w * Math.sqrt(3) / 2, f); } C0(0, 0, 2 + f); }
    else if (j === 2) { const Q = [[0, 0]]; for (let i = 0; i < 6; i++) { const a = i * PI / 3 - HPI; Q.push([2 * cos(a), 2 * sin(a)], [4 * cos(a), 4 * sin(a)]); }
      const r = Math.min(1.4, f); Q.forEach((q) => C0(q[0], q[1], r)); for (let i = 0; i < 13; i++) for (let m = i + 1; m < 13; m++) L0(Q[i][0], Q[i][1], Q[m][0], Q[m][1]); }
    else if (j === 3) { [1.5, 2.5, 3.5, 4.5].forEach((r) => C0(0, 0, r)); [1, 2, 3].forEach((r) => { C0(0, -1.5, r * f); C0(0, 1.5, r * f); }); }
    else if (j === 4) { for (let x = -2; x <= 2; x++) C0(x, 0, f); }
    else if (j === 5) { C0(0, 0, f); for (let i = 0; i < pet; i++) { const a = PI / pet + i * TAU / pet; C0(cos(a), sin(a), 1 + f); } }
    else if (j === 6) { const h = 0.3 + 0.4 * b, semi = (p0, p1, sg) => { const cx = (p0[0] + p1[0]) / 2, cy = (p0[1] + p1[1]) / 2, r = Math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 2, a0 = Math.atan2(p0[1] - cy, p0[0] - cx); A0(cx, cy, r, a0, a0 + sg * PI); };
      for (let i = 0; i < pet; i++) { const a = i * TAU / pet - HPI, u = [cos(a), sin(a)], m = [u[0] * h, u[1] * h]; semi([0, 0], u, -1); semi(u, m, -1); semi(m, [0, 0], 1); } }
    else if (j === 7) {   // the golden mandala: each arm's quarter arcs (each φ times the last), turned and scaled as the path's arms; the circle round them
      const arcs = []; let cx = 0, cy = 0, a = 0, r = 0.004; const PH = (1 + Math.sqrt(5)) / 2;
      for (let q = 0; q < 14; q++) { if (q) { const px = cx + r * cos(a), py = cy + r * sin(a); r *= PH; cx = px - r * cos(a); cy = py - r * sin(a); } arcs.push([cx, cy, r, a, a + HPI]); a += HPI; }
      const L = arcs[arcs.length - 1], ex = L[0] + L[2] * cos(L[4]), ey = L[1] + L[2] * sin(L[4]), sc = 1 / Math.hypot(ex, ey), ea = Math.atan2(ey, ex);
      for (let i = 0; i < pet; i++) { const t = i * TAU / pet - HPI - ea, ct = cos(t), st = sin(t); for (const q of arcs) A0(sc * (q[0] * ct - q[1] * st), sc * (q[0] * st + q[1] * ct), sc * q[2], q[3] + t, q[4] + t); }
      C0(0, 0, 1); }
    else if (j === 9) { const n = 28, bmin = 0.9 - 0.84 * b, tilt = -PI / 5; for (let i = 0; i <= n; i++) { const t = i / n; E0(0, 0, 1, 1 - (1 - bmin) * sin(t * HPI), tilt + t * PI); } C0(0, 0, 1); }
    else return null;
    // the frame: centred on the figure, its larger side to -1..1 (as the path's table)
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; const grow = (x, y) => { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; };
    for (const q of P) { if (q.l) { grow(q.l[0], q.l[1]); grow(q.l[2], q.l[3]); continue; } const g = q.c || q.a || q.e, n = 96, aa = q.a ? q.a[3] : 0, ab = q.a ? q.a[4] : TAU;
      for (let i = 0; i <= n; i++) { const t = aa + (ab - aa) * i / n; if (q.e) { const ca = cos(g[4]), sa = sin(g[4]), ux = g[2] * cos(t), uy = g[3] * sin(t); grow(g[0] + ux * ca - uy * sa, g[1] + ux * sa + uy * ca); } else grow(g[0] + g[2] * cos(t), g[1] + g[2] * sin(t)); } }
    return { prims: P, cx: (x0 + x1) / 2, cy: (y0 + y1) / 2, m: Math.max(x1 - x0, y1 - y0) / 2 || 1 };
  }
  { const sac = Orbit.prototype.sacred; Orbit.prototype.sacred = function (o, k, p, ph) { if (k === QUAD) return this.along(quadTable, quadTable.length / 3, p, true); return sac.call(this, o, k, p, ph); }; }
/*}F*/  const ORB = { DEF, SHAPES, SHAPE_NAMES, GROUPS, ATT, DEEP, CHAOS, DRAWN, WAVE, OSC, OSC_WAVES, OSC_DEF, DIRS, DIVS, DIV_NAMES, STEPS, STEP_NAMES, ENGINES, ENGINE_NAMES, MAXP, MAXW,
    sane, Orbit, gains, wavePath, linkOsc, noise, hash, sin, cos, exp, log, TABLES/*F{*//*SL*/, SACRED, RETIRED, EMBLEMS/*}F*//*F{*//*Q4*/, WELL_R, WELL_POS, WELL_NAMES, ETHER_R, wellMap, wellDepth, inEther/*}F*//*F{*//*S8*/, SOLAR, starR/*}F*//*F{*//*Q9*/, QUAD, sacredFigure/*}F*/ };
  if (typeof module !== 'undefined' && module.exports) module.exports = ORB; else root.MosaicORBCore = ORB;
})(typeof globalThis !== 'undefined' ? globalThis : this);
