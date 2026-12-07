// node controls.js : Size / Material / Decay / Force / Excite each do what their labels say; renders are deterministic
const { render, stats, SR } = require('./render.js');
const pitch = (L) => { // loudest partial, 0.3 .. 1.3 s
  const a = Array.from(L.slice(Math.round(0.3 * SR), Math.round(1.3 * SR))); const N = a.length; let best = 0, bf = 0;
  for (let f = 40; f < 3000; f += 0.5) { let re = 0, im = 0; const w = 2 * Math.PI * f / SR; for (let i = 0; i < N; i += 2) { re += a[i] * Math.cos(w * i); im += a[i] * Math.sin(w * i); } const m = re * re + im * im; if (m > best) { best = m; bf = f; } }
  return bf; };
const hf = (L) => { let d = 0, e = 0; for (let i = Math.round(0.05 * SR) + 1; i < Math.round(0.55 * SR); i++) { d += (L[i] - L[i - 1]) ** 2; e += L[i] ** 2; } return Math.sqrt(d / e); };   // brightness
const ev = [[0.05, 'on', 'a', 36, 100], [0.35, 'off', 'a']];
const go = (p, s = 6) => render(Object.assign({ inst: 'bowl', excite: 'strike', force: 0.45, size: 0.5, material: 0.7, decay: 0.6, level: 0.5 }, p), ev, s);
const r = (p) => { const x = go(p); return { f: pitch(x.L), ring: stats(x.L, x.R).ring, pk: stats(x.L, x.R).pk, bright: hf(x.L) }; };
const show = (label, a, b, key, fmt = (v) => v.toFixed(3)) => console.log(label.padEnd(34), fmt(a[key]), '->', fmt(b[key]));
show('Size 0 -> 1 (pitch Hz, lower)', r({ size: 0 }), r({ size: 1 }), 'f', (v) => v.toFixed(1));
show('Size 0 -> 1 (ring s, longer)', r({ size: 0 }), r({ size: 1 }), 'ring', (v) => v == null ? '>6' : v.toFixed(2));
show('Decay 0 -> 1 (ring s)', r({ decay: 0 }), r({ decay: 1 }), 'ring', (v) => v == null ? '>6' : v.toFixed(2));
show('Material 0 -> 1 (brightness)', r({ material: 0 }), r({ material: 1 }), 'bright');
show('Force 0.1 -> 1 (peak)', r({ force: 0.1 }), r({ force: 1 }), 'pk');
show('Force 0.1 -> 1 (brightness)', r({ force: 0.1 }), r({ force: 1 }), 'bright');
const d1 = go({ inst: 'oceandrum' }), d2 = go({ inst: 'oceandrum' }); let same = d1.L.length === d2.L.length; for (let i = 0; i < d1.L.length && same; i++) if (d1.L[i] !== d2.L[i] || d1.R[i] !== d2.R[i]) same = false;
console.log('Deterministic (ocean drum twice):', same ? 'identical' : 'DIFFERENT');
