// node breath.js [dsp]: every breath instrument: does it speak, is it in tune (cents, last 0.6 s), level, NaN, CPU
const path = require('path'); const D = require(process.argv[2] ? path.resolve(process.argv[2]) : require('path').join(__dirname, '../elements-dsp.js'));
const A = require('./breath_util.js');
const SR = +(process.env.SR || 48000);
function run(inst, note, params, secs, events) {
  const c = new D.RECore(SR, 0x5eed1234); c.setParams(Object.assign({ inst, level: 0.5 }, D.INSTRUMENTS[inst].defaults, params));
  const N = Math.round(secs * SR), L = new Float32Array(N), R = new Float32Array(N);
  const q = (events || [[0.01, 'on', 'a', note, 100]]).map((e) => [Math.round(e[0] * SR)].concat(e.slice(1)));
  const t0 = process.hrtime.bigint();
  for (let f0 = 0; f0 < N; f0 += 128) {
    let pos = 0; const n = Math.min(128, N - f0); const Ls = L.subarray(f0), Rs = R.subarray(f0);
    while (q.length) { const at = q[0][0] - f0; if (at >= n) break; const k = Math.max(pos, at); if (k > pos) { c.render(Ls, Rs, pos, k - pos); pos = k; }
      const e = q.shift(); if (e[1] === 'on') c.noteOn(e[2], e[3], e[4]); else if (e[1] === 'params') c.setParams(Object.assign({}, c.p, e[2])); else if (e[1] === 'expr') c.setExpr(e[2]); else c.noteOff(e[2]); }
    if (pos < n && c.activeVoices() > 0) c.render(Ls, Rs, pos, n - pos);
  }
  const ms = Number(process.hrtime.bigint() - t0) / 1e6;
  return { L, cpu: ms / 1000 / secs, c };
}
const expect = (inst, note, reg) => { const I = D.INSTRUMENTS[inst]; const f = 440 * Math.pow(2, (note + I.transpose - 69) / 12) / I.ba.keyReg; return I.ba.kind === 'air' ? f * reg : f * (2 * reg - 1); };
module.exports = { run, expect, SR };
if (require.main === module) {
  for (const inst of ['naf', 'fujara', 'shakuhachi', 'didgeridoo', 'conch']) {
    const notes = inst === 'didgeridoo' ? [31, 36, 40, 43] : inst === 'fujara' ? [36, 43, 48] : [55, 60, 67, 72, 79];
    for (const note of notes) {
      const r = run(inst, note, { excite: 'blow' }, 2);
      const x = Float64Array.from(r.L); let nan = 0, pk = 0; for (const v of x) { if (!isFinite(v)) nan++; pk = Math.max(pk, Math.abs(v)); }
      const reg = r.c.voices.find((v) => v.ba) ? r.c.voices.find((v) => v.ba).reg : 0;
      const f = expect(inst, note, reg), fe = A.pitch2(x, SR, f);
      console.log(inst.padEnd(11), note, 'reg', reg, 'f', f.toFixed(1), 'err', (1200 * Math.log2(fe / f)).toFixed(2) + 'c', 'rms', A.rms(x).toFixed(3), 'peak', pk.toFixed(3), 'nan', nan, 'cpu', (r.cpu * 100).toFixed(2) + '%');
    }
  }
}
