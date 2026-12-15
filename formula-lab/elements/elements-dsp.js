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
/*F{*//*BA*/    Object.assign(this.p, BA_DEF); this.baIds = new Array(16).fill(null); this.baNotes = new Int32Array(16); this.baInst = new Array(16).fill(null); this.baN = 0;
    for (const v of this.voices) { v.ba = false; v.bb = new Float64Array(BA_LEN(sr)); v.jb = new Float64Array(BA_LEN(sr)); }
/*}F*//*F{*//*BM*/
    Object.assign(this.p, { mouth: 0, human: 0.5, bpm: 120 }); this.mPos = new Float64Array(32); this.mDur = new Float64Array(32); this.mCode = new Int32Array(32); this.mVel = new Float64Array(32); this.mGl = new Float64Array(32); this.mVox = new Float64Array(32); this.mBend = new Float64Array(32); this.mN = 0; this.mCycle = 4;
    this.mBeat = 0; this.mInc = 120 / 60 / sr; this.mSyncT = -1e12; this.mG0 = 0;
/*}F*/  }
  RECore.INSTRUMENTS = INSTRUMENTS; RECore.EXCITES = EXCITES; RECore.HOLDS = HOLDS; RECore.HOLD_AUTO = HOLD_AUTO; RECore.MALLETS = MALLET_NAMES; RECore.DEFAULT_PARAMS = DEFAULT_PARAMS;

  // pressure 0..1 and pitch bend -1..1, from the mod wheel / aftertouch and the bend wheel
  RECore.prototype.setExpr = function (m) {
    if (m.press !== undefined) { this.press = clamp(num(m.press, 0), 0, 1); this.pm = 1 + 1.5 * this.press * this.p.pressDepth;/*F{*//*DV*/ if (!this.p.bright && INSTRUMENTS[this.p.inst] && INSTRUMENTS[this.p.inst].core === 'membrane') this.ver++;/*}F*/ }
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
    const pos = clamp(P.position/*F{*//*DV*/ + (v.vpo || 0)/*}F*/ + 0.5 * P.bendDepth * this.bendPos, 0, 1), membrane = I.core === 'membrane';/*F{*//*DV*/ const CN = membrane ? RECore.cond(P) : null, RV = membrane && !P.bright;/*}F*/
    for (let n = 0; n < v.n; n++) {
      const g = I.groups[v.grp[n]], k = v.mk[n], m = g.modes[k], d = v.md[n];
      const f0 = g.base === 'note' ? fNote * (g.mul || 1) : g.base * Math.pow(tune, g.follow || 0);
      const ratio = m[0] > 1 ? Math.pow(m[0], stretch) : m[0];
      const f = f0/*F{*//*DV*/ * (CN && g.base === 'note' ? CN.pit * (RV ? 1 + 0.06 * this.press * P.pressDepth : 1) : 1)/*}F*/ * ratio + (d ? m[3] * split * (0.5 + 0.5 * P.material) : 0)/*F{*//*DV*/ + (d && CN && CN.un && !(m[3] > 0) ? f0 * CN.pit * ratio * CN.un * split : 0)/*}F*/;
      const T = clamp((g.t1 || I.t1) * tMul/*F{*//*DV*/ * (CN && g.base === 'note' ? CN.ring : 1) * (RV && g.base === 'note' ? RECore.memT(k, pos) / (1 + 1.5 * this.press * P.pressDepth) : 1) * (g.base === 'note' && k < 2 && P.tail != null && P.tail !== 0.5 ? Math.pow(2, (P.tail - 0.5) * 3) : 1)/*}F*/ * m[2] * Math.pow(ratio, -slope/*F{*//*DV*/ - (CN && g.base === 'note' ? CN.slope : 0)/*}F*/) * (d ? 0.9 : 1) * damp, 0.004, 120);
      const R = f >= 0.45 * sr || f <= 10 ? 0 : Math.exp(-6.907755278982137 / (T * sr)), w = TAU * f / sr;
      v.R[n] = R; v.w[n] = w; v.c[n] = R * Math.cos(w); v.s[n] = R * Math.sin(w);
      // where it is struck: the centre favours the low (and a drum's round) modes, the edge the high ones
      const posW = /*F{*//*DV*/RV && g.base === 'note' ? RECore.memW(k, pos) : /*}F*/(membrane ? (m[4] ? 1 + (0.5 - pos) * 1.4 : 1 + (pos - 0.5) * 1.2) : 1) * Math.pow(k + 1, (pos - 0.5) * 1.2);
      const a = R === 0 ? 0 : m[1] * (m[3] > 0 ? (d ? 0.45 : 0.55) : 1) * (g.exc == null ? 1 : g.exc) * posW/*F{*//*DV*/ * (CN && g.base === 'note' ? (k === 0 ? CN.low : 1 + CN.hi * k / 7) : 1) * (v.dp && v.dp[n] && !(m[3] > 0) ? (d ? 0.45 : 0.55) : 1)/*}F*/;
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
    v.force0 = force;/*F{*//*DV*/
    // the stroke: accents land nearer the rim (brighter, more drop, a longer ring), ghost notes nearer the centre (a muted thud)
    v.vpo = I.core === 'membrane' && !P.bright ? (v01 - 0.65) * 0.6 + ((v.vrng >>> 8) / 16777216 - 0.5) * 0.08 : 0;   // + a hand never lands twice on the same spot
/*}F*/
    const ex = P.excite, X = ex === 'rub' || ex === 'scrape' ? I.rub : ex === 'breathe' ? I.breathe : null;
    const struck = ex === 'strike' || ex === 'flam' || ex === 'roll';
    const isPart = I.core === 'particles';
    if (fresh) {
      let n = 0;
      I.groups.forEach((g, gi) => {
        if (gi >= MAXG) return;
        g.modes.forEach((m, k) => {
          const pairs = m[3] > 0/*F{*//*DV*/ || (I.core === 'membrane' && !P.bright && g.base === 'note' && !m[4])/*}F*/ ? 2 : 1;
          for (let d = 0; d < pairs; d++) {
            if (n >= MAXM) return;
            v.grp[n] = gi; v.mk[n] = k; v.md[n] = d;/*F{*//*DV*/ (v.dp || (v.dp = new Uint8Array(MAXM)))[n] = pairs - 1;/*}F*/ v.re[n] = 0; v.im[n] = 0;
            const pp = clamp((g.pan || 0) + I.width * (((n * 0.6180339887498949) % 1) * 2 - 1) * (g.pan ? 0.3 : 1), -1, 1);
            v.pl[n] = Math.sqrt(0.5 * (1 - pp)); v.pr[n] = Math.sqrt(0.5 * (1 + pp));
            n++;
          }
        });
        v.gimp[gi] = 0; v.glp[gi] = 0;
      });
      v.n = n; v.ng = Math.min(I.groups.length, MAXG);/*F{*//*DV*/ v.np2 = 0; for (let j = 0; j < n; j++) if (v.grp[j] === 0 && v.md[j] === 1) v.np2++;/*}F*/
      v.nlp = 0; v.nenv = 0; v.phc = 1; v.phs = 0; v.lfc = 1; v.lfs = 0; v.hlp1 = 0; v.hlp2 = 0; v.slp = 0;
      v.wc1 = 1; v.ws1 = 0; v.wc2 = 1; v.ws2 = 0; v.slosh = 0; v.wCount = 0; v.scc = 1; v.scs = 0; v.gl = 0; v.glN = 0;
    }
    for (let gi = 0; gi < v.ng; gi++) v.ga[gi] = 1 - Math.exp(-TAU * (2000 + 12000 * hard) / sr);   // the mallet / bead hardness on impacts
    this.tune(v);
    v.amp = amp; v.active = true; v.fade = 0; v.gainNow = 1;
    // ---- the strike pulse: contact time soft .. hard, never longer than a third of the lowest mode's period (a longer pulse cancels it)
    const g0 = I.groups[0], f1 = g0.base === 'note' ? this.noteHz(I, note) * (g0.mul || 1) : g0.base;
    const contact = Math.min((I.contact[0] + (I.contact[1] - I.contact[0]) * hard) * mal[0]/*F{*//*DV*/ * (I.core === 'membrane' ? RECore.cond(P).atk : 1)/*}F*/, (0.33 / f1/*F{*//*DV*/ / (I.core === 'membrane' ? RECore.cond(P).pit : 1)/*}F*/) * (1 - 0.85 * hard));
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
    v.glAmt = I.glide && struck ? I.glide.amt * force * (0.4 + 0.6 * v01)/*F{*//*DV*/ * (I.core === 'membrane' ? RECore.cond(P).glide * (1 + 1.5 * (v.vpo || 0)) : 1)/*}F*/ : 0;
    if (v.glAmt > 0) { v.gl = v.glAmt; v.glN = Math.min(I.glide.modes/*F{*//*DV*/ + (I.core === 'membrane' && !P.bright ? v.np2 || 0 : 0)/*}F*/, v.n); }
    v.glDec = I.glide ? Math.exp(-32 / (I.glide.tau * sr)) : 0;
    v.slap0 = I.slap && struck ? I.slap.level * amp * (0.3 + 0.7 * hard) * 4 * (1 + mal[1] * 3)/*F{*//*DV*/ * (I.core === 'membrane' && P.fur ? 0.4 : 1)/*}F*/ : 0;
    v.slap = v.slap0; v.slapDec = I.slap ? Math.exp(-1 / (I.slap.decay * sr)) : 0; v.slapA = I.slap ? 1 - Math.exp(-TAU * I.slap.hp / sr) : 0;
    v.slapB = I.slap && I.slap.lp ? 1 - Math.exp(-TAU * I.slap.lp / sr) : 0; if (fresh) v.slq = 0;/*F{*//*DV*/ v.bright = P.bright ? 1 : 0; if (fresh) { v.slp2 = 0; v.slq2 = 0; v.slq3 = 0; }
    if (I.core === 'membrane' && !P.bright) RECore.memOn(this, v, P, I, note, v01, fresh, struck);   // open back, the back of the drum, a re-hit damping the ring
    else v.mb = 0;
    RECore.lowOn(this, v, P, I, note, v01, struck);/*}F*/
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
/*F{*//*DV*/
    if (this.bodyOn || RECore.bodyActive(this.p)) RECore.bodyFx(this, L, R, off, n);
/*}F*/    // TONE: CUTOFF (60 Hz .. 12 kHz, exponential: every part of the dial is heard) and RESO on everything Elements makes (a TPT state-variable low-pass, glided over ~10 ms).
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
/*F{*//*DV*/      if (v.chk > 0) { v.chk--; const q = v.chkG; for (let k = 0; k < N; k++) { re[k] *= q; im[k] *= q; } }   // the mallet resting on the skin of a ringing drum
/*}F*/      let l = 0, r = 0;
      for (let k = 0; k < N; k++) {
        const x = gi[k] * (pulse + gx[grp[k]]) + gn[k] * exN + gb[k] * bl;
        const a = re[k], b = im[k];
        re[k] = c[k] * a - s[k] * b + x; const y = s[k] * a + c[k] * b; im[k] = y;
        l += y * pl[k]; r += y * pr[k];
      }
      // ---- skin slap
      if (v.slap > 1e-6/*F{*//*DV*/ && v.bright/*}F*/) { v.slp += (nz - v.slp) * v.slapA; let sl = v.slap * (nz - v.slp); if (v.slapB > 0) { v.slq += (sl - v.slq) * v.slapB; sl = v.slq; } l += sl; r += sl; v.slap *= v.slapDec; }/*F{*//*DV*/
      // the skin slap, re-voiced (BRIGHT off): the same band, but two filter stages below it and three above, so no noise leaks over it (the old one-pole
      // slopes let white noise through at about -35 dB above 2 kHz: a hi-hat fizz on every hit)
      else if (v.slap > 1e-6) { v.slp += (nz - v.slp) * v.slapA; v.slp2 += ((nz - v.slp) - v.slp2) * v.slapA; let sl = v.slap * ((nz - v.slp) - v.slp2);
        if (v.slapB > 0) { v.slq += (sl - v.slq) * v.slapB; v.slq2 += (v.slq - v.slq2) * v.slapB; v.slq3 += (v.slq2 - v.slq3) * v.slapB; sl = v.slq3 * 1.25; } l += sl; r += sl; v.slap *= v.slapDec; }/*}F*/
/*F{*//*DV*/
      if (v.mb) { rng = rngStep(rng); RECore.memBack(v, l, r, rng / 2147483648 - 1); l = v.ol; r = v.or; }
      if (v.lowA > 1e-6) { const y = RECore.lowTick(v); l += y; r += y; }
/*}F*/      l += air + hiss; r += air + hiss * 0.8;
      if (v.fade > 0) { v.gainNow -= v.gainNow * v.fade; l *= v.gainNow; r *= v.gainNow; }
      L[off + i] += l * 0.25; R[off + i] += r * 0.25;
    }
    v.vrng = rng;
    for (let k = 0; k < N; k++) energy += (re[k] < 0 ? -re[k] : re[k]) + (im[k] < 0 ? -im[k] : im[k]);
    for (let g = 0; g < G; g++) energy += glp[g] < 0 ? -glp[g] : glp[g];
    const exciting = /*F{*//*DV*/v.lowA > 1e-5 || /*}F*/v.pulseI < v.pulseN || v.held || v.nenv > 1e-4 || (v.bAmp > 0 && v.b1 > 1e-4) || (v.part && v.pMode === 'strike' && v.g1 > 1e-4) || busy;
    if ((!exciting && energy < 3e-5) || (v.fade > 0 && v.gainNow < 1e-3)) { v.active = false; v.fade = 0; }
  };

