// node build.js : builds resonant-elements.html, one self-contained page: the engine (formula-lab/elements/elements-dsp.js, the same file
// Mosaic and the plugin use), the instrument and preset data (taken from Mosaic's Elements controller and presets), the app and its styles.
const fs = require('fs'), path = require('path');
const EL = path.join(__dirname, '../formula-lab/elements'), SRC = path.join(__dirname, 'src');
const dspSrc = fs.readFileSync(path.join(EL, 'elements-dsp.js'), 'utf8');
const DSP = require(path.join(EL, 'elements-dsp.js'));

// Mosaic's controller, run with stand-ins, gives SPACES, DEF, ORDER and ABOUT
const win = { ResonantElementsDSP: DSP };
new Function('window', 'document', 'setInterval', 'navigator', 'performance', fs.readFileSync(path.join(EL, 'elements-controller.js'), 'utf8'))(win, {}, () => 0, {}, { now: () => 0 });
const E = win.MosaicElements;
// Mosaic's Elements presets, run with stand-ins: name, settings and SPACE of each
const presetList = new Function('window', 'preset', 'return [' + fs.readFileSync(path.join(EL, 'presets.js'), 'utf8') + '];')(
  { MosaicElements: E }, (name, fn) => { const s = { fx: {} }; fn(s); return { name, lab: s.elementsLab }; });
// the standalone's own presets (new instruments), same shape
const extra = fs.existsSync(path.join(SRC, 'presets.json')) ? JSON.parse(fs.readFileSync(path.join(SRC, 'presets.json'), 'utf8')) : [];
const PRESETS = presetList.concat(extra.map((p) => ({ name: p.name, lab: Object.assign({}, E.DEF, p.lab, { on: true, space: p.space }) })));
const ORDER = E.ORDER.concat(Object.keys(DSP.INSTRUMENTS).filter((k) => E.ORDER.indexOf(k) < 0));
const ABOUT = Object.assign({}, E.ABOUT, fs.existsSync(path.join(SRC, 'about.json')) ? JSON.parse(fs.readFileSync(path.join(SRC, 'about.json'), 'utf8')) : {});
const DATA = { SPACES: E.SPACES, DEF: E.DEF, ORDER, ABOUT, PRESETS, NAMES: Object.fromEntries(Object.entries(DSP.INSTRUMENTS).map(([k, I]) => [k, I.name])), HOLD_AUTO: DSP.HOLD_AUTO };

for (const bad of ['</script']) if (dspSrc.includes(bad)) throw new Error('engine contains ' + bad);
const shell = fs.readFileSync(path.join(SRC, 'shell.html'), 'utf8');
const out = shell
  .replace('/*STYLE*/', () => fs.readFileSync(path.join(SRC, 'style.css'), 'utf8'))
  .replace('/*DSP*/', () => dspSrc)
  .replace('/*DATA*/', () => 'window.RE_DATA = ' + JSON.stringify(DATA) + ';')
  .replace('/*APP*/', () => fs.readFileSync(path.join(SRC, 'app.js'), 'utf8'));
fs.writeFileSync(path.join(__dirname, 'resonant-elements.html'), out);
console.log('resonant-elements.html', out.length, 'bytes;', ORDER.length, 'instruments,', PRESETS.length, 'presets');
