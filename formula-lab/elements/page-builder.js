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
    const mr = el('div', 're-row'); mr.append(lab('MALLET'));
    addSegments(mr, { path: 'elementsLab.mallet', options: [['auto', 'AUTO'], ['felt', 'FELT'], ['rubber', 'RUBBER'], ['wood', 'WOOD'], ['hand', 'HAND'], ['finger', 'FINGER']] });
    const ek = el('div', 'knobs');
    addKnob(ek, { path: 'elementsLab.force', label: 'FORCE', min: 0, max: 1, def: 0.5, format: pct });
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
    body.append(bk, el('p', 're-note', 'OCTAVE and SIZE: pitch (SIZE also longer, centre = the key). POSITION: where it is struck. DAMP: a hand muting it on release. BEAT: the paired tones\' wobble. WATER: water inside it. Every knob moves sounding notes too, and records into SEQ lanes with ARM.'));

    grid.append(eng, ins, sp, exc, body);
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
    return pageNode;
  }
