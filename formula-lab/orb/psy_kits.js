/* trial 69: the drum kits for the SEQ presets (RUN WITH SEQ: the Elements frame drum plays the kit whenever the SEQ plays, no key held; KICK ON
   CENTRE: the kick only under the DUM). From the reference grid (16 steps, 142-148 BPM): kick 1 5 9 13, clap / snare 5 13, open hat on the
   off-beat 8ths 3 7 11 15, closed hats the 16ths between (quiet fingertip ghosts), ghost rim 8 and 15; rolling bass 2-3-4 (accent on 3, 7, 11, 15). */
const Q9_KIT = (() => {
  const E = () => window.MosaicElements;
  const kit = (text, o) => { const e = E(); if (!e) return undefined; return Object.assign(JSON.parse(JSON.stringify(e.DEF)), e.INSTRUMENTS.framedrum.defaults, {
    inst: 'framedrum', excite: 'strike', mallet: 'felt', hold: 'none', on: true, mode: 'blend', space: 'dry', size: 0.62, material: 0.45, decay: 0.24, hide: 0.7, heat: 0.7, force: 0.75,
    rhythm: true, rName: 'Custom', rText: text, rMode: 'steps', rDiv: 4, rHuman: 0.12, rSeq: true, rLowC: true, rNote: 40, low: 'kick', lowAmt: 0.9, presence: 0.62, skin: 0.55, level: 0.95 }, o || {}); };
  const FULLON = 'DUM (ti)@14 TEK (ti)@14 | DUM+KA! (ti)@14 TEK (ka)@22 | DUM (ti)@14 TEK (ti)@14 | DUM+KA! (ti)@14 TEK+(ka)@22 (ti)@14';
  const SHAKER = 'DUM (ti)@20 TEK (ti)@20 | DUM+KA! (ti)@20 TEK (ti)@20 | DUM (ti)@20 TEK (ti)@20 | DUM+KA! (ti)@20 TEK+(ti)@18>40 (ti)@22';
  const BREAKS = 'DUM . (ti)@16 . | KA! . (ti)@16 DUM | . (ti)@16 DUM . | KA! . TEK (ka)@20';                        // a broken beat: kick 1, 8, 11; snare 5, 13
  const STEPPERS = 'DUM . (ti)@18 . | DUM . (ti)@18 . | DUM+ka>2 . (ti)@18 . | DUM . (ti)@18 .';                   // kick on every beat, the rim on three
  const ROLL = { 1: 92, 2: 112, 3: 100 };   // the three 16ths after each kick: the middle one (steps 3 7 11 15) leaning in
  return {
    kit, FULLON, SHAKER, BREAKS, STEPPERS,
    ROLL,
    // the existing presets: the first 'Full-On Psy' (a rolling bass, no drums) is called what it is: DEEP BASS DRONE; the others get their kits
    fix: {
      'ORB — Full-On Psy': (s) => { s.name = 'ORB — Deep Bass Drone'; },
      'ORB — Psybreaks Acid': (s) => { s.elementsLab = kit(BREAKS, { decay: 0.3, rHuman: 0.2 }); },
      'ORB — Steppers Skank': (s) => { s.elementsLab = kit(STEPPERS, { decay: 0.34, low: 'sub', lowAmt: 0.7, heat: 0.55, hide: 0.85, rHuman: 0.18 }); }
    }
  };
})();
