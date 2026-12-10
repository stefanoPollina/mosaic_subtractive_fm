// node features_ba.js : the breath cores' behaviours, each checked
const D = require(require('path').join(__dirname, '../elements-dsp.js')), A = require('./breath_util.js'), H = require('./breath_util.js').harm;
let fails = 0; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fails++; };
function sim(inst, params, events, secs, sr, probe) {
  if (params.vibrato === undefined) params = Object.assign({ vibrato: 0 }, params);
  sr = sr || 48000; const c = new D.RECore(sr, 0x5eed1234); c.setParams(Object.assign({ inst, level: 0.5 }, D.INSTRUMENTS[inst].defaults, params));
  const N = Math.round(secs * sr), L = new Float32Array(N), R = new Float32Array(N), q = events.map((e) => [Math.round(e[0] * sr)].concat(e.slice(1))), trace = [];
  for (let f0 = 0; f0 < N; f0 += 128) {
    let pos = 0; const n = Math.min(128, N - f0);
    while (q.length) { const at = q[0][0] - f0; if (at >= n) break; const k = Math.max(pos, at); if (k > pos) { c.render(L.subarray(f0), R.subarray(f0), pos, k - pos); pos = k; }
      const e = q.shift(); if (e[1] === 'on') c.noteOn(e[2], e[3], e[4]); else if (e[1] === 'off') c.noteOff(e[2]); else if (e[1] === 'expr') c.setExpr(e[2]); else if (e[1] === 'params') c.setParams(Object.assign({}, c.p, e[2])); else if (e[1] === 'sus') c.sustain(e[2]); }
    if (pos < n && c.activeVoices() > 0) c.render(L.subarray(f0), R.subarray(f0), pos, n - pos);
    if (probe) { const v = c.voices.find((x) => x.ba && x.active); trace.push(probe(v, c, f0 / sr)); }
  }
  return { L: Float64Array.from(L), trace, c };
}
const cents = (a, b) => 1200 * Math.log2(a / b);
const fAt = (x, sr, t, f) => A.pitch2(x.subarray(0, Math.round(t * sr)), sr, f);
const hz = (inst, note, reg) => { const I = D.INSTRUMENTS[inst]; const f = 440 * Math.pow(2, (note + I.transpose - 69) / 12) / I.ba.keyReg; return I.ba.kind === 'air' ? f * reg : f * (2 * reg - 1); };

// 1. overblowing with hysteresis: breath (aftertouch) up past the threshold and back: up at a higher breath than down, one jump each way
{ const ev = [[0.01, 'on', 'a', 60, 60]]; for (let k = 0; k <= 80; k++) ev.push([0.2 + k * 0.025, 'expr', { press: Math.min(1, k / 40) * 1.25 > 1.25 ? 1.25 : (k <= 40 ? k / 40 : (80 - k) / 40) }]);
  const r = sim('naf', { excite: 'blow', force: 0.2, pressDepth: 1.3 }, ev, 2.4, 48000, (v) => v ? [v.reg, v.B] : [0, 0]);
  let jumps = 0, upB = 0, downB = 0; for (let i = 1; i < r.trace.length; i++) { if (r.trace[i - 1][0] && r.trace[i][0] !== r.trace[i - 1][0]) { jumps++; if (r.trace[i][0] > r.trace[i - 1][0]) upB = r.trace[i][1]; else downB = r.trace[i][1]; } }
  ok(jumps === 2 && upB > downB + 0.1, `NAF overblows once and returns once (jumps ${jumps}; up at breath ${upB.toFixed(2)}, down at ${downB.toFixed(2)})`);
  const f2 = A.pitch2(r.L.subarray(0, Math.round(1.25 * 48000)), 48000, hz('naf', 60, 2)); ok(Math.abs(cents(f2, hz('naf', 60, 2))) < 5, `overblown octave in tune (${cents(f2, hz('naf', 60, 2)).toFixed(1)} c)`); }

