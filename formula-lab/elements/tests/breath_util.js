// analysis helpers for the breath tests: precise pitch (phase of the fundamental), RMS, harmonic levels
function pitch2(x, sr, f0) {
  const W = 4096, w = 2 * Math.PI * f0 / sr;
  const ph = (s) => { let re = 0, im = 0; for (let i = 0; i < W; i++) { const h = 0.5 - 0.5 * Math.cos(2 * Math.PI * i / W); re += h * x[s + i] * Math.cos(w * (s + i)); im -= h * x[s + i] * Math.sin(w * (s + i)); } return Math.atan2(im, re); };
  const s1 = x.length - Math.round(0.6 * sr), dt = Math.round(0.02 * sr) ;
  // short step first (no wrap), then refine
  let d = ph(s1 + dt) - ph(s1); d = ((d + 3 * Math.PI) % (2 * Math.PI)) - Math.PI; let f = f0 + d / (2 * Math.PI * dt / sr);
  return f;
}
const rms = (x) => { let t = 0; const s = x.length - 24000; for (let i = s; i < x.length; i++) t += x[i] * x[i]; return Math.sqrt(t / (x.length - s)); };
// harmonic levels (dB) of the last 0.5 s at k * f, k = 1..K
function harm(x, sr, f, K) {
  const W = Math.round(0.5 * sr), s = x.length - W, out = [];
  for (let k = 1; k <= K; k++) { const w = 2 * Math.PI * k * f / sr; let re = 0, im = 0; for (let i = 0; i < W; i++) { const h = 0.5 - 0.5 * Math.cos(2 * Math.PI * i / W); re += h * x[s + i] * Math.cos(w * i); im += h * x[s + i] * Math.sin(w * i); } out.push(20 * Math.log10(Math.hypot(re, im) / W * 4 + 1e-12)); }
  return out.map((v) => v.toFixed(0));
};

module.exports = { pitch2, rms, harm };
