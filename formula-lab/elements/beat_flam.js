const { RECore } = require('./elements-dsp.js'); const SR = 48000;
const base = { inst: 'bowl', excite: 'strike', mallet: 'auto', force: 0.5, rate: 0.5, octave: 0, size: 0.5, material: 0.6, decay: 0.5, position: 0.5, damp: 0, beat: 0.5, water: 0, level: 0.5, voices: 6 };
function run(p, secs) { const c = new RECore(SR, 0x5eed1234); c.setParams(Object.assign({}, base, p)); const N = Math.round(secs * SR), L = new Float32Array(N), R = new Float32Array(N); c.noteOn('a', 36, 100); for (let f = 0; f < N; f += 128) c.render(L, R, f, Math.min(128, N - f)); return L; }
// BEAT: the fundamental's own envelope (band around 261 Hz by demodulation), then its wobble rate
function fundWobble(x) {
  const f = 261.6, w = 2 * Math.PI * f / SR, hop = 480, e = [];
  for (let i = SR * 0.3; i + 4800 <= SR * 7.8; i += hop) { let re = 0, im = 0; for (let j = 0; j < 4800; j++) { re += x[i + j] * Math.cos(w * (i + j)); im += x[i + j] * Math.sin(w * (i + j)); } e.push(Math.log(Math.hypot(re, im) + 1e-12)); }
  const n = e.length, mx = (n - 1) / 2, my = e.reduce((a, b) => a + b) / n; let sxy = 0, sxx = 0; e.forEach((v, i) => { sxy += (i - mx) * (v - my); sxx += (i - mx) ** 2; }); const b = sxy / sxx; const d = e.map((v, i) => v - my - b * (i - mx));
  let best = 0, bf = 0; for (let fr = 0.2; fr < 6; fr += 0.01) { let re = 0, im = 0; d.forEach((v, i) => { const a = 2 * Math.PI * fr * i * hop / SR; re += v * Math.cos(a); im += v * Math.sin(a); }); const m = re * re + im * im; if (m > best) { best = m; bf = fr; } }
  return bf; }
for (const beat of [0, 0.25, 0.5, 1]) console.log('BEAT', beat, '-> the fundamental beats', fundWobble(run({ beat }, 8)).toFixed(2), 'times a second (expected', (0.9 * (beat <= 0.5 ? beat * 2 : 1 + (beat - 0.5) * 6) * 0.8).toFixed(2) + ')');
// FLAM: 1 ms loudness, where it jumps
const x = run({ inst: 'framedrum', excite: 'flam', decay: 0.05 }, 0.12); const e = []; for (let i = 0; i + 48 <= x.length; i += 48) { let s = 0; for (let j = i; j < i + 48; j++) s += x[j] * x[j]; e.push(Math.sqrt(s / 48)); }
const jumps = []; for (let i = 3; i < e.length; i++) if (e[i] > 1.8 * Math.max(e[i - 3], 1e-6) && e[i] > 0.02) { jumps.push(i); i += 8; }
console.log('FLAM: loudness jumps at', jumps.map((i) => i + ' ms').join(', '), '| loudest 1 ms at', e.indexOf(Math.max(...e)), 'ms');
