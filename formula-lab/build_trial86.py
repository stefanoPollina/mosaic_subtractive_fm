"""Trial 86 = trial 85 + (tag C2): the chamber, finished as a player's set of controls. Every new control is neutral at
its default, so presets sound as in trial 85 until a dial moves.
- TENSION (lip instruments): the lips' own resonance, tighter or looser (about ±1 semitone of lip tuning; the drone pulls up to ~20 cents).
- TONGUE: tongue height inside the mouth, low (darker vowels) to high (brighter): moves the vowel's second formant.
  Works on the two-formant mouth and on the TRACT tube.
- GLOTTIS (TRACT): the back of the throat, open and breathy (reflection 0.3) to pinched (0.95: the whisper posture that
  sharpens the formants). Centre = trial 85 (0.8).
- CHEEK (TRACT): how hard the cheeks squeeze the front of the mouth on the circular breath. Centre = trial 85 (40 %).
- FLARE (lip instruments): the irregular, flaring bore: the first toot falls from a clean twelfth (3x) towards a tenth
  (2.6x), as in a real didgeridoo. 0 = trial 85.
- GLUE: light saturation on Elements' breath instruments (a rounded soft clip), mixed in. 0 = off.
- VOICE (select): the interval sung into the horn for GROWL and the voice syllables: FIFTH (trial 85), OCTAVE, TENTH
  (a major tenth: the raspy sub-octave of the sum and difference tones) or TWELFTH.
All are automation destinations (SEQ lanes). Removing the C2 blocks gives trial 85 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-85.html').read_text(encoding='utf-8')
orig = src
TAG = 'C2'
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
KEYS = [('tension', 0.5), ('tongue', 0.5), ('glottis', 0.5), ('cheek', 0.5), ('flare', 0), ('glue', 0)]

# 1. engine: the parameters (after the breath parameters are read)
at("    q.tonic = clamp(Math.round(num(p.tonic, q.tonic)), -1, 11);\n", B("""
    for (const [k, d0] of [""" + ', '.join(f"['{k}', {d}]" for k, d in KEYS) + """]) { if (q[k] === undefined) q[k] = d0; q[k] = clamp(num(p[k], q[k]), 0, 1); }
    if (q.vInt === undefined) q.vInt = 0; q.vInt = clamp(Math.round(num(p.vInt, q.vInt)), 0, 3);
