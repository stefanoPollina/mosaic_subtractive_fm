"""Trial 89 = trial 88 + (tag D4): the didgeridoo presets rebuilt as played phrases (stage 4).
Same ten names, new contents, plus four partners. What changed in every one:
- PHRASES written as a player plays: two bars, not one, with an A and a B half; mostly ghosted strokes with a few
  accents; one circular breath per two bars where the phrase leaves room; toots only on accent steps; the voice (CAPS)
  kept for the moments that need it.
- NEVER STATIC: step lanes play the chamber under the phrase, on odd lengths so no two passes line up: a smoothed random
  lane (7 steps) on the tongue, another (11 steps) on air and the mouth's brightness, a 5-step ENV lane of breath swells
  on force, and a free slow lane (not tied to the bar) on lip tension: pitch drifts only a few cents.
- THE PLAYER: HUMANIZE higher (push and pull, alternating accents), FLARE so toots land near a tenth, a touch of GLUE,
  each preset its own lip TENSION, CHEEK and VOICE interval, and shorter rooms for the articulated ones.
- TONGUE now also moves the phrase's vowels on the two-formant mouth (it moved only the VOWEL dial's before), so the
  tongue lanes reach the phrase presets.
- PARTNERS: Arnhem Gallop, Psy-Trance Engine and Didj-Speak Groove get a HYBRID version (a pulse-gate lane with ENV-shaped
  pulses, the mouth following the pulses, an echo on the hits), and Didj-Speak Groove a CHAMBER version on the TRACT mouth.
Removing the D4 blocks gives trial 88 byte for byte (checked).
"""
import pathlib, sys, json
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-88.html').read_text(encoding='utf-8')
orig = src
TAG = 'D4'
def strip(t):
    out, i, mk = [], 0, '/*F{*//*' + TAG + '*/'
    while True:
        j = t.find(mk, i)
        if j < 0: out.append(t[i:]); break
        out.append(t[i:j]); k = t.find('/*}F*/', j)
        if k < 0: sys.exit('unclosed block')
        i = k + 6
    return ''.join(out)
def at(anchor, add, cut=None):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    i = src.find(anchor) + (len(anchor) if cut is None else cut)
    src = src[:i] + add + src[i:]
B = lambda body: '/*F{*//*' + TAG + '*/' + body + '/*}F*/'

# 1. engine: TONGUE on the phrase's vowels (two-formant mouth), inside the lanes and macros so they reach it
CORE = r"""
  /* TONGUE ON THE PHRASE (trial 89): the tongue moves the phrase's upper formant too (the two-formant mouth). */
  {
    const R0 = RECore.prototype, ctl = R0.baControl;
    R0.baControl = function (v, I) {
      ctl.call(this, v, I);
      const P = this.p, A = I.ba, sr = this.sr;
      if (!A.mouth || v.wgOn || P.tongue === undefined || P.tongue === 0.5 || !(P.mouth && this.mN > 0)) return;
      const t = v.pT || 0, hq = (v.pFl & 8) && t < v.pDur, F2 = (v.f2c + (hq ? 400 * (1 - baExp(-t / 0.04)) : 0)) * baExp2((P.tongue - 0.5) * 1.2);
      const g2 = baTan(BA_PI * (F2 < 0.45 * sr ? F2 : 0.45 * sr) / sr), k2 = hq ? 1 / 12 : 1 / 8;
      v.fB1 = 1 / (1 + g2 * (g2 + k2)); v.fB2 = g2 * v.fB1; v.fB3 = g2 * v.fB2;
    };
  }
"""
at("/*F{*//*EL*/\n  /* LANES PLAY ELEMENTS (trial 87)", B(CORE), cut=0)

