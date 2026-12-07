  /* RESONANT ELEMENTS page: Mosaic's own knobs, switches and segments on state.elementsLab (see elements-controller.js) */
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
    const grid = el('div', 're-grid');

    // ---- the engine: on, follow, blend / solo, bus, voices, level
    const eng = el('section', 'panel re-engine');
    const head = el('h3', '', 'RESONANT ELEMENTS'); const status = el('span', 're-status', ''); head.append(status); eng.append(head);
    const r1 = el('div', 're-row');
    addSwitch(r1, { path: 'elementsLab.on', label: 'ON' });
    r1.append(lab('FOLLOW')); addSegments(r1, { path: 'elementsLab.follow', options: [['A', 'A'], ['B', 'B'], ['AB', 'A+B']] });
    r1.append(lab('MODE')); addSegments(r1, { path: 'elementsLab.mode', options: [['blend', 'BLEND'], ['solo', 'SOLO']] });
    addSwitch(r1, { path: 'elementsLab.bus', label: 'BUS' });
    r1.append(lab('VOICES')); addSelect(r1, { path: 'elementsLab.voices', numeric: true, options: [1, 2, 3, 4, 5, 6, 7, 8].map((n) => [n, String(n)]) });
    const eng2 = el('div', 're-row re-engrow');   // the ENGINES row is built after the pages: added at the first paint that finds it
    const lk = el('div', 'knobs re-level'); addKnob(lk, { path: 'elementsLab.level', label: 'LEVEL', min: 0, max: 1.5, def: 0.8, format: pct });
    eng.append(r1, eng2, lk, el('p', 're-note', 'BUS on: through Mosaic\'s FX (SPACE below). Off: straight to the master. SOLO: Mosaic\'s own voices are silent.'));

    // ---- the instrument: choice, its presets, its modes
    const ins = el('section', 'panel re-inst');
    ins.append(el('h3', '', 'INSTRUMENT'));
    const r2 = el('div', 're-row');
    addSelect(r2, { path: 'elementsLab.inst', options: E.ORDER.map((k) => [k, E.INSTRUMENTS[k].name]) });
    const chips = el('div', 're-chips'); r2.append(chips);
    const canvas = el('canvas', 're-modes'); canvas.width = 640; canvas.height = 120;
    const about = el('p', 're-note', '');
    ins.append(r2, canvas, about);

    // ---- excite, body, space
    const exc = el('section', 'panel re-excite');
    exc.append(el('h3', '', 'EXCITE'));
    addSegments(exc, { path: 'elementsLab.excite', options: [['strike', 'STRIKE'], ['rub', 'RUB'], ['breathe', 'BREATHE']] });
    const ek = el('div', 'knobs'); addKnob(ek, { path: 'elementsLab.force', label: 'FORCE', min: 0, max: 1, def: 0.5, format: pct }); exc.append(ek);
    exc.append(el('p', 're-note', 'STRIKE: one hit. RUB and BREATHE sound while the key is held. FORCE: how hard (louder and brighter).'));
    const body = el('section', 'panel re-body');
    body.append(el('h3', '', 'BODY'));
    const bk = el('div', 'knobs');
    addKnob(bk, { path: 'elementsLab.size', label: 'SIZE', min: 0, max: 1, def: 0.5, format: (v) => (v < 0.45 ? 'SMALL ' : v > 0.55 ? 'LARGE ' : '') + pct(v) });
    addKnob(bk, { path: 'elementsLab.material', label: 'MATERIAL', min: 0, max: 1, def: 0.6, format: (v) => (v < 0.34 ? 'SOFT ' : v > 0.66 ? 'HARD ' : '') + pct(v) });
    addKnob(bk, { path: 'elementsLab.decay', label: 'DECAY', min: 0, max: 1, def: 0.5, format: (v) => '×' + Math.pow(2, (v - 0.5) * 4).toFixed(v < 0.25 ? 2 : 1) });
    body.append(bk, el('p', 're-note', 'SIZE: bigger is lower and rings longer (centre = the key\'s pitch). MATERIAL: soft / wood to hard / metal. DECAY: how long it rings.'));
    const sp = el('section', 'panel re-space');
    sp.append(el('h3', '', 'SPACE'));
    addSegments(sp, { path: 'elementsLab.space', options: Object.keys(E.SPACES).map((k) => [k, E.SPACES[k].label]) });
    sp.append(el('p', 're-note', 'Sets Mosaic\'s reverb and delay (FX page) for the room. The instrument itself is dry; with BUS off it bypasses them.'));

    const engIv = setInterval(() => { if (eng2.firstChild) { clearInterval(engIv); return; } if (window.__engRow) { try { eng2.append(window.__engRow()); E.paintRows(); } catch (e) { /* not yet */ } } }, 400);
    grid.append(eng, ins, exc, body, sp);
    pageNode.append(grid);

    // ---- painting: status, presets for this instrument, the mode picture
    let chipsFor = '';
    function drawModes(I) {
      const g = canvas.getContext('2d'), W = canvas.width, H = canvas.height; g.clearRect(0, 0, W, H);
      const x = (f) => 20 + (Math.log2(f / 40) / Math.log2(16000 / 40)) * (W - 40);
      g.strokeStyle = 'rgba(160,165,175,.18)'; g.lineWidth = 1; g.font = '9px sans-serif'; g.fillStyle = 'rgba(160,165,175,.55)';
      [50, 100, 200, 500, 1000, 2000, 5000, 10000].forEach((f) => { g.beginPath(); g.moveTo(x(f), 8); g.lineTo(x(f), H - 14); g.stroke(); g.fillText(f >= 1000 ? f / 1000 + 'k' : String(f), x(f) - 6, H - 3); });
      const L = state.elementsLab || E.S, f0 = 440 * Math.pow(2, (36 + I.transpose - 69) / 12 + (1 - 2 * L.size) * I.sizeSemis / 12);
      I.groups.forEach((grp) => {
        const base = grp.base === 'note' ? f0 * (grp.mul || 1) : grp.base;
        grp.modes.forEach((m) => {
          const f = base * m[0]; if (f > 16000 || f < 40) return;
          const h = Math.max(3, (H - 26) * Math.min(1, m[1])), t = Math.min(1, (grp.t1 || I.t1) * m[2] / 8);
          g.strokeStyle = `rgba(226,168,74,${(0.35 + 0.65 * t).toFixed(2)})`; g.lineWidth = m[3] ? 3 : 2;
          g.beginPath(); g.moveTo(x(f), H - 14); g.lineTo(x(f), H - 14 - h); g.stroke();
        });
      });
      g.fillStyle = 'rgba(160,165,175,.7)'; g.fillText('modes for the key C2 (brighter = rings longer; thick = a beating pair)', 22, 14);
    }
    widgets.push({ path: 'elementsLab', paint: () => {
      const L = state.elementsLab || E.S, I = E.INSTRUMENTS[L.inst] || E.INSTRUMENTS.bowl;
      if (!eng2.firstChild && window.__engRow) { try { eng2.append(window.__engRow()); E.paintRows(); } catch (e) { /* no row yet */ } }
      status.textContent = !L.on ? 'OFF' : (L.mode === 'solo' ? 'SOLO · Mosaic silent' : 'BLEND with Mosaic') + (L.bus === false ? ' · to master' : ' · through FX');
      status.classList.toggle('on', !!L.on);
      about.textContent = E.ABOUT[L.inst] || '';
      if (chipsFor !== L.inst + '|' + state.name) {
        chipsFor = L.inst + '|' + state.name; chips.innerHTML = '';
        FACTORY.filter((p) => p.category === 'Elements' && p.elementsLab && p.elementsLab.inst === L.inst).forEach((p) => {
          const b = el('button', 're-chip' + (p.name === state.name ? ' on' : ''), p.name.replace(/^.*? — /, '')); b.type = 'button'; b.title = 'Load the preset ' + p.name + ' (with its SPACE)';
          b.addEventListener('click', () => B.load(p.name)); chips.append(b);
        });
      }
      drawModes(I);
    } });
    return pageNode;
  }
