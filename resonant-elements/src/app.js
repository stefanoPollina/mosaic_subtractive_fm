/* RESONANT ELEMENTS, standalone: the performance views (SURFACE, PADS, SCENES) and SETUP around the engine Mosaic and the plugin share
   (elements-dsp.js, run in an AudioWorklet), with its own SPACE (reverb and delay), keyboard, wheels and MIDI.
   Keys always play pitch; how they are played picks the gesture (HOLD, REPEAT, pressure, bend), as in Mosaic. */
(function () {
  'use strict';
  const D = window.RE_DATA, DSP = window.ResonantElementsDSP;
  const $ = (s) => document.querySelector(s);
  const el = (tag, cls, txt) => { const n = document.createElement(tag); if (cls) n.className = cls; if (txt != null) n.textContent = txt; return n; };
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const btn = (cls, txt, fn) => { const b = el('button', cls, txt); b.type = 'button'; if (fn) b.addEventListener('click', fn); return b; };
  const NUM = ['force', 'rate', 'size', 'material', 'decay', 'position', 'damp', 'beat', 'water'];
  const PKEYS = ['inst', 'excite', 'mallet', 'force', 'rate', 'octave', 'size', 'material', 'decay', 'position', 'damp', 'beat', 'water', 'level', 'voices', 'hold', 'holdT', 'repeatT', 'pressDepth', 'bendDepth', 'cutoff', 'reso'];
  const EXC = [['strike', 'STRIKE', 'one hit at key velocity'], ['flam', 'FLAM', 'a grace hit before each note'], ['roll', 'ROLL', 'held notes: a soft tremolo'], ['rub', 'RUB', 'held notes circle the rim'],
    ['scrape', 'SCRAPE', 'held notes drag across it'], ['breathe', 'BREATHE', 'air over the body while held']];

  // ---------------- state (kept in this browser) ----------------
  const defaultScenes = () => [['bowl', 'rub', 'temple'], ['gong', 'breathe', 'cave'], ['framedrum', 'strike', 'room'], ['oceandrum', 'breathe', 'open'], ['handpan', 'strike', 'room'], ['tingsha', 'strike', 'temple']]
    .filter((s) => D.NAMES[s[0]]).map(([inst, excite, space]) => Object.assign({}, D.DEF, DSP.INSTRUMENTS[inst].defaults, { inst, excite, space }));
  let S;
  try { S = JSON.parse(localStorage.getItem('resonant-elements') || 'null'); } catch (e) { S = null; }
  if (!S || !S.lab) S = { lab: Object.assign({}, D.DEF, { on: true, space: 'temple' }), view: 'surface', preset: '', scenes: defaultScenes(), a: 0, b: 1, morphTime: 1, stay: 4, bpm: 72, auto: false, latch: true, oct: 2, spaceAmt: 1 };
  S.lab = Object.assign({}, D.DEF, S.lab); S.auto = false; S.tone = { hp: (S.tone && S.tone.hp) || 0 };   // LOW CUT here; CUTOFF and RESO are the engine's (as in Mosaic and the plugin)
  const save = () => { try { localStorage.setItem('resonant-elements', JSON.stringify(S)); } catch (e) { /* private mode */ } };
  let saveT = 0; const saveSoon = () => { clearTimeout(saveT); saveT = setTimeout(save, 400); };

  // ---------------- audio ----------------
  let ctx = null, node = null, hpF, dry, wet, wetHp, wetLp, conv, dly, dlyFb, dlyWet, master, irKey = '';
  const post = (m) => { if (node) node.port.postMessage(m); };
  const params = () => { const p = {}; PKEYS.forEach((k) => { p[k] = S.lab[k]; }); p.repeat = S.lab.repeat === false ? 0 : 1; return p; };
  let paramsQueued = false;
  function sendParams() { if (paramsQueued) return; paramsQueued = true; requestAnimationFrame(() => { paramsQueued = false; post({ type: 'params', p: params() }); }); saveSoon(); }
  function impulse(decay, seed) {
    const len = Math.floor(ctx.sampleRate * Math.min(8, Math.max(0.3, decay * 1.1))), b = ctx.createBuffer(2, len, ctx.sampleRate);
    let s = seed >>> 0;
    for (let ch = 0; ch < 2; ch++) { const d = b.getChannelData(ch); for (let i = 0; i < len; i++) { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; const t = i / ctx.sampleRate; d[i] = (s / 2147483648 - 1) * Math.exp(-6.9 * t / decay) * (t < 0.012 ? t / 0.012 : 1); } }
    return b;
  }
  const hpHz = (x) => 20 * Math.pow(1200 / 20, x);
  function applyTone() { if (!ctx || !hpF) return; hpF.frequency.setTargetAtTime(hpHz(S.tone.hp), ctx.currentTime, 0.02); hpF.Q.value = 0.7; }
  function applySpace() {
    if (!ctx) return;
    const fx = (D.SPACES[S.lab.space] || D.SPACES.room).fx, now = ctx.currentTime, k = S.spaceAmt;
    const key = fx.reverbDecay.toFixed(2);
    if (key !== irKey) { irKey = key; conv.buffer = impulse(fx.reverbDecay, 99); }
    wet.gain.setTargetAtTime(fx.reverbWet * 1.6 * k, now, 0.05);
    wetHp.frequency.setTargetAtTime(fx.rvToneOn ? fx.rvHp : 20, now, 0.05); wetLp.frequency.setTargetAtTime(fx.rvToneOn ? fx.rvLp : 20000, now, 0.05);
    dly.delayTime.setTargetAtTime(fx.delayTime, now, 0.05); dlyFb.gain.setTargetAtTime(fx.delayFb, now, 0.05); dlyWet.gain.setTargetAtTime(fx.delayWet * k, now, 0.05);
  }
  async function start() {
    if (ctx) return;
    ctx = new (window.AudioContext || window.webkitAudioContext)({ latencyHint: 'interactive' });
    const src = document.scripts[0].textContent, url = URL.createObjectURL(new Blob([src], { type: 'application/javascript' }));
    try { await ctx.audioWorklet.addModule(url); }   // a blob: URL first, then a data: URL (some file previews block blob: modules)
    catch (e) { await ctx.audioWorklet.addModule('data:application/javascript;base64,' + btoa(unescape(encodeURIComponent(src)))); }
    finally { URL.revokeObjectURL(url); }
    node = new AudioWorkletNode(ctx, 'resonant-elements', { numberOfInputs: 0, numberOfOutputs: 1, outputChannelCount: [2] });
    master = ctx.createGain(); master.gain.value = 0.9;
    const lim = ctx.createDynamicsCompressor(); lim.threshold.value = -3; lim.knee.value = 3; lim.ratio.value = 12; lim.attack.value = 0.002; lim.release.value = 0.2;
    dry = ctx.createGain(); wet = ctx.createGain(); wetHp = ctx.createBiquadFilter(); wetHp.type = 'highpass'; wetLp = ctx.createBiquadFilter(); wetLp.type = 'lowpass';
    conv = ctx.createConvolver(); dly = ctx.createDelay(2); dlyFb = ctx.createGain(); dlyWet = ctx.createGain();
    // LOW CUT before the space (CUTOFF and RESO are in the engine)
    hpF = ctx.createBiquadFilter(); hpF.type = 'highpass'; const shape = hpF;
    node.connect(hpF); applyTone();
    shape.connect(dry); dry.connect(master);
    shape.connect(wetHp); wetHp.connect(wetLp); wetLp.connect(conv); conv.connect(wet); wet.connect(master);
    shape.connect(dly); dly.connect(dlyFb); dlyFb.connect(dly); dly.connect(dlyWet); dlyWet.connect(master);
    master.connect(lim); lim.connect(ctx.destination);
    applySpace(); post({ type: 'params', p: params() }); post({ type: 'expr', press: 0, bend: 0, time: 0 });
    $('#audio').textContent = 'AUDIO ON · ' + Math.round(ctx.sampleRate / 100) / 10 + ' kHz'; $('#audio').classList.add('on');
    startMidi();
  }

  // ---------------- playing ----------------
  let nextId = 1; const live = { wheel: 0, touch: 0, surf: 0, bend: 0, vel: 0, down: 0, held: 0 };
  const press = () => Math.max(live.wheel, live.touch, live.surf);
  function noteOn(note, vel) { if (!ctx) return 0; const id = nextId++; post({ type: 'on', id, note, vel, time: 0 }); live.vel = vel; live.down = performance.now(); live.held++; return id; }
  function noteOff(id) { if (!id) return; post({ type: 'off', id, time: 0 }); live.held = Math.max(0, live.held - 1); if (!live.held) live.down = 0; }
  const sendPress = () => post({ type: 'expr', press: press(), time: 0 });
  const sendBend = () => post({ type: 'expr', bend: live.bend, time: 0 });
  const choke = () => { post({ type: 'choke' }); live.held = 0; live.down = 0; };
  let lastNote = 48;

  // ---------------- setting things ----------------
  const paints = [];
  const paintAll = () => paints.forEach((f) => f());
  function set(k, v, quiet) { S.lab[k] = v; if (k === 'space') applySpace(); sendParams(); if (!quiet) paintAll(); }
  function setInst(inst) { Object.assign(S.lab, DSP.INSTRUMENTS[inst].defaults, { inst, mallet: 'auto', octave: 0 }); sendParams(); paintAll(); }
  function loadPreset(name) {
    const p = D.PRESETS.find((x) => x.name === name); if (!p) return;
    S.preset = name; S.lab = Object.assign({}, D.DEF, p.lab, { on: true }); applySpace(); sendParams(); paintAll();
  }

  // ---------------- header: presets, views; the strip: INSTRUMENT and SPACE (on every view) ----------------
  const presetSel = $('#preset');
  const groups = {};
  D.PRESETS.forEach((p) => { const inst = p.lab.inst; (groups[inst] = groups[inst] || []).push(p); });
  presetSel.append(el('option', '', '— presets —'));
  D.ORDER.forEach((inst) => { if (!groups[inst]) return; const g = el('optgroup'); g.label = D.NAMES[inst]; groups[inst].forEach((p) => { const o = el('option', '', p.name.replace(/^.*? — /, '')); o.value = p.name; g.append(o); }); presetSel.append(g); });
  presetSel.addEventListener('change', () => loadPreset(presetSel.value));
  const step = (d) => { const names = D.PRESETS.map((p) => p.name); const i = names.indexOf(S.preset); loadPreset(names[(i + d + names.length) % names.length]); };
  $('#prev').addEventListener('click', () => step(-1)); $('#next').addEventListener('click', () => step(1));
  paints.push(() => { presetSel.value = S.preset || ''; if (presetSel.selectedIndex < 0) presetSel.selectedIndex = 0; });
  const instSel = $('#inst');
  D.ORDER.forEach((k) => { const o = el('option', '', D.NAMES[k]); o.value = k; instSel.append(o); });
  instSel.addEventListener('change', () => { S.preset = ''; setInst(instSel.value); });
  paints.push(() => { instSel.value = S.lab.inst; instSel.title = D.ABOUT[S.lab.inst] || ''; });
  const spaceSel = $('#space');
  Object.keys(D.SPACES).forEach((k) => { const o = el('option', '', D.SPACES[k].label); o.value = k; spaceSel.append(o); });
  spaceSel.addEventListener('change', () => set('space', spaceSel.value));
  paints.push(() => { spaceSel.value = S.lab.space; });
  const views = [['setup', 'SETUP'], ['surface', 'SURFACE'], ['pads', 'PADS'], ['scenes', 'SCENES']];
  const nav = $('.views'); const main = $('#views'); const viewNodes = {};
  views.forEach(([k, label]) => { const b = btn('', label, () => { S.view = k; saveSoon(); paintAll(); }); b.dataset.k = k; nav.append(b); });
  paints.push(() => { nav.querySelectorAll('button').forEach((b) => b.classList.toggle('on', b.dataset.k === S.view)); Object.entries(viewNodes).forEach(([k, n]) => n.classList.toggle('on', k === S.view)); });

  // ---- a dial: drag up / down (Shift: fine), mouse wheel, arrow keys; double-click resets
  function dial(name, get, setv, fmt, o) {
    o = Object.assign({ min: 0, max: 1, step: 0, def: 0 }, o || {});
    const d = el('div', 'dial'); d.tabIndex = 0; d.setAttribute('role', 'slider'); d.setAttribute('aria-label', name); if (o.tip) d.title = o.tip;
    d.innerHTML = '<svg viewBox="0 0 48 48" aria-hidden="true"><path class="tr" d="M10.7 37.3 A19 19 0 1 1 37.3 37.3"/><path class="ar"/><line class="pt" x1="24" y1="24" x2="24" y2="9"/></svg>';
    const v = el('b'), l = el('span', 'lab', name); d.append(v, l);
    const ar = d.querySelector('.ar'), pt = d.querySelector('.pt');
    const norm = (x) => (x - o.min) / (o.max - o.min);
    const put = (x) => { x = clamp(x, o.min, o.max); if (o.step) x = Math.round(x / o.step) * o.step; setv(x); paint(); };
    function paint() {
      const x = get(), k = clamp(norm(x), 0, 1), a0 = -135, a = a0 + 270 * k, rad = (g) => (g - 90) * Math.PI / 180;
      const p = (g) => [24 + 19 * Math.cos(rad(g)), 24 + 19 * Math.sin(rad(g))];
      const [x0, y0] = p(a0), [x1, y1] = p(a);
      ar.setAttribute('d', k > 0.001 ? `M${x0.toFixed(2)} ${y0.toFixed(2)} A19 19 0 ${270 * k > 180 ? 1 : 0} 1 ${x1.toFixed(2)} ${y1.toFixed(2)}` : '');
      pt.setAttribute('transform', `rotate(${a} 24 24)`); v.textContent = fmt(x); d.setAttribute('aria-valuetext', fmt(x));
    }
    let y = null, start = 0;
    d.addEventListener('pointerdown', (e) => { d.setPointerCapture(e.pointerId); y = e.clientY; start = get(); });
    d.addEventListener('pointermove', (e) => { if (y == null) return; put(start + (y - e.clientY) / (e.shiftKey ? 600 : 150) * (o.max - o.min)); });
    d.addEventListener('pointerup', () => { y = null; }); d.addEventListener('pointercancel', () => { y = null; });
    d.addEventListener('dblclick', () => put(o.def));
    d.addEventListener('wheel', (e) => { e.preventDefault(); put(get() - Math.sign(e.deltaY) * (o.step || (o.max - o.min) / 50)); }, { passive: false });
    d.addEventListener('keydown', (e) => { const s = o.step || (o.max - o.min) / 50; if (e.key === 'ArrowUp' || e.key === 'ArrowRight') { put(get() + s); e.preventDefault(); } if (e.key === 'ArrowDown' || e.key === 'ArrowLeft') { put(get() - s); e.preventDefault(); } });
    paints.push(paint); return d;
  }

  // ---------------- shared parts (the same as Mosaic's RESONANT page) ----------------
  const pct = (x) => Math.round(x * 100) + '%';
  const engCut = (x) => 60 * Math.pow(200, x);
  // every dial, once: range, read-out, hover text; k: a setting of the engine (S.lab), or a function pair for the rest
  const DL = {
    force: ['FORCE', 0, 1, 0, pct, 'How hard each note is played (key velocity scales it).'],
    holdT: ['HOLD TIME', 0.1, 2, 0, (x) => x.toFixed(2) + ' s', 'A key held this long goes on into the HOLD gesture.'],
    repeatT: ['ROLL GAP', 0.05, 0.5, 0, (x) => Math.round(x * 1000) + ' ms', 'The same key again within this gap rolls while held.'],
    pressDepth: ['PRESSURE', 0, 2, 0, (x) => '×' + x.toFixed(2), 'How much the mod wheel, aftertouch or circling on the SURFACE press into the sound.'],
    bendDepth: ['BEND', 0, 2, 0, (x) => '±' + Math.round(x * 50) + '%', 'How far pitch bend moves POSITION.'],
    rate: ['RATE', 0, 1, 0, (x) => (3 * Math.pow(2, x * 3)).toFixed(x < 0.5 ? 1 : 0) + '/s', 'Speed of rolls and of RUB and SCRAPE strokes.'],
    octave: ['OCTAVE', -3, 2, 1, (x) => (x > 0 ? '+' : '') + x, 'Pitch in octaves.'],
    size: ['SIZE', 0, 1, 0, (x) => (x < 0.45 ? 'SMALL' : x > 0.55 ? 'LARGE' : 'KEY'), 'A smaller or larger body: higher and shorter, or lower and longer (centre = the key).'],
    material: ['MATERIAL', 0, 1, 0, (x) => (x < 0.34 ? 'SOFT' : x > 0.66 ? 'HARD' : 'MID'), 'Soft materials lose their highs quickly; hard ones ring bright.'],
    decay: ['DECAY', 0, 1, 0, (x) => '×' + Math.pow(2, (x - 0.5) * 4).toFixed(x < 0.25 ? 2 : 1), 'How long it rings.'],
    position: ['POSITION', 0, 1, 0, (x) => (x < 0.34 ? 'CENTRE' : x > 0.66 ? 'EDGE' : 'MID'), 'Where it is struck: the centre is deep, the edge bright.'],
    damp: ['DAMP', 0, 1, 0, (x) => (x < 0.02 ? 'FREE' : pct(x)), 'A hand muting it when the key is released.'],
    beat: ['BEAT', 0, 1, 0, (x) => '×' + (x <= 0.5 ? x * 2 : 1 + (x - 0.5) * 6).toFixed(1), 'The slow wobble of paired tones.'],
    water: ['WATER', 0, 1, 0, (x) => (x < 0.02 ? 'DRY' : pct(x)), 'Water moving inside it (the pitch sways).'],
    cutoff: ['CUTOFF', 0, 1, 0, (x) => (x >= 0.999 ? 'OPEN' : engCut(x) >= 1000 ? (engCut(x) / 1000).toFixed(1) + 'k' : Math.round(engCut(x)) + ' Hz'), 'A low-pass on everything it plays: 60 Hz to 12 kHz, then OPEN.'],
    reso: ['RESO', 0, 1, 0, pct, 'Resonance at the CUTOFF: a ringing peak.'],
    level: ['LEVEL', 0, 1.5, 0, pct, 'Output level.'],
    voices: ['VOICES', 1, 8, 1, String, 'How many notes ring at once.']
  };
  const dialOf = (k) => { const [n, min, max, stp, fmt, tip] = DL[k]; return dial(n, () => S.lab[k], (x) => set(k, x, true), fmt, { min, max, step: stp, def: D.DEF[k] != null ? D.DEF[k] : min, tip }); };
  const extra = {
    lowcut: () => dial('LOW CUT', () => S.tone.hp, (x) => { S.tone.hp = x; applyTone(); saveSoon(); }, (x) => Math.round(hpHz(x)) + ' Hz', { def: 0, tip: 'A high-pass before the SPACE: thins out the lows.' }),
    spaceAmt: () => dial('SPACE', () => S.spaceAmt / 1.5, (x) => { S.spaceAmt = x * 1.5; applySpace(); saveSoon(); }, (x) => pct(x * 1.5), { def: 1 / 1.5, tip: 'How much of the SPACE (reverb and delay) is heard.' })
  };
  const dials = (parent, keys, cols) => { const box = el('div', 'dials'); box.style.setProperty('--cols', cols || keys.length); keys.forEach((k) => box.append(extra[k] ? extra[k]() : dialOf(k))); parent.append(box); return box; };
  const card = (cls, title, hint) => { const c = el('section', 'card ' + (cls || '')); const h = el('h3', '', title); if (hint) h.title = hint; c.append(h); return [c, h]; };
  const segs = (key, options, cls) => { const r = el('div', 'segs' + (cls ? ' ' + cls : '')); const bs = options.map(([k, n]) => { const b = btn('', n, () => set(key, k)); b.dataset.k = k; r.append(b); return b; }); paints.push(() => bs.forEach((b) => b.classList.toggle('on', b.dataset.k === String(S.lab[key])))); return r; };
  const labRow = (name, node) => { const r = el('div', 'row stack'); r.append(el('span', 'lab', name), node); return r; };

  function meters() {
    const box = el('div', 'meters'); const m = {};
    [['vel', 'VELOCITY'], ['held', 'HELD'], ['press', 'PRESSURE'], ['bend', 'BEND → POSITION']].forEach(([k, n]) => { const d = el('div', 'meter'), b = el('b', '', '–'), i = el('i'); d.append(el('span', 'lab', n), b, i); box.append(d); m[k] = { b, i }; });
    setInterval(() => {
      if (!box.offsetParent) return;
      const hg = S.lab.hold === 'auto' ? (D.HOLD_AUTO[S.lab.inst] || 'none') : S.lab.hold, ht = +S.lab.holdT || 0.5;
      m.vel.b.textContent = live.vel ? String(live.vel) : '–'; m.vel.i.style.width = live.vel / 1.27 + '%';
      const t = live.down ? (performance.now() - live.down) / 1000 : 0;
      m.held.b.textContent = !t ? (hg === 'none' ? 'strike only' : '→ ' + hg.toUpperCase() + ' at ' + ht.toFixed(2) + ' s') : t.toFixed(1) + ' s' + (t >= ht ? ' → ' + (hg === 'none' ? 'ringing' : hg.toUpperCase()) : '');
      m.held.i.style.width = (t ? Math.min(100, t / ht * 100) : 0) + '%';
      const p = press(); m.press.b.textContent = pct(p); m.press.i.style.width = p * 100 + '%';
      const pos = clamp(S.lab.position + 0.5 * (S.lab.bendDepth == null ? 1 : S.lab.bendDepth) * live.bend, 0, 1);
      m.bend.b.textContent = (pos < 0.34 ? 'CENTRE' : pos > 0.66 ? 'EDGE' : 'MID') + ' ' + pct(pos); m.bend.i.style.width = pos * 100 + '%';
    }, 90);
    return box;
  }
  // PLAYING: one panel, the same on SETUP, PADS and SCENES
  function playPanel() {
    const [c] = card('playing', 'PLAYING', 'Keys play pitch; how you play picks the gesture. Velocity sets the force. A strike held past HOLD TIME goes on into the HOLD gesture (AUTO: the instrument\'s own). The same key again within the ROLL GAP rolls while held. Mod wheel or aftertouch: pressure. Pitch bend: POSITION.');
    const r = el('div', 'row'); r.append(el('span', 'lab', 'HOLD →'), segs('hold', ['auto', 'none', 'roll', 'rub', 'scrape', 'breathe'].map((k) => [k, k.toUpperCase()]), 'even'));
    const rep = btn('switch', 'REPEAT ROLLS', () => set('repeat', S.lab.repeat === false)); r.append(rep);
    paints.push(() => rep.classList.toggle('on', S.lab.repeat !== false));
    c.append(r, meters()); return c;
  }
  // PERFORM: the live dials, SUSTAIN and CHOKE: the same on SURFACE, PADS and SCENES
  let susOn = false; const susBtns = [];
  const setSus = (on) => { susOn = on; susBtns.forEach((b) => b.classList.toggle('on', on)); post({ type: 'sustain', on, time: 0 }); };
  function performCol() {
    const [c] = card('perform', 'PERFORM', 'The dials worth playing live. They are the same settings as on SETUP.');
    dials(c, ['force', 'position', 'damp', 'water', 'cutoff', 'reso'], 2);
    const bb = el('div', 'bigbtns');
    const sus = btn('', 'SUSTAIN', () => setSus(!susOn)); sus.title = 'Notes ring on after release (like the sustain pedal).'; susBtns.push(sus);
    const ch = btn('choke', 'CHOKE', choke); ch.title = 'A hand stops everything ringing.';
    bb.append(sus, ch); c.append(bb); return c;
  }
  // a PERFORM view: its main area on the left, PERFORM on the right
  const makeView = (k) => { const v = el('section', 'view v-' + k); const m = el('div', 'vmain'); v.append(m, performCol()); viewNodes[k] = v; main.append(v); return [v, m]; };

  // ---------------- SETUP ----------------
  {
    const v = el('section', 'view v-setup'); viewNodes.setup = v;
    const [exc] = card('excite', 'EXCITE', 'How it is played. FLAM: a grace hit first. ROLL: hits while held, at RATE. RUB, SCRAPE and BREATHE sound while held.');
    exc.append(labRow('GESTURE', segs('excite', EXC.map((x) => [x[0], x[1]]), 'even')), labRow('MALLET', segs('mallet', [['auto', 'AUTO'], ['felt', 'FELT'], ['rubber', 'RUBBER'], ['wood', 'WOOD'], ['hand', 'HAND'], ['finger', 'FINGER']], 'even')));
    exc.lastChild.title = 'What strikes it. AUTO: the instrument\'s own.';
    dials(exc, ['force', 'rate', 'holdT', 'repeatT', 'pressDepth', 'bendDepth'], 3);
    const [body] = card('body', 'BODY', 'Every dial moves sounding notes too.');
    dials(body, ['octave', 'size', 'material', 'decay', 'position', 'damp', 'beat', 'water'], 4);
    const [tone] = card('tone', 'TONE');
    dials(tone, ['cutoff', 'reso', 'lowcut', 'level', 'spaceAmt', 'voices'], 3);
    const pl = playPanel(); pl.classList.add('span');
    v.append(exc, body, tone, pl); main.append(v);
  }

  // ---------------- SURFACE ----------------
  {
    const [v, m] = makeView('surface');
    const [c, h] = card('surfcard', 'PLAYING SURFACE'); const tag = el('span', 'tag', 'TAP'); const sub = el('span', 'lab', ''); h.append(sub, tag);
    const surf = el('div', 'surf'); const cv = el('canvas'); surf.append(cv);
    surf.setAttribute('role', 'application'); surf.setAttribute('aria-label', 'Playing surface: tap to strike, hold to let it go on into its held gesture, circle to press harder, two fingers to roll');
    surf.title = 'TAP: strike (the last key played) · HOLD: goes on into its HOLD gesture · CIRCLE: faster = more pressure · TWO FINGERS: roll';
    c.append(surf); m.append(c);
    paints.push(() => { sub.textContent = (D.NAMES[S.lab.inst] || '').toUpperCase() + ' · ' + noteName(lastNote); });
    const touches = new Map(); let ripples = [], lastPos = null, speed = 0;
    function geom() { const r = surf.getBoundingClientRect(); const R = Math.min(r.width, r.height) * 0.46; return { r, R, cx: r.width / 2, cy: r.height / 2 }; }
    function radial(e) { const g = geom(); const x = e.clientX - g.r.left - g.cx, y = e.clientY - g.r.top - g.cy; return { x, y, d: Math.min(1, Math.hypot(x, y) / g.R), a: Math.atan2(y, x) }; }
    surf.addEventListener('pointerdown', (e) => {
      if (!ctx) return; surf.setPointerCapture(e.pointerId); const p = radial(e);
      set('position', +p.d.toFixed(3), true);
      const vel = Math.round(e.pressure && e.pointerType === 'pen' ? 40 + 87 * e.pressure : 70 + 50 * (1 - Math.abs(p.d - 0.6)));
      const id = noteOn(lastNote, clamp(vel, 1, 127));
      if (touches.size >= 1) { tag.textContent = 'ROLL'; const id2 = noteOn(lastNote, clamp(vel - 10, 1, 127)); touches.set(e.pointerId, { id, id2, p }); } else { tag.textContent = 'STRIKE'; touches.set(e.pointerId, { id, p }); }
      ripples.push({ x: p.x, y: p.y, t: performance.now(), s: vel / 127 }); lastPos = p; speed = 0;
    });
    surf.addEventListener('pointermove', (e) => {
      const t = touches.get(e.pointerId); if (!t) return; const p = radial(e);
      if (lastPos) { let da = p.a - lastPos.a; if (da > Math.PI) da -= 2 * Math.PI; if (da < -Math.PI) da += 2 * Math.PI; speed = speed * 0.85 + Math.abs(da) * 0.15 * 60; }
      live.surf = clamp(speed / 6, 0, 1); sendPress(); set('position', +p.d.toFixed(3), true); lastPos = p; t.p = p;
    });
    const up = (e) => { const t = touches.get(e.pointerId); if (!t) return; noteOff(t.id); if (t.id2) noteOff(t.id2); touches.delete(e.pointerId); if (!touches.size) { live.surf = 0; sendPress(); tag.textContent = 'TAP'; } };
    surf.addEventListener('pointerup', up); surf.addEventListener('pointercancel', up);
    function draw() {
      requestAnimationFrame(draw); if (!v.classList.contains('on')) return;
      const g = geom(), dpr = window.devicePixelRatio || 1; if (cv.width !== Math.round(g.r.width * dpr) || cv.height !== Math.round(g.r.height * dpr)) { cv.width = Math.round(g.r.width * dpr); cv.height = Math.round(g.r.height * dpr); }
      const c2 = cv.getContext('2d'); c2.setTransform(dpr, 0, 0, dpr, 0, 0); c2.clearRect(0, 0, g.r.width, g.r.height);
      c2.strokeStyle = 'rgba(226,168,74,.55)'; c2.lineWidth = 2; c2.beginPath(); c2.arc(g.cx, g.cy, g.R, 0, 7); c2.stroke();
      c2.strokeStyle = '#3a3d42'; c2.lineWidth = 1; [0.75, 0.5, 0.25].forEach((k) => { c2.beginPath(); c2.arc(g.cx, g.cy, g.R * k, 0, 7); c2.stroke(); });
      c2.fillStyle = 'rgba(160,165,175,.75)'; c2.font = '10px sans-serif'; c2.textAlign = 'center'; c2.fillText('CENTRE', g.cx, g.cy + 4); c2.fillText('EDGE', g.cx, g.cy - g.R - 6);
      const now = performance.now(); ripples = ripples.filter((r) => now - r.t < 1600);
      ripples.forEach((r) => { const k = (now - r.t) / 1600; c2.strokeStyle = `rgba(226,168,74,${(1 - k) * 0.8 * (0.4 + r.s)})`; c2.lineWidth = 2; c2.beginPath(); c2.arc(g.cx + r.x, g.cy + r.y, 8 + k * 90, 0, 7); c2.stroke(); });
      touches.forEach((t) => { c2.fillStyle = '#e2a84a'; c2.shadowColor = 'rgba(226,168,74,.7)'; c2.shadowBlur = 18; c2.beginPath(); c2.arc(g.cx + t.p.x, g.cy + t.p.y, 12 + live.surf * 10, 0, 7); c2.fill(); c2.shadowBlur = 0; });
      const pos = clamp(S.lab.position + 0.5 * live.bend, 0, 1); c2.strokeStyle = 'rgba(110,224,210,.5)'; c2.setLineDash([4, 5]); c2.beginPath(); c2.arc(g.cx, g.cy, Math.max(2, g.R * pos), 0, 7); c2.stroke(); c2.setLineDash([]);
    }
    requestAnimationFrame(draw);
  }

  // ---------------- PADS ----------------
  {
    const [, m] = makeView('pads');
    const [c, h] = card('padcard', 'GESTURE PADS', 'Keys play pitch; the pads choose how each note is played. LATCH: stays on. HOLD: only while the pad is held.');
    const modes = el('div', 'segs right'); const lb = btn('', 'LATCH', () => { S.latch = true; paintAll(); saveSoon(); }), hb = btn('', 'HOLD', () => { S.latch = false; paintAll(); saveSoon(); });
    modes.append(lb, hb); h.append(modes);
    paints.push(() => { lb.classList.toggle('on', S.latch); hb.classList.toggle('on', !S.latch); });
    const pads = el('div', 'pads'); const padEls = [];
    const mk = (cls, small, big, what) => { const p = btn('pad ' + cls); p.append(el('small', '', small), el('b', '', big)); p.title = what; pads.append(p); return p; };
    EXC.forEach(([k, name, what]) => {
      let before = null; const p = mk('', 'GESTURE', name, what); p.dataset.k = k;
      p.addEventListener('pointerdown', () => { if (!S.latch) before = S.lab.excite; set('excite', k); });
      const rel = () => { if (!S.latch && before) { set('excite', before); before = null; } }; p.addEventListener('pointerup', rel); p.addEventListener('pointerleave', rel);
      padEls.push(p);
    });
    // a latched or held pad for a setting: on = v, off = back to what it was
    const setPad = (small, big, what, key, onV, isOn) => {
      let before = null; const p = mk('alt', small, big, what);
      p.addEventListener('pointerdown', () => { if (S.latch) set(key, isOn() ? 0 : onV); else { before = S.lab[key]; set(key, onV); } });
      const rel = () => { if (!S.latch && before != null) { set(key, before); before = null; } }; p.addEventListener('pointerup', rel); p.addEventListener('pointerleave', rel);
      paints.push(() => p.classList.toggle('on', isOn())); return p;
    };
    setPad('WATER', 'SWIRL', 'Water moves inside it.', 'water', 0.7, () => S.lab.water > 0.05);
    setPad('HAND', 'MUTE', 'A hand resting on it: notes stop on release.', 'damp', 0.85, () => S.lab.damp > 0.5);
    paints.push(() => { padEls.forEach((p) => { const on = p.dataset.k === S.lab.excite; p.classList.toggle('on', on); p.querySelector('small').textContent = on ? (S.latch ? 'LATCHED' : 'WHILE HELD') : 'GESTURE'; }); });
    c.append(pads); m.append(c, playPanel());
  }

  // ---------------- SCENES ----------------
  {
    const [v, m] = makeView('scenes');
    const [top, h] = card('scenecard', 'SCENES', 'Each scene: an instrument, how it is played and its space. Pick the next, then MORPH or GO.');
    const saveB = btn('small right', 'SAVE CURRENT AS B', () => { S.scenes[S.b] = Object.assign({}, S.lab); saveSoon(); paintAll(); }); saveB.title = 'Store the current settings as the next scene (B).';
    h.append(saveB);
    const row = el('div', 'scenes'); top.append(row);
    const sceneEls = S.scenes.map((sc, i) => { const b = btn('scene', null, () => { if (i !== S.a) { S.b = i; morphTo(0); paintAll(); saveSoon(); } }); b.append(el('small'), el('b'), el('span')); row.append(b); return b; });
    const desc = (sc) => sc.excite.toUpperCase() + ' · ' + ((D.SPACES[sc.space] || {}).label || '').toUpperCase();
    // the morph from A (NOW) to B (NEXT): the slider, its timings, the phase, GO and AUTO-ADVANCE
    const M = el('div', 'mcard'); const mf = el('div', 'mf'); const mA = el('span'), mv = el('span'), mB = el('span'); mf.append(mA, mv, mB);
    const morph = el('input'); morph.id = 'morph'; morph.type = 'range'; morph.min = 0; morph.max = 1; morph.step = 0.001; morph.setAttribute('aria-label', 'Morph from A to B');
    morph.addEventListener('input', () => { run = null; morphTo(+morph.value); });
    const pick = (opts, get, setv) => { const r = el('div', 'segs even'); const bs = opts.map(([bars, n]) => { const b = btn('', n, () => { setv(bars); paintAll(); saveSoon(); }); b.dataset.b = bars; r.append(b); return b; }); paints.push(() => bs.forEach((b) => b.classList.toggle('on', +b.dataset.b === get()))); return r; };
    const t1 = el('div', 'row stack'); t1.append(el('span', 'lab', 'MORPH'), pick([[0, 'NOW'], [1, '1 BAR'], [4, '4 BARS'], [16, '16 BARS']], () => S.morphTime, (b) => { S.morphTime = b; })); t1.title = 'How long GO takes to morph from A to B.';
    const t2 = el('div', 'row stack'); t2.append(el('span', 'lab', 'STAY'), pick([[1, '1 BAR'], [4, '4 BARS'], [8, '8 BARS'], [16, '16 BARS']], () => S.stay || 4, (b) => { S.stay = b; })); t2.title = 'With AUTO-ADVANCE: how long each scene stays before morphing on.';
    const bpmD = dial('BPM', () => S.bpm, (x) => { S.bpm = x; saveSoon(); }, (x) => String(Math.round(x)), { min: 30, max: 240, step: 1, def: 72, tip: 'The tempo the bars are counted in.' });
    const phase = el('div', 'phase'); const phI = el('i'), phT = el('span', '', 'READY'); phase.append(phI, phT);
    const go = el('div', 'bigbtns gocell'); const goB = btn('primary', 'GO ▸ B', () => runGo(true));
    const autoB = btn('', 'AUTO-ADVANCE', () => { S.auto = !S.auto; saveSoon(); if (S.auto) { if (!run) startStay(); } else if (run && run.kind === 'stay') stop(); paintAll(); }); autoB.title = 'Stay, morph on to the next scene, and repeat.';
    go.append(goB, autoB);
    const times = el('div', 'times'); times.append(t1, t2, bpmD);
    M.append(mf, morph, times, phase, go); top.append(M);
    m.append(top, playPanel());
    let morphV = 0, run = null;   // run: { kind: 'morph' | 'stay', t0, secs, from }
    const ease = (k) => k * k * (3 - 2 * k);
    function lerpLab(a, b, k) {
      const o = Object.assign({}, k < 0.5 ? a : b), e = ease(k);
      NUM.forEach((n) => { o[n] = a.inst === b.inst ? a[n] + (b[n] - a[n]) * e : (k < 0.5 ? a[n] : b[n]); });
      o.level = a.level + (b.level - a.level) * e; return o;
    }
    function morphTo(k) {
      morphV = k; const a = S.scenes[S.a], b = S.scenes[S.b]; if (!a || !b) return; S.preset = '';
      const was = S.lab.space; S.lab = Object.assign({}, S.lab, lerpLab(a, b, k), { on: true });
      if (S.lab.space !== was) applySpace();
      sendParams(); paintAll();
    }
    const barSecs = (bars) => bars * 4 * 60 / S.bpm;
    function stop() { run = null; phI.style.width = '0'; phT.textContent = 'READY'; }
    function arrive() { S.a = S.b; S.b = (S.b + 1) % S.scenes.length; if (S.b === S.a) S.b = (S.b + 1) % S.scenes.length; morphV = 0; saveSoon(); paintAll(); }
    function runGo(now) {
      if (run && run.kind === 'morph') { if (now) { morphTo(1); arrive(); } }
      run = { kind: 'morph', t0: performance.now(), secs: S.morphTime ? barSecs(S.morphTime) : 0.08, from: morphV };
    }
    function startStay() { run = { kind: 'stay', t0: performance.now(), secs: barSecs(S.stay || 4) }; }
    (function tick() {
      requestAnimationFrame(tick); if (!run) return;
      const k = Math.min(1, (performance.now() - run.t0) / 1000 / run.secs);
      if (run.kind === 'morph') {
        morphTo(run.from + (1 - run.from) * k); phT.textContent = 'MORPHING → ' + (D.NAMES[S.scenes[S.b].inst] || '').toUpperCase() + ' · ' + Math.round(k * 100) + '%'; phI.style.width = k * 100 + '%';
        if (k >= 1) { arrive(); if (S.auto) startStay(); else stop(); }
      } else {
        const left = run.secs * (1 - k); phT.textContent = 'STAYING · NEXT ' + (D.NAMES[S.scenes[S.b].inst] || '').toUpperCase() + ' IN ' + left.toFixed(left < 10 ? 1 : 0) + ' s'; phI.style.width = k * 100 + '%';
        if (k >= 1) { if (S.auto) runGo(false); else stop(); }
      }
    })();
    paints.push(() => {
      sceneEls.forEach((b, i) => { const sc = S.scenes[i]; b.className = 'scene' + (i === S.a ? ' a' : i === S.b ? ' b' : ''); b.children[0].textContent = i === S.a ? 'NOW · A' : i === S.b ? 'NEXT · B' : 'SCENE ' + (i + 1); b.children[1].textContent = D.NAMES[sc.inst]; b.children[2].textContent = desc(sc); });
      mA.textContent = 'A · ' + (D.NAMES[S.scenes[S.a].inst] || '').toUpperCase(); mB.textContent = (D.NAMES[S.scenes[S.b].inst] || '').toUpperCase() + ' · B';
      morph.value = morphV; mv.textContent = 'MORPH ' + Math.round(morphV * 100) + '%'; autoB.classList.toggle('on', !!S.auto);
    });
  }

  // ---------------- keyboard, wheels, computer keys, MIDI ----------------
  const NN = ['C', 'C♯', 'D', 'D♯', 'E', 'F', 'F♯', 'G', 'G♯', 'A', 'A♯', 'B'];
  function noteName(n) { return NN[n % 12] + (Math.floor(n / 12) - 2); }
  const kb = $('#kb'); const keyEls = {}; const down = new Map();
  function buildKeys() {
    kb.innerHTML = ''; const base = 12 * (S.oct + 2); const white = [0, 2, 4, 5, 7, 9, 11];
    for (let o = 0; o < 3; o++) white.forEach((w, i) => { const n = base + 12 * o + w; const k = el('div', 'kw'); k.dataset.n = n; keyEls[n] = k;
      if ([0, 1, 3, 4, 5].includes(i)) { const bk = el('div', 'kblk'); bk.dataset.n = n + 1; keyEls[n + 1] = bk; k.append(bk); } kb.append(k); });
    $('#octLab').textContent = noteName(base);
  }
  const press1 = (n, vel, src) => { if (down.has(src)) return; lastNote = n; down.set(src, { id: noteOn(n, vel), n }); if (keyEls[n]) keyEls[n].classList.add('down'); paintAll(); };
  const release1 = (src) => { const d = down.get(src); if (!d) return; noteOff(d.id); down.delete(src); if (keyEls[d.n] && ![...down.values()].some((x) => x.n === d.n)) keyEls[d.n].classList.remove('down'); };
  const velAt = (t, e) => { const r = t.getBoundingClientRect(); return Math.round(clamp(50 + 77 * (e.clientY - r.top) / r.height, 1, 127)); };
  kb.addEventListener('pointerdown', (e) => { const n = +e.target.dataset.n; if (!n) return; kb.setPointerCapture(e.pointerId); press1(n, velAt(e.target, e), 'p' + e.pointerId); });
  // slide along the keys: each new key under the finger plays, the one left behind stops
  kb.addEventListener('pointermove', (e) => {
    const d = down.get('p' + e.pointerId); if (!d) return;
    const t = document.elementFromPoint(e.clientX, e.clientY); const n = t && t.dataset ? +t.dataset.n : 0;
    if (n && n !== d.n && kb.contains(t)) { release1('p' + e.pointerId); press1(n, velAt(t, e), 'p' + e.pointerId); }
  });
  const kbUp = (e) => release1('p' + e.pointerId); kb.addEventListener('pointerup', kbUp); kb.addEventListener('pointercancel', kbUp);
  $('#octUp').addEventListener('click', () => { S.oct = Math.min(5, S.oct + 1); buildKeys(); saveSoon(); }); $('#octDn').addEventListener('click', () => { S.oct = Math.max(-1, S.oct - 1); buildKeys(); saveSoon(); });
  const KEYS = 'awsedftgyhujk';
  window.addEventListener('keydown', (e) => {
    if (e.repeat || e.target.closest('input,select')) return; const k = e.key.toLowerCase();
    if (k === ' ') { e.preventDefault(); choke(); return; }
    if (k === 'z') { S.oct = Math.max(-1, S.oct - 1); buildKeys(); return; } if (k === 'x') { S.oct = Math.min(5, S.oct + 1); buildKeys(); return; }
    const i = KEYS.indexOf(k); if (i >= 0) press1(12 * (S.oct + 2) + i, 100, 'k' + k);
  });
  window.addEventListener('keyup', (e) => release1('k' + e.key.toLowerCase()));
  function wheel(id, spring, onv) {
    const w = $(id), cap = w.querySelector('i'); let val = spring ? 0 : 0;
    const place = () => { cap.style.top = (spring ? (1 - (val + 1) / 2) : (1 - val)) * 78 + 4 + '%'; };
    const move = (e) => { const r = w.getBoundingClientRect(); const k = 1 - clamp((e.clientY - r.top) / r.height, 0, 1); val = spring ? k * 2 - 1 : k; place(); onv(val); };
    w.addEventListener('pointerdown', (e) => { w.setPointerCapture(e.pointerId); move(e); });
    w.addEventListener('pointermove', (e) => { if (w.hasPointerCapture(e.pointerId)) move(e); });
    w.addEventListener('pointerup', () => { if (!spring) return; const back = () => { val *= 0.7; if (Math.abs(val) < 0.01) val = 0; place(); onv(val); if (val) requestAnimationFrame(back); }; requestAnimationFrame(back); });
    place(); return (x) => { val = x; place(); };
  }
  const setBendW = wheel('#bendw', true, (x) => { live.bend = x; sendBend(); });
  const setModW = wheel('#modw', false, (x) => { live.wheel = x; sendPress(); });
  function startMidi() {
    if (!navigator.requestMIDIAccess) { $('#midi').textContent = 'NO MIDI IN THIS BROWSER'; return; }
    navigator.requestMIDIAccess().then((acc) => {
      const hook = (inp) => { if (inp.__re) return; inp.__re = true; inp.addEventListener('midimessage', (e) => {
        const [st, a, b] = e.data, t = st & 0xf0;
        if (t === 0x90 && b > 0) press1(a, b, 'm' + a); else if (t === 0x80 || (t === 0x90 && b === 0)) release1('m' + a);
        else if (t === 0xb0 && a === 1) { live.wheel = b / 127; setModW(live.wheel); sendPress(); }
        else if (t === 0xb0 && a === 64) post({ type: 'sustain', on: b >= 64, time: 0 });
        else if (t === 0xb0 && (a === 120 || a === 123)) choke();
        else if (t === 0xd0) { live.touch = a / 127; sendPress(); } else if (t === 0xa0) { live.touch = b / 127; sendPress(); }
        else if (t === 0xe0) { live.bend = (((b << 7) | a) - 8192) / 8192; setBendW(live.bend); sendBend(); }
      }); };
      const list = () => { acc.inputs.forEach(hook); const n = [...acc.inputs.values()].map((i) => i.name); $('#midi').textContent = n.length ? 'MIDI · ' + n.join(', ').slice(0, 40) : 'NO MIDI INPUT'; };
      list(); acc.onstatechange = list;
    }).catch(() => { $('#midi').textContent = 'MIDI NOT ALLOWED'; });
  }

  // ---------------- scale: the whole interface is drawn for 1440 x 860 and scaled to the window, like a plugin window,
  // so it looks the same on a laptop, a large monitor or an ultrawide (the layout widens to use any extra width)
  const app = $('#app'), startEl = $('#start');
  function fit() {
    const W = window.innerWidth, H = window.innerHeight;
    const z = clamp(Math.min(W / 1440, H / 860), 0.55, 3);
    [app, startEl].forEach((n) => { n.style.zoom = z; });
    app.style.width = W / z + 'px'; app.style.height = H / z + 'px';
    app.classList.toggle('narrow', W / z < 1000);
  }
  window.addEventListener('resize', fit); fit();

  // ---------------- go ----------------
  buildKeys(); paintAll();
  $('#startBtn').addEventListener('click', async () => { try { await start(); $('#start').classList.add('gone'); } catch (e) { $('#start p').textContent = 'Audio could not start: ' + e.message; } });
  window.RE_APP = { S, noteOn, noteOff, choke, loadPreset, set, live, get ctx() { return ctx; } };
})();
