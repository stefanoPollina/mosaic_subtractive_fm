  /* RESONANT ELEMENTS page: Mosaic's own knobs, switches and segments on state.elementsLab (see elements-controller.js).
     Its knobs record into SEQ's knob lanes when ARM is on, and play back live (Elements is in the AUTO list).
     Layout (one home per control):
       SETUP    ENGINE · INSTRUMENT · SPACE / EXCITE · BODY · TONE / PLAYING
       SURFACE  the surface                     | PERFORM
       PADS     the pads, PLAYING               | PERFORM
       SCENES   the scenes, the morph, PLAYING  | PERFORM
     PERFORM (live dials, SUSTAIN, CHOKE) and PLAYING are one component each, identical wherever they appear.
     Explanations are hover text (title), never text on the panels. */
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
    if (!E) { pageNode.append(el('p', '', 'Resonant Elements did not load.')); return pageNode; }
    const B = elementsBridge(); E.attach(B);
    const L0 = () => state.elementsLab || E.S;

    // ================= shared parts =================
    const pct = (v) => Math.round(v * 100) + '%';
    const lab = (t) => el('span', 're-lab', t);
    const tip = (node, t) => { node.title = t; return node; };
    const panel = (cls, title, hint) => { const c = el('section', 'panel re-panel ' + cls); const h = el('h3', '', title); if (hint) h.title = hint; c.append(h); return [c, h]; };
    const row = (cls) => el('div', 're-row' + (cls ? ' ' + cls : ''));
    const segs = (parent, path, options, cls) => { addSegments(parent, { path, options }); const s = parent.lastElementChild; if (cls) s.classList.add(cls); return s; };
    const cutHz = (v) => 60 * Math.pow(200, v);
    // every dial, once: its range, read-out and hover text
    const D = {
      force: { label: 'FORCE', min: 0, max: 1, def: 0.5, format: pct, tip: 'How hard each note is played (key velocity scales it).' },
      holdT: { label: 'HOLD TIME', min: 0.1, max: 2, def: 0.5, format: (v) => v.toFixed(2) + ' s', tip: 'A key held this long goes on into the HOLD gesture.' },
      repeatT: { label: 'ROLL GAP', min: 0.05, max: 0.5, def: 0.2, format: (v) => Math.round(v * 1000) + ' ms', tip: 'The same key again within this gap rolls while held.' },
      pressDepth: { label: 'PRESSURE', min: 0, max: 2, def: 1, format: (v) => '×' + v.toFixed(2), tip: 'How much the mod wheel, aftertouch or circling on the SURFACE press into the sound.' },
      bendDepth: { label: 'BEND', min: 0, max: 2, def: 1, format: (v) => '±' + Math.round(v * 50) + '%', tip: 'How far pitch bend moves POSITION.' },
      rate: { label: 'RATE', min: 0, max: 1, def: 0.5, format: (v) => (3 * Math.pow(2, v * 3)).toFixed(v < 0.5 ? 1 : 0) + '/s', tip: 'Speed of rolls and of RUB and SCRAPE strokes.' },
      octave: { label: 'OCTAVE', min: -3, max: 2, def: 0, format: (v) => { const o = Math.round(v); return o > 0 ? '+' + o : String(o); }, tip: 'Pitch in octaves.' },
      size: { label: 'SIZE', min: 0, max: 1, def: 0.5, format: (v) => (v < 0.45 ? 'SMALL' : v > 0.55 ? 'LARGE' : 'KEY'), tip: 'A smaller or larger body: higher and shorter, or lower and longer (centre = the key).' },
      material: { label: 'MATERIAL', min: 0, max: 1, def: 0.6, format: (v) => (v < 0.34 ? 'SOFT' : v > 0.66 ? 'HARD' : 'MID'), tip: 'Soft materials lose their highs quickly; hard ones ring bright.' },
      decay: { label: 'DECAY', min: 0, max: 1, def: 0.5, format: (v) => '×' + Math.pow(2, (v - 0.5) * 4).toFixed(v < 0.25 ? 2 : 1), tip: 'How long it rings.' },
      position: { label: 'POSITION', min: 0, max: 1, def: 0.5, format: (v) => (v < 0.34 ? 'CENTRE' : v > 0.66 ? 'EDGE' : 'MID'), tip: 'Where it is struck: the centre is deep, the edge bright.' },
      damp: { label: 'DAMP', min: 0, max: 1, def: 0, format: (v) => (v < 0.02 ? 'FREE' : pct(v)), tip: 'A hand muting it when the key is released.' },
      beat: { label: 'BEAT', min: 0, max: 1, def: 0.5, format: (v) => '×' + (v <= 0.5 ? v * 2 : 1 + (v - 0.5) * 6).toFixed(1), tip: 'The slow wobble of paired tones.' },
      water: { label: 'WATER', min: 0, max: 1, def: 0, format: (v) => (v < 0.02 ? 'DRY' : pct(v)), tip: 'Water moving inside it (the pitch sways).' },
      cutoff: { label: 'CUTOFF', min: 0, max: 1, def: 1, format: (v) => (v >= 0.999 ? 'OPEN' : cutHz(v) >= 1000 ? (cutHz(v) / 1000).toFixed(1) + 'k' : Math.round(cutHz(v)) + ' Hz'), tip: 'A low-pass on everything Elements plays: 60 Hz to 12 kHz, then OPEN.' },
      reso: { label: 'RESO', min: 0, max: 1, def: 0, format: pct, tip: 'Resonance at the CUTOFF: a ringing peak.' },
      level: { label: 'LEVEL', min: 0, max: 1.5, def: 0.8, format: pct, tip: 'Elements\' output level.' }
    };
/*F{*//*BA*/
    Object.assign(D, {
      air: { label: 'AIR', min: 0, max: 1, def: 0.5, format: pct, tip: 'Breath noise: in the jet and heard around the tone.' },
      overblow: { label: 'OVERBLOW', min: 0, max: 1, def: 0.5, format: (v) => (v < 0.34 ? 'EASY' : v > 0.66 ? 'HARD' : 'MID'), tip: 'How much breath it takes to jump to the next register (it drops back only at less: hysteresis).' },
      vibrato: { label: 'VIBRATO', min: 0, max: 1, def: 0.2, format: pct, tip: 'Breath vibrato (5 Hz), with a touch of pitch.' },
      vowel: { label: 'VOWEL', min: 0, max: 1, def: 0.35, format: (v) => ['OO', 'OH', 'AH', 'EH', 'EE'][Math.min(4, Math.round(v * 4))], tip: 'The mouth inside the didgeridoo: oo, oh, ah, eh, ee.' },
      growl: { label: 'GROWL', min: 0, max: 1, def: 0, format: (v) => (v < 0.02 ? 'OFF' : pct(v)), tip: 'A voice sung into the horn, a fifth above the drone.' }
    });
/*}F*//*F{*//*DV*/
    // CONDITIONS (trial 61): the weather on a rawhide head, and the hide itself. BODY's DAMP (a hand muting it) reads MUTE now.
    Object.assign(D.damp, { label: 'MUTE' });
    const band = (v, names) => names[v < 0.15 ? 0 : v < 0.38 ? 1 : v <= 0.62 ? 2 : v < 0.8 ? 3 : v < 0.92 ? 4 : 5];
    Object.assign(D, {
      heat: { label: 'HEAT', min: 0, max: 1, def: 0.5, format: (v) => band(v, ['COLD', 'COOL', 'MILD', 'WARM', 'HOT', 'TOO HOT']), tip: 'Warming the drum, as by the fire before a ceremony: heat dries and tightens the skin. Up: higher, a firmer attack, a longer ring. Past HOT it turns taut, thin and tinny. Down: cold and slack.' },
      wet: { label: 'DAMP', min: 0, max: 1, def: 0.5, format: (v) => band(v, ['PARCHED', 'DRY', 'NORMAL', 'HUMID', 'WET', 'SOAKED']), tip: 'Moisture in the hide: damp air slackens rawhide and soaks up its highs. Up: flatter, duller, shorter, a bigger sag on hard hits, then a dead thud (a wet paper bag). HEAT dries it out again.' },
      droneLvl: { label: 'DRONE LVL', min: 0, max: 1.5, def: 0.7, format: pct, tip: "The drone pipes' breath against the melody's." },
      rsWet: { label: 'REVERB', min: 0, max: 1, def: 0.5, format: (v) => '×' + Math.pow(2, (v - 0.5) * 2).toFixed(2), tip: 'How much of the room you hear (its own reverb level x1/2 .. x2).' },
      rsSize: { label: 'DECAY', min: 0, max: 1, def: 0.5, format: (v) => '×' + Math.pow(2, (v - 0.5) * 2.4).toFixed(2), tip: 'How long the room rings (x0.44 .. x2.3 of its own decay).' },
      rsEcho: { label: 'ECHO', min: 0, max: 1, def: 0.5, format: (v) => '×' + Math.pow(2, (v - 0.5) * 2).toFixed(2), tip: "The room's feedback echo: its early reflections' repeats and level. More echo also draws the tail out a little." },
      rsTone: { label: 'TONE', min: 0, max: 1, def: 0.5, format: (v) => (v < 0.45 ? 'DARKER' : v > 0.55 ? 'BRIGHTER' : 'ROOM'), tip: "The room's surfaces: darker (soft, absorbent) .. brighter (hard, reflective)." },
      lowAmt: { label: 'LOW', min: 0, max: 1, def: 0.5, format: pct, tip: 'How much LOW: the 808, kick or sub under each note, or the BASS shelf (+12 dB at most, 120 Hz).' },
      skin: { label: 'SKIN', min: 0, max: 1, def: 0.5, format: (v) => (Math.abs(v - 0.5) < 0.02 ? 'FLAT' : (v > 0.5 ? '+' : '') + ((v - 0.5) * 20).toFixed(1) + ' dB'), tip: 'The body of the skin: +-10 dB around 450 Hz.' },
      presence: { label: 'PRESENCE', min: 0, max: 1, def: 0.5, format: (v) => (Math.abs(v - 0.5) < 0.02 ? 'FLAT' : (v > 0.5 ? '+' : '') + ((v - 0.5) * 20).toFixed(1) + ' dB'), tip: 'The top: +-10 dB above 3 kHz.' },
      warmth: { label: 'WARMTH', min: 0, max: 1, def: 0, format: (v) => (v < 0.02 ? 'CLEAN' : pct(v)), tip: 'Soft saturation and a little low-mid weight.' },
      tail: { label: 'TAIL', min: 0, max: 1, def: 0.5, format: (v) => '×' + Math.pow(2, (v - 0.5) * 3).toFixed(2), tip: 'The low ring after the hit: the lowest modes ring shorter or longer (and the 808 / sub tail with them).' },
      hide: { label: 'HIDE', min: 0, max: 1, def: 0.4, format: (v) => ['DEER', 'GOAT', 'CALF', 'ELK', 'HORSE', 'BUFFALO'][Math.round(v * 5)], tip: 'The skin: deer (thin, quick, airy), goat (bright), calf (warm; the most sensitive to the weather), elk, horse, buffalo (thick: lower, slower, a long round ring, steady in the weather). Between two: a blend.' }
    });