/*F{*//*BA*/
  /* ---------------- BREATH & AIR (trial 57): two more cores, inside this engine ----------------
     air  an air jet over a waveguide bore: Native American flute, fujara, shakuhachi
          The jet: the returning wave, delayed by the jet's travel time, through a cubic that clamps at +-2/3 (no corner), times
          the breath. Which register sounds is chosen by the breath with hysteresis (the jet delay is set to that register's
          half period, so the jet feeds it in phase); the bore stays the fingering's length, so overblown notes are its harmonics.
     lip  a lip reed (a mass-spring resonator, the Bernoulli flow solved exactly against the bore each sample) into a bore that
          inverts at the bell: didgeridoo (vocal-tract vowel formants, growl, circular-breath pulse), conch (a few bell resonances)
     Tuning: the bore delay is the period minus the reflection filter's phase delay at the sounding frequency; what the jet and
     the lips still pull is taken out slowly by a period tracker (as a player lips a note in tune).
     Breath: velocity and FORCE set it, mod wheel / aftertouch / CC2 push it (the larger wins), and the gestures shape it:
     BLOW (steady, tongued), SWELL, SIGH, PULSE (circular breathing on the didgeridoo), CASCADE (the fujara's rozfuk).
     Pitch bend: half-holing (with SNAP, towards the next hole of the minor pentatonic), meri on the shakuhachi.
     Arithmetic: only + - * / sqrt floor and comparisons, with this file's own sine, exp and atan, so the C++ matches exactly.
     All coefficients come from the sample rate; buffers are made once (the constructor); states below 1e-15 are flushed. */
  const BA_PI = 3.141592653589793, BA_TAU = 6.283185307179586, BA_HPI = 1.5707963267948966, BA_LN2 = 0.6931471805599453;
  function baSin(x) {
    const k = Math.floor(x / BA_TAU + 0.5); let r = x - k * BA_TAU;
    if (r > BA_HPI) r = BA_PI - r; else if (r < -BA_HPI) r = -BA_PI - r;
    const z = r * r;
    return r * (1 + z * (-1 / 6 + z * (1 / 120 + z * (-1 / 5040 + z * (1 / 362880 + z * (-1 / 39916800 + z * (1 / 6227020800 + z * (-1 / 1307674368000))))))));
  }
  const baCos = (x) => baSin(x + BA_HPI);
  function baExp(x) {
    if (x < -700) return 0; if (x > 700) x = 700;
    const k = Math.floor(x / BA_LN2 + 0.5), r = x - k * BA_LN2;
    let p = 1; for (let i = 14; i >= 1; i--) p = 1 + r * p / i;
    if (k > 0) for (let i = 0; i < k; i++) p *= 2; else for (let i = 0; i < -k; i++) p *= 0.5;
    return p;
  }
  const baExp2 = (y) => baExp(y * BA_LN2);
  function baAtan(x) {
    const neg = x < 0; if (neg) x = -x; const inv = x > 1; if (inv) x = 1 / x;
    x = x / (1 + Math.sqrt(1 + x * x)); x = x / (1 + Math.sqrt(1 + x * x));
    const z = x * x; let p = 1 / 23; for (let i = 21; i >= 1; i -= 2) p = 1 / i - z * p;
    const r = 4 * x * p; const a = inv ? BA_HPI - r : r; return neg ? -a : a;
  }
  const baTan = (x) => baSin(x) / baCos(x);
  // the jet: a cubic that clamps at +-2/3 where its slope reaches zero (continuous, no corner)
  const baJet = (x) => (x >= 1 ? 2 / 3 : x <= -1 ? -2 / 3 : x - x * x * x / 3);
  // phase delay in samples of y += a (x - y) at w (radians per sample)
  const baLpDelay = (a, w) => baAtan((1 - a) * baSin(w) / (1 - (1 - a) * baCos(w))) / w;
  // 4-point Lagrange read of x[n - d] (w: the index of x[n]; d >= 2)
  function baRead(buf, L, w, d) {
    const pos = w - d, i = Math.floor(pos), t = pos - i;
    let i0 = i - 1; if (i0 < 0) i0 += L; let i1 = i0 + 1; if (i1 >= L) i1 -= L; let i2 = i1 + 1; if (i2 >= L) i2 -= L; let i3 = i2 + 1; if (i3 >= L) i3 -= L;
    const tm1 = t - 1, tm2 = t - 2, tp1 = t + 1;
    return -t * tm1 * tm2 / 6 * buf[i0] + tp1 * tm1 * tm2 / 2 * buf[i1] - tp1 * t * tm2 / 2 * buf[i2] + tp1 * t * tm1 / 6 * buf[i3];
  }
  const BA_LEN = (sr) => Math.ceil(sr / 12) + 8;   // the longest bore: 12 Hz
  const BA_PENTA = [0, 3, 5, 7, 10, 12];           // minor pentatonic (the flutes' own holes)
  const baDeg = (j) => 12 * Math.floor(j / 5) + BA_PENTA[((j % 5) + 5) % 5];   // the j-th hole above the tonic, in semitones
  const baZ = (x) => (x < 1e-15 && x > -1e-15 ? 0 : x);   // denormal guard
  // didgeridoo mouth: vowel formants F1, F2 (Hz) for u o a e i (VOWEL 0..1 slides through them)
  const BA_VOWELS = [[320, 800], [500, 1000], [750, 1250], [500, 1800], [300, 2300]];
  const BA_EXCITES = ['blow', 'swell', 'sigh', 'pulse', 'cascade'];
  // the older gestures on a breath instrument, and the breath gestures on a struck one
  const BA_FROM_OLD = { strike: 'blow', flam: 'blow', roll: 'pulse', rub: 'swell', scrape: 'blow', breathe: 'sigh' };
  const BA_TO_OLD = { blow: 'strike', swell: 'rub', sigh: 'breathe', pulse: 'roll', cascade: 'roll' };
  const BA_HARM = (n, odd) => { const m = []; for (let k = 1; k <= n; k++) m.push([odd ? 2 * k - 1 : k, 1 / k, 1, 0, 0]); return m; };
  const BA_BASE = { gain: 1, width: 0, sizeSemis: 0, sizeDecay: 0, t1: 4, slope: [1, 1], stretch: 0, contact: [0.001, 0.001], strikeNoise: 0, mallet: 'hand',
    rub: { attack: 0.05, release: 0.2, rot: 0, rotDepth: 0, lp: 3000, tilt: 0, gain: 1 }, breathe: { attack: 0.3, release: 0.3, period: 4, depth: 0.5, lp: 3000, tilt: 0, gain: 1, air: 0 }, scrape: { gain: 1 } };
  /* ba: kind air / lip; keyReg: the register that sounds the key (the fujara plays on harmonics 2..8 of a long bore: key = 4th);
     regs [lowest, highest] and up: the breath each register needs to jump to the next (down again at 0.82 x: hysteresis);
     lp: the open end's reflection low-pass (Hz, at MATERIAL 0.5); g: the round trip's loss (DECAY 0.5); K: jet gain; ke: the end
     reflection back into the bore; noise: turbulence in the jet; air: breath noise heard; chiff: the tongued onset; out: level */
  const BA_INST = {
    naf: Object.assign({}, BA_BASE, { name: 'Native American Flute', core: 'air', transpose: 12, gain: 5.1, groups: [{ base: 'note', modes: BA_HARM(6) }],
      ba: { kind: 'air', bell: [], mouth: 0, keyReg: 1, regs: [1, 2], up: [0.97], lp: 3400, g: 0.975, K: 3.5, ke: 0.5, noise: 0.05, air: 0.018, airLp: 3500, chiff: 0.35, out: 0.55, tonic: 9, pull: 0.004 },
      defaults: { excite: 'blow', force: 0.5, size: 0.5, material: 0.45, decay: 0.5, position: 0.6, air: 0.4, overblow: 0.5, vibrato: 0.3, snap: 0 } }),
    fujara: Object.assign({}, BA_BASE, { name: 'Fujara', core: 'air', transpose: 12, gain: 5.3, groups: [{ base: 'note', mul: 0.25, modes: BA_HARM(8) }],
      ba: { kind: 'air', bell: [], mouth: 0, keyReg: 4, regs: [2, 8], up: [0.17, 0.3, 0.62, 0.8, 1.0, 1.25], lp: 5200, g: 0.99, K: 5, ke: 0.5, noise: 0.07, air: 0.03, airLp: 2500, chiff: 0.25, out: 0.5, tonic: 7, pull: 0 },
      defaults: { excite: 'cascade', force: 0.45, size: 0.5, material: 0.5, decay: 0.55, position: 0.55, air: 0.5, overblow: 0.5, vibrato: 0.15, snap: 0 } }),
    shakuhachi: Object.assign({}, BA_BASE, { name: 'Shakuhachi', core: 'air', transpose: 12, gain: 5.3, groups: [{ base: 'note', modes: BA_HARM(6) }],
      ba: { kind: 'air', bell: [], mouth: 0, keyReg: 1, regs: [1, 3], up: [0.82, 1.18], lp: 2600, g: 0.97, K: 3.2, ke: 0.5, noise: 0.16, air: 0.07, airLp: 4500, chiff: 0.5, out: 0.55, tonic: 2, meri: 1, pull: 0.004 },
      defaults: { excite: 'blow', force: 0.5, size: 0.5, material: 0.5, decay: 0.5, position: 0.62, air: 0.7, overblow: 0.5, vibrato: 0.2, snap: 0 } }),
    didgeridoo: Object.assign({}, BA_BASE, { name: 'Didgeridoo', core: 'lip', transpose: 0, gain: 11, groups: [{ base: 'note', modes: BA_HARM(6, true) }],
      ba: { kind: 'lip', keyReg: 1, regs: [1, 2], up: [0.92], lp: 1500, g: 0.93, lipR: 0.85, Q: 5, k: 0.3, Z: 2.5, h0: 0.05, pmax: 0.7, noise: 0.2, air: 0.01, airLp: 1200, chiff: 0, out: 0.6, mouth: 1, bell: [], pull: 0.07 },
      defaults: { excite: 'pulse', force: 0.55, size: 0.5, material: 0.5, decay: 0.5, position: 0.5, air: 0.3, overblow: 0.5, vowel: 0.35, growl: 0, rate: 0.35 } }),
    conch: Object.assign({}, BA_BASE, { name: 'Conch', core: 'lip', transpose: 12, gain: 3.6, groups: [{ base: 'note', modes: M([[1, 1, 1], [1.88, 0.5, 1], [2.79, 0.35, 1], [3.72, 0.2, 1]]) }],
      ba: { kind: 'lip', keyReg: 1, regs: [1, 2], up: [1.0], lp: 1900, g: 0.92, lipR: 0.88, Q: 6, k: 0.3, Z: 1.2, h0: 0.05, pmax: 0.75, noise: 0.03, air: 0.01, airLp: 2000, chiff: 0, out: 0.6, mouth: 0, pull: 0.09,
        bell: [[1.88, 0.5, 0.06], [2.79, 0.35, 0.05], [3.72, 0.25, 0.04]] },   // [ratio, level, ring seconds]
      defaults: { excite: 'swell', force: 0.55, size: 0.5, material: 0.5, decay: 0.5, position: 0.5, air: 0.3, overblow: 0.5, vowel: 0, growl: 0 } })
  };
  Object.assign(INSTRUMENTS, BA_INST);
  EXCITES.push(...BA_EXCITES);
  Object.keys(BA_INST).forEach((k) => { HOLD_AUTO[k] = 'none'; });
  const BA_DEF = { air: 0.5, overblow: 0.5, vibrato: 0.2, vowel: 0.35, growl: 0, snap: 0, tonic: -1 };   // tonic -1: the instrument's own

  // ---- the breath cores in RECore (the struck cores' methods are wrapped, never changed: with no breath instrument playing they run as before)
  RECore.prototype.baParams = function (p) {
    const q = this.p;
    q.air = clamp(num(p.air, q.air), 0, 1); q.overblow = clamp(num(p.overblow, q.overblow), 0, 1); q.vibrato = clamp(num(p.vibrato, q.vibrato), 0, 1);
    q.vowel = clamp(num(p.vowel, q.vowel), 0, 1); q.growl = clamp(num(p.growl, q.growl), 0, 1);
    if (p.snap !== undefined) q.snap = p.snap ? 1 : 0;
    q.tonic = clamp(Math.round(num(p.tonic, q.tonic)), -1, 11);
    // a breath gesture on a struck instrument plays its nearest struck gesture
    if (!INSTRUMENTS[q.inst].ba && BA_TO_OLD[q.excite]) q.excite = BA_TO_OLD[q.excite];
  };
  // the key's pitch in semitones (with SNAP: the nearest hole of the minor pentatonic, ties to the lower)
  RECore.prototype.baSemi = function (I, note, v) {
    const P = this.p; let n = note; v.rel = -1;
    if (P.snap) {
      const t = P.tonic >= 0 ? P.tonic : I.ba.tonic || 0, rel = ((n - t) % 12 + 12) % 12; let best = 0, bd = 99;
      for (let i = 0; i < BA_PENTA.length; i++) { const d = BA_PENTA[i] > rel ? BA_PENTA[i] - rel : rel - BA_PENTA[i]; if (d < bd) { bd = d; best = BA_PENTA[i]; } }
      n = n - rel + best; v.rel = best === 12 ? 0 : best;
    }
    return n + I.transpose + 12 * this.p.octave;
  };
  RECore.prototype.baInit = function (v, I) {
    const A = I.ba;
    v.vrng = rngStep((this.rng ^ 0x0b1ea7) >>> 0); this.rng = rngStep(this.rng);   // its own noise
    v.ba = true; v.n = 0; v.ng = 0; v.part = false; v.bb.fill(0); v.jb.fill(0); v.wi = 0; v.tick = 0; v.gT = 0;
    v.started = false; v.held = false; v.B = 0; v.Bt = 0; v.lp = 0; v.reg = A.regs[0]; v.D = 0; v.J = 0; v.Dt = 2; v.Jt = 2;
    v.nl = 0; v.chA = 0; v.y1 = 0; v.y2 = 0; v.pb = 0; v.rx = 0; v.dx = 0; v.dy = 0; v.fa1 = 0; v.fa2 = 0; v.fb1 = 0; v.fb2 = 0;
    v.c1 = 0; v.c2 = 0; v.cPrev = 0; v.cLast = -1; v.cCnt = 0; v.cN = 0; v.cPer = 0; v.cf = A.pull; v.per0 = 100; v.vph = 0; v.gph = 0; v.pph = 0;
    for (let k = 0; k < 4; k++) { v.re[k] = 0; v.im[k] = 0; v.c[k] = 0; v.s[k] = 0; }
/*F{*//*BM*/    v.Bm = 1;
/*}F*/    v.vel = 0; v.tongue = 0; v.semi = 0; v.semiT = 0; v.rel = -1; v.fs = 440; v.Ts = 100; v.bias = 0; v.growl = 0; v.vw = 0; v.kick = 0; v.bpe = 0; v.bpd = 0;
  };
  RECore.prototype.baOn = function (id, note, vel) {
    const P = this.p, I = INSTRUMENTS[P.inst], v01 = clamp(num(vel, 100) / 127, 0, 1);
    // the keys held, newest last (mono: the newest sounds; letting it go falls back to the one under it)
    let k = 0; for (let i = 0; i < this.baN; i++) if (this.baIds[i] !== id) { this.baIds[k] = this.baIds[i]; this.baNotes[k] = this.baNotes[i]; this.baInst[k] = this.baInst[i]; k++; }
    this.baN = k;
    if (this.baN >= 16) { for (let i = 1; i < 16; i++) { this.baIds[i - 1] = this.baIds[i]; this.baNotes[i - 1] = this.baNotes[i]; this.baInst[i - 1] = this.baInst[i]; } this.baN = 15; }
    this.baIds[this.baN] = id; this.baNotes[this.baN] = note; this.baInst[this.baN] = P.inst; this.baN++;
    let v = null; for (const x of this.voices) if (x.active && x.ba && !(x.fade > 0) && x.inst === P.inst) { v = x; break; }
    const legato = !!v && v.held;   // a key while another is held: slurred (the breath goes on, the pitch glides)
    if (!v) { v = this.alloc(); this.baInit(v, I); }
    v.id = id; v.note = note; v.age = ++this.age; v.inst = P.inst; v.active = true; v.fade = 0; v.gainNow = 1; v.sustained = false;
    v.excite = BA_FROM_OLD[P.excite] || P.excite;
    v.semiT = this.baSemi(I, note, v);
    if (!v.started) v.semi = v.semiT;
    if (!legato) { v.vel = v01; v.gT = 0; v.tongue = 1; v.pph = 0; v.started = true; }
    v.held = true;
  };
  RECore.prototype.baOff = function (id) {
    let at = -1; for (let i = 0; i < this.baN; i++) if (this.baIds[i] === id) { at = i; break; }
    if (at >= 0) { for (let i = at + 1; i < this.baN; i++) { this.baIds[i - 1] = this.baIds[i]; this.baNotes[i - 1] = this.baNotes[i]; this.baInst[i - 1] = this.baInst[i]; } this.baN--; this.baIds[this.baN] = null; this.baInst[this.baN] = null; }
    let any = false;
    for (const v of this.voices) {
      if (!(v.active && v.ba && v.held && v.id === id)) continue;
      any = true;
      // the newest key still held for this instrument takes over (legato back to it); none: the breath stops
      let j = this.baN - 1; while (j >= 0 && this.baInst[j] !== v.inst) j--;
      if (j >= 0) { v.id = this.baIds[j]; v.note = this.baNotes[j]; v.semiT = this.baSemi(INSTRUMENTS[v.inst], v.note, v); }
      else if (this.sustainOn) v.sustained = true; else this.release(v);
    }
    return at >= 0 || any;
  };

  // every 32 samples: the breath and its gesture, the register, the pitch, and every coefficient (from the sample rate)
  RECore.prototype.baControl = function (v, I) {
    const P = this.p, A = I.ba, sr = this.sr, dt = 32 / sr, air = A.kind === 'air', Lb = v.bb.length;
    const t = v.gT / sr, T = 4 * baExp2(-3 * P.rate), ex = v.excite;
    let g = 1, droop = 0;
    if (ex === 'swell') { const k = t / T; g = k >= 1 ? 1 : 0.15 + 0.85 * k * k * (3 - 2 * k); }
    else if (ex === 'sigh') { if (t < 0.06) g = 0.2 + 0.8 * t / 0.06; else { g = 0.3 + 0.7 * baExp(-(t - 0.06) / (0.5 * T)); droop = -0.5 * (1 - g); } }
    else if (ex === 'pulse') {
      v.pph += dt * 0.6 * baExp2(3 * P.rate); v.pph -= Math.floor(v.pph);
      if (air) { const h = 0.5 - 0.5 * baCos(BA_TAU * v.pph); g = 0.45 + 0.55 * h * h; }
      else g = 0.82 + 0.3 * (v.pph < 0.2 ? baSin(BA_PI * v.pph / 0.2) : 0) - 0.14 * (v.pph > 0.6 ? baSin(BA_PI * (v.pph - 0.6) / 0.4) : 0);   // circular breathing: the cheeks' push, then the quick sniff
    } else if (ex === 'cascade') g = 1 + 1.4 * baExp(-t / (0.12 + 0.45 * (1 - P.rate)));   // the rozfuk: overblown high, falling down the harmonics
    const base = (0.15 + 0.85 * P.force) * (0.4 + 0.6 * v.vel);
    let bt = base * g; const pc = this.press * P.pressDepth; if (pc > bt) bt = pc;
    v.vph += dt * 5.2; v.vph -= Math.floor(v.vph); const vib = P.vibrato * baSin(BA_TAU * v.vph);
    bt *= 1 + 0.12 * vib;
    v.chA = v.tongue * A.chiff * base * baExp(-t / 0.025);
    if (v.chA < 1e-5) { v.chA = 0; v.tongue = 0; }
    v.Bt = v.held || v.sustained ? bt : 0;
    // the register: up when the breath passes its threshold, down only well below it (hysteresis)
    const ob = baExp2((P.overblow - 0.5) * 1.5), r0 = A.regs[0];
    let r = v.reg;
    while (r < A.regs[1] && v.B > A.up[r - r0] * ob) r++;
    while (r > r0 && v.B < 0.82 * A.up[r - 1 - r0] * ob) r--;
    v.reg = r;
    // the pitch: the key (slurs glide), bend (half-holes towards the next hole with SNAP, else +-2 semitones; meri), sigh, vibrato
    v.semi += (v.semiT - v.semi) * (1 - baExp(-dt / 0.045));
    const b = this.bendPos * P.bendDepth; let off = 2 * b;
    if (P.snap && v.rel >= 0) {
      let at = 0; for (let i = 0; i < 5; i++) if (BA_PENTA[i] === v.rel) at = i;
      const x = at + b, f = Math.floor(x), fr = x - f;
      off = baDeg(f) + fr * (baDeg(f + 1) - baDeg(f)) - v.rel;
    }
    const meri = A.meri && b < 0 ? (-b > 1 ? 1 : -b) : 0;
    const semi = v.semi + off + droop + 0.1 * vib/*F{*//*BM*/ + (v.pB || 0)/*}F*/;
    const f1 = 440 * baExp2((semi - 69) / 12) / A.keyReg;
    const fsd = air ? r * f1 : (2 * r - 1) * f1;
    const fc = A.lp * baExp2((P.material - 0.5) * 2) * (1 - 0.45 * meri);
    v.a = 1 - baExp(-BA_TAU * (fc < 0.45 * sr ? fc : 0.45 * sr) / sr);
    const gl = 1 - (1 - A.g) * baExp2((0.5 - P.decay) * 2); v.g = gl < 0.5 ? 0.5 : gl > 0.9995 ? 0.9995 : gl;
    const w = BA_TAU * (fsd < 0.45 * sr ? fsd : 0.45 * sr) / sr, per0 = air ? sr / f1 : sr / (2 * f1);
    if (v.cf > 0.35) v.cf = 0.35; else if (v.cf < -0.35) v.cf = -0.35;
    v.per0 = per0; let D = per0 * (1 + v.cf) - baLpDelay(v.a, w); if (D < 3) D = 3; else if (D > Lb - 6) D = Lb - 6;
    v.Dt = D; if (v.D === 0) v.D = D;
    if (air) { let J = 0.5 * (sr / f1) / r; if (J < 2) J = 2; else if (J > Lb - 6) J = Lb - 6; v.Jt = J; if (v.J === 0) v.J = J; }
    v.fs = fsd; v.Ts = sr / fsd; v.bias = (P.position - 0.5) * 0.6;
    // the period tracker's band-pass at the sounding frequency (TPT, Q 5)
    { const gk = baTan(BA_PI * (fsd < 0.45 * sr ? fsd : 0.45 * sr) / sr); v.ta1 = 1 / (1 + gk * (gk + 0.2)); v.ta2 = gk * v.ta1; v.ta3 = gk * v.ta2; }
    v.an = 1 - baExp(-BA_TAU * A.airLp / sr);
    v.airG = A.air * (0.2 + 1.6 * P.air) * (1 + 1.5 * meri);
    v.turb = A.noise * (0.4 + 1.2 * P.air) * (1 + meri);
    if (!air) {
      // lips that will not start buzzing on a slow breath get a nudge every ~25 ms (as a player re-buzzes), until the tracker hears a tone
      v.bpd = baExp(-1 / (0.02 * sr));
      if (v.B > 0.2 && v.bpe < 0.03 * v.B) { if (++v.kick >= 36) { v.y1 += 0.15; v.kick = 0; } } else v.kick = 0;
      // the lips: a resonator a little below the sounding frequency (POSITION: tighter or looser), its DC gain normalised
      const fl = fsd * A.lipR * baExp2((P.position - 0.5) * 0.4), wl = BA_TAU * fl / sr, Rl = baExp(-BA_PI * fl / (A.Q * sr));
      v.b1 = 2 * Rl * baCos(wl); v.b2 = Rl * Rl; v.gk = (1 - v.b1 + v.b2) * A.k;
      v.gw = BA_TAU * f1 * 1.5 / sr; v.growl = P.growl;
      v.hr = 1 - baExp(-BA_TAU * 150 / sr);   // radiation: the bell passes the highs
      if (A.mouth) {   // the vocal tract: two formants (TPT band-passes) sliding through u o a e i
        const x = P.vowel * 4, i0 = Math.floor(x) > 3 ? 3 : Math.floor(x), fr = x - i0, V0 = BA_VOWELS[i0], V1 = BA_VOWELS[i0 + 1];
        const F1 = V0[0] + fr * (V1[0] - V0[0]), F2 = V0[1] + fr * (V1[1] - V0[1]);
        const g1 = baTan(BA_PI * F1 / sr), g2 = baTan(BA_PI * F2 / sr), k1 = 1 / 5, k2 = 1 / 8;
        v.fA1 = 1 / (1 + g1 * (g1 + k1)); v.fA2 = g1 * v.fA1; v.fA3 = g1 * v.fA2; v.fB1 = 1 / (1 + g2 * (g2 + k2)); v.fB2 = g2 * v.fB1; v.fB3 = g2 * v.fB2;
        v.vw = 0.75;
      }
      for (let k = 0; k < A.bell.length; k++) {   // the shell's own resonances, rung by the sound
        const bf = fsd * A.bell[k][0], R = bf < 0.45 * sr ? baExp(-6.907755278982137 / (A.bell[k][2] * sr)) : 0, wb = BA_TAU * bf / sr;
        v.c[k] = R * baCos(wb); v.s[k] = R * baSin(wb); v.gi[k] = A.bell[k][1] * (1 - R);
      }
    }
  };

  RECore.prototype.baRender = function (v, L, R, off, n) {
    const I = INSTRUMENTS[v.inst], A = I.ba, P = this.p, sr = this.sr, air = A.kind === 'air', bb = v.bb, jb = v.jb, Lb = bb.length;
    const atk = 1 - baExp(-1 / (0.012 * sr)), rel = 1 - baExp(-1 / ((0.03 + 0.3 * (1 - P.damp)) * sr)), sm = 1 - baExp(-1 / (0.004 * sr));
    const G = I.gain * A.out * 0.25, nb = A.bell.length;
    let rng = v.vrng, peak = 0;
    for (let i = 0; i < n; i++) {
      if (v.tick === 0) this.baControl(v, I);
      v.tick = (v.tick + 1) & 31; v.gT++;
      v.B += (v.Bt - v.B) * (v.Bt > v.B ? atk : rel);
      v.D += (v.Dt - v.D) * sm;
      rng = rngStep(rng); const nz = rng / 2147483648 - 1;
      v.nl += (nz - v.nl) * v.an;
      const B = v.B/*F{*//*BM*/ * v.Bm * bpHum(v)/*}F*/, wi = v.wi, wp = wi === 0 ? Lb - 1 : wi - 1;
      let s, o;
      if (air) {
        v.J += (v.Jt - v.J) * sm;
        const b = baRead(bb, Lb, wp, v.D - 1);
        v.lp += v.a * (b - v.lp); const y = v.g * v.lp;
        jb[wi] = -y + (v.turb * B + v.chA) * v.nl * 4;
        const j = baRead(jb, Lb, wi, v.J);
        bb[wi] = B * baJet(A.K * j + v.bias) + A.ke * y;
        s = y; o = y + (v.airG * B + v.chA * 0.5) * v.nl * 4;
      } else {
        v.gph += v.gw; if (v.gph > BA_PI) v.gph -= BA_TAU;
        const gm = v.growl > 0 ? v.growl * (0.5 * baSin(v.gph) + 0.6 * v.nl) : 0;
        const pm = B * A.pmax * (1 + gm) + v.turb * B * v.nl;
        const pr = baRead(bb, Lb, wp, v.D - 1);
        const yl = v.b1 * v.y1 - v.b2 * v.y2 + v.gk * (pm - v.pb); v.y2 = v.y1; v.y1 = yl;
        let h = A.h0 + yl; if (h < 0) h = 0; else if (h > 1) h = 1;   // the lips shut: no flow (they cannot pass each other)
        // pb = pr + Z U with U = h sqrt|pm - pb| sign(pm - pb), solved exactly
        const q = pm - pr, zh = A.Z * h, su = (-zh + Math.sqrt(zh * zh + 4 * (q >= 0 ? q : -q))) / 2;
        v.pb = pr + A.Z * (q >= 0 ? h * su : -h * su);
        v.lp += v.a * (v.pb - v.lp); bb[wi] = -v.g * v.lp;
        s = v.pb;
        v.rx += (s - v.rx) * v.hr; o = (s - v.rx) * 2 + 0.25 * s;   // radiated (the highs) over some of the low body
        if (A.mouth) {
          let x3 = o - v.fa2, x1 = v.fA1 * v.fa1 + v.fA2 * x3, x2 = v.fa2 + v.fA2 * v.fa1 + v.fA3 * x3; v.fa1 = 2 * x1 - v.fa1; v.fa2 = 2 * x2 - v.fa2; const f1o = x1;
          x3 = o - v.fb2; x1 = v.fB1 * v.fb1 + v.fB2 * x3; x2 = v.fb2 + v.fB2 * v.fb1 + v.fB3 * x3; v.fb1 = 2 * x1 - v.fb1; v.fb2 = 2 * x2 - v.fb2;
          o = o * (1 - 0.6 * v.vw) + v.vw * (1.6 * f1o + 1.1 * x1);
        }
        for (let k = 0; k < nb; k++) { const a = v.re[k], bk = v.im[k]; v.re[k] = v.c[k] * a - v.s[k] * bk + o * v.gi[k] * 8; const y = v.s[k] * a + v.c[k] * bk; v.im[k] = y; o += y; }
        if (v.growl > 0) o += v.growl * 0.12 * B * baSin(v.gph);
        o += v.airG * B * v.nl * 4;
      }
      v.wi = wi + 1 >= Lb ? 0 : wi + 1;
      // the period tracker: zero crossings of the band-passed sound against the target period; the bore is corrected slowly
      {
        const x3 = s - v.c2, x1 = v.ta1 * v.c1 + v.ta2 * x3, x2 = v.c2 + v.ta2 * v.c1 + v.ta3 * x3; v.c1 = 2 * x1 - v.c1; v.c2 = 2 * x2 - v.c2;
        const ax = x1 < 0 ? -x1 : x1; v.bpe = ax > v.bpe ? ax : v.bpe * v.bpd;   // how much tone there is (the lips' nudge waits for none)
        v.cCnt++;
        if (v.cPrev < 0 && x1 >= 0) {
          const tc = v.cCnt - 1 + v.cPrev / (v.cPrev - x1);
          if (v.cLast >= 0) {
            const per = tc - v.cLast;
            // a tone is there when periods repeat (within 2 %) several times running: noise through the band-pass never does
            const steady = per > 0.86 * v.Ts && per < 1.16 * v.Ts && B > 0.08 && (per - v.cPer < 0.02 * v.Ts && v.cPer - per < 0.02 * v.Ts);
            v.cPer = per;
            if (steady && (!air || v.reg === 1)) { if (++v.cN > 6) v.cf -= 0.35 * (per - v.Ts) / v.per0; }   // the jet's overblown registers are the bore's own harmonics, in tune as they are: tracked only in the first; a gentle step per period
            else v.cN = 0;
          }
          v.cLast = tc;
        }
        v.cPrev = x1;
      }
      // out: DC blocked (out of the loop), faded when stolen or choked
      const d = o - v.dx + (1 - 2 * BA_PI * 12 / sr) * v.dy; v.dx = o; v.dy = d;
      let y = d * G;
      if (v.fade > 0) { v.gainNow -= v.gainNow * v.fade; y *= v.gainNow; }
      L[off + i] += y; R[off + i] += y;
      const ay = d < 0 ? -d : d; if (ay > peak) peak = ay;
    }
    v.vrng = rng;
    // denormal-safe: small states to exact zero
    const z = baZ;
    v.B = z(v.B); v.lp = z(v.lp); v.nl = z(v.nl); v.y1 = z(v.y1); v.y2 = z(v.y2); v.pb = z(v.pb); v.rx = z(v.rx); v.dx = z(v.dx); v.dy = z(v.dy);
    v.fa1 = z(v.fa1); v.fa2 = z(v.fa2); v.fb1 = z(v.fb1); v.fb2 = z(v.fb2); v.c1 = z(v.c1); v.c2 = z(v.c2); v.bpe = z(v.bpe);
    for (let k = 0; k < nb; k++) { v.re[k] = z(v.re[k]); v.im[k] = z(v.im[k]); }
    if ((!v.held && !v.sustained && v.B < 2e-3 && peak < 2e-4) || (v.fade > 0 && v.gainNow < 1e-3)) { v.active = false; v.fade = 0; v.started = false; }
  };

  { // wrap the struck cores' entry points: a breath instrument goes its own way, everything else runs exactly as before
    const R0 = RECore.prototype, on = R0.noteOn, offk = R0.noteOff, tu = R0.tune, rv = R0.renderVoice, sp = R0.setParams, pan = R0.panic, al = R0.alloc;
    R0.alloc = function () { const v = al.call(this); v.ba = false; return v; };
    R0.noteOn = function (id, note, vel) { if (INSTRUMENTS[this.p.inst].ba) return this.baOn(id, note, vel); return on.call(this, id, note, vel); };
    R0.noteOff = function (id) { if (this.baOff(id)) return; return offk.call(this, id); };
    R0.tune = function (v) { if (v.ba) return; return tu.call(this, v); };
    R0.renderVoice = function (v, L, R, off, n) { if (v.ba) return this.baRender(v, L, R, off, n); return rv.call(this, v, L, R, off, n); };
    R0.setParams = function (p) { sp.call(this, p); this.baParams(p || {}); };
    R0.panic = function () { this.baN = 0; return pan.call(this); };
  }

