// exact constructions: every path runs only along the figure's own circles, arcs and lines
const PI = Math.PI, TAU = 2 * PI, PHI = (1 + Math.sqrt(5)) / 2;
const pt = (c, a) => [c.x + c.r * Math.cos(a), c.y + c.r * Math.sin(a)];
const ang = (c, p) => Math.atan2(p[1] - c.y, p[0] - c.x);
function arc(out, c, a0, a1, n) { n = n || Math.max(8, Math.ceil(Math.abs(a1 - a0) / TAU * 160)); for (let i = 1; i <= n; i++) out.push(pt(c, a0 + (a1 - a0) * i / n)); }
function line(out, p, q, n) { n = n || 24; for (let i = 1; i <= n; i++) out.push([p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n]); }
const short = (a0, a1) => { let d = a1 - a0; while (d > PI) d -= TAU; while (d < -PI) d += TAU; return a0 + d; };
function meet(c1, c2) {   // the two crossing points of two circles (or none)
  const dx = c2.x - c1.x, dy = c2.y - c1.y, d = Math.hypot(dx, dy);
  if (d > 1e-9 && Math.abs(d - Math.abs(c1.r - c2.r)) < 1e-6) { const big = c1.r > c2.r ? c1 : c2, sg = c1.r > c2.r ? 1 : -1, p = [big.x + sg * dx / d * big.r, big.y + sg * dy / d * big.r]; return [p, p]; }   // touching from inside
  if (d < 1e-9 || d > c1.r + c2.r - 1e-9 || d < Math.abs(c1.r - c2.r) + 1e-9) return null;
  const a = (c1.r * c1.r - c2.r * c2.r + d * d) / (2 * d), h = Math.sqrt(Math.max(0, c1.r * c1.r - a * a)), mx = c1.x + a * dx / d, my = c1.y + a * dy / d;
  return [[mx + h * dy / d, my - h * dx / d], [mx - h * dy / d, my + h * dx / d]];
}
// a tour of crossing circles: each circle once round in full, from a point it shares with the one before; between circles only along arcs
function circleTour(C, root) {
  const out = [], seen = new Set();
  const visit = (i, start) => {
    seen.add(i); const c = C[i], a0 = ang(c, start); out.push(start); arc(out, c, a0, a0 + TAU);
    // neighbours, nearest along this circle first
    const nb = []; C.forEach((d, j) => { if (seen.has(j)) return; const m = meet(c, d); if (m) nb.push([j, m[0]]); });
    nb.sort((x, y) => (((ang(c, x[1]) - a0) % TAU + TAU) % TAU) - (((ang(c, y[1]) - a0) % TAU + TAU) % TAU));
    for (const [j, p] of nb) { if (seen.has(j)) continue; const ap = ang(c, p); arc(out, c, a0, short(a0, ap)); visit(j, p); arc(out, c, ap, short(ap, a0)); }
  };
  visit(root, pt(C[root], -PI / 2)); return out;
}
const hex = (rings, s, r) => { const C = [{ x: 0, y: 0, r }]; for (let q = -rings; q <= rings; q++) for (let w = -rings; w <= rings; w++) { const v = -q - w; if (Math.max(Math.abs(q), Math.abs(w), Math.abs(v)) > rings || (!q && !w)) continue;
  C.push({ x: s * (q + w / 2), y: s * w * Math.sqrt(3) / 2, r }); } return C; };
