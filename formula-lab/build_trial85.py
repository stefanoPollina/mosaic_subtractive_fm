"""Trial 85 = trial 84 + (tag W1): THE CHAMBER, stage 2 prototype. A TRACT switch (BREATH panel, off by default) gives the
didgeridoo a real mouth: a Kelly-Lochbaum tube about 17 cm long (one section per sample each way: 24 at 48 kHz), from the
glottis to the lips, driven by the lip flow (series impedance at the lips; the flow still solved exactly each sample).
- VOWELS: area tables (cm2, 12 sections) for oo, oh, ah, eh, ee, weighted by how near the phrase's formants (or VOWEL) are;
  behind lips pressed to the horn the front of the mouth stays open (no speech lip-rounding).
- TONGUE: T / D (and the R flutter) close the alveolar sections, K / G the velar ones, for each stroke's stop and release.
- CHEEKS: the circular breath squeezes the front of the mouth (sections 6-11, up to 40 %).
- GLOTTIS: reflection 0.8 (hi-Q syllables 0.95); the lungs hold the steady pressure (a stiff source below ~30 Hz).
- BORE (per the spec): the bell reflects only below ~650 Hz (MATERIAL moves it) and radiates the complement; the period
  tracker re-tunes the bore for the new bell.
- THE SOUND: the radiated complement plus the mouth's shaping (the flow held back where the mouth's impedance peaks: anti-
  formants; let through between: formants), over some of the bore's low body. Measured fixes for stability: the lips are
  driven by the steady breath (their mass ignores the mouth's highs) and only a small share of the mouth's waves above
  ~250 Hz reaches the flow at the lips, so the drone keeps the bore's pitch at every vowel.
With TRACT off (the default) nothing changes. Removing the W1 blocks gives trial 84 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-84.html').read_text(encoding='utf-8')
orig = src
TAGS = ('W1',)
JS = lambda tag, body: '/*F{*//*' + tag + '*/' + body + '/*}F*/'
def strip(t):
    for tag in TAGS:
        out, i, mk = [], 0, '/*F{*//*' + tag + '*/'
        while True:
            j = t.find(mk, i)
            if j < 0: out.append(t[i:]); break
            out.append(t[i:j]); k = t.find('/*}F*/', j)
            if k < 0: sys.exit('unclosed ' + tag + ' block')
            i = k + 6
        t = ''.join(out)
    return t
def at(anchor, add, cut=None):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    i = src.find(anchor) + (len(anchor) if cut is None else cut)
    src = src[:i] + add + src[i:]
B = lambda body: JS('W1', body)

# 1. the lips against the mouth tube (render loop, lip branch): the old step runs when TRACT is off
at("        const pr = baRead(bb, Lb, wp, v.D - 1);\n", B("""
        if (v.wgOn) {   // TRACT: the mouth is a tube; the lips see Z bore + Z mouth in series
          const F = v.wgF, Bw = v.wgB, NF = v.wgNF, NB = v.wgNB, rr = v.wgR, N = v.wgN, Zm = v.wgZm;
          const pmp = F[N - 1];   // the mouth's wave arriving at the lips
          const yl = v.b1 * v.y1 - v.b2 * v.y2 + v.gk * (v.wgPm - v.pb); v.y2 = v.y1; v.y1 = yl;
          let h = A.h0 + yl; if (h < 0) h = 0; else if (h > 1) h = 1;
          // the mouth's own waves reach the lips above ~250 Hz (the formants); below, the breath is a steady push (the drone keeps the bore's pitch)
          const dv = 2 * pmp - pm; v.wgDl += (dv - v.wgDl) * v.wgDc; const dh = dv - v.wgDl, Zl = Zm * WG_LOOP, pme = pm + 0.6 * WG_LOOP * dh;
          const q = pme - pr, zh = (A.Z + Zl) * h, su = (-zh + Math.sqrt(zh * zh + 4 * (q >= 0 ? q : -q))) / 2, U = q >= 0 ? h * su : -h * su;
          v.pb = pr + A.Z * U; v.wgPm = pm - Zl * U;   // the lips move with the breath (their mass ignores the mouth's highs)
          // what the horn sounds: the flow held back where the mouth's impedance peaks (anti-formants), let through between (formants)
          v.wgD2 += (dh - v.wgD2) * v.wgDc; v.wgD3 += (dh - v.wgD2 - v.wgD3) * v.wgDc; v.wgOut = -WG_OG * A.Z / (A.Z + Zm) * (dh - v.wgD2 - v.wgD3);   // three poles of high-pass: only the mouth's formant range
          // the glottis: the lungs hold the pressure (low down they are a stiff source: reflection -1 about it); higher up it reflects by wgRg
          const gx = Bw[0] - 0.5 * pm; v.wgGl += (gx - v.wgGl) * v.wgGc; NF[0] = 0.5 * pm - v.wgGl + v.wgRg * (gx - v.wgGl);
          for (let k = 0; k < N - 1; k++) { const w = rr[k] * (F[k] - Bw[k + 1]); NF[k + 1] = F[k] + w; NB[k] = Bw[k + 1] + w; }
          NB[N - 1] = pmp - Zm * U;
          v.wgF = NF; v.wgNF = F; v.wgB = NB; v.wgNB = Bw;
        } else {
"""))
at("        v.pb = pr + A.Z * (q >= 0 ? h * su : -h * su);\n", B("        }\n"))
# 2. no formant filters on the output when the tube does the mouth
at("        if (A.mouth) {\n          let x3 = o - v.fa2", B(" && !v.wgOn"), cut=len("        if (A.mouth"))
at("        v.rx += (s - v.rx) * v.hr; o = (s - v.rx) * 2 + 0.25 * s;   // radiated", B("if (v.wgOn) { const so = s - v.g * v.lp + v.wgOut;   /* radiated: the complement of the bell's reflection (bright), with the mouth's shaping, over some of the bore's low body */ v.rx += (s - v.rx) * v.hr; o = WG_BODY * ((s - v.rx) * 2 + 0.25 * s) + 2 * so; } else { "), cut=len("        "))
at("o = (s - v.rx) * 2 + 0.25 * s;   // radiated", B(" }"), cut=len("o = (s - v.rx) * 2 + 0.25 * s;"))


# 3. the tube's shape every 32 samples, and the TRACT parameter (after the phrase block, so it reads the phrase's state)
CTL = r"""
  /* THE CHAMBER (trial 85, stage 2 prototype): the didgeridoo's mouth as a Kelly-Lochbaum tube (glottis .. lips). */
  const WG_V = [[2.0, 3.0, 4.8, 6.0, 4.5, 1.2, 1.5, 2.8, 4.5, 5.2, 2.2, 1.4],   // oo  (cm2, glottis .. lips)
    [1.8, 1.5, 1.2, 1.8, 2.5, 1.6, 2.2, 3.8, 5.5, 6.5, 4.0, 2.5],              // oh
    [1.6, 1.2, 1.0, 1.4, 2.8, 4.5, 6.2, 7.5, 8.2, 8.5, 7.8, 6.5],              // ah
    [1.8, 2.5, 3.8, 4.5, 4.0, 2.6, 1.8, 1.5, 2.2, 3.5, 4.2, 4.5],              // eh
    [2.0, 4.5, 6.5, 7.5, 6.0, 2.2, 0.9, 0.6, 0.8, 1.8, 2.8, 3.2]];             // ee
  const WG_F = [[320, 800], [500, 1000], [750, 1250], [500, 1800], [300, 2300]], WG_MAX = 64, WG_AB = 7, WG_MZ = 0.4, WG_LOOP = 0.125, WG_OG = 3, WG_BELL = 650, WG_BODY = 0.35;
  {
    const R0 = RECore.prototype, sp = R0.setParams, ctl = R0.baControl;
    R0.setParams = function (p) {
      sp.call(this, p);
      if (this.p.tract === undefined) this.p.tract = 0;
      if (p && p.tract !== undefined) this.p.tract = p.tract ? 1 : 0;
      if (!this.wgReady) {   // the tubes, once (never in the audio loop)
        this.wgReady = true;
        for (const v of this.voices) { v.wgF = new Float64Array(WG_MAX); v.wgB = new Float64Array(WG_MAX); v.wgNF = new Float64Array(WG_MAX); v.wgNB = new Float64Array(WG_MAX); v.wgR = new Float64Array(WG_MAX); v.wgW = new Float64Array(5); v.wgN = 0; v.wgOn = false; v.wgPm = 0; v.wgZm = 1; v.wgRg = 0.8; v.wgGl = 0; v.wgGc = 0.02; v.wgDl = 0; v.wgDc = 0.03; v.wgD2 = 0; v.wgD3 = 0; v.wgOut = 0; }
      }
    };
    R0.baControl = function (v, I) {
      ctl.call(this, v, I);
      const P = this.p, A = I.ba;
      if (!(P.tract && A.kind === 'lip' && A.mouth && v.wgF)) { v.wgOn = false; return; }
      const sr = this.sr; let N = Math.round(0.17 * sr / 343); N = N < 8 ? 8 : N > WG_MAX ? WG_MAX : N;
      if (!v.wgOn || v.wgN !== N || !(v.wgPm === v.wgPm)) { v.wgF.fill(0); v.wgB.fill(0); v.wgNF.fill(0); v.wgNB.fill(0); v.wgR.fill(0); v.wgN = N; v.wgPm = 0; v.wgGl = 0; v.wgDl = 0; v.wgD2 = 0; v.wgD3 = 0; v.wgOut = 0; v.wgOn = true; }
      // the vowel: the phrase's formants (or VOWEL), as weights on the five mouths
      const ph = P.mouth && this.mN > 0, t = v.pT || 0;
      let F1, F2, hq = false;
      if (ph) { hq = !!((v.pFl & 8) && t < v.pDur); F1 = v.f1c; F2 = v.f2c + (hq ? 400 * (1 - baExp(-t / 0.04)) : 0); }
      else { const x = P.vowel * 4, i0 = Math.floor(x) > 3 ? 3 : Math.floor(x), fr = x - i0; F1 = WG_F[i0][0] + fr * (WG_F[i0 + 1][0] - WG_F[i0][0]); F2 = WG_F[i0][1] + fr * (WG_F[i0 + 1][1] - WG_F[i0][1]); }
      let ws = 0; const W = v.wgW;
      for (let k = 0; k < 5; k++) { const d1 = (F1 - WG_F[k][0]) / 180, d2 = (F2 - WG_F[k][1]) / 380; let w = 1 / (d1 * d1 + d2 * d2 + 0.03); w *= w; W[k] = w; ws += w; }
      // the tongue: T / D / R close behind the teeth (sections 8-9), K / G at the soft palate (5-6)
      let cA = 0, cAt = -1, sq = 0;
      if (ph && v.pK > 0) {
        const k = v.pK, S = BP_ST[k];
        if (k <= 4 || k === 9) {
          const T0 = 2 * v.per0 / sr, kf = T0 / 0.008 < 1 ? 1 : T0 / 0.008 > 3 ? 3 : T0 / 0.008, h1 = S[1] * kf, h2 = S[2] * kf;
          cA = k === 9 ? (t < v.pDur ? 0.5 - 0.5 * baCos(BA_TAU * v.fph) : 0) : t < h1 ? 1 : baExp(-(t - h1) / h2);
          cA *= v.pV < 0.5 ? 0.5 + v.pV : 1; cAt = k <= 2 || k === 9 ? 8 : 5;
        }
      }
      // the cheeks: the circular breath squeezes the front of the mouth
      if (ph && (v.pFl & 132)) { const s0 = 0.55 * v.pDur + ((v.pFl & 4) ? 0.045 : 0); if (t >= s0) sq = 0.4 * baExp(-(t - s0) / 0.1); }
      let aPrev = 0;
      for (let i = 0; i < N; i++) {
        const pos = i * 11 / (N - 1), j = Math.floor(pos) > 10 ? 10 : Math.floor(pos), fr = pos - j;
        let a = 0; for (let k = 0; k < 5; k++) a += W[k] * (WG_V[k][j] + fr * (WG_V[k][j + 1] - WG_V[k][j]));
        a /= ws;
        if (cAt >= 0 && pos > cAt - 0.75 && pos < cAt + 1.75) a = a * (1 - cA) + 0.05 * cA;
        if (pos > 9.5 && a < 3) a = 3;   // behind lips pressed to the horn the mouth stays open (no speech lip-rounding)
        if (sq > 0 && pos >= 6) a *= 1 - sq;
        if (a < 0.02) a = 0.02;
        if (i > 0) { const rt = (aPrev - a) / (aPrev + a); v.wgR[i - 1] += (rt - v.wgR[i - 1]) * 0.5; }
        aPrev = a;
      }
      // the bore per the spec: the bell reflects only the lows (cutoff ~650 Hz), so the mouth owns 1-2 kHz; its delay re-tuned to match
      { const fc = WG_BELL * baExp2((P.material - 0.5) * 2), Lb = v.bb.length; v.a = 1 - baExp(-BA_TAU * fc / sr); const fq = v.fs < 0.45 * sr ? v.fs : 0.45 * sr;
        let D = v.per0 * (1 + v.cf) - baLpDelay(v.a, BA_TAU * fq / sr); if (D < 3) D = 3; else if (D > Lb - 6) D = Lb - 6; v.Dt = D; }
      const zt = A.Z * WG_MZ * WG_AB / aPrev; v.wgZm += (zt - v.wgZm) * 0.5;
      v.wgRg = hq ? 0.95 : 0.8; v.wgGc = 1 - baExp(-BA_TAU * 30 / sr); v.wgDc = 1 - baExp(-BA_TAU * 250 / sr);
    };
  }
"""
at("/*}F*//*F{*//*DV*/\n  /* DRUMS & VOICING (trial 61).", B(CTL), cut=len("/*}F*/"))  # placed between the phrase block's end and the next block

# 4. the switch: DEF, the patch's own value, what goes to the engine, and SNAP's row in BREATH
at("  Object.assign(DEF, { air: 0.5, overblow: 0.5, vibrato: 0.2, vowel: 0.35, growl: 0, snap: false, tonic: -1 });\n", B(" DEF.tract = false;\n"))
at("d('tonic', -1, -1, 11); q.tonic = Math.round(q.tonic); q.snap = !!q.snap;\n", B(" q.tract = !!q.tract;\n"))
at("  PKEYS.push('air', 'overblow', 'vibrato', 'vowel', 'growl', 'snap', 'tonic');\n", B(" PKEYS.push('tract');\n"))
at("tip(sr0.lastElementChild, 'Keys go to the nearest hole of the flute\\'s own scale (minor pentatonic).');", B(
   " addSwitch(sr0, { path: 'elementsLab.tract', label: 'TRACT' }); tip(sr0.lastElementChild, 'Didgeridoo (prototype): the mouth as a real tube coupled to the lips, in place of two formant filters. The vowels, tongue strokes and cheeks shape the sound from inside.');"))

if '`' in CTL or '</script' in src[src.find('THE CHAMBER (trial 85'):src.find('THE CHAMBER (trial 85') + 6000]: sys.exit('bad characters in block')
if strip(src) != orig: sys.exit('CHECK FAILED: trial 85 without its W1 blocks differs from trial 84')
out = D / 'mosaic-formula-trial-85.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*W1*/'), 'W1 blocks; without them: identical to trial 84')