/*}F*//*F{*//*BM*/
  /* ---------------- BREATH PHRASES (trial 59): every breath instrument articulated like a drummer's bols ----------------
     MOUTH on: a phrase of up to 32 syllables, each at a position (beats) in a cycle, played at the SEQ's tempo (locked to the SEQ
     while it plays; from the note when it does not). Per syllable: a code (stroke + 10 x vowel + 90 x flags), a velocity, a glide (s),
     a voice interval (semitones; -99: the instrument's own) and a bend (semitones).
       stroke  0 none, 1 T, 2 D (tongue taps), 3 K, 4 G (throat stops with a bounce), 5 P, 6 B (cheek pops),
               7 W, 8 Y (no stop: a glide in from oo / ee), 9 R (rolled tongue: a flutter)
       vowel   0 hold, 1 oo, 2 oh, 3 aw, 4 uh, 5 ah, 6 eh, 7 ih, 8 ee   (the didgeridoo's mouth formants; elsewhere the breath's colour)
       flags   1 voice (sung / hummed into it), 2 toot (overblown one register), 4 circular breath (a sniff, then a cheek push with a
               small pitch rise), 8 hi-Q (a resonant formant with a quick upward 'bloop'), 16 silence, 32 FM (a harder voice),
               64 max (a deeper flutter)
     HUMANIZE: each syllable a little late (up to 35 ms at 60 BPM) and a little louder or softer, different every cycle but the same
     every render (hashed, so the plugin matches). With MOUTH off nothing here runs: every instrument renders as in trial 57. */
  const BP_MAX = 32;
  // F1, F2 (Hz) of oo oh aw uh ah eh ih ee, and the start of a W (oo) or Y (ee) glide
  const BP_F = [[300, 870], [500, 900], [570, 840], [340, 900], [730, 1090], [530, 1840], [350, 2000], [270, 2290]];
  // strokes: [cut depth, cut held (s), reopens (s), surge, surge fades (s), glide in from (-1 none, else a vowel index)]
  const BP_ST = [[0, 0, 0, 0, 0, -1], [0.95, 0.012, 0.004, 0.12, 0.03, -1], [0.8, 0.02, 0.01, 0.06, 0.04, -1], [1, 0.03, 0.008, 0.28, 0.06, -1],
    [0.85, 0.035, 0.014, 0.16, 0.07, -1], [0.3, 0.008, 0.006, 0.5, 0.09, -1], [0.2, 0.01, 0.008, 0.3, 0.11, -1], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 7], [0, 0, 0, 0, 0, -1]];
  // a number in 0..1 for syllable i in cycle c (salt: which use), the same in C++
  function bpHash(i, c, salt) { let u = (Math.imul(i + 1, 0x9e3779b1) ^ Math.imul(c + 7, 0x85ebca6b) ^ salt) >>> 0; u = rngStep(rngStep(u)); return u / 4294967296; }
  // the hum of a voice into a flute, per sample (1 when there is none, so nothing changes)
  function bpHum(v) { if (!(v.hum > 0)) return 1; v.hph += v.hw; if (v.hph > BA_PI) v.hph -= BA_TAU; return 1 + v.hum * baSin(v.hph); }
  RECore.prototype.idle = function (n) { this.t += n; this.mBeat += n * this.mInc; };   // silence: nothing renders, but the clock goes on
  RECore.prototype.mouthSync = function (beat) { this.mBeat = num(beat, this.mBeat); this.mSyncT = this.t; };
  {
    const R0 = RECore.prototype, sp = R0.setParams, ren = R0.render, ini = R0.baInit, ctl = R0.baControl, brn = R0.baRender;
    R0.setParams = function (p) {
      sp.call(this, p); p = p || {}; const q = this.p;
      if (p.mouth !== undefined) q.mouth = p.mouth ? 1 : 0;
      q.human = clamp(num(p.human, q.human), 0, 1);
      q.bpm = clamp(num(p.bpm, q.bpm), 20, 400); this.mInc = q.bpm / 60 / this.sr;
      if (p.mPos && p.mDur && p.mCode) {
        let n = 0; const g = (a, i, d) => (a && a.length > i ? num(a[i], d) : d);
        for (let i = 0; i < BP_MAX && i < p.mPos.length; i++) {
          const c = Math.round(num(p.mCode[i], 0));
          this.mPos[n] = clamp(num(p.mPos[i], 0), 0, 64); this.mDur[n] = clamp(num(p.mDur[i], 0.25), 0.01, 64); this.mCode[n] = c >= 0 && c < 11520 ? c : 0;
          this.mVel[n] = clamp(g(p.mVel, i, 0.85), 0, 1.5); this.mGl[n] = clamp(g(p.mGl, i, 0.02), 0.001, 2);
          this.mVox[n] = clamp(g(p.mVox, i, -99), -99, 24); this.mBend[n] = clamp(g(p.mBend, i, 0), -12, 12); n++;
        }
        this.mN = n; this.mCycle = clamp(num(p.mCycle, 4), 0.25, 64);
      }
    };
    R0.render = function (L, R, off, n) { const r = ren.call(this, L, R, off, n); this.mBeat += n * this.mInc; return r; };
    R0.baInit = function (v, I) {
      ini.call(this, v, I);
      v.pI = -1; v.pCyc = -1e9; v.pK = 0; v.pT = 0; v.pDur = 0; v.pG = 1; v.pV = 0.85; v.pFl = 0; v.pTr = 0; v.pGl = 0.02; v.pVr = 0; v.pBT = 0; v.pB = 0;
      v.vox = 0; v.fph = 0; v.hum = 0; v.hph = 0; v.hw = 0; v.f1c = 500; v.f2c = 1000; v.f1T = 500; v.f2T = 1000;
      if (this.p.mouth && this.t - this.mSyncT > 2 * this.sr) this.mBeat = 0;   // no SEQ clock: the phrase starts on the note
    };
    R0.baRender = function (v, L, R, off, n) { this.mG0 = v.gT; return brn.call(this, v, L, R, off, n); };
    R0.baControl = function (v, I) {
      ctl.call(this, v, I);
      const P = this.p, A = I.ba;
      if (!P.mouth || this.mN === 0) return;
      const sr = this.sr, dt = 32 / sr, air = A.kind === 'air';
      // where the phrase is: the last syllable whose (humanised) start has passed
      const beat = this.mBeat + (v.gT - this.mG0) * this.mInc, cyc = Math.floor(beat / this.mCycle), c = beat - cyc * this.mCycle;
      let idx = -1;
      for (let i = 0; i < this.mN; i++) if (this.mPos[i] + bpHash(i, cyc, 0x51) * P.human * 0.035 <= c) idx = i;
      if (idx >= 0 && (idx !== v.pI || cyc !== v.pCyc)) {
        const code = this.mCode[idx], st = code % 10, vo = Math.floor(code / 10) % 9, fl = Math.floor(code / 90) % 128;
        v.pK = st; v.pT = 0; v.pDur = this.mDur[idx] * 60 / P.bpm; v.pFl = fl; v.pV = this.mVel[idx]; v.pGl = this.mGl[idx]; v.pBT = this.mBend[idx];
        v.pG = (0.25 + 0.85 * v.pV) * (1 + (bpHash(idx, cyc, 0xa7) * 2 - 1) * 0.3 * P.human);
        v.pVr = this.mVox[idx] > -90 ? baExp2(this.mVox[idx] / 12) : 0;   // the voice's interval above the note (0: the instrument's own)
        const from = BP_ST[st][5];
        if (from >= 0) { v.f1c = BP_F[from][0]; v.f2c = BP_F[from][1]; }
        if (vo > 0) { v.f1T = BP_F[vo - 1][0]; v.f2T = BP_F[vo - 1][1]; }
        v.pTr = (fl & 2) && v.reg < A.regs[1] ? v.reg + 1 : 0;   // a toot: one register up for the syllable
      }
      if (idx !== v.pI || cyc !== v.pCyc) { v.pI = idx; v.pCyc = cyc; }
      // a stroke lasts at least about the bore's own period (a low drone needs a longer stop to be heard): x1 above 125 Hz, up to x3
      const T0 = air ? v.per0 / sr : 2 * v.per0 / sr, kf = T0 / 0.008 < 1 ? 1 : T0 / 0.008 > 3 ? 3 : T0 / 0.008;
      const S = BP_ST[v.pK], t = v.pT, h1 = S[1] * kf, h2 = S[2] * kf, dep = S[0] * (v.pV < 0.5 ? 0.5 + v.pV : 1) * (air ? 1 : 0.75);   // ghosts cut lighter; lips are only nicked (a full stop would kill the buzz)
      let m = 1;
      if (S[0] > 0) m = t < h1 ? 1 - dep : 1 - dep * baExp(-(t - h1) / h2);
      if (S[3] > 0 && t >= h1) m += S[3] * v.pG * baExp(-(t - h1) / (S[4] * kf));
      if (v.pK === 9 && t < v.pDur) { v.fph += dt * 28; v.fph -= Math.floor(v.fph); m *= 1 - ((v.pFl & 64) ? 0.85 : 0.55) * (0.5 - 0.5 * baCos(BA_TAU * v.fph)); }
      let rise = 0;
      if (v.pFl & 4) { const s0 = 0.55 * v.pDur; if (t >= s0 && t < s0 + 0.045) m *= 0.45; else if (t >= s0 + 0.045) { const e = baExp(-(t - s0 - 0.045) / 0.1); m += 0.2 * e; rise = 0.4 * e; } }   // the sniff, then the cheeks (+40 cents)
      if ((v.pFl & 16) && t < v.pDur) m = 0.02;   // [Silence]
      m *= 1 + (v.pG - 1) * (t < v.pDur ? 1 : baExp(-(t - v.pDur) / 0.05));   // the syllable's own loudness (velocity, humanize)
      v.Bm += (m - v.Bm) * (1 - baExp(-dt / (m < v.Bm ? 0.0025 : 0.005)));
      v.pT = t + dt;
      if (v.pTr > 0 && t < v.pDur) { const th = A.up[v.pTr - 1 - A.regs[0]] * baExp2((P.overblow - 0.5) * 1.5) * 1.04; if (v.Bt > 0 && v.Bt < th) v.Bt = th; }
      // a bend (and the cheek push's small rise), into the pitch at the next control step
      v.pB += ((t < v.pDur ? v.pBT : 0) + rise - v.pB) * (1 - baExp(-dt / 0.12));
      // the voice: sung into the horn (the didgeridoo's and conch's growl, at its interval), hummed into a flute
      const vt = (v.pFl & 1) && t < v.pDur ? ((v.pFl & 32) ? 0.9 : 0.55) * v.pG : 0; v.vox += (vt - v.vox) * (1 - baExp(-dt / (vt > v.vox ? 0.015 : 0.04)));
      // the formants glide to the syllable's vowel
      const ga = 1 - baExp(-dt / v.pGl); v.f1c += (v.f1T - v.f1c) * ga; v.f2c += (v.f2T - v.f2c) * ga;
      const br = (v.f2c - 870) / 1420, col = br < 0 ? 0 : br > 1 ? 1 : br;   // how bright the mouth is (oo 0 .. ee 1)
      if (air) {
        v.hum = 0.35 * v.vox; let fh = (v.fs * 0.5 < 80 ? 80 : v.fs * 0.5 > 300 ? 300 : v.fs * 0.5) * (v.pVr > 0 ? v.pVr : 1); if (fh > 600) fh = 600; v.hw = BA_TAU * fh / sr;
        v.bias += (col - 0.45) * 0.25;   // the mouth's shape on the jet: brighter towards ee
      } else { if (v.vox > v.growl) v.growl = v.vox; if (v.pVr > 0) v.gw = v.gw / 1.5 * v.pVr; }   // the horn's voice: a fifth up, or the syllable's interval
      v.an = 1 - baExp(-BA_TAU * A.airLp * baExp2((col - 0.5) * 2) / sr);   // the breath's colour follows the vowel
      if (A.mouth) {   // the didgeridoo's mouth formants; hi-Q: a resonant F2 with a quick upward bloop
        const hq = (v.pFl & 8) && t < v.pDur, F1 = v.f1c, F2 = v.f2c + (hq ? 400 * (1 - baExp(-t / 0.04)) : 0);
        const g1 = baTan(BA_PI * F1 / sr), g2 = baTan(BA_PI * (F2 < 0.45 * sr ? F2 : 0.45 * sr) / sr), k1 = 1 / 5, k2 = hq ? 1 / 28 : 1 / 8;
        v.fA1 = 1 / (1 + g1 * (g1 + k1)); v.fA2 = g1 * v.fA1; v.fA3 = g1 * v.fA2; v.fB1 = 1 / (1 + g2 * (g2 + k2)); v.fB2 = g2 * v.fB1; v.fB3 = g2 * v.fB2;
      }
    };
  }

  /* DIDJ-SPEAK, the notation. Syllables are split by spaces, - or , and grouped by |.
     RHYTHM 'beats': each | group fills one beat (2 = 8ths, 3 = triplets, 4 = 16ths); 'steps': every syllable is one step of 1/div beat
     (| only groups them: 3 + 2 + 2 is a 7-step cycle, which turns against 4/4).
     A syllable: an optional stroke (t d k g p b w y; rr.. = r), then its vowel (ee, ih/i, ah/a, aw, oo/u, oh/o, eh/e, uh); unknown
     letters are skipped (Dith = D + ih, dhu = D + oo, BUK = B + oo). ALL CAPITALS = voice (Tuh is a word, TUH is sung); ! = toot;
     * or ^ = circular breath. Loudness: lower case 55 % (ghost), Title or CAPS 85 %, * or ! 95 %, or (NN%). Glide: 6 ms after T/D,
     8 ms K/G, 12 ms P/B, 45 ms otherwise (W, Y, a bare vowel, R); ~ or ~~~ holds the last syllable a slot and stretches the next
     glide x2.5; (long) doubles it. . or _ is a rest; [Silence] stops the sound. Annotations in ( ): (root) (+m3) (+3) (+4th) (+5th)
     (+m7) (+8ve) (+N) the voice's interval; (bend up) +3, (bend down) -5, (bend +N); (hold) keeps the last bend; (hi-Q); (FM);
     (vocal) = voiced; (max) a deeper flutter; (NN%) loudness. Returns the syllables (positions and lengths in beats) and the cycle. */
  const BP_STK = { t: 1, d: 2, k: 3, g: 4, p: 5, b: 6, w: 7, y: 8, r: 9 };
  const BP_IV = { root: 0, '+m3': 3, '+3': 4, '+m3rd': 3, '+3rd': 4, '+4th': 5, '+4': 5, '+5th': 7, '+5': 7, '+m7': 10, '+7': 11, '+8ve': 12, '+oct': 12 };
  function bpVowel(w) {
    if (w.indexOf('ee') >= 0) return 8;
    if (w.indexOf('ih') >= 0 || w[0] === 'i') return 7;
    if (w.indexOf('ah') >= 0 || w[0] === 'a' && w[1] !== 'w') return 5;
    if (w.indexOf('aw') >= 0) return 3;
    if (w.indexOf('oo') >= 0) return 1;
    if (w.indexOf('oh') >= 0 || w[0] === 'o') return 2;
    if (w.indexOf('eh') >= 0 || w[0] === 'e') return 6;
    if (w.indexOf('uh') >= 0) return 4;
    if (w.indexOf('u') >= 0) return 1;
    if (w.indexOf('o') >= 0) return 2;
    if (w.indexOf('a') >= 0) return 5;
    if (w.indexOf('e') >= 0) return 6;
    if (w.indexOf('i') >= 0) return 7;
    return 0;
  }
  function parsePhrase(text, mode, div) {
    const out = { pos: [], dur: [], code: [], vel: [], gl: [], vox: [], bend: [], syl: [], cycle: 1, steps: 0 };
    const steps = mode === 'steps', dv = div === 2 || div === 3 || div === 4 || div === 6 || div === 8 || div === 1 ? div : 2;
    let s = String(text == null ? '' : text).replace(/\(([^)]*)\)/g, (m, a) => '(' + a.trim().replace(/\s+/g, '_').replace(/[-,|]/g, (c) => ({ '-': '\u0001', ',': '\u0002', '|': '\u0003' })[c]) + ')').replace(/\[([^\]]*)\]/g, (m, a) => '[' + a.trim().replace(/\s+/g, '_') + ']');
    s = s.replace(/\s+\(/g, '(');
    const beats = s.split('|');
    let nextGl = 1, lastBend = 0, k0 = 0;
    beats.forEach((b, bi) => {
      const toks = b.replace(/[-,]/g, ' ').trim().split(/\s+/).filter(Boolean), n = toks.length || 1;
      toks.forEach((tk, k) => {
        const slot = steps ? 1 / dv : 1 / n, pos = steps ? (k0 + k) / dv : bi + k / n;
        if (/^~+$/.test(tk)) { if (out.dur.length) { out.dur[out.dur.length - 1] += slot; out.syl[out.syl.length - 1].dur += slot; } nextGl = 2.5; return; }
        if (tk === '.' || tk === '_' || out.pos.length >= BP_MAX) return;
        const anns = []; let base = tk.replace(/\(([^)]*)\)/g, (m, a) => { anns.push(a.toLowerCase().replace(/\u0001/g, '-').replace(/\u0002/g, ',').replace(/\u0003/g, '|')); return ''; });
        const silence = /^\[silence\]$/i.test(base);
        const letters = base.replace(/[^A-Za-z]/g, ''), low = letters.toLowerCase();
        const caps = letters.length > 0 && letters === letters.toUpperCase() && (letters.length > 1 || /[AEIOU]/.test(letters));
        const voice = !silence && (caps || anns.indexOf('vocal') >= 0), toot = base.indexOf('!') >= 0, breath = /[*^]/.test(base);
        let st = 0, w = low;
        if (silence) w = '';
        else if (/^rr/.test(w) || /^r+$/.test(w)) { st = 9; w = w.replace(/^r+/, ''); }
        else { while (w && !BP_STK[w[0]] && !/[aeiou]/.test(w[0])) w = w.slice(1); if (w && BP_STK[w[0]] && !/[aeiou]/.test(w[0])) { st = BP_STK[w[0]]; w = w.slice(1); } }
        const vo = silence ? 0 : bpVowel(w.replace(/^[^aeiou]+/, '') || w);
        let vel = breath || toot ? 0.95 : caps ? 0.85 : letters && letters === low ? 0.55 : 0.85, vox = -99, bend = 0, hiq = false, fm = false, max = false, gl = st === 1 || st === 2 ? 0.006 : st === 3 || st === 4 ? 0.008 : st === 5 || st === 6 ? 0.012 : 0.045;
        anns.forEach((a) => {
          let m;
          if ((m = /^(\d+)%$/.exec(a))) vel = Math.min(1.5, +m[1] / 100);
          else if (BP_IV[a] !== undefined) vox = BP_IV[a];
          else if ((m = /^([+-]\d+)$/.exec(a))) vox = +m[1];
          else if (a === 'bend_up') bend = 3; else if (a === 'bend_down') bend = -5; else if ((m = /^bend_?([+-]?\d+)$/.exec(a))) bend = +m[1];
          else if (a === 'hold') bend = lastBend; else if (a === 'hi-q' || a === 'hiq') hiq = true; else if (a === 'fm') fm = true; else if (a === 'max') max = true; else if (a === 'long') gl *= 2;
        });
        if (silence) vel = 0;
        gl *= nextGl; nextGl = 1; lastBend = bend;
        const fl = (voice ? 1 : 0) | (toot ? 2 : 0) | (breath ? 4 : 0) | (hiq ? 8 : 0) | (silence ? 16 : 0) | (fm ? 32 : 0) | (max ? 64 : 0);
        out.pos.push(pos); out.dur.push(slot); out.code.push(st + 10 * vo + 90 * fl); out.vel.push(vel); out.gl.push(+gl.toFixed(4)); out.vox.push(vox); out.bend.push(bend);
        out.syl.push({ text: tk.replace(/\u0001/g, '-').replace(/\u0002/g, ',').replace(/\u0003/g, '|'), pos, dur: slot, st, vo, voice, toot, breath, hiq, silence, fm, max, vel, vox, bend, ann: anns });
      });
      k0 += toks.length;
    });
    out.steps = k0; out.cycle = steps ? Math.max(1, k0) / dv : Math.max(1, beats.length);
    return out;
  }
  RECore.parsePhrase = parsePhrase; RECore.BP = { STROKES: ['', 'T', 'D', 'K', 'G', 'P', 'B', 'W', 'Y', 'R'], VOWELS: ['', 'OO', 'OH', 'AW', 'UH', 'AH', 'EH', 'IH', 'EE'] };

