// node mouth_features.js : the didgeridoo's rhythmic mouth (trial 58), each behaviour checked
const D = require(require('path').join(__dirname, '../elements-dsp.js')), U = require('./breath_util.js');
let fails = 0; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fails++; };
const SR = 48000, code = (v, s, a) => v + 6 * (s || 0) + 24 * (a || 0);
function sim(params, events, secs) {
  const c = new D.RECore(SR, 0x5eed1234);
  c.setParams(Object.assign({ inst: 'didgeridoo', level: 0.5 }, D.INSTRUMENTS.didgeridoo.defaults, { excite: 'blow', vibrato: 0, mouth: 1, bpm: 120 }, params));
  const N = Math.round(secs * SR), L = new Float32Array(N), R = new Float32Array(N), q = events.map((e) => [Math.round(e[0] * SR)].concat(e.slice(1)));
  for (let f0 = 0; f0 < N; f0 += 128) {
    let pos = 0; const n = Math.min(128, N - f0);
    while (q.length) { const at = q[0][0] - f0; if (at >= n) break; const k = Math.max(pos, at); if (k > pos) { c.render(L.subarray(f0), R.subarray(f0), pos, k - pos); pos = k; }
      const e = q.shift(); if (e[1] === 'on') c.noteOn(e[2], e[3], e[4]); else if (e[1] === 'off') c.noteOff(e[2]); else if (e[1] === 'sync') c.mouthSync(e[2]); else if (e[1] === 'params') c.setParams(Object.assign({}, c.p, e[2])); }
    if (pos < n) { if (c.activeVoices() > 0) c.render(L.subarray(f0), R.subarray(f0), pos, n - pos); else c.idle(n - pos); }
  }
  return Float64Array.from(L);
}
const rmsAt = (x, t, w) => { let s = 0; const a = Math.round(t * SR), b = a + Math.round(w * SR); for (let i = a; i < b; i++) s += x[i] * x[i]; return Math.sqrt(s / (b - a)); };
// a step's tongue stop: the envelope's lowest point (8 ms RMS) in the 70 ms after the step, against the level later in the step
const envMin = (x, a, b) => { let m = 9; for (let t = a; t < b; t += 0.0025) m = Math.min(m, rmsAt(x, t, 0.008)); return m; };
const dipAt = (x, t, step) => envMin(x, t, t + Math.min(0.07, step * 0.45)) / rmsAt(x, t + step * 0.5, step * 0.4);
// every step on the grid t0 + k * step dips; half a step off the grid does not
function onGrid(x, t0, step, from, to) { const on = [], off = []; for (let t = t0; t < to - step; t += step) if (t >= from) { on.push(dipAt(x, t, step)); off.push(envMin(x, t + step / 2, t + step / 2 + Math.min(0.07, step * 0.45)) / rmsAt(x, t + step * 0.5, step * 0.4)); } return { on, off, ok: on.length >= 4 && Math.max(...on) < 0.7 && Math.min(...off) > 0.74 }; }
const fmt = (r) => `dip ${Math.max(...r.on).toFixed(2)} at worst on the grid, ${Math.min(...r.off).toFixed(2)} off it`;
const pat = (arr) => Array.from({ length: 16 }, (_, i) => arr[i % arr.length]);

// 1. tongue stops on every 8th at 120 BPM: dips every 0.25 s, the first at the note (no SEQ clock)
{ const x = sim({ mPat: pat([code(0, 0, 1)]), mDiv: 2, mLen: 16 }, [[0.1, 'on', 'a', 36, 100]], 3.2);
  const r = onGrid(x, 0.1, 0.25, 0.6, 3.1); ok(r.ok, `tongue stops every 8th from the note: ${fmt(r)}`); }

