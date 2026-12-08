/* RESONANT ELEMENTS: Mosaic's dry physical-modelling engine.
   One file, three users: the page's AudioWorklet (registered as 'resonant-elements' when loaded in an AudioWorkletGlobalScope),
   the Node renders in formula-lab/elements (require()), and the plugin's C++ port (Source/elements), which follows this code
   line by line and reads the same instrument tables (exported by tools/elements_tables.js).

   Cores
     modal      tuned resonating modes (bowl, gong, handpan, kalimba, tingsha); doublets give the slow beating of real metal
     membrane   drum-skin modes with the pitch drop of a hard hit and the skin's slap (frame / shamanic drum)
     particles  many small random impacts into resonators: ocean drum (beads rolling as one mass over a skin: surf), rainstick
                (pebbles ticking past thorns, in clusters, in a hollow tube), wind chimes (a clapper among tuned tubes)
   (air column, for the didgeridoo, comes later)

   EXCITE  strike, flam (a grace hit then the hit), roll (hits repeating while held, at RATE), rub (smooth friction while held),
           scrape (a brush or stick dragged across it while held: grains, strokes at RATE), breathe (slow swelling noise while held);
           MALLET felt / rubber / wood / hand / finger (auto = the instrument's own), FORCE
   BODY    OCTAVE (-3 .. +2), SIZE (bigger = lower, longer), MATERIAL (soft / wood .. hard / metal), DECAY (x1/4 .. x4),
           POSITION (centre .. edge), DAMP (a hand muting it on release), BEAT (the paired modes' detune), WATER (pitch waver, slosh)
   Every control acts on notes already sounding too (the modes are re-tuned when it changes), so knob moves and SEQ automation play live.
   Every mode is a rotating complex resonator: per sample 4 mults and 2 adds, stable at any decay. exp / cos / pow are used
   only when a note starts or a control changes (and every 32 samples while a drum's pitch drops or WATER moves). */
