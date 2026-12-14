...(() => {
  /* BREATH & AIR presets (category Elements), each with its own SPACE in Mosaic's FX (trial 57). */
  const E = window.MosaicElements; if (!E) return [];
  const P = (name, lab, space) => preset(name, (s) => {
    s.category = 'Elements';
    s.elementsLab = Object.assign(JSON.parse(JSON.stringify(E.DEF)), E.INSTRUMENTS[lab.inst].defaults, { mallet: 'auto' }, lab, { on: true, space });
    Object.assign(s.fx, E.SPACES[space].fx);
  });
  return [
    P('Native Flute — Canyon Call', { inst: 'naf', excite: 'blow', force: 0.5, vibrato: 0.35, air: 0.45, snap: true }, 'canyon'),
    P('Native Flute — Morning Swell', { inst: 'naf', excite: 'swell', rate: 0.35, force: 0.5, vibrato: 0.25, air: 0.55, snap: true }, 'clearing'),
    P('Native Flute — Kiva Sigh', { inst: 'naf', excite: 'sigh', rate: 0.4, force: 0.55, material: 0.38, vibrato: 0.3, air: 0.6 }, 'kiva'),
    P('Fujara — Rozfuk', { inst: 'fujara', excite: 'cascade', rate: 0.35, force: 0.45, vibrato: 0.15, air: 0.5 }, 'open'),
    P('Fujara — Overtone Song', { inst: 'fujara', excite: 'blow', force: 0.45, vibrato: 0.2, air: 0.45, pressDepth: 1.4 }, 'clearing'),
    P('Fujara — Shepherd\'s Hut', { inst: 'fujara', excite: 'swell', rate: 0.4, force: 0.5, material: 0.42, vibrato: 0.15, air: 0.55 }, 'lodge'),
    P('Shakuhachi — Honkyoku', { inst: 'shakuhachi', excite: 'blow', force: 0.5, air: 0.75, vibrato: 0.15 }, 'temple'),
    P('Shakuhachi — Meri Breath', { inst: 'shakuhachi', excite: 'sigh', rate: 0.35, force: 0.55, air: 0.85, vibrato: 0.2, bendDepth: 1 }, 'stonecave'),
    P('Shakuhachi — Mountain Echo', { inst: 'shakuhachi', excite: 'swell', rate: 0.45, force: 0.5, air: 0.65, vibrato: 0.25, snap: true }, 'canyon'),
/*F{*//*DV*/
    // trial 61: drone flutes (one breath, the drones hold under the melody)
    P('Drone Flute — Tonic Drone', { inst: 'droneflute', excite: 'blow', force: 0.5, vibrato: 0.3, air: 0.45, snap: true, drone1: 'tonic', droneLvl: 0.7 }, 'canyon'),
    P('Drone Flute — Octave Ground', { inst: 'droneflute', excite: 'swell', rate: 0.35, force: 0.5, vibrato: 0.25, air: 0.5, snap: true, drone1: 'oct', droneLvl: 0.85 }, 'kiva'),
    P('Triple Drone Flute — Tonic & Fifth', { inst: 'tripleflute', excite: 'blow', force: 0.5, vibrato: 0.25, air: 0.5, snap: true, drone1: 'tonic', drone2: 'fifth', droneLvl: 0.65 }, 'clearing'),
    P('Triple Drone Flute — Deep Ground', { inst: 'tripleflute', excite: 'swell', rate: 0.4, force: 0.55, material: 0.4, vibrato: 0.2, air: 0.55, snap: true, drone1: 'oct', drone2: 'fifth', droneLvl: 0.8 }, 'stonecave'),
/*}F*/    P('Didgeridoo — Circular Drone', { inst: 'didgeridoo', excite: 'pulse', rate: 0.35, force: 0.55, vowel: 0.35 }, 'cave'),
    P('Didgeridoo — Growl & Wah', { inst: 'didgeridoo', excite: 'blow', force: 0.6, vowel: 0.7, growl: 0.55 }, 'open'),
    P('Didgeridoo — Dreamtime', { inst: 'didgeridoo', excite: 'swell', rate: 0.25, force: 0.5, vowel: 0.15, octave: -1 }, 'stonecave'),
    P('Conch — Temple Call', { inst: 'conch', excite: 'swell', rate: 0.3, force: 0.55 }, 'temple'),
    P('Conch — Sea Horn', { inst: 'conch', excite: 'blow', force: 0.6, material: 0.6 }, 'open')
  ];
})()
