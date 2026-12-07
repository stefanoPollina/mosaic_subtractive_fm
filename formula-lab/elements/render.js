// node render.js : every instrument x excite, measured (peak, RMS, ring time, CPU); writes WAVs to out/
const { RECore, INSTRUMENTS, EXCITES } = require('./elements-dsp.js');
const fs = require('fs'); fs.mkdirSync(__dirname + '/out', { recursive: true });
const SR = 48000;
function wav(path, L, R) {
  const n = L.length, b = Buffer.alloc(44 + n * 4); b.write('RIFF', 0); b.writeUInt32LE(36 + n * 4, 4); b.write('WAVEfmt ', 8);
  b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(2, 22); b.writeUInt32LE(SR, 24); b.writeUInt32LE(SR * 4, 28); b.writeUInt16LE(4, 32); b.writeUInt16LE(16, 34);
  b.write('data', 36); b.writeUInt32LE(n * 4, 40);
  for (let i = 0; i < n; i++) { b.writeInt16LE(Math.round(Math.max(-1, Math.min(1, L[i])) * 32767), 44 + i * 4); b.writeInt16LE(Math.round(Math.max(-1, Math.min(1, R[i])) * 32767), 46 + i * 4); }
  fs.writeFileSync(path, b);
}
// events: [[sec, 'on'|'off', id, note, vel]]
function render(params, events, secs) {
  const c = new RECore(SR, 0x5eed1234); c.setParams(params);
  const N = Math.round(secs * SR), L = new Float32Array(N), R = new Float32Array(N); let pos = 0, maxV = 0;
  const ev = events.map((e) => [Math.round(e[0] * SR)].concat(e.slice(1))).sort((a, b) => a[0] - b[0]);
  const t0 = process.hrtime.bigint();
  while (pos < N) {
    const end = Math.min(N, pos + 128);
    let k = pos;
    while (ev.length && ev[0][0] < end) { const e = ev.shift(); if (e[0] > k) { c.render(L, R, k, e[0] - k); k = e[0]; }
      if (e[1] === 'on') c.noteOn(e[2], e[3], e[4]); else c.noteOff(e[2]); }
    if (end > k) c.render(L, R, k, end - k);
    maxV = Math.max(maxV, c.activeVoices()); pos = end;
  }
  const ms = Number(process.hrtime.bigint() - t0) / 1e6;
  return { L, R, ms, maxV };
}
function stats(L, R) {
  let pk = 0, bad = 0; for (let i = 0; i < L.length; i++) { const a = Math.max(Math.abs(L[i]), Math.abs(R[i])); if (!isFinite(L[i]) || !isFinite(R[i])) bad++; if (a > pk) pk = a; }
  // ring: time after the peak until the 50 ms RMS falls 40 dB below its maximum
  const W = 2400, rms = []; for (let i = 0; i + W <= L.length; i += W) { let s = 0; for (let j = i; j < i + W; j++) s += L[j] * L[j] + R[j] * R[j]; rms.push(Math.sqrt(s / (2 * W))); }
  const mx = Math.max(...rms), im = rms.indexOf(mx); let ring = null; for (let i = im; i < rms.length; i++) if (rms[i] < mx * 0.01) { ring = (i - im) * W / SR; break; }
  return { pk, bad, rmsMax: mx, ring };
}
module.exports = { render, stats, wav, SR };
if (require.main === module) {
  const rows = [];
  for (const inst of Object.keys(INSTRUMENTS)) for (const ex of EXCITES) {
    const D = INSTRUMENTS[inst].defaults, secs = 14;
    const hold = ex === 'strike' ? 0.3 : 5;
    const r = render(Object.assign({}, D, { inst, excite: ex, level: 0.8 }), [[0.05, 'on', 'a', 36, 100], [0.05 + hold, 'off', 'a']], secs);
    const st = stats(r.L, r.R);
    wav(`${__dirname}/out/${inst}_${ex}.wav`, r.L, r.R);
    rows.push(`${inst.padEnd(10)} ${ex.padEnd(8)} peak ${st.pk.toFixed(3)} rmsMax ${st.rmsMax.toFixed(3)} ring(-40dB) ${st.ring == null ? '>end' : st.ring.toFixed(2) + 's'} nan ${st.bad} cpu ${(r.ms / (secs * 1000) * 100).toFixed(2)}% of realtime`);
  }
  console.log(rows.join('\n'));
}
