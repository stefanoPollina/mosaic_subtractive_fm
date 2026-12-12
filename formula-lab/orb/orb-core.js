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
    if (['star', 'rings', 'off'].indexOf(q.view) < 0) q.view = 'star'; q.repeats = clamp(Math.round(num(+q.repeats, 4)), 1, 16);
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
    else { let p = ph - Math.floor(ph); if (o.dir === 1) p = 1 - p; else if (o.dir === 2) { const q = ph / 2 - Math.floor(ph / 2); p = q < 0.5 ? 2 * q : 2 - 2 * q; } this.shape(k, p); }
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

  const ORB = { DEF, SHAPES, SHAPE_NAMES, GROUPS, ATT, DEEP, CHAOS, DRAWN, WAVE, OSC, OSC_WAVES, OSC_DEF, DIRS, DIVS, DIV_NAMES, STEPS, STEP_NAMES, ENGINES, ENGINE_NAMES, MAXP, MAXW,
    sane, Orbit, gains, wavePath, linkOsc, noise, hash, sin, cos, exp, log, TABLES };
  if (typeof module !== 'undefined' && module.exports) module.exports = ORB; else root.MosaicORBCore = ORB;
})(typeof globalThis !== 'undefined' ? globalThis : this);