(function (root) {
  'use strict';
  const TAU = 2 * Math.PI;
  const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
  const num = (v, d) => (typeof v === 'number' && isFinite(v) ? v : d);

  /* ---------------- instruments ----------------
     group.modes: [ratio, amp, t60 scale, doublet split Hz, axisymmetric (drums: 1 = a centre mode)] ; group.base: 'note' (ratios x
     the note's frequency x mul) or a frequency in Hz that follows the note by `follow` (0 = fixed body, 1 = fully); group.noise:
     0 = rub / breathe / rumble noise does not reach it. */
  const BESSEL = [[1.000, 1.00, 1.00, 0, 1], [1.594, 0.55, 0.80, 0, 0], [2.136, 0.45, 0.70, 0, 0], [2.296, 0.35, 0.55, 0, 1], [2.653, 0.30, 0.60, 0, 0], [2.918, 0.25, 0.50, 0, 0],
    [3.156, 0.22, 0.50, 0, 0], [3.501, 0.16, 0.45, 0, 0], [3.600, 0.14, 0.40, 0, 1], [3.652, 0.14, 0.45, 0, 0], [4.060, 0.10, 0.40, 0, 0], [4.154, 0.10, 0.40, 0, 0],
    [4.230, 0.08, 0.35, 0, 0], [4.601, 0.07, 0.35, 0, 0], [4.650, 0.07, 0.35, 0, 0], [4.832, 0.05, 0.30, 0, 0]];
  // deterministic table maker (the tables are exported with their final numbers, so the C++ never re-derives them)
  function lcg(seed) { let s = seed >>> 0; return () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; }; }
  function gongModes() {
    const r = lcg(7), m = [];
    for (let n = 0; n < 28; n++) {
      const ratio = n === 0 ? 1 : 1 + 0.56 * Math.pow(n, 1.28) * (0.94 + 0.12 * r());
      const amp = (n < 4 ? 1 - n * 0.1 : 0.75 / (1 + 0.12 * n)) * (0.75 + 0.5 * r());
      m.push([+ratio.toFixed(4), +amp.toFixed(3), +(0.7 + 0.6 * r()).toFixed(3), n % 3 === 1 ? +(0.3 + 1.2 * r()).toFixed(2) : 0, 0]);
    }
    return m;
  }
  function pings(count, lo, hi, tLo, tHi, seed) {   // particle resonators: one mode per group, spread lo..hi Hz
    const r = lcg(seed), g = [];
    for (let i = 0; i < count; i++) {
      const hz = lo * Math.pow(hi / lo, (i + 0.5 * r()) / count);
      g.push({ base: +hz.toFixed(1), follow: 0.35, t1: +(tLo + (tHi - tLo) * r()).toFixed(3), noise: 0, modes: [[1, 1, 1, 0, 0]], pan: +(r() * 2 - 1).toFixed(3) });
    }
    return g;
  }
  const TUBE = [[1, 1, 1, 0, 0], [2.756, 0.45, 0.55, 0, 0], [5.404, 0.22, 0.35, 0, 0], [8.933, 0.1, 0.25, 0, 0]];
  const M = (list) => list.map((m) => [m[0], m[1], m[2], m[3] || 0, m[4] || 0]);

  const INSTRUMENTS = {
    bowl: { name: 'Singing Bowl', core: 'modal', transpose: 24, gain: 5.93, width: 0.35, sizeSemis: 12, sizeDecay: 0.8, mallet: 'felt',
      t1: 18, slope: [1.3, 0.45], stretch: 0.02, contact: [0.014, 0.003], strikeNoise: 0.05,
      groups: [{ base: 'note', modes: M([[1, 1, 1, 0.9], [2.76, 0.55, 0.8, 2.1], [5.15, 0.32, 0.6, 3.3], [8.23, 0.18, 0.45, 4.6], [12.05, 0.1, 0.35, 6], [16.5, 0.05, 0.28, 7.5]]) }],
      rub: { attack: 1.6, release: 0.25, rot: 1.1, rotDepth: 0.55, lp: 900, tilt: 1.6, gain: 0.0865 },
      breathe: { attack: 2.2, release: 0.6, period: 7, depth: 0.5, lp: 3000, tilt: 0.6, gain: 0.095, air: 0.03 },
      scrape: { gain: 0.971 },
      defaults: { excite: 'strike', force: 0.45, size: 0.5, material: 0.7, decay: 0.6 } },
    gong: { name: 'Gong', core: 'modal', transpose: 12, gain: 2.91, width: 0.6, sizeSemis: 12, sizeDecay: 0.9, mallet: 'felt',
      t1: 14, slope: [1.0, 0.25], stretch: 0.04, contact: [0.03, 0.006], strikeNoise: 0.02,
      groups: [{ base: 'note', modes: gongModes() }],
      bloom: { from: 8, ta: 0.4, td: 3.0, amt: 0.07 },
      rub: { attack: 1.0, release: 0.4, rot: 0.4, rotDepth: 0.4, lp: 500, tilt: 0.4, gain: 0.0955 },
      breathe: { attack: 2.5, release: 1.0, period: 9, depth: 0.6, lp: 2500, tilt: 0.2, gain: 0.101, air: 0.02 },
      scrape: { gain: 1.24 },
      defaults: { excite: 'strike', force: 0.5, size: 0.55, material: 0.65, decay: 0.6 } },
    // a large rawhide head on a wooden hoop: Bessel modes (centre hits favour (0,1) and (0,2), the edge the radial ones), rawhide eating the highs fast,
    // a quick skin snap after the beater lands (up to ~8 % sharp, settling in ~16 ms: no 'laser tom'), upper modes that die almost at once, the hoop's warm knock at ~145 Hz (more towards the edge),
    // and the beater brushing the skin: a short 200-800 Hz rustle, not a bright slap
    framedrum: { name: 'Frame / Shamanic Drum', core: 'membrane', transpose: 0, gain: 3.39, width: 0.3, sizeSemis: 9, sizeDecay: 0.7, mallet: 'felt',
      t1: 1.4, slope: [0.4, 0.2], stretch: 0, contact: [0.02, 0.006], strikeNoise: 0.03,
      groups: [{ base: 'note', modes: M([[1, 1.25, 1, 0, 1], [1.593, 0.45, 0.4], [2.135, 0.28, 0.24], [2.295, 0.36, 0.2, 0, 1], [2.653, 0.14, 0.1], [2.917, 0.1, 0.07], [3.155, 0.05, 0.06], [3.5, 0.04, 0.05, 0, 1]]) },
        { base: 145, follow: 0, t1: 0.12, exc: 0.14, modes: M([[1, 1, 1], [2.6, 0.3, 0.5]]) }],
      glide: { amt: 0.13, tau: 0.016, modes: 8 }, slap: { level: 0.08, hp: 200, lp: 800, decay: 0.04 },
      rub: { attack: 0.08, release: 0.15, rot: 0, rotDepth: 0, lp: 2500, tilt: 0, gain: 0.0406 },
      breathe: { attack: 0.4, release: 0.3, period: 2.5, depth: 0.7, lp: 6000, tilt: 0, gain: 0.0423, air: 0.2 },
      scrape: { gain: 2.39 },
      defaults: { excite: 'strike', force: 0.6, size: 0.55, material: 0.4, decay: 0.5 } },
    oceandrum: { name: 'Ocean Drum', core: 'particles', transpose: 24, gain: 0.153, width: 0.7, sizeSemis: 7, sizeDecay: 0.5, mallet: 'hand',
      t1: 0.5, slope: [1.4, 0.8], stretch: 0, contact: [0.004, 0.001], strikeNoise: 0,
      groups: [{ base: 'note', mul: 0.4, modes: BESSEL.slice(0, 8) }].concat(pings(8, 2500, 9000, 0.008, 0.02, 11)),
      // the beads move as one mass: a dense sizzle of tiny hits (grain), the surf (hiss) that opens as the wave peaks, and the skin's rumble
      particle: { rate: 4000, grain: 0.18, body: 0.5, hiss: 0.9, hissHp: 700, hissLp: 6500, hissOpen: 1, rumble: 0.6, cluster: 0, strike: { ta: 0.9, td: 1.3 }, flutter: 0.25 },
      rub: { attack: 0.3, release: 0.5, gain: 1.56 }, breathe: { attack: 1.0, release: 1.2, period: 7, gain: 1.84 }, scrape: { gain: 1.2 },
      defaults: { excite: 'strike', force: 0.55, size: 0.5, material: 0.5, decay: 0.5 } },
    rainstick: { name: 'Rainstick', core: 'particles', transpose: 24, gain: 4.16, width: 0.6, sizeSemis: 7, sizeDecay: 0.5, mallet: 'hand',
      t1: 0.4, slope: [1.2, 0.6], stretch: 0, contact: [0.003, 0.0008], strikeNoise: 0,
      groups: [{ base: 'note', noise: 0, modes: M([[1, 0.5, 1], [2, 0.3, 0.9], [3, 0.2, 0.8], [4, 0.1, 0.7]]) }].concat(pings(14, 900, 4800, 0.012, 0.04, 23)),
      // separate pebbles: fewer, louder, woody ticks that come in little cascades, through a hollow tube; no surf
      particle: { rate: 260, grain: 1, body: 0.25, hiss: 0, hissHp: 2000, hissLp: 10000, hissOpen: 0, rumble: 0, cluster: 0.6, strike: { ta: 0.05, td: 2.2 }, flutter: 0.5 },
      rub: { attack: 0.2, release: 0.4, gain: 3.6 }, breathe: { attack: 0.8, release: 1.0, period: 5, gain: 3.5 }, scrape: { gain: 1.02 },
      defaults: { excite: 'strike', force: 0.5, size: 0.5, material: 0.5, decay: 0.5 } },
    handpan: { name: 'Handpan', core: 'modal', transpose: 24, gain: 4.85, width: 0.3, sizeSemis: 5, sizeDecay: 0.6, mallet: 'finger',
      // a tone field tuned fundamental : octave : compound fifth (1 : 2 : 3), each a slightly split pair that beats; the shell's air
      // (the Helmholtz 'gu' resonance, 92 Hz) blooms under every note; a short 4.18x ring gives the metallic attack; and the other fields of a D Kurd pan ring along softly (the halo)
      t1: 5.5, slope: [1.1, 0.45], stretch: 0, contact: [0.006, 0.0018], strikeNoise: 0.07,
      // the steel's nonlinearity: hard hits start a little sharp and settle (glide); energy moves from the fundamental into the octave, which swells 100-300 ms after the hit (bloom)
      glide: { amt: 0.007, tau: 0.15, modes: 6 }, bloom: { from: 1, ta: 0.09, td: 0.45, amt: 0.05 },
      groups: [{ base: 'note', modes: M([[1, 1, 1, 1.6], [2, 0.62, 0.8, 2.4], [3, 0.3, 0.5, 3], [4.18, 0.12, 0.06], [6.1, 0.03, 0.15]]) },
        { base: 92, follow: 0, t1: 1.4, exc: 0.32, modes: M([[1, 1, 1], [1.97, 0.15, 0.6]]) },
        { base: 146.8, follow: 0, t1: 6, exc: 0.045, modes: M([[1, 0.7, 1], [1.4983, 0.55, 1], [1.5874, 0.4, 1], [1.7818, 0.45, 1], [2, 0.55, 1], [2.2449, 0.4, 1], [2.3784, 0.35, 1], [2.6697, 0.35, 1], [3, 0.3, 1], [3.5636, 0.22, 1]]) }],
      rub: { attack: 0.5, release: 0.3, rot: 0.8, rotDepth: 0.3, lp: 1500, tilt: 1, gain: 0.0666 },
      breathe: { attack: 1.2, release: 0.6, period: 5, depth: 0.5, lp: 4000, tilt: 0.5, gain: 0.0908, air: 0.04 },
      scrape: { gain: 2.13 },
      defaults: { excite: 'strike', force: 0.45, size: 0.5, material: 0.6, decay: 0.5 } },
    kalimba: { name: 'Kalimba', core: 'modal', transpose: 36, gain: 5.17, width: 0.2, sizeSemis: 5, sizeDecay: 0.5, mallet: 'finger',
      t1: 1.8, slope: [1.5, 0.7], stretch: 0, contact: [0.004, 0.0012], strikeNoise: 0.06,
      groups: [{ base: 'note', modes: M([[1, 1, 1], [5.95, 0.22, 0.3], [16, 0.07, 0.15]]) },
        { base: 240, follow: 0, t1: 0.12, exc: 0.35, modes: M([[1, 1, 1], [2.17, 0.55, 0.65], [4.8, 0.28, 0.4]]) }],
      rub: { attack: 0.2, release: 0.15, rot: 0, rotDepth: 0, lp: 3000, tilt: 0.5, gain: 0.0391 },
      breathe: { attack: 0.8, release: 0.4, period: 4, depth: 0.5, lp: 5000, tilt: 0.5, gain: 0.0457, air: 0.05 },
      scrape: { gain: 1.64 },
      defaults: { excite: 'strike', force: 0.5, size: 0.5, material: 0.55, decay: 0.5 } },
    chimes: { name: 'Wind Chimes', core: 'particles', transpose: 36, gain: 4.2, width: 0.8, sizeSemis: 7, sizeDecay: 0.6, mallet: 'wood',
      t1: 5, slope: [1.1, 0.4], stretch: 0.01, contact: [0.0015, 0.0004], strikeNoise: 0,
      groups: [1, 9 / 8, 5 / 4, 3 / 2, 5 / 3, 2].map((r, i) => ({ base: 'note', mul: r, noise: 0, modes: TUBE, pan: [-0.8, 0.5, -0.3, 0.8, -0.6, 0.2][i] })),
      particle: { rate: 9, grain: 1, body: 0, hiss: 0, hissHp: 2000, hissLp: 9000, hissOpen: 0, rumble: 0, cluster: 0, strike: { ta: 0.05, td: 1.4 }, flutter: 0.6, all: true },
      rub: { attack: 0.6, release: 0.8, gain: 1.26 }, breathe: { attack: 1.5, release: 1.5, period: 6, gain: 1.64 }, scrape: { gain: 1.24 },
      defaults: { excite: 'strike', force: 0.5, size: 0.5, material: 0.7, decay: 0.5 } },
    tingsha: { name: 'Tingsha', core: 'modal', transpose: 24, gain: 2.93, width: 0.5, sizeSemis: 7, sizeDecay: 0.6, mallet: 'wood',
      t1: 9, slope: [0.9, 0.25], stretch: 0.02, contact: [0.0008, 0.0003], strikeNoise: 0.25, double: [0.004, 0.6],
      groups: [{ base: 'note', modes: M([[1, 1, 1, 4], [1.59, 0.6, 0.8, 6], [2.33, 0.45, 0.7, 9], [2.93, 0.35, 0.6, 11], [3.62, 0.25, 0.5, 14], [4.41, 0.18, 0.45, 17], [5.27, 0.12, 0.4, 20], [6.2, 0.08, 0.35, 24]]) }],
      rub: { attack: 0.8, release: 0.4, rot: 2.0, rotDepth: 0.4, lp: 4000, tilt: 0.5, gain: 0.103 },
      breathe: { attack: 1.5, release: 0.8, period: 6, depth: 0.5, lp: 8000, tilt: 0.3, gain: 0.127, air: 0.02 },
      scrape: { gain: 2.12 },
      defaults: { excite: 'strike', force: 0.5, size: 0.5, material: 0.7, decay: 0.5 } }
  };
  // mallets: contact time x, contact noise +, hardness +
  const MALLETS = { felt: [1.7, 0.02, -0.25], rubber: [1.15, 0.03, -0.08], wood: [0.45, 0.14, 0.3], hand: [1.35, 0.18, -0.12], finger: [0.75, 0.08, 0.05] };
  const EXCITES = ['strike', 'flam', 'roll', 'rub', 'scrape', 'breathe'];
  const MALLET_NAMES = ['auto', 'felt', 'rubber', 'wood', 'hand', 'finger'];
  const DEFAULT_PARAMS = { inst: 'bowl', excite: 'strike', mallet: 'auto', force: 0.45, rate: 0.5, octave: 0, size: 0.5, material: 0.7, decay: 0.6,
    position: 0.5, damp: 0, beat: 0.5, water: 0, level: 0.8, voices: 6, hold: 'auto', repeat: 1, cutoff: 1, reso: 0, holdT: 0.5, repeatT: 0.2, pressDepth: 1, bendDepth: 1 };
  /* EXPRESSIVE PLAY: the keys stay pitch; how a key is played picks the gesture.
     HOLD: a struck note still held after HOLD_T turns into this instrument's held gesture (AUTO), or the one chosen.
     REPEAT: the same key struck again within REPEAT_T rolls while it is held.
     Pressure (mod wheel / aftertouch) scales the ongoing gestures (x1 at none, x2.5 at full); pitch bend moves POSITION (+-0.5). */
  const HOLDS = ['auto', 'none', 'roll', 'rub', 'scrape', 'breathe'];
  const HOLD_AUTO = { bowl: 'rub', gong: 'roll', framedrum: 'roll', oceandrum: 'rub', rainstick: 'rub', handpan: 'roll', kalimba: 'none', chimes: 'rub', tingsha: 'none' };
  const HOLD_T = 0.5, REPEAT_T = 0.2;
  const LIVE = ['force', 'rate', 'octave', 'size', 'material', 'decay', 'position', 'damp', 'beat', 'bendDepth'];

  /* ---------------- the noise generator (32-bit integer, identical in C++) ---------------- */
  function rngStep(s) { return (Math.imul(s, 1664525) + 1013904223) >>> 0; }

  /* ---------------- one voice ---------------- */
  const MAXM = 64, MAXG = 16;
  function Voice() {
    this.re = new Float64Array(MAXM); this.im = new Float64Array(MAXM);
    this.c = new Float64Array(MAXM); this.s = new Float64Array(MAXM); this.R = new Float64Array(MAXM); this.w = new Float64Array(MAXM);
    this.gi = new Float64Array(MAXM); this.gn = new Float64Array(MAXM); this.gb = new Float64Array(MAXM);
    this.pl = new Float64Array(MAXM); this.pr = new Float64Array(MAXM); this.grp = new Int32Array(MAXM);
    // what each mode is (its index in its group, which of a pair): it is re-tuned from the tables when a control moves
    this.mk = new Int32Array(MAXM); this.md = new Int32Array(MAXM);
    this.gimp = new Float64Array(MAXG); this.glp = new Float64Array(MAXG); this.ga = new Float64Array(MAXG); this.gx = new Float64Array(MAXG);
    this.n = 0; this.ng = 0; this.active = false; this.fade = 0; this.gainNow = 1;
  }

  function RECore(sr, seed) {
    this.sr = sr; this.rng = (seed >>> 0) || 1;
    this.p = Object.assign({}, DEFAULT_PARAMS);
    this.voices = []; for (let i = 0; i < 10; i++) this.voices.push(new Voice());
    this.age = 0; this.sustainOn = false; this.ver = 0;
    this.t = 0; this.pm = 1; this.press = 0; this.bendPos = 0;
    this.fc = 1; this.f1L = 0; this.f2L = 0; this.f1R = 0; this.f2R = 0; this.fOn = false;   // TONE: the resonant low-pass after the voices   // the sample clock; pressure's multiplier; pitch bend's POSITION offset
    // the WATER waver's two phasors (0.7 and 1.9 Hz), stepped every 32 samples
    this.w1c = Math.cos(TAU * 0.7 * 32 / sr); this.w1s = Math.sin(TAU * 0.7 * 32 / sr);
    this.w2c = Math.cos(TAU * 1.9 * 32 / sr); this.w2s = Math.sin(TAU * 1.9 * 32 / sr);
  }
  RECore.INSTRUMENTS = INSTRUMENTS; RECore.EXCITES = EXCITES; RECore.HOLDS = HOLDS; RECore.HOLD_AUTO = HOLD_AUTO; RECore.MALLETS = MALLET_NAMES; RECore.DEFAULT_PARAMS = DEFAULT_PARAMS;

  // pressure 0..1 and pitch bend -1..1, from the mod wheel / aftertouch and the bend wheel
  RECore.prototype.setExpr = function (m) {
    if (m.press !== undefined) { this.press = clamp(num(m.press, 0), 0, 1); this.pm = 1 + 1.5 * this.press * this.p.pressDepth; }
    if (m.bend !== undefined) { const b = clamp(num(m.bend, 0), -1, 1); if (b !== this.bendPos) { this.bendPos = b; this.ver++; } }
  };

  RECore.prototype.setParams = function (p) {
    const q = this.p, before = LIVE.map((k) => q[k]).join(',');
    if (p.inst && INSTRUMENTS[p.inst]) q.inst = p.inst;
    if (EXCITES.indexOf(p.excite) >= 0) q.excite = p.excite;
    if (MALLET_NAMES.indexOf(p.mallet) >= 0) q.mallet = p.mallet;
    q.force = clamp(num(p.force, q.force), 0, 1); q.rate = clamp(num(p.rate, q.rate), 0, 1);
    q.octave = clamp(Math.round(num(p.octave, q.octave)), -3, 2);
    q.size = clamp(num(p.size, q.size), 0, 1); q.material = clamp(num(p.material, q.material), 0, 1); q.decay = clamp(num(p.decay, q.decay), 0, 1);
    q.position = clamp(num(p.position, q.position), 0, 1); q.damp = clamp(num(p.damp, q.damp), 0, 1); q.beat = clamp(num(p.beat, q.beat), 0, 1);
    q.water = clamp(num(p.water, q.water), 0, 1);
    q.level = clamp(num(p.level, q.level), 0, 1.5); q.voices = clamp(Math.round(num(p.voices, q.voices)), 1, 8);
    if (HOLDS.indexOf(p.hold) >= 0) q.hold = p.hold;
    if (p.repeat !== undefined) q.repeat = p.repeat ? 1 : 0;
    q.cutoff = clamp(num(p.cutoff, q.cutoff), 0, 1); q.reso = clamp(num(p.reso, q.reso), 0, 1);
    q.holdT = clamp(num(p.holdT, q.holdT), 0.1, 2); q.repeatT = clamp(num(p.repeatT, q.repeatT), 0.05, 0.5);
    q.pressDepth = clamp(num(p.pressDepth, q.pressDepth), 0, 2); q.bendDepth = clamp(num(p.bendDepth, q.bendDepth), 0, 2);
    this.pm = 1 + 1.5 * this.press * q.pressDepth;
    if (LIVE.map((k) => q[k]).join(',') !== before) this.ver++;
  };

  // a free voice (or the oldest sounding one, which fades out)
  RECore.prototype.alloc = function () {
    let count = 0, oldest = null;
    for (const v of this.voices) if (v.active && !(v.fade > 0)) { count++; if (!oldest || v.age < oldest.age) oldest = v; }
    if (count >= this.p.voices && oldest) oldest.fade = 1 - Math.exp(-1 / (0.005 * this.sr));   // stolen: fades out over ~5 ms
    for (const v of this.voices) if (!v.active) return v;
    let any = null; for (const v of this.voices) if (v.fade > 0 && (!any || v.age < any.age)) any = v;   // every slot busy: reuse a fading one
    return any || oldest;
  };

  // the pitch of a note now (OCTAVE and SIZE move it)
  RECore.prototype.noteHz = function (I, note) {
    const P = this.p, sizeOct = (0.5 - P.size) * 2 * I.sizeSemis / 12;
    return 440 * Math.pow(2, (note + I.transpose + 12 * P.octave - 69) / 12 + sizeOct);
  };

  /* every mode's tuning, decay and excitation gains from the controls now (when a note starts, and whenever a control moves) */
  RECore.prototype.tune = function (v) {
    const P = this.p, I = INSTRUMENTS[v.inst], sr = this.sr;
    const fNote = this.noteHz(I, v.note), tune = fNote / (440 * Math.pow(2, (60 - 69) / 12));
    const tMul = Math.pow(2, (P.decay - 0.5) * 4) * Math.pow(2, (P.size - 0.5) * 2 * I.sizeDecay);
    const slope = I.slope[0] + (I.slope[1] - I.slope[0]) * P.material;
    const stretch = 1 + I.stretch * (P.material - 0.5) * 2;
    const split = P.beat <= 0.5 ? P.beat * 2 : 1 + (P.beat - 0.5) * 6;
    const damp = v.held || v.sustained ? 1 : 1 - 0.97 * P.damp;
    const ex = v.excite, X = ex === 'rub' || ex === 'scrape' ? I.rub : ex === 'breathe' ? I.breathe : null;
    const pos = clamp(P.position + 0.5 * P.bendDepth * this.bendPos, 0, 1), membrane = I.core === 'membrane';
    for (let n = 0; n < v.n; n++) {
      const g = I.groups[v.grp[n]], k = v.mk[n], m = g.modes[k], d = v.md[n];
      const f0 = g.base === 'note' ? fNote * (g.mul || 1) : g.base * Math.pow(tune, g.follow || 0);
      const ratio = m[0] > 1 ? Math.pow(m[0], stretch) : m[0];
      const f = f0 * ratio + (d ? m[3] * split * (0.5 + 0.5 * P.material) : 0);
      const T = clamp((g.t1 || I.t1) * tMul * m[2] * Math.pow(ratio, -slope) * (d ? 0.9 : 1) * damp, 0.004, 120);
      const R = f >= 0.45 * sr || f <= 10 ? 0 : Math.exp(-6.907755278982137 / (T * sr)), w = TAU * f / sr;
      v.R[n] = R; v.w[n] = w; v.c[n] = R * Math.cos(w); v.s[n] = R * Math.sin(w);
      // where it is struck: the centre favours the low (and a drum's round) modes, the edge the high ones
      const posW = (membrane ? (m[4] ? 1 + (0.5 - pos) * 1.4 : 1 + (pos - 0.5) * 1.2) : 1) * Math.pow(k + 1, (pos - 0.5) * 1.2);
      const a = R === 0 ? 0 : m[1] * (m[3] > 0 ? (d ? 0.45 : 0.55) : 1) * (g.exc == null ? 1 : g.exc) * posW;
      v.gi[n] = a;
      const tilt = X && X.tilt ? Math.pow(1 / (k + 1), X.tilt) : 1;
      v.gn[n] = a * Math.sqrt(1 - R * R) * tilt * 40 * (g.noise == null ? 1 : g.noise);
      v.gb[n] = I.bloom && k >= I.bloom.from ? a * Math.sqrt(1 - R * R) * 40 : 0;
    }
    v.ver = this.ver;
    // playing that goes on follows FORCE and RATE live
    v.liveF = (0.15 + 0.85 * P.force) / (0.15 + 0.85 * v.force0);
    v.rollIv = Math.round(sr / (3 * Math.pow(2, P.rate * 3)));
    v.scrRate = (200 + 1800 * P.rate) * (0.3 + 0.7 * P.force) / sr;
    v.ssc = Math.cos(TAU * (0.5 + 2.5 * P.rate) / sr); v.sss = Math.sin(TAU * (0.5 + 2.5 * P.rate) / sr);
    v.wMoved = true;   // the pitch-moving pass (drum drop, water) starts again from these tunings
  };

  RECore.prototype.noteOn = function (id, note, vel) {
    const P = this.p, I = INSTRUMENTS[P.inst], sr = this.sr;
    const v01 = clamp(num(vel, 100) / 127, 0, 1);
    // the same key on the same instrument plays the resonator that is already ringing (as a real bowl or drum would)
    let v = null;
    for (const x of this.voices) if (x.active && !(x.fade > 0) && x.note === note && x.inst === P.inst && x.excite === P.excite) { v = x; break; }
    const fresh = !v;
    if (fresh) v = this.alloc();
    const since = fresh ? 1e12 : this.t - v.onT; v.onT = this.t;
    v.id = id; v.note = note; v.age = ++this.age; v.held = true; v.sustained = false; v.inst = P.inst; v.excite = P.excite;
    v.vrng = rngStep(this.rng ^ (Math.imul(note + 1, 0x9e3779b1) >>> 0)); this.rng = rngStep(this.rng);
    const force = P.force, mal = MALLETS[P.mallet === 'auto' ? I.mallet : P.mallet];
    const hard = clamp(force * (0.55 + 0.45 * v01) + (P.material - 0.5) * 0.3 + mal[2], 0, 1);
    const amp = I.gain * (0.15 + 0.85 * force) * Math.pow(0.2 + 0.8 * v01, 1.3);
    v.force0 = force;
    const ex = P.excite, X = ex === 'rub' || ex === 'scrape' ? I.rub : ex === 'breathe' ? I.breathe : null;
    const struck = ex === 'strike' || ex === 'flam' || ex === 'roll';
    const isPart = I.core === 'particles';
    if (fresh) {
      let n = 0;
      I.groups.forEach((g, gi) => {
        if (gi >= MAXG) return;
        g.modes.forEach((m, k) => {
          const pairs = m[3] > 0 ? 2 : 1;
          for (let d = 0; d < pairs; d++) {
            if (n >= MAXM) return;
            v.grp[n] = gi; v.mk[n] = k; v.md[n] = d; v.re[n] = 0; v.im[n] = 0;
            const pp = clamp((g.pan || 0) + I.width * (((n * 0.6180339887498949) % 1) * 2 - 1) * (g.pan ? 0.3 : 1), -1, 1);
            v.pl[n] = Math.sqrt(0.5 * (1 - pp)); v.pr[n] = Math.sqrt(0.5 * (1 + pp));
            n++;
          }
        });
        v.gimp[gi] = 0; v.glp[gi] = 0;
      });
      v.n = n; v.ng = Math.min(I.groups.length, MAXG);
      v.nlp = 0; v.nenv = 0; v.phc = 1; v.phs = 0; v.lfc = 1; v.lfs = 0; v.hlp1 = 0; v.hlp2 = 0; v.slp = 0;
      v.wc1 = 1; v.ws1 = 0; v.wc2 = 1; v.ws2 = 0; v.slosh = 0; v.wCount = 0; v.scc = 1; v.scs = 0; v.gl = 0; v.glN = 0;
    }
    for (let gi = 0; gi < v.ng; gi++) v.ga[gi] = 1 - Math.exp(-TAU * (2000 + 12000 * hard) / sr);   // the mallet / bead hardness on impacts
    this.tune(v);
    v.amp = amp; v.active = true; v.fade = 0; v.gainNow = 1;
    // ---- the strike pulse: contact time soft .. hard, never longer than a third of the lowest mode's period (a longer pulse cancels it)
    const g0 = I.groups[0], f1 = g0.base === 'note' ? this.noteHz(I, note) * (g0.mul || 1) : g0.base;
    const contact = Math.min((I.contact[0] + (I.contact[1] - I.contact[0]) * hard) * mal[0], (0.33 / f1) * (1 - 0.85 * hard));
    v.pulseN = Math.max(2, Math.round(contact * sr)); v.pulseI = 0; v.pulseAmp = amp * (struck && !isPart ? 1 : 0);
    v.pc = Math.cos(TAU / v.pulseN); v.ps = Math.sin(TAU / v.pulseN); v.pxr = 1; v.pxi = 0;
    v.strikeNoise = I.strikeNoise + mal[1];
    if (ex === 'flam') { v.pulseAmp *= 0.45; v.pulse2 = Math.round((0.018 + 0.03 * (1 - P.rate)) * sr); v.pulse2Amp = 1 / 0.45; }
    else { v.pulse2 = I.double && struck ? Math.round(I.double[0] * sr) : -1; v.pulse2Amp = I.double ? I.double[1] : 0; }
    v.roll = ex === 'roll'; v.rollT = v.rollIv; v.rollAlt = 0; v.rollEnv = 1;
    // rub / scrape / breathe noise
    v.noiseOn = !!X && !isPart; v.nTarget = v.noiseOn ? 1 : 0;
    if (X && !isPart) this.excNoise(v, ex);
    else { v.nGain = 0; v.rotDepth = 0; v.rc = 1; v.rs = 0; v.air = 0; v.scrAmp = 0; }
    // gong bloom (the shimmer that swells after the hit)
    if (I.bloom && struck) {
      const ta = I.bloom.ta, td = I.bloom.td * Math.pow(2, (P.size - 0.5)), tp = Math.log(td / ta) * ta * td / (td - ta);
      v.b1 = 1; v.b2 = 1; v.bd1 = Math.exp(-1 / (td * sr)); v.bd2 = Math.exp(-1 / (ta * sr));
      v.bAmp = amp * I.bloom.amt * force * force / (Math.exp(-tp / td) - Math.exp(-tp / ta));
    } else { v.b1 = 0; v.b2 = 0; v.bd1 = 0; v.bd2 = 0; v.bAmp = 0; }
    // membrane: pitch drop and skin slap (again on every hit of a roll)
    v.glAmt = I.glide && struck ? I.glide.amt * force * (0.4 + 0.6 * v01) : 0;
    if (v.glAmt > 0) { v.gl = v.glAmt; v.glN = Math.min(I.glide.modes, v.n); }
    v.glDec = I.glide ? Math.exp(-32 / (I.glide.tau * sr)) : 0;
    v.slap0 = I.slap && struck ? I.slap.level * amp * (0.3 + 0.7 * hard) * 4 * (1 + mal[1] * 3) : 0;
    v.slap = v.slap0; v.slapDec = I.slap ? Math.exp(-1 / (I.slap.decay * sr)) : 0; v.slapA = I.slap ? 1 - Math.exp(-TAU * I.slap.hp / sr) : 0;
    v.slapB = I.slap && I.slap.lp ? 1 - Math.exp(-TAU * I.slap.lp / sr) : 0; if (fresh) v.slq = 0;
    // water: every hit sloshes it
    if (struck) v.slosh = 1;
    v.sloshDec = Math.exp(-32 / (0.5 * sr));
    // particles: impact density
    if (isPart) {
      const Q = I.particle, sz = Math.pow(2, (P.size - 0.5) * 1.2);
      v.part = true; v.pRate = Q.rate * (0.2 + 0.8 * force) / sr; v.pBody = Q.body; v.pAll = !!Q.all;
      v.pAmp = amp * Q.grain; v.hiss = Q.hiss * amp; v.hA1 = 1 - Math.exp(-TAU * Q.hissHp / sr); v.hA2 = 1 - Math.exp(-TAU * Q.hissLp / sr);
      v.hOpen = Q.hissOpen; v.cluster = Q.cluster; v.clN = 0; v.clT = 0;
      v.rumble = Q.rumble * amp; v.nlpA = 1 - Math.exp(-TAU * 300 / sr);
      v.flutter = ex === 'scrape' ? 0.9 : Q.flutter; v.pFirst = struck && ex !== 'roll' && !!Q.all;   // chimes: the first clapper hit sounds at once
      v.pMode = ex === 'roll' ? 'roll' : struck ? 'strike' : ex === 'breathe' ? 'breathe' : 'rub';
      if (v.pMode === 'strike') {
        const ta = Q.strike.ta * sz, td = Q.strike.td * sz, tp = Math.log(td / ta) * ta * td / (td - ta);
        v.g1 = 1; v.g2 = 1; v.gd1 = Math.exp(-1 / (td * sr)); v.gd2 = Math.exp(-1 / (ta * sr)); v.gNorm = 1 / (Math.exp(-tp / td) - Math.exp(-tp / ta));
      } else {
        const X2 = ex === 'breathe' ? I.breathe : I.rub;
        const xg = (X2.gain || 1) * (ex === 'scrape' ? I.scrape.gain : 1);
        v.pAmp *= xg; v.hiss *= xg; v.rumble *= xg;
        v.g1 = 0; v.g2 = 0; v.nTarget = 1; v.nAtk = 1 - Math.exp(-1 / (X2.attack * sr)); v.nRel = 1 - Math.exp(-1 / (X2.release * sr));
        const per = ex === 'breathe' ? I.breathe.period * sz : 1 / 0.9;
        v.rc = Math.cos(TAU / (per * sr)); v.rs = Math.sin(TAU / (per * sr));
      }
      v.lc = Math.cos(TAU * 0.37 / sr); v.ls = Math.sin(TAU * 0.37 / sr);
    } else v.part = false;
    // expressive play: a quick repeat of the key rolls; a strike held long enough turns into the held gesture
    v.holdLeft = 0; v.holdG = P.hold === 'auto' ? HOLD_AUTO[P.inst] : P.hold;
    if (struck && ex !== 'roll') {
      if (P.repeat && since < P.repeatT * sr) this.beginGesture(v, 'roll');
      else if (v.holdG !== 'none') v.holdLeft = Math.round(P.holdT * sr);
    }
  };

  // the noise of rub / scrape / breathe on a modal or membrane voice (at the note's amplitude and FORCE)
  RECore.prototype.excNoise = function (v, ex) {
    const P = this.p, I = INSTRUMENTS[v.inst], sr = this.sr, amp = v.amp, force = v.force0;
    const X = ex === 'breathe' ? I.breathe : I.rub;
    v.nAtk = 1 - Math.exp(-1 / ((ex === 'scrape' ? 0.12 : X.attack) * sr)); v.nRel = 1 - Math.exp(-1 / (X.release * sr));
    v.nlpA = 1 - Math.exp(-TAU * (ex === 'scrape' ? 6000 : X.lp) * (0.6 + 0.8 * P.material) / sr);
    v.nGain = amp * X.gain * (0.4 + 0.6 * force) * (ex === 'scrape' ? 0.35 * I.scrape.gain : 1);
    const rot = ex === 'rub' ? X.rot : ex === 'scrape' ? 0 : 1 / X.period;
    v.rotDepth = ex === 'rub' ? X.rotDepth : ex === 'scrape' ? 0 : X.depth; v.rc = Math.cos(TAU * rot / sr); v.rs = Math.sin(TAU * rot / sr);
    v.air = ex === 'breathe' ? (X.air || 0) * amp : 0;
    v.scrAmp = ex === 'scrape' ? amp * 0.06 * I.scrape.gain : 0;
  };

  // a struck note goes on into a held gesture: roll, rub, scrape or breathe
  RECore.prototype.beginGesture = function (v, g) {
    const I = INSTRUMENTS[v.inst], sr = this.sr;
    if (v.part) {
      const Q = I.particle, X2 = g === 'breathe' ? I.breathe : I.rub, sz = Math.pow(2, (this.p.size - 0.5) * 1.2);
      const xg = (X2.gain || 1) * (g === 'scrape' ? I.scrape.gain : 1);
      v.pAmp *= xg; v.hiss *= xg; v.rumble *= xg;
      v.g1 = 0; v.g2 = 0; v.nTarget = 1; v.nAtk = 1 - Math.exp(-1 / (X2.attack * sr)); v.nRel = 1 - Math.exp(-1 / (X2.release * sr));
      const per = g === 'breathe' ? I.breathe.period * sz : 1 / 0.9;
      v.rc = Math.cos(TAU / (per * sr)); v.rs = Math.sin(TAU / (per * sr));
      v.pMode = g === 'roll' ? 'roll' : g === 'breathe' ? 'breathe' : 'rub'; v.rollEnv = 1;
      v.flutter = g === 'scrape' ? 0.9 : Q.flutter; v.pFirst = false;
      if (g !== 'roll') v.excite = g;
    } else if (g === 'roll') { v.roll = true; v.rollT = v.rollIv; v.rollEnv = 1; }
    else { v.excite = g; this.tune(v); this.excNoise(v, g); v.noiseOn = true; v.nTarget = 1; }
  };

  RECore.prototype.noteOff = function (id) {
    for (const v of this.voices) if (v.active && v.id === id && v.held) { if (this.sustainOn) v.sustained = true; else this.release(v); }
  };
  RECore.prototype.release = function (v) { v.held = false; v.sustained = false; v.nTarget = 0; v.roll = false; v.holdLeft = 0; if (this.p.damp > 0) this.tune(v); };
  RECore.prototype.sustain = function (on) {
    this.sustainOn = !!on;
    if (!on) for (const v of this.voices) if (v.active && v.sustained) this.release(v);
  };
  RECore.prototype.panic = function () { for (const v of this.voices) v.active = false; };
  // CHOKE: a hand on the instrument: everything sounding fades out over about 40 ms
  RECore.prototype.choke = function () { for (const v of this.voices) if (v.active) { v.fade = 1 - Math.exp(-1 / (0.04 * this.sr)); v.held = false; v.holdLeft = 0; } };
  RECore.prototype.activeVoices = function () { let n = 0; for (const v of this.voices) if (v.active) n++; return n; };

  // soft ceiling: untouched below 0.7, then a smooth knee towards 1
  function soft(x) { const a = x < 0 ? -x : x; if (a <= 0.7) return x; const u = (a - 0.7) / 0.3, y = 0.7 + 0.3 * u / (1 + u); return x < 0 ? -y : y; }

  /* render frames [off, off + n) of L and R (written, not added) */
  RECore.prototype.render = function (L, R, off, n) {
    for (let i = 0; i < n; i++) { L[off + i] = 0; R[off + i] = 0; }
    for (const v of this.voices) if (v.active) { if (v.ver !== this.ver) this.tune(v); this.renderVoice(v, L, R, off, n); }
    // TONE: CUTOFF (60 Hz .. 12 kHz, exponential: every part of the dial is heard) and RESO on everything Elements makes (a TPT state-variable low-pass, glided over ~10 ms).
    // Wide open with no resonance it is skipped entirely, so the sound is exactly as before.
    const P = this.p, tgt = P.cutoff, sr = this.sr;
    if (tgt < 0.999 || P.reso > 0 || this.fOn) {
      this.fOn = true; const gl = 1 - Math.exp(-1 / (0.01 * sr)), k = 0.06 + 1.94 * Math.pow(1 - P.reso, 1.6), comp = 1 / (1 + 0.6 * P.reso);
      let fc = this.fc, a1 = 0, a2 = 0, a3 = 0, last = -1, l1 = this.f1L, l2 = this.f2L, r1 = this.f1R, r2 = this.f2R;
      for (let i = off; i < off + n; i++) {
        fc += (tgt - fc) * gl;
        if (fc !== last) { last = fc; const g2 = Math.tan(Math.PI * Math.min(60 * Math.pow(200, fc), 0.45 * sr) / sr); a1 = 1 / (1 + g2 * (g2 + k)); a2 = g2 * a1; a3 = g2 * a2; }
        let v3 = L[i] - l2, v1 = a1 * l1 + a2 * v3, v2 = l2 + a2 * l1 + a3 * v3; l1 = 2 * v1 - l1; l2 = 2 * v2 - l2; L[i] = v2 * comp;
        v3 = R[i] - r2; v1 = a1 * r1 + a2 * v3; v2 = r2 + a2 * r1 + a3 * v3; r1 = 2 * v1 - r1; r2 = 2 * v2 - r2; R[i] = v2 * comp;
      }
      this.fc = fc; this.f1L = l1; this.f2L = l2; this.f1R = r1; this.f2R = r2;
      if (tgt >= 0.999 && P.reso <= 0 && fc > 0.9989 && Math.abs(l1) + Math.abs(r1) < 1e-9) { this.fOn = false; this.fc = 1; this.f1L = this.f2L = this.f1R = this.f2R = 0; }
    }
    const g = this.p.level;
    for (let i = off; i < off + n; i++) { L[i] = soft(L[i] * g); R[i] = soft(R[i] * g); }
    this.t += n;
  };

  RECore.prototype.renderVoice = function (v, L, R, off, n) {
    const N = v.n, G = v.ng, re = v.re, im = v.im, c = v.c, s = v.s, gi = v.gi, gn = v.gn, gb = v.gb, pl = v.pl, pr = v.pr, grp = v.grp;
    const gimp = v.gimp, glp = v.glp, ga = v.ga, gx = v.gx, water = this.p.water, fl = v.liveF * this.pm;
    let rng = v.vrng, energy = 0, busy = false;
    for (let i = 0; i < n; i++) {
      // ---- held long enough: the strike goes on into the held gesture
      if (v.holdLeft > 0 && --v.holdLeft === 0 && v.held) this.beginGesture(v, v.holdG);
      // ---- moving pitch, every 32 samples: a drum's drop after a hit, and WATER (waver + slosh)
      if (v.glN > 0 || water > 0 || v.wMoved) {
        if (v.wCount === 0) {
          let a = v.wc1 * this.w1c - v.ws1 * this.w1s; v.ws1 = v.wc1 * this.w1s + v.ws1 * this.w1c; v.wc1 = a;
          a = v.wc2 * this.w2c - v.ws2 * this.w2s; v.ws2 = v.wc2 * this.w2s + v.ws2 * this.w2c; v.wc2 = a;
          const mw = 1 + water * (0.018 * v.ws1 + 0.01 * v.ws2 - 0.025 * v.slosh);
          v.slosh *= v.sloshDec;
          const m = 1 + v.gl;
          for (let k = 0; k < N; k++) { const w = v.w[k] * (k < v.glN ? m : 1) * mw; c[k] = v.R[k] * Math.cos(w); s[k] = v.R[k] * Math.sin(w); }
          v.gl *= v.glDec;
          if (v.gl < 1e-5) { v.gl = 0; v.glN = 0; }
          v.wMoved = water > 0 || v.glN > 0;   // one more pass after it stops: back to the plain tuning
        }
        v.wCount = (v.wCount + 1) & 31;
      }
      // ---- noise
      rng = rngStep(rng); const nz = rng / 2147483648 - 1;
      // ---- roll: the next hit (slightly uneven, alternating hands)
      if (v.roll) {
        if (--v.rollT <= 0) {
          rng = rngStep(rng); const u = rng / 4294967296;
          v.rollT = Math.max(16, Math.round(v.rollIv * (0.88 + 0.24 * u))); v.rollAlt ^= 1;
          v.pulseI = 0; v.pxr = 1; v.pxi = 0; v.pulseAmp = v.part ? 0 : v.amp * fl * (0.65 + 0.35 * u) * (v.rollAlt ? 0.85 : 1);
          if (v.glAmt > 0) { v.gl = v.glAmt * 0.6; v.glN = Math.min(4, N); }
          v.slap = v.slap0 * 0.7; v.slosh = 1; v.rollEnv = 1;
        }
      }
      // ---- the strike pulse (raised cosine, area 1) plus a little contact noise
      let pulse = 0;
      if (v.pulseI < 0) v.pulseI++;   // the gap before a second hit (flam, tingsha's clash)
      else if (v.pulseI < v.pulseN) {
        const shape = (1 - v.pxr) / v.pulseN;
        pulse = v.pulseAmp * shape * (1 + v.strikeNoise * nz * 4);
        const xr = v.pxr * v.pc - v.pxi * v.ps; v.pxi = v.pxr * v.ps + v.pxi * v.pc; v.pxr = xr;
        v.pulseI++;
        if (v.pulseI === v.pulseN && v.pulse2 > 0) { v.pulseI = -v.pulse2; v.pulse2 = -1; v.pulseAmp *= v.pulse2Amp; v.pxr = 1; v.pxi = 0; }
      }
      // ---- rub / scrape / breathe noise, with its slow rotation or swell; scrape adds grains, in strokes
      let exN = 0, air = 0, grain = 0;
      if (v.nGain > 0) {
        v.nenv += (v.nTarget - v.nenv) * (v.nTarget > v.nenv ? v.nAtk : v.nRel);
        v.nlp += (nz - v.nlp) * v.nlpA;
        const pr2 = v.phc * v.rc - v.phs * v.rs; v.phs = v.phc * v.rs + v.phs * v.rc; v.phc = pr2;
        const mod = v.excite === 'rub' ? 1 + v.rotDepth * v.phs : 1 - v.rotDepth * (0.5 + 0.5 * v.phc);
        exN = v.nGain * fl * v.nenv * v.nlp * mod;
        air = v.air * v.nenv * mod * (nz - v.nlp);
        if (v.scrAmp > 0) {
          const sr2 = v.scc * v.ssc - v.scs * v.sss; v.scs = v.scc * v.sss + v.scs * v.ssc; v.scc = sr2;
          const stroke = v.scs < 0 ? -v.scs : v.scs;
          rng = rngStep(rng);
          if (rng / 4294967296 < v.scrRate * v.nenv * (0.2 + 0.8 * stroke)) { rng = rngStep(rng); grain = v.scrAmp * fl * (0.3 + 0.7 * (rng / 4294967296)) * ((rng & 1) ? 1 : -1); }
          exN *= 0.5 + 0.5 * stroke;
        }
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
          else if (v.pMode === 'roll') { v.rollEnv *= 0.9995; dens = v.nenv * v.rollEnv; }
          else dens = v.nenv * (1 - v.flutter * (0.5 + 0.25 * v.phs + 0.25 * v.lfs));
          dens *= fl;
        }
        if (dens > 0.002 || v.pFirst || v.clN > 0) {
          rng = rngStep(rng);
          let hit = rng / 4294967296 < v.pRate * dens || v.pFirst, scale = 1;
          if (!hit && v.clN > 0 && --v.clT <= 0) { hit = true; scale = 0.6; v.clN--; }   // a pebble's cascade: the next of a little cluster
          if (hit) {
            v.pFirst = false;
            rng = rngStep(rng); const u = rng / 4294967296; rng = rngStep(rng); const u2 = rng / 4294967296;
            const A = v.pAmp * scale * (0.25 + 0.75 * u * u);
            if (v.pAll) gimp[Math.min(G - 1, Math.floor(u2 * G))] += A;
            else { gimp[1 + Math.min(G - 2, Math.floor(u2 * (G - 1)))] += A; gimp[0] += A * v.pBody; }
            if (scale === 1 && v.cluster > 0 && u < v.cluster) { v.clN = 1 + Math.floor(u2 * 3); v.clT = 40 + Math.floor(u * 360); }
          }
          v.hlp1 += (nz - v.hlp1) * v.hA1; const hp = nz - v.hlp1;
          v.hlp2 += (hp - v.hlp2) * v.hA2 * (1 - v.hOpen + v.hOpen * (dens < 1 ? 0.35 + 0.65 * dens : 1));
          hiss = v.hiss * dens * v.hlp2;
          if (v.rumble > 0) { v.nlp += (nz - v.nlp) * v.nlpA; exN = v.rumble * dens * v.nlp; }
          busy = true;
        }
      }
      for (let g = 0; g < G; g++) { glp[g] += (gimp[g] - glp[g]) * ga[g]; gimp[g] = 0; gx[g] = glp[g] + grain; }
      // ---- the modes
      let l = 0, r = 0;
      for (let k = 0; k < N; k++) {
        const x = gi[k] * (pulse + gx[grp[k]]) + gn[k] * exN + gb[k] * bl;
        const a = re[k], b = im[k];
        re[k] = c[k] * a - s[k] * b + x; const y = s[k] * a + c[k] * b; im[k] = y;
        l += y * pl[k]; r += y * pr[k];
      }
      // ---- skin slap
      if (v.slap > 1e-6) { v.slp += (nz - v.slp) * v.slapA; let sl = v.slap * (nz - v.slp); if (v.slapB > 0) { v.slq += (sl - v.slq) * v.slapB; sl = v.slq; } l += sl; r += sl; v.slap *= v.slapDec; }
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
          else if (m.type === 'expr') this.core.setExpr(m);
          else if (m.type === 'choke') this.core.choke();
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
  if (typeof module !== 'undefined' && module.exports) module.exports = { RECore, INSTRUMENTS, EXCITES, MALLETS: MALLET_NAMES, DEFAULT_PARAMS, HOLDS, HOLD_AUTO };
  else root.ResonantElementsDSP = { RECore, INSTRUMENTS, EXCITES, MALLETS: MALLET_NAMES, DEFAULT_PARAMS, HOLDS, HOLD_AUTO };
})(typeof globalThis !== 'undefined' ? globalThis : this);
