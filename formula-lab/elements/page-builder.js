  /* RESONANT ELEMENTS page: Mosaic's own knobs, switches and segments on state.elementsLab (see elements-controller.js).
     Its knobs record into SEQ's knob lanes when ARM is on, and play back live (Elements is in the AUTO list). */
  function elementsBridge() {
    return { write: (o) => { state.elementsLab = o; schedule(); paintAll(); }, paint: () => paintAll(),
      setFx: (fx) => { Object.assign(state.fx, fx); schedule(); paintAll(); },
      load: (name) => loadPreset('factory:' + name), presetName: () => state.name || '' };
  }
  function elementsIcon(id) {
    if (id !== 'elements') return;
    const g = document.querySelector('.brand svg .pg-ico'); if (!g) return;
    g.innerHTML = '<circle cx="18" cy="18" r="2.2"/><circle cx="18" cy="18" r="6.5" opacity=".8"/><circle cx="18" cy="18" r="11" opacity=".5"/><circle cx="18" cy="18" r="15" opacity=".25"/>';
    const wave = document.querySelector('.brand svg > path'); if (wave) wave.style.display = 'none';
  }
  function buildElementsPage() {
    const E = window.MosaicElements;
    const pageNode = el('div', 'page page-elements');
    pageNode.dataset.page = 'elements';
    if (!E) { pageNode.append(el('p', 're-note', 'Resonant Elements did not load.')); return pageNode; }
    const B = elementsBridge(); E.attach(B);
    const pct = (v) => Math.round(v * 100) + '%';
    const lab = (t) => el('span', 're-lab', t);
    const cutHz = (v) => 40 * Math.pow(500, v);
    const CUT = { path: 'elementsLab.cutoff', label: 'CUTOFF', min: 0, max: 1, def: 1, format: (v) => (v >= 0.999 ? 'OPEN' : cutHz(v) >= 1000 ? (cutHz(v) / 1000).toFixed(1) + 'k' : Math.round(cutHz(v)) + ' Hz') };
    const RES = { path: 'elementsLab.reso', label: 'RESO', min: 0, max: 1, def: 0, format: pct };
    const MAC = () => [{ path: 'elementsLab.force', label: 'FORCE', min: 0, max: 1, def: 0.5, format: pct }, { path: 'elementsLab.rate', label: 'RATE', min: 0, max: 1, def: 0.5, format: (v) => (3 * Math.pow(2, v * 3)).toFixed(v < 0.5 ? 1 : 0) + '/s' },
      { path: 'elementsLab.size', label: 'SIZE', min: 0, max: 1, def: 0.5, format: pct }, { path: 'elementsLab.material', label: 'MATERIAL', min: 0, max: 1, def: 0.6, format: pct },
      { path: 'elementsLab.decay', label: 'DECAY', min: 0, max: 1, def: 0.5, format: (v) => '×' + Math.pow(2, (v - 0.5) * 4).toFixed(v < 0.25 ? 2 : 1) }, { path: 'elementsLab.position', label: 'POSITION', min: 0, max: 1, def: 0.5, format: (v) => (v < 0.34 ? 'CENTRE' : v > 0.66 ? 'EDGE' : 'MID') },
      { path: 'elementsLab.damp', label: 'DAMP', min: 0, max: 1, def: 0, format: (v) => (v < 0.02 ? 'FREE' : pct(v)) }, { path: 'elementsLab.beat', label: 'BEAT', min: 0, max: 1, def: 0.5, format: (v) => '×' + (v <= 0.5 ? v * 2 : 1 + (v - 0.5) * 6).toFixed(1) },
      { path: 'elementsLab.water', label: 'WATER', min: 0, max: 1, def: 0, format: (v) => (v < 0.02 ? 'DRY' : pct(v)) }, CUT, RES, { path: 'elementsLab.level', label: 'LEVEL', min: 0, max: 1.5, def: 0.8, format: pct }];
    const grid = el('div', 're-grid');

    // ---- the engine: on, follow, blend / solo, bus, voices, level
    const eng = el('section', 'panel re-engine');
    const head = el('h3', '', 'RESONANT ELEMENTS'); const status = el('span', 're-status', ''); head.append(status); eng.append(head);
    const r1 = el('div', 're-row');
    addSwitch(r1, { path: 'elementsLab.on', label: 'ON' });
    r1.append(lab('FOLLOW')); addSegments(r1, { path: 'elementsLab.follow', options: [['A', 'A'], ['B', 'B'], ['AB', 'A+B']] });
    r1.append(lab('MODE')); addSegments(r1, { path: 'elementsLab.mode', options: [['blend', 'BLEND'], ['solo', 'SOLO']] });
    const r1b = el('div', 're-row');
    addSwitch(r1b, { path: 'elementsLab.bus', label: 'BUS' });
    r1b.append(lab('VOICES')); addSelect(r1b, { path: 'elementsLab.voices', numeric: true, options: [1, 2, 3, 4, 5, 6, 7, 8].map((n) => [n, String(n)]) });
    const lk = el('div', 'knobs re-level'); addKnob(lk, { path: 'elementsLab.level', label: 'LEVEL', min: 0, max: 1.5, def: 0.8, format: pct }); r1b.append(lk);
    const eng2 = el('div', 're-row re-engrow');   // the ENGINES row is built after the pages: added once it exists
    eng.append(r1, r1b, eng2);

    // ---- the instrument: choice, its presets, a strip of its modes
    const ins = el('section', 'panel re-inst');
    ins.append(el('h3', '', 'INSTRUMENT'));
    const r2 = el('div', 're-row');
    addSelect(r2, { path: 'elementsLab.inst', options: E.ORDER.map((k) => [k, E.INSTRUMENTS[k].name]) });
    const chips = el('div', 're-chips'); r2.append(chips);
    const canvas = el('canvas', 're-modes'); canvas.width = 640; canvas.height = 56;
    const about = el('p', 're-note', '');
    ins.append(r2, canvas, about);

    // ---- space
    const sp = el('section', 'panel re-space');
    sp.append(el('h3', '', 'SPACE'));
    addSegments(sp, { path: 'elementsLab.space', options: Object.keys(E.SPACES).map((k) => [k, E.SPACES[k].label]) });
    sp.append(el('p', 're-note', 'Sets Mosaic\'s reverb and delay (FX page). The instrument is dry; with BUS off it skips them.'));

    // ---- excite: how it is played
    const exc = el('section', 'panel re-excite');
    exc.append(el('h3', '', 'EXCITE'));
    addSegments(exc, { path: 'elementsLab.excite', options: [['strike', 'STRIKE'], ['flam', 'FLAM'], ['roll', 'ROLL'], ['rub', 'RUB'], ['scrape', 'SCRAPE'], ['breathe', 'BREATHE']] });
    // with ARM on, a gesture change records into SEQ's GESTURE lane (0..5), like a knob
    exc.querySelectorAll('.segs')[0].querySelectorAll('button').forEach((b, i) => b.addEventListener('click', () => recordAuto('elementsLab.gesture', i)));
    const mr = el('div', 're-row'); mr.append(lab('MALLET'));
    addSegments(mr, { path: 'elementsLab.mallet', options: [['auto', 'AUTO'], ['felt', 'FELT'], ['rubber', 'RUBBER'], ['wood', 'WOOD'], ['hand', 'HAND'], ['finger', 'FINGER']] });
    const ek = el('div', 'knobs');
    addKnob(ek, { path: 'elementsLab.force', label: 'FORCE', min: 0, max: 1, def: 0.5, format: pct });
    addKnob(ek, { path: 'elementsLab.holdT', label: 'HOLD TIME', min: 0.1, max: 2, def: 0.5, format: (v) => v.toFixed(2) + ' s' });
    addKnob(ek, { path: 'elementsLab.repeatT', label: 'ROLL GAP', min: 0.05, max: 0.5, def: 0.2, format: (v) => Math.round(v * 1000) + ' ms' });
    addKnob(ek, { path: 'elementsLab.pressDepth', label: 'PRESSURE', min: 0, max: 2, def: 1, format: (v) => '×' + v.toFixed(2) });
    addKnob(ek, { path: 'elementsLab.bendDepth', label: 'BEND', min: 0, max: 2, def: 1, format: (v) => '±' + Math.round(v * 50) + '%' });
    addKnob(ek, { path: 'elementsLab.rate', label: 'RATE', min: 0, max: 1, def: 0.5, format: (v) => (3 * Math.pow(2, v * 3)).toFixed(v < 0.5 ? 1 : 0) + '/s' });
    exc.append(mr, ek, el('p', 're-note', 'FLAM: a grace hit first. ROLL: hits while held, at RATE. RUB, SCRAPE (strokes at RATE) and BREATHE sound while held. AUTO: the instrument\'s own mallet.'));

    // ---- body: what it is and how it is held
    const body = el('section', 'panel re-body');
    body.append(el('h3', '', 'BODY'));
    const bk = el('div', 'knobs');
    addKnob(bk, { path: 'elementsLab.octave', label: 'OCTAVE', min: -3, max: 2, def: 0, format: (v) => { const o = Math.round(v); return o > 0 ? '+' + o : String(o); } });
    addKnob(bk, { path: 'elementsLab.size', label: 'SIZE', min: 0, max: 1, def: 0.5, format: (v) => (v < 0.45 ? 'SMALL ' : v > 0.55 ? 'LARGE ' : '') + pct(v) });
    addKnob(bk, { path: 'elementsLab.material', label: 'MATERIAL', min: 0, max: 1, def: 0.6, format: (v) => (v < 0.34 ? 'SOFT ' : v > 0.66 ? 'HARD ' : '') + pct(v) });
    addKnob(bk, { path: 'elementsLab.decay', label: 'DECAY', min: 0, max: 1, def: 0.5, format: (v) => '×' + Math.pow(2, (v - 0.5) * 4).toFixed(v < 0.25 ? 2 : 1) });
    addKnob(bk, { path: 'elementsLab.position', label: 'POSITION', min: 0, max: 1, def: 0.5, format: (v) => (v < 0.34 ? 'CENTRE' : v > 0.66 ? 'EDGE' : 'MID') });
    addKnob(bk, { path: 'elementsLab.damp', label: 'DAMP', min: 0, max: 1, def: 0, format: (v) => (v < 0.02 ? 'FREE' : pct(v)) });
    addKnob(bk, { path: 'elementsLab.beat', label: 'BEAT', min: 0, max: 1, def: 0.5, format: (v) => '×' + (v <= 0.5 ? v * 2 : 1 + (v - 0.5) * 6).toFixed(1) });
    addKnob(bk, { path: 'elementsLab.water', label: 'WATER', min: 0, max: 1, def: 0, format: (v) => (v < 0.02 ? 'DRY' : pct(v)) });
    addKnob(bk, CUT); addKnob(bk, RES);
    body.append(bk, el('p', 're-note', 'OCTAVE and SIZE: pitch (SIZE also longer, centre = the key). POSITION: where it is struck. DAMP: a hand muting it on release. BEAT: the paired tones\' wobble. WATER: water inside it. Every knob moves sounding notes too, and records into SEQ lanes with ARM.'));

    // ---- playing: keys stay pitch; how a key is played picks the gesture
    const play = el('section', 'panel re-play');
    play.append(el('h3', '', 'PLAYING'));
    const pr = el('div', 're-row');
    pr.append(lab('HOLD →')); addSegments(pr, { path: 'elementsLab.hold', options: [['auto', 'AUTO'], ['none', 'NONE'], ['roll', 'ROLL'], ['rub', 'RUB'], ['scrape', 'SCRAPE'], ['breathe', 'BREATHE']] });
    addSwitch(pr, { path: 'elementsLab.repeat', label: 'REPEAT ROLLS' });
    const meters = el('div', 're-meters');
    const meter = (name) => { const m = el('div', 're-meter'); const n = el('span', 're-lab', name), v = el('b', '', '–'), bar = el('i', ''); m.append(n, v, bar); meters.append(m); return { v, bar }; };
    const mVel = meter('VELOCITY'), mHeld = meter('HELD'), mPress = meter('PRESSURE'), mBend = meter('BEND → POSITION');
    play.append(pr, meters); play.title = 'Keys play pitch; how you play picks the gesture. Velocity sets the force. A strike held past half a second goes on into the HOLD gesture (AUTO: rub for bowls, roll for drums, gong and handpan). The same key again within 0.2 s rolls while held. Mod wheel or aftertouch: pressure on rubs, rolls and scrapes. Pitch bend moves POSITION.';
    setInterval(() => {
      if (!pageNode.classList.contains('on')) return;
      const lv = E.live, L = state.elementsLab || E.S, hg = E.holdGesture();
      mVel.v.textContent = lv.vel ? String(lv.vel) : '–'; mVel.bar.style.width = (lv.vel / 1.27) + '%';
      const t = lv.down ? (performance.now() - lv.down) / 1000 : 0, held = t > 0;
      mHeld.v.textContent = !held ? (hg === 'none' ? 'strike only' : '→ ' + hg.toUpperCase() + ' at 0.5 s') : t < 0.5 ? t.toFixed(1) + ' s' : t.toFixed(1) + ' s → ' + (hg === 'none' ? 'ringing' : hg.toUpperCase());
      mHeld.bar.style.width = Math.min(100, t / 0.5 * 100) * (held ? 1 : 0) + '%';
      const p = E.press(); mPress.v.textContent = Math.round(p * 100) + '%'; mPress.bar.style.width = p * 100 + '%';
      const pos = Math.max(0, Math.min(1, (+L.position || 0.5) + 0.5 * lv.bend));
      mBend.v.textContent = (lv.bend >= 0 ? '+' : '') + lv.bend.toFixed(2) + ' · ' + (pos < 0.34 ? 'CENTRE' : pos > 0.66 ? 'EDGE' : 'MID'); mBend.bar.style.width = pos * 100 + '%';
    }, 100);

    grid.append(eng, ins, sp, exc, body, play);
    pageNode.append(grid);
    const engIv = setInterval(() => { if (eng2.firstChild) { clearInterval(engIv); return; } if (window.__engRow) { try { eng2.append(window.__engRow()); E.paintRows(); } catch (e) { /* not yet */ } } }, 400);

    // ---- painting: status, presets for this instrument, the mode strip
    let chipsFor = '';
    function drawModes(I) {
      const g = canvas.getContext('2d'), W = canvas.width, H = canvas.height; g.clearRect(0, 0, W, H);
      const x = (f) => 8 + (Math.log2(f / 30) / Math.log2(16000 / 30)) * (W - 16);
      g.fillStyle = 'rgba(160,165,175,.45)'; g.font = '9px sans-serif';
      [100, 1000, 10000].forEach((f) => g.fillText(f >= 1000 ? f / 1000 + 'k' : String(f), x(f) - 6, H - 2));
      const L = state.elementsLab || E.S, f0 = 440 * Math.pow(2, (36 + I.transpose + 12 * Math.round(L.octave || 0) - 69) / 12 + (1 - 2 * L.size) * I.sizeSemis / 12);
      I.groups.forEach((grp) => {
        const base = grp.base === 'note' ? f0 * (grp.mul || 1) : grp.base;
        grp.modes.forEach((m) => {
          const f = base * m[0]; if (f > 16000 || f < 30) return;
          const h = Math.max(2, (H - 12) * Math.min(1, m[1])), t = Math.min(1, (grp.t1 || I.t1) * m[2] / 8);
          g.strokeStyle = `rgba(226,168,74,${(0.35 + 0.65 * t).toFixed(2)})`; g.lineWidth = m[3] ? 3 : 2;
          g.beginPath(); g.moveTo(x(f), H - 11); g.lineTo(x(f), H - 11 - h); g.stroke();
        });
      });
    }
    widgets.push({ path: 'elementsLab', paint: () => {
      const L = state.elementsLab || E.S, I = E.INSTRUMENTS[L.inst] || E.INSTRUMENTS.bowl;
      if (!eng2.firstChild && window.__engRow) { try { eng2.append(window.__engRow()); E.paintRows(); } catch (e) { /* no row yet */ } }
      status.textContent = !L.on ? 'OFF' : (L.mode === 'solo' ? 'SOLO · Mosaic silent' : 'BLEND with Mosaic') + (L.bus === false ? ' · to master' : ' · through FX');
      status.classList.toggle('on', !!L.on);
      about.textContent = E.ABOUT[L.inst] || '';
      canvas.title = 'The modes of ' + I.name + ' at the key C2 (brighter = rings longer; thick = a beating pair)';
      if (chipsFor !== L.inst + '|' + state.name) {
        chipsFor = L.inst + '|' + state.name; chips.innerHTML = '';
        FACTORY.filter((p) => p.category === 'Elements' && p.elementsLab && p.elementsLab.inst === L.inst).forEach((p) => {
          const b = el('button', 're-chip' + (p.name === state.name ? ' on' : ''), p.name.replace(/^.*? — /, '')); b.type = 'button'; b.title = 'Load the preset ' + p.name + ' (with its SPACE)';
          b.addEventListener('click', () => B.load(p.name)); chips.append(b);
        });
      }
      drawModes(I);
    } });

    // ================= PERFORM views: SURFACE, PADS, SCENES (SETUP is the panel above) =================
    const L0 = () => state.elementsLab || E.S;
    const put = (o) => { if (!state.elementsLab) state.elementsLab = Object.assign({}, E.S); Object.assign(state.elementsLab, o); schedule(); paintAll(); };
    let putT = 0, putQ = null;   // knob-rate writes (surface position, morph): at most ~20 a second
    const putSoon = (o) => { putQ = Object.assign(putQ || {}, o); if (putT) return; putT = setTimeout(() => { putT = 0; const q = putQ; putQ = null; put(q); }, 50); };
    const layers = () => ['A', 'B'].filter((id) => state.layers && state.layers[id] && state.layers[id].enabled);
    let rid = 0;
    const pOn = (note, vel) => { if (!engine || !engine.ready) return null; const tag = 're-pf-' + (++rid) + '-'; layers().forEach((id) => engine.noteOn(tag + id, note, vel, { layer: id })); return tag; };
    const pOff = (tag) => { if (tag && engine) ['A', 'B'].forEach((id) => engine.noteOff(tag + id)); };
    const press = (v) => { try { engine.mod(v); } catch (e) { /* no engine yet */ } };
    const choke = () => put({ choke: (L0().choke || 0) + 1 });
    const segBtns = (row, items, isOn, pick) => { const bs = items.map(([k, n]) => { const b = el('button', '', n); b.type = 'button'; b.addEventListener('click', () => pick(k)); row.append(b); return [k, b]; });
      widgets.push({ path: 'elementsLab', paint: () => bs.forEach(([k, b]) => b.classList.toggle('on', isOn(k))) }); return row; };
    const viewBar = el('div', 're-views segs'); let view = 'setup';
    try { view = sessionStorage.getItem('re-view') || 'setup'; } catch (e) { /* none */ }
    const views = {};
    const showView = (k) => { view = k; try { sessionStorage.setItem('re-view', k); } catch (e) { /* none */ } grid.style.display = k === 'setup' ? '' : 'none'; Object.entries(views).forEach(([n, d]) => d.classList.toggle('on', n === k)); paintAll(); };
    segBtns(viewBar, [['setup', 'SETUP'], ['surface', 'SURFACE'], ['pads', 'PADS'], ['scenes', 'SCENES']], (k) => k === view, showView);
    pageNode.insertBefore(viewBar, grid);
    const card = (cls, title) => { const c = el('section', 'panel ' + cls); const h = el('h3', '', title); c.append(h); return [c, h]; };
    const dials = (box, list) => { const k = el('div', 'knobs re-dials'); list.forEach((sp) => addKnob(k, sp)); box.append(k); return k; };
    const exprCard = (title) => {
      const [c] = card('re-expr', title);
      dials(c, [{ path: 'elementsLab.force', label: 'FORCE', min: 0, max: 1, def: 0.5, format: pct }, { path: 'elementsLab.damp', label: 'DAMP', min: 0, max: 1, def: 0, format: (v) => (v < 0.02 ? 'FREE' : pct(v)) },
        { path: 'elementsLab.water', label: 'WATER', min: 0, max: 1, def: 0, format: (v) => (v < 0.02 ? 'DRY' : pct(v)) }, { path: 'elementsLab.level', label: 'LEVEL', min: 0, max: 1.5, def: 0.8, format: pct }, CUT, RES]);
      const bb = el('div', 're-big'); const sus = el('button', '', 'SUSTAIN'); sus.type = 'button'; let susOn = false;
      sus.addEventListener('click', () => { susOn = !susOn; sus.classList.toggle('on', susOn); try { engine.sustain(susOn); } catch (e) { /* none */ } });
      const ch = el('button', 're-choke', 'CHOKE'); ch.type = 'button'; ch.addEventListener('click', choke); bb.append(sus, ch); c.append(bb); return c;
    };
    const meterSet = () => {
      const box = el('div', 're-meters'); const m = {};
      [['vel', 'VELOCITY'], ['held', 'HELD'], ['press', 'PRESSURE'], ['bend', 'BEND → POSITION']].forEach(([k, n]) => { const d = el('div', 're-meter'), b = el('b', '', '–'), i = el('i', ''); d.append(el('span', 're-lab', n), b, i); box.append(d); m[k] = { b, i }; });
      setInterval(() => {
        if (!box.offsetParent) return; const lv = E.live, L = L0(), hg = E.holdGesture();
        m.vel.b.textContent = lv.vel ? String(lv.vel) : '–'; m.vel.i.style.width = lv.vel / 1.27 + '%';
        const t = lv.down ? (performance.now() - lv.down) / 1000 : 0;
        m.held.b.textContent = !t ? (hg === 'none' ? 'strike only' : '→ ' + hg.toUpperCase() + ' at 0.5 s') : t.toFixed(1) + ' s' + (t >= 0.5 ? ' → ' + (hg === 'none' ? 'ringing' : hg.toUpperCase()) : '');
        m.held.i.style.width = (t ? Math.min(100, t * 200) : 0) + '%';
        const p = E.press(); m.press.b.textContent = pct(p); m.press.i.style.width = p * 100 + '%';
        const pos = Math.max(0, Math.min(1, (+L.position || 0) + 0.5 * lv.bend)); m.bend.b.textContent = (pos < 0.34 ? 'CENTRE' : pos > 0.66 ? 'EDGE' : 'MID') + ' ' + pct(pos); m.bend.i.style.width = pos * 100 + '%';
      }, 100);
      return box;
    };

    const playStrip = (box) => {
      const pr = el('div', 're-row re-surf-play'); pr.append(lab('HOLD →'));
      addSegments(pr, { path: 'elementsLab.hold', options: [['auto', 'AUTO'], ['none', 'NONE'], ['roll', 'ROLL'], ['rub', 'RUB'], ['scrape', 'SCRAPE'], ['breathe', 'BREATHE']] });
      addSwitch(pr, { path: 'elementsLab.repeat', label: 'REPEAT ROLLS' });
      box.append(pr, meterSet());
    };

    // ---- SURFACE: where you touch is POSITION, circling is pressure, two fingers roll
    {
      const v = el('div', 're-view re-v-surface'); views.surface = v;
      const [c, h] = card('re-surf-card', 'PLAYING SURFACE'); const sub = lab(''); const tag = el('span', 're-tag', 'TAP'); h.append(sub, tag);
      const surf = el('div', 're-surf'); const cv = el('canvas', ''); surf.append(cv);
      surf.setAttribute('role', 'application'); surf.setAttribute('aria-label', 'Playing surface: tap to strike, hold for its held gesture, circle for pressure, two fingers roll');
      const legend = el('div', 're-legend');
      [['TAP', 'strike (the last key played)'], ['HOLD', 'goes on into its HOLD gesture'], ['CIRCLE', 'faster = more pressure'], ['TWO FINGERS', 'roll']].forEach(([a, b]) => { const d = el('div', ''); d.append(el('b', '', a), document.createTextNode(b)); legend.append(d); });
      // PLAYING, here too: the held gesture, quick repeats, and what the playing is doing
      c.append(surf, legend); playStrip(c); v.append(c, exprCard('EXPRESSION')); pageNode.append(v);
      let lastNote = 48; const touches = new Map(); let ripples = [], lastA = null, speed = 0, surfP = 0;
      setInterval(() => { if (E.live.note >= 0) lastNote = E.live.note; }, 150);
      widgets.push({ path: 'elementsLab', paint: () => { const L = L0(); sub.textContent = ((E.INSTRUMENTS[L.inst] || {}).name || '').toUpperCase() + ' · KEY ' + ['C', 'C♯', 'D', 'D♯', 'E', 'F', 'F♯', 'G', 'G♯', 'A', 'A♯', 'B'][lastNote % 12] + (Math.floor(lastNote / 12) - 2); } });
      const geom = () => { const r = surf.getBoundingClientRect(); return { r, R: Math.min(r.width, r.height) * 0.46, cx: r.width / 2, cy: r.height / 2 }; };
      const radial = (e) => { const g = geom(); const x = e.clientX - g.r.left - g.cx, y = e.clientY - g.r.top - g.cy; return { x, y, d: Math.min(1, Math.hypot(x, y) / g.R), a: Math.atan2(y, x) }; };
      surf.addEventListener('pointerdown', (e) => {
        surf.setPointerCapture(e.pointerId); const p = radial(e); put({ position: +p.d.toFixed(3) });
        const vel = Math.max(1, Math.min(127, Math.round(70 + 50 * (1 - Math.abs(p.d - 0.6)))));
        const t = { tag: pOn(lastNote, vel), p }; if (touches.size >= 1) { t.tag2 = pOn(lastNote, vel - 10); tag.textContent = 'ROLL'; } else tag.textContent = 'STRIKE';
        touches.set(e.pointerId, t); ripples.push({ x: p.x, y: p.y, t: performance.now(), s: vel / 127 }); lastA = p.a; speed = 0;
      });
      surf.addEventListener('pointermove', (e) => {
        const t = touches.get(e.pointerId); if (!t) return; const p = radial(e);
        if (lastA != null) { let da = p.a - lastA; if (da > Math.PI) da -= 2 * Math.PI; if (da < -Math.PI) da += 2 * Math.PI; speed = speed * 0.85 + Math.abs(da) * 9; }
        surfP = Math.min(1, speed / 6); press(surfP); putSoon({ position: +p.d.toFixed(3) }); lastA = p.a; t.p = p;
      });
      const up = (e) => { const t = touches.get(e.pointerId); if (!t) return; pOff(t.tag); pOff(t.tag2); touches.delete(e.pointerId); if (!touches.size) { surfP = 0; press(0); tag.textContent = 'TAP'; } };
      surf.addEventListener('pointerup', up); surf.addEventListener('pointercancel', up);
      (function draw() {
        requestAnimationFrame(draw); if (!v.classList.contains('on') || !pageNode.classList.contains('on')) return;
        const g = geom(), dpr = window.devicePixelRatio || 1; if (cv.width !== Math.round(g.r.width * dpr) || cv.height !== Math.round(g.r.height * dpr)) { cv.width = Math.round(g.r.width * dpr); cv.height = Math.round(g.r.height * dpr); }
        const x = cv.getContext('2d'); x.setTransform(dpr, 0, 0, dpr, 0, 0); x.clearRect(0, 0, g.r.width, g.r.height);
        x.strokeStyle = 'rgba(226,168,74,.55)'; x.lineWidth = 2; x.beginPath(); x.arc(g.cx, g.cy, g.R, 0, 7); x.stroke();
        x.strokeStyle = '#3a3d42'; x.lineWidth = 1; [0.75, 0.5, 0.25].forEach((k) => { x.beginPath(); x.arc(g.cx, g.cy, g.R * k, 0, 7); x.stroke(); });
        x.fillStyle = 'rgba(160,165,175,.75)'; x.font = '10px sans-serif'; x.textAlign = 'center'; x.fillText('CENTRE', g.cx, g.cy + 4); x.fillText('EDGE', g.cx, g.cy - g.R - 6);
        const now = performance.now(); ripples = ripples.filter((r) => now - r.t < 1600);
        ripples.forEach((r) => { const k = (now - r.t) / 1600; x.strokeStyle = `rgba(226,168,74,${((1 - k) * 0.8 * (0.4 + r.s)).toFixed(3)})`; x.lineWidth = 2; x.beginPath(); x.arc(g.cx + r.x, g.cy + r.y, 8 + k * 90, 0, 7); x.stroke(); });
        touches.forEach((t) => { x.fillStyle = '#e2a84a'; x.shadowColor = 'rgba(226,168,74,.7)'; x.shadowBlur = 18; x.beginPath(); x.arc(g.cx + t.p.x, g.cy + t.p.y, 12 + surfP * 10, 0, 7); x.fill(); x.shadowBlur = 0; });
        const pos = Math.max(0, Math.min(1, (+L0().position || 0) + 0.5 * E.live.bend)); x.strokeStyle = 'rgba(110,224,210,.5)'; x.setLineDash([4, 5]); x.beginPath(); x.arc(g.cx, g.cy, Math.max(2, g.R * pos), 0, 7); x.stroke(); x.setLineDash([]);
      })();
    }

    // ---- PADS: keys play pitch, the pads choose how (LATCH or while HELD); recorded into the GESTURE lane with ARM
    {
      const v = el('div', 're-view re-v-pads'); views.pads = v;
      const [c, h] = card('re-pads-card', 'GESTURE'); h.title = 'Keys play pitch; the pads choose how each note is played (LATCH: stays on; HOLD: only while held).';
      let latch = true; const mr = el('div', 'segs re-mode'); segBtns(mr, [['latch', 'LATCH'], ['hold', 'HOLD']], (k) => (k === 'latch') === latch, (k) => { latch = k === 'latch'; paintAll(); }); h.append(mr);
      const pads = el('div', 're-pads'); const padEls = [];
      const EXC = [['strike', 'STRIKE', 'one hit at key velocity'], ['flam', 'FLAM', 'a grace hit before each note'], ['roll', 'ROLL', 'held notes: a soft tremolo'], ['rub', 'RUB', 'held notes circle the rim'],
        ['scrape', 'SCRAPE', 'held notes drag across it'], ['breathe', 'BREATHE', 'air over the body while held']];
      let before = null, wBefore = null;
      const mk = (cls, small, big, what) => { const b = el('button', 're-pad ' + cls); b.type = 'button'; b.append(el('small', '', small), el('b', '', big), el('span', '', what)); pads.append(b); return b; };
      EXC.forEach(([k, n, w], i) => {
        const b = mk('', 'GESTURE', n, w); b.dataset.k = k; padEls.push(b);
        b.addEventListener('pointerdown', () => { if (!latch) before = L0().excite; put({ excite: k }); recordAuto('elementsLab.gesture', i); });
        const rel = () => { if (!latch && before) { put({ excite: before }); before = null; } }; b.addEventListener('pointerup', rel); b.addEventListener('pointerleave', rel);
      });
      const sw = mk('', 'WATER', 'SWIRL', 'water moves inside it');
      sw.addEventListener('pointerdown', () => { if (latch) put({ water: (+L0().water || 0) > 0.05 ? 0 : 0.6 }); else { wBefore = +L0().water || 0; put({ water: 0.75 }); } });
      const swr = () => { if (!latch && wBefore != null) { put({ water: wBefore }); wBefore = null; } }; sw.addEventListener('pointerup', swr); sw.addEventListener('pointerleave', swr);
      const ch = mk('re-pad-choke', 'ACTION', 'CHOKE', 'a hand stops everything ringing'); ch.addEventListener('pointerdown', choke);
      widgets.push({ path: 'elementsLab', paint: () => { const L = L0(); padEls.forEach((b) => { const on = b.dataset.k === L.excite; b.classList.toggle('on', on); b.querySelector('small').textContent = on ? (latch ? 'LATCHED' : 'WHILE HELD') : 'GESTURE'; }); sw.classList.toggle('on', (+L.water || 0) > 0.05); } });
      playStrip(c);
      const mh = el('div', 're-machead'); mh.append(lab('MACROS'));
      const sus = el('button', 're-mini', 'SUSTAIN'); sus.type = 'button'; let susOn = false; sus.addEventListener('click', () => { susOn = !susOn; sus.classList.toggle('on', susOn); try { engine.sustain(susOn); } catch (e) { /* none */ } }); mh.append(sus);
      const mk2 = el('div', 'knobs re-macros'); MAC().forEach((sp) => addKnob(mk2, sp));
      c.append(mh, mk2, pads); v.append(c); pageNode.append(v);
    }

    // ---- SCENES: six snapshots (instrument, how it is played, body, SPACE) kept in the patch; MORPH, GO, AUTO-ADVANCE in bars at the SEQ tempo
    {
      const v = el('div', 're-view re-v-scenes'); views.scenes = v;
      const NUM = ['force', 'rate', 'size', 'material', 'decay', 'position', 'damp', 'beat', 'water', 'level'];
      const KEEP = ['inst', 'excite', 'mallet', 'octave', 'space', 'hold'].concat(NUM);
      const snap = (L) => { const o = {}; KEEP.forEach((k) => { o[k] = L[k]; }); return o; };
      const defaults = () => [['bowl', 'rub', 'temple'], ['gong', 'breathe', 'cave'], ['framedrum', 'strike', 'room'], ['oceandrum', 'breathe', 'open'], ['handpan', 'strike', 'room'], ['tingsha', 'strike', 'temple']]
        .map(([inst, excite, space]) => snap(Object.assign({}, E.S, E.INSTRUMENTS[inst].defaults, { inst, excite, space, mallet: 'auto', octave: 0 })));
      const scenes = () => { const L = L0(); if (!Array.isArray(L.scenes) || L.scenes.length !== 6) { const s = defaults(); if (state.elementsLab) state.elementsLab.scenes = s; return s; } return L.scenes; };
      let A = 0, Bn = 1, morphV = 0, morphBars = 1, stayBars = 4, auto = false, run = null;
      const [top, th] = card('re-scenes-card', 'SCENES'); th.title = 'Pick the next scene, then MORPH or GO. With ARM on, GO records into the SEQ SCENE lane.';
      const saveB = el('button', 're-save', '+ SAVE CURRENT AS B'); saveB.type = 'button'; saveB.addEventListener('click', () => { const s = scenes().slice(); s[Bn] = snap(L0()); put({ scenes: s }); }); th.append(saveB);
      const row = el('div', 're-scenes'); top.append(row);
      const sEls = [0, 1, 2, 3, 4, 5].map((i) => { const b = el('button', 're-scene'); b.type = 'button'; b.append(el('small', ''), el('b', ''), el('span', '')); b.addEventListener('click', () => { if (i !== A) { Bn = i; morphV = 0; run = null; paintAll(); } }); row.append(b); return b; });
      const mid = el('div', 're-morph');
      const side = (cls, t) => { const d = el('div', 'panel re-side ' + cls); d.append(lab(t), el('b', ''), el('span', '')); return d; };
      const SA = side('a', 'NOW · A'), SB = side('b', 'NEXT · B');
      const M = el('div', 'panel re-mcard');
      const mf = el('div', 're-mf'); const mv = el('span', ''); mf.append(el('span', '', 'A'), mv, el('span', '', 'B'));
      const morph = el('input', ''); morph.type = 'range'; morph.min = 0; morph.max = 1; morph.step = 0.001; morph.className = 're-mslider'; morph.setAttribute('aria-label', 'Morph from A to B');
      morph.addEventListener('input', () => { run = null; morphTo(+morph.value); });
      const t1 = el('div', 'segs'); t1.append(lab('MORPH')); segBtns(t1, [[0, 'NOW'], [1, '1 BAR'], [4, '4'], [16, '16 BARS']], (k) => k === morphBars, (k) => { morphBars = k; paintAll(); });
      const t2 = el('div', 'segs'); t2.append(lab('AUTO: STAY')); segBtns(t2, [[1, '1 BAR'], [4, '4'], [8, '8'], [16, '16 BARS']], (k) => k === stayBars, (k) => { stayBars = k; paintAll(); });
      const phase = el('div', 're-phase'); const phI = el('i', ''), phT = el('span', '', 'READY'); phase.append(phI, phT);
      const go = el('div', 're-go'); const goB = el('button', 'primary', 'GO ▸ B'); goB.type = 'button'; const autoB = el('button', '', 'AUTO-ADVANCE'); autoB.type = 'button'; go.append(goB, autoB);
      M.append(mf, morph, t1, t2, phase, go); mid.append(SA, M, SB); const pb = el('section', 'panel re-scene-play'); playStrip(pb); v.append(top, mid, pb); pageNode.append(v);
      const ease = (k) => k * k * (3 - 2 * k);
      const bpm = () => Math.max(30, Math.min(300, +(state.seq && state.seq.bpm) || 120));
      const barSecs = (b) => b * 4 * 60 / bpm();
      function morphTo(k) {
        morphV = k; const s = scenes(), a = s[A], b = s[Bn]; const o = Object.assign({}, k < 0.5 ? a : b), e = ease(k);
        NUM.forEach((n) => { o[n] = a.inst === b.inst ? a[n] + (b[n] - a[n]) * e : (k < 0.5 ? a[n] : b[n]); });
        const L = L0(); if (o.inst !== L.inst || o.space !== L.space || o.excite !== L.excite) put(Object.assign({ on: true }, o)); else putSoon(o);
      }
      const arrive = () => { A = Bn; Bn = (Bn + 1) % 6; if (Bn === A) Bn = (Bn + 1) % 6; morphV = 0; paintAll(); };
      const stop = () => { run = null; phI.style.width = '0'; phT.textContent = 'READY'; };
      // a GO (by hand or AUTO-ADVANCE) records into SEQ's SCENE lane with ARM on; the lane playing back morphs here
      let selfScene = -1;
      const record = (i) => { selfScene = i; put({ sceneN: i }); recordAuto('elementsLab.sceneN', i); };
      const runGo = (now, fromSeq) => { if (run && run.kind === 'morph' && now) { morphTo(1); arrive(); } if (!fromSeq) record(Bn); run = { kind: 'morph', t0: performance.now(), secs: morphBars ? barSecs(morphBars) : 0.08, from: morphV }; };
      E.onScene = (i) => { if (i === selfScene) { selfScene = -1; return; } if (i < 0 || i > 5 || i === A) return; if (run && run.kind === 'morph') { morphTo(1); arrive(); } Bn = i; morphV = 0; runGo(false, true); paintAll(); };
      goB.addEventListener('click', () => runGo(true));
      autoB.addEventListener('click', () => { auto = !auto; if (auto && !run) run = { kind: 'stay', t0: performance.now(), secs: barSecs(stayBars) }; if (!auto && run && run.kind === 'stay') stop(); paintAll(); });
      (function tick() {
        requestAnimationFrame(tick); if (!run) return; const k = Math.min(1, (performance.now() - run.t0) / 1000 / run.secs), nb = ((E.INSTRUMENTS[scenes()[Bn].inst] || {}).name || '').toUpperCase();
        phI.style.width = k * 100 + '%';
        if (run.kind === 'morph') { morphTo(run.from + (1 - run.from) * k); mv.textContent = 'MORPH ' + Math.round(morphV * 100) + '%'; morph.value = morphV; phT.textContent = 'MORPHING → ' + nb + ' · ' + Math.round(k * 100) + '%'; if (k >= 1) { arrive(); if (auto) run = { kind: 'stay', t0: performance.now(), secs: barSecs(stayBars) }; else stop(); } }
        else { const left = run.secs * (1 - k); phT.textContent = 'STAYING · NEXT ' + nb + ' IN ' + left.toFixed(left < 10 ? 1 : 0) + ' s'; if (k >= 1) { if (auto) runGo(false); else stop(); } }
      })();
      const desc = (sc) => sc.excite.toUpperCase() + ' · ' + ((E.SPACES[sc.space] || {}).label || '').toUpperCase();
      widgets.push({ path: 'elementsLab', paint: () => {
        if (!v.classList.contains('on')) return; const s = scenes(), nm = (sc) => (E.INSTRUMENTS[sc.inst] || {}).name || sc.inst;
        sEls.forEach((b, i) => { b.className = 're-scene' + (i === A ? ' a' : i === Bn ? ' b' : ''); b.children[0].textContent = i === A ? 'NOW · A' : i === Bn ? 'NEXT · B' : 'SCENE ' + (i + 1); b.children[1].textContent = nm(s[i]); b.children[2].textContent = desc(s[i]); });
        [[SA, s[A]], [SB, s[Bn]]].forEach(([d, sc]) => { d.children[1].textContent = nm(sc); d.children[2].textContent = desc(sc); });
        morph.value = morphV; mv.textContent = 'MORPH ' + Math.round(morphV * 100) + '%'; autoB.classList.toggle('on', auto);
      } });
    }
    // explanations live in tooltips, not on the panels: each note becomes its panel's hover text, pad and legend lines their element's
    const tips = () => {
      pageNode.querySelectorAll('.re-note').forEach((p) => { if (p.parentElement && p.textContent) p.parentElement.title = p.textContent; });
      pageNode.querySelectorAll('.re-pad').forEach((b) => { const s = b.querySelector('span'); if (s && s.textContent) b.title = s.textContent; });
      pageNode.querySelectorAll('.re-legend').forEach((lg) => { const t = [...lg.children].map((d) => d.textContent.replace(/^([A-Z ]+)/, '$1: ')).join(' · '); const s = lg.previousElementSibling; if (s) s.title = t; });
    };
    widgets.push({ path: 'elementsLab', paint: tips }); tips();
    showView(view);
    return pageNode;
  }
