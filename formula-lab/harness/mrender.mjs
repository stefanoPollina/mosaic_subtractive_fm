// Mosaic bit-identical render harness.
// usage: node mrender.mjs <index.html> <states.json> <out.json> [from] [to]
// Renders Mosaic's own MosaicProcessor (decoded from WORKLET_SOURCE) offline for every captured preset state,
// with a fixed note script on Layer A and B and seeded randomness, and records a sha1 of every output sample.
import fs from 'fs'; import crypto from 'crypto';
const [,, htmlPath, statesPath, outPath, fromS, toS] = process.argv;
const html = fs.readFileSync(htmlPath, 'utf8');
const i = html.indexOf('WORKLET_SOURCE'), q = html.indexOf('"', html.indexOf('=', i));
let src = null; { let j = q + 1, esc = false; for (; j < html.length; j++) { const c = html[j]; if (esc) { esc = false; continue } if (c === '\\') { esc = true; continue } if (c === '"') break } src = JSON.parse(html.slice(q, j + 1)) }
const SR = 48000, BLOCK = 128, SECS = +(process.env.SECS || 2.5), N = Math.round(SR * SECS / BLOCK) * BLOCK;
let seed = 1; const rnd = () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296 };  // mulberry32: same generator and seed as the plugin's parity suite
Math.random = rnd;
const procs = {}; const G = { sampleRate: SR, currentTime: 0, currentFrame: 0 };
class AWP { constructor() { this.port = { postMessage() {}, onmessage: null } } }
const f = new Function('AudioWorkletProcessor', 'registerProcessor', 'sampleRate', 'G', `with(G){${src}}`);
f(AWP, (n, c) => procs[n] = c, SR, G);
const Proc = procs['mosaic-voice'];
const states = JSON.parse(fs.readFileSync(statesPath, 'utf8'));
const from = +(fromS || 0), to = Math.min(states.length, +(toS || states.length));
const script = [[0, 'on', 'a1', 48, 100, 'A'], [0, 'on', 'b1', 55, 90, 'B'], [0.35, 'on', 'a2', 60, 110, 'A'], [0.7, 'on', 'b2', 67, 80, 'B'], [1.1, 'off', 'a1'], [1.2, 'off', 'a2'], [1.3, 'off', 'b1'], [1.45, 'off', 'b2'], [1.6, 'on', 'a3', 72, 127, 'A'], [1.9, 'off', 'a3']];
const res = [];
for (let k = from; k < to; k++) {
  const S = states[k]; seed = 1; G.currentTime = 0; G.currentFrame = 0;
  const t0 = Date.now(); let p, err = null;
  const L = new Float32Array(N), R = new Float32Array(N);
  try {
    p = new Proc(); const send = m => p.port.onmessage ? p.port.onmessage({ data: m }) : p.onMessage(m);
    send({ type: 'state', state: S.state });
    let ev = 0;
    for (let n = 0; n < N; n += BLOCK) {
      G.currentFrame = n; G.currentTime = n / SR;
      while (ev < script.length && script[ev][0] <= G.currentTime + BLOCK / SR) { const e = script[ev++]; send(e[1] === 'on' ? { type: 'on', id: e[2], note: e[3], vel: e[4], layer: e[5], glide: 0, legato: false, time: e[0] } : { type: 'off', id: e[2], time: e[0] }) }
      const l = new Float32Array(BLOCK), r = new Float32Array(BLOCK); p.process([], [[l, r]], {});
      L.set(l, n); R.set(r, n);
    }
  } catch (e) { err = String(e).slice(0, 160) }
  let nan = 0, pk = 0; for (let n = 0; n < N; n++) { const a = L[n], b = R[n]; if (!Number.isFinite(a) || !Number.isFinite(b)) nan++; else pk = Math.max(pk, Math.abs(a), Math.abs(b)) }
  const h = crypto.createHash('sha1').update(Buffer.from(L.buffer)).update(Buffer.from(R.buffer)).digest('hex');
  res.push({ i: S.i, name: S.name, hash: h, peak: +pk.toFixed(4), nan, ms: Date.now() - t0, err });
}
fs.writeFileSync(outPath, JSON.stringify(res));
const silent = res.filter(r => r.peak === 0).length;
console.log(`rendered ${res.length} presets, errors ${res.filter(r => r.err).length}, silent ${silent}, NaN ${res.filter(r => r.nan).length}, ${res.reduce((a, r) => a + r.ms, 0) / 1000}s`);
