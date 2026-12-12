// node orb_core_test.js [sheet.json] : the ORB's paths (every shape, both motions) and its gains
const O = require('../orb-core.js'); let bad = 0; const sheet = {};
const ok = (c, m, x) => { console.log((c ? 'PASS ' : 'FAIL ') + m + (x !== undefined ? '  ' + JSON.stringify(x) : '')); if (!c) bad++; };
const wave = O.wavePath((m) => { const a = new Float32Array(256); for (let i = 0; i < 256; i++) a[i] = Math.sin(2 * Math.PI * i / 256) * (1 - m) + (i < 128 ? 1 : -1) * m; return a; });
for (let k = 0; k < O.SHAPES.length; k++) for (const motion of [0, 1]) {
  const o = O.sane({ orbit: true, shape: k, motion, size: 1, div: 3, step: 2, draw: k === O.DRAWN ? [-1, -1, 1, -1, 0, 1] : [], path: k === O.WAVE ? wave : [] });
  const run = (dt) => { const R = new O.Orbit(); R.setDraw(o.draw); R.setPath(o.path); const pts = []; for (let i = 0; i * dt <= 32; i++) { const p = R.at(o, i * dt); pts.push([p[0], p[1]]); } return pts; };
  const a = run(1 / 64), b = run(1 / 16);
  let inside = true, x0 = 1, x1 = 0, y0 = 1, y1 = 0; for (const [x, y] of a) { if (!(x >= 0 && x <= 1 && y >= 0 && y <= 1)) inside = false; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  let same = true; b.forEach((p, i) => { const q = a[4 * i]; if (Math.abs(p[0] - q[0]) + Math.abs(p[1] - q[1]) > 1e-9) same = false; });
  let jumps = 0; if (motion) { for (let i = 1; i < a.length; i++) if (Math.hypot(a[i][0] - a[i - 1][0], a[i][1] - a[i - 1][1]) > 0.5) jumps++; }
  if (!motion) sheet[O.SHAPE_NAMES[k]] = O.ATT.indexOf(k) >= 0 ? a.slice(8 * 64) : a.slice(0, 8 * 64);
  ok(inside && x1 - x0 > 0.35 && y1 - y0 > 0.25 && same && jumps === 0, O.SHAPE_NAMES[k] + (motion ? ' · SEQ STEPS' : ' · SMOOTH') + ': inside, covers the pad, same at any update rate' + (motion ? ', glides' : ''), { x: [+x0.toFixed(2), +x1.toFixed(2)], y: [+y0.toFixed(2), +y1.toFixed(2)] });
}
{ const R = new O.Orbit(), o = O.sane({ orbit: true, shape: 15, size: 1, motion: 1, step: 1 }); const a = []; for (let i = 0; i < 800; i++) a.push(R.at(o, i / 50)[0]);
  ok(Math.abs(a[799] - new O.Orbit().at(o, 799 / 50)[0]) < 1e-12, 'Lorenz in SEQ STEPS: the same spot whatever came before'); }
const g = new Float64Array(4);
O.gains(0.5, 0.5, [1, 1, 1, 1], g); ok(Math.abs(g.reduce((s, v) => s + v * v, 0) - 1) < 1e-12 && Math.abs(g[0] - 0.5) < 1e-12, 'centre: four engines at equal power');
O.gains(0, 0, [1, 1, 1, 1], g); ok(g[0] === 1 && g[1] === 0, 'a corner: that engine alone');
O.gains(0.5, 0.5, [1, 0, 1, 0], g); ok(Math.abs(g[0] * g[0] + g[2] * g[2] - 1) < 1e-12 && g[1] === 0, 'two engines on: they share the whole level');
O.gains(1, 0, [1, 0, 1, 1], g); ok(Math.abs(g[0] - Math.sqrt(1 / 3)) < 1e-12, 'at the corner of an engine that is off: the others share');
if (process.argv[2]) require('fs').writeFileSync(process.argv[2], JSON.stringify(sheet));
{ const g2 = new Float64Array(4); O.gains(0.5, 0.5, [1, 1, 1, 1], g2, 1); const eq = Math.abs(g2[0] - 0.5) < 1e-12;
  O.gains(0.2, 0.2, [1, 1, 1, 1], g2, 0); const soft = g2[0] * g2[0]; O.gains(0.2, 0.2, [1, 1, 1, 1], g2, 1); const sharp = g2[0] * g2[0];
  O.gains(0.3, 0.6, [1, 1, 1, 1], g2, 0.7); const pw = g2.reduce((s, v) => s + v * v, 0);
  ok(eq && sharp > 0.95 && soft < 0.7 && Math.abs(pw - 1) < 1e-12 && Math.abs(O.log(10) - Math.log(10)) < 1e-13, 'FOCUS: equal at the centre, the near corner takes over when sharp, power kept', { soft: +soft.toFixed(2), sharp: +sharp.toFixed(3) }); }
{ const st = { layers: { A: { fmRatio: 3, fmIndex: 2.3, pdDepth: 0.35, osc: [{ wave: 'saw', fold: 0.2, xmod: 0, sub: 0.1 }] } } };
  const q = O.linkOsc(O.sane({ osc: { link: 'A' } }).osc, st); ok(q.wave === 2 && q.ratio === 3 && q.index === 2.3 && q.pd === 0.35 && q.fold === 0.2 && q.sub === 0.1, 'OSCILLATOR LINK: follows layer A\'s oscillator', q); }
console.log(bad ? bad + ' FAILED' : 'all passed');
