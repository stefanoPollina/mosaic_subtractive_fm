"""Trial 88 = trial 87 + (tag PL): the PLAYER panel and the performance macros (stage 3, part 2).
- The BREATH panel becomes the PLAYER panel, laid out by what a player does: MACROS, BREATH & MOUTH, CHAMBER, VOICE & LIPS,
  PULSE GATE, FEEL, GLUE & SPACE. Every control stays on its own (and each is an automation destination); the macros are
  shortcuts on top, never a replacement.
- Six MACROS (centre = no change, so presets are untouched): each moves one family at once, around wherever its dials sit.
  PULSE: the pulse gate's depth (x0 .. x2). FEEL: HUMANIZE and GATE FEEL. CHAMBER: tongue and glottis (darker, open ..
  brighter, pinched) and how much the pulses move the mouth. BREATH: force and air. VOICE: growl and lip tension.
  SPACE: the room's reverb and echo (Mosaic's FX, as RESHAPE does).
Removing the PL blocks gives trial 87 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-87.html').read_text(encoding='utf-8')
orig = src
TAG = 'PL'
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
MK = ['mPulse', 'mFeel', 'mChamber', 'mBreath', 'mVoice', 'mSpace']

# 1. engine: the macros as offsets around each control tick (outside the lanes, so lanes add on top), PULSE on the gate
CORE = r"""
  /* THE MACROS (trial 88): each moves one family around where its dials sit (centre = no change). */
  {
    const R0 = RECore.prototype, sp = R0.setParams, ctl = R0.baControl, gate = R0.elGate;
    const PL_M = """ + str(MK).replace("'", "'") + r""";
    // [macro, control, reach, default]
    const PL_T = [[1, 'human', 0.8, 0.4], [1, 'pgFeel', 0.8, 0], [2, 'tongue', 0.8, 0.5], [2, 'glottis', 0.8, 0.5], [2, 'pgMouth', 0.8, 0],
      [3, 'force', 0.6, 0.5], [3, 'air', 0.8, 0.5], [4, 'growl', 1.0, 0], [4, 'tension', 0.4, 0.5]];
    const PL_S = new Float64Array(PL_T.length);
    R0.setParams = function (p) {
      sp.call(this, p);
      for (const k of PL_M) { if (this.p[k] === undefined) this.p[k] = 0.5; if (p && p[k] !== undefined) this.p[k] = clamp(num(p[k], this.p[k]), 0, 1); }
    };
    R0.baControl = function (v, I) {
      const P = this.p;
      let on = false; for (let i = 1; i < 5; i++) if (P[PL_M[i]] !== 0.5) { on = true; break; }
      if (!on) return ctl.call(this, v, I);
      for (let i = 0; i < PL_T.length; i++) { const T = PL_T[i], k = T[1], b = P[k] === undefined ? T[3] : P[k]; PL_S[i] = b; const m = P[PL_M[T[0]]]; if (m === 0.5) continue; const x = b + (m - 0.5) * T[2]; P[k] = x < 0 ? 0 : x > 1 ? 1 : x; }
      try { ctl.call(this, v, I); } finally { for (let i = 0; i < PL_T.length; i++) P[PL_T[i][1]] = PL_S[i]; }
    };
    R0.elGate = function (L, R, n, gch) {
      const m = this.p.mPulse;
      if (m !== undefined && m !== 0.5 && gch) { const k = 2 * m; for (let i = 0; i < n; i++) { const x = gch[i] * k; gch[i] = x < -1 ? -1 : x; } }
      return gate.call(this, L, R, n, gch);
    };
  }
