  // the ORB page's icon in the brand mark: a pad with an orbit and its point
  function orbIcon(id) {
    if (id !== 'orb') return;
    const g = document.querySelector('.brand svg .pg-ico'); if (!g) return;
    g.innerHTML = '<rect x="7" y="7" width="22" height="22" rx="3" opacity=".55"/><path d="M18 11 C26 11 26 25 18 25 C10 25 10 11 18 11 Z"/><circle cx="18" cy="18" r="1.6"/><circle cx="24.6" cy="14.6" r="2.2" fill="#e2a84a"/>';
    const wave = document.querySelector('.brand svg > path'); if (wave) wave.style.display = 'none';
  }
  /* ORB page (trial 60): the pad, the four engine corners, MORPH and ORBIT. Settings live in state.orb (presets and projects
     carry them; ORB X, Y, SIZE, ROTATE and CHAOS record into SEQ knob lanes with ARM on). Hover text explains; no text on panels. */
  function buildOrbPage() {
    const O = window.MosaicORB, C = window.MosaicORBCore;
    const pageNode = el('div', 'page page-orb'); pageNode.dataset.page = 'orb';
    if (!O || !C) { pageNode.append(el('p', '', 'ORB did not load.')); return pageNode; }
    const S0 = () => { if (!state.orb) state.orb = C.sane({}); return state.orb; };
    window.__orbState = () => { S0(); return state; };
    const write = (o) => { state.orb = o; schedule(); paintAll(); };
    const put = (o) => { Object.assign(S0(), o); schedule(); paintAll(); };
    window.__orbPut = (o) => put(o || {});   // tests and other pages set ORB through this
/*F{*//*PC*/    window.__orbWriteKey = (k, v) => { state[k] = v; schedule(); paintAll(); };   // PRESET CORNERS: the morph written into the patch
/*}F*//*F{*//*RY*/    // a key with a live SEQ lane belongs to the lane: the morph leaves it as it is
    window.__orbLaneHold = (k, m) => { const A = state.seq && state.seq.auto; if (!A || !A.on || !A.lanes || !m) return m; const cur = state[k];
      Object.keys(A.lanes).forEach((d) => { if (d.indexOf(k + '.') || !A.lanes[d].some((v) => v != null)) return; const p = d.slice(k.length + 1).split('.'); let a = m, b = cur;
        for (let i = 0; i < p.length - 1; i++) { a = a && a[p[i]]; b = b && b[p[i]]; } const l = p[p.length - 1]; if (a && b && b[l] !== undefined) a[l] = b[l]; }); return m; };
/*}F*/    let qT = 0, qO = null; const putSoon = (o) => { qO = Object.assign(qO || {}, o); if (qT) return; qT = setTimeout(() => { qT = 0; const q = qO; qO = null; put(q); }, 50); };
    const btn = (cls, text, hint) => { const b = el('button', cls, text); b.type = 'button'; if (hint) b.title = hint; return b; };
    const panel = (cls, title, hint) => { const c = el('section', 'panel orb-panel ' + cls); const h = el('h3', '', title); if (hint) h.title = hint; c.append(h); return [c, h]; };
    const row = (cls) => el('div', 'orb-row' + (cls ? ' ' + cls : ''));
    const lab = (t) => el('span', 'orb-lab', t);
    const COL = ['#e2a84a', '#f08a3c', '#e0503c', '#efe2c4'], POS = ['TOP LEFT', 'TOP RIGHT', 'BOTTOM LEFT', 'BOTTOM RIGHT'];
    const PAGE_OF = { m: 'play', w: 'wt', f: 'formula', e: 'elements' };
    const loaded = (k) => {
      try {
        if (k === 'm') return (state.name || 'Init') + ' · A' + (state.layers && state.layers.B && state.layers.B.enabled ? '+B' : '');
        if (k === 'w') { const s = window.MosaicWT.S; return s.on ? (s.kitName || s.name || 'Wavetable kit') : 'off'; }
        if (k === 'f') { const f = window.MosaicFormula.engine(); return f.on ? (f.name || f.preset || 'Formula engine') : 'off'; }
        if (k === 'e') { const s = window.MosaicElements.S, I = window.MosaicElements.INSTRUMENTS[s.inst]; return s.on ? ((I && I.name) || s.inst) + (s.mouth ? ' · ' + (s.mName || 'phrase') : '') : 'off'; }
      } catch (e) { /* not built yet */ }
      return '';
    };
    const nearest = () => { let b = 0; for (let k = 1; k < 4; k++) if (O.live.g[k] > O.live.g[b]) b = k; return b; };

    const grid = el('div', 'orb-grid'); pageNode.append(grid);
    // ---- the pad
    const [padP, padH] = panel('orb-pad-panel', 'ORB', 'Drag the point to mix the engines; with ORBIT on it travels by itself around the point. DRAW: draw a path on the pad.');
    const status = el('span', 'orb-status', ''); padH.append(status);
    const pad = el('div', 'orb-pad'); const cv = el('canvas', ''); pad.append(cv); padP.append(pad);
    pad.setAttribute('role', 'application'); pad.setAttribute('aria-label', 'ORB pad: drag the point to mix the four engines');
    const cl = POS.map((p, k) => { const d = el('div', 'orb-cl orb-cl' + k); d.append(el('small', '', (k + 1) + '  ' + p), el('b', ''), el('span', '')); pad.append(d); return d; });
    grid.append(padP);

    // ---- the right column: MORPH, the corners, ORBIT
    const right = el('div', 'orb-right'); grid.append(right);
    const [mP] = panel('orb-morph', 'MORPH', 'ORB ON: every engine plays (in BLEND) and the point mixes them. Off: the engines go back to how they were.');
    const mr = row(); const onB = btn('switch orb-on', 'ORB ON', 'Every engine plays every key; the point mixes them.');
    onB.addEventListener('click', () => { O.engage(!S0().on, write); });
    widgets.push({ path: 'orb', paint: () => onB.classList.toggle('on', !!S0().on) });
    mr.append(onB);
/*F{*//*SL*/    // the ORB presets (every factory preset in the ORB category), straight from the ORB page
    { const ps = el('select', 'slim orb-presets'); ps.title = 'ORB presets: load one (the whole patch: every engine, the ORB and the SEQ).';
      const fillP = () => { ps.innerHTML = ''; const o0 = el('option', '', 'ORB PRESETS…'); o0.value = ''; ps.append(o0);
        FACTORY.filter((p) => p.category === 'ORB').forEach((p) => { const o = el('option', '', p.name.replace(/^ORB — /, '')); o.value = p.name; ps.append(o); }); };
      fillP(); ps.addEventListener('change', () => { const n = ps.value; ps.value = ''; if (n) loadPreset('factory:' + n); });
      widgets.push({ path: 'orb', paint: () => { if (ps.options.length < 2) fillP(); } }); mr.append(ps); }
/*}F*/    const kn = el('div', 'orb-dials');
    addKnob(kn, { path: 'orb.x', label: 'X', min: 0, max: 1, def: 0.5, format: (v) => Math.round((v - 0.5) * 200) + '%' });
    addKnob(kn, { path: 'orb.y', label: 'Y', min: 0, max: 1, def: 0.5, format: (v) => Math.round((0.5 - v) * 200) + '%' });
    addKnob(kn, { path: 'orb.focus', label: 'FOCUS', min: 0, max: 1, def: 0.5, format: (v) => (v < 0.15 ? 'BLEND' : v > 0.85 ? 'SHARP' : Math.round(v * 100) + '%') });
    kn.lastElementChild.title = 'How sharply the point picks: low, the engines blend softly across the pad; high, the nearest corner takes over and the others drop away.';
    mr.append(kn);
    const vr = row('orb-stack'); vr.append(lab('VIEW')); addSegments(vr, { path: 'orb.view', options: [['star', 'STAR'], ['rings', 'RINGS'], ['off', 'OFF']] });
    vr.lastElementChild.title = 'The middle of the pad: the sound now as a star (SPECTRUM) or spreading rings. (In the plugin the page does not hear the audio: no picture.)';
    vr.append(lab('REPEATS')); addSelect(vr, { path: 'orb.repeats', numeric: true, options: [1, 2, 4, 8, 16].map((n) => [n, n + (n === 1 ? ' TURN' : ' TURNS')]) });
    vr.lastElementChild.title = 'How much of the path stays drawn (the attractors, Chaos, the knobs moving).';
/*F{*//*Q4*/    vr.append(lab('SKIN')); addSegments(vr, { path: 'orb.skin', options: [['grid', 'GRID'], ['spiral4', 'QUADRUPLE SPIRAL']] });
    vr.lastElementChild.title = 'QUADRUPLE SPIRAL: the pad turned into four wells (NORTH, EAST, WEST, SOUTH: corners 1-4), each the eye of a spiral. Toward an eye is DEPTH (that element plays harder); the diamond in the middle is ETHER (all four). Double-tap the middle: CALLBACK.';
/*}F*/    mP.append(mr, vr); right.append(mP);

    const cards = el('div', 'orb-cards'); right.append(cards);
    const cEls = [0, 1, 2, 3].map((k) => {
      const c = el('section', 'panel orb-card'); c.style.setProperty('--c', COL[k]);
      const h = el('h3', '', (k + 1) + '  ' + POS[k]);
      const sel = el('select', 'slim'); C.ENGINES.forEach((e) => { const o = el('option', '', C.ENGINE_NAMES[e]); o.value = e; sel.append(o); });
      sel.title = 'The engine in this corner (the one it replaces moves to where this one was).';
      sel.addEventListener('change', () => { const cs = S0().corners.slice(), j = cs.indexOf(sel.value); cs[j] = cs[k]; cs[k] = sel.value; put({ corners: cs }); });
      const what = btn('orb-what', '', 'What this engine is playing: open its page to change it.');
      what.addEventListener('click', () => { const b = document.querySelector('.tabs [data-page="' + PAGE_OF[S0().corners[k]] + '"]'); if (b) b.click(); });
      const bar = el('div', 'orb-bar'); const fill = el('i', ''); bar.append(fill); const pc = el('span', 'orb-pc', '');
      c.append(h, sel, what, bar, pc); cards.append(c); return { c, sel, what, fill, pc };
    });
/*F{*//*S8*/
    // STAR SHAPE: each corner's star in the STAR view ({n/m}); a warning when two corners' stars stand on the same points (they pile up again)
    cEls.forEach((ce, k) => { const r = el('div', 'orb-row orb-starrow'), ss = el('select', 'slim'); C.STAR_SHAPES.forEach((v) => { const o = el('option', '', C.STAR_NAMES[v]); o.value = v; ss.append(o); });
      ss.title = 'This corner\'s star in the STAR view: {n/m} joins every m-th of n points (one line, or gcd(n, m) polygons woven together).';
      ss.addEventListener('change', () => { const st = S0().stars.slice(); st[k] = ss.value; put({ stars: st }); });
      const warn = el('small', 'orb-starwarn', ''); r.append(lab('STAR'), ss, warn); ce.c.append(r);
      widgets.push({ path: 'orb', paint: () => { const s0 = S0(), st = s0.stars, n = +st[k].split('/')[0]; ss.value = st[k]; r.style.display = s0.view === 'star' ? '' : 'none';
        const clash = st.map((v, q) => [q, +v.split('/')[0]]).filter(([q, m]) => q !== k && (n % m === 0 || m % n === 0)).map(([q]) => q + 1);
        warn.textContent = clash.length ? 'shares points with ' + clash.join(', ') : ''; } }); });
/*}F*/
/*F{*//*PC*/
    // ---- PRESET CORNERS (trial 62): PRESETS ON and the engine in MORPH; on each corner card its preset (LOAD from the bank, CAPTURE the
    //      sound as it is now, CLEAR). The share bar shows how much of each corner's preset is in the sound.
    const PCK = O.PC_KEYS, ENG_NAME = { m: 'MOSAIC', w: 'WT', f: 'FORMULA', e: 'ELEMENTS' };
    const pcS = () => S0().pc || (S0().pc = { on: false, engine: 'm', slots: [null, null, null, null], names: ['', '', '', ''] });
    const pcPut = (o) => { const p = Object.assign({}, pcS(), o); put({ pc: p }); };
    const pr = row('orb-stack'); const pcOn = btn('switch orb-pcon', 'PRESETS ON', 'Each corner holds a preset of one engine; the point morphs between them (numbers glide, everything else comes from the leading corner). ORB ON can stay on too.');
    pcOn.addEventListener('click', () => pcPut({ on: !pcS().on }));
    const pcEng = el('select', 'slim'); Object.keys(PCK).forEach((e) => { const o = el('option', '', ENG_NAME[e]); o.value = e; pcEng.append(o); });
    pcEng.title = 'The engine whose settings the corners hold (changing it empties the corners).';
    pcEng.addEventListener('change', () => pcPut({ engine: pcEng.value, slots: [null, null, null, null], names: ['', '', '', ''] }));
    pr.append(pcOn, lab('ENGINE'), pcEng); mP.append(pr);
    const pcPart = (st, e) => { const v = st && st[PCK[e]]; return v && typeof v === 'object' ? JSON.parse(JSON.stringify(v)) : null; };
    const usable = (p, e) => e === 'm' || (p[PCK[e]] && p[PCK[e]].on);
    const pcUI = cEls.map((ce, k) => {
      const box = el('div', 'orb-pc-slot'); const nm = el('b', 'orb-pc-name', '—');
      const sel = el('select', 'slim'); sel.title = 'Load a preset into this corner (its ' + 'settings for the chosen engine).';
      let selFor = '';
      const fill = () => { const e = pcS().engine; if (selFor === e) return; selFor = e; sel.innerHTML = '';
        const o0 = el('option', '', 'LOAD…'); o0.value = ''; sel.append(o0);
        FACTORY.forEach((p) => { if (!usable(p, e)) return; const o = el('option', '', p.name); o.value = p.name; sel.append(o); }); };
      sel.addEventListener('focus', fill); sel.addEventListener('pointerdown', fill);
      sel.addEventListener('change', () => { const n = sel.value; sel.value = ''; if (!n) return; const p = FACTORY.find((q) => q.name === n); if (!p) return;
        const st = normalize(clone(p)), part = pcPart(st, pcS().engine); if (!part) return;
        const sl = pcS().slots.slice(), na = pcS().names.slice(); sl[k] = part; na[k] = n; pcPut({ slots: sl, names: na }); });
      const cap = btn('orb-pc-cap', 'CAPTURE', 'Store the sound as it is now (this engine\'s settings) in this corner.');
      cap.addEventListener('click', () => { const e = pcS().engine, part = pcPart(state, e); if (!part) return; const sl = pcS().slots.slice(), na = pcS().names.slice(); sl[k] = part; na[k] = (loaded(e) || ENG_NAME[e]) + ' · captured'; pcPut({ slots: sl, names: na }); });
      const clr = btn('orb-pc-clr', '×', 'Empty this corner (its share goes to the others).');
      clr.addEventListener('click', () => { const sl = pcS().slots.slice(), na = pcS().names.slice(); sl[k] = null; na[k] = ''; pcPut({ slots: sl, names: na }); });
      const r2 = el('div', 'orb-row'); r2.append(sel, cap, clr); box.append(nm, r2); ce.c.append(box); return { box, nm, sel };
    });
    widgets.push({ path: 'orb', paint: () => { const P = pcS(), on = !!P.on; pcOn.classList.toggle('on', on); pcEng.value = P.engine;
      cEls.forEach((ce, k) => { ce.sel.style.display = on ? 'none' : ''; ce.what.style.display = on ? 'none' : ''; pcUI[k].box.style.display = on ? '' : 'none';
        pcUI[k].nm.textContent = P.slots[k] ? (P.names[k] || 'preset') : '— empty —'; }); } });
/*}F*/    const [oP] = panel('orb-orbit', 'ORBIT', 'The point travels by itself around the X / Y point, locked to the SEQ (one turn = DIVISION). SIZE 0 = by hand.');
    const or1 = row(); addSwitch(or1, { path: 'orb.orbit', label: 'ORBIT ON' });
    or1.append(lab('SHAPE'));
    const shSel = el('select', 'slim orb-shape'); C.GROUPS.forEach(([g, ks]) => { const og = el('optgroup', ''); og.label = g; ks.forEach((k) => { const o = el('option', '', C.SHAPE_NAMES[k]); o.value = k; og.append(o); }); shSel.append(og); });
    shSel.title = 'The path: shapes, spirals (Archimedean, Fermat, Vogel, Doyle, hyperbolic, logarithmic, helix, Nielsen, Doppler, galactic), attractors (Lorenz, Rössler, Aizawa, Thomas, Chaos), the path you drew, or a wavetable seen in 3D.';/*F{*//*SL*/
    shSel.title = 'The path: shapes; SACRED (Seed of Life, Flower of Life, Metatron\'s Cube, Nested Vesica, Vesica Chain, Rosette, Pinwheel, Golden Mandala, Whirlpool, Twisted Torus, Ribbon Wave: BLOOM, BREATHE, PETALS); spirals (Archimedean, Fermat, logarithmic, galactic); attractors (Lorenz, Rössler, Aizawa, Thomas, Chaos); the path you drew, a wavetable, an oscillator.';/*}F*/
    shSel.addEventListener('change', () => { const k = +shSel.value, o = { shape: k, orbit: true }; if (k === C.WAVE && !S0().path.length) Object.assign(o, wavePath(S0().wt || firstTable())); put(o); });
    or1.append(shSel); widgets.push({ path: 'orb.shape', paint: () => { /*F{*//*SL*/const k0 = S0().shape; if (!shSel.querySelector('option[value="' + k0 + '"]')) { const o = el('option', '', C.SHAPE_NAMES[k0] + ' (retired)'); o.value = k0; shSel.append(o); }   // a patch with a retired spiral still shows (and plays) it
/*}F*/shSel.value = String(S0().shape); } });
    const wtRow = row(); wtRow.append(lab('TABLE')); const wtSel = el('select', 'slim'); wtRow.append(wtSel); wtSel.title = 'The wavetable the path follows: its frames stacked into the pad, read across one after another.';
    const tables = () => { try { return window.MosaicWT.bank.json.tables; } catch (e) { return []; } };
    const firstTable = () => (tables()[0] || {}).id || '';
    // a wavetable as a path (its 2048-sample frames read by WT's own renderer)
    const wavePath = (id) => { const t = (window.MosaicWT && window.MosaicWT.bank.byId[id]) || null; if (!t || !window.WT) return { wt: id, path: [] };
      try { return { wt: id, path: C.wavePath((m) => window.WT.renderFrame(t, m), 12, 21) }; } catch (e) { console.error('ORB wavetable:', e); return { wt: id, path: [] }; } };
    wtSel.addEventListener('change', () => put(Object.assign({ shape: C.WAVE, orbit: true }, wavePath(wtSel.value))));
    widgets.push({ path: 'orb', paint: () => { const s = S0(); wtRow.style.display = s.shape === C.WAVE ? '' : 'none';
      if (!wtSel.options.length) tables().forEach((t) => { const o = el('option', '', t.name + ' · ' + (t.category || '')); o.value = t.id; wtSel.append(o); });
      wtSel.value = s.wt || firstTable(); } });
    // OSCILLATOR: the waveform the point traces, tweaked live (or LINKed to MOSAIC layer A or B's oscillator)
    const oscBox = el('div', 'orb-osc');
    const os1 = row(); os1.append(lab('WAVE')); addSegments(os1, { path: 'orb.osc.wave', options: [[0, 'SINE'], [1, 'TRI'], [2, 'SAW'], [3, 'SQUARE']] });
    os1.append(lab('LINK')); addSegments(os1, { path: 'orb.osc.link', options: [['', 'OWN'], ['A', 'LAYER A'], ['B', 'LAYER B']] });
    os1.lastElementChild.title = 'OWN: these settings. LAYER A / B: the path follows that MOSAIC layer\'s oscillator as you tweak it (wave, FM ratio and index, PD, fold, xmod, sub).';
    const okn2 = el('div', 'orb-dials orb-oscdials');
    [['ratio', 'RATIO', 0.25, 8, 2, (v) => v.toFixed(2)], ['index', 'FM', 0, 8, 0, (v) => v.toFixed(1)], ['pd', 'PD', 0, 1, 0, (v) => Math.round(v * 100) + '%'], ['fold', 'FOLD', 0, 1, 0, (v) => Math.round(v * 100) + '%'],
      ['xmod', 'XMOD', 0, 1, 0, (v) => Math.round(v * 100) + '%'], ['sub', 'SUB', 0, 1, 0, (v) => Math.round(v * 100) + '%'], ['phase', 'PHASE', 0, 1, 0.25, (v) => Math.round(v * 360) + '°']]
      .forEach(([k, l, mn, mx, d, f]) => addKnob(okn2, { path: 'orb.osc.' + k, label: l, min: mn, max: mx, def: d, format: f }));
    [...okn2.children].forEach((n, i) => { n.title = ['Y turns this many times for each turn of X (whole numbers close the picture; others drift).', 'FM: X pushes Y\'s phase (more = tangled loops).', 'Phase distortion: bends the wave\'s speed within each cycle.', 'Folds the wave back on itself.', 'Cross-mod: Y pushes X back.', 'A loop an octave down mixed in (two cycles to close).', 'Where Y starts against X (90° = a circle at ratio 1).'][i]; });
    oscBox.append(os1, okn2);
/*F{*//*SL*/
    // SACRED: BLOOM (open / close the figure), BREATHE (BLOOM swinging once per loop), PETALS (the seed's circles, the whirlpool's and pinwheel's arms)
    const sacBox = el('div', 'orb-dials orb-sacdials');
    addKnob(sacBox, { path: 'orb.bloom', label: 'BLOOM', min: 0, max: 1, def: 0.5, format: (v) => Math.round(v * 100) + '%' });
    addKnob(sacBox, { path: 'orb.breathe', label: 'BREATHE', min: 0, max: 1, def: 0, format: (v) => (v < 0.005 ? 'OFF' : Math.round(v * 100) + '%') });
    addKnob(sacBox, { path: 'orb.petals', label: 'PETALS', min: 0, max: 8, def: 0, step: 1, format: (v) => (Math.round(v) < 3 ? 'AUTO' : String(Math.round(v))) });
    [...sacBox.children].forEach((n, i) => { n.title = ['50 % is the figure as drawn. Circles grow or shrink about their own centres (Seed, Flower, Metatron, the vesicas, Rosette); the pinwheel\'s curls, the torus\'s hollow, and the ribbon\'s width open and close. (The golden spirals stay as they are.)', 'BLOOM swings by this much, once per loop: the figure breathes in and out.', 'The Seed\'s circles, the Rosette\'s, the Pinwheel\'s, the Golden Mandala\'s and the Whirlpool\'s arms (AUTO: 6, 4, 4, 4, 5).'][i]; });
    widgets.push({ path: 'orb', paint: () => { if (!sacBox.parentNode && oscBox.parentNode) oscBox.after(sacBox); sacBox.style.display = C.SACRED && C.SACRED.indexOf(S0().shape) >= 0 ? '' : 'none'; } });
/*}F*/    widgets.push({ path: 'orb', paint: () => { const s = S0(); oscBox.style.display = s.shape === C.OSC ? '' : 'none'; okn2.classList.toggle('linked', !!(s.osc && s.osc.link)); } });
    const mo = row(); mo.append(lab('MOTION')); addSegments(mo, { path: 'orb.motion', options: [[0, 'SMOOTH'], [1, 'SEQ STEPS']] });
    mo.lastElementChild.title = 'SMOOTH: along the curve. SEQ STEPS: on the curve once per step (STEP), gliding to the next (GLIDE), until the loop comes round again.';
    const or2 = row(); or2.append(lab('DIRECTION')); addSegments(or2, { path: 'orb.dir', options: [[0, 'FORWARD'], [1, 'REVERSE'], [2, 'PING-PONG']] });
    const or3 = row(); or3.append(lab('DIVISION')); addSelect(or3, { path: 'orb.div', numeric: true, options: C.DIV_NAMES.map((n, i) => [i, n]) });
    or3.lastElementChild.title = 'One turn of the path, at the SEQ tempo.';
    or3.append(lab('STEP')); addSelect(or3, { path: 'orb.step', numeric: true, options: C.STEP_NAMES.map((n, i) => [i, n]) });
    or3.lastElementChild.title = 'SEQ STEPS: how long each point lasts.';
    const okn = el('div', 'orb-dials');
    addKnob(okn, { path: 'orb.size', label: 'SIZE', min: 0, max: 1, def: 1, format: (v) => (v < 0.005 ? 'HAND' : Math.round(v * 100) + '%') });
    addKnob(okn, { path: 'orb.rot', label: 'ROTATE', min: -180, max: 180, def: 0, format: (v) => Math.round(v) + '°' });
    addKnob(okn, { path: 'orb.tilt', label: 'TILT', min: -90, max: 90, def: 0, format: (v) => Math.round(v) + '°' });
    addKnob(okn, { path: 'orb.chaos', label: 'CHAOS', min: 0, max: 1, def: 0, format: (v) => (v < 0.005 ? 'OFF' : Math.round(v * 100) + '%') });
    addKnob(okn, { path: 'orb.glide', label: 'GLIDE', min: 0, max: 1, def: 0.3, format: (v) => Math.round(v * 100) + '%' });
    [...okn.children].forEach((n, i) => { n.title = ['How far the path reaches (0: the point stays where you put it).', 'Turns the path around the point.', 'Tips the path toward you: the helix, the attractors and the wavetable are seen in 3D.', 'A wandering added to any path.', 'SEQ STEPS: how much of each step glides to the next point.'][i]; });
    const dr = el('div', 'orb-draw'); const dcv = el('canvas', ''); dr.append(dcv); dr.title = 'Draw a path here (it becomes the DRAWN shape, around the X / Y point).';
    const drB = btn('orb-small', 'DRAW ON PAD', 'Draw a path straight onto the pad (it plays as DRAWN, the pad\'s full size).'); let drawMode = false;
    drB.addEventListener('click', () => { drawMode = !drawMode; drB.classList.toggle('on', drawMode); });
    padH.insertBefore(drB, status);
    const clB = btn('', 'CLEAR DRAWING', 'Clear the drawn path.'); clB.addEventListener('click', () => put({ draw: [] }));
    const db = el('div', 'orb-big orb-one'); db.append(clB);
    oP.append(or1, wtRow, oscBox, mo, or2, or3, okn, dr, db); right.append(oP);

    // ---- drawing: a path in -1..1, at most MAXP points spaced evenly along it
    const resample = (pts) => {
      if (pts.length < 4) return [];
      const P = []; for (let i = 0; i < pts.length; i += 2) P.push([pts[i], pts[i + 1]]);
      const d = [0]; for (let i = 1; i < P.length; i++) d.push(d[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
      const L = d[d.length - 1]; if (L < 0.05) return [];
      const n = Math.min(C.MAXP, Math.max(8, Math.round(L * 20))), out = []; let j = 0;
      for (let i = 0; i < n; i++) { const s = L * i / n; while (j < P.length - 2 && d[j + 1] < s) j++; const f = (s - d[j]) / Math.max(1e-9, d[j + 1] - d[j]);
        out.push(+(P[j][0] + (P[j + 1][0] - P[j][0]) * f).toFixed(3), +(P[j][1] + (P[j + 1][1] - P[j][1]) * f).toFixed(3)); }
      return out;
    };
    const rel = (e, node) => { const r = node.getBoundingClientRect(); return [Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)), Math.max(0, Math.min(1, (e.clientY - r.top) / r.height))]; };
    let stroke = null;
    pad.addEventListener('pointerdown', (e) => {
      pad.setPointerCapture(e.pointerId); const [x, y] = rel(e, pad);
      if (drawMode) { stroke = { pts: [2 * x - 1, 2 * y - 1], pad: true }; return; }
      stroke = { drag: true }; putSoon({ x: +x.toFixed(3), y: +y.toFixed(3) }); recordAuto('orb.x', x); recordAuto('orb.y', y);
    });
    pad.addEventListener('pointermove', (e) => {
      if (!stroke) return; const [x, y] = rel(e, pad);
      if (stroke.pts) { stroke.pts.push(2 * x - 1, 2 * y - 1); return; }
      putSoon({ x: +x.toFixed(3), y: +y.toFixed(3) }); recordAuto('orb.x', x); recordAuto('orb.y', y);
    });
    const end = () => {
      if (stroke && stroke.pts) { const d = resample(stroke.pts); if (d.length) { put({ draw: d, x: 0.5, y: 0.5, size: 1, rot: 0, tilt: 0, shape: C.DRAWN, orbit: true }); } drawMode = false; drB.classList.remove('on'); }
      stroke = null;
    };
    pad.addEventListener('pointerup', end); pad.addEventListener('pointercancel', end);
/*F{*//*Q4*/    pad.addEventListener('dblclick', (e) => { if (S0().skin !== 'spiral4') return; const [x, y] = rel(e, pad); if (!C.inEther(x, y)) return;
      const E = window.MosaicElements; if (E && E.bridge) E.bridge.write(Object.assign(JSON.parse(JSON.stringify(E.S)), { rCall: (+E.S.rCall || 0) + 1 })); });
/*}F*/    let dstroke = null;
    dr.addEventListener('pointerdown', (e) => { dr.setPointerCapture(e.pointerId); const [x, y] = rel(e, dr); dstroke = [2 * x - 1, 2 * y - 1]; });
    dr.addEventListener('pointermove', (e) => { if (!dstroke) return; const [x, y] = rel(e, dr); dstroke.push(2 * x - 1, 2 * y - 1); });
    const dend = () => { if (dstroke) { const d = resample(dstroke); if (d.length) put({ draw: d, shape: C.DRAWN, orbit: true }); } dstroke = null; };
    dr.addEventListener('pointerup', dend); dr.addEventListener('pointercancel', dend);

    // ---- painting the panels
    widgets.push({ path: 'orb', paint: () => {
      const s = S0();
      status.textContent = !s.on ? 'OFF' : (s.orbit ? 'ORBIT · ' + C.SHAPE_NAMES[s.shape] + ' · ' + C.DIV_NAMES[s.div] + (s.motion ? ' · ' + C.STEP_NAMES[s.step] + ' STEPS' : '') : 'BY HAND');
      status.classList.toggle('on', !!s.on);
      cEls.forEach((c, k) => { c.sel.value = s.corners[k]; });
      const tb = document.querySelector('.tabs [data-page="orb"]'); if (tb) tb.classList.toggle('orb-live', !!s.on);   // the ORB tab's on-light
    } });

    // ---- the pad and the small DRAW box, every frame while the page shows
    let an = null, spec = null, hist = [], lastHist = 0;
    const path = new C.Orbit(); let formKey = '', formPts = [];
    const fit = (canvas, node) => { const r = node.getBoundingClientRect(), dpr = window.devicePixelRatio || 1;
      if (canvas.width !== Math.round(r.width * dpr) || canvas.height !== Math.round(r.height * dpr)) { canvas.width = Math.round(r.width * dpr); canvas.height = Math.round(r.height * dpr); }
      const x = canvas.getContext('2d'); x.setTransform(dpr, 0, 0, dpr, 0, 0); return [x, r.width, r.height]; };
    function analyser() {
      if (an || window.MosaicPlugin || !engine || !engine.ctx || !engine.master) return an;
      an = engine.ctx.createAnalyser(); an.fftSize = 1024; an.smoothingTimeConstant = 0.75; engine.master.connect(an); spec = new Uint8Array(an.frequencyBinCount); return an;
    }
    // 72 bands, log-spaced 60 Hz .. 12 kHz, 0..1 (the whole mix, or one engine's analyser)
    function bands(a0) {
      const a = a0 || analyser(); if (!a) return null; if (!spec || spec.length !== a.frequencyBinCount) spec = new Uint8Array(a.frequencyBinCount); a.getByteFrequencyData(spec);
      const sr = engine.ctx.sampleRate, N = spec.length, out = new Float32Array(72);
      for (let i = 0; i < 72; i++) { const f0 = 60 * Math.pow(200, i / 72), f1 = 60 * Math.pow(200, (i + 1) / 72); let a = Math.floor(f0 / (sr / 2) * N), b = Math.max(a + 1, Math.ceil(f1 / (sr / 2) * N)); let m = 0; for (let j = a; j < b && j < N; j++) m = Math.max(m, spec[j]); out[i] = m / 255; }
      return out;
    }
/*F{*//*Q4*/
    /* the QUADRUPLE SPIRAL skin: four tapered arms from the middle, each coiling 1.35 turns into its well's eye (fine at the middle, heavy
       toward the eye: deeper = harder). It moves only with the synth: an arm swells with its share of the sound times what the engine is
       playing now (its output level); no glow, no motion of its own. The ETHER diamond in the middle; DEPTH on the leading well. */
    const lvlBuf = new Float32Array(1024), lvl = {};
    const levelOf = (key) => { const a = O.analysers[key]; if (!a) return 0; a.getFloatTimeDomainData(lvlBuf); let m = 0; for (let i = 0; i < lvlBuf.length; i++) { const v = Math.abs(lvlBuf[i]); if (v > m) m = v; }
      const prev = lvl[key] || 0, nv = m > prev ? m : prev * 0.86; lvl[key] = nv; return Math.min(1, nv * 2.2); };
    function wellArm(k, n) { const [ex, ey] = C.WELL_POS[k], a0 = Math.atan2(0.5 - ey, 0.5 - ex), r0 = C.WELL_R, pts = [];
      for (let i = 0; i <= n; i++) { const t = i / n, r = r0 * Math.pow(1 - t, 1.1) + 0.012 * t, a = a0 + 1.35 * 2 * Math.PI * t; pts.push([ex + r * Math.cos(a), ey + r * Math.sin(a), t]); } return pts; }
    const ARMS = [0, 1, 2, 3].map((k) => wellArm(k, 160));
    function drawWells(x, W, H, s, L) {
      const pc = s.pc && s.pc.on && !s.on, eng = pc ? s.pc.engine : null;
      for (let k = 0; k < 4; k++) {
        const share = L.g[k] * L.g[k], live = s.on || pc ? levelOf(eng || s.corners[k]) : 0, sw = 1 + 1.6 * share * live, A = ARMS[k], Lf = [], Rt = [];
        for (let i = 0; i < A.length; i++) { const p0 = A[Math.max(0, i - 1)], p1 = A[Math.min(A.length - 1, i + 1)], dx = (p1[0] - p0[0]) * W, dy = (p1[1] - p0[1]) * H, len = Math.hypot(dx, dy) || 1, hw = (1 + 9 * Math.pow(A[i][2], 1.2)) * sw / 2;
          const X = A[i][0] * W, Y = A[i][1] * H; Lf.push([X - dy / len * hw, Y + dx / len * hw]); Rt.push([X + dy / len * hw, Y - dx / len * hw]); }
        x.beginPath(); x.moveTo(Lf[0][0], Lf[0][1]); for (const q of Lf) x.lineTo(q[0], q[1]); for (let i = Rt.length - 1; i >= 0; i--) x.lineTo(Rt[i][0], Rt[i][1]); x.closePath();
        x.fillStyle = rgba(COL[k], 0.22 + 0.55 * share); x.fill();
        x.fillStyle = rgba(COL[k], 0.85); x.font = '600 10px system-ui, sans-serif'; const [ex, ey] = C.WELL_POS[k], side = ex < 0.4 ? 'left' : ex > 0.6 ? 'right' : 'center';
        x.textAlign = side; const tx = side === 'left' ? 8 / W : side === 'right' ? 1 - 8 / W : ex, ty = ey + (ey - 0.5) * 0.52; x.fillText(C.WELL_NAMES[k] + (pc && s.pc.names[k] ? ' · ' + s.pc.names[k].split(' — ')[0].toUpperCase() : ''), tx * W, ty * H + 3);
      }
      const R = C.ETHER_R; x.strokeStyle = L.ether ? 'rgba(239,226,196,.9)' : 'rgba(239,226,196,.35)'; x.lineWidth = 1; x.beginPath(); x.moveTo(0.5 * W, (0.5 - R) * H); x.lineTo((0.5 + R) * W, 0.5 * H); x.lineTo(0.5 * W, (0.5 + R) * H); x.lineTo((0.5 - R) * W, 0.5 * H); x.closePath(); x.stroke();
      x.fillStyle = 'rgba(239,226,196,.55)'; x.font = '600 9px system-ui, sans-serif'; x.textAlign = 'center'; x.fillText(L.ether ? 'ETHER · 7/8' : 'ETHER', 0.5 * W, (0.5 + R) * H + 11);
      if (pc && L.depth !== undefined && !L.ether) { const k = L.well, [ex, ey] = C.WELL_POS[k]; x.strokeStyle = rgba(COL[k], 0.8); x.beginPath(); x.arc(ex * W, ey * H, C.WELL_R * W * (1 - L.depth) + 2, 0, 7); x.stroke();
        const side = ex < 0.4 ? 'left' : ex > 0.6 ? 'right' : 'center', tx = side === 'left' ? 8 : side === 'right' ? W - 8 : ex * W, ty = (ey + (ey - 0.5) * 0.52) * H + 16;
        x.textAlign = side; x.fillStyle = rgba(COL[k], 0.95); x.font = '600 10px system-ui, sans-serif'; x.fillText('DEPTH ' + Math.round(L.depth * 100) + '%', tx, ty); }
      x.textAlign = 'start';
    }
/*}F*//*F{*//*S8*/
    /* the CELESTIAL EYE at ETHER (the QUADRUPLE SPIRAL pad): it changes nothing; it looks back. Its iris follows the point; inside the pupil
       the whole emblem again, and again (three deep), each looking a little behind the one outside it: eyes looking back at eyes looking on. */
    const live8 = [0, 1, 2, 3].map(() => ({ slow: 0, hit: 0, lv: 0, w: new Float32Array(90) })), wbuf = new Float32Array(1024);   // the living stars: each corner's slow level, its hit, its level, its wave
    const gaze = [[0, 0], [0, 0], [0, 0]];
    function eyeAt(x, cx, cy, R, lvl, tgt) {
      const g = gaze[lvl]; g[0] += (tgt[0] - g[0]) * (0.22 / (lvl + 1)); g[1] += (tgt[1] - g[1]) * (0.22 / (lvl + 1));
      const q2 = (p0, c, p1) => x.quadraticCurveTo(c[0], c[1], p1[0], p1[1]), P = (r, a) => [cx + r * Math.cos(a), cy + r * Math.sin(a)];
      x.beginPath();
      for (let i = 0; i < 8; i++) { const th = i * Math.PI / 4 - Math.PI / 2, card = i % 2 === 0, tip = R * (card ? 2.15 : 1.68), hb = card ? 0.27 : 0.24, cd = R + (tip - R) * 0.36, cs = hb * 0.22;
        const a1 = P(R, th - hb), a2 = P(R, th + hb), T = P(tip, th); x.moveTo(a1[0], a1[1]); q2(a1, P(cd, th - cs), T); q2(T, P(cd, th + cs), a2); }
      x.moveTo(cx + R, cy); x.arc(cx, cy, R, 0, 2 * Math.PI);
      const h = R * 0.45, ar = (R * R + h * h) / (2 * h), off = ar - h, sa = Math.asin(R / ar);
      x.moveTo(cx - R, cy); x.arc(cx, cy + off, ar, -Math.PI / 2 - sa, -Math.PI / 2 + sa); x.arc(cx, cy - off, ar, Math.PI / 2 - sa, Math.PI / 2 + sa);
      x.stroke();
      const iris = h * 0.96 * 0.72, pupil = iris * 0.55, ix = cx + g[0] * (R - iris) * 0.55, iy = cy + g[1] * (h - iris) * 0.9;   // the iris looks toward the point, inside the lids
      x.beginPath(); x.arc(ix, iy, iris, 0, 2 * Math.PI); x.stroke();
      if (lvl < 2) { x.beginPath(); x.arc(ix, iy, pupil, 0, 2 * Math.PI); x.stroke(); eyeAt(x, ix, iy, pupil / 2.25, lvl + 1, tgt); }
      else { x.beginPath(); x.arc(ix, iy, pupil, 0, 2 * Math.PI); x.fill(); }
    }
    function drawEye(x, W, H, L) {
      const dx = L.x - 0.5, dy = L.y - 0.5, m = Math.hypot(dx, dy), t = m > 1e-6 ? [dx / Math.max(m, 0.25), dy / Math.max(m, 0.25)] : [0, 0];
      x.save(); x.strokeStyle = 'rgba(239,226,196,.5)'; x.fillStyle = 'rgba(239,226,196,.5)'; x.lineWidth = 1; eyeAt(x, W / 2, H / 2, W * 0.03, 0, t); x.restore();
    }
/*}F*/    const rgba = (hex, a) => `rgba(${parseInt(hex.slice(1, 3), 16)},${parseInt(hex.slice(3, 5), 16)},${parseInt(hex.slice(5, 7), 16)},${a.toFixed(3)})`;
    (function draw() {
      requestAnimationFrame(draw); if (!pageNode.classList.contains('on')) return;
      { const pb = pageNode.getBoundingClientRect(), pt = pad.getBoundingClientRect(), k = pad.offsetHeight ? pt.height / pad.offsetHeight : 1;   // square, as big as the page shows (Mosaic scales its UI: k)
        const avail = Math.floor((pb.bottom - pt.top) / (k || 1) - 18), wide = Math.floor(padP.clientWidth - 24);
        const h = Math.max(280, Math.min(avail, wide)) + 'px'; if (pad.style.height !== h) { pad.style.height = h; pad.style.width = h; } }
      const s = S0(), L = O.live, [x, W, H] = fit(cv, pad); x.clearRect(0, 0, W, H);
      const px = (u) => u * W, py = (v) => v * H, nk = nearest(), col = COL[nk];
      // depth: a soft glow toward the corner that is winning
      const gr = x.createRadialGradient(px(L.x), py(L.y), 0, px(L.x), py(L.y), Math.max(W, H)); gr.addColorStop(0, rgba(col, s.on ? 0.10 : 0.04)); gr.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = gr; x.fillRect(0, 0, W, H);
      x.strokeStyle = 'rgba(255,255,255,.07)'; x.lineWidth = 1; x.beginPath(); x.moveTo(W / 2, 0); x.lineTo(W / 2, H); x.moveTo(0, H / 2); x.lineTo(W, H / 2); x.stroke();
/*F{*//*Q4*/      if (s.skin === 'spiral4') drawWells(x, W, H, s, L);
/*}F*/      // the sound now, around the X / Y point
      const cx = px(s.x), cy = py(s.y), Rr = Math.min(W, H);
      if (s.view !== 'off' && s.on) {
        const b = s.view === 'rings' ? bands() : null;
        if (s.view === 'star' && !window.MosaicPlugin) {
          // four stars over each other: each engine's own spectrum, in its corner's colour, its size following its share. The
          // spectrum shapes one arm (lows on its centre line, highs to its sides), mirrored and repeated round K points (symmetric
          // across every axis); the four share the same points, so it stays one star made of four coloured layers that add where they overlap.
          const K = 8, M = 6, r0 = Rr * 0.03, half = Math.PI / K, sub = half / M;
          const order = [0, 1, 2, 3].sort((p, q) => L.g[p] - L.g[q]);
          x.save(); x.globalCompositeOperation = 'lighter';
/*F{*//*ST*/          x.globalCompositeOperation = 'screen';   // and screened, not added: the middle no longer burns out to white
/*}F*/          for (const k of order) {
            const an2 = O.analysers[s.corners[k]], bk = an2 && L.active[k] ? bands(an2) : null; if (!bk) continue;
            const share = L.g[k] * L.g[k], prof = [];
            for (let j = 0; j < M; j++) { const lo = Math.floor(j * 72 / M), hi = Math.floor((j + 1) * 72 / M); let v = 0; for (let q = lo; q < hi; q++) v = Math.max(v, bk[q]); prof.push(r0 + Rr * 0.32 * Math.pow(v, 1.4) * (1 - 0.1 * j)); }
            if (prof.every((r) => r < r0 * 1.2)) continue;
/*F{*//*S8*/            { // trial 68: LIVING STARS. Each corner's star {n/m}, filled, growing and receding with its engine, and its edge a WAVE: the engine's own
              // waveform (what it is playing now) wrapped round the star's outline (mirrored: balanced), eased from frame to frame. The outline is the {n/m}
              // star's own (its valleys sharper on a hit); the size its loudness and share. The woven {n/m} lines faintly inside it.
              const SP = String(s.stars && s.stars[k] || C.STAR_DEF[k]).split('/').map(Number), n = SP[0], m = SP[1], gcd = (a, b) => (b ? gcd(b, a % b) : a), comps = gcd(n, m);
              let lv = 0; for (let q = 0; q < 72; q++) lv = Math.max(lv, bk[q]);
              const st = live8[k]; st.slow += (lv - st.slow) * 0.08; st.hit = Math.max(st.hit * 0.82, Math.max(0, lv - st.slow) * 2.5); st.lv += (lv - st.lv) * 0.25;
              { const a2 = O.analysers[s.corners[k]]; if (a2) { a2.getFloatTimeDomainData(wbuf); let mx = 1e-4; for (let q = 0; q < 720; q++) mx = Math.max(mx, Math.abs(wbuf[q]));
                  for (let q = 0; q < 90; q++) st.w[q] += (wbuf[q * 8] / mx - st.w[q]) * 0.5; } }   // the waveform, normalised, eased
              const Rb = r0 * 2 + Rr * 0.2 * (0.3 + 0.7 * Math.pow(st.lv, 1.1)) * (0.55 + 0.45 * Math.sqrt(share)), innerG = Math.cos(Math.PI * m / n) / Math.cos(Math.PI * (m - 1) / n);
              const inner = Math.max(0.15, Math.min(0.92, innerG * (1 - 0.35 * Math.min(1, st.hit)))), sec = 2 * Math.PI / n, hs = sec / 2, N = 360, amp = 0.22 * Math.min(1, st.lv * 1.5);
              const outline = (l) => inner / (inner * Math.cos(l) + ((1 - inner * Math.cos(hs)) / Math.sin(hs)) * Math.sin(l));   // a straight-edged star, tip at l = 0
              const wave = (u) => { const d = Math.min(u, 1 - u) * 2 * 89, i0 = Math.floor(d), f = d - i0; return st.w[i0] + (st.w[Math.min(89, i0 + 1)] - st.w[i0]) * f; };
              x.beginPath();
              for (let i = 0; i <= N; i++) { const u = i / N, th = u * 2 * Math.PI, l = Math.abs(((th % sec) + sec) % sec - hs), r = Rb * outline(hs - l) * (1 + amp * wave(u)), a = th - Math.PI / 2;
                if (i) x.lineTo(cx + r * Math.cos(a), cy + r * Math.sin(a)); else x.moveTo(cx + r * Math.cos(a), cy + r * Math.sin(a)); }
              x.closePath(); x.fillStyle = rgba(COL[k], 0.07 + 0.22 * share); x.fill(); x.strokeStyle = rgba(COL[k], 0.45 + 0.55 * share); x.lineWidth = 1.2; x.stroke();
              const tip = []; for (let j = 0; j < n; j++) { const a = -Math.PI / 2 + j * sec, r = Rb * (1 + amp * wave(j / n)); tip.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]); }
              x.beginPath(); for (let c0 = 0; c0 < comps; c0++) { let j = c0; x.moveTo(tip[j][0], tip[j][1]); for (let i = 0; i < n / comps; i++) { j = (j + m) % n; x.lineTo(tip[j][0], tip[j][1]); } x.closePath(); }
              x.strokeStyle = rgba(COL[k], 0.15 + 0.2 * share); x.lineWidth = 0.8; x.stroke();
              continue; }
/*}F*//*F{*//*ST*/            { // trial 67: each engine a true star polygon {n/m}: MOSAIC {8/3} octagram, WT {6/2} hexagram (two triangles, the Seed of Life's grid),
              // FORMULA {10/3} decagram, ELEMENTS {12/5} dodecagram. Regular: every point as long as its engine is loud (the spectrum a slight
              // shimmer on the points), the whole star with its share; drawn as lines (no light added up in the middle)
              const SP = [[8, 3], [6, 2], [10, 3], [12, 5]][k], n = SP[0], m = SP[1], gcd = (a, b) => (b ? gcd(b, a % b) : a), comps = gcd(n, m), half = n / 2 + 1, V = [];
              let lv = 0; for (let q = 0; q < 72; q++) lv = Math.max(lv, bk[q]);   // a regular star: every point as long as the engine is loud, the spectrum a ±15 % shimmer on its points
              for (let j = 0; j < n; j++) { const idx = Math.min(j, n - j), lo = Math.floor(idx * 72 / half), hi = Math.max(lo + 1, Math.floor((idx + 1) * 72 / half)); let v = 0; for (let q = lo; q < hi; q++) v = Math.max(v, bk[q]);
                const rad = r0 * 3 + Rr * 0.36 * Math.pow(lv, 1.2) * (0.85 + 0.15 * (lv > 0 ? v / lv : 0)) * (0.55 + 0.45 * Math.sqrt(share)), a = -Math.PI / 2 + j * 2 * Math.PI / n; V.push([cx + rad * Math.cos(a), cy + rad * Math.sin(a)]); }
              x.beginPath(); for (let c0 = 0; c0 < comps; c0++) { let j = c0; x.moveTo(V[j][0], V[j][1]); for (let i = 0; i < n / comps; i++) { j = (j + m) % n; x.lineTo(V[j][0], V[j][1]); } x.closePath(); }
              x.fillStyle = rgba(COL[k], 0.05 + 0.2 * share); x.fill('evenodd'); x.strokeStyle = rgba(COL[k], 0.45 + 0.55 * share); x.lineWidth = 1.3; x.stroke();
              continue; }
/*}F*/            const turn = 0; x.beginPath(); let first = true;   // all on the same 8 points: one star, four coloured layers
            for (let a = 0; a < K; a++) { const c = -Math.PI / 2 + a * 2 * half + turn;
              for (let side = -1; side <= 1; side += 2) for (let t = 0; t < M; t++) {
                const j = side < 0 ? M - 1 - t : t, ang = c + side * j * sub, vang = c + side * (j + 0.5) * sub;
                const P = [cx + prof[j] * Math.cos(ang), cy + prof[j] * Math.sin(ang)], V = [cx + r0 * Math.cos(vang), cy + r0 * Math.sin(vang)];
                if (side < 0) { if (first) { x.moveTo(V[0], V[1]); first = false; } else x.lineTo(V[0], V[1]); x.lineTo(P[0], P[1]); }
                else { x.lineTo(P[0], P[1]); x.lineTo(V[0], V[1]); }
              } }
            x.closePath(); const sg = x.createRadialGradient(cx, cy, 0, cx, cy, Rr * 0.34); sg.addColorStop(0, rgba(COL[k], 0.25 + 0.5 * share)); sg.addColorStop(1, rgba(COL[k], 0.04));
/*F{*//*ST*/            const sg2 = x.createRadialGradient(cx, cy, 0, cx, cy, Rr * 0.34); sg2.addColorStop(0, rgba(COL[k], 0.03)); sg2.addColorStop(0.4, rgba(COL[k], 0.1 + 0.35 * share)); sg2.addColorStop(1, rgba(COL[k], 0.05)); x.fillStyle = sg2; if (0)   // faint at the middle, fullest toward the points
/*}F*/            x.fillStyle = sg; x.strokeStyle = rgba(COL[k], 0.35 + 0.6 * share); x.lineWidth = 1; x.fill(); x.stroke();
          }
          x.restore();
        } else if (b && s.view === 'rings') {
          const now = performance.now(); if (now - lastHist > 60) { hist.unshift(b); lastHist = now; if (hist.length > 28) hist.pop(); }
          hist.forEach((h, age) => { const r0 = Rr * (0.06 + age * 0.016); for (let i = 0; i < 72; i++) { const v = h[i]; if (v < 0.08) continue; const a = -Math.PI / 2 + i / 72 * Math.PI; for (const sgn of [1, -1]) { const aa = -Math.PI / 2 + sgn * (a + Math.PI / 2); x.strokeStyle = rgba(col, v * (1 - age / 28) * 0.8); x.lineWidth = 1.5; x.beginPath(); x.moveTo(cx + r0 * Math.cos(aa), cy + r0 * Math.sin(aa)); x.lineTo(cx + (r0 + 3 + 9 * v) * Math.cos(aa), cy + (r0 + 3 + 9 * v) * Math.sin(aa)); x.stroke(); } } });
        }
      }
/*F{*//*S8*/      if (s.skin === 'spiral4' && s.eye) drawEye(x, W, H, L);
/*}F*/      // the path: a periodic shape drawn whole, an attractor / Chaos / SEQ steps as the trail it leaves
      if (s.orbit && s.size > 0.005) {
        x.strokeStyle = 'rgba(239,226,196,.55)'; x.lineWidth = 1.3; x.beginPath();
        const whole = C.ATT.indexOf(s.shape) < 0 && s.shape !== C.CHAOS, loop = 4 * C.DIVS[s.div];
        if (whole) { path.setDraw(s.draw); path.setPath(s.path); const o = Object.assign({}, s, { dir: 0, motion: 0, chaos: 0, osc: C.linkOsc(s.osc, state) }), nl = s.shape === C.OSC ? Math.min(8, s.repeats) : 1, np = 400 * nl;
          for (let i = 0; i <= np; i++) { const p = path.at(o, loop * nl * i / np * 0.9999); if (i) x.lineTo(px(p[0]), py(p[1])); else x.moveTo(px(p[0]), py(p[1])); } }
        else {
          // an attractor: its whole form, faint (worked out once per setting), then the trail it has left
          if (C.ATT.indexOf(s.shape) >= 0) { const key = [s.shape, s.x, s.y, s.size, s.rot, s.tilt].join(); if (formKey !== key) { formKey = key; formPts = new C.Orbit().form(s, 24, 3); }
            x.save(); x.strokeStyle = 'rgba(239,226,196,.13)'; x.lineWidth = 1; x.beginPath(); for (let i = 0; i + 1 < formPts.length; i += 2) { if (i) x.lineTo(px(formPts[i]), py(formPts[i + 1])); else x.moveTo(px(formPts[i]), py(formPts[i + 1])); } x.stroke(); x.restore(); x.beginPath(); }
          const t = L.trail; for (let i = 0; i + 1 < t.length; i += 2) { if (i) x.lineTo(px(t[i]), py(t[i + 1])); else x.moveTo(px(t[i]), py(t[i + 1])); }
        }
        x.stroke();
        if (s.motion && whole) { const sb = C.STEPS[s.step], n = Math.min(256, Math.round(loop / sb)), o = Object.assign({}, s, { motion: 0, chaos: 0 }); x.fillStyle = 'rgba(239,226,196,.75)';
          for (let i = 0; i < n; i++) { const p = path.at(o, i * sb); x.beginPath(); x.arc(px(p[0]), py(p[1]), 2.2, 0, 7); x.fill(); } }
      }
      if (stroke && stroke.pts) { x.strokeStyle = '#e2a84a'; x.lineWidth = 2; x.beginPath(); for (let i = 0; i + 1 < stroke.pts.length; i += 2) { const X = px((stroke.pts[i] + 1) / 2), Y = py((stroke.pts[i + 1] + 1) / 2); if (i) x.lineTo(X, Y); else x.moveTo(X, Y); } x.stroke(); }
      // the X / Y ring, the line to the moving dot, the dot in its corner's colour
      x.strokeStyle = 'rgba(255,255,255,.85)'; x.lineWidth = 1.5; x.beginPath(); x.arc(cx, cy, 8, 0, 7); x.stroke();
      if (s.on) { x.strokeStyle = 'rgba(255,255,255,.4)'; x.beginPath(); x.moveTo(cx, cy); x.lineTo(px(L.x), py(L.y)); x.stroke();
        x.fillStyle = col; x.shadowColor = col; x.shadowBlur = 16; x.beginPath(); x.arc(px(L.x), py(L.y), 6, 0, 7); x.fill(); x.shadowBlur = 0; }
      // the corners: engine, what it plays, its share
      cl.forEach((d, k) => { const e = s.corners[k], on = L.active[k]; d.children[1].textContent = C.ENGINE_NAMES[e]; d.children[2].textContent = on ? (s.on ? Math.round(L.g[k] * L.g[k] * 100) + '%' : '') + ' · ' + loaded(e) : 'OFF'; d.classList.toggle('dim', !on); d.style.setProperty('--c', COL[k]); });
      cEls.forEach((c, k) => { const e = s.corners[k], sh = s.on ? L.g[k] * L.g[k] : 0; c.what.textContent = loaded(e) || '—'; c.fill.style.width = (sh * 100) + '%'; c.pc.textContent = s.on ? Math.round(sh * 100) + '% of the sound' + (k === nk ? ' · LEADING' : '') : ''; c.c.classList.toggle('lead', s.on && k === nk); c.c.classList.toggle('dim', !L.active[k]); });
/*F{*//*Q4*/      cl.forEach((d) => { const v = s.skin === 'spiral4' ? 'none' : ''; if (d.style.display !== v) d.style.display = v; });   // the wells name themselves on the pad
      cEls.forEach((c, k) => { const h = c.c.querySelector('h3'), t = (k + 1) + '  ' + (s.skin === 'spiral4' ? C.WELL_NAMES[k] + ' WELL' : POS[k]); if (h && h.textContent !== t) h.textContent = t; });
/*}F*//*F{*//*PC*/      if (s.pc && s.pc.on && !s.on) {   // PRESET CORNERS: the corners are presets; the shares are how much of each is in the sound
        const P = s.pc, sh = [0, 1, 2, 3].map((k) => (P.slots[k] ? L.g[k] * L.g[k] : 0)); let lk = 0; for (let k = 1; k < 4; k++) if (sh[k] > sh[lk]) lk = k;
        cl.forEach((d, k) => { d.children[1].textContent = P.slots[k] ? (P.names[k] || 'preset') : '— empty —'; d.children[2].textContent = P.slots[k] ? Math.round(sh[k] * 100) + '% · ' + (C.ENGINE_NAMES[P.engine] || '') : ''; d.classList.toggle('dim', !P.slots[k]); });
        cEls.forEach((c, k) => { c.fill.style.width = (sh[k] * 100) + '%'; c.pc.textContent = P.slots[k] ? Math.round(sh[k] * 100) + '% of the preset' + (k === lk ? ' · LEADING' : '') : ''; c.c.classList.toggle('lead', k === lk && !!P.slots[k]); c.c.classList.toggle('dim', !P.slots[k]); });
      }
/*}F*/      // the small DRAW box
      { const [g2, w2, h2] = fit(dcv, dr); g2.clearRect(0, 0, w2, h2); const d = dstroke || s.draw; g2.strokeStyle = dstroke ? '#e2a84a' : 'rgba(239,226,196,.7)'; g2.lineWidth = 1.5; g2.beginPath();
        for (let i = 0; i + 1 < d.length; i += 2) { const X = (d[i] + 1) / 2 * w2, Y = (d[i + 1] + 1) / 2 * h2; if (i) g2.lineTo(X, Y); else g2.moveTo(X, Y); } if (!dstroke && d.length > 2) g2.closePath(); g2.stroke(); }
    })();
    return pageNode;
  }