// 2. the fujara's rozfuk: CASCADE starts high and steps down the harmonics to the breath's register, never back up
{ const r = sim('fujara', { excite: 'cascade', rate: 0.3 }, [[0.01, 'on', 'a', 43, 100]], 2, 48000, (v) => (v ? v.reg : 0));
  const regs = r.trace.filter((x) => x > 0); let mono = true; for (let i = 1; i < regs.length; i++) if (regs[i] > regs[i - 1] && i > 20) mono = false;
  const steps = new Set(regs.slice(20)).size; ok(Math.max(...regs) >= 7 && regs[regs.length - 1] === 4 && mono && steps >= 3, `fujara cascade: top ${Math.max(...regs)}, ends at ${regs[regs.length - 1]}, ${steps} registers on the way down, monotone ${mono}`); }

// 3. fujara: the breath picks the harmonic (wheel), keeping the bore
{ for (const [p, want] of [[0.15, 2], [0.45, 4], [0.95, 6]]) { const r = sim('fujara', { excite: 'blow', force: 0 }, [[0, 'expr', { press: p }], [0.01, 'on', 'a', 43, 100]], 1.2, 48000, (v) => (v ? v.reg : 0));
  const reg = r.trace[r.trace.length - 1], f = A.pitch2(r.L, 48000, hz('fujara', 43, reg)); ok(reg === want && Math.abs(cents(f, hz('fujara', 43, reg))) < 3, `fujara breath ${p}: harmonic ${reg} (want ${want}), ${cents(f, hz('fujara', 43, reg)).toFixed(1)} c`); } }

// 4. SNAP: keys off the scale go to the nearest hole; bend +1 = one hole up (half-hole on the way)
{ const r = sim('naf', { excite: 'blow', snap: 1, tonic: 9 }, [[0.01, 'on', 'a', 62, 100]], 1, 48000);   // D (rel 5 above A) is in the scale: stays
  const f = A.pitch2(r.L, 48000, hz('naf', 62, 1)); ok(Math.abs(cents(f, hz('naf', 62, 1))) < 2, `snap: D in A minor pentatonic stays (${cents(f, hz('naf', 62, 1)).toFixed(1)} c)`);
  const r2 = sim('naf', { excite: 'blow', snap: 1, tonic: 9 }, [[0.01, 'on', 'a', 63, 100]], 1, 48000);   // D# -> D (tie to the lower)
  const f2 = A.pitch2(r2.L, 48000, hz('naf', 62, 1)); ok(Math.abs(cents(f2, hz('naf', 62, 1))) < 2, `snap: D# goes to D (${cents(f2, hz('naf', 62, 1)).toFixed(1)} c)`);
  const r3 = sim('naf', { excite: 'blow', snap: 1, tonic: 9 }, [[0, 'expr', { bend: 1 }], [0.01, 'on', 'a', 62, 100]], 1, 48000);   // bend +1: D -> E
  const f3 = A.pitch2(r3.L, 48000, hz('naf', 64, 1)); ok(Math.abs(cents(f3, hz('naf', 64, 1))) < 3, `snap: bend +1 reaches the next hole, E (${cents(f3, hz('naf', 64, 1)).toFixed(1)} c)`);
  const r4 = sim('naf', { excite: 'blow', snap: 1, tonic: 9 }, [[0, 'expr', { bend: 0.5 }], [0.01, 'on', 'a', 62, 100]], 1, 48000);   // half-hole: D + 1 semitone
  const f4 = A.pitch2(r4.L, 48000, hz('naf', 63, 1)); ok(Math.abs(cents(f4, hz('naf', 63, 1))) < 3, `snap: half-hole (bend 0.5) sits between, D# (${cents(f4, hz('naf', 63, 1)).toFixed(1)} c)`); }