"""
at("/*F{*//*DV*/\n  /* DRUMS & VOICING (trial 61).", B(CORE), cut=0)

# 2. host: keys, defaults, the room (SPACE), automation, dials, the PLAYER layout
at("  PKEYS.push('air', 'overblow', 'vibrato', 'vowel', 'growl', 'snap', 'tonic');\n", B(" PKEYS.push(" + ', '.join(f"'{k}'" for k in MK) + ");\n"))
at("  Object.assign(DEF, { air: 0.5, overblow: 0.5, vibrato: 0.2, vowel: 0.35, growl: 0, snap: false, tonic: -1 });\n", B(" Object.assign(DEF, { " + ', '.join(f"{k}: 0.5" for k in MK) + " });\n"))
at("d('tonic', -1, -1, 11); q.tonic = Math.round(q.tonic); q.snap = !!q.snap;\n", B(" " + ' '.join(f"d('{k}', 0.5, 0, 1);" for k in MK) + "\n"))
at("  function roomShape(fx, lab) {\n", B("    if (lab && lab.mSpace != null && +lab.mSpace !== 0.5) { const m = +lab.mSpace - 0.5, c = (v) => (v < 0 ? 0 : v > 1 ? 1 : v); lab = Object.assign({}, lab, { rsWet: c((lab.rsWet == null ? 0.5 : +lab.rsWet) + m * 0.9), rsEcho: c((lab.rsEcho == null ? 0.5 : +lab.rsEcho) + m * 0.7) }); }   // SPACE macro\n"))
at("/*F{*//*C2*/\nAUTO_DESTS.push(...[['tension', 'TENSION']", B("\nAUTO_DESTS.push(...[['mPulse', 'PULSE'], ['mFeel', 'FEEL'], ['mChamber', 'CHAMBER'], ['mBreath', 'BREATH'], ['mVoice', 'VOICE'], ['mSpace', 'SPACE']].map(([k, label]) => ({ path: 'elementsLab.' + k, label: 'ELEMENTS MACRO ' + label, min: 0, max: 1, group: 'Elements' })));"), cut=0)
at("        glue: { label: 'GLUE',", B("""        mPulse: { label: 'PULSE', min: 0, max: 1, def: 0.5, format: ctr, tip: 'MACRO: the pulse gate, from a hint of pulse to hard gating (x0 .. x2 of its lane\\'s depth).' },
        mFeel: { label: 'FEEL', min: 0, max: 1, def: 0.5, format: ctr, tip: 'MACRO: locked grid .. human. HUMANIZE and GATE FEEL together.' },
        mChamber: { label: 'CHAMBER', min: 0, max: 1, def: 0.5, format: ctr, tip: 'MACRO: the mouth. Darker and open .. brighter and pinched (TONGUE, GLOTTIS), and how much the pulses move it.' },
        mBreath: { label: 'BREATH', min: 0, max: 1, def: 0.5, format: ctr, tip: 'MACRO: the breath. FORCE and AIR together.' },
        mVoice: { label: 'VOICE', min: 0, max: 1, def: 0.5, format: ctr, tip: 'MACRO: the voice in the horn. GROWL and lip TENSION together.' },
        mSpace: { label: 'SPACE', min: 0, max: 1, def: 0.5, format: ctr, tip: 'MACRO: the room. Reverb and echo together (Mosaic\\'s FX, as RESHAPE).' },
"""), cut=0)
LAYOUT = r"""
    { // THE PLAYER PANEL (trial 88): the breath panel laid out by what a player does; every dial stays its own, macros on top
      const ph = brth.querySelector('h3'); if (ph) { ph.textContent = 'PLAYER'; ph.title = 'Everything about how it is played, by family. The MACROS move a whole family at once around where its dials sit (centre = as set); every dial below stays its own. ' + (ph.title || ''); }
      const sub = (t, hint) => { const s = el('div', 're-sub', t); if (hint) s.title = hint; return s; };
      const box = (n) => { const b = el('div', 're-dials'); b.style.setProperty('--cols', n); return b; };
      const kb = brth.querySelectorAll(':scope > .re-dials'), six = kb[1], two = kb[2], k6 = six ? [...six.children] : [];
      const mac = dials(el('div'), """ + str(MK) + r""", 6);
      const cham = box(6), voi = box(6), gl = box(6), fe = box(6);
      if (k6.length === 6) { cham.append(k6[1], k6[2], k6[3]); voi.append(k6[0], k6[4]); gl.append(k6[5]); }
      { const hk = addKnob(fe, { path: 'elementsLab.human', label: 'HUMANIZE', min: 0, max: 1, def: 0.4, format: (v) => Math.round(v * 100) + '%' }); if (hk) hk.title = 'PHRASE: each syllable a little off the grid in time and loudness.'; }
      const two2 = two ? [...two.children] : []; if (two2[1]) fe.append(two2[1]);
      const sp2 = dials(el('div'), ['rsWet', 'rsEcho'], 2); [...sp2.children].forEach((k) => gl.append(k));
      six && six.remove();
      const order = [sub('MACROS', 'Shortcuts: each moves one family; centre = no change.'), mac, sub('BREATH & MOUTH'), bDials, sr0, sub('CHAMBER', 'The mouth inside the horn (GLOTTIS and CHEEK need TRACT).'), cham,
        sub('VOICE & LIPS'), voi, c2r, sub('PULSE GATE', 'Route a step LFO (any of R1-R6) to ELEM · Pulse gate: its steps gate the breath (route amount = depth; ENV steps shape each pulse). Route the same LFO to FX · Reverb or FX · Echo for space on the hits (negative: wet troughs).'), two,
        sub('FEEL'), fe, sub('GLUE & SPACE'), gl];
      order.forEach((n) => { if (n) brth.append(n); });
    }
"""
at("    dials(brth, ['pgMouth', 'pgFeel'], 6);\n/*}F*/", B(LAYOUT), cut=len("    dials(brth, ['pgMouth', 'pgFeel'], 6);\n/*}F*/"))
at(".re-dials{display:grid;", B(".re-sub{font-size:10px;letter-spacing:.12em;opacity:.6;margin:8px 0 2px;border-top:1px solid rgba(255,255,255,.07);padding-top:6px}"), cut=0)

if strip(src) != orig: sys.exit('CHECK FAILED: trial 88 without its PL blocks differs from trial 87')
out = D / 'mosaic-formula-trial-88.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'PL blocks; without them: identical to trial 87')