/*}F*//*F{*//*DV*/
  /* DRUMS & VOICING (trial 61). BRIGHT: the voicing as it was (trial 60) bit for bit; off (the default), the re-voiced instruments. */
  {
    DEFAULT_PARAMS.bright = 0;
    const R0 = RECore.prototype, sp = R0.setParams;
    R0.setParams = function (p) { sp.call(this, p); p = p || {}; if (p.bright !== undefined) this.p.bright = p.bright ? 1 : 0; };
  }
  /* CONDITIONS (trial 61): the weather on a rawhide head, and the hide itself. A membrane's modes go as sqrt(tension / mass per area)
     (f1 ~ 0.766 sqrt(T / sigma) / D). HEAT dries and tightens the skin: sharper, a firmer attack, a longer ring, and past warm it turns
     taut and tinny (the low body thins, the upper ring rises). DAMP slackens it and adds water weight: flatter, the highs soaked up,
     a short dead thud ('a wet paper bag'), a bigger pitch sag on hard hits; heat dries it out again. HIDE: deer (thin, quick, airy)
     .. goat (bright) .. calf (the reference; the most weather-sensitive) .. elk .. horse .. buffalo (thick: lower, slower, a long round
     ring, steadier in the weather). Every dial at its default multiplies by exactly 1: the drum as voiced. */
  {
    DEFAULT_PARAMS.heat = 0.5; DEFAULT_PARAMS.wet = 0.5; DEFAULT_PARAMS.hide = 0.4;
    //            deer  goat  calf  elk   horse buffalo
    const HIDES = { mass: [0.72, 0.85, 1, 1.3, 1.6, 1.9], ring: [0.72, 0.9, 1, 1.25, 1.45, 1.6], slope: [0.12, -0.05, 0, 0.05, 0.1, 0.14],
      hi: [-0.1, 0.3, 0, -0.18, -0.3, -0.38], un: [0.003, 0.0035, 0.004, 0.0055, 0.0065, 0.0075], sens: [1.15, 0.85, 1.35, 0.75, 0.6, 0.5], atk: [0.7, 0.82, 1, 1.35, 1.7, 2] };
    const NAMES = ['DEER', 'GOAT', 'CALF', 'ELK', 'HORSE', 'BUFFALO'];
    // between two hides: a blend; on one (to 1e-9: 0.4 * 5 is not exactly 2 in floats), that hide exactly
    const at = (t, h) => { const x0 = h * 5, xr = Math.round(x0), x = Math.abs(x0 - xr) < 1e-9 ? xr : x0, i = x >= 5 ? 4 : Math.floor(x), fr = x - i;
      return fr === 0 ? t[i] : t[i] + (t[i + 1] - t[i]) * fr; };
    let ck = '', cv = null;
    RECore.cond = function (P) {
      const heat = P.heat == null ? 0.5 : P.heat, wet = P.wet == null ? 0.5 : P.wet, h = P.hide == null ? 0.4 : P.hide;
      const fur = P.fur ? 1 : 0, rv = P.bright ? 0 : 1, key = heat + ',' + wet + ',' + h + ',' + fur + ',' + rv; if (key === ck) return cv;
      const x = heat - 0.5, s = at(HIDES.sens, h);
      // heat drives the water out: a damp skin warmed by the fire comes back
      const we = wet > 0.5 ? (wet - 0.5) * Math.max(0, 1 - 1.2 * Math.max(0, x)) : wet - 0.5;
      const soak = we > 0 ? we * 2 : 0, dry = we < 0 ? -we * 2 : 0;
      const over = heat > 0.75 ? (heat - 0.75) * 4 : 0;               // past warm: too taut
      const lt = s * (1.2 * x - 0.8 * soak + 0.35 * dry);             // tension, in octaves
      const sig = at(HIDES.mass, h) * (1 + 0.2 * soak);              // mass per area (water weight)
      const hi = at(HIDES.hi, h) + 0.9 * over - 0.6 * soak + 0.15 * dry - 0.3 * fur;
      cv = { pit: Math.pow(2, lt / 2) / Math.sqrt(sig),
        ring: at(HIDES.ring, h) * Math.pow(2, 0.8 * lt) * Math.pow(2, -1.6 * soak) * (fur ? 0.65 : 1),
        slope: at(HIDES.slope, h) + 0.5 * soak - 0.15 * dry - 0.15 * over + 0.3 * fur,
        un: rv ? at(HIDES.un, h) * (1 + 0.8 * soak) : 0,   // a natural hide is never even: its paired modes part (BEAT scales it), more so thick or wet
        low: 1 - 0.45 * over, hi: hi < -0.9 ? -0.9 : hi,
        atk: at(HIDES.atk, h) * (1 + 0.5 * soak) * Math.pow(2, -0.4 * lt),
        glide: Math.pow(2, -0.7 * lt) * (1 + 0.5 * soak) };
      ck = key; return cv;
    };
    RECore.HIDE_NAMES = NAMES;
    DEFAULT_PARAMS.fur = 0; DEFAULT_PARAMS.back = 'none';
    const BACKS = ['none', 'brace', 'lacing', 'rattle']; RECore.BACKS = BACKS;
    /* THE SKIN DRUM, RE-VOICED (BRIGHT off). The whole head moving as a piston, (0,1), radiates best of all its modes: it gives its energy
       to the air at once and dies first, and (0,2) with it; the split modes (1,1), (2,1) .. radiate poorly and hum on. Struck at the centre
       the drum is short and deep, at the rim longer and ringing. */
    const REV = [0.5, 1.7, 1.5, 0.6, 1.25, 1.2, 1.2, 1.1];
    /* where the head is struck: each mode is excited by its own shape there, J_m(alpha_mn r) (a mallet is not a point: the shape is averaged,
       rms, over +-0.08 of the radius), relative to the drum as voiced (POSITION at the middle). Centre: the round modes (0,1), (0,2) alone;
       towards the rim the fundamental fades and (2,1), (3,1), (4,1) come in. J_m by its series (x <= 9: 40 terms are exact to double precision). */
    const ORD = [0, 1, 2, 0, 3, 1, 4, 2], ALPHA = [2.404825557695773, 3.831705970207512, 5.135622301840683, 5.520078110286311, 6.380161895923984, 7.015586669815619, 7.588342434503805, 8.417244140399865];
    const besJ = (m, x) => { let f = 1; for (let i = 2; i <= m; i++) f *= i; let term = 1 / f, h = x / 2, hm = 1; for (let i = 0; i < m; i++) hm *= h;
      let sum = 0; const q = -h * h; for (let k = 0; k < 40; k++) { sum += term; term *= q / ((k + 1) * (k + 1 + m)); } return sum * hm; };
    const shape = (k, r) => { let e = 0; for (let j = -4; j <= 4; j++) { let rr = r + j * 0.02; if (rr < 0) rr = -rr; if (rr > 0.98) rr = 0.98; const y = besJ(ORD[k], ALPHA[k] * rr); e += y * y; } return Math.sqrt(e / 9); };
    // each mode against its own peak over the head; the whole set scaled to the energy of the drum as voiced (so the place colours the hit, not its level)
    const AMP = [1.25, 0.45, 0.28, 0.36, 0.14, 0.1, 0.05, 0.04], PK = ORD.map((m, k) => { let mx = 0; for (let i = 0; i <= 98; i++) { const y = shape(k, i / 100); if (y > mx) mx = y; } return mx; });
    let EREF = 0; for (let k = 0; k < 8; k++) EREF += AMP[k] * AMP[k];
    let wKey = -1; const wTab = new Float64Array(8);
    RECore.memW = (k, pos) => {
      if (k >= 8) return 1;
      if (pos !== wKey) {
        wKey = pos; let e = 0; for (let j = 0; j < 8; j++) { wTab[j] = shape(j, 0.9 * pos) / PK[j]; e += AMP[j] * AMP[j] * wTab[j] * wTab[j]; }
        let g = Math.sqrt(EREF / (e > 1e-12 ? e : 1e-12)); if (g > 2.5) g = 2.5; for (let j = 0; j < 8; j++) wTab[j] *= g;
      }
      return wTab[k];
    };
    /* BODY (trial 61): the low end and the tone of what Elements plays. LOW under each note: 808 (a sine an octave under the fundamental,
       swept down from +12 st over ~50 ms, a long boom), KICK (+24 st over ~25 ms, short and punchy), SUB (the octave under, no sweep, a long
       round tail) or BASS (a low shelf, +12 dB at most, at 120 Hz); LOW sets how much. SKIN: the body of the skin, +-10 dB around 450 Hz.
       PRESENCE: +-10 dB above 3 kHz. WARMTH: a soft saturation with a little low-mid weight. TAIL: the lowest two modes ring x1/2.8 .. x2.8
       (the skin's low ring). All neutral by default: nothing is computed and the sound is as before. Own sine and exp: the plugin matches. */
    DEFAULT_PARAMS.low = 'off'; DEFAULT_PARAMS.lowAmt = 0.5; DEFAULT_PARAMS.skin = 0.5; DEFAULT_PARAMS.presence = 0.5; DEFAULT_PARAMS.warmth = 0; DEFAULT_PARAMS.tail = 0.5;
    const LOWS = ['off', '808', 'kick', 'sub', 'bass']; RECore.LOWS = LOWS;
    RECore.lowOn = function (core, v, P, I, note, v01, struck) {
      const m = P.low === '808' ? 1 : P.low === 'kick' ? 2 : P.low === 'sub' ? 3 : 0;
      if (!m || !struck || I.core === 'particles' || I.ba) { if (!m) v.lowA = 0; return; }
      const sr = core.sr, f1 = core.noteHz(I, note) * (I.core === 'membrane' ? RECore.cond(P).pit : 1), sweep = m === 1 ? 12 : m === 2 ? 24 : 0;
      const dec = (m === 1 ? 0.7 : m === 2 ? 0.28 : 0.9) * Math.pow(2, (P.tail - 0.5) * 1.5);
      v.lowF = 0.5 * f1 / sr; v.lowSw = sweep * 0.05776226504666211;   // semitones -> ln
      v.lowS = 1; v.lowSD = baExp(-1 / ((m === 1 ? 0.05 : 0.025) * sr)); v.lowD = baExp(-1 / (dec * sr));
      v.lowA = v.amp * P.lowAmt * (m === 2 ? 2.2 : 1.6) * (0.35 + 0.65 * v01); v.lowAt = 0; v.lowAtN = Math.max(1, Math.round(0.0015 * sr));
      if (!(v.lowPh >= 0)) v.lowPh = 0; v.lowC = 0; v.lowR = 1;
    };
    RECore.lowTick = function (v) {
      if ((v.lowC++ & 15) === 0) { v.lowR = v.lowSw > 0 ? baExp(v.lowSw * v.lowS) : 1; }   // the sweep, every 16 samples
      v.lowS *= v.lowSD; v.lowPh += v.lowF * v.lowR; if (v.lowPh >= 1) v.lowPh -= 1;
      const at = v.lowAt < v.lowAtN ? ++v.lowAt / v.lowAtN : 1;   // 1.5 ms in: no click
      const y = v.lowA * at * baSin(6.283185307179586 * v.lowPh); v.lowA *= v.lowD; return y;
    };
    RECore.bodyActive = (P) => (P.low === 'bass' && P.lowAmt > 0) || P.skin !== 0.5 || P.presence !== 0.5 || P.warmth > 0;
    // RBJ biquads (low shelf, peak, high shelf), made only when a control moves
    function bq(type, f, dB, q, sr) {
      const A = Math.pow(10, dB / 40), w = TAU * f / sr, cs = Math.cos(w), sn = Math.sin(w);
      let b0, b1, b2, a0, a1, a2;
      if (type === 'peak') { const al = sn / (2 * q); b0 = 1 + al * A; b1 = -2 * cs; b2 = 1 - al * A; a0 = 1 + al / A; a1 = -2 * cs; a2 = 1 - al / A; }
      else { const al = sn / 2 * Math.SQRT2, s = 2 * Math.sqrt(A) * al;
        if (type === 'low') { b0 = A * ((A + 1) - (A - 1) * cs + s); b1 = 2 * A * ((A - 1) - (A + 1) * cs); b2 = A * ((A + 1) - (A - 1) * cs - s); a0 = (A + 1) + (A - 1) * cs + s; a1 = -2 * ((A - 1) + (A + 1) * cs); a2 = (A + 1) + (A - 1) * cs - s; }
        else { b0 = A * ((A + 1) + (A - 1) * cs + s); b1 = -2 * A * ((A - 1) + (A + 1) * cs); b2 = A * ((A + 1) + (A - 1) * cs - s); a0 = (A + 1) - (A - 1) * cs + s; a1 = 2 * ((A - 1) - (A + 1) * cs); a2 = (A + 1) - (A - 1) * cs - s; } }
      return [b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0];
    }
    RECore.bodyFx = function (core, L, R, off, n) {
      const P = core.p, sr = core.sr, key = P.low + ',' + P.lowAmt + ',' + P.skin + ',' + P.presence + ',' + P.warmth;
      if (!core.bq) { core.bq = []; core.bqS = new Float64Array(32); core.bqKey = ''; }
      if (key !== core.bqKey) {
        core.bqKey = key; const list = [];
        if (P.low === 'bass' && P.lowAmt > 0) list.push(bq('low', 120, 12 * P.lowAmt, 0.7, sr));
        if (P.warmth > 0) list.push(bq('peak', 250, 2 * P.warmth, 0.8, sr));
        if (P.skin !== 0.5) list.push(bq('peak', 450, (P.skin - 0.5) * 20, 0.9, sr));
        if (P.presence !== 0.5) list.push(bq('high', 3000, (P.presence - 0.5) * 20, 0.7, sr));
        core.bq = list;
      }
      const on = RECore.bodyActive(P); core.bodyOn = on;
      if (!on) { core.bqS.fill(0); return; }
      const S = core.bqS, w = P.warmth, dr = 1 + 1.5 * w;
      for (let j = 0; j < core.bq.length; j++) {
        const c = core.bq[j], b0 = c[0], b1 = c[1], b2 = c[2], a1 = c[3], a2 = c[4], o = j * 4;
        let zl1 = S[o], zl2 = S[o + 1], zr1 = S[o + 2], zr2 = S[o + 3];
        for (let i = off; i < off + n; i++) {
          const x = L[i], y = b0 * x + zl1; zl1 = b1 * x - a1 * y + zl2; zl2 = b2 * x - a2 * y; L[i] = y;
          const xr = R[i], yr = b0 * xr + zr1; zr1 = b1 * xr - a1 * yr + zr2; zr2 = b2 * xr - a2 * yr; R[i] = yr;
        }
        S[o] = zl1; S[o + 1] = zl2; S[o + 2] = zr1; S[o + 3] = zr2;
      }
      if (w > 0) for (let i = off; i < off + n; i++) {   // soft saturation, x (27 + x^2) / (27 + 9 x^2), level-matched
        let x = L[i] * dr; if (x > 3) x = 3; else if (x < -3) x = -3; const yl = x * (27 + x * x) / (27 + 9 * x * x);
        let z = R[i] * dr; if (z > 3) z = 3; else if (z < -3) z = -3; const yr = z * (27 + z * z) / (27 + 9 * z * z);
        L[i] = L[i] + w * (yl / dr * (1 + 0.25 * w) - L[i]); R[i] = R[i] + w * (yr / dr * (1 + 0.25 * w) - R[i]);
      }
    };
    RECore.memT = (k, pos) => (k < REV.length ? REV[k] : 1) * Math.pow(2, (pos - 0.5) * 0.9);
    /* each hit: the open back (front and back of the head out of phase: below the fundamental they cancel round the shallow rim, a
       12 dB/oct roll-off an octave under it), the mallet resting on a skin still ringing from the last hit (the same key: 5 ms, to half),
       and the BACK: a wooden cross-brace humming along (a free bar's modes, 1 : 2.756), rawhide lacing buzzing against the frame when the
       skin swings out hard, or rattles (hoof / shell) on the back clattering after the hit. FUR: the fur left on absorbs the highs. */
    const RATTLE_F = [700, 1150, 1600];   // hoof / shell rattles: a hollow clatter, kept under the hi-hat range
    RECore.memOn = function (core, v, P, I, note, v01, fresh, struck) {
      const sr = core.sr, f1 = core.noteHz(I, note) * RECore.cond(P).pit, bk = BACKS.indexOf(P.back);
      if (fresh || !v.mb) { v.h1l = v.h2l = v.h1r = v.h2r = 0; v.cbA = v.cbB = v.cbC = v.cbD = 0; v.le = 0; v.ln1 = v.ln2 = v.ln3 = v.ln4 = v.ln5 = 0; if (v.rtX) v.rtX.fill(0); else { v.rtX = new Float64Array(6); v.rtc = new Float64Array(3); v.rts = new Float64Array(3); } v.rtE = 0; v.rtl1 = v.rtl2 = 0; v.chk = 0; }   // made once per voice: nothing allocated while playing
      v.mb = 1; v.hpA = 1 - Math.exp(-TAU * 0.5 * f1 / sr);
      if (!fresh && struck) { v.chk = Math.max(1, Math.round(0.005 * sr)); v.chkG = Math.exp(Math.log(0.5) / v.chk); }
      v.bk = bk < 0 ? 0 : bk; v.bAmpRef = v.amp;
      if (v.bk === 1) { const w1 = TAU * 185 / sr, w2 = TAU * 185 * 2.756 / sr, R1 = Math.exp(-6.907755 / (0.3 * sr)), R2 = Math.exp(-6.907755 / (0.18 * sr));
        v.bc1 = R1 * Math.cos(w1); v.bs1 = R1 * Math.sin(w1); v.bc2 = R2 * Math.cos(w2); v.bs2 = R2 * Math.sin(w2); }
      if (v.bk === 2) { v.lA = 1 - Math.exp(-1 / (0.001 * sr)); v.lR = 1 - Math.exp(-1 / (0.03 * sr)); v.lH = 1 - Math.exp(-TAU * 300 / sr); v.lL = 1 - Math.exp(-TAU * 650 / sr); }
      if (v.bk === 3) {
        if (struck) { v.rtE = 1; v.rtV = 0.35 + 0.65 * v01; }
        v.rtLA = 1 - Math.exp(-TAU * 1000 / sr); v.rtD = Math.exp(-1 / (0.12 * sr)); v.rtP = 250 / sr; const Rr = Math.exp(-6.907755 / (0.03 * sr));
        for (let j = 0; j < 3; j++) { const f = RATTLE_F[j]; v.rtc[j] = Rr * Math.cos(TAU * f / sr); v.rts[j] = Rr * Math.sin(TAU * f / sr); }
      }
    };
    RECore.memBack = function (v, l, r, nz) {
      // the open back: two one-pole high-passes an octave under the fundamental
      v.h1l += (l - v.h1l) * v.hpA; let xl = l - v.h1l; v.h2l += (xl - v.h2l) * v.hpA; xl -= v.h2l;
      v.h1r += (r - v.h1r) * v.hpA; let xr = r - v.h1r; v.h2r += (xr - v.h2r) * v.hpA; xr -= v.h2r;
      const m = 0.5 * (xl + xr); let add = 0;
      if (v.bk === 1) {   // cross-brace: driven by the head
        const a = v.cbA, b = v.cbB; v.cbA = v.bc1 * a - v.bs1 * b + 0.002 * m; v.cbB = v.bs1 * a + v.bc1 * b;
        const c = v.cbC, d = v.cbD; v.cbC = v.bc2 * c - v.bs2 * d + 0.0012 * m; v.cbD = v.bs2 * c + v.bc2 * d; add = v.cbB + v.cbD;
      } else if (v.bk === 2) {   // lacing: buzzes while the skin swings out past a third of the hit's size
        const e = m > 0 ? m : -m; v.le += (e - v.le) * (e > v.le ? v.lA : v.lR);
        const t = m - 0.6 * v.le; v.ln1 += (nz - v.ln1) * v.lH; const hp = nz - v.ln1; v.ln2 += (hp - v.ln2) * v.lL; v.ln3 += (v.ln2 - v.ln3) * v.lL; v.ln4 += (v.ln3 - v.ln4) * v.lL; v.ln5 += (v.ln4 - v.ln5) * v.lL;   // four poles: the buzz stays under the hi-hat range
        add = t > 0 ? v.ln5 * t * 5 : 0;
      } else if (v.bk === 3 && v.rtE > 1e-4) {   // rattles: a cloud of small clattering hits after each stroke
        v.rtE *= v.rtD; const x = v.rtX; let imp = 0;
        const u = (nz + 1) * 0.5; if (u < v.rtP * v.rtE) imp = v.bAmpRef * v.rtV * v.rtE * 0.2 * (u * 977 % 1 - 0.5);
        for (let j = 0; j < 3; j++) { const a = x[2 * j], b = x[2 * j + 1]; x[2 * j] = v.rtc[j] * a - v.rts[j] * b + imp; x[2 * j + 1] = v.rts[j] * a + v.rtc[j] * b; add += x[2 * j + 1] * (j === 0 ? 1 : j === 1 ? 0.7 : 0.45); }
        v.rtl1 += (add - v.rtl1) * v.rtLA; v.rtl2 += (v.rtl1 - v.rtl2) * v.rtLA; add = v.rtl2 * 2.2;   // a hollow clatter, not a hi-hat
      }
      v.ol = (xl + add) * 1.45; v.or = (xr + add) * 1.45;   // the level the shorter thump and the open back took away
    };
    const R0 = RECore.prototype, sp = R0.setParams;
    R0.setParams = function (p) {
      const q = this.p, b = q.heat + ',' + q.wet + ',' + q.hide + ',' + q.fur + ',' + q.tail; sp.call(this, p); p = p || {};
      const n = (k, def) => { if (p[k] !== undefined && !isNaN(+p[k])) q[k] = Math.min(1, Math.max(0, +p[k])); else if (q[k] == null) q[k] = def; };
      n('heat', 0.5); n('wet', 0.5); n('hide', 0.4);
      if (p.fur !== undefined) q.fur = p.fur ? 1 : 0; else if (q.fur == null) q.fur = 0;
      if (BACKS.indexOf(p.back) >= 0) q.back = p.back; else if (q.back == null) q.back = 'none';
      if (LOWS.indexOf(p.low) >= 0) q.low = p.low; else if (q.low == null) q.low = 'off';
      n('lowAmt', 0.5); n('skin', 0.5); n('presence', 0.5); n('warmth', 0); n('tail', 0.5);
      if (q.heat + ',' + q.wet + ',' + q.hide + ',' + q.fur + ',' + q.tail !== b) this.ver++;   // sounding notes re-tune: warming the drum while it plays
    };
  }
  /* DRONE FLUTES (trial 61): a Native flute whose keys play the melody pipe while one (DRONE FLUTE) or two (TRIPLE DRONE FLUTE) drone pipes
     sound beside it, on the same breath: they start with the first key, hold one fixed note through the whole phrase (it does not follow the
     melody) and stop when the last key is let go. Each drone is DRONE 1 / DRONE 2: TONIC (the flute's home note, under the first key),
     OCT (an octave under it), FIFTH (the fifth under the octave) or OFF; DRONE LVL their breath against the melody's. A drone pipe is its own
     (hidden) instrument, so the melody's mono key stack never takes it over; it is a little darker and less tongued than the melody pipe. */
  {
    const R0 = RECore.prototype, on = R0.noteOn, off = R0.noteOff, pan = R0.panic, sp = R0.setParams, BASE = INSTRUMENTS.naf;
    const DR = ['off', 'tonic', 'oct', 'fifth']; RECore.DRONES = DR;
    const make = (name, n) => Object.assign({}, BASE, { name, drones: n, defaults: Object.assign({}, BASE.defaults, { snap: 1 }) });
    INSTRUMENTS.droneflute = make('Drone Flute', 1); INSTRUMENTS.tripleflute = make('Triple Drone Flute', 2);
    for (const k of ['droneflute', 'tripleflute']) for (let d = 0; d < 2; d++)
      INSTRUMENTS[k + '~d' + d] = Object.assign({}, BASE, { name: 'drone pipe', hidden: true, ba: Object.assign({}, BASE.ba, { lp: 2600, chiff: 0.12, out: 0.5 }) });
    for (const k of ['droneflute', 'tripleflute', 'droneflute~d0', 'droneflute~d1', 'tripleflute~d0', 'tripleflute~d1']) HOLD_AUTO[k] = 'none';
    DEFAULT_PARAMS.drone1 = 'tonic'; DEFAULT_PARAMS.drone2 = 'fifth'; DEFAULT_PARAMS.droneLvl = 0.7;
    const asInst = (core, inst, fn) => { const p = core.p, keep = p.inst; p.inst = inst; try { return fn(); } finally { p.inst = keep; } };
    R0.noteOn = function (id, note, vel) {
      const I = INSTRUMENTS[this.p.inst];
      if (!I || !I.drones) return on.call(this, id, note, vel);
      if (!this.dHeld) this.dHeld = new Set();
      const first = this.dHeld.size === 0; this.dHeld.add(id);
      const r = on.call(this, id, note, vel);
      if (first) {
        const tpc = this.p.tonic >= 0 ? this.p.tonic : I.ba.tonic, root = note - ((((note - tpc) % 12) + 12) % 12), inst = this.p.inst;
        this.dInst = inst;
        for (let k = 0; k < I.drones; k++) {
          const m = this.p['drone' + (k + 1)]; if (!m || m === 'off') continue;
          const dn = m === 'oct' ? root - 12 : m === 'fifth' ? root - 5 : root;
          asInst(this, inst + '~d' + k, () => on.call(this, 'drone:' + k, dn, Math.max(1, Math.round(clamp(num(vel, 100), 1, 127) * this.p.droneLvl))));
        }
      }
      return r;
    };
    R0.noteOff = function (id) {
      const r = off.call(this, id);
      if (this.dHeld && this.dHeld.delete(id) && this.dHeld.size === 0 && this.dInst)
        for (let k = 0; k < 2; k++) { const inst = this.dInst + '~d' + k; asInst(this, inst, () => off.call(this, 'drone:' + k)); }
      return r;
    };
    if (pan) R0.panic = function () { if (this.dHeld) this.dHeld.clear(); return pan.apply(this, arguments); };
    R0.setParams = function (p) {
      sp.call(this, p); p = p || {}; const q = this.p;
      for (const k of ['drone1', 'drone2']) { if (DR.indexOf(p[k]) >= 0) q[k] = p[k]; else if (q[k] == null) q[k] = DEFAULT_PARAMS[k]; }
      if (p.droneLvl !== undefined && !isNaN(+p.droneLvl)) q.droneLvl = clamp(+p.droneLvl, 0, 1.5); else if (q.droneLvl == null) q.droneLvl = 0.7;
    };
  }
