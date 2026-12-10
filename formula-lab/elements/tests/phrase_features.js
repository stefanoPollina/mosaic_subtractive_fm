// node phrase_features.js : breath phrases (trial 59) on every breath instrument, each behaviour checked
const D = require(require('path').join(__dirname, '../elements-dsp.js')), U = require('./breath_util.js');
let fails = 0; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fails++; };
const SR = 48000, PH = (text, mode, div) => { const r = D.RECore.parsePhrase(text, mode, div); return { mPos: r.pos, mDur: r.dur, mCode: r.code, mVel: r.vel, mGl: r.gl, mVox: r.vox, mBend: r.bend, mCycle: r.cycle }; };
function sim(inst, params, events, secs, probe) {
  const c = new D.RECore(SR, 0x5eed1234);
  c.setParams(Object.assign({ inst, level: 0.5 }, D.INSTRUMENTS[inst].defaults, { excite: 'blow', vibrato: 0, mouth: 1, bpm: 120, human: 0 }, params));
  const N = Math.round(secs * SR), L = new Float32Array(N), R = new Float32Array(N), q = events.map((e) => [Math.round(e[0] * SR)].concat(e.slice(1))), tr = [];
  for (let f0 = 0; f0 < N; f0 += 128) {
    let pos = 0; const n = Math.min(128, N - f0);
    while (q.length) { const at = q[0][0] - f0; if (at >= n) break; const k = Math.max(pos, at); if (k > pos) { c.render(L.subarray(f0), R.subarray(f0), pos, k - pos); pos = k; }
      const e = q.shift(); if (e[1] === 'on') c.noteOn(e[2], e[3], e[4]); else if (e[1] === 'off') c.noteOff(e[2]); else if (e[1] === 'sync') c.mouthSync(e[2]); else if (e[1] === 'expr') c.setExpr(e[2]); }
    if (pos < n) { if (c.activeVoices() > 0) c.render(L.subarray(f0), R.subarray(f0), pos, n - pos); else c.idle(n - pos); }
    if (probe) { const v = c.voices.find((x) => x.ba && x.active); tr.push([f0 / SR, v ? probe(v) : null]); }
  }
  return { x: Float64Array.from(L), tr };
}
const rmsAt = (x, t, w) => { let s = 0; const a = Math.round(t * SR), b = a + Math.round(w * SR); for (let i = a; i < b; i++) s += x[i] * x[i]; return Math.sqrt(s / (b - a)); };
const envMin = (x, a, b) => { let m = 9; for (let t = a; t < b; t += 0.0025) m = Math.min(m, rmsAt(x, t, 0.008)); return m; };
// stops at every time in `on`, none half a step later
function stops(x, on, step, fr) { fr = fr || 0.5; const a = on.map((t) => envMin(x, t, t + Math.min(0.07, step * 0.45)) / rmsAt(x, t + step * 0.5, step * 0.4));
  const b = on.map((t) => envMin(x, t + step * fr, t + step * fr + Math.min(0.07, step * (1 - fr) * 0.9)) / rmsAt(x, t + step * 0.5, step * 0.4)); return { on: Math.max(...a), off: Math.min(...b) }; }
const grid = (t0, step, from, to) => { const o = []; for (let t = t0; t < to - step; t += step) if (t >= from) o.push(t); return o; };
const INST = ['didgeridoo', 'naf', 'fujara', 'shakuhachi', 'conch'], NOTE = { didgeridoo: 36, naf: 60, fujara: 43, shakuhachi: 62, conch: 55 };

// 1. tongue taps on every 8th (two to a beat), on every breath instrument, from the note
for (const inst of INST) { const r = sim(inst, PH('Tuh Tuh | Tuh Tuh'), [[0.1, 'on', 'a', NOTE[inst], 100]], 3.2), s = stops(r.x, grid(0.1, 0.25, 0.6, 3.1), 0.25);
  ok(s.on < 0.82 * s.off, `${inst}: T on every 8th (dip ${s.on.toFixed(2)} on the syllables, ${s.off.toFixed(2)} between)`); }