// 2. vowels per step: oo / ee on alternate 8ths -> the 1.8-2.6 kHz band rises and falls with the steps
{ const x = sim({ mPat: pat([code(1), code(5)]), mDiv: 2, mLen: 16 }, [[0.1, 'on', 'a', 36, 100]], 3);
  const band = (t) => { const seg = x.subarray(Math.round(t * SR) - 8192, Math.round(t * SR)); const h = U.harm(Float64Array.from(seg).concat ? Array.from(seg) : seg, SR, 65.406, 40); return h; };
  const bandAt = (t) => { const W = 4096, s = Math.round(t * SR); let e1 = 0, e2 = 0; for (const [f, acc] of [[2200, 1], [500, 2]]) { const w = 2 * Math.PI * f / SR; let re = 0, im = 0; for (let i = 0; i < W; i++) { const hh = 0.5 - 0.5 * Math.cos(2 * Math.PI * i / W); re += hh * x[s + i] * Math.cos(w * i); im += hh * x[s + i] * Math.sin(w * i); } if (acc === 1) e1 = Math.hypot(re, im); else e2 = Math.hypot(re, im); } return 20 * Math.log10(e1 / e2); };
  const oo = [], ee = []; for (let k = 4; k < 10; k++) (k % 2 ? ee : oo).push(bandAt(0.1 + k * 0.25 + 0.06));
  const mo = oo.reduce((a, b) => a + b) / oo.length, me = ee.reduce((a, b) => a + b) / ee.length;
  ok(me > mo + 8, `vowels per step: 2.2 kHz over 500 Hz on OO steps ${mo.toFixed(1)} dB, on EE steps ${me.toFixed(1)} dB`); }

// 3. the SEQ clock: a sync at 0.73 s saying 'beat 2' puts the steps on that grid (dips at 0.73 + k x 0.25)
{ const x = sim({ mPat: pat([code(0, 0, 1)]), mDiv: 2, mLen: 16 }, [[0.1, 'on', 'a', 36, 100], [0.73, 'sync', 2]], 3.2);
  const r = onGrid(x, 0.73, 0.25, 1.0, 3.1); ok(r.ok, `synced: the steps move to the SEQ's grid: ${fmt(r)}`);
  // a later note keeps the SEQ's grid (synced within 2 s), not its own
  const y = sim({ mPat: pat([code(0, 0, 1)]), mDiv: 2, mLen: 16 }, [[0.05, 'sync', 0], [0.6, 'sync', 2], [0.61, 'on', 'a', 36, 100]], 3);
  const r2 = onGrid(y, 0.6, 0.25, 1.0, 2.9); ok(r2.ok, `a note after a sync keeps the SEQ grid, not its own start: ${fmt(r2)}`); }

// 4. bark: the yelp (2.38x the drone, between its harmonics) swells on its steps
{ const f = 440 * Math.pow(2, (36 - 69) / 12), at = (x, t) => { const W = 2048, s = Math.round(t * SR), w = 2 * Math.PI * 2.38 * f / SR; let re = 0, im = 0; for (let i = 0; i < W; i++) { re += x[s + i] * Math.cos(w * i); im += x[s + i] * Math.sin(w * i); } return Math.hypot(re, im); };
  const x = sim({ mPat: pat([code(0, 3), 0, 0, 0]), mDiv: 2, mLen: 16 }, [[0.1, 'on', 'a', 36, 100]], 3);
  const on = [], off = []; for (let k = 4; k < 11; k++) (k % 4 === 0 ? on : off).push(at(x, 0.1 + k * 0.25 + 0.01));
  ok(Math.min(...on) > 1.5 * Math.max(...off), `bark: 2.38x the drone on bark steps ${on.map((v) => v.toFixed(0)).join('/')} vs others max ${Math.max(...off).toFixed(0)}`); }

// 5. MOUTH off: the pattern does nothing (same samples as no pattern at all)
{ const a = sim({ mouth: 0, mPat: pat([code(5, 3, 1)]) }, [[0.1, 'on', 'a', 36, 100]], 1.5), b = sim({ mouth: 0 }, [[0.1, 'on', 'a', 36, 100]], 1.5);
  ok(a.every((v, i) => v === b[i]), 'MOUTH off: identical to no pattern'); }

// 6. LEN and tempo: a 3-step pattern of one stop at 90 BPM 16ths repeats every 3 x (60/90/4) s
{ const x = sim({ mPat: [code(0, 0, 1), 0, 0].concat(Array(13).fill(0)), mDiv: 4, mLen: 3, bpm: 90 }, [[0.1, 'on', 'a', 36, 100]], 3);
  const want = 3 * 60 / 90 / 4, r = onGrid(x, 0.1, want, 0.6, 2.9); ok(r.ok, `LEN 3 at 90 BPM 16ths: a stop every ${want.toFixed(3)} s: ${fmt(r)}`); }
console.log(fails ? fails + ' FAILED' : 'all passed');