# 2. the presets
PRESETS = r"""
...(() => {
  /* THE DIDGERIDOO, PLAYED (trial 89): the ten didj presets rebuilt as players, and four partners. Lanes on odd lengths keep the
     chamber moving under the phrase; nothing loops identically. */
  const E = window.MosaicElements; if (!E || !E.PHRASES || typeof lfoDefault !== 'function') return [];
  const R = (d, a) => ({ d, a, t: 'own' });
  const routes = (...r) => Array.from({ length: LFO_ROUTES }, (_, i) => r[i] || R('off', 0));
  const rnd = (n, slew, div) => lfoDefault({ seq: { on: true, div: div || '1/8', length: n, bi: false, slew, pattern: '', steps: Array.from({ length: 64 }, () => ({ m: 'rand', v: 1 })) } });
  const envL = (vals, div, ea, ed) => lfoDefault({ seq: { on: true, div, length: vals.length, bi: false, slew: 0, pattern: '', ea, ed, steps: Array.from({ length: 64 }, (_, k) => ({ m: 'env', v: vals[k % vals.length] })) } });
  // the chamber under the phrase: tongue (7), air + brightness (11), breath swells (5, ENV), lip tension (free, slow)
  const lanes = (s, o) => {
    const L7 = rnd(7, 0.35); L7.routes = routes(R('elTongue', o.tongue == null ? 0.3 : o.tongue));
    const L11 = rnd(11, 0.45, '1/4'); L11.routes = routes(R('elAir', o.air == null ? 0.22 : o.air), R('elVowel', o.vowel == null ? 0.12 : o.vowel));
    const L5 = envL(o.swell || [1, 0.45, 0.75, 0.3, 0.6], '1/2', 0.12, 1.4); L5.routes = routes(R('elForce', o.force == null ? 0.12 : o.force));
    const LT = lfoDefault({ wave: 'sine', rate: o.drift || 0.071 }); LT.routes = routes(R('elTension', 0.1));
    s.lfo[4] = L5; s.lfo[5] = LT; s.lfo[6] = L7; s.lfo[7] = L11;
  };
  // the pulse gate (HYBRID): ENV-shaped pulses, the mouth following, an echo on the hits
  const gateL = (s, vals, div, depth) => { const G = envL(vals, div || '1/16', 0.004, 0.16); G.routes = routes(R('elGate', depth || 0.7), R('fxecho', 0.22)); s.lfo[3] = G; };
  const lab = (inst, o) => Object.assign(JSON.parse(JSON.stringify(E.DEF)), E.INSTRUMENTS[inst].defaults, { inst, mallet: 'auto', level: 0.75, on: true }, o);
  const centre = (o, k, d, a) => { o[k] = Math.max(0, Math.min(1, (o[k] == null ? d : o[k]) - a / 2)); };   // a lane adds 0..a: start half of it lower
  const P = (name, o, space, lo, extra) => preset(name, (s) => {
    s.category = 'Elements';
    const ph = o.text ? { mouth: true, mName: o.mName || name.replace('Didgeridoo — ', ''), mText: o.text, mMode: o.mode || 'beats', mDiv: o.div || 3 } : {};
    const L = lab('didgeridoo', Object.assign({ excite: 'blow', force: 0.58, human: 0.6, flare: 0.65, glue: 0.22, space }, o.lab, ph));
    lo = lo || {}; centre(L, 'tongue', 0.5, lo.tongue == null ? 0.3 : lo.tongue); centre(L, 'air', 0.5, lo.air == null ? 0.22 : lo.air); centre(L, 'force', 0.58, lo.force == null ? 0.12 : lo.force);
    if (!o.text) centre(L, 'vowel', 0.35, lo.vowel == null ? 0.12 : lo.vowel);
    L.tension = (L.tension == null ? 0.5 : L.tension) - 0.05;
    if (!o.text) L.level = 0.85;
    L.gesture = window.ResonantElementsDSP.EXCITES.indexOf(L.excite);
    s.elementsLab = L; Object.assign(s.fx, E.SPACES[space].fx);
    lanes(s, lo); if (extra) extra(s);
  });
  const N = {}, X = [];
  const add = (p) => { N[p.name] = p; };
  // ---- the phrase players
  add(P('Didgeridoo — Didj-Speak Groove', { text: 'Tuh - duh - kuh | Wah - duh - guh | Tuh - kuh - woo | dah(70%) - . - guh | Tuh - duh - kuh | Wee - duh - guh | Tuh - Tah! - duh | woo - rr - Goh*', div: 3,
    lab: { human: 0.62, tension: 0.52, cheek: 0.55 } }, 'room'));
  add(P('Didgeridoo — Arnhem Gallop', { text: 'Dith - dhu - Boh | dith - dhu - Wah | Dith - dhu - Bee | dith - dhu(70%) - . | Dith - dhu - Boh | dith - dhu - Wah | Dith - dhu - Tah! | rr - wah - Buh*', div: 3,
    lab: { human: 0.55, tension: 0.56, force: 0.6 } }, 'open', { tongue: 0.26 }));
  add(P('Didgeridoo — Subterranean Dub', { text: 'Woo ~~~ wah | Duh - . - guh | Wee ~~~ yoh | rr - . - Buh | Woo ~~~ oh | Duh - kuh - . | Wah ~~~ ee | RRR - . - Boh*', div: 3,
    lab: { octave: -1, human: 0.5, tension: 0.46, glue: 0.3, vInt: 1 } }, 'stonecave', { swell: [1, 0.35, 0.8, 0.5, 0.25] }));
  add(P('Didgeridoo — Meditative Drone', { text: 'Woo ~~~ oh | Wah ~~~ eh | Woh ~~~ oo | rr ~~~ uh | Wee ~~~ ah | Woh ~~~ oh | Wah ~~~ ee | Woo ~~~ Goh*', div: 3,
    lab: { excite: 'swell', rate: 0.3, force: 0.52, human: 0.7, tension: 0.48, flare: 0.5, cheek: 0.6 } }, 'kiva', { tongue: 0.36, air: 0.26, drift: 0.053 }));
  add(P('Didgeridoo — Psy-Trance Engine', { text: 'Duh - kuh - tuh - kuh | Bah - kuh - tuh - wee | duh - kuh - tuh - kuh | Bah - kuh(45%) - Tah! - guh | Duh - kuh - tuh - kuh | Bah - kuh - tuh - woo | duh - kuh - tuh - kuh | Bah - rr - tuh - Guh*', div: 4,
    lab: { force: 0.62, human: 0.4, tension: 0.55, glue: 0.28 } }, 'room', { tongue: 0.22, swell: [1, 0.6, 0.85, 0.5, 0.7] }));
  add(P('Didgeridoo — Tabla Rupak', { text: 'Tuh - kuh - Wee | Duh - Bah | Duh - kah | Tuh - kuh - Woo | Duh - Bah | Tah! - Goh*', mName: 'Tabla Rupak 7/8 (two cycles)', mode: 'steps', div: 2,
    lab: { human: 0.55, tension: 0.53 } }, 'temple'));
  add(P('Didgeridoo — Throat-Singing Drone', { text: 'WOO(root) ~~~ woo | WOO(+5th) ~~~ wah | WOO(+4th) ~~~ oh | WAH(+m7) ~~~ ee | WOO(root) ~~~ oo | WOO(+8ve) ~~~ wee | WAH(+5th) ~~~ oh | rr ~~~ Goh*(root)', div: 3,
    lab: { force: 0.55, human: 0.55, tension: 0.47, glue: 0.3, cheek: 0.6 } }, 'cave', { air: 0.18 }));
  // ---- the drones: no phrase, the chamber lanes are the playing
  add(P('Didgeridoo — Circular Drone', { lab: { excite: 'pulse', rate: 0.35, force: 0.56, vowel: 0.4, human: 0.4, cheek: 0.65 } }, 'kiva', { tongue: 0.4, vowel: 0.3, air: 0.25 }));
  add(P('Didgeridoo — Growl & Wah', { lab: { force: 0.6, vowel: 0.62, growl: 0.4, vInt: 2, tension: 0.52 } }, 'open', { tongue: 0.45, vowel: 0.45 },
    (s) => { const G = lfoDefault({ seq: { on: true, div: '1/8', length: 9, bi: false, slew: 0.5, pattern: '', steps: Array.from({ length: 64 }, (_, k) => ({ m: 'step', v: [0.9, 0.2, 0.5, 0, 0.7, 0.1, 0.3, 0, 0.6][k % 9] })) } }); G.routes = routes(R('elGrowl', 0.35)); s.lfo[3] = G; }));
  add(P('Didgeridoo — Dreamtime', { lab: { excite: 'swell', rate: 0.25, force: 0.52, vowel: 0.2, octave: -1, human: 0.4, flare: 0.5, glue: 0.3 } }, 'stonecave', { tongue: 0.34, vowel: 0.34, swell: [1, 0.3, 0.6, 0.2, 0.8], drift: 0.047 }));
  // ---- partners
  const hy = (name, base, vals, div, depth, mouth) => { const p = JSON.parse(JSON.stringify(N[base])); p.name = name;
    gateL(p, vals, div, depth); p.elementsLab.pgMouth = mouth == null ? 0.6 : mouth; p.elementsLab.pgFeel = 0.4; p.elementsLab.level = Math.min(1.5, (p.elementsLab.level || 0.75) * (depth >= 0.75 ? 2 : 1.6));   /* the gate takes energy out: level back up */ p.elementsLab.space = 'room'; Object.assign(p.fx, E.SPACES.room.fx); X.push(p); };
  hy('Didgeridoo — Arnhem Gallop (Hybrid)', 'Didgeridoo — Arnhem Gallop', [1, 0.55, 0.8, 1, 0.5, 0.85], '1/12', 0.65);
  hy('Didgeridoo — Psy-Trance Engine (Hybrid)', 'Didgeridoo — Psy-Trance Engine', [1, 0.4, 0.7, 0.45, 1, 0.4, 0.85, 0.5, 1, 0.45, 0.7, 0.4, 1, 0.6, 0.9, 0.35], '1/16', 0.75, 0.7);
  hy('Didgeridoo — Didj-Speak Groove (Hybrid)', 'Didgeridoo — Didj-Speak Groove', [1, 0.6, 0.8, 0.5, 1, 0.7, 0.9, 0.45, 1, 0.55, 0.85, 0.6, 1, 0.5, 0.75], '1/16', 0.55);
  { const p = JSON.parse(JSON.stringify(N['Didgeridoo — Didj-Speak Groove'])); p.name = 'Didgeridoo — Didj-Speak Groove (Chamber)';
    Object.assign(p.elementsLab, { tract: true, glottis: 0.6, cheek: 0.6 }); X.push(p); }
  window.__D4N = N; window.__D4X = X;
  return [];
})(),
"""
at("/*}F*//*F{*//*BA*/,\n...(() => {\n  /* BREATH & AIR presets (category Elements)", B(PRESETS.rstrip(',\n').lstrip('\n') + ","), cut=len("/*}F*//*F{*//*BA*/,\n"))
D4 = lambda: None
for name in ['Circular Drone', 'Growl & Wah', 'Dreamtime', 'Didj-Speak Groove', 'Arnhem Gallop', 'Subterranean Dub', 'Meditative Drone', 'Psy-Trance Engine', 'Tabla Rupak', 'Throat-Singing Drone']:
    a = f"    P('Didgeridoo — {name}',"
    if src.count(a) != 1: sys.exit('preset line ' + name)
    i = src.find(a); j = src.find('\n', i); line = src[i:j]
    end = line.rstrip(',')
    k = i + len(end)
    src = src[:k] + B(")") + src[k:]
    src = src[:i + 4] + B("(window.__D4N && window.__D4N['Didgeridoo — " + name + "']) || (") + src[i + 4:]
at("    P('Conch — Pumping Call', 'conch', 'Trance Pump', { excite: 'blow', force: 0.6, human: 0.3 }, 'open')", B(",\n    ...(window.__D4X || [])"))

if strip(src) != orig: sys.exit('CHECK FAILED: trial 89 without its D4 blocks differs from trial 88')
out = D / 'mosaic-formula-trial-89.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'D4 blocks; without them: identical to trial 88')
