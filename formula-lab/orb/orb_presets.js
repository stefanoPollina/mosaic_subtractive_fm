  /* trial 62: PRESET CORNERS, the first example: one frame drum, four places on its head. The corners hold Elements settings (the
     centre heartbeat, the wood body, the rim slap, the rattles on the back); a slow rose orbit walks the strike around the head while
     the SEQ plays a heartbeat, so every hit lands somewhere a little different. Hold the pad's point anywhere to play that spot. */
  ...(() => {
    const E = window.MosaicElements; if (!E) return [];
    const drum = (o) => Object.assign(JSON.parse(JSON.stringify(E.DEF)), E.INSTRUMENTS.framedrum.defaults,
      { inst: 'framedrum', excite: 'strike', mallet: 'felt', hold: 'none', on: true, mode: 'solo', space: 'lodge', size: 0.75, material: 0.38, hide: 0.6, heat: 0.56 }, o);
    const ZONES = [drum({ position: 0.04, force: 0.62, decay: 0.72, low: 'sub', lowAmt: 0.35 }),
      drum({ position: 0.45, force: 0.58, decay: 0.62, back: 'brace', skin: 0.6 }),
      drum({ position: 0.96, force: 0.7, decay: 0.5, mallet: 'hand', presence: 0.58 }),
      drum({ position: 0.55, force: 0.72, decay: 0.55, back: 'rattle' })];
    return [preset('ORB — Shamanic Drum Zones', (s) => {
      s.category = 'Percussion';
      s.elementsLab = JSON.parse(JSON.stringify(ZONES[0]));
      Object.assign(s.fx, E.SPACES.lodge.fx);
      s.seq.bpm = 72; s.seq.length = 16; s.seq.division = 0.25; s.seq.target = 'both';
      s.seq.steps = steps({ 0: { on: true, note: 40, vel: 112 }, 2: { on: true, note: 40, vel: 72 }, 8: { on: true, note: 40, vel: 108 }, 10: { on: true, note: 40, vel: 70 }, 14: { on: true, note: 40, vel: 58 } });
/*F{*//*OP*/      { const m = { 0: { on: true, note: 40, vel: 112 }, 2: { on: true, note: 40, vel: 72 }, 8: { on: true, note: 40, vel: 108 }, 10: { on: true, note: 40, vel: 70 }, 14: { on: true, note: 40, vel: 58 } };   // trial 65: steps() ignores a map: fill the heartbeat in
        Object.keys(m).forEach((i) => Object.assign(s.seq.steps[+i], m[i])); }
/*}F*/      s.orb = { on: false, x: 0.5, y: 0.5, orbit: true, shape: 4, div: 3, size: 0.9, focus: 0.45, glide: 0.4,
        pc: { on: true, engine: 'e', slots: ZONES.map((z) => JSON.parse(JSON.stringify(z))), names: ['Centre heartbeat', 'Wood body', 'Rim slap', 'Rattles on the back'] } };
    })];
  })()