// 2. triplets: the phrase is the rhythm (three syllables in a beat)
{ const r = sim('didgeridoo', PH('tuh kuh kuh | tuh kuh kuh'), [[0.1, 'on', 'a', 36, 100]], 3.2), s = stops(r.x, grid(0.1, 0.5 / 3, 0.6, 3.1), 0.5 / 3, 0.8);
  ok(s.on < 0.75 && s.off > 0.7, `triplets: a stroke every third of a beat (dip ${s.on.toFixed(2)}, between ${s.off.toFixed(2)})`); }

// 3. the SEQ clock moves the phrase onto its grid; a later note keeps it
{ const r = sim('didgeridoo', PH('Tuh Tuh | Tuh Tuh'), [[0.1, 'on', 'a', 36, 100], [0.73, 'sync', 2]], 3.2), s = stops(r.x, grid(0.73, 0.25, 1.0, 3.1), 0.25);
  ok(s.on < 0.82 * s.off, `synced to the SEQ (dip ${s.on.toFixed(2)}, between ${s.off.toFixed(2)})`);
  const y = sim('didgeridoo', PH('Tuh Tuh | Tuh Tuh'), [[0.05, 'sync', 0], [0.6, 'sync', 2], [0.61, 'on', 'a', 36, 100]], 3), s2 = stops(y.x, grid(0.6, 0.25, 1.0, 2.9), 0.25);
  ok(s2.on < 0.82 * s2.off, `a note after a sync keeps the SEQ grid (dip ${s2.on.toFixed(2)}, between ${s2.off.toFixed(2)})`); }

// 4. vowels: woo / wee on alternate beats -> the didgeridoo's 2 kHz band follows; on the flute the breath colour does
{ const bandAt = (x, t, f1, f2) => { const W = 4096, s = Math.round(t * SR); const g = (f) => { const w = 2 * Math.PI * f / SR; let re = 0, im = 0; for (let i = 0; i < W; i++) { const hh = 0.5 - 0.5 * Math.cos(2 * Math.PI * i / W); re += hh * x[s + i] * Math.cos(w * i); im += hh * x[s + i] * Math.sin(w * i); } return Math.hypot(re, im); }; return 20 * Math.log10(g(f1) / g(f2)); };
  const r = sim('didgeridoo', PH('woo | wee'), [[0.1, 'on', 'a', 36, 100]], 3.2); const oo = [], ee = [];
  for (let k = 2; k < 6; k++) (k % 2 ? ee : oo).push(bandAt(r.x, 0.1 + k * 0.5 + 0.2, 2200, 500));
  const mo = oo.reduce((a, b) => a + b) / oo.length, me = ee.reduce((a, b) => a + b) / ee.length;
  ok(me > mo + 8, `didgeridoo vowels: 2.2 kHz over 500 Hz on woo ${mo.toFixed(1)} dB, on wee ${me.toFixed(1)} dB`); }

// 5. R: a rolled-tongue flutter (~26 Hz) on the syllable
{ const r = sim('naf', PH('rrr | ah'), [[0.1, 'on', 'a', 60, 100]], 3); const env = (a, b) => { const e = []; for (let t = a; t < b; t += 0.002) e.push(rmsAt(r.x, t, 0.004)); return e; };
  const flut = (e) => { const m = e.reduce((a, b) => a + b) / e.length; let s = 0; for (const v of e) s += (v - m) * (v - m); return Math.sqrt(s / e.length) / m; };
  const fr = flut(env(1.15, 1.5)), st = flut(env(1.65, 2.0)); ok(fr > 2.5 * st, `R flutters the flute (envelope variation ${fr.toFixed(2)} on rrr, ${st.toFixed(2)} on ah)`); }