/*}F*/    const dials = (parent, keys, cols) => {
      const box = el('div', 're-dials'); box.style.setProperty('--cols', cols || keys.length);
      keys.forEach((k) => { const s = D[k]; const n = addKnob(box, Object.assign({ path: 'elementsLab.' + k }, s)); if (n && s.tip) n.title = s.tip; });
      parent.append(box); return box;
    };

    // ================= SETUP =================
    const grid = el('div', 're-setup');
    const col = () => el('div', 're-col');
    const c1 = col(), c2 = col(), c3 = col();

    // ---- ENGINE: on, follow, blend / solo, bus, voices, the engines row
    const [eng, engH] = panel('re-engine', 'RESONANT ELEMENTS');
    const status = el('span', 're-status', ''); engH.append(status);
    const r1 = row();
    addSwitch(r1, { path: 'elementsLab.on', label: 'ON' });
    r1.append(lab('FOLLOW')); tip(segs(r1, 'elementsLab.follow', [['A', 'A'], ['B', 'B'], ['AB', 'A+B']]), 'Which of Mosaic\'s layers\' keys play Elements.');
    const r2 = row();
    r2.append(lab('MODE')); tip(segs(r2, 'elementsLab.mode', [['blend', 'BLEND'], ['solo', 'SOLO']]), 'BLEND: with Mosaic\'s own sound. SOLO: Mosaic silent.');
    addSwitch(r2, { path: 'elementsLab.bus', label: 'BUS' }); tip(r2.lastElementChild, 'On: through Mosaic\'s FX (the SPACE). Off: straight to the master.');
    r2.append(lab('VOICES')); addSelect(r2, { path: 'elementsLab.voices', numeric: true, options: [1, 2, 3, 4, 5, 6, 7, 8].map((n) => [n, String(n)]) });
    const eng2 = row('re-engrow');   // the ENGINES row is built after the pages: added once it exists
    eng.append(r1, r2, eng2);

    // ---- EXCITE: how it is played
    const [exc] = panel('re-excite', 'EXCITE', 'How it is played. FLAM: a grace hit first. ROLL: hits while held, at RATE. RUB, SCRAPE and BREATHE sound while held.');
    const er = row('re-stack'); er.append(lab('GESTURE'));
    const gs = segs(er, 'elementsLab.excite', [['strike', 'STRIKE'], ['flam', 'FLAM'], ['roll', 'ROLL'], ['rub', 'RUB'], ['scrape', 'SCRAPE'], ['breathe', 'BREATHE']], 're-even');
    // with ARM on, a gesture change records into SEQ's GESTURE lane (0..5), like a knob
    gs.querySelectorAll('button').forEach((b, i) => b.addEventListener('click', () => recordAuto('elementsLab.gesture', i)));
/*F{*//*BA*/
    const bgs = segs(er, 'elementsLab.excite', [['blow', 'BLOW'], ['swell', 'SWELL'], ['sigh', 'SIGH'], ['pulse', 'PULSE'], ['cascade', 'CASCADE']], 're-even');
    tip(bgs, 'How the breath goes. BLOW: steady (tongued). SWELL: grows over RATE. SIGH: a quick breath that sinks. PULSE: pulses at RATE (circular breathing on the didgeridoo). CASCADE: overblown high, falling down the harmonics (the fujara\'s rozfuk).');
    bgs.querySelectorAll('button').forEach((b, i) => b.addEventListener('click', () => recordAuto('elementsLab.gesture', 6 + i)));
/*}F*/    const mr = row('re-stack'); mr.append(lab('MALLET'));
    tip(segs(mr, 'elementsLab.mallet', [['auto', 'AUTO'], ['felt', 'FELT'], ['rubber', 'RUBBER'], ['wood', 'WOOD'], ['hand', 'HAND'], ['finger', 'FINGER']], 're-even'), 'What strikes it. AUTO: the instrument\'s own.');
    exc.append(er, mr); dials(exc, ['force', 'rate', 'holdT', 'repeatT', 'pressDepth', 'bendDepth'], 3);

    // ---- INSTRUMENT: choice, its presets, a strip of its modes
    const [ins, insH] = panel('re-inst', 'INSTRUMENT');
    const ir = row(); addSelect(ir, { path: 'elementsLab.inst', options: E.ORDER.map((k) => [k, E.INSTRUMENTS[k].name]) });
    const canvas = el('canvas', 're-modes'); canvas.width = 640; canvas.height = 56;
    const chips = el('div', 're-chips');
    ins.append(ir, canvas, chips);

    // ---- BODY: what it is and how it rings
    const [body] = panel('re-body', 'BODY', 'Every dial moves sounding notes too, and records into SEQ lanes with ARM.');
    dials(body, ['octave', 'size', 'material', 'decay', 'position', 'damp', 'beat', 'water'], 4);

    // ---- SPACE: sets Mosaic's reverb and delay
    const [sp] = panel('re-space', 'SPACE', 'Sets Mosaic\'s reverb and delay (FX page). The instrument is dry; with BUS off it skips them.');
    segs(sp, 'elementsLab.space', Object.keys(E.SPACES).map((k) => [k, E.SPACES[k].label]), 're-grid3');
/*F{*//*DV*/
    tip(dials(sp, ['rsWet', 'rsSize', 'rsEcho', 'rsTone'], 4), 'RESHAPE: the chosen room, from its own settings (centre = as the room is).');
/*}F*/
    // ---- TONE: the filter and the level
    const [tone] = panel('re-tone', 'TONE');
    dials(tone, ['cutoff', 'reso', 'level'], 3);
/*F{*//*BA*/
    const [brth] = panel('re-breath', 'BREATH', 'Breath: velocity and FORCE, pushed by mod wheel, aftertouch or a breath controller (CC2; PRESSURE scales them). Bend: half-holes (SNAP: towards the next hole; ±2 semitones without), meri on the shakuhachi.');
    const bDials = dials(brth, ['air', 'overblow', 'vibrato', 'vowel', 'growl'], 5);
    const sr0 = row(); addSwitch(sr0, { path: 'elementsLab.snap', label: 'SNAP' }); tip(sr0.lastElementChild, 'Keys go to the nearest hole of the flute\'s own scale (minor pentatonic).');
    sr0.append(lab('TONIC')); addSelect(sr0, { path: 'elementsLab.tonic', numeric: true, options: [[-1, 'OWN']].concat(['C', 'C♯', 'D', 'D♯', 'E', 'F', 'F♯', 'G', 'G♯', 'A', 'A♯', 'B'].map((n, i) => [i, n])) });
    brth.append(sr0);
/*}F*//*F{*//*DV*/
    const [cnd] = panel('re-cond', 'CONDITIONS', 'The weather on the drum\'s rawhide head, and the hide itself (skin drums). Live on sounding notes; each records into a SEQ lane with ARM.');
    dials(cnd, ['heat', 'wet', 'hide'], 3);
    const cr = row('re-stack'); addSwitch(cr, { path: 'elementsLab.fur', label: 'FUR' }); tip(cr.lastElementChild, 'Fur left on the hide: it soaks up the highs, for a darker, shorter, muted pulse.');
    cr.append(lab('BACK')); tip(segs(cr, 'elementsLab.back', [['none', 'OPEN'], ['brace', 'BRACE'], ['lacing', 'LACING'], ['rattle', 'RATTLES']], 're-even'),
      'What is on the back of the drum. OPEN: nothing. BRACE: a wooden cross-brace humming along. LACING: rawhide lacing buzzing against the frame on hard hits. RATTLES: hoof or shell rattles clattering after each stroke.');
    cnd.append(cr);
    // DRONE FLUTES: the drone pipes, in the BREATH panel
    const DRO = [['off', 'OFF'], ['tonic', 'TONIC'], ['oct', 'OCT ↓'], ['fifth', 'FIFTH']];
    const dr1 = row('re-stack'); dr1.append(lab('DRONE 1')); tip(segs(dr1, 'elementsLab.drone1', DRO, 're-even'), "The drone pipe's note: the flute's tonic (under the first key), an octave under it, or the fifth.");
    const dr2 = row('re-stack'); dr2.append(lab('DRONE 2')); tip(segs(dr2, 'elementsLab.drone2', DRO, 're-even'), 'The second drone pipe (TRIPLE DRONE FLUTE).');
    const drL = dials(el('div', ''), ['droneLvl'], 1), drK = drL.firstElementChild;   // DRONE LVL joins the BREATH dials' row
    // ENHANCE: the low end and the tone (every instrument; LOW's 808 / KICK / SUB on struck ones)
    const [enh] = panel('re-enh', 'ENHANCE', 'LOW: 808 (a swept sine an octave under), KICK (a fast big sweep), SUB (the octave under, round), BASS (a low shelf). SKIN, PRESENCE, WARMTH, TAIL. All flat by default.');
    const er2 = row('re-stack'); er2.append(lab('LOW')); tip(segs(er2, 'elementsLab.low', [['off', 'OFF'], ['808', '808'], ['kick', 'KICK'], ['sub', 'SUB'], ['bass', 'BASS']], 're-even'), 'What goes under each note.');
    enh.append(er2); dials(enh, ['lowAmt', 'skin', 'presence', 'warmth', 'tail'], 5);
/*}F*/
    c1.append(eng, exc); c2.append(ins, body);/*F{*//*DV*/ c2.append(cnd);/*}F*/ c3.append(sp, tone);/*F{*//*BA*/ c3.append(brth);/*}F*//*F{*//*DV*/ { const drw = el('div', 're-drones'); drw.append(dr1, dr2); brth.append(drw); } bDials.append(drK); bDials.style.setProperty('--cols', 6);
    { // trial 61: the tidier SETUP. BODY one row of 8, EXCITE one row of 6; CONDITIONS: the dials beside FUR and BACK; TONE takes ENHANCE's
      // LOW row and dials (one panel, 8 dials); the BREATH panel sits under EXCITE (column 1 has the room)
      const cols = (panelEl, n) => { const d = panelEl.querySelector('.re-dials'); if (d) d.style.setProperty('--cols', n); return d; };
      cols(body, 8); cols(exc, 6);
      const cd = cnd.querySelector('.re-dials'), side = el('div', 're-cond-side'), crow = el('div', 're-cond-row');
      cr.classList.remove('re-stack'); const furB = cr.firstElementChild; const backSegs = cr.querySelector('.segs'); backSegs.classList.remove('re-even');
      const br = el('div', 're-row'); br.append(furB, lab('BACK')); side.append(br, backSegs); cr.remove(); crow.append(cd, side); cnd.append(crow);
      const td = tone.querySelector('.re-dials'), ed = enh.querySelector('.re-dials');
      [...ed.children].forEach((k) => td.append(k)); td.style.setProperty('--cols', 8);
      er2.classList.remove('re-stack'); er2.classList.add('re-lowrow'); tone.querySelector('h3').textContent = 'TONE · ENHANCE';
      tone.querySelector('h3').title = 'CUTOFF, RESO, LEVEL; LOW: 808 (a swept sine an octave under), KICK (a fast big sweep), SUB (the octave under), BASS (a low shelf), its amount; SKIN, PRESENCE, WARMTH, TAIL. All flat by default.';
      td.before(er2); c2.append(brth);
      // PHRASE folds to its title row while PHRASE is off (the editor opens when it is switched on)
      widgets.push({ path: 'elementsLab', paint: () => { const m = document.querySelector('.page-elements .re-mouth'); if (!m) return; const on = !!L0().mouth;
        [...m.children].forEach((c, i) => { if (i > 1) c.style.display = on ? '' : 'none'; }); m.classList.toggle('re-folded', !on); } });
    }
