  /* trial 65: ORB rollout presets: one per side of the ORB.
     FOUR WINDS: all four engines on, one in each corner (Mosaic pad, WT shaman breath, Formula tanpura, Elements singing bowl); a slow
       circle carries the point through them. Hold a chord.
     LORENZ WEATHER: the same idea on an attractor: the point never takes the same road twice (overtone chant, wind chimes, a glassy pad).
     SUNFLOWER STEPS: the point jumps along a Vogel spiral one SEQ step at a time while the SEQ plays: each note lands on another mix.
     MOSAIC FOUR MOODS: PRESETS ON with four Mosaic sounds in the corners (warm, bright, hollow, dark); the orbit morphs between them.
     TABLE TRAVELS: PRESETS ON with four wavetable kits in the corners (saw, vowel, overtone, PPG); the leading corner's table plays, the
       scan, filter and envelopes glide. */
  ...(() => {
    const E = window.MosaicElements, J = (o) => JSON.parse(JSON.stringify(o));
    const wt = (o) => Object.assign({ on: true, table: 'WT02', scan: 0.5, M1: 0, M2: 0, M3: 0, M4: 0, level: 0.5, attack: 0.3, decay: 0.6, sustain: 0.8, release: 1.2,
      cutoff: 9000, res: 0.8, unison: 2, detune: 12, octave: 0, follow: 'A', poly: 12, mode: 'blend', fmDepth: 0, selfFm: 0, fmRatio: 2 }, o);
    const fo = (f, o) => Object.assign({ on: true, follow: 'A', mode: 'blend', voices: 4, bus: true, keys: 'root', audition: 'Performance', wave: 'formula only', inversion: 0, mix: 'lab', volume: 0.4, dry: false, root: 36,
      rack: [{ id: 1, f, mode: 'generation', target: 0, dest: 'depth', depth: 1, cycle: 16, level: 0.7, coef: 0.4, pan: 0, direction: 'forward', on: true }] }, o);
    const el = (inst, o) => (E ? Object.assign(J(E.DEF), E.INSTRUMENTS[inst].defaults, { inst, on: true, mode: 'blend', hold: 'auto' }, o) : undefined);
    const pad = (s, o) => {   // Mosaic's own: a soft two-saw pad (the corner MOSAIC)
      s.unison = 2; s.detune = 12; s.polyphony = 8;
      s.layers.A.level = 0.6;
      s.layers.A.osc = [osc('saw', 0, 0, -6, 0.55), osc('saw', 0, 0, 7, 0.45), osc('triangle', -1, 0, 0, 0.2)];
      s.layers.A.filter = Object.assign({ type: 'lowpass', cutoff: 2200, res: 0.12, comb: 0.4, env: 0.2, lfo: 0.15, key: 0.3 }, o || {});
      s.layers.A.amp = env(0.6, 0.8, 0.85, 1.6); s.layers.A.filt = env(0.5, 0.9, 0.5, 1.2);
      Object.assign(s.fx, { reverbWet: 0.26, reverbDecay: 2.8 });
    };
    const notes = (m) => { const st = steps(); Object.keys(m).forEach((i) => Object.assign(st[+i], m[i])); return st; };   // steps() makes 16 empty steps
    const all = (s, w, f, e) => { s.wtLab = w; s.formulaLab = f; if (e) s.elementsLab = e; };
    return [
      preset('ORB — Four Winds', (s) => {
        s.category = 'Pad'; pad(s); s.seq.bpm = 80;
        all(s, wt({ table: 'WT90', scan: 0.35, unison: 3, detune: 9 }), fo(259, { root: 28, volume: 0.32 }), el('bowl', { excite: 'rub', decay: 0.75, level: 0.7 }));
        s.orb = { on: true, x: 0.5, y: 0.5, orbit: true, shape: 0, div: 2, size: 0.9, focus: 0.45, glide: 0.5, corners: ['m', 'w', 'f', 'e'] };
      }),
      preset('ORB — Lorenz Weather', (s) => {
        s.category = 'Atmosphere'; pad(s, { cutoff: 3400, res: 0.2 }); s.layers.A.osc = [osc('triangle', 0, 0, -4, 0.5), osc('sine', 1, 0, 3, 0.3), osc('saw', 0, 7, 0, 0.12)]; s.seq.bpm = 70;
        all(s, wt({ table: 'WT88', scan: 0.4, attack: 0.8, release: 2, unison: 2 }), fo(438, { root: 24, volume: 0.3 }), el('chimes', { level: 0.6 }));
        s.orb = { on: true, x: 0.5, y: 0.5, orbit: true, shape: 15, div: 1, size: 0.85, chaos: 0.25, focus: 0.5, glide: 0.6, corners: ['m', 'w', 'f', 'e'] };
      }),
      preset('ORB — Sunflower Steps', (s) => {
        s.category = 'Pluck'; s.polyphony = 8; s.seq.bpm = 108;
        s.layers.A.level = 0.6; s.layers.A.osc = [osc('square', 0, 0, 0, 0.45), osc('saw', 1, 0, 5, 0.2), osc('sine', -1, 0, 0, 0.3)];
        s.layers.A.filter = { type: 'lowpass', cutoff: 1800, res: 0.3, comb: 0.4, env: 0.6, lfo: 0, key: 0.4 };
        s.layers.A.amp = env(0.002, 0.45, 0, 0.35); s.layers.A.filt = env(0.001, 0.3, 0, 0.3);
        Object.assign(s.fx, { reverbWet: 0.2, reverbDecay: 1.8 });
        all(s, wt({ table: 'WT84', scan: 0.5, attack: 0.002, decay: 0.6, sustain: 0, release: 0.5, cutoff: 12000, unison: 1 }), fo(259, { root: 40, volume: 0.25, mode: 'blend' }), el('kalimba', { hold: 'none', level: 0.7 }));
        s.seq.length = 16; s.seq.division = 0.25; s.seq.target = 'both';
        s.seq.steps = notes({ 0: { on: true, note: 57, vel: 100 }, 3: { on: true, note: 60, vel: 80 }, 6: { on: true, note: 64, vel: 90 }, 8: { on: true, note: 67, vel: 85 },
          10: { on: true, note: 64, vel: 70 }, 12: { on: true, note: 69, vel: 95 }, 14: { on: true, note: 60, vel: 72 } });
        s.orb = { on: true, x: 0.5, y: 0.5, orbit: true, shape: 7, div: 3, motion: 1, step: 2, size: 0.95, focus: 0.6, glide: 0.15, corners: ['m', 'w', 'f', 'e'] };
      }),
      preset('ORB — Mosaic Four Moods', (s) => {
        s.category = 'Pad'; pad(s); s.seq.bpm = 84;
        const mood = (fn) => { const l = J(s.layers); fn(l.A); return l; };
        const WARM = mood((A) => { A.filter.cutoff = 1400; A.filter.res = 0.1; });
        const BRIGHT = mood((A) => { A.filter.cutoff = 7000; A.filter.res = 0.25; A.osc[0].level = 0.6; A.osc[1].level = 0.55; });
        const HOLLOW = mood((A) => { A.osc = [osc('square', 0, 0, -5, 0.5), osc('square', 1, 0, 6, 0.25), osc('sine', -1, 0, 0, 0.3)]; A.filter.cutoff = 2600; A.filter.res = 0.35; });
        const DARK = mood((A) => { A.osc = [osc('saw', -1, 0, -8, 0.5), osc('triangle', 0, 0, 8, 0.4), osc('sine', -1, 0, 0, 0.35)]; A.filter.cutoff = 700; A.filter.res = 0.3; });
        s.layers = J(WARM);
        s.orb = { on: false, x: 0.5, y: 0.5, orbit: true, shape: 4, div: 2, size: 0.95, focus: 0.5, glide: 0.5,
          pc: { on: true, engine: 'm', slots: [WARM, BRIGHT, HOLLOW, DARK].map(J), names: ['Warm', 'Bright', 'Hollow', 'Dark'] } };
      }),
      preset('ORB — Table Travels', (s) => {
        s.category = 'Pad'; s.seq.bpm = 90;
        s.layers.A.osc = [osc('saw', 0, 0, 0, 0), osc('saw', 0, 0, 0, 0), osc('saw', 0, 0, 0, 0)];
        const SAW = wt({ table: 'WT02', scan: 0.7, cutoff: 6000, mode: 'replace', level: 0.55 }), VOW = wt({ table: 'WT33', scan: 0.3, cutoff: 4000, mode: 'replace', attack: 0.5, level: 0.55 });
        const OVT = wt({ table: 'WT88', scan: 0.6, cutoff: 9000, mode: 'replace', attack: 0.9, release: 2.2, level: 0.5 }), PPG = wt({ table: 'WT69', scan: 0.2, cutoff: 5000, res: 2.5, mode: 'replace', level: 0.5 });
        s.wtLab = J(SAW); Object.assign(s.fx, { reverbWet: 0.22, reverbDecay: 2.2 });
        s.orb = { on: false, x: 0.5, y: 0.5, orbit: true, shape: 1, div: 2, size: 0.9, focus: 0.55, glide: 0.45,
          pc: { on: true, engine: 'w', slots: [SAW, VOW, OVT, PPG].map(J), names: ['Analog saw', 'Vowel morph', 'Overtone chant', 'PPG'] } };
      })
    ];
  })()