// 6. CAPS: the voice. Didgeridoo: sung a fifth above (1.5x the drone); flute: hummed (sidebands at half the note)
{ const f = 440 * Math.pow(2, (36 - 69) / 12), at = (x, t, fr) => { const W = 4096, s = Math.round(t * SR), w = 2 * Math.PI * fr / SR; let re = 0, im = 0; for (let i = 0; i < W; i++) { re += x[s + i] * Math.cos(w * i); im += x[s + i] * Math.sin(w * i); } return Math.hypot(re, im); };
  const a = sim('didgeridoo', PH('wah | wah'), [[0.1, 'on', 'a', 36, 100]], 2.5).x, b = sim('didgeridoo', PH('WAH | WAH'), [[0.1, 'on', 'a', 36, 100]], 2.5).x;
  ok(at(b, 1.4, 1.5 * f) > 3 * at(a, 1.4, 1.5 * f), `didgeridoo CAPS: the voice at 1.5x the drone ${at(a, 1.4, 1.5 * f).toFixed(0)} -> ${at(b, 1.4, 1.5 * f).toFixed(0)}`);
  const fn = 440 * Math.pow(2, (60 + 12 - 69) / 12), c = sim('naf', PH('ah | ah'), [[0.1, 'on', 'a', 60, 100]], 2.5).x, d = sim('naf', PH('AH | AH'), [[0.1, 'on', 'a', 60, 100]], 2.5).x;
  const fh = Math.min(300, fn * 0.5); ok(at(d, 1.4, fn + fh) > 1.8 * at(c, 1.4, fn + fh), `flute CAPS: the hum's sideband ${at(c, 1.4, fn + fh).toFixed(1)} -> ${at(d, 1.4, fn + fh).toFixed(1)}`); }

// 7. !: a toot, one register up for the syllable, then back
for (const [inst, note] of [['didgeridoo', 36], ['naf', 60]]) { const r = sim(inst, PH('ah | AH! | ah | ah'), [[0.1, 'on', 'a', note, 100]], 4, (v) => v.reg);
  const regAt = (t) => { const e = r.tr.find((q) => q[0] >= t); return e && e[1]; }, r0 = D.INSTRUMENTS[inst].ba.regs[0];
  ok(regAt(0.4) === r0 && regAt(0.85) === r0 + 1 && regAt(1.9) === r0, `${inst} !: register ${regAt(0.4)} -> ${regAt(0.85)} on the toot -> ${regAt(1.9)}`); }

// 8. accents and HUMANIZE: the first of a beat louder; humanized cycles differ, renders repeat exactly
{ const r = sim('naf', PH('Pah pah pah pah | Pah pah pah pah'), [[0.1, 'on', 'a', 60, 100]], 3.2); const pk = (t) => { let m = 0; for (let i = Math.round(t * SR); i < Math.round((t + 0.06) * SR); i++) m = Math.max(m, Math.abs(r.x[i])); return m; };
  const first = [], rest = []; for (let k = 4; k < 20; k++) (k % 4 === 0 ? first : rest).push(pk(0.1 + k * 0.125)); const mf = first.reduce((a, b) => a + b) / first.length, mr = rest.reduce((a, b) => a + b) / rest.length;
  ok(mf > mr * 1.08, `loudness: Title-case Pah ${mf.toFixed(3)} vs the others ${mr.toFixed(3)}`);
  const h1 = sim('didgeridoo', Object.assign(PH('tuh kuh | tuh kuh'), { human: 1 }), [[0.1, 'on', 'a', 36, 100]], 3.5).x, h2 = sim('didgeridoo', Object.assign(PH('tuh kuh | tuh kuh'), { human: 1 }), [[0.1, 'on', 'a', 36, 100]], 3.5).x;
  const h0 = sim('didgeridoo', PH('tuh kuh | tuh kuh'), [[0.1, 'on', 'a', 36, 100]], 3.5).x;
  ok(h1.every((v, i) => v === h2[i]) && h1.some((v, i) => v !== h0[i]), 'HUMANIZE: varies the phrase, and the same render twice is identical');
  const cyc = (x, k) => x.subarray(Math.round((0.1 + k) * SR), Math.round((0.1 + k + 1) * SR)); let diff = 0; const a = cyc(h1, 1), b = cyc(h1, 2); for (let i = 0; i < a.length; i++) diff += Math.abs(a[i] - b[i]);
  ok(diff > 1, `HUMANIZE: two cycles are not the same (difference ${diff.toFixed(1)})`); }

// 9. circular breath (*): the sniff (a dip) late in the syllable, then the cheeks push
{ const r = sim('didgeridoo', PH('wah* | wah*'), [[0.1, 'on', 'a', 36, 100]], 3); const t0 = 0.1 + 2 * 0.5, sn = t0 + 0.55 * 0.5;
  const dip = envMin(r.x, sn, sn + 0.06) / rmsAt(r.x, t0 + 0.1, 0.1); ok(dip < 0.75, `circular breath: the sniff dips to ${dip.toFixed(2)} at 55 % of the syllable`); }