/*}F*//*F{*//*RY*/
  /* RHYTHMS (trial 63): the drum plays itself. Hold a key and a RHYTHM plays on that note, locked to the SEQ (its beat, through the same
     clock as the breath phrases) or, with no SEQ playing, from the key. Every stroke lands somewhere on the head (the CENTRE, the MID ring,
     the RIM) at its own loudness, and is placed to the millisecond: a stroke can sit a few ms late or early, a flam's grace note 25 ms
     ahead, a ruff's three strokes inside one step; HUMAN drifts each stroke by up to +-12 ms and +-10 % (never the same twice, the same in
     C++). ACCEL: the building wave (the tempo rises to x2 over 60 % of the time, holds, falls back to x0.67, and starts again). TIMER: after
     that many minutes the session ends with the CALLBACK. CALLBACK (a counter, so the plugin sees it too): 3.8 s of a rolling burst,
     faster and louder, alternating hands from the centre outwards; then the rhythm goes on (or, at the TIMER, stops).
     The page parses the text (RECore.parseRhythm); the engine plays the arrays rPos (beats), rMs, rVel, rZone (-1: the POSITION knob), rKind
     (0 open, 1 muted). The strike itself is the instrument's own (the same key re-strikes the skin that is still ringing). */
  {
    const RY_MAX = /*F{*//*GS*/160 || /*}F*/64, R0 = RECore.prototype, on = R0.noteOn, off = R0.noteOff, ren = R0.render, sp = R0.setParams, pan = R0.panic;
    // a rhythm running (or a CALLBACK) counts as sounding, so the worklet goes on rendering between its strokes
    { const av = R0.activeVoices; R0.activeVoices = function () { const n = av.call(this); return n > 0 ? n : this.ryRun || this.ryCall ? 1 : 0; }; }
    // strokes: [zone (0 centre .. 1 rim), kind]; DUM a deep open centre bass, DUB a little out, TA the warm mid ring, TI towards the rim,
    // KA and TEK the crisp rim, M a centre stroke muted by the other hand
    const STROKES = { DUM: [0.04, 0], DOUM: [0.04, 0], DUB: [0.35, 0], TA: [0.55, 0], TI: [0.75, 0], KA: [0.9, 0], TEK: [0.96, 0], M: [0.1, 1] };
    RECore.RY_STROKES = Object.keys(STROKES);
    function parseRhythm(text, mode, div) {
      const out = { pos: [], ms: [], vel: [], zone: [], kind: [], cycle: 1, bad: [] };
      const groups = String(text || '').split('|').map((g) => g.trim().split(/\s+/).filter(Boolean));
      const push = (b, ms, vel, z, k) => { if (out.pos.length < RY_MAX) { out.pos.push(b); out.ms.push(ms); out.vel.push(vel); out.zone.push(z); out.kind.push(k); } };
      const one = (tok, b, step) => {
        if (tok === '.' || tok === '-') return;
        const m = /^(\()?([A-Za-z]+)(\))?((?:[<>]\d+(?:\.\d+)?|[~*_!])*)$/.exec(tok); if (!m) { out.bad.push(tok); return; }
        const name = m[2], S = STROKES[name.toUpperCase()]; if (!S) { out.bad.push(tok); return; }
        let vel = m[1] ? 0.35 : name === name.toUpperCase() && name.length > 1 || name === 'M' ? 1 : 0.72, ms = 0, kind = S[1], flam = false, ruff = false;
        const mods = m[4] || ''; let r; const re = /([<>])(\d+(?:\.\d+)?)|([~*_!])/g;
        while ((r = re.exec(mods))) { if (r[1]) ms += (r[1] === '>' ? 1 : -1) * Math.min(80, +r[2]); else if (r[3] === '~') flam = true; else if (r[3] === '*') ruff = true; else if (r[3] === '_') kind = 1; else vel = Math.min(1.15, vel + 0.15); }
        if (flam) push(b, ms - 25, vel * 0.45, Math.min(1, S[0] + 0.1), 0);
        if (ruff) { push(b, ms, vel * 0.55, S[0], 0); push(b + step / 3, ms, vel * 0.7, S[0], 0); push(b + 2 * step / 3, ms, vel, S[0], kind); return; }
        push(b, ms, vel, S[0], kind);
      };
      if (mode === 'steps') { const d = [1, 2, 3, 4, 6, 8].indexOf(+div) >= 0 ? +div : 2; let i = 0; for (const g of groups) for (const t of g) { one(t, i / d, 1 / d); i++; } out.cycle = Math.max(1, i) / d; }
      else { groups.forEach((g, gi) => g.forEach((t, j) => one(t, gi + j / g.length, 1 / g.length))); out.cycle = Math.max(1, groups.length); }
      out.cycle = Math.min(64, out.cycle);
      return out;
    }
    RECore.parseRhythm = parseRhythm;
    Object.assign(DEFAULT_PARAMS, { rhythm: 0, rHuman: 0.3, rAccel: 0, rTimer: 0, rCall: 0 });
    // the RHYTHM library (text, BEATS or STEPS, steps per beat): what each is for is in the page's hover text
    RECore.RHYTHMS = [
      ['Journey Pulse', 'DUM DUM | DUM DUM', 'beats', 2],              // 8ths: 4 a second at 120 BPM, 4.5 at 135 (the journeying pulse)
      ['Heartbeat', 'DUM dub>20 . .', 'beats', 4],                      // lub-dub on every beat: set the SEQ to a resting pulse (60-75)
      ['Callback Ready Pulse', 'DUM dum dum dum', 'beats', 4],
      ['Spirit Gallop', 'DUM . ka | DUM . ka', 'beats', 3],             // DUM - rest - ka, the drum as the horse
      ['Gallop (long-short-short)', 'DUM ta ka | DUM ta ka', 'beats', 3],
      ['Water Flow 6/8', 'DUM ta tek | dum ta tek', 'beats', 3],
      ['Earth (centre & rim)', 'DUM ka | DUM ka', 'beats', 2],
      ['Fire (steady centre)', 'DUM DUM DUM DUM', 'beats', 4],
      ['Odd Meter 5/4', 'DUM | tek | tek | DUM | tek', 'beats', 1],
      ['Odd Meter 7/8 (2+2+3)', 'DUM tek DUM tek DUM tek tek', 'steps', 2],
      ['Syncopated Accents', 'dum dum | dum KA! | dum dum | KA! dum', 'beats', 2],
      ['Call & Response', 'DUM DUM | . DUM | . . | . . | ka ka | . ka | . . | . .', 'beats', 2],
      ['Ghosted Heartbeat', 'DUM~ (dub) dub>15 (ta)', 'beats', 4],
      ['Muted Pulse', 'DUM M_ DUM M_', 'beats', 4]
    ];
    function hash(i, c, salt) { let u = (Math.imul(i + 1, 0x9e3779b1) ^ Math.imul(c + 11, 0x85ebca6b) ^ salt) >>> 0; u = rngStep(rngStep(u)); return u / 4294967296; }
    R0.setParams = function (p) {
      const q = this.p, call0 = q.rCall; sp.call(this, p); p = p || {};
      if (p.rhythm !== undefined) q.rhythm = p.rhythm ? 1 : 0;
      q.rHuman = clamp(num(p.rHuman, q.rHuman), 0, 1); q.rAccel = clamp(num(p.rAccel, q.rAccel), 0, 60); q.rTimer = clamp(num(p.rTimer, q.rTimer), 0, 120);
      if (p.rCall !== undefined) { q.rCall = num(p.rCall, 0); if (call0 !== undefined && q.rCall !== call0) this.ryCallback(false); }
      if (p.rPos && p.rMs && p.rVel && p.rZone && p.rKind) {
        if (!this.rPos) { this.rPos = new Float64Array(RY_MAX); this.rMs = new Float64Array(RY_MAX); this.rVel = new Float64Array(RY_MAX); this.rZone = new Float64Array(RY_MAX); this.rKind = new Int32Array(RY_MAX); }
        let n = 0; for (let i = 0; i < RY_MAX && i < p.rPos.length; i++) {
          this.rPos[n] = clamp(num(p.rPos[i], 0), 0, 64); this.rMs[n] = clamp(num(p.rMs[i], 0), -120, 120); this.rVel[n] = clamp(num(p.rVel[i], 0.72), 0, 1.2);
          const z = num(p.rZone[i], -1); this.rZone[n] = z < 0 ? -1 : clamp(z, 0, 1); this.rKind[n] = Math.round(num(p.rKind[i], 0)) === 1 ? 1 : 0; n++;
        }
        this.rN = n; this.rCycle = clamp(num(p.rCycle, 1), 0.25, 64);
      }
    };
    const plays = (core) => { const I = INSTRUMENTS[core.p.inst]; return core.p.rhythm && core.rN > 0 && I && !I.ba && I.core !== 'particles'; };
    R0.noteOn = function (id, note, vel) {
      if (!plays(this)) return on.call(this, id, note, vel);
      if (!this.ryHeld) this.ryHeld = [];
      const first = this.ryHeld.length === 0; this.ryHeld = this.ryHeld.filter((h) => h[0] !== id); this.ryHeld.push([id, note, clamp(num(vel, 100), 1, 127)]);
      this.ryNote = note; this.ryKeyVel = clamp(num(vel, 100), 1, 127) / 127;
      if (first) {
        this.ryRun = true; this.ryT0 = this.t; this.ryQ = []; this.ryStopAfter = false;
        // locked to the SEQ while it plays; otherwise the rhythm starts on the key
        if (this.t - this.mSyncT > 2 * this.sr) { this.mBeat = 0; this.ryBeat = 0; } else this.ryBeat = this.mBeat;
        this.ryNextCyc = Math.floor(this.ryBeat / this.rCycle); if (this.ryBeat - this.ryNextCyc * this.rCycle > 1e-9) this.ryNextCyc++;
        this.ryDone = -1;
      }
    };
    R0.noteOff = function (id) {
      if (this.ryHeld && this.ryHeld.some((h) => h[0] === id)) {
        this.ryHeld = this.ryHeld.filter((h) => h[0] !== id);
        if (this.ryHeld.length) { const h = this.ryHeld[this.ryHeld.length - 1]; this.ryNote = h[1]; this.ryKeyVel = h[2] / 127; }
        else if (!this.ryCall) this.ryRun = false;
        return;
      }
      return off.call(this, id);
    };
    if (pan) R0.panic = function () { this.ryHeld = []; this.ryRun = false; this.ryCall = 0; return pan.apply(this, arguments); };
    // the CALLBACK: a rolling burst for 3.8 s, 9 -> 18 strokes a second, softer to full, the hands alternating centre and mid ring
    R0.ryCallback = function (stopAfter) {
      if (this.ryNote === undefined) return;
      this.ryCall = 1; this.ryCallT0 = this.t; this.ryCallNext = this.t; this.ryCallK = 0; this.ryStopAfter = !!stopAfter; this.ryRun = true;
    };
    // the tempo of the ACCEL wave at time u (0..1 of the wave): up to x2 over 60 %, held to 80 %, back down to x0.67
    const accel = (u) => (u < 0.6 ? 0.67 * Math.pow(2 / 0.67, u / 0.6) : u < 0.8 ? 2 : 2 * Math.pow(0.67 / 2, (u - 0.8) / 0.2));
    R0.ryRate = function () { const A = this.p.rAccel; if (!(A > 0)) return 1; const u = ((this.t - this.ryT0) / (A * 60 * this.sr)) % 1; return accel(u); };
    // the strokes of the next cycle, as sample times (ms offsets and HUMAN included), in order
    R0.ryFill = function () {
      const P = this.p, inc = this.mInc * this.ryRate(), c = this.ryNextCyc++, hu = P.rHuman, base = c * this.rCycle;
      for (let i = 0; i < this.rN; i++) {
        const hm = hu * 12 * (hash(i, c, 0x51) * 2 - 1), hv = 1 + hu * 0.1 * (hash(i, c, 0x52) * 2 - 1), hz = hu * 0.05 * (hash(i, c, 0x53) * 2 - 1);
        const s = this.t + (base + this.rPos[i] - this.ryBeat) / inc + (this.rMs[i] + hm) * this.sr / 1000;
        this.ryQ.push([Math.round(s), this.rVel[i] * hv, this.rZone[i] < 0 ? -1 : clamp(this.rZone[i] + hz, 0, 1), this.rKind[i]]);
      }
      this.ryQ.sort((a, b) => a[0] - b[0]);
    };
    // one stroke: the instrument's own strike of the held note, at that place and loudness; a muted one is damped by the hand at once
    R0.ryStrike = function (vel, zone, kind) {
      const P = this.p, kp = P.position, ke = P.excite, kh = P.hold, kr = P.repeat;
      if (zone >= 0) P.position = zone; P.excite = 'strike'; P.hold = 'none'; P.repeat = 0;   // the rhythm's own strokes: never a HOLD gesture or a repeat roll
      on.call(this, 'ry', this.ryNote, clamp(Math.round(127 * clamp(vel * (0.35 + 0.65 * this.ryKeyVel), 0, 1)), 1, 127));
      off.call(this, 'ry');
      P.position = kp; P.excite = ke; P.hold = kh; P.repeat = kr;
      if (kind === 1) for (const v of this.voices) if (v.active && v.id === 'ry') { v.chk = Math.round(0.04 * this.sr); v.chkG = Math.exp(Math.log(0.08) / v.chk); }
    };
    // render, cut at each stroke (to the sample)
    R0.render = function (L, R, off2, n) {
      if (!this.ryRun || !(this.rN > 0 || this.ryCall)) return ren.call(this, L, R, off2, n);
      if (!this.ryCall && this.p.rTimer > 0 && this.t - this.ryT0 >= this.p.rTimer * 60 * this.sr) this.ryCallback(true);
      let pos = 0;
      while (pos < n) {
        if (this.ryCall) {   // the CALLBACK's own strokes
          const el = (this.t - this.ryCallT0) / this.sr;
          if (el >= 3.8) { this.ryCall = 0; if (this.ryStopAfter || !this.ryHeld || !this.ryHeld.length) { this.ryRun = false; ren.call(this, L, R, off2 + pos, n - pos); return; }
            this.ryQ = []; this.ryBeat = this.mBeat; this.ryNextCyc = Math.ceil(this.ryBeat / this.rCycle - 1e-9); continue; }
          const k = this.ryCallNext - this.t;
          if (k >= n - pos) { ren.call(this, L, R, off2 + pos, n - pos); return; }
          if (k > 0) { ren.call(this, L, R, off2 + pos, k); pos += k; }
          const u = el / 3.8, j = this.ryCallK++;
          this.ryStrike(0.45 + 0.55 * u, j & 1 ? 0.5 : 0.12, 0);
          this.ryCallNext = this.t + Math.max(16, Math.round(this.sr / (9 + 9 * u)));
          continue;
        }
        if (this.rN > 0 && (!this.ryQ.length || this.ryQ[this.ryQ.length - 1][0] < this.t + (n - pos))) this.ryFill();
        // follow the SEQ's beat while it plays (no ACCEL): the next cycles start where its beat says
        const nx = this.ryQ.length ? this.ryQ[0][0] - this.t : n;
        if (nx > 0) { const k = Math.min(nx, n - pos); ren.call(this, L, R, off2 + pos, k); pos += k; this.ryBeat += k * this.mInc * this.ryRate(); if (pos >= n) break; continue; }
        const e = this.ryQ.shift(); this.ryStrike(e[1], e[2], e[3]);
      }
      if (!(this.p.rAccel > 0) && this.t - this.mSyncT < 2 * this.sr) this.ryBeat = this.mBeat;
    };
  }