// 5. shakuhachi meri: bend down lowers (2 semitones at full) and darkens
{ const a = sim('shakuhachi', { excite: 'blow' }, [[0.01, 'on', 'a', 62, 100]], 1.2), b = sim('shakuhachi', { excite: 'blow' }, [[0, 'expr', { bend: -1 }], [0.01, 'on', 'a', 62, 100]], 1.2);
  const fb = A.pitch2(b.L, 48000, hz('shakuhachi', 60, 1)); const ha = H(a.L, 48000, hz('shakuhachi', 62, 1), 4).map(Number), hb = H(b.L, 48000, fb, 4).map(Number);
  ok(Math.abs(cents(fb, hz('shakuhachi', 60, 1))) < 3 && (hb[2] - hb[0]) < (ha[2] - ha[0]), `meri: -2 semitones (${cents(fb, hz('shakuhachi', 60, 1)).toFixed(1)} c), 3rd harmonic vs 1st ${ha[2] - ha[0]} -> ${hb[2] - hb[0]} dB`); }

// 6. legato: a second key glides without a new attack; letting it go falls back to the first
{ const r = sim('naf', { excite: 'blow' }, [[0.01, 'on', 'a', 60, 100], [0.6, 'on', 'b', 64, 100], [1.2, 'off', 'b']], 1.8, 48000, (v) => (v ? [v.semi, v.gT] : [0, 0]));
  const atB = r.trace[Math.round(0.9 * 48000 / 128)], atA = r.trace[r.trace.length - 1];
  ok(Math.abs(atB[0] - (64 + 12)) < 0.01 && Math.abs(atA[0] - (60 + 12)) < 0.01 && atA[1] > 1.5 * 48000, `legato: slur to E then back to C on release, one breath (no re-tongue)`); }

// 7. sample rates: in tune at 44.1 and 96 kHz
for (const sr of [44100, 96000]) for (const inst of ['naf', 'didgeridoo']) { const note = inst === 'naf' ? 67 : 38; const r = sim(inst, { excite: 'blow' }, [[0.01, 'on', 'a', note, 100]], 1.5, sr);
  const f = A.pitch2(r.L, sr, hz(inst, note, 1)); ok(Math.abs(cents(f, hz(inst, note, 1))) < 2, `${inst} at ${sr}: ${cents(f, hz(inst, note, 1)).toFixed(2)} c`); }

// 8. release: the voice ends, no denormals left in its state, buffers clean for the next note
{ const r = sim('didgeridoo', { excite: 'pulse' }, [[0.01, 'on', 'a', 36, 100], [1, 'off', 'a']], 4);
  const v = r.c.voices.find((x) => x.ba); let sub = 0; for (const k of Object.keys(v)) { const x = v[k]; if (typeof x === 'number' && x !== 0 && Math.abs(x) < 2.2250738585072014e-308) sub++; }
  ok(!v.active && sub === 0 && r.c.activeVoices() === 0, `release: voice off (${!v.active}), subnormal states ${sub}`);
  let tail = 0; for (let i = r.L.length - 4800; i < r.L.length; i++) tail = Math.max(tail, Math.abs(r.L[i])); ok(tail === 0, 'silent after the release'); }

// 9. gestures: SWELL rises, SIGH falls, PULSE pulses (didgeridoo: circular breathing)
{ const env = (x, a, b) => { let t = 0; for (let i = Math.round(a * 48000); i < Math.round(b * 48000); i++) t += x[i] * x[i]; return Math.sqrt(t / ((b - a) * 48000)); };
  const sw = sim('naf', { excite: 'swell', rate: 0.33 }, [[0.01, 'on', 'a', 60, 100]], 2.2).L; ok(env(sw, 0.3, 0.5) < 0.7 * env(sw, 1.8, 2.0), `swell: ${env(sw, 0.3, 0.5).toFixed(3)} -> ${env(sw, 1.8, 2.0).toFixed(3)}`);
  const si = sim('naf', { excite: 'sigh', rate: 0.5 }, [[0.01, 'on', 'a', 60, 100]], 2.2).L; ok(env(si, 0.1, 0.3) > 1.3 * env(si, 1.8, 2.0), `sigh: ${env(si, 0.1, 0.3).toFixed(3)} -> ${env(si, 1.8, 2.0).toFixed(3)}`);
  const pu = sim('didgeridoo', { excite: 'pulse', rate: 0.33 }, [[0.01, 'on', 'a', 36, 100]], 3).L; const w = []; for (let t = 1; t < 2.9; t += 0.05) w.push(env(pu, t, t + 0.05));
  ok(Math.max(...w) > 1.15 * Math.min(...w), `pulse: envelope swings ${Math.min(...w).toFixed(3)}..${Math.max(...w).toFixed(3)}`); }