"""))
# 2. engine: the controls applied every 32 samples, after everything else has set the voice up (the chamber's wrapper is the last)
at("      v.wgRg = hq ? 0.95 : 0.8; v.wgGc", B("""const gq = P.glottis === undefined ? 0.5 : P.glottis; v.wgRg = hq ? 0.95 : gq < 0.5 ? 0.3 + gq : 0.8 + 0.3 * (gq - 0.5); if (hq && gq > 0.5) v.wgRg = 0.95 + 0.08 * (gq - 0.5);
      """), cut=len("      v.wgRg = hq ? 0.95 : 0.8;"))
at("      if (sq > 0 && pos >= 6) a *= 1 - sq;\n", "", None)  # anchor check only (cheek below scales sq where it is made)
at("if (t >= s0) sq = 0.4 * baExp(-(t - s0) / 0.1); }", B(" if (P.cheek !== undefined) sq *= 2 * P.cheek;"))
at("      let ws = 0; const W = v.wgW;\n", B("      if (P.tongue !== undefined && P.tongue !== 0.5) F2 *= baExp2((P.tongue - 0.5) * 1.2);\n"), cut=0)
CTL = """
  /* THE CHAMBER, the player's controls (trial 86): TENSION, TONGUE (two-formant mouth), FLARE, VOICE; GLUE is in the render. */
  {
    const R0 = RECore.prototype, ctl = R0.baControl, C2_VI = [1.5, 2, 2.52, 3];
    R0.baControl = function (v, I) {
      ctl.call(this, v, I);
      const P = this.p, A = I.ba, sr = this.sr;
      if (A.kind !== 'lip' || P.tension === undefined) return;
      const r = v.reg > 0 ? v.reg : 1, f1 = v.fs / (2 * r - 1);
      let fsd = v.fs, re = false;
      if (P.flare > 0 && r >= 2) { fsd = f1 * (1 + (2 * r - 2) * (1 - 0.2 * P.flare)); re = true; }   // the flaring bore pulls the toots flat (3x towards 2.6x)
      if (re) {
        v.fs = fsd; v.Ts = sr / fsd;
        const gk = baTan(BA_PI * (fsd < 0.45 * sr ? fsd : 0.45 * sr) / sr); v.ta1 = 1 / (1 + gk * (gk + 0.2)); v.ta2 = gk * v.ta1; v.ta3 = gk * v.ta2;
      }
      if (re || P.tension !== 0.5) {   // the lips' resonance: as the core sets it, then tighter or looser
        const fl = fsd * A.lipR * baExp2((P.position - 0.5) * 0.4) * baExp2((P.tension - 0.5) * 0.12), wl = BA_TAU * fl / sr, Rl = baExp(-BA_PI * fl / (A.Q * sr));
        v.b1 = 2 * Rl * baCos(wl); v.b2 = Rl * Rl; v.gk = (1 - v.b1 + v.b2) * A.k;
      }
      if (P.vInt > 0) v.gw *= C2_VI[P.vInt] / 1.5;
      if (A.mouth && !v.wgOn && P.tongue !== 0.5 && !(P.mouth && this.mN > 0)) {   // the two-formant mouth: the tongue moves F2
        const x = P.vowel * 4, i0 = Math.floor(x) > 3 ? 3 : Math.floor(x), fr = x - i0, V0 = BA_VOWELS[i0], V1 = BA_VOWELS[i0 + 1];
        const F2 = (V0[1] + fr * (V1[1] - V0[1])) * baExp2((P.tongue - 0.5) * 1.2), g2 = baTan(BA_PI * (F2 < 0.45 * sr ? F2 : 0.45 * sr) / sr), k2 = 1 / 8;
        v.fB1 = 1 / (1 + g2 * (g2 + k2)); v.fB2 = g2 * v.fB1; v.fB3 = g2 * v.fB2;
      }
    };
  }
