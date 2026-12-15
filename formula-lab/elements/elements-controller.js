/* RESONANT ELEMENTS in Mosaic: the controller between Mosaic and the engine (elements-dsp.js, run in an AudioWorklet).
   Works like WAVE and FORMULA: ON, FOLLOW A / B / A+B, BLEND (with Mosaic's layers) or SOLO (Mosaic's own voices silent),
   BUS on = through Mosaic's FX (default), off = straight to Mosaic's master. Its settings live in the patch as
   state.elementsLab, so presets carry them; SPACE sets Mosaic's own reverb and delay (the engine itself is dry).
   Turned on by a preset, it turns off again when a preset without it is loaded; turned on by hand, it stays on. */
(function () {
  'use strict';
  const DSP = window.ResonantElementsDSP; if (!DSP) return;
  const INST = DSP.INSTRUMENTS;
  const clone = (o) => JSON.parse(JSON.stringify(o));
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

  // SPACE: Mosaic FX settings (reverb, its tone, the plain delay). Other FX are left as they are.
  const SPACES = {
    dry: { label: 'DRY', fx: { reverbWet: 0, reverbDecay: 1.2, rvToneOn: false, delaySync: 'free', delayWet: 0, delayFb: 0.2, delayTime: 0.25, ppOn: false, shimmerOn: false } },
    // earth and hide walls close around you: very short, heavily damped, dark
    sweat: { label: 'SWEAT LODGE', fx: { reverbWet: 0.2, reverbDecay: 0.55, rvToneOn: true, rvHp: 80, rvLp: 2600, delaySync: 'free', delayWet: 0.04, delayFb: 0.08, delayTime: 0.006, ppOn: false, shimmerOn: false } },
    room: { label: 'ROOM', fx: { reverbWet: 0.16, reverbDecay: 0.9, rvToneOn: true, rvHp: 120, rvLp: 7500, delaySync: 'free', delayWet: 0, delayFb: 0.2, delayTime: 0.25, ppOn: false, shimmerOn: false } },
    temple: { label: 'SANCTUM', fx: { reverbWet: 0.34, reverbDecay: 4.8, rvToneOn: true, rvHp: 150, rvLp: 6500, delaySync: 'free', delayWet: 0.1, delayFb: 0.18, delayTime: 0.07, ppOn: false, shimmerOn: false } },
    cave: { label: 'GROTTO', fx: { reverbWet: 0.42, reverbDecay: 6, rvToneOn: true, rvHp: 60, rvLp: 3200, delaySync: 'free', delayWet: 0.16, delayFb: 0.32, delayTime: 0.38, ppOn: false, shimmerOn: false } },
    open: { label: 'OPEN AIR', fx: { reverbWet: 0.07, reverbDecay: 1.4, rvToneOn: true, rvHp: 250, rvLp: 11000, delaySync: 'free', delayWet: 0.08, delayFb: 0.12, delayTime: 0.24, ppOn: false, shimmerOn: false } },
    // wood soaks up the highs: a short, warm, dark room
    lodge: { label: 'LODGE', fx: { reverbWet: 0.26, reverbDecay: 1.1, rvToneOn: true, rvHp: 90, rvLp: 3800, delaySync: 'free', delayWet: 0.05, delayFb: 0.1, delayTime: 0.014, ppOn: false, shimmerOn: false } },
    // trees scatter it: very little tail, a few quick reflections, bright air
    forest: { label: 'GROVE', fx: { reverbWet: 0.11, reverbDecay: 0.8, rvToneOn: true, rvHp: 300, rvLp: 9000, delaySync: 'free', delayWet: 0.12, delayFb: 0.22, delayTime: 0.11, ppOn: true, shimmerOn: false } },
    // from the FDN room designs: pre-delay as a single early tap, then the tail
    // bright, reflective rock: dense, long sustain
    stonecave: { label: 'STONE CAVE', fx: { reverbWet: 0.4, reverbDecay: 3.8, rvToneOn: true, rvHp: 70, rvLp: 12000, delaySync: 'free', delayWet: 0.1, delayFb: 0, delayTime: 0.032, ppOn: false, shimmerOn: false } },
    // sacred stone and timber: a balanced, warm ~3 s bloom
    ancient: { label: 'ANCIENT TEMPLE', fx: { reverbWet: 0.34, reverbDecay: 3, rvToneOn: true, rvHp: 110, rvLp: 8500, delaySync: 'free', delayWet: 0.08, delayFb: 0, delayTime: 0.026, ppOn: false, shimmerOn: false } },
    // the tree line answers after 42 ms; the air eats the highs; no low boom
    clearing: { label: 'FOREST CLEARING', fx: { reverbWet: 0.14, reverbDecay: 1.2, rvToneOn: true, rvHp: 260, rvLp: 5200, delaySync: 'free', delayWet: 0.14, delayFb: 0, delayTime: 0.042, ppOn: false, shimmerOn: false } },
    // a faceted shell that focuses sound back to the centre: bright clustered reflections (~21 ms) fluttering, a long shimmering tail
    geodome: { label: 'GEODESIC DOME', fx: { reverbWet: 0.38, reverbDecay: 4.2, rvToneOn: true, rvHp: 120, rvLp: 11000, delaySync: 'free', delayWet: 0.16, delayFb: 0.45, delayTime: 0.021, ppOn: true, shimmerOn: false } },
    // wool felt walls drink the highs: a cosy, bass-warm, very short wrap
    yurt: { label: 'YURT', fx: { reverbWet: 0.2, reverbDecay: 0.45, rvToneOn: true, rvHp: 70, rvLp: 2400, delaySync: 'free', delayWet: 0.05, delayFb: 0.05, delayTime: 0.009, ppOn: false, shimmerOn: false } },
    // log walls and a tall conical apex: the sound goes up and comes back down ~34 ms later, then a warm timber tail
    roundhouse: { label: 'ROUNDHOUSE', fx: { reverbWet: 0.28, reverbDecay: 1.7, rvToneOn: true, rvHp: 90, rvLp: 5200, delaySync: 'free', delayWet: 0.2, delayFb: 0.18, delayTime: 0.034, ppOn: false, shimmerOn: false } },
    // an early house-church of plaster and stone: lively and clear, rolls stay articulate
    domus: { label: 'DOMUS ECCLESIAE', fx: { reverbWet: 0.26, reverbDecay: 1.4, rvToneOn: true, rvHp: 130, rvLp: 10000, delaySync: 'free', delayWet: 0.08, delayFb: 0.12, delayTime: 0.016, ppOn: false, shimmerOn: false } },
    // the King's Chamber: hard granite, bright tight reflections and a huge low-mid stone sustain
    pyramid: { label: 'PYRAMID', fx: { reverbWet: 0.42, reverbDecay: 3.4, rvToneOn: true, rvHp: 60, rvLp: 13000, delaySync: 'free', delayWet: 0.14, delayFb: 0.4, delayTime: 0.014, ppOn: false, shimmerOn: false } },
    // a sunken round chamber of stone and earth: the deep boom is held in, the highs are dark
    kiva: { label: 'KIVA', fx: { reverbWet: 0.3, reverbDecay: 1.9, rvToneOn: true, rvHp: 35, rvLp: 3000, delaySync: 'free', delayWet: 0.1, delayFb: 0.2, delayTime: 0.011, ppOn: false, shimmerOn: false } },
    // open-air stepped limestone: crisp reflections from the steps, every ~6 ms, the bass escapes to the sky
    amphitheatre: { label: 'AMPHITHEATRE', fx: { reverbWet: 0.22, reverbDecay: 2.2, rvToneOn: true, rvHp: 220, rvLp: 11500, delaySync: 'free', delayWet: 0.18, delayFb: 0.55, delayTime: 0.006, ppOn: true, shimmerOn: false } },
    // stone and height: a long, bright tail, sung back
    cathedral: { label: 'CATHEDRAL', fx: { reverbWet: 0.45, reverbDecay: 7.5, rvToneOn: true, rvHp: 110, rvLp: 8500, delaySync: 'free', delayWet: 0.06, delayFb: 0.15, delayTime: 0.045, ppOn: false, shimmerOn: false } },
    // far rock walls: a dry sound with long echoes coming back
    canyon: { label: 'CANYON', fx: { reverbWet: 0.12, reverbDecay: 2.2, rvToneOn: true, rvHp: 180, rvLp: 6000, delaySync: 'free', delayWet: 0.3, delayFb: 0.38, delayTime: 0.62, ppOn: true, shimmerOn: false } },
    // a sound-bath dome: everything rings and blooms upward
    dome: { label: 'DOME', fx: { reverbWet: 0.4, reverbDecay: 5.5, rvToneOn: true, rvHp: 140, rvLp: 7000, delaySync: 'free', delayWet: 0.08, delayFb: 0.2, delayTime: 0.09, ppOn: false, shimmerOn: true } }
  };
  const ORDER = ['bowl', 'gong', 'framedrum', 'oceandrum', 'rainstick', 'handpan', 'kalimba', 'chimes', 'tingsha'];
  const ABOUT = {
    bowl: 'Hammered bronze: paired modes beat slowly (BEAT). RUB circles the rim with the stick; WATER is a water bowl.',
    gong: 'A wide bronze plate: dense modes and a shimmer that rises after the hit. RUB: friction mallet; SCRAPE: a stick across its face.',
    framedrum: 'Hide on a wide frame (bigger SIZE: shamanic drum). Hard hits drop in pitch; POSITION centre booms, edge rings. RUB: a thumb roll.',
    oceandrum: 'Steel beads rolling as one mass over a skin: surf and rumble. STRIKE: one wave; RUB: rolling on; BREATHE: tides while held.',
    rainstick: 'Pebbles ticking past thorns in a hollow tube, in little cascades. STRIKE: one turn; RUB: a steady trickle.',
    handpan: 'A tuned steel shell: fundamental, octave and fifth above, gently beating. Soft fingers at low FORCE.',
    kalimba: 'Steel tines over a wooden box: a short bright tone and the box resonance under it.',
    chimes: 'Six tuned tubes around the note and a clapper. STRIKE is a gust, RUB a steady breeze, BREATHE comes in gusts.',
    tingsha: 'Two small cymbals struck together: a bright clash and a long, beating ring.'
  };
/*F{*//*BA*/
  // BREATH & AIR: five blown instruments (air jet, lip buzz)
  ORDER.push('naf', 'fujara', 'shakuhachi', 'didgeridoo', 'conch');
  Object.assign(ABOUT, {
    naf: 'Cedar flute: a breathy, singing tone. Velocity and FORCE set the breath; mod wheel, aftertouch or a breath controller (CC2) push it, and hard breath overblows an octave. SNAP plays its own minor pentatonic; bend is half-holing.',
    fujara: 'A long Slovak overtone flute: the breath picks the harmonic of a low bore (the key sounds at the 4th). CASCADE is the rozfuk: overblown high, falling down the harmonics to the note.',
    shakuhachi: 'Bamboo: strong breath noise and a hard edge. Bend down is meri (lower, darker, breathier); more breath reaches the upper octave.',
    didgeridoo: 'A long wooden horn played with buzzing lips. VOWEL is the mouth (u o a e i), GROWL a voice sung into it, PULSE circular breathing; full breath toots.',
    conch: 'A shell trumpet: lip buzz into a short horn with a few shell resonances. SWELL for the long ceremonial call.'
  });
  const BA = new Set(['naf', 'fujara', 'shakuhachi', 'didgeridoo', 'conch']);
/*}F*//*F{*//*DV*/
  // DRONE FLUTES (trial 61): the melody pipe and one or two drone pipes on one breath
  ORDER.push('droneflute', 'tripleflute'); BA.add('droneflute'); BA.add('tripleflute');
  Object.assign(ABOUT, {
    droneflute: 'A Native drone flute: your keys play the melody pipe while a drone pipe holds one note under it on the same breath, from the first key until you let go. DRONE 1: tonic, an octave under, or the fifth.',
    tripleflute: 'A triple drone flute: the melody pipe and two drone pipes on one breath (DRONE 1 and DRONE 2: tonic, octave under, fifth, or off). The drones hold their notes through the whole phrase.'
  });
/*}F*/  const DEF = { on: false, follow: 'AB', mode: 'solo', bus: true, voices: 6, level: 0.8, inst: 'bowl', excite: 'strike', mallet: 'auto', force: 0.45, rate: 0.5,
    octave: 0, size: 0.5, material: 0.7, decay: 0.6, position: 0.5, damp: 0, beat: 0.5, water: 0, space: 'room',
    hold: 'auto', repeat: true, gesture: 0, cutoff: 1, reso: 0, holdT: 0.5, repeatT: 0.2, pressDepth: 1, bendDepth: 1 };
/*F{*//*BA*/
  Object.assign(DEF, { air: 0.5, overblow: 0.5, vibrato: 0.2, vowel: 0.35, growl: 0, snap: false, tonic: -1 });
/*}F*//*F{*//*BM*/
  /* BREATH PHRASES (trial 59): Didj-Speak phrases for every breath instrument (the notation: elements-dsp.js parsePhrase).
     for: 'lip' (didgeridoo, conch), 'air' (the flutes), 'all'. mode 'beats': each | group is a beat; 'steps': each syllable a step of 1/div beat. */
  const PH = (name, text, o) => Object.assign({ name, text, mode: 'beats', div: 2, for: 'lip' }, o || {});
  const PHRASES = [
    PH('Didj-Speak Groove', 'Tuh - kuh - WEE | Duh - guh - BAH* | Tuh - KAH! - duh | WOO - rrr - GOH*', { div: 3 }),
    PH('Trance Pump', 'Tuh - kuh - BAH* | Tuh - kuh - WEE | Tuh - kuh - BAH* | Duh - KAH! - guh', { div: 3 }),
    PH('Meditative Drone', 'WOO ~~~ ooh | WAH ~~~ EE | WOH ~~~ GOH* | rrr ~~~ UUU', { div: 3 }),
    PH('Yolngu Gallop', 'Dith - dhu - BUK* | Dith - dhu - GAH | Dith - dhu - KAH!', { div: 3 }),
    PH('Arnhem Gallop', 'Dith - dhu - GOH* | Dith - dhu - WEE | Dith - dhu - KAH! | rrr - WAH - BUH*', { div: 3 }),
    PH('Psy-Trance Engine', 'duh - kuh - tuh - kuh | BAH* - kuh - tuh - WEE | duh - kuh - tuh - kuh | BAH* - KAH! - tuh - guh', { div: 4 }),
    PH('Subterranean Dub', 'WOO ~~~ WAH | Duh - KAH! - guh | WEE ~~~ YOH | RRR - BUH*', { div: 3 }),
    PH('5/4 Hypnosis', 'Tuh - WEE | Duh - GOH* | Tuh - kuh - KAH! | WOO ~~~ | RRR - BAH*', { div: 6 }),
    PH('Tabla Rupak 7/8', 'Tuh - kuh - WEE | Duh - BAH* | Duh - KAH!', { mode: 'steps', div: 2 }),
    PH('Machine Gun Toots', 'KAH! - tuh - KAH! - guh | BAH* - KAH! - rrr - WEE!', { div: 4 }),
    PH('Kookaburra Call', 'KOO - KAH! - KOO - KAH! | KAH! - KAH! - KAH! - GOH*', { div: 4 }),
    PH('Aksak 9/8', 'Duh - WEE | Duh - BAH* | Tuh - KAH! | Dith - dhu - GOH*', { mode: 'steps', div: 2 }),
    PH('Prog-Trance 11/8', 'Tuh - kuh - BAH* | Tuh - kuh - WEE | Tuh - kuh - KAH! | RRR - GOH*', { mode: 'steps', div: 2 }),
    PH('Tabla Jhaptal 10/8', 'Duh - WEE | Duh - guh(50%) - BAH* | Tuh - KAH! | Duh - guh(50%) - GOH*', { mode: 'steps', div: 2 }),
    PH('Dith-Dhu Rapid Fire', 'Dith - dhu - Dith - dhu | BUK* - dhu - Dith - dhu | Dith - dhu - KAH! - dhu | GOH* - dhu - WEE - dhu', { div: 4 }),
    PH('Throat-Singing Drone', 'WOO(root) ~~~ WOO(+m3) | WOO(+4th) ~~~ WOO(+5th) | WAH(+m7) ~~~ WEE(+8ve) | RRR(+5th) - GOH*(root)', { div: 3 }),
    PH('Water-Drop Echo', 'duh - kuh - WEE(hi-Q) - duh | GOH* - kuh - YOH(hi-Q) - kuh | duh - KAH! - WEE(hi-Q) - guh | BAH* - rrr - WOO - kuh', { div: 4 }),
    PH('Dingo Howl', 'WOO ~~~ WAH ~~~ WEE!(bend up) ~~~ WEE!(hold) | YOH!(bend down) ~~~ RRR ~~~ BUH* ~~~ ~~~', { mode: 'steps', div: 2 }),
    PH('Breath Accelerando', 'BAH* - BAH* - GOH* - GOH* | BAH* - GOH* - BAH* - GOH* | KAH! - KAH! - KAH! - KAH! | RRR(max) - RRR(max) - BUH* - [Silence]', { div: 4 }),
    PH('Beatbox Didj', 'PUH* - tuh - kuh - tuh | KAH! - tuh - BUH* - guh | PUH* - tuh - KAH! - tuh | BUK* - GOH* - KAH! - duh', { div: 4 }),
    PH('Sub-Bass Earthquake', 'WOO(long) ~~~ | BUH* - WOO(long) | GOH* ~~~ | RRR - UUU(long)', { div: 2 }),
    PH('Tabla Teental', 'Duh - WEE - WEE - Duh | Duh - WEE - WEE - BAH* | Duh - tuh - tuh - KAH! | Tuh - WEE - WEE - GOH*', { div: 4 }),
    PH('Neuro-Bass Splitter', 'BUH* ~~~ RRR(FM) | KAH! - tuh - WEE(bend up) - guh | WOO ~~~ YOH(FM) | BUK* - KAH! - RRR - [Silence]', { div: 12 }),
    PH('Micro-Loop Glitch', 'Dith - dhu - KAH! - BUK* - rrr | tuh - WEE! - guh - BAH* - Dith - dhu - KAH!', { mode: 'steps', div: 4 }),
    PH('Kookaburra & Crow', 'KOO - KAH! - KOO - KAH! - GOH* | WAAAH(vocal)(+m3)(bend -2) ~~~ WAAAH(vocal)(+m3)(bend -2) ~~~ BUH*', { mode: 'steps', div: 2 }),
    PH('Euclidean 5-in-16', 'BAH* - kuh(40%) - guh(40%) - WEE | kuh(40%) - guh(40%) - GOH* - kuh(40%) | guh(40%) - KAH! - kuh(40%) - guh(40%) | BUK* - kuh(40%) - tuh(45%) - guh(40%)', { div: 4 }),
    // trial 58's patterns, as phrases
    PH('Wah Wah', 'woo - wah | woo - wah', { div: 2 }),
    PH('Oo Ee Ah', 'oo . ee . | ah . ee .', { div: 4 }),
    PH('Diddly', 'Tuh - duh - . - duh | Tah - . - duh - .', { div: 4 }),
    PH('Dingo Bark', 'WAH! . . . | . . duh . | ah . duh . | Pah . . .', { div: 4 }),
    PH('Gallop', 'Poo - tuh - tuh | Pah - tuh - tuh', { div: 3 }),
    // the flutes: tonguing (T, D, K: single and double), flutter-tongue (R), hummed voice (CAPS), overblown notes (!)
    PH('Single Tongue', 'Tuh . tuh . | Tuh tuh tuh . | Tuh . tuh tuh | Tuh ~ ~ ~', { div: 4, for: 'air' }),
    PH('Double Tongue Run', 'Tuh - kuh - tuh - kuh | Tuh - kuh - tuh - kuh | Tuh - kuh - TUH | ~', { div: 4, for: 'air' }),
    PH('Flutter Call', 'rrr ~ | Tuh tuh | rrr - Tuh | TOO!', { div: 2, for: 'air' }),
    PH('Breath Bloom', 'hoo ~~~ | ~ | huh* . | Too ~', { div: 2, for: 'air' }),
    PH('Hummed Phrase', 'Too ~ | HOO ~ | Tuh tuh | HOO(+5th) ~', { div: 2, for: 'air' }),
    PH('Overtone Steps', 'Too | Too! | Duh ~ | TOO!', { div: 1, for: 'air' })
  ];
  const BP_DEF_TEXT = PHRASES[0].text;
  Object.assign(DEF, { mouth: false, mName: 'Didj-Speak Groove', mText: BP_DEF_TEXT, mMode: 'beats', mDiv: 3, human: 0.4 });
/*}F*//*F{*//*DV*/
  Object.assign(DEF, { heat: 0.5, wet: 0.5, hide: 0.4, fur: false, back: 'none', low: 'off', lowAmt: 0.5, skin: 0.5, presence: 0.5, warmth: 0, tail: 0.5, rsWet: 0.5, rsSize: 0.5, rsEcho: 0.5, rsTone: 0.5, drone1: 'tonic', drone2: 'fifth', droneLvl: 0.7 });/*F{*//*RY*/
  // RHYTHMS (trial 63): the drum plays a rhythm on a held key (the engine reads rPos .. rKind; the page keeps the text)
  Object.assign(DEF, { rhythm: false, rName: 'Journey Pulse', rText: 'DUM DUM | DUM DUM', rMode: 'beats', rDiv: 2, rHuman: 0.3, rAccel: 0, rTimer: 0, rCall: 0, rSel: 0 });/*F{*//*GS*/ Object.assign(DEF, { rGhost: 0, rGhLvl: 0.25, rGhFeel: 0, rGhDiv: 4 });/*}F*//*F{*//*Q9*/ Object.assign(DEF, { rSeq: false, rNote: 40, rLowC: false });/*}F*/
/*}F*/   // + ENHANCE, ROOM reshape: neutral
  /* ROOM: each SPACE is the room's own preset (its reverb and its early echo); REVERB, DECAY, ECHO and TONE reshape it from there (x1 in the middle).
     ECHO is the room's feedback echo: more of it also draws the reverb out a little, so the tail follows the echo's style. */
  const RS_KEYS = ['rsWet', 'rsSize', 'rsEcho', 'rsTone'];
  function roomShape(fx, lab) {
    const o = Object.assign({}, fx), k = (v, a) => Math.pow(2, ((v == null ? 0.5 : +v) - 0.5) * a), cl = (v, a, b) => (v < a ? a : v > b ? b : v), e = lab.rsEcho == null ? 0.5 : +lab.rsEcho;
    if (lab.rsWet !== 0.5 && lab.rsWet != null) o.reverbWet = cl(fx.reverbWet * k(lab.rsWet, 2), 0, 0.9);
    if ((lab.rsSize !== 0.5 && lab.rsSize != null) || e > 0.5) o.reverbDecay = cl(fx.reverbDecay * k(lab.rsSize, 2.4) * (1 + 0.4 * (e > 0.5 ? e - 0.5 : 0)), 0.2, 12);
    if (e !== 0.5) { o.delayFb = cl(fx.delayFb * k(e, 1.6), 0, 0.85); o.delayWet = cl(fx.delayWet * k(e, 2) + (fx.delayWet === 0 && e > 0.5 ? (e - 0.5) * 0.16 : 0), 0, 0.6); if (fx.delayWet === 0 && e > 0.5 && !(fx.delayTime > 0.02)) o.delayTime = 0.09; }
    if (lab.rsTone !== 0.5 && lab.rsTone != null && fx.rvToneOn) { o.rvLp = cl(fx.rvLp * k(lab.rsTone, 2), 1000, 16000); o.rvHp = cl(fx.rvHp * k(lab.rsTone, 1), 20, 800); }
    return o;
  }
   // CONDITIONS (trial 61): the drum as voiced
/*}F*/  const S = clone(DEF);
  const sane = (o) => {
    const q = Object.assign({}, DEF, o || {});
    q.on = !!q.on; q.bus = q.bus !== false; if (['A', 'B', 'AB'].indexOf(q.follow) < 0) q.follow = 'AB'; if (q.mode !== 'blend') q.mode = 'solo';
    if (!INST[q.inst]) q.inst = 'bowl'; if (DSP.EXCITES.indexOf(q.excite) < 0) q.excite = 'strike'; if (DSP.MALLETS.indexOf(q.mallet) < 0) q.mallet = 'auto'; if (!SPACES[q.space]) q.space = 'room';
    for (const k of ['force', 'rate', 'size', 'material', 'decay', 'position', 'damp', 'beat', 'water', 'reso']) q[k] = clamp(+q[k] || 0, 0, 1);
    q.cutoff = clamp(q.cutoff == null ? 1 : +q.cutoff, 0, 1);
    const d = (k, def, lo, hi) => { q[k] = clamp(q[k] == null || isNaN(+q[k]) ? def : +q[k], lo, hi); };
    d('holdT', 0.5, 0.1, 2); d('repeatT', 0.2, 0.05, 0.5); d('pressDepth', 1, 0, 2); d('bendDepth', 1, 0, 2);
/*F{*//*BA*/
    d('air', 0.5, 0, 1); d('overblow', 0.5, 0, 1); d('vibrato', 0.2, 0, 1); d('vowel', 0.35, 0, 1); d('growl', 0, 0, 1); d('tonic', -1, -1, 11); q.tonic = Math.round(q.tonic); q.snap = !!q.snap;
/*}F*//*F{*//*BM*/
    q.mouth = !!q.mouth; if (typeof q.mText !== 'string') q.mText = BP_DEF_TEXT; q.mText = q.mText.slice(0, 600); if (q.mMode !== 'steps') q.mMode = 'beats';
    q.mDiv = [1, 2, 3, 4, 6, 8, 12].indexOf(+q.mDiv) >= 0 ? +q.mDiv : 2; d('human', 0.4, 0, 1); if (typeof q.mName !== 'string') q.mName = 'Custom';
    // the phrase, read: what the engine plays (the plugin reads these from the patch too)
    { const r = DSP.RECore.parsePhrase(q.mText, q.mMode, q.mDiv); Object.assign(q, { mPos: r.pos, mDur: r.dur, mCode: r.code, mVel: r.vel, mGl: r.gl, mVox: r.vox, mBend: r.bend, mCycle: r.cycle }); }
/*}F*//*F{*//*DV*/
    d('heat', 0.5, 0, 1); d('wet', 0.5, 0, 1); d('hide', 0.4, 0, 1); q.fur = !!q.fur; if (DSP.RECore.BACKS.indexOf(q.back) < 0) q.back = 'none';
    RS_KEYS.forEach((k) => d(k, 0.5, 0, 1)); ['drone1', 'drone2'].forEach((k, i) => { if (DSP.RECore.DRONES.indexOf(q[k]) < 0) q[k] = i ? 'fifth' : 'tonic'; }); d('droneLvl', 0.7, 0, 1.5);/*F{*//*RY*/
    q.rhythm = !!q.rhythm; if (typeof q.rText !== 'string') q.rText = DEF.rText; q.rText = q.rText.slice(0, 600); if (q.rMode !== 'steps') q.rMode = 'beats';
    q.rDiv = [1, 2, 3, 4, 6, 8].indexOf(+q.rDiv) >= 0 ? +q.rDiv : 2; if (typeof q.rName !== 'string') q.rName = 'Custom'; d('rHuman', 0.3, 0, 1); d('rAccel', 0, 0, 60); d('rTimer', 0, 0, 120); q.rCall = +q.rCall || 0;
/*F{*//*Q9*/    q.rSeq = !!q.rSeq; q.rLowC = !!q.rLowC; q.rNote = clamp(Math.round(+q.rNote || 40), 12, 96);
/*}F*//*F{*//*GS*/    d('rGhost', 0, 0, 1); d('rGhLvl', 0.25, 0, 1); d('rGhFeel', 0, -40, 40); q.rGhDiv = [2, 3, 4, 6, 8].indexOf(+q.rGhDiv) >= 0 ? +q.rGhDiv : 4;
/*}F*/    { const r = DSP.RECore.parseRhythm(q.rText, q.rMode, q.rDiv); Object.assign(q, { rPos: r.pos, rMs: r.ms, rVel: r.vel, rZone: r.zone, rKind: r.kind, rCycle: r.cycle }); }
/*}F*/ if (DSP.RECore.LOWS.indexOf(q.low) < 0) q.low = 'off'; d('lowAmt', 0.5, 0, 1); d('skin', 0.5, 0, 1); d('presence', 0.5, 0, 1); d('warmth', 0, 0, 1); d('tail', 0.5, 0, 1);
/*}F*//*F{*//*EQ*/    { const e = {}; if (q.enh && typeof q.enh === 'object') Object.keys(q.enh).forEach((i) => { const x = q.enh[i]; if (!INST[i] || !x || typeof x !== 'object') return; const c = (k, lo, hi, d0) => clamp(Number.isFinite(+x[k]) ? +x[k] : d0, lo, hi);
      e[i] = { low: DSP.RECore.LOWS.indexOf(x.low) >= 0 ? x.low : 'off', lowAmt: c('lowAmt', 0, 1, 0.5), skin: c('skin', 0, 1, 0.5), presence: c('presence', 0, 1, 0.5), warmth: c('warmth', 0, 1, 0), tail: c('tail', 0, 1, 0.5) }; }); q.enh = e; }
/*}F*/    q.octave = clamp(Math.round(+q.octave || 0), -3, 2);
    q.level = clamp(+q.level || 0, 0, 1.5); q.voices = clamp(Math.round(+q.voices || 6), 1, 8);
    if (DSP.HOLDS.indexOf(q.hold) < 0) q.hold = 'auto'; q.repeat = q.repeat !== false;
    q.gesture = DSP.EXCITES.indexOf(q.excite);
    return q;
  };

  // ---- audio
  let node = null, out = null, ctxRef = null, dest = null, starting = null, bridge = null, lastObj = null, presetOn = false;
  const recent = new Map();   // note -> { id, t } : A+B sends each key twice (one per layer); the instrument plays it once
  const alias = new Map();    // the second layer's id -> the id that plays
/*F{*//*EQ*/  const ENH_KEYS = ['low', 'lowAmt', 'skin', 'presence', 'warmth', 'tail'], ENH_FLAT = { low: 'off', lowAmt: 0.5, skin: 0.5, presence: 0.5, warmth: 0, tail: 0.5 };
/*}F*/  const PKEYS = ['inst', 'excite', 'mallet', 'force', 'rate', 'octave', 'size', 'material', 'decay', 'position', 'damp', 'beat', 'water', 'level', 'voices', 'hold', 'cutoff', 'reso', 'holdT', 'repeatT', 'pressDepth', 'bendDepth'];
/*F{*//*BA*/
  PKEYS.push('air', 'overblow', 'vibrato', 'vowel', 'growl', 'snap', 'tonic');
/*}F*//*F{*//*BM*/
  PKEYS.push('mouth', 'human', 'bpm', 'mPos', 'mDur', 'mCode', 'mVel', 'mGl', 'mVox', 'mBend', 'mCycle');
/*}F*//*F{*//*DV*/
  PKEYS.push('heat', 'wet', 'hide', 'fur', 'back', 'low', 'lowAmt', 'skin', 'presence', 'warmth', 'tail', 'drone1', 'drone2', 'droneLvl');
/*F{*//*RY*/
  PKEYS.push('rhythm', 'rHuman', 'rAccel', 'rTimer', 'rCall', 'rPos', 'rMs', 'rVel', 'rZone', 'rKind', 'rCycle');/*F{*//*GS*/ PKEYS.push('rGhost', 'rGhLvl', 'rGhFeel', 'rGhDiv');/*}F*//*F{*//*Q9*/ PKEYS.push('rSeq', 'rNote', 'rLowC');/*}F*/
/*}F*//*}F*/  const params = () => { const p = {}; PKEYS.forEach((k) => { p[k] = S[k]; }); p.repeat = S.repeat ? 1 : 0; return p; };
  // what the player is doing now (the page's PLAYING strip): pressure (mod wheel / aftertouch), bend, the last key's velocity and when it went down
  const live = { wheel: 0, touch: 0, bend: 0, vel: 0, down: 0, note: -1 };
  const press = () => Math.max(live.wheel, live.touch/*F{*//*BA*/, live.breath || 0/*}F*/);
  function sendExpr(m) { if (node && ctxRef) post(Object.assign({ type: 'expr', time: ctxRef.currentTime }, m)); }
  // channel pressure and poly aftertouch straight from MIDI inputs (only once the page already has MIDI: never asks for it)
  let midiHooked = false;
  function hookAftertouch() {
    if (midiHooked || window.MosaicPlugin || !navigator.requestMIDIAccess || !navigator.permissions) return; midiHooked = true;
    navigator.permissions.query({ name: 'midi' }).then((st) => {
      if (st.state !== 'granted') { midiHooked = false; return; }
      return navigator.requestMIDIAccess().then((acc) => {
        const on = (inp) => { if (inp.__reAT) return; inp.__reAT = true; inp.addEventListener('midimessage', (e) => {
          const d = e.data, k = d[0] & 0xf0, v = k === 0xd0 ? d[1] : k === 0xa0 ? d[2] : -1;/*F{*//*BA*/
          if (k === 0xb0 && d[1] === 2) { live.breath = d[2] / 127; sendExpr({ press: press() }); }   // CC2: a breath controller
         /*}F*/
          if (v >= 0) { live.touch = v / 127; sendExpr({ press: press() }); } }); };
        acc.inputs.forEach(on); acc.onstatechange = (ev) => { if (ev.port && ev.port.type === 'input') on(ev.port); };
      });
    }).catch(() => { midiHooked = false; });
  }
  function post(m) { if (node) node.port.postMessage(m); }
  function route(engine) {
    if (!node) return;
    const d = S.bus ? engine.gate : engine.master;
    if (d && d !== dest) { try { out.disconnect(); } catch (e) { /* not connected */ } out.connect(d); dest = d;/*F{*//*OR*/ if (window.MosaicORB) window.MosaicORB.tap('e', out, d);/*}F*/ }
  }
  function ensureNode(engine) {
    if (window.MosaicPlugin) return null;   // in the plugin the C++ engine plays (its bridge sends elementsLab)
    const ctx = engine && engine.ctx; if (!ctx || !ctx.audioWorklet) return null;
    if (node && ctxRef === ctx) { route(engine); return Promise.resolve(); }
    if (starting) return starting;
    // a blob: URL first, then a data: URL (some pages and file previews block blob: modules), as FORMULA does
    const url = URL.createObjectURL(new Blob([window.__RE_DSP_SRC], { type: 'application/javascript' }));
    const data = 'data:application/javascript;base64,' + btoa(unescape(encodeURIComponent(window.__RE_DSP_SRC)));
    starting = ctx.audioWorklet.addModule(url).catch(() => ctx.audioWorklet.addModule(data)).then(() => {
      node = new AudioWorkletNode(ctx, 'resonant-elements', { numberOfInputs: 0, numberOfOutputs: 1, outputChannelCount: [2] });
      out = ctx.createGain(); out.gain.value = S.on ? 1 : 0; node.connect(out); ctxRef = ctx; dest = null;
      route(engine); post({ type: 'params', p: params() }); post({ type: 'expr', press: press(), bend: live.bend, time: 0 }); hookAftertouch();
    }).catch((e) => console.error('Resonant Elements: audio failed to start', e)).finally(() => { starting = null; URL.revokeObjectURL(url); });
    return starting;
  }
  function follows(layer) { return S.follow === 'AB' || S.follow === layer; }

  const E = {
    S, SPACES, ORDER, ABOUT, DEF, INSTRUMENTS: INST,
    replaces: () => !!(S.on && S.mode === 'solo'),
    attach(b) { bridge = b; E.bridge = b; },
    noteOn(engine, id, note, vel, opts) {
      if (!S.on || id === 'boot' || !follows(opts.layer || 'A')) return;
      const t = opts.time || (engine.ctx ? engine.ctx.currentTime : 0);
      const r = recent.get(note);
      if (r && Math.abs(r.t - t) < 0.004 && r.id !== id) { alias.set(id, r.id); return; }   // the other layer's copy of the same key
      recent.set(note, { id, t }); live.vel = vel; live.note = note; live.id = id; live.down = performance.now();
      if (!node) { const p = ensureNode(engine); if (p) p.then(() => post({ type: 'on', id, note, vel, time: 0 })); return; }
      post({ type: 'on', id, note, vel, time: t });
    },
    noteOff(engine, id, time) {
      if (id === live.id) live.down = 0;
      if (alias.has(id)) { alias.delete(id); return; }
      if (node) post({ type: 'off', id, time: time || (engine.ctx ? engine.ctx.currentTime : 0) });
    },
    sustain(on) { post({ type: 'sustain', on: !!on, time: 0 }); },
    // the mod wheel and pitch bend (Mosaic's own wheels and MIDI): pressure and POSITION for Elements
    mod(v) { live.wheel = clamp(+v || 0, 0, 1); sendExpr({ press: press() }); },
    bend(v) { live.bend = clamp(+v || 0, -1, 1); sendExpr({ bend: live.bend }); },
    live, press,
/*F{*//*BA*/
    isBreath: (k) => BA.has(k), BREATH_GESTURES: ['blow', 'swell', 'sigh', 'pulse', 'cascade'],
/*}F*//*F{*//*BM*/
    PHRASES, parsePhrase: DSP.RECore.parsePhrase, BP: DSP.RECore.BP,
    // every SEQ step (the hooks see its gate): at a downbeat, the engine learns which beat it is, at that sample
    seqStep(engine, time) {
      if (!S.on || !S.mouth/*F{*//*RY*/ && !S.rhythm/*}F*/ || !node || time === undefined) return;
      const a = engine.l8anchor; if (!(a > 0)) return;
      const beat = (time - a) * (S.bpm || 120) / 60, r = Math.round(beat);
      if (r >= 0 && Math.abs(beat - r) < 0.02) { post({ type: 'sync', beat: r, time }); E.syncAt = performance.now(); E.syncBeat = r; E.syncTime = time; }
    },
/*}F*/    // the gesture a held key turns into now (the page shows it)
    holdGesture() { return S.hold === 'auto' ? DSP.HOLD_AUTO[S.inst] : S.hold; },
    panic() { recent.clear(); alias.clear(); post({ type: 'panic' }); },
    // every state Mosaic sends its engine passes here first (see the hooks script)
    applyState(engine, st) {
      if (!st) return;
      const fresh = st !== lastObj; lastObj = st;
      const lab = st.elementsLab && typeof st.elementsLab === 'object' ? st.elementsLab : null;
      const wasOn = S.on;
      if (lab) {
        if (!fresh) {   // a change made on the page
/*F{*//*EQ*/          // ENHANCE is a channel strip per instrument: the one leaving keeps its dials, the one arriving gets its own back (flat the first time).
          // A dial this same write moved (a preset, an ORB corner) wins over the stored strip.
          if (lab.inst !== S.inst && INST[lab.inst]) { const enh = Object.assign({}, S.enh || {}); enh[S.inst] = ENH_KEYS.reduce((o, k) => (o[k] = S[k], o), {});
            const want = enh[lab.inst] || ENH_FLAT; ENH_KEYS.forEach((k) => { if (lab[k] === S[k] || lab[k] === undefined) lab[k] = want[k]; }); lab.enh = enh; }
/*}F*/          if (lab.inst !== S.inst && INST[lab.inst]) { Object.assign(lab, INST[lab.inst].defaults, { mallet: 'auto', octave: 0 }); if (bridge) setTimeout(() => bridge.paint(), 0); }
          if (lab.space !== S.space && SPACES[lab.space] && bridge) { const sp = lab.space; setTimeout(() => bridge.setFx(/*F{*//*DV*/roomShape(/*}F*/SPACES[sp].fx/*F{*//*DV*/, lab)/*}F*/), 0); }/*F{*//*DV*/
          else if (RS_KEYS.some((k) => lab[k] !== S[k]) && SPACES[lab.space] && bridge) { const sp = lab.space; setTimeout(() => bridge.setFx(roomShape(SPACES[sp].fx, lab)), 0); }/*}F*/
          if (lab.on && !wasOn) presetOn = false;
        }
        // the SEQ SCENE lane (0..5): the SCENES view morphs there (in its MORPH time)
        if (!fresh && lab.sceneN !== undefined && lab.sceneN !== S.sceneN && E.onScene) { const i = Math.round(+lab.sceneN); setTimeout(() => E.onScene(i), 0); }
        // CHOKE from the PADS view: a counter, so the plugin (which reads this state) chokes too
        if (!fresh && lab.choke !== undefined && lab.choke !== S.choke && node) post({ type: 'choke' });
/*F{*//*BA*/
        // a loaded preset or project: its excite is the truth, its gesture follows (presets carry DEF's stale gesture 0, which read as a lane move to STRIKE)
        if (fresh && DSP.EXCITES.indexOf(lab.excite) >= 0) lab.gesture = DSP.EXCITES.indexOf(lab.excite);
/*}F*/        // the SEQ gesture lane writes gesture (0..5), the page writes excite: whichever changed wins
        const g = Math.round(+lab.gesture);
        if (lab.gesture !== undefined && g !== S.gesture && DSP.EXCITES[g] && lab.excite === S.excite) lab.excite = DSP.EXCITES[g];
/*F{*//*RY*/        // the SEQ RHYTHM lane (0 .. the library's last): a step that moves it switches the rhythm (the menu writes the name too, so it wins then)
        if (!fresh && lab.rSel !== undefined && Math.round(+lab.rSel) !== Math.round(+S.rSel || 0) && lab.rName === S.rName) { const f = DSP.RECore.RHYTHMS[Math.round(+lab.rSel)]; if (f) Object.assign(lab, { rName: f[0], rText: f[1], rMode: f[2], rDiv: f[3] }); }
/*}F*/        Object.assign(S, sane(lab)); lab.gesture = S.gesture;
/*F{*//*BM*/        if (lab.mText !== undefined || lab.mouth) ['mPos', 'mDur', 'mCode', 'mVel', 'mGl', 'mVox', 'mBend', 'mCycle'].forEach((k) => { lab[k] = S[k]; });   // the read phrase travels with the patch (the plugin plays it)
/*}F*//*F{*//*RY*/        if (lab.rText !== undefined || lab.rhythm) ['rPos', 'rMs', 'rVel', 'rZone', 'rKind', 'rCycle'].forEach((k) => { lab[k] = S[k]; });   // the read rhythm travels with the patch (the plugin plays it)
/*}F*/        if (fresh) presetOn = S.on;
      } else if (fresh && presetOn) { S.on = false; presetOn = false; }
      else if (fresh && S.on) st.elementsLab = clone(S);   // on by hand, kept: this patch (and a project or preset saved from it) carries it
/*F{*//*BM*/
      S.bpm = Math.max(20, Math.min(400, +(st.seq && st.seq.bpm) || 120));   // the phrases run at the SEQ's tempo
/*}F*/      if (S.on) ensureNode(engine);
      if (node) {
        route(engine); post({ type: 'params', p: params() });
        const now = ctxRef.currentTime;
        if (S.on !== wasOn) { out.gain.cancelScheduledValues(now); out.gain.setTargetAtTime(S.on ? 1 : 0, now, 0.02); if (!S.on) setTimeout(() => { if (!S.on) post({ type: 'panic' }); }, 200); }
      }
      if (S.on !== wasOn) E.paintRows();
    },
    // the ENGINES row (WAVE / FORMULA pages and this page): an ELEMENTS button beside MOSAIC, WT and FORMULA
    paintRows() {
/*F{*//*BM*/      { const tb = document.querySelector('.tabs [data-page="elements"]'); if (tb) tb.classList.toggle('re-live', !!S.on); }   // the RESONANT tab's on-light, as WAVE's and FORMULA's
/*}F*/      for (const r of document.querySelectorAll('.eng-row')) {
        let b = r.querySelector('[data-re]');
        if (!b) {
          b = document.createElement('button'); b.type = 'button'; b.dataset.re = '1'; b.textContent = 'ELEMENTS'; b.title = 'Resonant Elements: on / off';
          b.addEventListener('click', (e) => { e.stopPropagation(); if (bridge) bridge.write(Object.assign(clone(S), { on: !S.on })); });
          r.appendChild(b);
        }
        b.classList.toggle('on', !!S.on);
        const m = r.querySelector('[data-e="m"]');
        if (m) { const solo = E.replaces(); m.style.textDecoration = ''; m.style.opacity = solo ? '.45' : '';
          if (solo) { if (!m.dataset.reTitle) m.dataset.reTitle = m.title || ' '; m.title = 'Mosaic is silent while ELEMENTS plays SOLO (BLEND on the RESONANT page plays both)'; }
          else if (m.dataset.reTitle) { m.title = m.dataset.reTitle.trim(); delete m.dataset.reTitle; } }
      }
    }
  };
  setInterval(() => { try { E.paintRows(); } catch (e) { /* the rows are not built yet */ } }, 400);
  window.MosaicElements = E;
})();