/*}F*//*F{*//*GS*/
  /* MICRO GHOSTS (trial 64): what makes the frame drum sing. A step can carry soft strokes after its main one, each to the ms:
     DUM+(ta)>40+(ti)@15>90 = DUM, a ghost TA 40 ms later, a TI at 15 % 90 ms later. @N = loudness in %. A (ghost) is a fingertip: it
     touches the skin that is still ringing and adds to it (the beater's re-hit halves the ring; a finger hardly damps it), near the edge.
     GHOST fills the empty slots of the grid with fingertip ghosts, different every bar, at G-LVL, leaning FEEL ms late (or early). */
  {
    const R0 = RECore.prototype, sp = R0.setParams, fill = R0.ryFill, strike = R0.ryStrike, GS_MAX = 160;
    const STROKES = { DUM: [0.04, 0], DOUM: [0.04, 0], DUB: [0.35, 0], TA: [0.55, 0], TI: [0.75, 0], KA: [0.9, 0], TEK: [0.96, 0], M: [0.1, 1] };
    const PART = /^(\()?([A-Za-z]+)(\))?((?:[<>]\d+(?:\.\d+)?|@\d+(?:\.\d+)?|[~*_!])*)$/;
    function parse(text, mode, div) {
      const out = { pos: [], ms: [], vel: [], zone: [], kind: [], cycle: 1, bad: [] };
      const groups = String(text || '').split('|').map((g) => g.trim().split(/\s+/).filter(Boolean));
      const push = (b, ms, vel, z, k) => { if (out.pos.length < GS_MAX) { out.pos.push(b); out.ms.push(ms); out.vel.push(vel); out.zone.push(z); out.kind.push(k); } };
      const part = (tok, b, step) => {
        const m = PART.exec(tok); if (!m) { out.bad.push(tok); return; }
        const name = m[2], S = STROKES[name.toUpperCase()]; if (!S) { out.bad.push(tok); return; }
        const ghost = !!m[1];
        let vel = ghost ? 0.35 : name === name.toUpperCase() && name.length > 1 || name === 'M' ? 1 : 0.72, ms = 0, kind = ghost ? 2 : S[1], flam = false, ruff = false, acc = 0;
        const re = /([<>])(\d+(?:\.\d+)?)|@(\d+(?:\.\d+)?)|([~*_!])/g; let r;
        while ((r = re.exec(m[4] || ''))) {
          if (r[1]) ms += (r[1] === '>' ? 1 : -1) * Math.min(1000, +r[2]); else if (r[3]) vel = Math.min(1.2, +r[3] / 100);
          else if (r[4] === '~') flam = true; else if (r[4] === '*') ruff = true; else if (r[4] === '_') kind = 1; else acc += 0.15;
        }
        vel = Math.min(1.2, vel + acc);
        if (flam) push(b, ms - 25, vel * 0.45, Math.min(1, S[0] + 0.1), ghost ? 2 : 0);
        if (ruff) { push(b, ms, vel * 0.55, S[0], 0); push(b + step / 3, ms, vel * 0.7, S[0], 0); push(b + 2 * step / 3, ms, vel, S[0], kind); return; }
        push(b, ms, vel, S[0], kind);
      };
      const one = (tok, b, step) => tok.split('+').forEach((pt, i) => { if (i === 0 && (pt === '.' || pt === '-' || pt === '')) return; part(pt, b, step); });
      if (mode === 'steps') { const d = [1, 2, 3, 4, 6, 8].indexOf(+div) >= 0 ? +div : 2; let i = 0; for (const g of groups) for (const t of g) { one(t, i / d, 1 / d); i++; } out.cycle = Math.max(1, i) / d; }
      else { groups.forEach((g, gi) => g.forEach((t, j) => one(t, gi + j / g.length, 1 / g.length))); out.cycle = Math.max(1, groups.length); }
      out.cycle = Math.min(64, out.cycle);
      return out;
    }
    RECore.parseRhythm = parse; RECore.RY_PART = PART;
    Object.assign(DEFAULT_PARAMS, { rGhost: 0, rGhLvl: 0.25, rGhFeel: 0, rGhDiv: 4 });
    R0.setParams = function (p) {
      sp.call(this, p); const q = this.p; p = p || {};
      q.rGhost = clamp(num(p.rGhost, q.rGhost), 0, 1); q.rGhLvl = clamp(num(p.rGhLvl, q.rGhLvl), 0, 1); q.rGhFeel = clamp(num(p.rGhFeel, q.rGhFeel), -40, 40);
      q.rGhDiv = [2, 3, 4, 6, 8].indexOf(+p.rGhDiv) >= 0 ? +p.rGhDiv : q.rGhDiv;
      if (p.rPos && p.rMs && p.rKind && this.rPos) for (let i = 0; i < this.rN; i++) { this.rMs[i] = clamp(num(p.rMs[i], 0), -1000, 1000); const k = Math.round(num(p.rKind[i], 0)); this.rKind[i] = k === 1 || k === 2 ? k : 0; }
    };
    function hash(i, c, salt) { let u = (Math.imul(i + 1, 0x9e3779b1) ^ Math.imul(c + 11, 0x85ebca6b) ^ salt) >>> 0; u = rngStep(rngStep(u)); return u / 4294967296; }
    R0.ryFill = function () {
      const c = this.ryNextCyc; fill.call(this);
      const P = this.p; if (!(P.rGhost > 0)) return;
      const inc = this.mInc * this.ryRate(), base = c * this.rCycle, d = P.rGhDiv, n = Math.round(this.rCycle * d), hu = P.rHuman;
      for (let k = 0; k < n; k++) {
        const pos = k / d; let busy = false;
        for (let i = 0; i < this.rN; i++) if (Math.abs(this.rPos[i] - pos) < 0.5 / d && this.rKind[i] !== 2) { busy = true; break; }
        if (busy || hash(k, c, 0x61) >= P.rGhost) continue;
        const lv = P.rGhLvl * (0.55 + 0.45 * hash(k, c, 0x62)), ms = P.rGhFeel + hu * 8 * (hash(k, c, 0x63) * 2 - 1), z = 0.78 + 0.18 * hash(k, c, 0x64);
        this.ryQ.push([Math.round(this.t + (base + pos - this.ryBeat) / inc + ms * this.sr / 1000), lv, z, 2]);
      }
      this.ryQ.sort((a, b) => a[0] - b[0]);
    };
    R0.ryStrike = function (vel, zone, kind) {
      if (kind !== 2) return strike.call(this, vel, zone, kind);
      // a fingertip: the finger, near the edge (soft strokes otherwise land nearer the centre: undone here), and the ring hardly damped
      const P = this.p, km = P.mallet, v01 = clamp(vel * (0.35 + 0.65 * this.ryKeyVel), 0, 1);
      P.mallet = 'finger'; strike.call(this, vel, zone < 0 ? -1 : clamp(zone + (0.65 - v01) * 0.6, 0, 1), 0); P.mallet = km;
      for (const v of this.voices) if (v.active && v.id === 'ry') { v.chk = Math.max(1, Math.round(0.002 * this.sr)); v.chkG = Math.exp(Math.log(0.93) / v.chk); }
    };
  }
