...(() => {
  /* RESONANT ELEMENTS presets (category Elements): each switches Elements on (SOLO) with its own SPACE in Mosaic's FX.
     The event set first (bowl, gong, frame / shamanic drum, ocean drum, rainstick), then handpan, kalimba, wind chimes, tingsha. */
  const E = window.MosaicElements; if (!E) return [];
  const P = (name, lab, space) => preset(name, (s) => {
    s.category = 'Elements';
    s.elementsLab = Object.assign(JSON.parse(JSON.stringify(E.DEF)), lab, { on: true, space });
    Object.assign(s.fx, E.SPACES[space].fx);
  });
  return [
    P('Singing Bowl — Opening Strike', { inst: 'bowl', excite: 'strike', force: 0.45, size: 0.5, material: 0.7, decay: 0.65 }, 'temple'),
    P('Singing Bowl — Rim Rub', { inst: 'bowl', excite: 'rub', force: 0.55, size: 0.5, material: 0.7, decay: 0.7 }, 'temple'),
    P('Singing Bowl — Deep Bowl Breath', { inst: 'bowl', excite: 'breathe', force: 0.5, size: 0.8, material: 0.6, decay: 0.8 }, 'cave'),
    P('Singing Bowl — Water Bowl', { inst: 'bowl', excite: 'strike', force: 0.5, size: 0.55, material: 0.7, decay: 0.7, water: 0.7, beat: 0.6 }, 'temple'),
    P('Gong — Ceremony Strike', { inst: 'gong', excite: 'strike', force: 0.55, size: 0.6, material: 0.65, decay: 0.7 }, 'temple'),
    P('Gong — Soft Wash', { inst: 'gong', excite: 'breathe', force: 0.5, size: 0.65, material: 0.6, decay: 0.75 }, 'cave'),
    P('Gong — Whale Rub', { inst: 'gong', excite: 'rub', force: 0.6, size: 0.7, material: 0.55, decay: 0.7 }, 'cave'),
    P('Gong — Stick Scrape', { inst: 'gong', excite: 'scrape', mallet: 'wood', force: 0.55, rate: 0.3, size: 0.6, material: 0.65, decay: 0.7, position: 0.7 }, 'temple'),
    P('Frame Drum — Heartbeat', { inst: 'framedrum', excite: 'strike', force: 0.6, size: 0.55, material: 0.4, decay: 0.5 }, 'room'),
    P('Shamanic Drum — Journey', { inst: 'framedrum', excite: 'strike', force: 0.7, size: 0.85, material: 0.25, decay: 0.65 }, 'open'),
    P('Frame Drum — Thumb Roll', { inst: 'framedrum', excite: 'rub', force: 0.5, size: 0.5, material: 0.5, decay: 0.45 }, 'room'),
    P('Shamanic Drum — Heartbeat Flam', { inst: 'framedrum', excite: 'flam', mallet: 'felt', force: 0.65, rate: 0.35, size: 0.85, material: 0.3, decay: 0.6, position: 0.2 }, 'open'),
    P('Frame Drum — Thunder Roll', { inst: 'framedrum', excite: 'roll', mallet: 'felt', force: 0.5, rate: 0.6, size: 0.75, material: 0.35, decay: 0.55, position: 0.3 }, 'cave'),
/*F{*//*DV*/
    // trial 61: the two ways a shamanic drum is played. MEDITATIVE: slow lub-dub, centre strikes of a felt beater on a thick elk hide warmed by
    // the fire, a long blooming tail and a cross-brace humming along. JOURNEYING: hold a key and it rolls at ~4.5 hits a second (the journeying
    // pulse); a thin deer hide, a tighter tail so fast hits stay clear, hoof rattles on the back; accents land nearer the rim.
    P('Shamanic Drum — Meditative Pulse', { inst: 'framedrum', excite: 'strike', mallet: 'felt', force: 0.6, size: 0.8, material: 0.35, decay: 0.72, position: 0.22, hide: 0.6, heat: 0.58, back: 'brace' }, 'lodge'),
    P('Shamanic Drum — Journeying', { inst: 'framedrum', excite: 'strike', mallet: 'felt', hold: 'roll', holdT: 0.15, rate: 0.2, force: 0.7, size: 0.65, material: 0.4, decay: 0.38, position: 0.4, hide: 0, heat: 0.65, back: 'rattle' }, 'sweat'),
/*}F*//*F{*//*RY*/
    // trial 63: the drum's own rhythms
    P('Shamanic Drum — Journey Pulse (rhythm)', { inst: 'framedrum', excite: 'strike', mallet: 'felt', force: 0.66, size: 0.72, material: 0.4, decay: 0.42, position: 0.25, hide: 0.6, heat: 0.6, rhythm: true, rName: 'Journey Pulse', rText: 'DUM DUM | DUM DUM', rMode: 'beats', rDiv: 2, rHuman: 0.35, rTimer: 15 }, 'lodge'),
    P('Shamanic Drum — Heartbeat (rhythm)', { inst: 'framedrum', excite: 'strike', mallet: 'felt', force: 0.62, size: 0.8, material: 0.36, decay: 0.7, position: 0.2, hide: 0.8, heat: 0.55, low: 'sub', lowAmt: 0.3, rhythm: true, rName: 'Heartbeat', rText: 'DUM dub>20 . .', rMode: 'beats', rDiv: 4, rHuman: 0.25 }, 'sweat'),
    P('Shamanic Drum — Spirit Gallop (rhythm)', { inst: 'framedrum', excite: 'strike', mallet: 'felt', force: 0.7, size: 0.65, material: 0.42, decay: 0.45, position: 0.4, hide: 0.2, heat: 0.62, back: 'rattle', rhythm: true, rName: 'Spirit Gallop', rText: 'DUM . ka | DUM . ka', rMode: 'beats', rDiv: 3, rHuman: 0.3 }, 'open'),
    P('Shamanic Drum — Water Flow 6/8 (rhythm)', { inst: 'framedrum', excite: 'strike', mallet: 'felt', force: 0.58, size: 0.7, material: 0.4, decay: 0.6, position: 0.35, hide: 0.4, rhythm: true, rName: 'Water Flow 6/8', rText: 'DUM ta tek | dum ta tek', rMode: 'beats', rDiv: 3, rHuman: 0.3 }, 'temple'),
/*}F*/    P('Ocean Drum — Single Wave', { inst: 'oceandrum', excite: 'strike', force: 0.55, size: 0.55, material: 0.5, decay: 0.5 }, 'open'),
    P('Ocean Drum — Tide', { inst: 'oceandrum', excite: 'breathe', force: 0.6, size: 0.65, material: 0.5, decay: 0.55 }, 'open'),
    P('Rainstick — Turn', { inst: 'rainstick', excite: 'strike', force: 0.5, size: 0.55, material: 0.5, decay: 0.5 }, 'room'),
    P('Rainstick — Endless Rain', { inst: 'rainstick', excite: 'rub', force: 0.45, size: 0.5, material: 0.5, decay: 0.5 }, 'open'),
    P('Handpan — Ding', { inst: 'handpan', excite: 'strike', force: 0.45, size: 0.5, material: 0.6, decay: 0.55 }, 'temple'),
    P('Handpan — Soft Fingers', { inst: 'handpan', excite: 'strike', force: 0.3, size: 0.5, material: 0.45, decay: 0.6 }, 'room'),
    P('Handpan — Ringing Rim', { inst: 'handpan', excite: 'rub', force: 0.5, size: 0.5, material: 0.6, decay: 0.6 }, 'temple'),
    P('Handpan — Muted Edge', { inst: 'handpan', excite: 'strike', mallet: 'finger', force: 0.5, size: 0.5, material: 0.6, decay: 0.55, position: 0.8, damp: 0.75 }, 'room'),
    P('Kalimba — Thumb Piano', { inst: 'kalimba', excite: 'strike', force: 0.5, size: 0.5, material: 0.55, decay: 0.5 }, 'room'),
    P('Kalimba — Night Tines', { inst: 'kalimba', excite: 'strike', force: 0.35, size: 0.5, material: 0.4, decay: 0.7 }, 'cave'),
    P('Wind Chimes — Gust', { inst: 'chimes', excite: 'strike', force: 0.5, size: 0.5, material: 0.7, decay: 0.5 }, 'open'),
    P('Wind Chimes — Breeze', { inst: 'chimes', excite: 'rub', force: 0.4, size: 0.5, material: 0.7, decay: 0.55 }, 'open'),
    P('Tingsha — Clear Clash', { inst: 'tingsha', excite: 'strike', force: 0.5, size: 0.5, material: 0.7, decay: 0.5 }, 'temple'),
    P('Tingsha — Long Ring', { inst: 'tingsha', excite: 'strike', force: 0.4, size: 0.5, material: 0.75, decay: 0.8 }, 'cave'),
    P('Tingsha — Shaken', { inst: 'tingsha', excite: 'roll', force: 0.4, rate: 0.55, size: 0.5, material: 0.7, decay: 0.6 }, 'temple')
  ];
})()
