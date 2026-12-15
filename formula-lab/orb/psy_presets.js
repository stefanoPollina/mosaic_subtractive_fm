  /* trial 69 (named for what they are): ROLLING BASS & KIT (the reference grid: the kit on the Elements drum, the rolling bass 2-3-4 leaning on 3 7 11 15, four bass voices on the
     ORB along METATRON'S CUBE); GALLOP BASS & SHAKER (the gallop bass 3-4 of each beat, the shaker shape over the kit) and ACID HOOK & KIT (the 303 triggers of the reference,
     0 +1 +4 +5 / +7 +8 +4 from E, accents and slides, on the acid tables morphing on the ORB, over the kit); ELEMENTAL JOURNEY: the wells, the
     point travelling the QUADRUPLE SPIRAL (into each element's eye and out through ETHER), slowly. */
  ...(() => {
    const E = window.MosaicElements; if (!E || typeof Q9_KIT === 'undefined') return [];
    const J = (o) => JSON.parse(JSON.stringify(o)), notes = (m) => { const st = steps(); Object.keys(m).forEach((i) => Object.assign(st[+i], m[i])); return st; };
    const wt = (o) => Object.assign({ on: true, table: 'WT91', scan: 0.3, M1: 0, M2: 0, M3: 0, M4: 0, level: 0.55, attack: 0.002, decay: 0.2, sustain: 0.3, release: 0.07, cutoff: 3000, res: 4,
      unison: 1, detune: 10, octave: -1, follow: 'A', poly: 12, mode: 'replace', fmDepth: 0, selfFm: 0, fmRatio: 2 }, o);
    const roll = (s) => { s.polyphony = 1; s.glide = 0; s.unison = 1;
      s.layers.A.osc = [osc('saw', -1, 0, 0, 0.7), osc('sine', -1, 0, 0, 0.5), osc('saw', -1, 0, 0, 0)]; s.layers.A.level = 0.7; s.layers.B.enabled = false;
      s.layers.A.filter = { type: 'lowpass', cutoff: 520, res: 0.55, comb: 0.4, env: 0.75, lfo: 0, key: 0.3 }; s.layers.A.amp = env(0.001, 0.095, 0, 0.03); s.layers.A.filt = env(0.001, 0.08, 0, 0.03); };
    return [
      preset('ORB — Rolling Bass & Kit', (s) => {
        s.category = 'ORB'; roll(s); s.seq.bpm = 145; s.seq.length = 16; s.seq.division = 0.25; s.seq.target = 'both';
        const m = {}; for (let b = 0; b < 4; b++) for (let i = 1; i < 4; i++) m[4 * b + i] = { on: true, note: 40, vel: Q9_KIT.ROLL[i] }; m[15].note = 41;
        s.seq.steps = notes(m); s.elementsLab = Q9_KIT.kit(Q9_KIT.FULLON); Object.assign(s.fx, { reverbWet: 0.07, reverbDecay: 0.9 });
        const DARK = J(s.layers), SQ = J(s.layers), BR = J(s.layers), RE = J(s.layers);
        DARK.A.filter.cutoff = 420; DARK.A.filter.res = 0.3; SQ.A.filter.res = 0.78; SQ.A.filter.env = 0.9; BR.A.filter.cutoff = 1900; BR.A.filter.res = 0.35;
        RE.A.osc = [osc('saw', -1, 0, -9, 0.55), osc('saw', -1, 0, 9, 0.55), osc('sine', -1, 0, 0, 0.45)]; RE.A.filter.cutoff = 800;
        s.orb = { on: false, x: 0.5, y: 0.5, orbit: true, shape: 25, div: 4, size: 0.95, focus: 0.5, glide: 0.4, pc: { on: true, engine: 'm', slots: [DARK, SQ, BR, RE].map(J), names: ['Dark roller', 'Squelch', 'Bright', 'Reese'] } };
      }),
      preset('ORB — Gallop Bass & Shaker', (s) => {
        s.category = 'ORB'; roll(s); s.seq.bpm = 144; s.seq.length = 16; s.seq.division = 0.25; s.seq.target = 'both';
        const m = {}; for (let b = 0; b < 4; b++) { m[4 * b + 2] = { on: true, note: 40, vel: 112 }; m[4 * b + 3] = { on: true, note: 40, vel: 96 }; } m[15].note = 43;
        s.seq.steps = notes(m); s.elementsLab = Q9_KIT.kit(Q9_KIT.SHAKER); Object.assign(s.fx, { reverbWet: 0.07, reverbDecay: 0.9 });
        const DARK = J(s.layers), OPEN = J(s.layers); OPEN.A.filter.cutoff = 1400; OPEN.A.filter.res = 0.45;
        const SQ = J(s.layers); SQ.A.filter.res = 0.78; SQ.A.filter.env = 0.9; const SUB = J(s.layers); SUB.A.osc[0].level = 0.35; SUB.A.osc[1].level = 0.8; SUB.A.filter.cutoff = 300;
        s.orb = { on: false, x: 0.5, y: 0.5, orbit: true, shape: 29, div: 3, size: 0.9, focus: 0.5, glide: 0.4, pc: { on: true, engine: 'm', slots: [DARK, OPEN, SQ, SUB].map(J), names: ['Dark', 'Open', 'Squelch', 'Sub'] } };
      }),
      preset('ORB — Acid Hook & Kit', (s) => {
        s.category = 'ORB'; s.polyphony = 1; s.seq.bpm = 145; s.seq.length = 16; s.seq.division = 0.25; s.seq.target = 'both';
        s.layers.A.osc = [osc('saw', 0, 0, 0, 0), osc('saw', 0, 0, 0, 0), osc('saw', 0, 0, 0, 0)];
        // the 303 triggers (steps 2 3 5 7 8 10 11 13 14 15), semitones from E: 0 +1 0 +4 +5 0 +1 +7 +8 +4; A = accent, S = slide
        s.seq.steps = notes({ 1: { on: true, note: 40, vel: 96 }, 2: { on: true, note: 41, vel: 120, accent: true }, 4: { on: true, note: 40, vel: 96 }, 6: { on: true, note: 44, vel: 120, accent: true },
          7: { on: true, note: 45, vel: 100, slide: true }, 9: { on: true, note: 40, vel: 96 }, 10: { on: true, note: 41, vel: 120, accent: true }, 12: { on: true, note: 47, vel: 100 },
          13: { on: true, note: 48, vel: 100, slide: true }, 14: { on: true, note: 44, vel: 120, accent: true } });
        const A1 = wt({ table: 'WT91' }), A2 = wt({ table: 'WT92', res: 5 }), A3 = wt({ table: 'WT301', cutoff: 4200 }), A4 = wt({ table: 'WT201', scan: 0.5 });
        s.wtLab = J(A1); s.elementsLab = Q9_KIT.kit(Q9_KIT.FULLON); Object.assign(s.fx, { dubOn: true, dubDiv: 1, dubFb: 0.3, dubMix: 0.12, reverbWet: 0.08 });
        s.orb = { on: false, x: 0.5, y: 0.5, orbit: true, shape: 31, div: 3, size: 0.9, focus: 0.5, glide: 0.4, pc: { on: true, engine: 'w', slots: [A1, A2, A3, A4].map(J), names: ['Acid 303', 'Acid square', 'Formant acid', 'Liquid acid'] } };
      }),
      preset('ORB — Elemental Journey', (s) => {
        const RC = window.ResonantElementsDSP && window.ResonantElementsDSP.RECore; if (!RC) return;
        const rh = (name) => { const f = RC.RHYTHMS.find((x) => x[0] === name); return { rhythm: true, rName: f[0], rText: f[1], rMode: f[2], rDiv: f[3], rSel: RC.RHYTHMS.indexOf(f) }; };
        const drum = (o) => Object.assign(J(E.DEF), E.INSTRUMENTS.framedrum.defaults, { inst: 'framedrum', excite: 'strike', mallet: 'felt', hold: 'none', on: true, mode: 'solo', space: 'lodge', size: 0.72, material: 0.4, rHuman: 0.3, force: 0.6 }, o);
        const AIR = drum(Object.assign(rh('Spirit Gallop'), { position: 0.85, hide: 0.1, heat: 0.62, decay: 0.42, back: 'rattle', presence: 0.62 }));
        const FIRE = drum(Object.assign(rh('Journey Pulse'), { position: 0.18, hide: 0.4, heat: 0.8, decay: 0.45, warmth: 0.5, low: '808', lowAmt: 0.4 }));
        const WATER = drum(Object.assign(rh('Water Flow 6/8'), { position: 0.45, hide: 0.45, wet: 0.72, decay: 0.6, tail: 0.65 }));
        const EARTH = drum(Object.assign(rh('Heartbeat'), { position: 0, hide: 1, heat: 0.5, decay: 0.72, low: 'sub', lowAmt: 0.45 }));
        s.category = 'ORB'; s.elementsLab = J(EARTH); Object.assign(s.fx, E.SPACES.lodge.fx, { dubOn: true, dubDiv: 1, dubFb: 0.32, dubMix: 0.12 }); s.seq.bpm = 132;
        s.orb = { on: false, x: 0.5, y: 0.5, orbit: true, shape: 34, div: 0, size: 1, skin: 'spiral4', focus: 0.55, glide: 0.4,
          pc: { on: true, engine: 'e', slots: [AIR, FIRE, WATER, EARTH].map(J), names: ['Air — spirit gallop', 'Fire — journey pulse', 'Water — rolling 6/8', 'Earth — heartbeat'] } };
      })
    ];
  })()
