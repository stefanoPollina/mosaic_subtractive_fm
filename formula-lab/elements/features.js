// node features.js : each new control measured on the sound it makes
const { RECore } = require('./elements-dsp.js'); const SR = 48000;
const peak = (x) => { let m = 0; for (let i = 0; i < x.length; i++) { const a = x[i] < 0 ? -x[i] : x[i]; if (a > m) m = a; } return m; };
const base = { inst: 'bowl', excite: 'strike', mallet: 'auto', force: 0.5, rate: 0.5, octave: 0, size: 0.5, material: 0.6, decay: 0.5, position: 0.5, damp: 0, beat: 0.5, water: 0, level: 0.5, voices: 6 };
function run(p, secs, script) {   // script(t, core) called every 128 frames
  const c = new RECore(SR, 0x5eed1234); c.setParams(Object.assign({}, base, p)); const N = Math.round(secs * SR), L = new Float32Array(N), R = new Float32Array(N);
  for (let f = 0; f < N; f += 128) { if (script) script(f / SR, c); c.render(L, R, f, Math.min(128, N - f)); } return L;
}
const at = (t0) => { let done = false; return (t, fn) => { if (!done && t >= t0) { done = true; fn(); } }; };
function pitch(x, t0, t1, lo = 40, hi = 4000) { const a = x.subarray(Math.round(t0 * SR), Math.round(t1 * SR)); let best = 0, bf = 0;
  for (let f = lo; f < hi; f *= 1.0015) { let re = 0, im = 0; const w = 2 * Math.PI * f / SR; for (let i = 0; i < a.length; i += 2) { re += a[i] * Math.cos(w * i); im += a[i] * Math.sin(w * i); } const m = re * re + im * im; if (m > best) { best = m; bf = f; } } return bf; }
function env(x, win = 480) { const e = []; for (let i = 0; i + win <= x.length; i += win) { let s = 0; for (let j = i; j < i + win; j++) s += x[j] * x[j]; e.push(Math.sqrt(s / win)); } return e; }
function ring(x) { const e = env(x, 2400), mx = Math.max(...e), im = e.indexOf(mx); for (let i = im; i < e.length; i++) if (e[i] < mx * 0.01) return (i - im) * 0.05; return x.length / SR; }
function bright(x, t0 = 0, t1 = 0.5) { let d = 0, e = 0; for (let i = Math.round(t0 * SR) + 1; i < Math.round(t1 * SR); i++) { d += (x[i] - x[i - 1]) ** 2; e += x[i] ** 2; } return Math.sqrt(d / e); }
function onsets(x, thr) { const out = []; let last = -1e9; for (let i = 1; i < x.length; i++) { const a = Math.abs(x[i]); if (a > thr && i - last > 240) { out.push(i / SR); last = i; } } return out; }
const ok = (c) => (c ? 'PASS' : 'FAIL'); const f2 = (v) => v.toFixed(2);
const on = (n = 36, v = 100) => (t, c) => { if (t === 0) c.noteOn('a', n, v); };
// 1. ocean drum vs rainstick
for (const inst of ['oceandrum', 'rainstick']) {
  const x = run({ inst }, 4, on()); const e = env(x, 240).filter((v) => v > 1e-4); const mean = e.reduce((a, b) => a + b) / e.length; const sd = Math.sqrt(e.reduce((a, b) => a + (b - mean) ** 2, 0) / e.length);
  let zc = 0; for (let i = 1; i < x.length; i++) if ((x[i] > 0) !== (x[i - 1] > 0)) zc++;
  console.log(`   ${inst.padEnd(10)} grain (5 ms loudness wobble) ${f2(sd / mean)}  zero-crossings/s ${Math.round(zc / 4)}  ticks/s over -20 dB ${Math.round(onsets(x, peak(x) * 0.1).length / 4)}`);
}
// 2. octave
const p0 = pitch(run({ inst: 'tingsha' }, 1.5, on()), 0.2, 1.2, 100, 6000), pm = pitch(run({ inst: 'tingsha', octave: -2 }, 1.5, on()), 0.2, 1.2, 40, 6000);
console.log(ok(Math.abs(p0 / pm - 4) < 0.1), 'OCTAVE -2 on the tingsha: loudest partial', f2(p0), 'Hz ->', f2(pm), 'Hz (x' + f2(p0 / pm) + ')');
// 3. live: SIZE moved while the bowl rings
const g = at(1); const xs = run({}, 2.2, (t, c) => { on()(t, c); g(t, () => c.setParams({ size: 0.25 })); });
const b1 = pitch(xs, 0.2, 0.95, 100, 1000), b2 = pitch(xs, 1.2, 2.1, 100, 1000);
console.log(ok(b2 / b1 > 1.3), 'SIZE moved while ringing: the ringing note goes', f2(b1), '->', f2(b2), 'Hz');
// 4. damp
const offAt = (t0) => (t, c) => { if (t === 0) c.noteOn('a', 36, 100); if (Math.abs(t - t0) < 1e-9 || (t >= t0 && t < t0 + 128 / SR)) c.noteOff('a'); };
const r0 = ring(run({ damp: 0 }, 8, offAt(0.5))), r1 = ring(run({ damp: 1 }, 8, offAt(0.5)));
console.log(ok(r1 < r0 / 3), 'DAMP 0 -> 1 (released at 0.5 s): rings', f2(r0), 's ->', f2(r1), 's');
// 5. BEAT and 9. FLAM: see beat_flam.js (the fundamental's own beating; the 1 ms loudness)
// 6. water: pitch moves
const xw = run({ water: 1 }, 3, on()); const ps = [0.3, 0.8, 1.3, 1.8, 2.3].map((t) => pitch(xw, t, t + 0.4, 200, 320));
console.log(ok(Math.max(...ps) / Math.min(...ps) > 1.01), 'WATER 1: the bowl\'s pitch moves', ps.map((v) => v.toFixed(1)).join(' / '), 'Hz');
// 7. position: drum centre vs edge
const pc = bright(run({ inst: 'framedrum', position: 0 }, 1, on())), pe = bright(run({ inst: 'framedrum', position: 1 }, 1, on()));
console.log(ok(pe > pc * 1.1), 'POSITION centre -> edge (frame drum): brightness', f2(pc), '->', f2(pe));
// 8. roll rate
const hold = (secs) => (t, c) => { if (t === 0) c.noteOn('a', 36, 100); if (t >= secs && t < secs + 128 / SR) c.noteOff('a'); };
const rollHits = (rate) => { const x = run({ inst: 'framedrum', excite: 'roll', rate, decay: 0.1 }, 2.2, hold(2)); return onsets(x, peak(x) * 0.3).length / 2; };
const h0 = rollHits(0), h1 = rollHits(1);
console.log(ok(h0 > 2 && h1 > h0 * 3), 'ROLL rate 0 -> 1 (frame drum): hits per second', f2(h0), '->', f2(h1));
// 10. mallet
const mf = bright(run({ mallet: 'felt' }, 1, on()), 0, 0.1), mw = bright(run({ mallet: 'wood' }, 1, on()), 0, 0.1);
console.log(ok(mw > mf * 1.2), 'MALLET felt -> wood (bowl attack): brightness', f2(mf), '->', f2(mw));
// 11. scrape: grains, louder on the stroke
const xsc = run({ inst: 'gong', excite: 'scrape' }, 3, hold(2.8)); const e2 = env(xsc.subarray(SR, SR * 2.8), 480); const mx = Math.max(...e2), mn = Math.min(...e2);
console.log(ok(mx / mn > 1.3), 'SCRAPE (gong): strokes make the level move', f2(mn), '..', f2(mx));