/*}F*//*F{*//*EQ*/
  /* ENHANCE as an EQ bus (trial 64): every dial on every instrument. SKIN, PRESENCE, WARMTH and BASS already run on the whole output;
     here LOW's 808 / KICK / SUB for the instruments whose voices have no per-voice LOW (the breath ones and the particle ones), and TAIL
     for the breath ones (the struck ones stretch their own modes). 808 / KICK: the swept sine under each new note. SUB: the octave
     under the note sounding, following the instrument's own loudness. TAIL up: a dark bloom after the breath; down: the breath tightened. */
  {
    const R0 = RECore.prototype, ren = R0.render, on = R0.noteOn, av = R0.activeVoices;
    const EQ_PK = { oceandrum: 0.33, rainstick: 0.92, chimes: 0.17, naf: 0.39, fujara: 0.75, shakuhachi: 0.48, didgeridoo: 0.93, conch: 0.37, droneflute: 0.66, tripleflute: 0.83 };   // each one's peak at its defaults
    const isBus = (I) => !!I && (!!I.ba || I.core === 'particles');
    const lowMode = (P) => (P.lowAmt > 0 ? (P.low === '808' ? 1 : P.low === 'kick' ? 2 : P.low === 'sub' ? 3 : 0) : 0);
    const keyHz = (core, I) => { for (const v of core.voices) if (v.active && v.ba && !(v.fade > 0)) return 440 * baExp2((v.semi - 69) / 12); return core.eqF || 0; };
    R0.noteOn = function (id, note, vel) {
      const r = on.call(this, id, note, vel), P = this.p, I = INSTRUMENTS[P.inst], m = lowMode(P);
      if (!isBus(I)) return r;
      const v01 = clamp(num(vel, 100) / 127, 0, 1);
      if (I.ba) { for (const v of this.voices) if (v.active && v.ba && !(v.fade > 0)) { this.eqF = 440 * baExp2((v.semiT - 69) / 12); break; } }
      else this.eqF = this.noteHz(I, note);
      if (m === 1 || m === 2) {   // the thump: the same swept sine the struck voices have (RECore.lowTick), on the bus
        const T = this.eqT || (this.eqT = {}), sr = this.sr, sweep = m === 1 ? 12 : 24, dec = (m === 1 ? 0.7 : 0.28) * Math.pow(2, (P.tail - 0.5) * 1.5);
        T.lowF = 0.5 * this.eqF / sr; T.lowSw = sweep * 0.05776226504666211; T.lowS = 1; T.lowSD = baExp(-1 / ((m === 1 ? 0.05 : 0.025) * sr)); T.lowD = baExp(-1 / (dec * sr));
        T.lowA = (EQ_PK[P.inst] || 0.5) * (0.3 + 0.7 * P.force / 0.45 > 1.6 ? 1.6 : 0.3 + 0.7 * P.force / 0.45) * P.lowAmt * (m === 2 ? 0.75 : 0.55) * (0.35 + 0.65 * v01);   // as loud as this instrument plays (its peak at the default force) T.lowAt = 0; T.lowAtN = Math.max(1, Math.round(0.0015 * sr));
        if (!(T.lowPh >= 0)) T.lowPh = 0; T.lowC = 0; T.lowR = 1;
      }
      return r;
    };
    R0.activeVoices = function () { const n = av.call(this); return n > 0 ? n : this.eqBusy ? 1 : 0; };
    const TD = [1433, 1601, 1867, 2053];
    R0.render = function (L, R, off, n) {
      ren.call(this, L, R, off, n);
      const P = this.p, I = INSTRUMENTS[P.inst], sr = this.sr; if (!isBus(I)) { this.eqBusy = 0; return; }
      const m = lowMode(P), T = this.eqT, thump = !!T && T.lowA > 1e-6 && (m === 1 || m === 2), sub = m === 3, tail = !!I.ba && P.tail !== 0.5;
      if (!thump && !sub && !tail && !this.eqRing) { this.eqBusy = 0; return; }
      let busy = 0;
      if (thump) { for (let i = off; i < off + n; i++) { const y = RECore.lowTick(T); L[i] += y; R[i] += y; } if (T.lowA > 1e-6) busy = 1; }
      if (sub) {   // the octave under, as loud as the instrument is now (5 ms up, 120 ms down), gliding with the breath's slurs
        const f = keyHz(this, I) * 0.5, aA = 1 - baExp(-1 / (0.005 * sr)), aR = 1 - baExp(-1 / (0.12 * sr)), g = P.lowAmt * (I.ba ? 0.8 : 1.2);
        if (!(this.eqPh >= 0)) { this.eqPh = 0; this.eqE = 0; this.eqFs = f; }
        let e = this.eqE, ph = this.eqPh, fs = this.eqFs || f; const fg = 1 - baExp(-1 / (0.02 * sr));
        for (let i = off; i < off + n; i++) {
          const x = 0.5 * ((L[i] < 0 ? -L[i] : L[i]) + (R[i] < 0 ? -R[i] : R[i])); e += (x > e ? aA : aR) * (x - e);
          fs += fg * (f - fs); ph += fs / sr; if (ph >= 1) ph -= 1; const y = g * e * baSin(6.283185307179586 * ph); L[i] += y; R[i] += y;
        }
        this.eqE = e; this.eqPh = ph; this.eqFs = fs; if (e > 1e-5) busy = 1;
      }
      if (tail || this.eqRing) {
        if (!this.eqD) { this.eqD = TD.map((d) => new Float64Array(Math.ceil(d * sr / 48000) + 2)); this.eqW = [0, 0, 0, 0]; this.eqLp = new Float64Array(4); this.eqPk = 0; this.eqF2 = 0; this.eqG = 1; }
        const t = P.tail;
        if (t > 0.5 || this.eqRing) {   // up: four damped combs (a dark bloom of 0.3 .. 4 s), mixed in up to half
          const amt = t > 0.5 ? (t - 0.5) * 2 : 0, T60 = 0.3 + 3.7 * amt, mix = 0.5 * amt, lp = 0.35; let ring = 0;
          const D = this.eqD, W = this.eqW, Lp = this.eqLp, fb = D.map((d) => Math.pow(10, -3 * (d.length - 2) / sr / Math.max(0.05, T60)));
          for (let i = off; i < off + n; i++) {
            const x = amt > 0 ? 0.25 * (L[i] + R[i]) : 0; let yl = 0, yr = 0;
            for (let j = 0; j < 4; j++) { const d = D[j], len = d.length - 2, w = W[j], o = d[w]; Lp[j] += lp * (o - Lp[j]); d[w] = x + Lp[j] * fb[j]; W[j] = w + 1 >= len ? 0 : w + 1; if (j & 1) yr += o; else yl += o; const a = o < 0 ? -o : o; if (a > ring) ring = a; }
            L[i] += mix * yl; R[i] += mix * yr;
          }
          this.eqRing = ring > 1e-6 ? 1 : 0; if (this.eqRing) busy = 1;
          if (!this.eqRing && !(t > 0.5)) { this.eqD.forEach((d) => d.fill(0)); this.eqLp.fill(0); }
        }
        if (t < 0.5) {   // down: below a third of the recent peak the breath is pressed down (up to 1 : 4), so it ends sooner and drier
          const amt = (0.5 - t) * 2, pd = baExp(-1 / (0.6 * sr)), fa = 1 - baExp(-1 / (0.003 * sr)), fr = 1 - baExp(-1 / (0.04 * sr)), gs = 1 - baExp(-1 / (0.005 * sr));
          let pk = this.eqPk, e = this.eqF2, g = this.eqG;
          for (let i = off; i < off + n; i++) {
            const x = 0.5 * ((L[i] < 0 ? -L[i] : L[i]) + (R[i] < 0 ? -R[i] : R[i])); pk = x > pk ? x : pk * pd; e += (x > e ? fa : fr) * (x - e);
            const th = 0.33 * pk, want = e < th && th > 1e-9 ? Math.pow(e / th, 3 * amt) : 1; g += gs * (want - g); L[i] *= g; R[i] *= g;
          }
          this.eqPk = pk; this.eqF2 = e; this.eqG = g;
        }
      }
      this.eqBusy = busy;
    };
  }