// 10. didgeridoo: VOWEL moves the formants (spectral centroid rises from u to i); GROWL adds a voice a fifth up (sidebands)
{ const band = (x) => { const h = H(x, 48000, hz('didgeridoo', 36, 1), 40).map(Number); return Math.max(...h.slice(27, 36)) - Math.max(...h.slice(10, 16)); };   // the 1.8-2.4 kHz band over the 0.7-1 kHz one
  const u = band(sim('didgeridoo', { excite: 'blow', vowel: 0 }, [[0.01, 'on', 'a', 36, 100]], 1.2).L), i = band(sim('didgeridoo', { excite: 'blow', vowel: 1 }, [[0.01, 'on', 'a', 36, 100]], 1.2).L);
  ok(i > u + 12, `vowel: 2 kHz band against the 850 Hz band: u ${u} dB -> i ${i} dB`);
  const g0 = H(sim('didgeridoo', { excite: 'blow', growl: 0 }, [[0.01, 'on', 'a', 36, 100]], 1.2).L, 48000, hz('didgeridoo', 36, 1) / 2, 6).map(Number);
  const g1 = H(sim('didgeridoo', { excite: 'blow', growl: 0.8 }, [[0.01, 'on', 'a', 36, 100]], 1.2).L, 48000, hz('didgeridoo', 36, 1) / 2, 6).map(Number);
  ok(g1[2] > g0[2] + 10, `growl: the voice at 1.5x the drone: ${g0[2]} -> ${g1[2]} dB`); }

// 11. didgeridoo toot: hard breath overblows to the next bore resonance (3x for this bore), and back with hysteresis
{ const r = sim('didgeridoo', { excite: 'blow', force: 0.3 }, [[0, 'expr', { press: 1 }], [0.01, 'on', 'a', 36, 100]], 1.2, 48000, (v) => (v ? v.reg : 0));
  const f = A.pitch2(r.L, 48000, hz('didgeridoo', 36, 2)); ok(r.trace[r.trace.length - 1] === 2 && Math.abs(cents(f, hz('didgeridoo', 36, 2))) < 15, `toot: register ${r.trace[r.trace.length - 1]}, ${cents(f, hz('didgeridoo', 36, 2)).toFixed(1)} c from 3x the drone`); }

// 12. the struck instruments ignore breath gestures safely (mapped to their own)
{ const r = sim('bowl', { excite: 'swell' }, [[0.01, 'on', 'a', 48, 100], [1, 'off', 'a']], 1.5); let pk = 0; for (const x of r.L) pk = Math.max(pk, Math.abs(x)); ok(pk > 0.05 && r.c.p.excite === 'rub', `bowl with SWELL plays RUB (peak ${pk.toFixed(3)})`); }

// 13. choke and panic
{ const r = sim('naf', { excite: 'blow' }, [[0.01, 'on', 'a', 60, 100]], 1); r.c.choke(); const L = new Float32Array(24000), R = new Float32Array(24000); r.c.render(L, R, 0, 24000); ok(r.c.activeVoices() === 0, 'choke silences a breath voice'); }
console.log(fails ? fails + ' FAILED' : 'all passed');
