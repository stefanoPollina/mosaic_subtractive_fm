  /* trial 67: ORB — ELEMENTAL WELLS, the QUADRUPLE SPIRAL pad. Four wells (PRESETS ON, Elements): NORTH AIR (rim slaps at 0.85, the
     triplet gallop, seed rattles on the back), EAST FIRE (the journey pulse: 8ths at 132 BPM = 4.4 a second, theta; warm drive, the 808
     pitch drop under it), WEST WATER (rolling 6/8 triplets, the mid-membrane, a damp hide, the room's echo), SOUTH EARTH (the centre doum
     at 0, the slow heartbeat, the sub-octave). The middle diamond is ETHER: all four, in 7/8; double-tap it for the CALLBACK. Toward a
     well's eye the element plays harder (DEPTH). Hold a key (or latch it), drag the point. */
  ...(() => {
    const E = window.MosaicElements, RC = window.ResonantElementsDSP && window.ResonantElementsDSP.RECore; if (!E || !RC) return [];
    const rh = (name) => { const f = RC.RHYTHMS.find((x) => x[0] === name); return { rhythm: true, rName: f[0], rText: f[1], rMode: f[2], rDiv: f[3], rSel: RC.RHYTHMS.indexOf(f) }; };
    const drum = (o) => Object.assign(JSON.parse(JSON.stringify(E.DEF)), E.INSTRUMENTS.framedrum.defaults,
      { inst: 'framedrum', excite: 'strike', mallet: 'felt', hold: 'none', on: true, mode: 'solo', space: 'lodge', size: 0.72, material: 0.4, rHuman: 0.3, force: 0.6 }, o);
    const AIR = drum(Object.assign(rh('Spirit Gallop'), { position: 0.85, hide: 0.1, heat: 0.62, decay: 0.42, back: 'rattle', presence: 0.62 }));
    const FIRE = drum(Object.assign(rh('Journey Pulse'), { position: 0.18, hide: 0.4, heat: 0.8, decay: 0.45, warmth: 0.5, low: '808', lowAmt: 0.4 }));
    const WATER = drum(Object.assign(rh('Water Flow 6/8'), { position: 0.45, hide: 0.45, wet: 0.72, decay: 0.6, tail: 0.65 }));
    const EARTH = drum(Object.assign(rh('Heartbeat'), { position: 0, hide: 1, heat: 0.5, decay: 0.72, low: 'sub', lowAmt: 0.45 }));
    return [preset('ORB — Elemental Wells', (s) => {
      s.category = 'ORB'; s.elementsLab = JSON.parse(JSON.stringify(EARTH)); Object.assign(s.fx, E.SPACES.lodge.fx, { dubOn: true, dubDiv: 1, dubFb: 0.32, dubMix: 0.12 }); s.seq.bpm = 132;
      s.orb = { on: false, x: 0.5, y: 0.5, orbit: false, skin: 'spiral4', focus: 0.55, glide: 0.4, size: 0.9, shape: 23,
        pc: { on: true, engine: 'e', slots: [AIR, FIRE, WATER, EARTH].map((z) => JSON.parse(JSON.stringify(z))), names: ['Air — spirit gallop', 'Fire — journey pulse', 'Water — rolling 6/8', 'Earth — heartbeat'] } };
    })];
  })()
