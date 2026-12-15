  /* trial 63: the systems together. ORB — ELEMENTAL DRUM: the four elements in the ORB's corners (PRESETS ON, Elements): AIR (top left:
     the spirit gallop at the rim, a thin deer hide, rattles), FIRE (top right: the journey pulse, a warm centre, a hot hide), EARTH (bottom
     left: centre and rim alternating, a thick buffalo hide, a sub under it), WATER (bottom right: rolling 6/8 from the centre outwards, a damp
     hide). The rhythm comes from the leading corner, the place on the head, the hide and the weather glide between them; the middle is
     ETHER, all four at once. The orbit (a slow Lissajous) travels through them. Latch a key (HOLD on the keyboard) and listen.
     SHAMANIC JOURNEY SESSION: the journey pulse on the frame drum with a 15-minute TIMER (it calls back at the end), over a tanpura drone
     from the Formula engine: two engines, one patch. */
  ...(() => {
    const E = window.MosaicElements, RC = window.ResonantElementsDSP && window.ResonantElementsDSP.RECore; if (!E || !RC) return [];
    const rh = (name) => { const f = RC.RHYTHMS.find((x) => x[0] === name); return { rhythm: true, rName: f[0], rText: f[1], rMode: f[2], rDiv: f[3], rSel: RC.RHYTHMS.indexOf(f) }; };
    const drum = (o) => Object.assign(JSON.parse(JSON.stringify(E.DEF)), E.INSTRUMENTS.framedrum.defaults,
      { inst: 'framedrum', excite: 'strike', mallet: 'felt', hold: 'none', on: true, mode: 'solo', space: 'lodge', size: 0.72, material: 0.4, rHuman: 0.3 }, o);
    const AIR = drum(Object.assign(rh('Spirit Gallop'), { position: 0.88, hide: 0, heat: 0.6, decay: 0.42, back: 'rattle', presence: 0.6 }));
    const FIRE = drum(Object.assign(rh('Journey Pulse'), { position: 0.15, hide: 0.4, heat: 0.8, decay: 0.45, warmth: 0.4, force: 0.7 }));
    const EARTH = drum(Object.assign(rh('Earth (centre & rim)'), { position: 0.12, hide: 1, heat: 0.5, decay: 0.7, low: 'sub', lowAmt: 0.35 }));
    const WATER = drum(Object.assign(rh('Water Flow 6/8'), { position: 0.4, hide: 0.4, wet: 0.68, decay: 0.6 }));
    return [
      preset('ORB — Elemental Drum', (s) => {
        s.category = 'Percussion'; s.elementsLab = JSON.parse(JSON.stringify(EARTH)); Object.assign(s.fx, E.SPACES.lodge.fx); s.seq.bpm = 120;
        s.orb = { on: false, x: 0.5, y: 0.5, orbit: true, shape: 2, div: 2, size: 0.95, focus: 0.55, glide: 0.4,
          pc: { on: true, engine: 'e', slots: [AIR, FIRE, EARTH, WATER].map((z) => JSON.parse(JSON.stringify(z))), names: ['Air — spirit gallop', 'Fire — journey pulse', 'Earth — centre & rim', 'Water — rolling 6/8'] } };
      }),
      preset('Shamanic Journey Session', (s) => {
        s.category = 'Percussion'; s.seq.bpm = 120;
        s.elementsLab = drum(Object.assign(rh('Journey Pulse'), { position: 0.22, hide: 0.6, heat: 0.6, decay: 0.42, rTimer: 15, rHuman: 0.35 }));
        Object.assign(s.fx, E.SPACES.lodge.fx);
        s.formulaLab = { on: true, follow: 'A', mode: 'blend', voices: 2, bus: true, keys: 'root', audition: 'Performance', wave: 'formula only', inversion: 0, mix: 'lab', volume: 0.32, dry: false, root: 28,
          rack: [{ id: 1, f: 259, mode: 'generation', target: 0, dest: 'depth', depth: 1, cycle: 16, level: 0.7, coef: 0.4, pan: 0, direction: 'forward', on: true }] };
      })
    ];
  })()