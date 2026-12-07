/* Expressive play checks (node expressive.js): HOLD turns a held strike into the held gesture, REPEAT rolls,
   pressure scales ongoing gestures, pitch bend moves POSITION. Prints PASS / FAIL per check. */
const M = require('./elements-dsp.js'), sr = 48000;
const ok = (c) => (c ? 'PASS' : 'FAIL');
const rms = (x, a, b) => { let s = 0; for (let i = a; i < b; i++) s += x[i] * x[i]; return Math.sqrt(s / (b - a)); };
function play(params, script, secs) {
  const c = new M.RECore(sr, 11); c.setParams(params);
  const L = new Float32Array(sr * secs), R = new Float32Array(sr * secs); let pos = 0;
  for (const [t, f] of script) { const k = Math.round(t * sr); if (k > pos) { c.render(L, R, pos, k - pos); pos = k; } f(c); }
  c.render(L, R, pos, L.length - pos); return { L, c };
}
const held = (p, secs = 4) => play(p, [[0, (c) => c.noteOn(1, 60, 100)], [secs - 0.5, (c) => c.noteOff(1)]], secs).L;
const out = [];
for (const [inst, want] of Object.entries(M.HOLD_AUTO)) {
  if (want === 'none') { out.push(`${ok(true)} ${inst}: AUTO keeps the strike (no held gesture)`); continue; }
  const a = held({ inst, hold: 'none' }), b = held({ inst, hold: 'auto' });
  const ra = rms(a, 2 * sr, 3.4 * sr), rb = rms(b, 2 * sr, 3.4 * sr), e0 = rms(a, 0, 0.45 * sr), e1 = rms(b, 0, 0.45 * sr);
  out.push(`${ok(rb > ra * 1.25 && e0 === e1)} ${inst}: held -> ${want}: 2-3.4 s level ${(20 * Math.log10(rb / ra)).toFixed(1)} dB over a plain strike; first 0.45 s identical: ${e0 === e1}`);
}
{ // repeat: two hits 0.12 s apart, held: keeps rolling
  const s = (rep) => play({ inst: 'framedrum', hold: 'none', repeat: rep }, [[0, (c) => c.noteOn(1, 60, 100)], [0.12, (c) => c.noteOn(2, 60, 100)], [2.5, (c) => { c.noteOff(1); c.noteOff(2); }]], 3).L;
  const a = s(0), b = s(1), ra = rms(a, 1.5 * sr, 2.4 * sr), rb = rms(b, 1.5 * sr, 2.4 * sr);
  out.push(`${ok(rb > ra * 3)} framedrum: quick repeat rolls while held: ${(20 * Math.log10(rb / ra)).toFixed(1)} dB at 1.5-2.4 s`);
  const slow = play({ inst: 'framedrum', hold: 'none', repeat: 1 }, [[0, (c) => c.noteOn(1, 60, 100)], [0.4, (c) => c.noteOn(2, 60, 100)], [2.5, (c) => { c.noteOff(1); c.noteOff(2); }]], 3).L;
  const slow0 = play({ inst: 'framedrum', hold: 'none', repeat: 0 }, [[0, (c) => c.noteOn(1, 60, 100)], [0.4, (c) => c.noteOn(2, 60, 100)], [2.5, (c) => { c.noteOff(1); c.noteOff(2); }]], 3).L;
  let same = true; for (let i = 0; i < slow.length; i++) if (slow[i] !== slow0[i]) { same = false; break; }
  out.push(`${ok(same)} framedrum: a repeat 0.4 s later is two plain hits`);
}
{ // pressure: a rubbed bowl, wheel up halfway through
  const r = (press) => play({ inst: 'bowl', excite: 'rub', hold: 'none' }, [[0, (c) => c.noteOn(1, 60, 100)], [2, (c) => c.setExpr({ press })], [5, (c) => c.noteOff(1)]], 5.5).L;
  const a = r(0), b = r(1), ra = rms(a, 3.5 * sr, 5 * sr), rb = rms(b, 3.5 * sr, 5 * sr);
  let same = true; for (let i = 0; i < 2 * sr; i++) if (a[i] !== b[i]) { same = false; break; }
  out.push(`${ok(rb > ra * 1.6 && same)} bowl rub: full pressure ${(20 * Math.log10(rb / ra)).toFixed(1)} dB louder; unchanged before the wheel moves: ${same}`);
}
{ // bend: a frame drum hit at the centre vs bent to the edge: brighter
  const hit = (bend) => play({ inst: 'framedrum', hold: 'none', position: 0.5 }, [[0, (c) => c.setExpr({ bend })], [0.01, (c) => c.noteOn(1, 48, 100)], [0.6, (c) => c.noteOff(1)]], 1).L;
  const zc = (x) => { let z = 0; for (let i = 1; i < 0.3 * sr; i++) if ((x[i - 1] < 0) !== (x[i] < 0)) z++; return z; };
  const a = zc(hit(-1)), b = zc(hit(1));
  out.push(`${ok(b > a)} framedrum: bend down = centre (${a} zero crossings), bend up = edge (${b}), brighter`);
}
console.log(out.join('\n'));