/*}F*/
    grid.append(c1, c2, c3);
/*F{*//*SU*/    { // trial 72: SETUP in the order it is used: the engine and the instrument | how it is played and the body | the sound out
      c1.append(eng, ins); c2.append(exc, body, cnd, brth); c3.append(tone, sp); grid.classList.add('re-setup72'); }
/*}F*/
    // ---- PLAYING: the held gesture, quick repeats, and what the playing is doing (the same panel on SETUP, PADS and SCENES)
    const meterSet = () => {
      const box = el('div', 're-meters'); const m = {};
      [['vel', 'VELOCITY'], ['held', 'HELD'], ['press', 'PRESSURE'], ['bend', 'BEND → POSITION']].forEach(([k, n]) => { const d = el('div', 're-meter'), b = el('b', '', '–'), i = el('i', ''); d.append(el('span', 're-lab', n), b, i); box.append(d); m[k] = { b, i }; });
      setInterval(() => {
        if (!box.offsetParent) return; const lv = E.live, L = L0(), hg = E.holdGesture();
        m.vel.b.textContent = lv.vel ? String(lv.vel) : '–'; m.vel.i.style.width = lv.vel / 1.27 + '%';
        const t = lv.down ? (performance.now() - lv.down) / 1000 : 0, ht = +L.holdT || 0.5;
        m.held.b.textContent = !t ? (hg === 'none' ? 'strike only' : '→ ' + hg.toUpperCase() + ' at ' + ht.toFixed(2) + ' s') : t.toFixed(1) + ' s' + (t >= ht ? ' → ' + (hg === 'none' ? 'ringing' : hg.toUpperCase()) : '');
        m.held.i.style.width = (t ? Math.min(100, t / ht * 100) : 0) + '%';
        const p = E.press(); m.press.b.textContent = pct(p); m.press.i.style.width = p * 100 + '%';
        const pos = Math.max(0, Math.min(1, (+L.position || 0) + 0.5 * (L.bendDepth == null ? 1 : +L.bendDepth) * lv.bend)); m.bend.b.textContent = (pos < 0.34 ? 'CENTRE' : pos > 0.66 ? 'EDGE' : 'MID') + ' ' + pct(pos); m.bend.i.style.width = pos * 100 + '%';
      }, 100);
      return box;
    };
    const playPanel = () => {
      const [p] = panel('re-playpanel', 'PLAYING', 'Keys play pitch; how you play picks the gesture. Velocity sets the force. A strike held past HOLD TIME goes on into the HOLD gesture (AUTO: the instrument\'s own). The same key again within the ROLL GAP rolls while held. Mod wheel or aftertouch: pressure. Pitch bend: POSITION.');
      const pr = row(); pr.append(lab('HOLD →'));
      segs(pr, 'elementsLab.hold', [['auto', 'AUTO'], ['none', 'NONE'], ['roll', 'ROLL'], ['rub', 'RUB'], ['scrape', 'SCRAPE'], ['breathe', 'BREATHE']], 're-even');
      addSwitch(pr, { path: 'elementsLab.repeat', label: 'REPEAT ROLLS' });
      p.append(pr, meterSet()); return p;
    };
    const setupPlay = playPanel(); setupPlay.classList.add('re-span');
    grid.append(setupPlay);
