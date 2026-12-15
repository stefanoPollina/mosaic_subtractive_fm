  /* trial 66: ORB style presets (the ORB category), from what each style is built on.
     FULL-ON PSY (145): the rolling bass, three sixteenths after every kick (the kick's sixteenth left empty, the first after it softer), in
       E; PRESETS ON morphs four bass voices (dark, squelch, bright, reese) along METATRON'S CUBE.
     PSYBREAKS ACID (135): an acid wavetable bass on a broken sixteenth line; PRESETS ON travels four acid tables along the WHIRLPOOL.
     PSYDUB GARDEN (90): a slow melodic dub bass with the echo; PRESETS ON breathes four dub voices on the SEED OF LIFE (8 bars).
     STEPPERS SKANK (124): the off-beat chop of steppers reggae (minor chords on the 'and'), echoed; four skank voices (organ bubble,
       guitar chop, melodica, clav) on the NESTED VESICA.
     ONE DROP RITUAL (76): the one drop on the frame drum (the one left empty, kick and rim on three, hats between) over a tanpura drone
       and a warm pad: hold a key. ORB ON, small and close to the middle, so nothing drops out.
     KIRTAN (92): kaharwa (8 beats) on the frame drum with ACCEL (the slow build of a kirtan), a reed like a harmonium, the tanpura: hold a
       key and sing over it. The SEED OF LIFE breathes over 16 bars.
     DEVOTIONAL BLOOM: no drum: a singing bowl, the tanpura and an overtone chant; a six-petal seed breathing over 16 bars. */
  ...(() => {
    const E = window.MosaicElements, J = (o) => JSON.parse(JSON.stringify(o));
    const C_SHAPE = (n) => ({ seed: 23, flower: 24, metatron: 25, nestedvesica: 26, vesicachain: 27, rosette: 28, pinwheel: 29, goldenspiral: 30, goldenmandala: 31, whirlpool: 32, torus: 33, ribbon: 34, eye: 35 })[n];   // the SACRED shapes' numbers (trial 66)
    const notes = (m) => { const st = steps(); Object.keys(m).forEach((i) => Object.assign(st[+i], m[i])); return st; };
    const wt = (o) => Object.assign({ on: true, table: 'WT02', scan: 0.5, M1: 0, M2: 0, M3: 0, M4: 0, level: 0.5, attack: 0.3, decay: 0.6, sustain: 0.8, release: 1.2,
      cutoff: 9000, res: 0.8, unison: 1, detune: 12, octave: 0, follow: 'A', poly: 12, mode: 'blend', fmDepth: 0, selfFm: 0, fmRatio: 2 }, o);
    const fo = (f, o) => Object.assign({ on: true, follow: 'A', mode: 'blend', voices: 4, bus: true, keys: 'root', audition: 'Performance', wave: 'formula only', inversion: 0, mix: 'lab', volume: 0.32, dry: false, root: 28,
      rack: [{ id: 1, f, mode: 'generation', target: 0, dest: 'depth', depth: 1, cycle: 16, level: 0.7, coef: 0.4, pan: 0, direction: 'forward', on: true }] }, o);
    const el = (inst, o) => (E ? Object.assign(J(E.DEF), E.INSTRUMENTS[inst].defaults, { inst, on: true, mode: 'blend', hold: 'auto' }, o) : undefined);
    const drum = (text, o) => el('framedrum', Object.assign({ excite: 'strike', mallet: 'felt', hold: 'none', space: 'lodge', size: 0.7, material: 0.4, hide: 0.5, heat: 0.6, decay: 0.5,
      rhythm: true, rName: 'Custom', rText: text, rMode: 'steps', rDiv: 4, rHuman: 0.3, level: 0.9 }, o));
    const voice = (s, oscs, filter, amp, filt) => { const l = J(s.layers); l.A.osc = oscs; l.A.filter = filter; l.A.amp = amp; l.A.filt = filt; l.A.level = 0.7; l.B.enabled = false; return l; };
    const corners = (s, engine, slots, names, orb) => { s.orb = Object.assign({ on: false, x: 0.5, y: 0.5, orbit: true, focus: 0.5, glide: 0.4, size: 0.95 }, orb,
      { pc: { on: true, engine, slots: slots.map(J), names } }); };
    // the rolling bass: every beat, sixteenths 2-4 (1-based), the first one softer
    const ROLL = (n) => { const m = {}; for (let b = 0; b < 4; b++) { m[4 * b + 1] = { on: true, note: n, vel: 80 }; m[4 * b + 2] = { on: true, note: n, vel: 104 }; m[4 * b + 3] = { on: true, note: n, vel: 100 }; } m[15].note = n + 1; return m; };
    return [
      preset('ORB — Full-On Psy', (s) => {
        s.polyphony = 1; s.glide = 0; s.unison = 1; s.seq.bpm = 145; s.seq.length = 16; s.seq.division = 0.25; s.seq.target = 'both'; s.seq.steps = notes(ROLL(40));
        const short = env(0.001, 0.095, 0, 0.03), fshort = env(0.001, 0.08, 0, 0.03);
        const DARK = voice(s, [osc('saw', -1, 0, 0, 0.7), osc('sine', -1, 0, 0, 0.5), osc('saw', -1, 0, 0, 0)], { type: 'lowpass', cutoff: 420, res: 0.22, comb: 0.4, env: 0.45, lfo: 0, key: 0.3 }, short, fshort);
        const SQUELCH = voice(s, [osc('saw', -1, 0, 0, 0.7), osc('sine', -1, 0, 0, 0.4), osc('square', -1, 0, 0, 0.15)], { type: 'lowpass', cutoff: 520, res: 0.72, comb: 0.4, env: 0.85, lfo: 0, key: 0.3 }, short, fshort);
        const BRIGHT = voice(s, [osc('saw', -1, 0, 0, 0.7), osc('sine', -1, 0, 0, 0.45), osc('saw', 0, 0, 4, 0.18)], { type: 'lowpass', cutoff: 1900, res: 0.3, comb: 0.4, env: 0.55, lfo: 0, key: 0.3 }, short, fshort);
        const REESE = voice(s, [osc('saw', -1, 0, -9, 0.55), osc('saw', -1, 0, 9, 0.55), osc('sine', -1, 0, 0, 0.45)], { type: 'lowpass', cutoff: 800, res: 0.35, comb: 0.4, env: 0.5, lfo: 0, key: 0.3 }, short, fshort);
        s.layers = J(DARK); s.category = 'ORB'; Object.assign(s.fx, { reverbWet: 0.06, reverbDecay: 0.8 });
        corners(s, 'm', [DARK, SQUELCH, BRIGHT, REESE], ['Dark roller', 'Squelch', 'Bright', 'Reese'], { shape: C_SHAPE('metatron'), div: 4, bloom: 0.55 });
      }),
      preset('ORB — Psybreaks Acid', (s) => {
        s.polyphony = 1; s.seq.bpm = 135; s.seq.length = 16; s.seq.division = 0.25; s.seq.target = 'both';
        s.seq.steps = notes({ 0: { on: true, note: 40, vel: 110 }, 3: { on: true, note: 40, vel: 90 }, 6: { on: true, note: 43, vel: 96, accent: true }, 7: { on: true, note: 40, vel: 80 },
          10: { on: true, note: 40, vel: 100 }, 11: { on: true, note: 47, vel: 84, slide: true }, 13: { on: true, note: 45, vel: 92 }, 14: { on: true, note: 40, vel: 88, accent: true } });
        s.layers.A.osc = [osc('saw', 0, 0, 0, 0), osc('saw', 0, 0, 0, 0), osc('saw', 0, 0, 0, 0)];
        const ac = (table, o) => wt(Object.assign({ table, mode: 'replace', octave: -1, attack: 0.002, decay: 0.22, sustain: 0.35, release: 0.08, level: 0.55, cutoff: 3200, res: 4 }, o));
        const A1 = ac('WT91', { scan: 0.3 }), A2 = ac('WT92', { scan: 0.5, res: 5 }), A3 = ac('WT301', { scan: 0.4, cutoff: 4200 }), A4 = ac('WT93', { scan: 0.6, res: 2.5 });
        s.wtLab = J(A1); s.category = 'ORB'; Object.assign(s.fx, { dubOn: true, dubDiv: 1, dubFb: 0.35, dubMix: 0.14, reverbWet: 0.1 });
        corners(s, 'w', [A1, A2, A3, A4], ['Acid 303', 'Acid square', 'Formant acid', 'Gallop acid'], { shape: C_SHAPE('whirlpool'), div: 3, bloom: 0.4 });
      }),
      preset('ORB — Psydub Garden', (s) => {
        s.polyphony = 2; s.glide = 0.05; s.seq.bpm = 90; s.seq.length = 16; s.seq.division = 0.25; s.seq.target = 'both';
        s.seq.steps = notes({ 0: { on: true, note: 40, vel: 108 }, 3: { on: true, note: 40, vel: 80 }, 6: { on: true, note: 47, vel: 92 }, 8: { on: true, note: 45, vel: 96 },
          10: { on: true, note: 43, vel: 84 }, 12: { on: true, note: 40, vel: 100 }, 14: { on: true, note: 38, vel: 86 } });
        const SUB = voice(s, [osc('sine', -1, 0, 0, 0.8), osc('triangle', -1, 0, 0, 0.3), osc('saw', 0, 0, 0, 0)], { type: 'lowpass', cutoff: 380, res: 0.1, comb: 0.4, env: 0.15, lfo: 0, key: 0.2 }, env(0.004, 0.5, 0.6, 0.25), env(0.01, 0.4, 0.3, 0.3));
        const PLUCK = voice(s, [osc('saw', -1, 0, 0, 0.5), osc('sine', -1, 0, 0, 0.55), osc('square', 0, 0, 0, 0.1)], { type: 'lowpass', cutoff: 900, res: 0.4, comb: 0.4, env: 0.7, lfo: 0, key: 0.3 }, env(0.002, 0.35, 0.2, 0.2), env(0.001, 0.25, 0, 0.2));
        const MELO = voice(s, [osc('square', 0, 0, 0, 0.4), osc('sine', -1, 0, 0, 0.5), osc('triangle', 1, 0, 3, 0.12)], { type: 'lowpass', cutoff: 1500, res: 0.2, comb: 0.4, env: 0.3, lfo: 0.1, key: 0.3 }, env(0.02, 0.6, 0.55, 0.3), env(0.02, 0.5, 0.4, 0.3));
        const HOLLOW = voice(s, [osc('triangle', -1, 0, 0, 0.6), osc('sine', -1, 7, 0, 0.18), osc('sine', -1, 0, 0, 0.45)], { type: 'bandpass', cutoff: 520, res: 0.45, comb: 0.4, env: 0.3, lfo: 0.15, key: 0.3 }, env(0.006, 0.6, 0.5, 0.3), env(0.01, 0.5, 0.3, 0.3));
        s.layers = J(SUB); s.category = 'ORB'; Object.assign(s.fx, { dubOn: true, dubDiv: 1, dubFb: 0.55, dubMix: 0.26, reverbWet: 0.24, reverbDecay: 3.2 });
        corners(s, 'm', [SUB, PLUCK, MELO, HOLLOW], ['Sub', 'Dub pluck', 'Melodica', 'Hollow'], { shape: C_SHAPE('seed'), div: 1, bloom: 0.5, breathe: 0.5, focus: 0.35 });
      }),
      preset('ORB — Steppers Skank', (s) => {
        s.polyphony = 6; s.seq.bpm = 124; s.seq.length = 16; s.seq.division = 0.25; s.seq.target = 'both';
        s.seq.steps = notes({ 2: { on: true, note: 57, vel: 96 }, 6: { on: true, note: 57, vel: 90 }, 10: { on: true, note: 55, vel: 96 }, 14: { on: true, note: 55, vel: 88 } });
        const chord = (w1, w2) => [osc(w1, 0, 0, 0, 0.42), osc(w2, 0, 3, 0, 0.36), osc(w2, 0, 7, 0, 0.34)];   // a minor chord on every note
        const chop = env(0.001, 0.12, 0, 0.06);
        const ORGAN = voice(s, chord('square', 'square'), { type: 'lowpass', cutoff: 2400, res: 0.15, comb: 0.4, env: 0.2, lfo: 0, key: 0.3 }, chop, env(0.001, 0.1, 0, 0.05));
        const GUITAR = voice(s, chord('saw', 'saw'), { type: 'bandpass', cutoff: 1500, res: 0.55, comb: 0.4, env: 0.5, lfo: 0, key: 0.4 }, env(0.001, 0.08, 0, 0.05), env(0.001, 0.06, 0, 0.04));
        const MELODICA = voice(s, chord('square', 'triangle'), { type: 'lowpass', cutoff: 1800, res: 0.25, comb: 0.4, env: 0.3, lfo: 0, key: 0.3 }, env(0.01, 0.16, 0, 0.08), env(0.005, 0.12, 0, 0.06));
        const CLAV = voice(s, chord('saw', 'square'), { type: 'highpass', cutoff: 700, res: 0.4, comb: 0.4, env: 0.4, lfo: 0, key: 0.4 }, env(0.001, 0.07, 0, 0.04), env(0.001, 0.05, 0, 0.03));
        s.layers = J(ORGAN); s.category = 'ORB'; Object.assign(s.fx, { dubOn: true, dubDiv: 1, dubFb: 0.42, dubMix: 0.2, reverbWet: 0.14, reverbDecay: 1.6 });
        corners(s, 'm', [ORGAN, GUITAR, MELODICA, CLAV], ['Organ bubble', 'Guitar chop', 'Melodica', 'Clav'], { shape: C_SHAPE('nestedvesica'), div: 3, bloom: 0.6 });
      }),
      preset('ORB — One Drop Ritual', (s) => {
        s.category = 'ORB'; s.seq.bpm = 76; s.polyphony = 6;
        s.layers.A.osc = [osc('triangle', 0, 0, -5, 0.4), osc('saw', 0, 0, 6, 0.18), osc('sine', -1, 0, 0, 0.3)];
        s.layers.A.filter = { type: 'lowpass', cutoff: 1400, res: 0.12, comb: 0.4, env: 0.2, lfo: 0.15, key: 0.3 }; s.layers.A.amp = env(0.5, 0.8, 0.8, 1.4); s.layers.A.filt = env(0.4, 0.9, 0.5, 1.2);
        s.wtLab = wt({ table: 'WT90', scan: 0.3, level: 0.35, attack: 0.8, release: 2 }); s.formulaLab = fo(259, { root: 28, volume: 0.28 });
        s.elementsLab = drum('(ti)@18 . (ti)@26 . | (ti)@18 . (ti)@26 . | DUM+ka>2 . (ti)@26 . | (ti)@18 . (ti)@26 .', { low: 'kick', lowAmt: 0.45 });
        Object.assign(s.fx, { dubOn: true, dubDiv: 1, dubFb: 0.4, dubMix: 0.16, reverbWet: 0.22, reverbDecay: 2.4 });
        s.orb = { on: true, x: 0.5, y: 0.5, orbit: true, shape: C_SHAPE('seed'), div: 2, size: 0.32, focus: 0.1, glide: 0.5, bloom: 0.5, breathe: 0.3, corners: ['m', 'w', 'f', 'e'] };
      }),
      preset('ORB — Kirtan', (s) => {
        s.category = 'ORB'; s.seq.bpm = 92; s.polyphony = 6;
        s.layers.A.osc = [osc('square', 0, 0, -4, 0.3), osc('saw', 0, 0, 5, 0.22), osc('square', -1, 0, 0, 0.2)];   // harmonium-like reeds
        s.layers.A.filter = { type: 'lowpass', cutoff: 2000, res: 0.15, comb: 0.4, env: 0.15, lfo: 0.1, key: 0.3 }; s.layers.A.amp = env(0.15, 0.6, 0.85, 0.7); s.layers.A.filt = env(0.2, 0.6, 0.6, 0.6);
        s.wtLab = wt({ table: 'WT89', scan: 0.4, level: 0.4, attack: 0.2, release: 1 }); s.formulaLab = fo(259, { root: 26, volume: 0.3 });
        s.elementsLab = drum('DUM ta (ti) ta | (ti) KA DUM ta', { rDiv: 2, rAccel: 10, low: 'sub', lowAmt: 0.3, warmth: 0.3 });
        Object.assign(s.fx, { reverbWet: 0.24, reverbDecay: 2.6 });
        s.orb = { on: true, x: 0.5, y: 0.5, orbit: true, shape: C_SHAPE('flower'), div: 0, size: 0.4, focus: 0.15, glide: 0.5, bloom: 0.45, breathe: 0.55, corners: ['m', 'w', 'f', 'e'] };
      }),
      preset('ORB — Devotional Bloom', (s) => {
        s.category = 'ORB'; s.seq.bpm = 60; s.polyphony = 6;
        s.layers.A.osc = [osc('sine', 0, 0, -3, 0.35), osc('triangle', 1, 0, 4, 0.12), osc('sine', -1, 0, 0, 0.25)];
        s.layers.A.filter = { type: 'lowpass', cutoff: 1600, res: 0.1, comb: 0.4, env: 0.1, lfo: 0.1, key: 0.3 }; s.layers.A.amp = env(1.2, 1, 0.85, 2.5); s.layers.A.filt = env(1, 1, 0.6, 2);
        s.wtLab = wt({ table: 'WT88', scan: 0.5, level: 0.38, attack: 1.2, release: 2.5, unison: 2, detune: 6 }); s.formulaLab = fo(259, { root: 26, volume: 0.28 });
        s.elementsLab = el('bowl', { excite: 'rub', decay: 0.8, level: 0.7, space: 'temple' });
        Object.assign(s.fx, { reverbWet: 0.32, reverbDecay: 4 });
        s.orb = { on: true, x: 0.5, y: 0.5, orbit: true, shape: C_SHAPE('seed'), div: 0, size: 0.75, focus: 0.3, glide: 0.6, bloom: 0.5, breathe: 0.7, petals: 6, corners: ['m', 'w', 'f', 'e'] };
      })
    ];
  })()
