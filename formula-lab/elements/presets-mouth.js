...(() => {
  /* RHYTHMIC MOUTH presets (trial 58): the didgeridoo with its mouth on a pattern at the SEQ tempo, each with its SPACE. */
  const E = window.MosaicElements; if (!E || !E.MOUTHS) return [];
  const P = (name, mName, lab, space) => preset(name, (s) => {
    s.category = 'Elements'; const m = E.MOUTHS[mName];
    s.elementsLab = Object.assign(JSON.parse(JSON.stringify(E.DEF)), E.INSTRUMENTS.didgeridoo.defaults, { inst: 'didgeridoo', mallet: 'auto' }, lab,
      { on: true, space, mouth: true, mName, mDiv: m.div, mLen: m.len, mPat: m.pat.slice() });
    Object.assign(s.fx, E.SPACES[space].fx);
  });
  return [
    P('Didgeridoo — Wah Rhythm', 'Wah Wah', { excite: 'blow', force: 0.55, vowel: 0.35 }, 'cave'),
    P('Didgeridoo — Diddly Drive', 'Diddly', { excite: 'blow', force: 0.6, vowel: 0.2 }, 'stonecave'),
    P('Didgeridoo — Dingo Groove', 'Dingo Bark', { excite: 'pulse', rate: 0.35, force: 0.55, vowel: 0.3 }, 'open')
  ];
})()
