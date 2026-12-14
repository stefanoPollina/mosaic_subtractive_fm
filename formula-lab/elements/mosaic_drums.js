  /* trial 61: shamanic frame drums on MOSAIC's own synth (no Elements): the membrane's first Bessel modes on the three oscillators,
     (0,1) 1.000x, (1,1) 1.593x (+8 st +6 c), (2,1) 2.136x (+13 st +14 c); the felt beater's thud on layer B (low-passed noise).
     FILTER ENV = the skin's stretch on impact (pitch drop) and the rim overtones' flash. MOD WHEEL = the strike radius (centre .. rim:
     less fundamental, more body and rim). VELOCITY: accents ring brighter, at the rim. LFO 1 (0.08 Hz): the uneven hide's slow drift.
     Master low cut ~40 Hz: the open back. MEDITATIVE: 60 BPM lub-dub, a long bloom. JOURNEYING: 126 BPM 8ths, accents, a tight tail. */
  preset('Shamanic Heartbeat — Meditative Pulse', (s) => {
    s.category = 'Percussion'; s.polyphony = 4; s.master = 0.8;
    s.layers.A.level = 0.86;
    s.layers.A.osc = [osc('sine', 0, 0, 0, 1, 0.5), osc('sine', 0, 8, 6, 0.45, 0.5), osc('sine', 0, 13, 14, 0.25, 0.5)];
    s.layers.A.filter = { type: 'lowpass', cutoff: 170, res: 0.1, env: 0.45, lfo: 0, key: 0.5, slope: 1 };
    s.layers.A.amp = Object.assign(env(0.008, 0.85, 0, 0.6), { velocity: 0.6 });
    s.layers.A.filt = env(0.0005, 0.06, 0, 0.05);
    s.layers.B.enabled = true; s.layers.B.level = 0.32;
    s.layers.B.osc = [osc('noise', 0, 0, 0, 0.55, 0.5), osc('sine', 0, 0, 0, 0, 0.5), osc('sine', 0, 0, 0, 0, 0.5)];
    s.layers.B.filter = { type: 'lowpass', cutoff: 300, res: 0.05, env: 0.2, lfo: 0, key: 0, slope: 1 };
    s.layers.B.amp = Object.assign(env(0.001, 0.014, 0, 0.02), { velocity: 0.7 });
    s.lfo[0].rate = 0.08; s.lfo[2].wave = 'triangle'; s.lfo[2].rate = 0.05;
    s.mod = [
      { src: 'filter', dest: 'pitch', amount: 0.65, target: 'A' },      // skin stretch: ~+8 st, settling in ~60 ms
      { src: 'filter', dest: 'osc3', amount: 0.4, target: 'A' },        // the rim overtones flash on impact
      { src: 'wheel', dest: 'osc1', amount: -0.35, target: 'A' },       // strike radius: centre .. rim
      { src: 'wheel', dest: 'osc2', amount: 0.3, target: 'A' },
      { src: 'wheel', dest: 'osc3', amount: 0.55, target: 'A' },
      { src: 'vel', dest: 'osc3', amount: 0.3, target: 'A' },           // accents: brighter, nearer the rim
      { src: 'lfo1', dest: 'pitch2', amount: 0.01, target: 'A' },       // the uneven hide: +-12 cents drift
      { src: 'lfo3', dest: 'cutoff', amount: 0.03, target: 'A' }        // the strike spot wandering (8 routes: Mosaic's limit)
    ];
    Object.assign(s.fx, { tapeOn: true, tapeSat: 0.3, tapeHead: 0.4, tapeWow: 0.05, tcOn: true, tcSub: 0.5, tcTube: 0.4, tcSilk: 0.2,
      mstOn: true, mstLowCut: 40, reverbWet: 0.2, reverbDecay: 1.8 });
    s.seq.bpm = 60; s.seq.length = 16; s.seq.division = 0.25; s.seq.target = 'both';
    s.seq.steps = steps({ 0: { on: true, note: 26, vel: 100 }, 2: { on: true, note: 26, vel: 70 } });
  }),
  preset('Shamanic Heartbeat — Journeying', (s) => {
    s.category = 'Percussion'; s.polyphony = 6; s.master = 0.8;
    s.layers.A.level = 0.86;
    s.layers.A.osc = [osc('sine', 0, 0, 0, 1, 0.5), osc('triangle', 0, 8, 6, 0.42, 0.5), osc('sine', 0, 13, 14, 0.3, 0.5)];
    s.layers.A.filter = { type: 'lowpass', cutoff: 260, res: 0.12, env: 0.6, lfo: 0, key: 0.5, slope: 0 };
    s.layers.A.amp = Object.assign(env(0.003, 0.32, 0, 0.3), { velocity: 0.75 });
    s.layers.A.filt = env(0.0005, 0.035, 0, 0.04);
    s.layers.B.enabled = true; s.layers.B.level = 0.3;
    s.layers.B.osc = [osc('noise', 0, 0, 0, 0.6, 0.5), osc('sine', 0, 0, 0, 0, 0.5), osc('sine', 0, 0, 0, 0, 0.5)];
    s.layers.B.filter = { type: 'bandpass', cutoff: 650, res: 0.2, env: 0.1, lfo: 0, key: 0, slope: 1 };   // the beater's snap, 400-900 Hz
    s.layers.B.amp = Object.assign(env(0.001, 0.02, 0, 0.02), { velocity: 0.8 });
    s.lfo[0].rate = 0.1;
    s.mod = [
      { src: 'filter', dest: 'pitch', amount: 1.25, target: 'A' },      // a snappier stretch: ~+15 st over ~35 ms
      { src: 'filter', dest: 'osc3', amount: 0.45, target: 'A' },
      { src: 'wheel', dest: 'osc1', amount: -0.35, target: 'A' },
      { src: 'wheel', dest: 'osc2', amount: 0.3, target: 'A' },
      { src: 'wheel', dest: 'osc3', amount: 0.55, target: 'A' },
      { src: 'vel', dest: 'osc3', amount: 0.45, target: 'A' },          // accents at the rim, ghosts at the centre
      { src: 'vel', dest: 'cutoff', amount: 0.35, target: 'A' },
      { src: 'lfo1', dest: 'pitch2', amount: 0.01, target: 'A' }
    ];
    Object.assign(s.fx, { tapeOn: true, tapeSat: 0.35, tapeHead: 0.45, tapeWow: 0.04, tcOn: true, tcSub: 0.4, tcTube: 0.35, tcSilk: 0.25,
      mstOn: true, mstLowCut: 45, reverbWet: 0.14, reverbDecay: 1.2, dubDiv: 1, dubFb: 0.5, dubMix: 0.3 });
    s.seq.bpm = 126; s.seq.length = 16; s.seq.division = 0.25; s.seq.target = 'both';
    // a driving 8th-note stream, an accent on every third 8th (a rolling 3-against-4)
    const st = {}; for (let i = 0; i < 16; i += 2) { const a = (i / 2) % 3 === 0; st[i] = { on: true, note: 31, vel: a ? 112 : (i / 2) % 3 === 1 ? 58 : 76, accent: a }; }
    s.seq.steps = steps(st);
  }),
  /* the Formula engine's drums, set up to play (Formula SOLO: Mosaic's synth silent). SCAN (Formula COEF, z) is the strike radius:
     centre .. rim. HEARTBEAT: the Buffalo frame drum at C1, LFO 1 (0.08 Hz) drifting the strike spot so no two slow hits are alike,
     tape and tube warmth, open-back low cut, a little room. TRIBAL JOURNEY: the throat-chant and frame drum (hold one low note: it drives
     itself), the dub echo ready for DUB THROW on the MACRO · X Y page. */
  preset('Shamanic Heartbeat — Formula Drum', (s) => {
    s.category = 'Percussion'; s.polyphony = 4;
    s.lfo[0].rate = 0.08;
    s.mod = [{ src: 'lfo1', dest: 'fcoef', amount: 0.15, target: 'both' }, { src: 'wheel', dest: 'fcoef', amount: 0.6, target: 'both' },
      { src: 'vel', dest: 'fcoef', amount: 0.2, target: 'both' }];
    Object.assign(s.fx, { tapeOn: true, tapeSat: 0.32, tapeHead: 0.4, tapeWow: 0.05, tcOn: true, tcSub: 0.5, tcTube: 0.4, tcSilk: 0.2,
      mstOn: true, mstLowCut: 40, reverbWet: 0.18, reverbDecay: 1.6 });
    s.seq.bpm = 60;
    s.formulaLab = { on: true, follow: 'A', mode: 'solo', voices: 4, bus: true, keys: 'root', audition: 'Performance', wave: 'formula only', inversion: 0, mix: 'lab', volume: 0.7, dry: false, root: 24,
      rack: [{ id: 1, f: 438, mode: 'generation', target: 0, dest: 'depth', depth: 1, cycle: 16, level: 0.9, coef: 0.25, pan: 0, direction: 'forward', on: true }] };
  }),
  preset('Shamanic Tribal Journey — Formula Drum', (s) => {
    s.category = 'Percussion'; s.polyphony = 4;
    s.mod = [{ src: 'wheel', dest: 'fcoef', amount: 0.6, target: 'both' }, { src: 'vel', dest: 'fcoef', amount: 0.25, target: 'both' }];
    Object.assign(s.fx, { tapeOn: true, tapeSat: 0.35, tapeHead: 0.45, tapeWow: 0.04, tcOn: true, tcSub: 0.4, tcTube: 0.35, tcSilk: 0.25,
      mstOn: true, mstLowCut: 45, reverbWet: 0.12, reverbDecay: 1.2, dubOn: true, dubDiv: 1, dubFb: 0.5, dubMix: 0.18 });
    s.seq.bpm = 126;
    s.formulaLab = { on: true, follow: 'A', mode: 'solo', voices: 4, bus: true, keys: 'root', audition: 'Performance', wave: 'formula only', inversion: 0, mix: 'lab', volume: 0.7, dry: false, root: 24,
      rack: [{ id: 1, f: 431, mode: 'generation', target: 0, dest: 'depth', depth: 1, cycle: 16, level: 0.9, coef: 0.5, pan: 0, direction: 'forward', on: true }] };
  })