/*F{*//*RY*/
    // ---- RHYTHM (trial 63, struck instruments): hold a key and the drum plays a rhythm, every stroke placed on the head and to the ms
    {
      const RC = window.ResonantElementsDSP && window.ResonantElementsDSP.RECore;
      const [ry] = panel('re-rhythm re-span', 'RHYTHM', 'Hold a key: the drum plays the rhythm on that note, locked to the SEQ while it plays (from the key when it does not). Each stroke lands on its own place on the head.');
      const r1 = row('re-ryrow');
      addSwitch(r1, { path: 'elementsLab.rhythm', label: 'RHYTHM' }); tip(r1.lastElementChild, 'On: a held key plays the rhythm.');
      const rSel = el('select', 're-rysel'); r1.append(rSel);
      const TIPS = { 'Journey Pulse': 'The monotonous journeying beat: even strokes, 4 a second at 120 BPM (4.5 at 135). For deep trance and guided journeys, 15-30 minutes.',
        'Heartbeat': 'Lub-dub: a deep centre stroke, then a softer one further out, on every beat. Set the SEQ to a resting pulse (60-75 BPM) for grounding and calm.',
        'Spirit Gallop': 'DUM - rest - ka in triplets: the drum as the horse that carries the journey.', 'Gallop (long-short-short)': 'DUM-ta-ka, the hooves: forward drive.',
        'Water Flow 6/8': 'Rolling threes from the centre outwards: smooth and swaying, for sound baths.', 'Earth (centre & rim)': 'Alternating centre and rim: stability.',
        'Fire (steady centre)': 'A forceful even centre beat: transformation and energy.', 'Odd Meter 5/4': '1-2-3, 1-2: slightly off balance, quiets a busy mind.',
        'Odd Meter 7/8 (2+2+3)': '2 + 2 + 3: asymmetric, meditative.', 'Syncopated Accents': 'A steady pulse with sudden off-beat rim accents: shifts stagnant energy.',
        'Call & Response': 'Two bars called at the centre, two answered at the rim.', 'Ghosted Heartbeat': 'The heartbeat with a flam and ghost notes between.', 'Muted Pulse': 'Open and hand-muted centre strokes.',
        'Callback Ready Pulse': 'A steady pulse to play the CALLBACK from.' };
      (RC ? RC.RHYTHMS : []).forEach(([n]) => { const o = el('option', '', n); o.value = n; o.title = TIPS[n] || ''; rSel.append(o); });
      { const o = el('option', '', 'Custom'); o.value = 'Custom'; rSel.append(o); }
      rSel.addEventListener('change', () => { const f = RC && RC.RHYTHMS.find((x) => x[0] === rSel.value); if (f) put({ rhythm: true, rName: f[0], rText: f[1], rMode: f[2], rDiv: f[3], rSel: RC.RHYTHMS.indexOf(f) }); });
      const rest = el('div', 're-ryrest');
      rest.append(lab('GRID')); tip(segs(rest, 'elementsLab.rMode', [['beats', 'BEATS'], ['steps', 'STEPS']]), 'BEATS: each | group fills one beat (2 strokes = 8ths, 3 = triplets, 4 = 16ths). STEPS: every stroke is one STEP.');
      rest.append(lab('STEP')); tip(segs(rest, 'elementsLab.rDiv', [[1, '1/4'], [2, '1/8'], [3, '1/8T'], [4, '1/16'], [6, '1/16T'], [8, '1/32']]), 'STEPS: how long a step is.');
      rest.append(lab('ACCEL')); const acc = el('select', 'slim'); [[0, 'OFF'], [2, '2 MIN'], [5, '5 MIN'], [10, '10 MIN'], [20, '20 MIN']].forEach(([v, t]) => { const o = el('option', '', t); o.value = v; acc.append(o); });
      acc.title = 'The building wave: the tempo rises to double over 60 % of this time, holds, falls back to two thirds, and starts again (80 -> 240 BPM at 120).'; acc.addEventListener('change', () => put({ rAccel: +acc.value })); rest.append(acc);
      rest.append(lab('TIMER')); const tim = el('select', 'slim'); [[0, 'OFF'], [5, '5 MIN'], [10, '10 MIN'], [15, '15 MIN'], [20, '20 MIN'], [30, '30 MIN']].forEach(([v, t]) => { const o = el('option', '', t); o.value = v; tim.append(o); });
      tim.title = 'A session: after this long the CALLBACK plays and the rhythm stops.'; tim.addEventListener('change', () => put({ rTimer: +tim.value })); rest.append(tim);
      const cbk = el('button', 're-callback', 'CALLBACK'); cbk.type = 'button'; cbk.title = 'The callback: 3.8 s of a rolling burst, faster and louder, to call the journey back. The rhythm goes on after it (at the TIMER it stops).';
      cbk.addEventListener('click', () => put({ rCall: (+L0().rCall || 0) + 1 })); rest.append(cbk);
      const hb = el('div', 're-hum'); rest.append(hb);
      { const n = addKnob(hb, { path: 'elementsLab.rHuman', label: 'HUMAN', min: 0, max: 1, def: 0.3, format: (v) => '±' + Math.round(v * 12) + ' ms' }); if (n) n.title = 'Each stroke up to this many ms early or late, and a little louder or softer, never the same twice: a long pulse stays alive.'; }
/*F{*//*Q9*/      { const sq = el('div', 're-ryseq-sw'); addSwitch(sq, { path: 'elementsLab.rSeq', label: 'RUN WITH SEQ' }); tip(sq.lastElementChild, 'The rhythm plays whenever the SEQ plays, on NOTE, with no key held (the keys and the SEQ\'s notes leave the drum alone).');
        addSwitch(sq, { path: 'elementsLab.rLowC', label: 'KICK ON CENTRE' }); tip(sq.lastElementChild, 'LOW (808 / KICK / SUB) only under the centre strokes (DUM): a whole kit off one drum.');
        sq.append(lab('NOTE')); const ns = el('select', 'slim'); for (let n = 24; n <= 60; n++) { const o = el('option', '', ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'][n % 12] + (Math.floor(n / 12) - 1)); o.value = n; ns.append(o); }
        ns.addEventListener('change', () => put({ rNote: +ns.value })); sq.append(ns); rest.append(sq);
        widgets.push({ path: 'elementsLab', paint: () => { const L = L0(); ns.value = String(+L.rNote || 40); ns.disabled = !L.rSeq; } }); }
/*}F*/      r1.append(rest);
      const rIn = el('input', 're-rytext'); rIn.type = 'text'; rIn.spellcheck = false; rIn.setAttribute('aria-label', 'Rhythm');
      rIn.title = 'Strokes: DUM (centre bass) DUB (a little out) TA (mid ring) TI KA TEK (towards the rim) M (muted). CAPITALS accent, lower case softer, (ghost). '
        + 'After a stroke: >15 = 15 ms late, <10 = 10 ms early, ~ flam (a grace note 25 ms ahead), * ruff (three strokes in the step), _ hand-muted, ! extra accent. . or - = rest. | = the next beat (BEATS).';
      let rT = 0; const commit = () => { clearTimeout(rT); if (rIn.value !== L0().rText) put({ rText: rIn.value, rName: 'Custom', rhythm: true }); };
      rIn.addEventListener('input', () => { clearTimeout(rT); rT = setTimeout(commit, 450); }); rIn.addEventListener('change', commit); rIn.addEventListener('keydown', (e) => { if (e.key === 'Enter') commit(); });
      ry.append(r1, rIn); grid.insertBefore(ry, setupPlay);
      widgets.push({ path: 'elementsLab', paint: () => {
        const L = L0(), I = E.INSTRUMENTS[L.inst] || {}, struck = !E.isBreath(L.inst) && I.core !== 'particles', onR = !!L.rhythm;
        ry.style.display = struck ? '' : 'none'; rest.style.display = onR ? '' : 'none'; rIn.style.display = onR ? '' : 'none'; ry.classList.toggle('re-folded', !onR);
        rSel.value = RC && RC.RHYTHMS.some((x) => x[0] === L.rName) ? L.rName : 'Custom'; acc.value = String(+L.rAccel || 0); tim.value = String(+L.rTimer || 0);
        if (document.activeElement !== rIn) rIn.value = L.rText || '';
      } });
    }
/*}F*//*F{*//*BM*/
    // ---- PHRASE (every breath instrument): Didj-Speak. Type it, pick one, or edit it on the grid; the mChips show what it reads
    const [mth, mthH] = panel('re-mouth re-span', 'PHRASE', 'Articulate the breath like drum bols, at the SEQ tempo (locked to the SEQ while it plays; from the note when it does not).');
    const mr0 = row('re-mouthrow');
    addSwitch(mr0, { path: 'elementsLab.mouth', label: 'PHRASE' }); tip(mr0.lastElementChild, 'On: the phrase articulates every note.');
    const mSel = el('select', 're-msel'); mr0.append(mSel);
    mSel.addEventListener('change', () => { const f = E.PHRASES.find((x) => x.name === mSel.value); if (f) put({ mouth: true, mName: f.name, mText: f.text, mMode: f.mode, mDiv: f.div }); });
    mr0.append(lab('RHYTHM')); tip(segs(mr0, 'elementsLab.mMode', [['beats', 'BEATS'], ['steps', 'STEPS']]), 'BEATS: each | group fills a beat (2 = 8ths, 3 = triplets, 4 = 16ths). STEPS: every syllable is one STEP; | only groups them (3 + 2 + 2 = a 7-step cycle that turns against 4/4).');
    mr0.append(lab('STEP')); tip(segs(mr0, 'elementsLab.mDiv', [[1, '1/4'], [2, '1/8'], [3, '1/8T'], [4, '1/16'], [6, '1/16T'], [8, '1/32']]), 'STEPS: how long a step is. BEATS: the grid below.');
    const hBox = el('div', 're-hum'); mr0.append(hBox);
    { const n = addKnob(hBox, { path: 'elementsLab.human', label: 'HUMANIZE', min: 0, max: 1, def: 0.4, format: (v) => Math.round(v * 100) + '%' }); if (n) n.title = 'Each syllable a little late and a little louder or softer, never the same twice (but the same every render).'; }
    const mIn = el('input', 're-mtext'); mIn.type = 'text'; mIn.spellcheck = false; mIn.setAttribute('aria-label', 'Phrase');
    let mTimer = 0; const commit = () => { clearTimeout(mTimer); const L = L0(); if (mIn.value !== L.mText) put({ mText: mIn.value, mName: 'Custom', mouth: true }); };
    mIn.addEventListener('input', () => { clearTimeout(mTimer); mTimer = setTimeout(commit, 450); }); mIn.addEventListener('change', commit); mIn.addEventListener('keydown', (e) => { if (e.key === 'Enter') commit(); });
    const KEY = el('div', 're-mkey');
    KEY.innerHTML = '<b>T D</b> tongue · <b>K G</b> throat · <b>P B</b> cheek pop · <b>W Y</b> glide · <b>R</b> roll · vowels <b>oo oh aw uh ah eh ih ee</b> · <b>CAPS</b> voice · <b>!</b> toot · <b>*</b> breath · lower case = ghost · <b>|</b> beat · <b>.</b> rest · <b>~</b> hold · <b>[Silence]</b> · <b>(root) (+m3) (+5th)</b> voice · <b>(bend up) (hi-Q) (FM) (max) (50%)</b>';
    KEY.title = 'Didj-Speak: a syllable is a stroke, then its vowel. Tuh = T + uh, Dith = D + ih, dhu = D + oo, BUK = B + oo (voiced). ALL CAPITALS are sung (Tuh is just a word). Loudness: lower case 55 % (a ghost note), Title or CAPS 85 %, with * or ! 95 %, or set it: guh(40%). ~~~ holds the last syllable and makes the next one glide in slowly.';
    const mChips = el('div', 're-mchips');
    const gNote = el('div', 're-mnote');
    const ROWS = [['STROKE', ['·', 'T', 'D', 'K', 'G', 'P', 'B', 'W', 'Y', 'R']], ['VOWEL', ['·', 'OO', 'OH', 'AW', 'UH', 'AH', 'EH', 'IH', 'EE']], ['EXTRA', ['·', 'VOICE', 'TOOT', 'BREATH', 'V+!', 'V+*', 'SIL']]];
    const mGrid = el('div', 're-mgrid');
    mth.append(mr0, mIn, KEY, mChips, gNote, mGrid);
    grid.insertBefore(mth, setupPlay);
    // a syllable back to text (its annotations kept); the grid's columns back to a phrase
    const tokOf = (q) => {
      if (q.silence) return '[Silence]';
      let w = ['', 't', 'd', 'k', 'g', 'p', 'b', 'w', 'y', 'rrr'][q.st] + (q.st === 9 && !q.vo ? '' : ['', 'oo', 'oh', 'aw', 'uh', 'ah', 'eh', 'ih', 'ee'][q.vo]);
      if (!w) w = 'uh';
      w = q.voice ? w.toUpperCase() : q.vel <= 0.6 ? w : w[0].toUpperCase() + w.slice(1);
      return w + (q.toot ? '!' : '') + (q.breath ? '*' : '') + (q.ann || []).filter((a) => !/^\d+%$/.test(a) || q.vel !== 0.55).map((a) => '(' + a.replace(/_/g, ' ') + ')').join('');
    };
    let gView = null;   // { div, cols, cells: [syllable or null or 'hold'] } of the phrase now
    const viewOf = (L) => {
      const r = E.parsePhrase(L.mText, L.mMode, L.mDiv), div = L.mMode === 'steps' ? L.mDiv : L.mDiv, cols = Math.round(r.cycle * div);
      const cells = Array(Math.max(0, cols)).fill(null); let fits = cols <= 32 && Math.abs(r.cycle * div - cols) < 1e-6;
      r.syl.forEach((q) => { const c = q.pos * div, ci = Math.round(c); if (Math.abs(c - ci) > 1e-6 || Math.abs(q.dur * div - Math.round(q.dur * div)) > 1e-6) fits = false;
        if (ci < cells.length) { cells[ci] = q; for (let k = 1; k < Math.round(q.dur * div) && ci + k < cells.length; k++) cells[ci + k] = 'hold'; } });
      return { r, div, cols, cells, fits };
    };
    const toText = (V, L) => {
      // BEATS: one group per beat of div cells; STEPS: the phrase's own groups (one cell per syllable slot)
      const tk = V.cells.map((c) => (c === 'hold' ? '~' : c ? tokOf(c) : '.'));
      if (L.mMode === 'beats') { const g = []; for (let i = 0; i < tk.length; i += V.div) g.push(tk.slice(i, i + V.div).join(' - ')); return g.join(' | '); }
      const sizes = String(L.mText).split('|').map((b) => b.replace(/\([^)]*\)/g, 'x').replace(/[-,]/g, ' ').trim().split(/\s+/).filter(Boolean).length), g = []; let i = 0;
      sizes.forEach((n) => { g.push(tk.slice(i, i + n).join(' - ')); i += n; }); if (i < tk.length) g.push(tk.slice(i).join(' - ')); return g.filter(Boolean).join(' | ');
    };
    const editCell = (col, row, back, clear) => {
      const L = L0(), V = viewOf(L); if (!V.cols || V.cols > 32) return;
      let q = V.cells[col]; if (q === 'hold' || !q) q = { st: 0, vo: 4, voice: false, toot: false, breath: false, silence: false, vel: 0.85, ann: [] }; else q = Object.assign({}, q, { ann: (q.ann || []).slice() });
      const n = ROWS[row][1].length, step = (x) => (clear ? 0 : (x + (back ? n - 1 : 1)) % n);
      if (row === 0) q.st = step(q.st);
      else if (row === 1) q.vo = step(q.vo);
      else { const cur = q.silence ? 6 : q.voice && q.toot ? 4 : q.voice && q.breath ? 5 : q.voice ? 1 : q.toot ? 2 : q.breath ? 3 : 0, nx = step(cur);
        q.silence = nx === 6; q.voice = nx === 1 || nx === 4 || nx === 5; q.toot = nx === 2 || nx === 4; q.breath = nx === 3 || nx === 5; }
      const empty = !q.st && !q.vo && !q.voice && !q.toot && !q.breath && !q.silence;
      V.cells[col] = empty ? null : q;
      put({ mText: toText(V, L), mName: 'Custom', mouth: true });
    };
    let lastText = null, chipEls = [], cellEls = [];
    widgets.push({ path: 'elementsLab', paint: () => {
      const L = L0(); const blown = E.isBreath(L.inst); mth.style.display = blown ? '' : 'none'; if (!blown) return;
      const fam = L.inst === 'didgeridoo' || L.inst === 'conch' ? 'lip' : 'air';
      const want = E.PHRASES.filter((f) => f.for === fam || f.for === 'all').map((f) => f.name).join('|');
      if (mSel.dataset.fam !== want) { mSel.dataset.fam = want; mSel.innerHTML = ''; [...E.PHRASES.filter((f) => f.for === fam || f.for === 'all').map((f) => f.name), 'Custom'].forEach((k) => { const o = el('option', '', k.toUpperCase()); o.value = k; mSel.append(o); }); }
      mSel.value = E.PHRASES.some((f) => f.name === L.mName) ? L.mName : 'Custom';
      if (document.activeElement !== mIn && mIn.value !== L.mText) mIn.value = L.mText || '';
      mthH.classList.toggle('on', !!L.mouth);
      if (lastText === L.mText + L.mMode + L.mDiv) return; lastText = L.mText + L.mMode + L.mDiv;
      const V = viewOf(L), S = E.BP.STROKES, W = E.BP.VOWELS;
      mChips.innerHTML = ''; chipEls = V.r.syl.map((q) => { const c = el('span', 're-mchip' + (q.voice ? ' v' : '') + (q.toot ? ' t' : '') + (q.breath ? ' b' : '') + (q.silence ? ' s' : '') + (q.vel <= 0.6 ? ' g' : ''), '');
        c.append(el('b', '', q.text.replace(/_/g, ' ')), el('small', '', q.silence ? 'SILENCE' : [S[q.st] || '–', W[q.vo] || '–'].join(' ') + (q.voice ? ' · VOICE' : '') + (q.toot ? ' · TOOT' : '') + (q.breath ? ' · BREATH' : '') + ' · ' + Math.round(q.vel * 100) + '%'));
        c.dataset.pos = q.pos; c.dataset.dur = q.dur; mChips.append(c); return c; });
      gNote.textContent = !V.cols ? '' : V.cols > 32 ? 'Too long for the grid (' + V.cols + ' steps): edit the text.' : V.fits ? '' : 'This phrase is off the grid at this STEP: editing a cell re-times it to the grid.';
      mGrid.innerHTML = ''; cellEls = []; mGrid.style.setProperty('--n', Math.max(1, Math.min(32, V.cols)));
      if (V.cols && V.cols <= 32) ROWS.forEach(([name, names], ri) => {
        mGrid.append(el('span', 're-lab re-mname', name));
        for (let i = 0; i < V.cols; i++) {
          const q = V.cells[i], val = !q || q === 'hold' ? 0 : ri === 0 ? q.st : ri === 1 ? q.vo : q.silence ? 6 : q.voice && q.toot ? 4 : q.voice && q.breath ? 5 : q.voice ? 1 : q.toot ? 2 : q.breath ? 3 : 0;
          const b = el('button', 're-mcell' + (val ? ' on' : '') + (q === 'hold' ? ' hold' : '') + (i % V.div === 0 && L.mMode === 'beats' ? ' beat' : ''), q === 'hold' ? '~' : names[val]); b.type = 'button';
          b.title = name + ' · step ' + (i + 1) + ' — click: next, Shift-click: back, Alt-click: clear';
          b.addEventListener('click', (e) => editCell(i, ri, e.shiftKey, e.altKey)); mGrid.append(b); cellEls.push([b, i]);
        }
      });
    } });
    // the playhead: the syllable sounding (from the SEQ's last downbeat while it plays, else from the last key)
    (function head() {
      requestAnimationFrame(head); if (!mth.offsetParent) return; const L = L0(); let beat = -1;
      if (L.mouth && engine && engine.ctx) { const bpm = Math.max(20, +(state.seq && state.seq.bpm) || 120);
        beat = E.syncAt && performance.now() - E.syncAt < 1500 ? E.syncBeat + (engine.ctx.currentTime - E.syncTime) * bpm / 60 : (E.live.down ? (performance.now() - E.live.down) / 1000 * bpm / 60 : -1); }
      const cyc = (L.mCycle || 1), c = beat >= 0 ? beat - Math.floor(beat / cyc) * cyc : -1;
      chipEls.forEach((x) => { const p = +x.dataset.pos, d = +x.dataset.dur; x.classList.toggle('now', c >= p && c < p + d); });
      const div = L.mDiv || 2; cellEls.forEach(([b, i]) => b.classList.toggle('now', c >= 0 && Math.floor(c * div) === i));
    })();
/*}F*/    pageNode.append(grid);
    const engIv = setInterval(() => { if (eng2.firstChild) { clearInterval(engIv); return; } if (window.__engRow) { try { eng2.append(window.__engRow()); E.paintRows(); } catch (e) { /* not yet */ } } }, 400);

    // ---- painting: status, presets for this instrument, the mode strip
    let chipsFor = '';
    function drawModes(I) {
      const g = canvas.getContext('2d'), W = canvas.width, H = canvas.height; g.clearRect(0, 0, W, H);
      const x = (f) => 8 + (Math.log2(f / 30) / Math.log2(16000 / 30)) * (W - 16);
      g.fillStyle = 'rgba(160,165,175,.45)'; g.font = '9px sans-serif';
      [100, 1000, 10000].forEach((f) => g.fillText(f >= 1000 ? f / 1000 + 'k' : String(f), x(f) - 6, H - 2));
      const L = L0(), f0 = 440 * Math.pow(2, (36 + I.transpose + 12 * Math.round(L.octave || 0) - 69) / 12 + (1 - 2 * L.size) * I.sizeSemis / 12);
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
      const L = L0(), I = E.INSTRUMENTS[L.inst] || E.INSTRUMENTS.bowl;
      if (!eng2.firstChild && window.__engRow) { try { eng2.append(window.__engRow()); E.paintRows(); } catch (e) { /* no row yet */ } }
      status.textContent = !L.on ? 'OFF' : (L.mode === 'solo' ? 'SOLO · Mosaic silent' : 'BLEND with Mosaic') + (L.bus === false ? ' · to master' : ' · through FX');
      status.classList.toggle('on', !!L.on);
/*F{*//*BA*/
      { const blown = E.isBreath(L.inst), lip = blown && (L.inst === 'didgeridoo' || L.inst === 'conch'); gs.style.display = blown ? 'none' : ''; bgs.style.display = blown ? '' : 'none'; mr.style.display = blown ? 'none' : '';
        brth.style.display = blown ? '' : 'none'; const kn = bDials.children; if (kn[3]) kn[3].style.display = L.inst === 'didgeridoo' ? '' : 'none'; if (kn[4]) kn[4].style.display = lip ? '' : 'none'; sr0.style.display = blown && !lip ? '' : 'none';
        const bk = body.querySelector('.re-dials'); if (bk) [1, 6, 7].forEach((i) => { const n = bk.children[i]; if (n) n.style.display = blown ? 'none' : ''; });   // SIZE, BEAT, WATER: struck bodies only
      }
/*}F*//*F{*//*DV*/ cnd.style.display = I.core === 'membrane' ? '' : 'none'; er2.style.display = E.isBreath(L.inst) ? 'none' : ''; { const n = (E.INSTRUMENTS[L.inst] || {}).drones || 0; dr1.style.display = n > 0 ? '' : 'none'; dr2.style.display = n > 1 ? '' : 'none'; drK.style.display = n > 0 ? '' : 'none'; }/*}F*/      insH.title = E.ABOUT[L.inst] || '';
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

    // ================= PERFORM views: SURFACE, PADS, SCENES =================
    const put = (o) => { if (!state.elementsLab) state.elementsLab = Object.assign({}, E.S); Object.assign(state.elementsLab, o); schedule(); paintAll(); };
    let putT = 0, putQ = null;   // knob-rate writes (surface position, morph): at most ~20 a second
    const putSoon = (o) => { putQ = Object.assign(putQ || {}, o); if (putT) return; putT = setTimeout(() => { putT = 0; const q = putQ; putQ = null; put(q); }, 50); };
    const layers = () => ['A', 'B'].filter((id) => state.layers && state.layers[id] && state.layers[id].enabled);
    let rid = 0;
    const pOn = (note, vel) => { if (!engine || !engine.ready) return null; const tag = 're-pf-' + (++rid) + '-'; layers().forEach((id) => engine.noteOn(tag + id, note, vel, { layer: id })); return tag; };
    const pOff = (tag) => { if (tag && engine) ['A', 'B'].forEach((id) => engine.noteOff(tag + id)); };
    const press = (v) => { try { engine.mod(v); } catch (e) { /* no engine yet */ } };
    const choke = () => put({ choke: (L0().choke || 0) + 1 });
    const btn = (cls, text, hint) => { const b = el('button', cls, text); b.type = 'button'; if (hint) b.title = hint; return b; };
    const segBtns = (host, items, isOn, pick) => { const bs = items.map(([k, n]) => { const b = btn('', n); b.addEventListener('click', () => pick(k)); host.append(b); return [k, b]; });
      widgets.push({ path: 'elementsLab', paint: () => bs.forEach(([k, b]) => b.classList.toggle('on', isOn(k))) }); return host; };

    // one SUSTAIN state, shown on every PERFORM column
    let susOn = false; const susBtns = [];
    const setSus = (on) => { susOn = on; susBtns.forEach((b) => b.classList.toggle('on', on)); try { engine.sustain(on); } catch (e) { /* none */ } };
    // PERFORM: the dials you play live, SUSTAIN and CHOKE (identical on SURFACE, PADS and SCENES)
    const performCol = () => {
      const [c] = panel('re-perform', 'PERFORM', 'The dials worth playing live. They are the same settings as on SETUP.');
      dials(c, ['force', 'position', 'damp', 'water', 'cutoff', 'reso'], 2);
      const bb = el('div', 're-big');
      const sus = btn('', 'SUSTAIN', 'Notes ring on after release (like the sustain pedal).'); sus.addEventListener('click', () => setSus(!susOn)); susBtns.push(sus);
      const ch = btn('re-choke', 'CHOKE', 'A hand stops everything ringing.'); ch.addEventListener('click', choke);
      bb.append(sus, ch); c.append(bb); return c;
    };

    const viewBar = el('div', 're-views segs'); let view = 'setup';
    try { view = sessionStorage.getItem('re-view') || 'setup'; } catch (e) { /* none */ }
    const views = {};
    const showView = (k) => { view = k; try { sessionStorage.setItem('re-view', k); } catch (e) { /* none */ } grid.style.display = k === 'setup' ? '' : 'none'; Object.entries(views).forEach(([n, d]) => d.classList.toggle('on', n === k)); paintAll(); };
    segBtns(viewBar, [['setup', 'SETUP'], ['surface', 'SURFACE'], ['pads', 'PADS'], ['scenes', 'SCENES']/*F{*//*GS*/, ['rhythm', 'RHYTHM']/*}F*/], (k) => k === view, showView);
    pageNode.insertBefore(viewBar, grid);
    // a PERFORM view: its main area on the left, PERFORM on the right
    const makeView = (k) => { const v = el('div', 're-view re-v-' + k); const main = el('div', 're-main'); v.append(main, performCol()); views[k] = v; pageNode.append(v); return [v, main]; };
/*F{*//*GS*/
    // ---- RHYTHM page (trial 64): RHYTHM (struck) or PHRASE (breath) off SETUP, and the STEP SEQUENCER: a cell per step (stroke,
    // loudness), and under it the micro lane where every stroke and ghost sits to the ms. Both edit the same text as the RHYTHM line.
    {
      const [, main] = makeView('rhythm');
      const RC = window.ResonantElementsDSP && window.ResonantElementsDSP.RECore;
      [grid.querySelector('.re-rhythm'), grid.querySelector('.re-mouth')].forEach((p) => { if (p) { p.classList.remove('re-span'); main.append(p); } });
      const none = el('div', 're-ry-none', 'This instrument plays no rhythm or phrase here: RHYTHM is for the struck instruments, PHRASE (Didj-Speak) for the breath ones.'); main.append(none);
      const [sq] = panel('re-ryseq', 'STEP SEQUENCER', 'The rhythm as steps. A cell: click = next stroke, Shift-click = back, Alt-click = clear the step, drag up/down = its loudness. '
        + 'The lane under it: every stroke and ghost to the ms. Click an empty place = a fingertip ghost there (higher = louder), drag one to move it (time and loudness), double-click = remove it (a main stroke: back on the step).'/*F{*//*SG*/ + ' GRID 16/8/4/2: the lane snaps to that many slots per step; click a slot = a ghost, click it again = gone. FREE: to the ms.'/*}F*//*F{*//*SU*/ + ' In the grid each slot is a box: the first box of a step is its stroke, the others ghosts; click a box = on, click a lit box = off, drag a lit box up / down = its loudness. ✕ on a step (or right-click it) = that step off; CLEAR ALL = every step off.'/*}F*/);
      const top = row('re-sqrow');
      top.append(lab('LEN')); const len = el('select', 'slim'); [4, 5, 6, 7, 8, 9, 10, 12, 14, 16, 20, 24, 32].forEach((n) => { const o = el('option', '', String(n)); o.value = n; len.append(o); }); top.append(len);
      len.title = 'Steps in the cycle (5, 7, 9 ... for the odd meters).';
      top.append(lab('GHOST STROKE')); const gst = el('select', 'slim'); ['dub', 'ta', 'ti', 'ka', 'tek'].forEach((n) => { const o = el('option', '', n.toUpperCase()); o.value = n; gst.append(o); }); gst.value = 'ti'; top.append(gst);
      gst.title = 'The stroke a new ghost in the lane takes (where on the head: DUB nearer the centre .. TEK at the rim).';
/*F{*//*SU*/      { const o = el('option', '', 'DUM'); o.value = 'DUM'; gst.prepend(o); const lb = gst.previousElementSibling; if (lb) lb.textContent = 'STROKE';
        gst.title = 'What a click in the grid adds: on a step\'s first slot its stroke (DUM a deep open centre .. TEK at the rim), on the other slots a fingertip ghost of it.'; }
/*}F*/      const gk = el('div', 're-sqknobs'); top.append(gk);
      [['rGhost', 'GHOST', 0, 1, 0, (x) => Math.round(x * 100) + '%', 'Fingertip ghosts in the empty slots, this often: different every bar, never on a stroke.'],
        ['rGhLvl', 'G-LVL', 0, 1, 0.25, (x) => Math.round(x * 100) + '%', 'How loud the GHOST ghosts are.'],
        ['rGhFeel', 'G-FEEL', -40, 40, 0, (x) => (x > 0 ? '+' : '') + Math.round(x) + ' ms', 'The GHOST ghosts lean late (+) or early (-): the drum pushes or lays back.']].forEach(([k, n, lo, hi, d0, f, t]) => {
        const kn = addKnob(gk, { path: 'elementsLab.' + k, label: n, min: lo, max: hi, def: d0, format: f }); if (kn) kn.title = t; });
      top.append(lab('G-DIV')); tip(segs(top, 'elementsLab.rGhDiv', [[2, '1/8'], [3, '1/8T'], [4, '1/16'], [6, '1/16T'], [8, '1/32']]), 'The slots GHOST may fill.');
/*F{*//*SG*/
      // trial 70: the GRID: each step split into 2, 4, 8 or 16 slots; the lane snaps to them (click a slot = a ghost there, click it again = gone). FREE = the free groove (to the ms).
      let snapN = 4; try { const v = +localStorage.getItem('re-sq-grid'); if ([0, 2, 4, 8, 16].indexOf(v) >= 0 && localStorage.getItem('re-sq-grid') != null) snapN = v; } catch (e) { /* no storage */ }
      top.append(lab('GRID')); const gridSeg = el('div', 'segs re-sqgrid'); top.append(gridSeg);
      const gridBs = [[16, '16'], [8, '8'], [4, '4'], [2, '2'], [0, 'FREE']].map(([k, n]) => { const b = btn('', n, k ? k + ' slots in every step: the lane snaps to them' : 'No grid: place and drag to the ms (the free groove)');
        b.addEventListener('click', () => { snapN = k; try { localStorage.setItem('re-sq-grid', String(k)); } catch (e) { /* no storage */ } gridBs.forEach(([kk, bb]) => bb.classList.toggle('on', kk === snapN)); }); gridSeg.append(b); return [k, b]; });
      gridBs.forEach(([kk, bb]) => bb.classList.toggle('on', kk === snapN));
      const qz = btn('re-sqq', 'QUANTISE', 'Move every stroke and ghost onto the nearest GRID slot'); qz.style.cssText = 'padding:3px 8px;font:inherit;font-size:9px;letter-spacing:.06em;background:#18191b;color:var(--re-dim);border:1px solid var(--re-line);border-radius:3px;cursor:pointer'; gridSeg.after(qz);
/*}F*/      const cells = el('div', 're-sqcells'), lane = el('div', 're-sqlane'), cv = el('canvas', ''), info = el('div', 're-sqinfo', '');
      lane.append(cv); sq.append(top, cells, lane, info); main.append(sq);
/*F{*//*SU*/      const clr = btn('re-sqq', 'CLEAR ALL', 'Every step off (rests), ghosts too'); clr.style.cssText = qz.style.cssText;
      { const h3 = sq.querySelector('h3'); if (h3) { h3.classList.add('re-sqhead'); const sp0 = el('span', ''); sp0.style.flex = '1'; h3.append(sp0, qz, clr); } else qz.after(clr); }   // in the title row: the controls stay on one line
      clr.addEventListener('click', () => { if (!M) return; M.steps.forEach((x) => { x.main = null; x.gh = []; }); write(); });
/*}F*/      const STK = ['', 'DUM', 'dub', 'ta', 'ti', 'ka', 'tek', 'M'];
      const pPart = (t) => { const m = RC && RC.RY_PART.exec(t); if (!m || RC.RY_STROKES.indexOf(m[2].toUpperCase()) < 0) return null; const q = { g: !!m[1], name: m[2], ms: 0, at: null, fl: '' };
        const re = /([<>])(\d+(?:\.\d+)?)|@(\d+(?:\.\d+)?)|([~*_!])/g; let r; while ((r = re.exec(m[4] || ''))) { if (r[1]) q.ms += (r[1] === '>' ? 1 : -1) * +r[2]; else if (r[3]) q.at = +r[3]; else q.fl += r[4]; } return q; };
      const sPart = (q) => (q.g ? '(' : '') + q.name + (q.g ? ')' : '') + q.fl + (q.ms >= 0.5 ? '>' + Math.round(q.ms) : q.ms <= -0.5 ? '<' + Math.round(-q.ms) : '') + (q.at != null ? '@' + Math.round(q.at) : '');
      const velOf = (q) => (q.at != null ? q.at / 100 : q.g ? 0.35 : (q.name === q.name.toUpperCase() && q.name.length > 1) || q.name === 'M' ? 1 : 0.72);
      // the text, as steps (BEATS: each beat's strokes spread over a common step)
      const model = (L) => {
        let toks, div;
        if (L.rMode === 'steps') { toks = String(L.rText || '').split(/[\s|]+/).filter(Boolean); div = +L.rDiv || 2; }
        else {
          const groups = String(L.rText || '').split('|').map((g) => g.trim().split(/\s+/).filter(Boolean)), gcd = (x, y) => (y ? gcd(y, x % y) : x);
          div = groups.reduce((a, g) => (g.length ? a / gcd(a, g.length) * g.length : a), 1); if ([1, 2, 3, 4, 6, 8].indexOf(div) < 0) div = 4;
          toks = []; groups.forEach((g) => { const sl = Array(div).fill('.'); g.forEach((t, j) => { const k = Math.round(j * div / g.length); if (k < div) sl[k] = t; }); toks.push(...sl); });
        }
        return { div, steps: toks.slice(0, 32).map((t) => { const ps = t.split('+'); return { main: !ps[0] || ps[0] === '.' || ps[0] === '-' ? null : pPart(ps[0]), gh: ps.slice(1).map(pPart).filter(Boolean) }; }) };
      };
      let M = null, drag = null, wT = 0;
      const write = () => {
        const tk = M.steps.map((x) => (x.main ? sPart(x.main) : '.') + x.gh.map((g) => '+' + sPart(g)).join('')), g = [];
        for (let i = 0; i < tk.length; i += M.div) g.push(tk.slice(i, i + M.div).join(' '));
        put({ rText: g.join(' | '), rMode: 'steps', rDiv: M.div, rName: 'Custom', rhythm: true });
      };
      const writeSoon = () => { if (wT) return; wT = requestAnimationFrame(() => { wT = 0; write(); }); };
      const stepMs = () => 60000 / Math.max(20, +(state.seq && state.seq.bpm) || 120) / M.div;
/*F{*//*SG*/      const slotOf = (t) => { const i = Math.floor(t), k = Math.min(snapN - 1, Math.floor((t - i) * snapN)); return [i, k, i + k / snapN]; };
      let hov = -1;
      qz.addEventListener('click', () => { if (!M || !snapN) return; const sm = stepMs(), n = M.steps.length, moved = [];
        M.steps.forEach((x, i) => { if (x.main) x.main.ms = Math.max(-0.5, Math.min(0.5, Math.round(x.main.ms / sm * snapN) / snapN)) * sm;
          x.gh.forEach((g) => { const t = Math.min(n - 1 / snapN, Math.round((i + g.ms / sm) * snapN) / snapN), ni = Math.floor(t + 1e-9); g.ms = (t - ni) * sm; moved.push([ni, g]); }); x.gh = []; });
        moved.forEach(([ni, g]) => { const st = M.steps[ni]; if (st.gh.some((o) => Math.abs(o.ms - g.ms) < 0.5) || (st.main && Math.abs(st.main.ms - g.ms) < 0.5)) return; st.gh.push(g); });
        write(); });
/*}F*/      len.addEventListener('change', () => { if (!M) return; const n = +len.value; while (M.steps.length < n) M.steps.push({ main: null, gh: [] }); M.steps.length = n; write(); });
      let cellEls = [];
      const paintCells = () => {
        cells.innerHTML = ''; cells.style.setProperty('--n', M.steps.length);
        cellEls = M.steps.map((x, i) => {
          const b = el('button', 're-sqcell' + (x.main ? ' on' : '') + (x.main && x.main.g ? ' gh' : '') + (i % M.div === 0 ? ' beat' : ''), x.main ? (x.main.g ? '(' + x.main.name + ')' : x.main.name) : '·'); b.type = 'button';
          b.style.setProperty('--lv', x.main ? Math.min(1, velOf(x.main)) : 0); if (x.gh.length) b.dataset.gh = x.gh.length;
          b.title = 'Step ' + (i + 1) + (x.main ? ' · ' + sPart(x.main) : '') + (x.gh.length ? ' · ' + x.gh.length + ' ghost' + (x.gh.length > 1 ? 's' : '') : '') + ' — click: next, Shift: back, Alt: clear, drag up/down: loudness';
          let y0 = null, moved = false;
          b.addEventListener('pointerdown', (e) => { y0 = e.clientY; moved = false; b.setPointerCapture(e.pointerId); });
          b.addEventListener('pointermove', (e) => { if (y0 == null || !x.main) return; const dy = y0 - e.clientY; if (!moved && Math.abs(dy) < 4) return; moved = true; drag = 'cell';
            x.main.at = Math.max(3, Math.min(120, Math.round((x.main.at != null ? x.main.at : velOf(x.main) * 100) + dy))); y0 = e.clientY; b.style.setProperty('--lv', Math.min(1, x.main.at / 100)); info.textContent = 'STEP ' + (i + 1) + ' · ' + x.main.name.toUpperCase() + ' · ' + x.main.at + ' %'; writeSoon(); });
          b.addEventListener('pointerup', (e) => { const was = moved; y0 = null; drag = null; if (was) return;
            if (e.altKey) { x.main = null; x.gh = []; }
            else { const cur = x.main ? STK.findIndex((n) => n.toUpperCase() === x.main.name.toUpperCase()) : 0, nx = (Math.max(0, cur) + (e.shiftKey ? STK.length - 1 : 1)) % STK.length;
              x.main = nx ? Object.assign(x.main || { g: false, ms: 0, at: null, fl: '' }, { name: STK[nx] }) : null; }
            write(); });
/*F{*//*SU*/          if (x.main || x.gh.length) { const off = el('span', 're-sqoff', '✕'); off.title = 'Step ' + (i + 1) + ' off (a rest: its stroke and ghosts go)';
            const kill = (e) => { e.stopPropagation(); e.preventDefault(); x.main = null; x.gh = []; write(); };
            off.addEventListener('pointerdown', (e) => { e.stopPropagation(); }); off.addEventListener('pointerup', kill); b.append(off); }
          b.addEventListener('pointerup', (e) => { if (e.button !== 2) return; e.stopImmediatePropagation(); y0 = null; if (x.main || x.gh.length) { x.main = null; x.gh = []; write(); } }, true);   // right-click: off (and nothing else)
          b.addEventListener('contextmenu', (e) => e.preventDefault());
/*}F*/          cells.append(b); return b;
        });
      };
      // the lane: where each stroke (bar) and ghost (dot) sits, in ms
      const W = () => cv.clientWidth, H = 96;
      const items = () => { const out = []; if (!M) return out; const sm = stepMs();
        M.steps.forEach((x, i) => { if (x.main) out.push({ i, q: x.main, main: true, t: i + x.main.ms / sm }); x.gh.forEach((g, j) => out.push({ i, j, q: g, main: false, t: i + g.ms / sm })); }); return out; };
      const xOf = (t) => (t / M.steps.length) * W(), tOf = (x) => (x / W()) * M.steps.length, yOf = (v2) => H - 6 - Math.min(1, v2) * (H - 14);
      const hit = (x, y) => { let best = null, bd = 9; items().forEach((it) => { const d = Math.hypot(xOf(it.t) - x, it.main ? Math.max(0, Math.abs(y - (yOf(velOf(it.q)) + H - 6) / 2) - (H - 6 - yOf(velOf(it.q))) / 2) : yOf(velOf(it.q)) - y); if (d < bd) { bd = d; best = it; } }); return best; };
      const pos = (e) => { const r = cv.getBoundingClientRect(); /*F{*//*SG*/const sx = cv.clientWidth / (r.width || 1), sy = cv.clientHeight / (r.height || 1); /*}F*/return [/*F{*//*SG*/(/*}F*/e.clientX - r.left/*F{*//*SG*/) * sx/*}F*/, /*F{*//*SG*/(/*}F*/e.clientY - r.top/*F{*//*SG*/) * sy/*}F*/]; };
      const say = (it) => { const ms = Math.round(it.q.ms); info.textContent = 'STEP ' + (it.i + 1) + ' · ' + it.q.name.toUpperCase() + (it.main ? '' : ' ghost') + ' · ' + (ms >= 0 ? '+' : '') + ms + ' ms · ' + Math.round(velOf(it.q) * 100) + ' %'; };
      cv.addEventListener('pointerdown', (e) => {
/*F{*//*SU*/        if (snapN && M && M.steps.length) {   // trial 72: a click lands in a box (slot); the first slot of a step is its stroke, the others ghosts
          cv.setPointerCapture(e.pointerId); const [x, y] = pos(e), n = M.steps.length, t = Math.max(0, Math.min(n - 1e-6, tOf(x))), [i, k, ts] = slotOf(t), s0 = i * snapN + k;
          const at = Math.max(3, Math.min(100, Math.round((H - 6 - y) / (H - 14) * 100)));
          let it = items().find((o) => Math.max(0, Math.min(n * snapN - 1, Math.round(o.t * snapN))) === s0 && o.main) || items().find((o) => Math.max(0, Math.min(n * snapN - 1, Math.round(o.t * snapN))) === s0) || null, made = false;
          if (!it) {
            if (k === 0 && !M.steps[i].main) { const q = { g: false, name: gst.value, ms: 0, at: null, fl: '' }; M.steps[i].main = q; it = { i, q, main: true, t: i }; }
            else { const q = { g: true, name: gst.value.toLowerCase(), ms: k / snapN * stepMs(), at, fl: '' }; M.steps[i].gh.push(q); it = { i, j: M.steps[i].gh.length - 1, q, main: false, t: ts }; }
            made = true; write();
          }
          drag = { it, x0: x, t0: it.t, px: x, py: y, made, moved: false }; say(it); return; }
/*}F*//*F{*//*SG*/        if (snapN && M && M.steps.length) { cv.setPointerCapture(e.pointerId); const [x, y] = pos(e), t = Math.max(0, Math.min(M.steps.length - 1e-6, tOf(x))), [i, k, ts] = slotOf(t), half = 0.5 / snapN;
          let it = items().filter((o) => Math.abs(o.t - ts) < half).sort((a, b) => Math.abs(a.t - ts) - Math.abs(b.t - ts))[0] || null, made = false;
          if (!it) { const q = { g: true, name: gst.value, ms: k / snapN * stepMs(), at: Math.max(3, Math.min(100, Math.round((H - 6 - y) / (H - 14) * 100))), fl: '' };
            M.steps[i].gh.push(q); it = { i, j: M.steps[i].gh.length - 1, q, main: false, t: ts }; made = true; write(); }
          drag = { it, x0: x, t0: it.t, px: x, py: y, made, moved: false }; say(it); return; }
/*}F*/        if (!M || !M.steps.length) return; cv.setPointerCapture(e.pointerId); const [x, y] = pos(e); let it = hit(x, y);
        if (!it) { const t = Math.max(0, Math.min(M.steps.length - 1e-6, tOf(x))), i = Math.floor(t), q = { g: true, name: gst.value, ms: (t - i) * stepMs(), at: Math.max(3, Math.min(100, Math.round((H - 6 - y) / (H - 14) * 100))), fl: '' };
          M.steps[i].gh.push(q); it = { i, j: M.steps[i].gh.length - 1, q, main: false, t }; write(); }
        drag = { it, x0: x, t0: it.t }; say(it);
      });
      cv.addEventListener('pointermove', (e) => {
        const [x, y] = pos(e);
/*F{*//*SG*/        hov = snapN && M ? slotOf(Math.max(0, Math.min(M.steps.length - 1e-6, tOf(x))))[2] : -1;
/*}F*/        if (!drag || drag === 'cell') { const it = M && hit(x, y); cv.style.cursor = it ? 'grab' : 'crosshair'; if (it) say(it); return; }
/*F{*//*SG*/        if (drag.px != null && !drag.moved) { if (Math.hypot(x - drag.px, y - drag.py) < 4) return; drag.moved = true; }
/*}F*/        const it = drag.it, sm = stepMs(); let t = drag.t0 + tOf(x - drag.x0);
/*F{*//*SG*/        if (snapN) t = Math.min(M.steps.length - 1 / snapN, Math.round(t * snapN) / snapN);
/*}F*/        if (it.main) { t = Math.max(it.i - 0.5, Math.min(it.i + 0.5, t)); it.q.ms = Math.max(-1000, Math.min(1000, (t - it.i) * sm)); }
        else { t = Math.max(0, Math.min(M.steps.length - 1e-6, t)); const ni = Math.floor(t); if (ni !== it.i) { M.steps[it.i].gh.splice(M.steps[it.i].gh.indexOf(it.q), 1); M.steps[ni].gh.push(it.q); it.i = ni; } it.q.ms = (t - ni) * sm; }
        it.q.at = Math.max(3, Math.min(it.main ? 120 : 100, Math.round((H - 6 - y) / (H - 14) * 100))); it.t = t; say(it); writeSoon();
      });
      const end = () => { /*F{*//*SU*/if (snapN && drag && drag !== 'cell' && drag.px != null && !drag.moved && !drag.made && drag.it.main) { M.steps[drag.it.i].main = null; } /*}F*//*F{*//*SG*/if (drag && drag !== 'cell' && drag.px != null && !drag.moved && !drag.made && !drag.it.main) { const g = M.steps[drag.it.i].gh, j = g.indexOf(drag.it.q); if (j >= 0) g.splice(j, 1); } /*}F*/if (drag && drag !== 'cell') { drag = null; write(); } };
      cv.addEventListener('pointerup', end); cv.addEventListener('pointercancel', end);/*F{*//*SG*/ cv.addEventListener('pointerleave', () => { hov = -1; });/*}F*/
      cv.addEventListener('dblclick', (e) => { /*F{*//*SG*/if (snapN) return; /*}F*/const [x, y] = pos(e), it = M && hit(x, y); if (!it) return; if (it.main) it.q.ms = 0; else M.steps[it.i].gh.splice(M.steps[it.i].gh.indexOf(it.q), 1); write(); });
      const draw = () => {
        const w = W(), dpr = window.devicePixelRatio || 1; if (!w || !M) return; if (cv.width !== Math.round(w * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(H * dpr); }
        const c = cv.getContext('2d'); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, w, H); const n = M.steps.length;
/*F{*//*SU*/        if (snapN) {   // trial 72: the grid as boxes: each slot a box, lit when it plays (filled up to its loudness); the stroke orange, a ghost teal
          const N = snapN, sw = xOf(1 / N), g = sw >= 10 ? 1.5 : sw >= 5 ? 1 : 0.5, top = 4, bh = H - 8, act = new Map();
          items().forEach((it) => { const sI = Math.max(0, Math.min(n * N - 1, Math.round(it.t * N))); if (!act.has(sI) || it.main) act.set(sI, it); });
          for (let i = 0; i < n; i++) for (let k = 0; k < N; k++) {
            const sI = i * N + k, x0 = xOf(i + k / N) + g, bw = Math.max(1, sw - 2 * g), it = act.get(sI);
            c.fillStyle = k === 0 ? (i % M.div === 0 ? '#2a2c31' : '#222428') : '#191a1d'; c.fillRect(x0, top, bw, bh);
            if (it) { const v = Math.min(1, velOf(it.q)), colr = it.main ? (it.q.fl.indexOf('_') >= 0 ? '#8a8d94' : it.q.g ? '#7fc4b8' : '#e2a84a') : '#7fc4b8', fh = Math.max(3, bh * v);
              c.globalAlpha = 0.28; c.fillStyle = colr; c.fillRect(x0, top, bw, bh); c.globalAlpha = 1; c.fillRect(x0, top + bh - fh, bw, fh);
              if (Math.abs(it.t * N - Math.round(it.t * N)) > 0.08) { c.fillStyle = '#efe2c4'; c.fillRect(xOf(it.t) - 0.5, top, 1, 6); } }   // off the grid: a tick where it really is (QUANTISE puts it on)
            if (hov >= 0 && Math.abs(hov - (i + k / N)) < 1e-9) { c.strokeStyle = '#e2a84a'; c.lineWidth = 1; c.strokeRect(x0 + 0.5, top + 0.5, bw - 1, bh - 1); }
          }
          for (let i = 1; i < n; i++) { c.fillStyle = i % M.div === 0 ? '#6a6d74' : '#3a3d42'; c.fillRect(Math.round(xOf(i)) - (i % M.div === 0 ? 1 : 0), 0, i % M.div === 0 ? 2 : 1, H); }
          if (head >= 0) { c.fillStyle = '#efe2c4'; c.fillRect(xOf(head) - 0.5, 0, 1, H); }
          return;
        }
/*}F*/        for (let i = 0; i <= n; i++) { c.fillStyle = i % M.div === 0 ? '#5a5d64' : '#2c2e32'; c.fillRect(Math.round(xOf(i)), 0, 1, H); }
/*F{*//*SG*/        if (snapN) { const sw = xOf(1 / snapN);
          if (hov >= 0) { c.fillStyle = '#e2a84a1c'; c.fillRect(xOf(hov), 0, Math.max(1, sw), H); }
          if (sw >= 2) for (let i = 0; i < n; i++) for (let k = 1; k < snapN; k++) { c.fillStyle = snapN >= 8 && k % (snapN / 4) === 0 ? '#26282c' : '#1d1f22'; c.fillRect(Math.round(xOf(i + k / snapN)), 0, 1, H); } }
/*}F*/        items().forEach((it) => { const x = xOf(it.t), v2 = velOf(it.q), y = yOf(v2);
          if (it.main) { c.fillStyle = it.q.fl.indexOf('_') >= 0 ? '#8a8d94' : it.q.g ? '#7fc4b8' : '#e2a84a'; c.fillRect(x - 2, y, 4, H - 6 - y); }
          else { c.strokeStyle = '#7fc4b8aa'; c.beginPath(); c.moveTo(x, H - 6); c.lineTo(x, y); c.stroke(); c.fillStyle = '#7fc4b8'; c.beginPath(); c.arc(x, y, 3.5, 0, 6.2832); c.fill(); } });
        if (head >= 0) { c.fillStyle = '#efe2c4'; c.fillRect(xOf(head) - 0.5, 0, 1, H); }
      };
      let head = -1;
      (function tick() {
        requestAnimationFrame(tick); if (!sq.offsetParent || !M) return; const L = L0(); head = -1;
        if (L.rhythm && engine && engine.ctx && E.live.down) { const bpm = Math.max(20, +(state.seq && state.seq.bpm) || 120);
          const beat = E.syncAt && performance.now() - E.syncAt < 1500 ? E.syncBeat + (engine.ctx.currentTime - E.syncTime) * bpm / 60 : (performance.now() - E.live.down) / 1000 * bpm / 60;
          const cyc = M.steps.length / M.div; head = (beat - Math.floor(beat / cyc) * cyc) * M.div; }
        cellEls.forEach((b, i) => b.classList.toggle('now', head >= 0 && Math.floor(head) === i)); draw();
      })();
      let lastKey = null;
      widgets.push({ path: 'elementsLab', paint: () => {
        const L = L0(), I = E.INSTRUMENTS[L.inst] || {}, struck = !E.isBreath(L.inst) && I.core !== 'particles';
        sq.style.display = struck ? '' : 'none'; none.style.display = struck || E.isBreath(L.inst) ? 'none' : '';
        if (drag) return; const key = L.rText + '|' + L.rMode + '|' + L.rDiv; if (key === lastKey) return; lastKey = key;
        M = model(L); len.value = String(M.steps.length); if (len.value !== String(M.steps.length)) { const o = el('option', '', String(M.steps.length)); o.value = M.steps.length; len.append(o); len.value = String(M.steps.length); }
        paintCells();
      } });
    }
/*}F*/
    // ---- SURFACE: where you touch is POSITION, circling is pressure, two fingers roll
    {
      const [v, main] = makeView('surface');
      const [c, h] = panel('re-surf-card', 'PLAYING SURFACE'); const sub = lab(''); const tag = el('span', 're-tag', 'TAP'); h.append(sub, tag);
      const surf = tip(el('div', 're-surf'), 'TAP: strike (the last key played) · HOLD: goes on into its HOLD gesture · CIRCLE: faster = more pressure · TWO FINGERS: roll');
      const cv = el('canvas', ''); surf.append(cv);
      surf.setAttribute('role', 'application'); surf.setAttribute('aria-label', 'Playing surface: tap to strike, hold for its held gesture, circle for pressure, two fingers roll');
      c.append(surf); main.append(c);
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
      const [, main] = makeView('pads');
      const [c, h] = panel('re-pads-card', 'GESTURE PADS', 'Keys play pitch; the pads choose how each note is played. LATCH: stays on. HOLD: only while the pad is held.');
      let latch = true; const mr2 = el('div', 'segs re-head-right'); segBtns(mr2, [['latch', 'LATCH'], ['hold', 'HOLD']], (k) => (k === 'latch') === latch, (k) => { latch = k === 'latch'; paintAll(); }); h.append(mr2);
      const pads = el('div', 're-pads'); const padEls = [];
      const mk = (cls, small, big, what) => { const b = btn('re-pad ' + cls, '', what); b.append(el('small', '', small), el('b', '', big)); pads.append(b); return b; };
      [['strike', 'STRIKE', 'One hit at key velocity.'], ['flam', 'FLAM', 'A grace hit before each note.'], ['roll', 'ROLL', 'Held notes: a soft tremolo.'], ['rub', 'RUB', 'Held notes circle the rim.'],
        ['scrape', 'SCRAPE', 'Held notes drag across it.'], ['breathe', 'BREATHE', 'Air over the body while held.']].forEach(([k, n, w], i) => {
        let before = null;
        const b = mk('', 'GESTURE', n, w); b.dataset.k = k; padEls.push(b);
        b.addEventListener('pointerdown', () => { if (!latch) before = L0().excite; put({ excite: k }); recordAuto('elementsLab.gesture', i); });
        const rel = () => { if (!latch && before) { put({ excite: before }); before = null; } }; b.addEventListener('pointerup', rel); b.addEventListener('pointerleave', rel);
      });
      let wBefore = null, dBefore = null;
      const sw = mk('re-pad-alt', 'WATER', 'SWIRL', 'Water moves inside it.');
      sw.addEventListener('pointerdown', () => { if (latch) put({ water: (+L0().water || 0) > 0.05 ? 0 : 0.6 }); else { wBefore = +L0().water || 0; put({ water: 0.75 }); } });
      const swr = () => { if (!latch && wBefore != null) { put({ water: wBefore }); wBefore = null; } }; sw.addEventListener('pointerup', swr); sw.addEventListener('pointerleave', swr);
      const mu = mk('re-pad-alt', 'HAND', 'MUTE', 'A hand resting on it: notes stop on release.');
      mu.addEventListener('pointerdown', () => { if (latch) put({ damp: (+L0().damp || 0) > 0.5 ? 0 : 0.85 }); else { dBefore = +L0().damp || 0; put({ damp: 0.85 }); } });
      const mur = () => { if (!latch && dBefore != null) { put({ damp: dBefore }); dBefore = null; } }; mu.addEventListener('pointerup', mur); mu.addEventListener('pointerleave', mur);
      widgets.push({ path: 'elementsLab', paint: () => { const L = L0(); padEls.forEach((b) => { const on = b.dataset.k === L.excite; b.classList.toggle('on', on); b.querySelector('small').textContent = on ? (latch ? 'LATCHED' : 'WHILE HELD') : 'GESTURE'; });
        sw.classList.toggle('on', (+L.water || 0) > 0.05); mu.classList.toggle('on', (+L.damp || 0) > 0.5); } });
      c.append(pads); main.append(c, playPanel());
    }

    // ---- SCENES: six snapshots (instrument, how it is played, body, SPACE) kept in the patch; MORPH, GO, AUTO-ADVANCE in bars at the SEQ tempo
    {
      const [v, main] = makeView('scenes');
      const NUM = ['force', 'rate', 'size', 'material', 'decay', 'position', 'damp', 'beat', 'water', 'level'];
      const KEEP = ['inst', 'excite', 'mallet', 'octave', 'space', 'hold'].concat(NUM);
      const snap = (L) => { const o = {}; KEEP.forEach((k) => { o[k] = L[k]; }); return o; };
      const defaults = () => [['bowl', 'rub', 'temple'], ['gong', 'breathe', 'cave'], ['framedrum', 'strike', 'room'], ['oceandrum', 'breathe', 'open'], ['handpan', 'strike', 'room'], ['tingsha', 'strike', 'temple']]
        .map(([inst, excite, space]) => snap(Object.assign({}, E.S, E.INSTRUMENTS[inst].defaults, { inst, excite, space, mallet: 'auto', octave: 0 })));
      const scenes = () => { const L = L0(); if (!Array.isArray(L.scenes) || L.scenes.length !== 6) { const s = defaults(); if (state.elementsLab) state.elementsLab.scenes = s; return s; } return L.scenes; };
      let A = 0, Bn = 1, morphV = 0, morphBars = 1, stayBars = 4, auto = false, run = null;
      const [top, th] = panel('re-scenes-card', 'SCENES', 'Pick the next scene, then MORPH or GO. With ARM on, GO records into the SEQ SCENE lane.');
      const saveB = btn('re-small re-head-right', 'SAVE CURRENT AS B', 'Store the current settings as the next scene (B).'); saveB.addEventListener('click', () => { const s = scenes().slice(); s[Bn] = snap(L0()); put({ scenes: s }); }); th.append(saveB);
      const srow = el('div', 're-scenes'); top.append(srow);
      const sEls = [0, 1, 2, 3, 4, 5].map((i) => { const b = btn('re-scene', ''); b.append(el('small', ''), el('b', ''), el('span', '')); b.addEventListener('click', () => { if (i !== A) { Bn = i; morphV = 0; run = null; paintAll(); } }); srow.append(b); return b; });
      // the morph from A (NOW) to B (NEXT): the slider, its timings, the phase, GO and AUTO-ADVANCE
      const M = el('div', 're-mcard');
      const mf = el('div', 're-mf'); const mv = el('span', ''), mA = el('span', ''), mB = el('span', ''); mf.append(mA, mv, mB);
      const morph = el('input', 're-mslider'); morph.type = 'range'; morph.min = 0; morph.max = 1; morph.step = 0.001; morph.setAttribute('aria-label', 'Morph from A to B');
      morph.addEventListener('input', () => { run = null; morphTo(+morph.value); });
      const t1 = row(); const t1s = el('div', 'segs re-even'); segBtns(t1s, [[0, 'NOW'], [1, '1 BAR'], [4, '4 BARS'], [16, '16 BARS']], (k) => k === morphBars, (k) => { morphBars = k; paintAll(); }); t1.append(lab('MORPH'), t1s);
      tip(t1, 'How long GO takes to morph from A to B.');
      const t2 = row(); const t2s = el('div', 'segs re-even'); segBtns(t2s, [[1, '1 BAR'], [4, '4 BARS'], [8, '8 BARS'], [16, '16 BARS']], (k) => k === stayBars, (k) => { stayBars = k; paintAll(); }); t2.append(lab('STAY'), t2s);
      tip(t2, 'With AUTO-ADVANCE: how long each scene stays before morphing on.');
      const phase = el('div', 're-phase'); const phI = el('i', ''), phT = el('span', '', 'READY'); phase.append(phI, phT);
      const go = el('div', 're-big re-gocell'); const goB = btn('re-primary', 'GO ▸ B'); const autoB = btn('', 'AUTO-ADVANCE', 'Stay, morph on to the next scene, and repeat.'); go.append(goB, autoB);
      M.append(mf, morph, t1, t2, phase, go); top.append(M);
      main.append(top, playPanel());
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
        mA.textContent = 'A · ' + nm(s[A]).toUpperCase(); mB.textContent = nm(s[Bn]).toUpperCase() + ' · B';
        morph.value = morphV; mv.textContent = 'MORPH ' + Math.round(morphV * 100) + '%'; autoB.classList.toggle('on', auto);
      } });
    }
    showView(view);
    return pageNode;
  }
