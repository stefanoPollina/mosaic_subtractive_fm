  preset('Off-Beat Rubber Pluck', (s) => {
    s.category = 'Pluck'; s.polyphony = 2; s.glide = 0;
    s.layers.A.level = 0.84;
    s.layers.A.osc = [osc('triangle', 0, 0, 0, 0.8, 0.5), osc('sine', 1, 0, 0, 0.42, 0.5), osc('sine', 0, 0, 0, 0, 0.5)];
    s.layers.A.filter = { type: 'lowpass', cutoff: 140, res: 0.55, env: 0.92, lfo: 0, key: 0.25, slope: 0 };
    s.layers.A.amp = env(0.002, 0.14, 0, 0.05);
    s.layers.A.filt = env(0.002, 0.085, 0, 0.05);
    s.mod[7] = { src: 'filter', dest: 'pitch', amount: 0.11, target: 'A' };
    s.layers.B.enabled = false;
    s.fx.ppOn = true; s.fx.ppSync = '3/16'; s.fx.ppFb = 0.38; s.fx.ppMix = 0.24;
    s.fx.reverbWet = 0.1;
    s.seq.bpm = 136; s.seq.division = 0.25; s.seq.target = 'A';
    s.seq.steps = Array.from({ length: 16 }, (_, i) => ({ on: i % 4 === 2, note: 50, vel: i % 8 === 2 ? 120 : 78, accent: i % 8 === 2, slide: false }));
  }),
  preset('Hypnotic Glass Arp', (s) => {
    s.category = 'Pluck'; s.polyphony = 4;
    s.layers.A.level = 0.78; s.layers.A.fmMode = 'fm'; s.layers.A.fmRatio = 4; s.layers.A.fmIndex = 1.1;
    s.layers.A.osc = [osc('sine', 0, 0, 0, 0.85, 0.5), osc('sine', 1, 0, 0, 0.18, 0.5), osc('sine', 0, 0, 0, 0, 0.5)];
    s.layers.A.filter = { type: 'comb', cutoff: 2400, res: 0.3, comb: 0.72, env: 0.35, lfo: 0, key: 0.8 };
    s.layers.A.amp = env(0.002, 0.42, 0.08, 0.35);
    s.layers.A.filt = env(0.002, 0.18, 0, 0.2);
    s.mod[4] = { src: 'filter', dest: 'fm', amount: 0.36, target: 'A' };
    s.layers.B.enabled = false;
    s.fx.rvToneOn = true; s.fx.rvHp = 250; s.fx.rvLp = 9000;
    s.fx.delaySync = '1/8d'; s.fx.delayWet = 0.22; s.fx.delayFb = 0.42; s.fx.reverbWet = 0.2; s.fx.reverbDecay = 2.6;
    s.seq.bpm = 136; s.seq.division = 0.25; s.seq.target = 'A';
    s.seq.steps = [0, 7, 12, 15, 12, 7, 3, 7, 0, 7, 12, 19, 15, 12, 10, 7].map((n, i) => ({ on: true, note: 62 + n, vel: i % 4 === 0 ? 112 : 84, accent: i % 4 === 0, slide: false }));
  }),
  preset('Morning Euphoria Lead', (s) => {
    s.category = 'Lead'; s.polyphony = 1; s.glide = 0.04; s.unison = 2; s.detune = 8;
    s.layers.A.level = 0.8;
    s.layers.A.osc = [osc('saw', 0, 0, -7, 0.72, 0.5), osc('saw', 0, 0, 7, 0.72, 0.5), osc('square', -1, 0, 0, 0.38, 0.5)];
    s.layers.A.filter = { type: 'bandpass', cutoff: 600, res: 0.62, env: 0.78, lfo: 0, key: 0.35 };
    s.layers.A.amp = env(0.004, 0.25, 0.72, 0.18);
    s.layers.A.filt = env(0.002, 0.22, 0.1, 0.2);
    s.layers.B.enabled = false;
    s.fx.chorusOn = true; s.fx.chorusRate = 1.2; s.fx.chorusDepth = 0.28; s.fx.chorusMix = 0.3;
    s.fx.drive = 0.26; s.fx.delaySync = '1/8d'; s.fx.delayWet = 0.2; s.fx.delayFb = 0.36; s.fx.reverbWet = 0.18;
    s.seq.bpm = 144; s.seq.division = 0.25; s.seq.target = 'A';
    s.seq.gateOn = true; s.seq.gateDepth = 0.25;
    const pd = [0, 1, 4, 5, 7, 8, 10, 12];
    const line = [0, 2, 3, 4, 7, 6, 4, 3, 1, 2, 4, 7, 5, 4, 2, 1];
    s.seq.steps = line.map((k, i, a) => ({ on: true, note: 57 + pd[k], vel: i % 4 === 0 ? 118 : 90, accent: i % 4 === 0, slide: i > 0 && Math.abs(pd[k] - pd[a[i - 1]]) > 5 }));
  }),
  preset('Goa Acid Ribbon', (s) => {
    s.category = 'Bass'; s.polyphony = 1; s.glide = 0.05;
    s.layers.A.level = 0.82;
    s.layers.A.osc = [osc('saw', 0, 0, 0, 0.88, 0.5), osc('saw', 0, 0, 0, 0, 0.5), osc('sine', 0, 0, 0, 0, 0.5)];
    s.layers.A.filter = { type: 'lowpass', cutoff: 220, res: 0.84, env: 0.95, lfo: 0, key: 0.2, slope: 1 };
    s.layers.A.amp = env(0.002, 0.2, 0.55, 0.06);
    s.layers.A.filt = env(0.002, 0.16, 0, 0.08);
    s.layers.B.enabled = false;
    s.fx.drive = 0.42; s.fx.tcOn = true; s.fx.tcTube = 0.55; s.fx.tcSub = 0.2; s.fx.tcSilk = 0.2;
    s.fx.delaySync = '1/8d'; s.fx.delayWet = 0.14; s.fx.delayFb = 0.3; s.fx.reverbWet = 0.08;
    s.seq.bpm = 144; s.seq.division = 0.25; s.seq.target = 'A';
    s.seq.steps = acidSteps().map(st => ({ ...st, note: st.note + 2 }));
  }),
  preset('Swamp Frog FM Croak', (s) => {
    s.category = 'Psy'; s.polyphony = 2;
    s.layers.A.level = 0.8; s.layers.A.fmMode = 'pd'; s.layers.A.pdCurve = 'bend'; s.layers.A.pdDepth = 0.6; s.layers.A.fmRatio = 1.5; s.layers.A.fmIndex = 0.6;
    s.layers.A.osc = [osc('sine', 0, 0, 0, 0.9, 0.5), osc('triangle', 0, 7, 0, 0.2, 0.5), osc('sine', 0, 0, 0, 0, 0.5)];
    s.layers.A.filter = { type: 'bandpass', cutoff: 900, res: 0.62, env: 0.4, lfo: 0, key: 0.4 };
    s.layers.A.amp = env(0.002, 0.2, 0, 0.12);
    s.layers.A.filt = env(0.035, 0.09, 0, 0.08);
    s.mod[4] = { src: 'filter', dest: 'fm', amount: 0.85, target: 'A' };
    s.layers.B.enabled = false;
    s.fx.drive = 0.34; s.fx.rvToneOn = true; s.fx.rvHp = 120; s.fx.rvLp = 2800; s.fx.reverbWet = 0.22; s.fx.reverbDecay = 0.9;
    s.seq.bpm = 150; s.seq.division = 0.25; s.seq.target = 'A';
    s.seq.steps = [1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1, 0, 1, 0, 0, 1].map((on, i) => ({ on: !!on, note: [45, 52, 45, 57][i % 4], vel: i % 3 === 0 ? 116 : 88, accent: i % 3 === 0, slide: false }));
  }),
  preset('Mycelium Granular Chatter', (s) => {
    s.category = 'FX'; s.polyphony = 4;
    s.layers.A.level = 0.92;
    s.layers.A.osc = [osc('pink', 0, 0, 0, 0.95, 0.5), osc('sine', 2, 0, 0, 0.55, 0.5), osc('triangle', 1, 7, 0, 0.3, 0.5)];
    s.layers.A.filter = { type: 'bandpass', cutoff: 1300, res: 0.72, env: 0.2, lfo: 0, key: 0 };
    s.layers.A.amp = env(0.001, 0.05, 0, 0.03);
    s.layers.A.filt = env(0.001, 0.03, 0, 0.02);
    s.lfo[0].wave = 'sine'; s.lfo[0].rate = 0.3;
    s.lfo[1].wave = 'sample'; s.lfo[1].rate = 10;
    s.mod[5] = { src: 'lfo2', dest: 'cutoff', amount: 0.45, target: 'A' };
    s.mod[2] = { src: 'lfo1', dest: 'pan', amount: 0.7, target: 'A' };
    s.layers.B.enabled = false;
    s.fx.drive = 0.25; s.fx.ppOn = true; s.fx.ppSync = '3/16'; s.fx.ppFb = 0.3; s.fx.ppMix = 0.2; s.fx.reverbWet = 0.16;
    s.seq.bpm = 150; s.seq.division = 0.25; s.seq.target = 'A';
    s.seq.steps = Array.from({ length: 16 }, (_, i) => ({ on: i % 5 !== 4, note: 60, vel: [118, 74, 96, 82][i % 4], accent: i % 4 === 0, slide: false }));
  }),
  preset('Quantum Glitch Zap', (s) => {
    s.category = 'FX'; s.polyphony = 2;
    s.layers.A.level = 0.76; s.layers.A.fmMode = 'fm'; s.layers.A.fmRatio = 2.718; s.layers.A.fmIndex = 2.4;
    s.layers.A.osc = [osc('sine', 0, 0, 0, 0.85, 0.5), osc('sine', 2, 4, 0, 0.3, 0.5), osc('sine', 0, 0, 0, 0, 0.5)];
    s.layers.A.filter = { type: 'highpass', cutoff: 400, res: 0.2, env: 0, lfo: 0, key: 0 };
    s.layers.A.amp = env(0.0005, 0.038, 0, 0.012);
    s.layers.A.filt = env(0.0005, 0.009, 0, 0.01);
    s.mod[7] = { src: 'filter', dest: 'pitch', amount: 4, target: 'A' };
    s.layers.B.enabled = false;
    s.fx.drive = 0.55; s.fx.crushOn = true; s.fx.crushBits = 6; s.fx.crushMix = 0.3; s.fx.reverbWet = 0.06;
    s.seq.bpm = 180; s.seq.division = 0.25; s.seq.target = 'A';
    s.seq.steps = Array.from({ length: 16 }, (_, i) => ({ on: true, note: [48, 60, 55, 67][i % 4] + (i >= 8 ? 3 : 0), vel: i % 4 === 0 ? 120 : 92, accent: i % 4 === 0, slide: false }));
  }),
  preset('Cybernetic Machine-Gun', (s) => {
    s.category = 'FX'; s.polyphony = 2;
    s.layers.A.level = 0.74; s.layers.A.fmMode = 'fm'; s.layers.A.fmRatio = 1.414; s.layers.A.fmIndex = 2.2;
    s.layers.A.osc = [osc('square', 0, 0, 0, 0.8, 0.5), osc('sine', 0, 0, 0, 0, 0.5), osc('sine', 0, 0, 0, 0, 0.5)];
    s.layers.A.filter = { type: 'comb', cutoff: 1800, res: 0.4, comb: 0.62, env: 0.2, lfo: 0, key: 0.6 };
    s.layers.A.amp = env(0.0005, 0.03, 0, 0.01);
    s.layers.A.filt = env(0.0005, 0.03, 0, 0.01);
    s.layers.B.enabled = false;
    s.fx.crushOn = true; s.fx.crushBits = 4; s.fx.crushMix = 0.6; s.fx.drive = 0.3; s.fx.reverbWet = 0.05;
    s.seq.bpm = 170; s.seq.division = 0.125; s.seq.length = 32; s.seq.target = 'A';
    s.seq.steps = Array.from({ length: 32 }, (_, i) => ({ on: (i % 8 < 3) || i % 16 === 12, note: 43 + (i >= 16 ? 5 : 0), vel: i % 8 === 0 ? 120 : 86, accent: i % 8 === 0, slide: false }));
  }),
  preset('8-Bit Laser Boing', (s) => {
    s.category = 'FX'; s.polyphony = 2;
    s.layers.A.level = 0.74;
    s.layers.A.osc = [osc('square', 0, 0, 0, 0.8, 0.5), osc('sine', 0, 0, 0, 0, 0.5), osc('sine', 0, 0, 0, 0, 0.5)];
    s.layers.A.filter = { type: 'formant', cutoff: 900, res: 0.5, vowel: 0.3, env: 0.3, lfo: 0, key: 0.3 };
    s.layers.A.amp = env(0.002, 0.3, 0, 0.1);
    s.layers.A.filt = env(0.002, 0.09, 0, 0.08);
    s.lfo[0].wave = 'sine'; s.lfo[0].rate = 5;
    s.lfo[1].wave = 'sine'; s.lfo[1].rate = 28;
    s.mod[3] = { src: 'lfo1', dest: 'pwm', amount: 0.83, target: 'A' };
    s.mod[2] = { src: 'lfo2', dest: 'pitch', amount: 0.12, target: 'A' };
    s.mod[7] = { src: 'filter', dest: 'pitch', amount: 0.42, target: 'A' };
    s.layers.B.enabled = false;
    s.fx.delaySync = '1/16'; s.fx.delayWet = 0.24; s.fx.delayFb = 0.12; s.fx.reverbWet = 0.08;
    s.seq.bpm = 145; s.seq.division = 0.25; s.seq.target = 'A';
    s.seq.steps = [0, 0, 7, 0, 12, 0, 0, 5, 0, 0, 7, 0, 15, 0, 12, 0].map((n, i) => ({ on: [0, 2, 4, 7, 10, 12, 14].includes(i), note: 60 + n, vel: i % 4 === 0 ? 116 : 90, accent: i % 4 === 0, slide: false }));
  }),
  preset('Liquid Sci-Fi Theremin', (s) => {
    s.category = 'Lead'; s.polyphony = 1; s.glide = 0.25;
    s.layers.A.level = 0.8;
    s.layers.A.osc = [osc('sine', 0, 0, 0, 0.8, 0.5), osc('triangle', 0, 0, 0, 0.35, 0.5), osc('sine', 0, 0, 0, 0, 0.5)];
    s.layers.A.filter = { type: 'lowpass', cutoff: 5200, res: 0.08, env: 0, lfo: 0, key: 0.3 };
    s.layers.A.amp = env(0.08, 0.3, 0.9, 0.6);
    s.lfo[1].wave = 'sine'; s.lfo[1].rate = 7.5;
    s.mod[2] = { src: 'lfo2', dest: 'pitch', amount: 0.05, target: 'A' };
    s.layers.B.enabled = false;
    s.fx.phaserOn = true; s.fx.phaserRate = 0.25; s.fx.phaserDepth = 0.8; s.fx.phaserWet = 0.45;
    s.fx.tapeOn = true; s.fx.tapeWow = 0.4; s.fx.tapeSat = 0.2;
    s.fx.delaySync = '1/4'; s.fx.delayWet = 0.18; s.fx.delayFb = 0.35; s.fx.reverbWet = 0.3; s.fx.reverbDecay = 3.2;
    s.seq.bpm = 110;
  }),
  preset('08-CS Velvet Horizon', (s) => {
    s.category = 'Pad'; s.polyphony = 8; s.unison = 2; s.detune = 10;
    s.layers.A.level = 0.78;
    s.layers.A.osc = [osc('saw', 0, 0, -7, 0.78, 0.5), osc('triangle', 0, 0, 7, 0.65, 0.5), osc('sine', 0, 0, 0, 0, 0.5)];
    s.layers.A.filter = { type: 'lowpass', cutoff: 1450, res: 0.18, env: 0.3, lfo: 0.1, key: 0.5, slope: 1 };
    s.layers.A.amp = env(0.32, 1.8, 0.75, 1.4);
    s.layers.A.filt = env(0.45, 2.2, 0.4, 1.6);
    s.layers.B.enabled = true; s.layers.B.level = 0.5;
    s.layers.B.osc = [osc('sine', 1, 0, -4, 0.55, 0.5), osc('triangle', 1, 7, 5, 0.45, 0.5), osc('sine', 0, 0, 0, 0, 0.5)];
    s.layers.B.filter = { type: 'highpass', cutoff: 420, res: 0.12, env: 0, lfo: 0, key: 0.2 };
    s.layers.B.amp = env(0.6, 2.5, 0.8, 2.2);
    s.lfo[0].wave = 'sine'; s.lfo[0].rate = 0.14;
    s.lfo[1].wave = 'triangle'; s.lfo[1].rate = 0.08;
    s.fx.tapeOn = true; s.fx.tapeSat = 0.18;
    s.fx.ensOn = true; s.fx.ensRate = 0.35; s.fx.ensDepth = 0.28; s.fx.ensMix = 0.22;
    s.fx.dubOn = true; s.fx.dubFb = 0.32; s.fx.dubMix = 0.2;
    s.fx.shimmerOn = true; s.fx.shimmerLevel = 0.28; s.fx.reverbWet = 0.3; s.fx.reverbDecay = 4.2;
    s.formulaLab = { on: true, follow: 'A+B', mode: 'blend', voices: 6, bus: true, keys: 'abs', audition: 'Performance', wave: 'harmonic morph', inversion: 0.12, mix: 'both', volume: 0.24, dry: false, root: 48,
      rack: [{ id: 1, f: {{08-CS Velvet Brass}}, mode: 'generation', target: 0, dest: 'depth', depth: 0.9, cycle: 32, level: 0.72, coef: 0.6, pan: -0.22, direction: 'forward', on: true },
             { id: 2, f: {{Celestial Harmonic Halo}}, mode: 'generation', target: 0, dest: 'depth', depth: 0.85, cycle: 64, level: 0.65, coef: 0.55, pan: 0.25, direction: 'ping-pong', on: true }] };
  }),
  preset('West-Coast Vactrol Marimba', (s) => {
    s.category = 'Pluck'; s.polyphony = 6;
    s.layers.A.level = 0.82;
    s.layers.A.osc = [osc('triangle', 0, 0, 0, 0.85, 0.5), osc('sine', 1, 7, 3, 0.28, 0.5), osc('sine', 0, 0, 0, 0, 0.5)];
    s.layers.A.filter = { type: 'lowpass', cutoff: 440, res: 0.32, env: 0.6, lfo: 0, key: 0.65 };
    s.layers.A.amp = env(0.002, 0.28, 0, 0.35);
    s.layers.A.filt = env(0.001, 0.18, 0, 0.2);
    s.layers.B.enabled = true; s.layers.B.level = 0.55;
    s.layers.B.osc = [osc('sine', -1, 0, 0, 0.72, 0.5), osc('sine', 0, 0, 0, 0, 0.5), osc('sine', 0, 0, 0, 0, 0.5)];
    s.layers.B.filter = { type: 'lowpass', cutoff: 260, res: 0.1, env: 0.2, lfo: 0, key: 0.3, slope: 1 };
    s.layers.B.amp = env(0.004, 0.38, 0.15, 0.4);
    s.fx.tapeOn = true; s.fx.tapeSat = 0.14;
    s.fx.ppOn = true; s.fx.ppSync = '3/16'; s.fx.ppFb = 0.42; s.fx.ppMix = 0.26;
    s.fx.reverbWet = 0.22; s.fx.reverbDecay = 1.6;
    s.formulaLab = { on: true, follow: 'A', mode: 'blend', voices: 4, bus: true, keys: 'abs', audition: 'Performance', wave: 'formula only', inversion: 0, mix: 'lab', volume: 0.25, dry: false, root: 48,
      rack: [{ id: 1, f: {{Liquid Pluck}}, mode: 'generation', target: 0, dest: 'depth', depth: 1, cycle: 16, level: 0.78, coef: 0.68, pan: 0.12, direction: 'forward', on: true }] };
  }),
  preset('Sandworm Sub-Brass & Glass', (s) => {
    s.category = 'Bass'; s.polyphony = 4; s.unison = 2; s.detune = 12;
    s.layers.A.level = 0.84;
    s.layers.A.osc = [osc('saw', -1, 0, -9, 0.88, 0.5), osc('square', -1, 0, 9, 0.62, 0.5), osc('sine', 0, 0, 0, 0, 0.5)];
    s.layers.A.filter = { type: 'lowpass', cutoff: 380, res: 0.26, env: 0.35, lfo: 0, key: 0.25, slope: 1 };
    s.layers.A.amp = env(0.42, 1.5, 0.85, 1.8);
    s.layers.A.filt = env(0.5, 1.8, 0.5, 1.8);
    s.layers.B.enabled = true; s.layers.B.level = 0.45;
    s.layers.B.osc = [osc('saw', 0, 7, 4, 0.48, 0.5), osc('triangle', 1, 7, -4, 0.2, 0.5), osc('sine', 0, 0, 0, 0, 0.5)];
    s.layers.B.filter = { type: 'bandpass', cutoff: 1800, res: 0.35, env: 0.2, lfo: 0, key: 0.3 };
    s.layers.B.amp = env(0.55, 2, 0.7, 2.4);
    s.fx.drive = 0.24; s.fx.shimmerOn = true; s.fx.shimmerLevel = 0.32; s.fx.widthOn = true; s.fx.width = 1.35;
    s.fx.reverbWet = 0.28; s.fx.reverbDecay = 4.5;
    s.formulaLab = { on: true, follow: 'A', mode: 'blend', voices: 4, bus: true, keys: 'abs', audition: 'Performance', wave: 'harmonic morph', inversion: 0, mix: 'both', volume: 0.26, dry: false, root: 24,
      rack: [{ id: 1, f: {{Sandworm Sub-Brass}}, mode: 'generation', target: 0, dest: 'depth', depth: 1, cycle: 32, level: 0.8, coef: 0.75, pan: 0, direction: 'forward', on: true }] };
  })
