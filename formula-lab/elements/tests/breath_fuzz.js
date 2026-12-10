const D = require(process.argv[2] ? require('path').resolve(process.argv[2]) : require('path').join(__dirname, '../elements-dsp.js'));
let s = 7; const r = () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; };
const INST = ['naf', 'fujara', 'shakuhachi', 'didgeridoo', 'conch'], EX = ['blow', 'swell', 'sigh', 'pulse', 'cascade', 'strike', 'roll', 'rub', 'breathe'];
let bad = 0, worst = 0, cases = 0;
for (let k = 0; k < 90; k++) {
  const sr = [44100, 48000, 96000][k % 3], inst = INST[k % 5];
  const p = { inst, excite: EX[Math.floor(r() * EX.length)], force: r(), rate: r(), octave: Math.floor(r() * 6) - 3, material: r(), decay: r(), position: r(), damp: r(), air: r(), overblow: r(), vibrato: r(), vowel: r(), growl: r(), snap: r() < 0.5, tonic: Math.floor(r() * 13) - 1, level: 1.5, pressDepth: 2 * r(), bendDepth: 2 * r(), cutoff: r(), reso: r(), mouth: r() < 0.6, human: r(), bpm: 40 + r() * 200 };
  { const SY = ['tuh', 'KAH!', 'Duh', 'guh(40%)', 'BAH*', 'woo', 'YEE(+m3)', 'rrr', 'RRR(max)', '.', '~~~', 'pah', 'WEE(hi-Q)', 'goh*', 'Dith', 'dhu', 'aw', '[Silence]', 'YOH!(bend down)', 'WAH(FM)', 'UUU(long)'], beats = []; for (let b = 1 + Math.floor(r() * 6); b > 0; b--) { const w = []; for (let j = 1 + Math.floor(r() * 4); j > 0; j--) w.push(SY[Math.floor(r() * SY.length)]); beats.push(w.join(' ')); }
    const ph = D.RECore.parsePhrase(beats.join(' | '), r() < 0.5 ? 'steps' : 'beats', [2, 3, 4][Math.floor(r() * 3)]); Object.assign(p, { mPos: ph.pos, mDur: ph.dur, mCode: ph.code, mVel: ph.vel, mGl: ph.gl, mVox: ph.vox, mBend: ph.bend, mCycle: ph.cycle }); }
  const c = new D.RECore(sr, 1 + k); c.setParams(p);
  const N = Math.round(3 * sr), B = 128, L = new Float32Array(B), R = new Float32Array(B); let pk = 0, nan = 0; const notes = [];
  for (let f = 0; f < N; f += B) {
    if (r() < 0.02) { const n = 20 + Math.floor(r() * 70), id = 'n' + f; c.noteOn(id, n, 1 + Math.floor(r() * 126)); notes.push(id); }
    if (r() < 0.02 && notes.length) c.noteOff(notes.splice(Math.floor(r() * notes.length), 1)[0]);
    if (r() < 0.05) c.setExpr({ press: r() < 0.3 ? 0 : r(), bend: r() * 2 - 1 });
    if (r() < 0.01) c.setParams(Object.assign({}, c.p, { inst: INST[Math.floor(r() * 5)], octave: Math.floor(r() * 6) - 3, material: r() }));
    if (r() < 0.004) c.sustain(r() < 0.5);
    if (r() < 0.01) c.mouthSync(r() * 64);
    if (c.activeVoices() > 0) c.render(L, R, 0, B); else { L.fill(0); c.idle(B); }
    for (let i = 0; i < B; i++) { if (!isFinite(L[i])) nan++; pk = Math.max(pk, Math.abs(L[i])); }
  }
  for (const id of notes) c.noteOff(id); c.sustain(false);
  for (let f = 0; f < 8 * sr; f += B) c.render(L, R, 0, B);
  cases++; worst = Math.max(worst, pk);
  if (nan || pk > 1 || c.activeVoices()) { bad++; console.log('BAD', k, sr, JSON.stringify(p).slice(0, 120), 'nan', nan, 'pk', pk, 'left', c.activeVoices()); }
}
console.log(cases, 'fuzz cases,', bad, 'bad; worst peak', worst.toFixed(3));