const S = {
  'SEED OF LIFE': (b) => circleTour(hex(1, 1, b).filter((c) => Math.hypot(c.x, c.y) < 1.01), 0),
  'FLOWER OF LIFE': (b) => { const C = hex(2, 1, b).filter((c) => Math.hypot(c.x, c.y) < 2.01); C.push({ x: 0, y: 0, r: 2 + b }); return circleTour(C, 0); },   // the 19 and the circle round them (touching the outer six from outside them)
  'VESICA CHAIN': (b) => circleTour([-2, -1, 0, 1, 2].map((x) => ({ x, y: 0, r: b })), 2),
  "METATRON'S CUBE": (b) => {   // the fruit of life (13 circles, centres 2 apart) and all 78 lines between the centres: an Euler circuit of K13 (every centre has 12 lines)
    const P = [[0, 0]]; for (let k = 0; k < 6; k++) { const a = k * PI / 3 - PI / 2; P.push([2 * Math.cos(a), 2 * Math.sin(a)], [4 * Math.cos(a), 4 * Math.sin(a)]); }
    const n = P.length, used = new Set(), key = (i, j) => (i < j ? i + ',' + j : j + ',' + i), adj = P.map((_, i) => P.map((__, j) => j).filter((j) => j !== i));
    const stack = [0], circ = []; while (stack.length) { const v = stack[stack.length - 1], u = adj[v].find((j) => !used.has(key(v, j))); if (u === undefined) circ.push(stack.pop()); else { used.add(key(v, u)); stack.push(u); } }
    const out = [P[circ[0]].slice()], done = new Set(), r = b;
    for (let i = 1; i < circ.length; i++) { const a = P[circ[i - 1]], c = P[circ[i]], v = circ[i - 1], L = Math.hypot(c[0] - a[0], c[1] - a[1]);
      if (!done.has(v)) { done.add(v); const e = [a[0] + (c[0] - a[0]) * r / L, a[1] + (c[1] - a[1]) * r / L]; line(out, a, e, 6); const cc = { x: a[0], y: a[1], r }, a0 = ang(cc, e); arc(out, cc, a0, a0 + TAU); line(out, e, c, 30); }
      else line(out, a, c, 36); }
    return out; },
  'GOLDEN SPIRAL': () => {   // quarter circles in Fibonacci squares (1 1 2 3 5 8 13 21): each next arc carries on from the last (the same tangent), out, then back in
    const F = [1, 1, 2, 3, 5, 8, 13, 21], seg = []; let cx = 0, cy = 0, a = 0;
    seg.push([cx + F[0] * Math.cos(a), cy + F[0] * Math.sin(a)]);
    for (let k = 0; k < F.length; k++) { const r = F[k]; if (k) { const px = cx + F[k - 1] * Math.cos(a), py = cy + F[k - 1] * Math.sin(a); cx = px - r * Math.cos(a); cy = py - r * Math.sin(a); }
      arc(seg, { x: cx, y: cy, r }, a, a + PI / 2, 40); a += PI / 2; }
    return seg.concat(seg.slice().reverse()); },
  'ROSETTE 4': (b) => {   // a centre circle and four circles that hold it (each touches it from inside), turned like the drawing
    const r = 0.42 * b / 0.5 * 0.5 + 0.21, R = 1, d = R - r, out = [], c0 = { x: 0, y: 0, r };
    let a = -PI / 2; out.push(pt(c0, a));
    for (let k = 0; k < 4; k++) { const t = -PI / 2 + k * PI / 2 + 0.35, tp = pt(c0, t + PI); arc(out, c0, a, short(a, t + PI) < a ? short(a, t + PI) + TAU : short(a, t + PI)); a = t + PI;   // to where circle k touches
      const ck = { x: d * Math.cos(t), y: d * Math.sin(t), r: R }, ak = ang(ck, tp); arc(out, ck, ak, ak + TAU); }
    arc(out, c0, a, -PI / 2 + TAU); return out; },
  'PINWHEEL': () => {   // yin-yang petals: a semicircle out to the rim, half back, half home (the arms of the drawing)
    const out = [[0, 0]], semi = (p, q, sg) => { const c = { x: (p[0] + q[0]) / 2, y: (p[1] + q[1]) / 2, r: Math.hypot(q[0] - p[0], q[1] - p[1]) / 2 }, a0 = ang(c, p); arc(out, c, a0, a0 + sg * PI, 80); };
    for (let k = 0; k < 4; k++) { const a = k * PI / 2 - PI / 2, u = [Math.cos(a), Math.sin(a)], h = [u[0] / 2, u[1] / 2]; semi([0, 0], u, 1); semi(u, h, 1); semi(h, [0, 0], -1); } return out; },
  'WHIRLPOOL': () => {   // golden spirals (r = φ^(-2θ/π)) from the rim into the middle, round the rim to the next
    const N = 5, k = Math.log(PHI) / (PI / 2), out = [], th1 = Math.log(1 / 0.02) / k;
    for (let i = 0; i < N; i++) { const a0 = i * TAU / N - PI / 2, arm = []; for (let q = 0; q <= 200; q++) { const th = th1 * q / 200, r = Math.exp(-k * th); arm.push([r * Math.cos(a0 + th), r * Math.sin(a0 + th)]); }
      out.push(...arm, ...arm.slice().reverse()); arc(out, { x: 0, y: 0, r: 1 }, a0, a0 + TAU / N, 40); } return out; }
};
module.exports = S;
if (require.main === module) { const o = {}; for (const k in S) o[k] = S[k](1); require('fs').writeFileSync('/tmp/sg/shapes.json', JSON.stringify(o)); }