/*}F*//*F{*//*Q9*/
  /* RUN WITH SEQ (trial 69): the RHYTHM plays whenever the SEQ plays, on the drum's own NOTE, with no key held (the keys and the SEQ's notes
     leave the drum alone: they are another part's). KICK ON CENTRE: LOW's 808 / KICK / SUB only under the strokes near the centre (DUM, DOUM),
     so a whole kit can come off one drum: the kick under the DUM, not under the hats and claps. */
  {
    const R0 = RECore.prototype, sp = R0.setParams, on = R0.noteOn, off = R0.noteOff, ren = R0.render, av = R0.activeVoices, strike = R0.ryStrike;
    Object.assign(DEFAULT_PARAMS, { rSeq: 0, rNote: 40, rLowC: 0 });
    R0.setParams = function (p) { sp.call(this, p); const q = this.p; p = p || {}; if (p.rSeq !== undefined) q.rSeq = p.rSeq ? 1 : 0; if (p.rLowC !== undefined) q.rLowC = p.rLowC ? 1 : 0; q.rNote = clamp(Math.round(num(p.rNote, q.rNote)), 12, 96); };
    const seqRun = (c) => c.p.rSeq && c.p.rhythm && c.rN > 0;
    const synced = (c) => c.t - c.mSyncT < 1.25 * c.sr;
    R0.noteOn = function (id, note, vel) { if (seqRun(this) && id !== 'seq' && !INSTRUMENTS[this.p.inst].ba) return; return on.call(this, id, note, vel); };
    R0.noteOff = function (id) { if (seqRun(this) && id !== 'seq' && !INSTRUMENTS[this.p.inst].ba) return; return off.call(this, id); };
    R0.activeVoices = function () { const n = av.call(this); return n > 0 ? n : seqRun(this) && synced(this) ? 1 : 0; };
    R0.render = function (L, R, o, n) {
      const held = this.ryHeld && this.ryHeld.some((h) => h[0] === 'seq');
      if (seqRun(this) && synced(this)) { if (!held) on.call(this, 'seq', this.p.rNote, 100); else if (this.ryNote !== this.p.rNote) this.ryNote = this.p.rNote; }
      else if (held) off.call(this, 'seq');
      return ren.call(this, L, R, o, n);
    };
    R0.ryStrike = function (vel, zone, kind) {
      if (!this.p.rLowC || zone < 0 || zone <= 0.2) return strike.call(this, vel, zone, kind);
      const la = this.p.lowAmt; this.p.lowAmt = 0; try { return strike.call(this, vel, zone, kind); } finally { this.p.lowAmt = la; }
    };
  }
/*}F*/  /* ---------------- AudioWorklet ---------------- */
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
/*F{*//*BM*/          else if (m.type === 'sync') this.core.mouthSync(m.beat);
/*}F*/        }
        if (pos < n) {
          if (this.core.activeVoices() === 0) { L.fill(0, pos); if (R !== L) R.fill(0, pos);/*F{*//*BM*/ this.core.idle(n - pos);/*}F*/ }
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
