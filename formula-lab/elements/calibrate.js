// node calibrate.js : the gain factors that bring every instrument to the same loudness (strike peak 0.5; rub / breathe RMS 0.2)
const { render, stats } = require('./render.js'); const { INSTRUMENTS } = require('./elements-dsp.js');
const out = {};
for (const inst of Object.keys(INSTRUMENTS)) {
  const D = Object.assign({}, INSTRUMENTS[inst].defaults, { inst, level: 0.5 });
  const notes = [24, 36, 48];   // across the default keyboard
  const meas = (ex, hold) => { let a = 0; for (const n of notes) { const r = render(Object.assign({}, D, { excite: ex }), [[0.05, 'on', 'a', n, 100], [0.05 + hold, 'off', 'a']], hold + 1.5); const s = stats(r.L, r.R); a += ex === 'strike' ? s.pk : s.rmsMax; } return a / notes.length; };
  const st = meas('strike', 0.3), rb = meas('rub', 6), br = meas('breathe', 6), sc = meas('scrape', 6);
  out[inst] = { strike: +(0.5 / 0.8 * 0.5 / st).toFixed(3), rub: +((0.2 / rb) / (0.5 / 0.8 * 0.5 / st)).toFixed(3), breathe: +((0.2 / br) / (0.5 / 0.8 * 0.5 / st)).toFixed(3), scrape: +((0.2 / sc) / (0.5 / 0.8 * 0.5 / st)).toFixed(3) };
  console.log(inst.padEnd(10), 'strike', st.toFixed(4), 'rub', rb.toFixed(4), 'breathe', br.toFixed(4), 'scrape', sc.toFixed(4), '->', JSON.stringify(out[inst]));
}
require('fs').writeFileSync(__dirname + '/calib.json', JSON.stringify(out, null, 1));