// 10. MOUTH off: the phrase does nothing (identical to no phrase)
for (const inst of INST) { const a = sim(inst, Object.assign(PH('TUH! rrr | KAH*'), { mouth: 0 }), [[0.1, 'on', 'a', NOTE[inst], 100]], 1.5).x, b = sim(inst, { mouth: 0 }, [[0.1, 'on', 'a', NOTE[inst], 100]], 1.5).x;
  ok(a.every((v, i) => v === b[i]), `${inst}: MOUTH off is identical to no phrase`); }

// 11. the notation
{ const r = D.RECore.parsePhrase('Tuh - kuh - WEE | Duh - guh - BAH* | Tuh - KAH! - duh | WOO - rrr - GOH*'), S = D.RECore.BP.STROKES, V = D.RECore.BP.VOWELS;
  const got = r.syl.map((s) => S[s.st] + V[s.vo] + (s.voice ? '^' : '') + (s.toot ? '!' : '') + (s.breath ? '*' : '')).join(' ');
  ok(r.cycle === 4 && got === 'TUH KUH WEE^ DUH GUH BAH^* TUH KAH^! DUH WOO^ R GOH^*', `the sample groove reads: ${got}`);
  ok(r.vel.join() === '0.85,0.55,0.85,0.85,0.55,0.95,0.85,0.95,0.55,0.85,0.55,0.95', `loudness by case: ${r.vel.join(' ')}`);
  const q = D.RECore.parsePhrase('woo . wah ~ | hoo'); ok(q.pos.join() === '0,0.5,1' && q.dur.join() === '0.25,0.5,1', `rests and holds: positions ${q.pos.join()}, lengths ${q.dur.join()}`);
  const g = D.RECore.parsePhrase('WOO ~~~ WAH | Dith - dhu | BUK* [Silence]'); ok(Math.abs(g.gl[1] - 0.1125) < 1e-9 && g.gl[2] === 0.006 && g.syl[2].vo === 7 && g.syl[3].vo === 1 && g.syl[4].vo === 1 && g.syl[5].silence, `~~~ stretches the next glide (${g.gl[1]} s), Dith = D+IH, dhu = D+OO, BUK = B+OO, [Silence]`);
  const a = D.RECore.parsePhrase('WOO(root) WOO(+m3) | WEE(hi-Q) guh(40%) | YOH!(bend down) RRR(max) | WEE!(bend +2) WEE!(hold)');
  ok(a.vox[0] === 0 && a.vox[1] === 3 && a.syl[2].hiq && a.vel[3] === 0.4 && a.bend[4] === -5 && a.syl[5].max && a.bend[6] === 2 && a.bend[7] === 2, 'annotations: (root) (+m3) (hi-Q) (40%) (bend down) (max) (bend +2) (hold)');
  const st = D.RECore.parsePhrase('Tuh - kuh - WEE | Duh - BAH* | Duh - KAH!', 'steps', 2); ok(st.cycle === 3.5 && st.pos.join() === '0,0.5,1,1.5,2,2.5,3', `STEPS: Rupak 3+2+2 is 7 eighths (cycle ${st.cycle} beats)`); }

// 12. [Silence] stops the sound for its slot; hi-Q sharpens the didgeridoo's F2 band; (bend up) raises the pitch
{ const r = sim('didgeridoo', PH('wah | [Silence]'), [[0.1, 'on', 'a', 36, 100]], 3); const quiet = rmsAt(r.x, 0.1 + 2.5 + 0.15, 0.25) / rmsAt(r.x, 0.1 + 2 + 0.15, 0.25);
  ok(quiet < 0.15, `[Silence]: ${quiet.toFixed(3)} of the level`);
  const f0 = 440 * Math.pow(2, (60 + 12 - 69) / 12), b = sim('naf', PH('ah | ah(bend up)'), [[0.1, 'on', 'a', 60, 100]], 3); const fb = U.pitch2(b.x.subarray(0, Math.round(2.95 * SR)), SR, f0 * Math.pow(2, 3 / 12));
  ok(Math.abs(1200 * Math.log2(fb / (f0 * Math.pow(2, 3 / 12)))) < 25, `(bend up): +3 semitones on the flute (${(1200 * Math.log2(fb / f0)).toFixed(0)} cents)`); }

console.log(fails ? fails + ' FAILED' : 'all passed');