"""
at("/*F{*//*DV*/\n  /* DRUMS & VOICING (trial 61).", B(CTL), cut=0)
# 3. GLUE: a rounded soft clip on the voice's output, mixed in
at("      if (v.fade > 0) { v.gainNow -= v.gainNow * v.fade; y *= v.gainNow; }\n      L[off + i] += y; R[off + i] += y;\n      const ay = d < 0",
   B("      if (P.glue > 0) { const gk = 1 + 4 * P.glue, u = y * gk, s = u / (1 + (u < 0 ? -u : u)); y += P.glue * (s * 1.6 / gk - y); }\n"), cut=0)

# 4. host: defaults, the patch's own values, the keys sent to the engine, automation, dials
at("  PKEYS.push('air', 'overblow', 'vibrato', 'vowel', 'growl', 'snap', 'tonic');\n", B(" PKEYS.push(" + ', '.join(f"'{k}'" for k, _ in KEYS) + ", 'vInt');\n"))
at("  Object.assign(DEF, { air: 0.5, overblow: 0.5, vibrato: 0.2, vowel: 0.35, growl: 0, snap: false, tonic: -1 });\n",
   B(" Object.assign(DEF, { " + ', '.join(f"{k}: {d}" for k, d in KEYS) + ", vInt: 0 });\n"))
at("d('tonic', -1, -1, 11); q.tonic = Math.round(q.tonic); q.snap = !!q.snap;\n",
   B(" " + ' '.join(f"d('{k}', {d}, 0, 1);" for k, d in KEYS) + " d('vInt', 0, 0, 3); q.vInt = Math.round(q.vInt);\n"))
at("  .map(([k, label]) => ({ path: 'elementsLab.' + k, label: 'ELEMENTS ' + label, min: 0, max: 1, group: 'Elements' })));/*}F*//*F{*//*OR*/",
   B("\nAUTO_DESTS.push(...[['tension', 'TENSION'], ['tongue', 'TONGUE'], ['glottis', 'GLOTTIS'], ['cheek', 'CHEEK'], ['flare', 'FLARE'], ['glue', 'GLUE']].map(([k, label]) => ({ path: 'elementsLab.' + k, label: 'ELEMENTS ' + label, min: 0, max: 1, group: 'Elements' })));"),
   cut=len("  .map(([k, label]) => ({ path: 'elementsLab.' + k, label: 'ELEMENTS ' + label, min: 0, max: 1, group: 'Elements' })));"))
at("      growl: { label: 'GROWL', min: 0, max: 1, def: 0, format: (v) => (v < 0.02 ? 'OFF' : pct(v)), tip: 'A voice sung into the horn, a fifth above the drone.' }\n    });\n",
   B("""
    { const ctr = (v) => (Math.abs(v - 0.5) < 0.02 ? 'MID' : (v < 0.5 ? '−' : '+') + Math.round(Math.abs(v - 0.5) * 200));
      Object.assign(D, {
        tension: { label: 'TENSION', min: 0, max: 1, def: 0.5, format: ctr, tip: 'Lip tension: looser or tighter lips; the pitch and colour of the drone pull a little, as with a real player.' },
        tongue: { label: 'TONGUE', min: 0, max: 1, def: 0.5, format: ctr, tip: 'Tongue height in the mouth: low (darker) to high (brighter). Moves the vowel\\'s upper formant.' },
        glottis: { label: 'GLOTTIS', min: 0, max: 1, def: 0.5, format: ctr, tip: 'TRACT: the back of the throat. Open (breathy, soft formants) to pinched (the whisper posture: sharp, singing formants).' },
        cheek: { label: 'CHEEK', min: 0, max: 1, def: 0.5, format: pct, tip: 'TRACT: how hard the cheeks squeeze on the circular breath, so each breath changes the tone.' },
        flare: { label: 'FLARE', min: 0, max: 1, def: 0, format: (v) => (v < 0.02 ? 'STRAIGHT' : pct(v)), tip: 'The flaring, uneven bore: the first toot falls from a twelfth towards a tenth, as on a real didgeridoo.' },
        glue: { label: 'GLUE', min: 0, max: 1, def: 0, format: (v) => (v < 0.02 ? 'OFF' : pct(v)), tip: 'Light saturation that holds the breath and the voice together.' }
      }); }
"""), cut=len("      growl: { label: 'GROWL', min: 0, max: 1, def: 0, format: (v) => (v < 0.02 ? 'OFF' : pct(v)), tip: 'A voice sung into the horn, a fifth above the drone.' }\n    });\n"))
at("    brth.append(sr0);\n", B("""    const c2r = row(); c2r.append(lab('VOICE')); addSelect(c2r, { path: 'elementsLab.vInt', numeric: true, options: [[0, 'FIFTH'], [1, 'OCTAVE'], [2, 'TENTH'], [3, 'TWELFTH']] }); tip(c2r.lastElementChild, 'The interval sung into the horn (GROWL and the voice syllables). TENTH: the raspy sub-octave of the sum and difference tones.');
    brth.append(c2r); dials(brth, ['tension', 'tongue', 'glottis', 'cheek', 'flare', 'glue'], 6);
"""), cut=len("    brth.append(sr0);\n"))

if strip(src) != orig: sys.exit('CHECK FAILED: trial 86 without its C2 blocks differs from trial 85')
out = D / 'mosaic-formula-trial-86.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'C2 blocks; without them: identical to trial 85')
