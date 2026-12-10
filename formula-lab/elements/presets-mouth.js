...(() => {
  /* BREATH PHRASES presets (trial 59): breath instruments articulated by a Didj-Speak phrase at the SEQ tempo, each with its SPACE. */
  const E = window.MosaicElements; if (!E || !E.PHRASES) return [];
  const P = (name, inst, phrase, lab, space) => preset(name, (s) => {
    s.category = 'Elements'; const f = E.PHRASES.find((x) => x.name === phrase);
    s.elementsLab = Object.assign(JSON.parse(JSON.stringify(E.DEF)), E.INSTRUMENTS[inst].defaults, { inst, mallet: 'auto', level: 0.65 }, lab,
      { on: true, space, mouth: true, mName: f.name, mText: f.text, mMode: f.mode, mDiv: f.div });
    s.elementsLab.gesture = window.ResonantElementsDSP.EXCITES.indexOf(s.elementsLab.excite);
    Object.assign(s.fx, E.SPACES[space].fx);
  });
  return [
    P('Didgeridoo — Didj-Speak Groove', 'didgeridoo', 'Didj-Speak Groove', { excite: 'blow', force: 0.6, human: 0.4 }, 'cave'),
    P('Didgeridoo — Arnhem Gallop', 'didgeridoo', 'Arnhem Gallop', { excite: 'blow', force: 0.6, human: 0.35 }, 'open'),
    P('Didgeridoo — Subterranean Dub', 'didgeridoo', 'Subterranean Dub', { excite: 'blow', force: 0.6, octave: -1, human: 0.3 }, 'stonecave'),
    P('Didgeridoo — Meditative Drone', 'didgeridoo', 'Meditative Drone', { excite: 'swell', rate: 0.3, force: 0.5, human: 0.5 }, 'kiva'),
    P('Didgeridoo — Psy-Trance Engine', 'didgeridoo', 'Psy-Trance Engine', { excite: 'blow', force: 0.62, human: 0.15 }, 'room'),
    P('Didgeridoo — Tabla Rupak', 'didgeridoo', 'Tabla Rupak 7/8', { excite: 'blow', force: 0.6, human: 0.35 }, 'temple'),
    P('Didgeridoo — Throat-Singing Drone', 'didgeridoo', 'Throat-Singing Drone', { excite: 'blow', force: 0.55, human: 0.3 }, 'cave'),
    P('Native Flute — Tongued Phrase', 'naf', 'Double Tongue Run', { excite: 'blow', force: 0.5, vibrato: 0.2, snap: true, human: 0.3 }, 'canyon'),
    P('Shakuhachi — Flutter Call', 'shakuhachi', 'Flutter Call', { excite: 'blow', force: 0.55, air: 0.75, human: 0.4 }, 'temple'),
    P('Conch — Pumping Call', 'conch', 'Trance Pump', { excite: 'blow', force: 0.6, human: 0.3 }, 'open')
  ];
})()
