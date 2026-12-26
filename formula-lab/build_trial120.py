"""Trial 120 = trial 119 + (tag O5): MOSAIC FILTER, Mosaic's voice filter on ORB FX's bus.
- The filter code of Mosaic's synth voice, ported line for line into a bus worklet at the head of the FX chain, so it filters whatever
  comes in (the loop, Mosaic over it, later the DAW): LOWPASS / HIGHPASS / BANDPASS / NOTCH (with SLOPE, 12 to 24 dB), COMB, FORMANT
  (VOWEL), and DRIP with its seven modes (EVEN, RAIN, BOTH, 3D, SPLASH, STREAM, STORM) and all its controls (PING, SWEEP, FALL, BUBBLE,
  WOBBLE, CHIRP, WIDTH, DENSITY, SIZE, GUARD). DRIVE before it, MIX after it.
- A bus has no notes, so KICK steps take their place: 16 steps on ORB FX's clock (the loop's); each kick drops a DRIP (EVEN and BOTH; it
  starts a burst in the rain modes) and opens the cutoff by ENV, falling back over DECAY. RAIN, SPLASH, STREAM and STORM also drip on
  their own, as on a held note.
- The settings are FX settings (fx.mf*), so every corner holds its own filter and kick pattern and the ORB morphs them (the filter
  comes in from MIX 0 when a corner that has it gets a share). Edited on the FX tab (the MOSAIC FILTER card, under EDITING).
- HANDS-ON gets a 'Mosaic Filters' bank: a swept lowpass, a bandpass, DRIP RAIN and a DRIP STORM.
- When MOSAIC FILTER is off the worklet passes the sound straight through.
- ORB FX only (the Mosaic page has these filters in its voices already); defaults neutral (off).
Removing the O5 blocks gives trial 119 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-119.html').read_text(encoding='utf-8')
orig = src
TAG = 'O5'
def strip(t):
    mk, end = '/*F{*//*' + TAG + '*/', '/*}F*/'
    out, i = [], 0
    while True:
        j = t.find(mk, i)
        if j < 0: out.append(t[i:]); break
        out.append(t[i:j]); k = t.find(end, j)
        if k < 0: sys.exit('unclosed block')
        i = k + len(end)
    return ''.join(out)
def at(anchor, add, cut=None):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    i = src.find(anchor) + (len(anchor) if cut is None else cut)
    src = src[:i] + add + src[i:]
B = lambda body: '/*F{*//*' + TAG + '*/' + body + '/*}F*/'

# defaults (ORB FX only): a neutral, switched-off MOSAIC FILTER in every FX setup
DEF = ("...(window.MOSAIC_OFX ? { mfOn: false, mfType: 'lowpass', mfCut: 1200, mfRes: 0.3, mfDrive: 0, mfSlope: 0, mfComb: 0.5, mfVowel: 0.3, mfMix: 1, mfEnv: 0, mfDecay: 0.18, "
       "mfMode: 'both', mfPing: 0.85, mfSweep: 2.2, mfFall: 0.055, mfBubble: 0.55, mfWob: 0.4, mfChirp: 0, mfWidth: 0, mfDensity: 0.5, mfSize: 0.5, mfGuard: 0.3, "
       "mfSteps: [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0] } : {}),")
at("    fx: {\n      drive: 0,", B(' ' + DEF), cut=len("    fx: {"))

# the worklet: Mosaic's voice filter, per channel, with the DRIP drop engine shared between the channels
WORKLET = r"""
const TAU = Math.PI * 2, clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const FORMANTS = [[800, 1150, 2900], [400, 1600, 2700], [350, 1700, 2700], [450, 800, 2830], [325, 700, 2530]], FORMANT_GAIN = [1, 0.6, 0.35], FORMANT_TRIM = 0.55;
const mkCh = () => ({ ic1: 0, ic2: 0, ic1b: 0, ic2b: 0, comb: new Float32Array(4096), combPos: 0, combDamp: 0, fic1: new Float64Array(3), fic2: new Float64Array(3), dl: new Float32Array(32), dpos: 0 });
class MosaicBusFilter extends AudioWorkletProcessor {
  constructor() { super();
    this.p = { on: false, type: 'lowpass', cut: 1200, res: 0.3, drive: 0, slope: 0, comb: 0.5, vowel: 0.3, mix: 1, env: 0, edec: 0.18, mode: 'both', ping: 0.85, sweep: 2.2, fall: 0.055, bubble: 0.55, fm: 0.4, chirp: 0, dwidth: 0, density: 0.5, dsize: 0.5, dguard: 0.3, steps: [] };
    this.clk = { bpm: 120, t0: 0, run: false }; this.lastStep = -1e9; this.e = 0; this.fc = 1200; this.ftick = 0; this.co = new Float64Array(5); this.fco = new Float64Array(9); this.mixS = 0;
    this.ch = [mkCh(), mkCh()];
    this.d = { age: 0, dripT0: -1e9, dripKick: 0, dripWait: 16, splashN: 0, stW: 1, spW: 1, dripKind: 0.55, dripAge: 1e9, dripHit: 0, dripSize: 0.5, dripJit: 0, dripRatio: 0, dripAmp: 0, dripRate: 1, dripPh: 0, dgLvl: 0, dGuard: 1 };
    this.port.onmessage = (e) => { const m = e.data || {}; if (m.p) Object.assign(this.p, m.p); if (m.clk) this.clk = m.clk; };
  }
  process(inputs, outputs) {
    const inp = inputs[0] || [], out = outputs[0], n = out[0].length, L0 = inp[0], R0 = inp[1] || inp[0], P = this.p, sr = sampleRate;
    if (!L0) { for (const o of out) o.fill(0); return true; }
    const mixT = P.on ? clamp(+P.mix || 0, 0, 1) : 0;
    if (mixT <= 0 && this.mixS < 1e-4) { this.mixS = 0; out[0].set(L0); if (out[1]) out[1].set(R0); return true; }   // off: straight through
    const type = P.type, res = clamp(+P.res || 0, 0, 1), q = 0.7 + res * res * 16, cutT = clamp(+P.cut || 1200, 20, sr * 0.45), edK = Math.exp(-1 / (Math.max(0.01, +P.edec || 0.18) * sr)), env = clamp(+P.env || 0, -1, 1);
    const drive = clamp(+P.drive || 0, 0, 1), dg = 1 + drive * 7, dgN = 1 / Math.sqrt(dg), slope = clamp(+P.slope || 0, 0, 1), steps = P.steps || [], C = this.clk, smK = 1 - Math.exp(-1 / (0.006 * sr)), mxK = 1 - Math.exp(-1 / (0.02 * sr));
    const d = this.d, isDrip = type === 'drip';
    let ping = clamp(P.ping == null ? 0.85 : +P.ping, 0, 1), sweep = clamp(P.sweep == null ? 2.2 : +P.sweep, -4, 4), fallT = clamp(P.fall == null ? 0.055 : +P.fall, 0.02, 0.45), bubble = clamp(P.bubble == null ? 0.55 : +P.bubble, 0, 1), wob = clamp(P.fm == null ? 0.4 : +P.fm, 0, 1);
    let chirp = clamp(+P.chirp || 0, 0, 1), dwidth = clamp(+P.dwidth || 0, 0, 1), density = clamp(P.density == null ? 0.5 : +P.density, 0, 1), dsize = clamp(P.dsize == null ? 0.5 : +P.dsize, 0, 1), dguard = clamp(+P.dguard || 0, 0, 1);
    const rawMode = P.mode, dripStyle = rawMode === 'splash' || rawMode === 'stream' ? rawMode : '', dripMode = rawMode === 'even' || rawMode === 'rain' ? rawMode : dripStyle ? 'rain' : 'both', storm = rawMode === 'storm';
    if (rawMode === '3d') { chirp = 1; if (dwidth < 0.8) dwidth = 0.8; }
    const dripQ = 6 + res * res * 480;
    for (let i = 0; i < n; i++) {
      if (C.run) { const st = Math.floor((currentTime + i / sr - C.t0) * C.bpm / 15); if (st !== this.lastStep) { this.lastStep = st; if (st >= 0 && steps[((st % 16) + 16) % 16]) { d.dripKick = 1; this.e = 1; } } }
      this.e *= edK; this.fc += (clamp(cutT * Math.pow(2, env * 4 * this.e), 20, sr * 0.45) - this.fc) * smK; this.mixS += (mixT - this.mixS) * mxK;
      let xL = L0[i], xR = R0[i]; const dryL = xL, dryR = xR;
      if (drive > 0.001) { xL = Math.tanh(xL * dg) * dgN; xR = Math.tanh(xR * dg) * dgN; }
      let yL = 0, yR = 0;
      if (type === 'comb') {
        for (let c = 0; c < 2; c++) { const s = this.ch[c], x = c ? xR : xL; let dd = sr / clamp(this.fc, 30, 8000); if (dd > 4093) dd = 4093; if (dd < 2) dd = 2; let rp = s.combPos - dd; if (rp < 0) rp += 4096;
          const i0 = rp | 0, fr = rp - i0, i1 = i0 + 1 >= 4096 ? 0 : i0 + 1, delayed = s.comb[i0] * (1 - fr) + s.comb[i1] * fr; const fb = P.comb > 0.92 ? 0.92 : P.comb > 0 ? +P.comb : 0;
          s.combDamp += (delayed - s.combDamp) * 0.35; s.comb[s.combPos] = x + s.combDamp * fb; s.combPos++; if (s.combPos >= 4096) s.combPos = 0; if (c) yR = delayed; else yL = delayed; }
      } else if (type === 'formant') {
        const qf = 5 + res * 14;
        if (--this.ftick <= 0) { const vw = clamp(+P.vowel || 0, 0, 1) * 4, vi = Math.min(3, Math.floor(vw)), vf = vw - vi, ratio = clamp(this.fc, 40, 14000) / 1000, FA = FORMANTS[vi], FB = FORMANTS[vi + 1];
          for (let f = 0; f < 3; f++) { const fr = clamp((FA[f] + (FB[f] - FA[f]) * vf) * ratio, 60, sr * 0.45), g = Math.tan(Math.PI * fr / sr), k = 1 / qf, a1 = 1 / (1 + g * (g + k)), a2 = g * a1; this.fco[f * 3] = a1; this.fco[f * 3 + 1] = a2; this.fco[f * 3 + 2] = g * a2; } this.ftick = 8; }
        for (let c = 0; c < 2; c++) { const s = this.ch[c], x = c ? xR : xL; let acc = 0;
          for (let f = 0; f < 3; f++) { const a1 = this.fco[f * 3], a2 = this.fco[f * 3 + 1], a3 = this.fco[f * 3 + 2], v3 = x - s.fic2[f], v1 = a1 * s.fic1[f] + a2 * v3, v2 = s.fic2[f] + a2 * s.fic1[f] + a3 * v3;
            s.fic1[f] = 2 * v1 - s.fic1[f]; s.fic2[f] = 2 * v2 - s.fic2[f]; if (!Number.isFinite(s.fic1[f]) || s.fic1[f] > 6 || s.fic1[f] < -6) { s.fic1[f] = 0; s.fic2[f] = 0; } acc += v1 * FORMANT_GAIN[f]; }
          const y = acc * FORMANT_TRIM / Math.sqrt(1 + qf * 0.22); if (c) yR = y; else yL = y; }
      } else if (isDrip) {
        if (d.dripKick) { d.dripKick = 0; if (dripMode !== 'even') { d.dripWait = 1; d.splashN = 3 + ((Math.random() * 4) | 0); if (storm) { d.stW = 1 + Math.random() * fallT * sr; d.spW = fallT * sr * (0.5 + Math.random() * 2); d.dripKind = 0.55; } } if (dripMode !== 'rain') d.dripT0 = d.age; }
        const dAge = d.age - d.dripT0;
        if (storm) { const dens = density === 0.5 ? 1 : Math.pow(2, (0.5 - density) * 4); d.dripWait -= 1; d.stW -= 1; d.spW -= 1; let kind = 0;
          if (d.dripWait <= 0) { kind = 1; const r = Math.random(); d.dripWait = Math.max(12, fallT * sr * (0.28 + r * r * 7.4) * dens * 1.6); }
          else if (d.spW <= 0) { kind = 2; const r = Math.random(); if (d.splashN > 0) { d.splashN -= 1; d.spW = Math.max(12, fallT * sr * (0.1 + r * 0.28) * dens); } else { d.splashN = 2 + ((Math.random() * 4) | 0); d.spW = Math.max(12, fallT * sr * (3 + r * 10) * dens); } }
          else if (d.stW <= 0) { kind = 3; const r = Math.random(); d.stW = Math.max(12, fallT * sr * (0.1 + r * 0.4) * dens * 1.5); }
          if (kind) { d.dripAge = 0; d.dripHit = 3; const sr2 = Math.random(); d.dripSize = (0.12 + sr2 * sr2 * 0.88) * (kind === 3 ? 0.4 : kind === 2 ? 0.8 : 1); if (dsize !== 0.5) d.dripSize = clamp(d.dripSize * Math.pow(2, (dsize - 0.5) * 2.4), 0.04, 1.5);
            d.dripJit = Math.random() * 2 - 1; d.dripRatio = Math.random() * 0.7 - 0.22; d.dripAmp = Math.random() * 2 - 1; d.dripRate = 0.25 + Math.random() * 0.9; d.dripKind = kind === 1 ? 0.55 : kind === 2 ? 0.45 : 0.28; } }
        if (dripMode !== 'even' && !storm) { d.dripWait -= 1;
          if (d.dripWait <= 0) { const gapRoll = Math.random(), dens = density === 0.5 ? 1 : Math.pow(2, (0.5 - density) * 4); let gap = fallT * sr * (0.28 + gapRoll * gapRoll * 7.4) * dens;
            if (dripStyle === 'stream') gap = fallT * sr * (0.06 + gapRoll * 0.24) * dens;
            else if (dripStyle === 'splash') { if (d.splashN > 0) { d.splashN -= 1; gap = fallT * sr * (0.1 + gapRoll * 0.28) * dens; } else { d.splashN = 2 + ((Math.random() * 5) | 0); gap = fallT * sr * (2.5 + gapRoll * 9) * dens; } }
            d.dripWait = gap < 12 ? 12 : gap; d.dripAge = 0; d.dripHit = 3; const sizeRoll = Math.random(); d.dripSize = 0.12 + sizeRoll * sizeRoll * 0.88;
            if (dsize !== 0.5) d.dripSize = clamp(d.dripSize * Math.pow(2, (dsize - 0.5) * 2.4), 0.04, 1.5); if (dripStyle === 'stream') d.dripSize *= 0.45;
            d.dripJit = Math.random() * 2 - 1; d.dripRatio = Math.random() * 0.7 - 0.22; d.dripAmp = Math.random() * 2 - 1; d.dripRate = 0.25 + Math.random() * 0.9; } }
        if (d.dripHit > 0) d.dripHit -= 1; d.dripAge += 1; d.age += 1;
        let fall, swept, wobble, dripRatio;
        if (dripMode === 'rain') { fall = Math.exp(-d.dripAge / (fallT * sr * (0.45 + d.dripSize * 0.9))); if (chirp > 0) fall *= Math.pow(fall, chirp); const scatter = d.dripJit * (0.35 + Math.abs(sweep) * 0.2);
          swept = this.fc * Math.pow(2, sweep * fall + scatter * (0.45 + 0.55 * fall)); wobble = Math.sin(TAU * d.dripPh) * wob * (0.1 + 0.32 * d.dripSize); dripRatio = 1.28 + d.dripRatio + 0.22; }
        else if (dripMode === 'both') { fall = Math.exp(-dAge / (fallT * sr)); let dropFall = Math.exp(-d.dripAge / (fallT * sr * (0.5 + d.dripSize))); if (chirp > 0) { fall *= Math.pow(fall, chirp); dropFall *= Math.pow(dropFall, chirp); }
          const scatter = d.dripJit * dropFall * (0.22 + Math.abs(sweep) * 0.12); swept = this.fc * Math.pow(2, sweep * fall + scatter); wobble = Math.sin(TAU * d.dripPh) * wob * 0.28 * (1 + 0.55 * d.dripAmp * dropFall); dripRatio = 1.51 + d.dripRatio * dropFall * 0.45; }
        else { fall = Math.exp(-dAge / (fallT * sr)); if (chirp > 0) fall *= Math.pow(fall, chirp); swept = this.fc * Math.pow(2, sweep * fall); wobble = Math.sin(TAU * d.dripPh) * wob * 0.28; dripRatio = 1.51; }
        const fc = clamp(swept * (1 + wobble), 32, sr * 0.45), rateMul = dripMode === 'rain' ? d.dripRate : 1;
        { let w_ = d.dripPh + (fc * (0.42 + res * 0.5) * rateMul) / sr; if (!(w_ > 0 && w_ < 1)) { w_ -= Math.floor(w_); if (w_ < 0) w_ += 1; } d.dripPh = w_; }
        const g = Math.tan(Math.PI * fc / sr), k = 1 / dripQ, a1 = 1 / (1 + g * (g + k)), a2 = g * a1, a3 = g * a2;
        const gb = Math.tan(Math.PI * clamp(fc * dripRatio, 40, sr * 0.45) / sr), kb = 1 / Math.max(1.6, dripQ * 0.62), b1 = 1 / (1 + gb * (gb + kb)), b2 = gb * b1, b3 = gb * b2;
        let click = 0; if (dripMode !== 'rain' && dAge < 5 && ping > 0.001) click += (dAge < 2 ? 0.9 : 0.16) * ping * (storm ? 0.6 : 1);
        if (dripMode !== 'even' && d.dripHit > 0 && ping > 0.001) click += (d.dripHit > 1 ? 0.8 : 0.18) * ping * d.dripSize * (storm ? d.dripKind : 1) * d.dGuard;
        const norm = 1 / Math.sqrt(1 + dripQ * 0.012); let pk = 0;
        for (let c = 0; c < 2; c++) { const s = this.ch[c], exc = (c ? xR : xL) + click;
          const v3 = exc - s.ic2, v1 = a1 * s.ic1 + a2 * v3, v2 = s.ic2 + a2 * s.ic1 + a3 * v3; s.ic1 = 2 * v1 - s.ic1; s.ic2 = 2 * v2 - s.ic2; if (!Number.isFinite(s.ic1) || s.ic1 > 6 || s.ic1 < -6) { s.ic1 = 0; s.ic2 = 0; }
          const w3 = exc - s.ic2b, w1 = b1 * s.ic1b + b2 * w3, w2 = s.ic2b + b2 * s.ic1b + b3 * w3; s.ic1b = 2 * w1 - s.ic1b; s.ic2b = 2 * w2 - s.ic2b; if (!Number.isFinite(s.ic1b) || s.ic1b > 6 || s.ic1b < -6) { s.ic1b = 0; s.ic2b = 0; }
          const pri = (v1 * 0.74 + v2 * 0.28) * norm, sec = w1 * bubble * norm; let y = pri + sec;
          if (dwidth > 0.001) { s.dl[s.dpos] = sec; const tap = (s.dpos - (2 + ((dwidth * (6 + bubble * 14 + Math.abs(d.dripJit) * 5)) | 0)) + 32) & 31; s.dpos = (s.dpos + 1) & 31; y = c ? pri + (sec * (1 - dwidth) + s.dl[tap] * dwidth) * 0.9 : pri + sec * 0.9; }
          const a = Math.abs(y); if (a > pk) pk = a; if (c) yR = y; else yL = y; }
        d.dgLvl = pk > d.dgLvl ? pk : d.dgLvl * 0.9997;
        if (dguard > 0.001) { if (d.dgLvl > 2.6 - dguard * 1.4) d.dGuard = Math.max(0.4 - dguard * 0.2, d.dGuard * 0.997); else if (d.dGuard < 1) d.dGuard = Math.min(1, d.dGuard + 0.00002); } else d.dGuard = 1;
        if (d.dgLvl > 6) { for (const s of this.ch) { s.ic1 *= 0.5; s.ic2 *= 0.5; s.ic1b *= 0.5; s.ic2b *= 0.5; } d.dgLvl *= 0.5; }
        yL = Math.tanh(yL * d.dGuard * 1.35); yR = Math.tanh(yR * d.dGuard * 1.35);
      } else {
        if (--this.ftick <= 0) { const g = Math.tan(Math.PI * clamp(this.fc, 20, sr * 0.45) / sr), k = 1 / q, a1 = 1 / (1 + g * (g + k)), a2 = g * a1; this.co[0] = k; this.co[1] = a1; this.co[2] = a2; this.co[3] = g * a2; this.ftick = 8; }
        const k = this.co[0], a1 = this.co[1], a2 = this.co[2], a3 = this.co[3], gn = 1 / Math.sqrt(1 + q * 0.22);
        for (let c = 0; c < 2; c++) { const s = this.ch[c], v0 = c ? xR : xL;
          const v3 = v0 - s.ic2, v1 = a1 * s.ic1 + a2 * v3, v2 = s.ic2 + a2 * s.ic1 + a3 * v3; s.ic1 = 2 * v1 - s.ic1; s.ic2 = 2 * v2 - s.ic2; if (!Number.isFinite(s.ic1) || s.ic1 > 6 || s.ic1 < -6) { s.ic1 = 0; s.ic2 = 0; }
          let y = type === 'highpass' ? v0 - k * v1 - v2 : type === 'bandpass' ? v1 : type === 'notch' ? v0 - k * v1 : v2;
          if (slope > 0.001) { const w0 = y, w3 = w0 - s.ic2b, w1 = a1 * s.ic1b + a2 * w3, w2 = s.ic2b + a2 * s.ic1b + a3 * w3; s.ic1b = 2 * w1 - s.ic1b; s.ic2b = 2 * w2 - s.ic2b; if (!Number.isFinite(s.ic1b) || s.ic1b > 6 || s.ic1b < -6) { s.ic1b = 0; s.ic2b = 0; }
            const s2 = type === 'highpass' ? w0 - k * w1 - w2 : type === 'bandpass' ? w1 : type === 'notch' ? w0 - k * w1 : w2; y = w0 + (s2 - w0) * slope; }
          y *= gn; if (c) yR = y; else yL = y; }
      }
      if (!Number.isFinite(yL)) yL = 0; if (!Number.isFinite(yR)) yR = 0;
      if (!isDrip) { const aL = yL < 0 ? -yL : yL, aR = yR < 0 ? -yR : yR; if (aL > 1) yL = (yL < 0 ? -1 : 1) * (1 + Math.tanh(aL - 1) * 0.5); if (aR > 1) yR = (yR < 0 ? -1 : 1) * (1 + Math.tanh(aR - 1) * 0.5); }   // a soft ceiling for loud peaks only (the voice has its level stage after the filter; the bus does not)
      const m = this.mixS; out[0][i] = dryL + (yL - dryL) * m; if (out[1]) out[1][i] = dryR + (yR - dryR) * m;
    }
    return true;
  }
}
registerProcessor('mosaic-busfilter', MosaicBusFilter);
"""

CSS = r"""
.ofx-mf { grid-column: 1 / -1; display: flex !important; flex-direction: column; gap: 8px; padding: 10px 14px !important; }
.ofx-mf .ofx-mfh { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.ofx-mf .ofx-mfh h3 { margin: 0 6px 0 0; }
.ofx-mf .segs { display: flex; gap: 4px; flex: 0 0 auto; } .ofx-mf .segs button { flex: 0 0 auto !important; min-width: 0; white-space: nowrap; padding: 5px 10px; font-size: 10px; letter-spacing: .1em; }
.ofx-mf .ofx-mfk { display: flex; flex-wrap: wrap; gap: 4px 14px; align-items: center; }
.ofx-mf .ofx-mfk .knobs { display: flex; gap: 6px; flex-wrap: wrap; }
.ofx-mf .ofx-mfs { display: flex; gap: 4px; align-items: center; }
.ofx-mf .ofx-mfs button.ofx-cell { height: 26px; }
.ofx-mf .ofx-mflab { font-size: 9px; letter-spacing: .14em; color: var(--dim); min-width: 46px; }
.ofx-mf select { min-width: 110px; }
"""
at('/*F{*//*PC*/\n.page-orb .orb-pc-slot', B(CSS), cut=0)

JS = r"""
      // ===== trial 120: MOSAIC FILTER (Mosaic's voice filter on the bus)
      const MFK = { on: 'mfOn', type: 'mfType', cut: 'mfCut', res: 'mfRes', drive: 'mfDrive', slope: 'mfSlope', comb: 'mfComb', vowel: 'mfVowel', mix: 'mfMix', env: 'mfEnv', edec: 'mfDecay', mode: 'mfMode',
        ping: 'mfPing', sweep: 'mfSweep', fall: 'mfFall', bubble: 'mfBubble', fm: 'mfWob', chirp: 'mfChirp', dwidth: 'mfWidth', density: 'mfDensity', dsize: 'mfSize', dguard: 'mfGuard', steps: 'mfSteps' };
      SW.mfOn = 'mfMix'; MIXOF.mfMix = 'mfOn';   // the morph brings it in from MIX 0
      const MF_SRC = __MF_WORKLET__;
      let mfNode = null, mfBusy = false, mfJ = '', mfCJ = '';
      async function mfEnsure() {
        if (mfNode || mfBusy || !engine.ctx || !engine.gate) return; mfBusy = true;
        try { const url = URL.createObjectURL(new Blob([MF_SRC], { type: 'application/javascript' })); await engine.ctx.audioWorklet.addModule(url); URL.revokeObjectURL(url);
          const node = new AudioWorkletNode(engine.ctx, 'mosaic-busfilter', { numberOfInputs: 1, numberOfOutputs: 1, outputChannelCount: [2] });
          const g = engine.gate, E = window.__pfEdges, outs = ((E && E.get(g)) || []).slice();
          g.disconnect(); g.connect(node); outs.forEach(([dst, , ii]) => { try { if (dst instanceof AudioParam) node.connect(dst); else node.connect(dst, 0, ii || 0); } catch (e) { console.error('ORB FX filter route:', e); } });
          mfNode = node; mfJ = ''; mfCJ = ''; mfSend();
        } catch (e) { console.error('ORB FX: MOSAIC FILTER could not start', e); window.__mfErr = String(e && e.stack || e); } mfBusy = false;
      }
      function mfSend() { if (!mfNode) return; const f = state.fx || {}, p = {}; Object.keys(MFK).forEach((k) => { p[k] = f[MFK[k]]; });
        const j = JSON.stringify(p); if (j !== mfJ) { mfJ = j; mfNode.port.postMessage({ p }); }
        const c = { bpm: X().bpm, t0: loopT0, run: !!playing }, cj = JSON.stringify(c); if (cj !== mfCJ) { mfCJ = cj; mfNode.port.postMessage({ clk: c }); } }
      { const af2 = engine.applyFx; engine.applyFx = function () { const r = af2.apply(this, arguments); try { mfSend(); } catch (e) { /* not ready */ } return r; }; }
      setInterval(() => { try { if (!mfNode) mfEnsure(); else mfSend(); } catch (e) { console.error('ORB FX filter:', e); } }, 250);
      // the MOSAIC FILTER card on the FX tab (it edits the corner being edited, like every card there)
      const MFT = [['lowpass', 'LP'], ['highpass', 'HP'], ['bandpass', 'BP'], ['notch', 'NOTCH'], ['comb', 'COMB'], ['formant', 'FORMANT'], ['drip', 'DRIP']];
      const MFM = ['even', 'rain', 'both', '3d', 'splash', 'stream', 'storm'];
      const mfF = () => state.fx || (state.fx = {});
      const hzF = (v) => (v >= 1000 ? (v / 1000).toFixed(v >= 10000 ? 0 : 1) + ' kHz' : Math.round(v) + ' Hz'), pc = (v) => Math.round(v * 100) + '%';
      const mfCard = el('section', 'panel ofx-mf');
      const mfH = el('div', 'ofx-mfh'); mfH.append(el('h3', '', 'MOSAIC FILTER'));
      const mfOnB = btn('switch', 'OFF', 'MOSAIC FILTER on or off (for the corner being edited).'); mfOnB.addEventListener('click', () => { const f = mfF(); f.mfOn = !f.mfOn; schedule(); paintAll(); });
      const mfSeg = el('div', 'segs'); const mfTB = MFT.map(([v, t]) => { const b = btn('', t, 'Filter type: ' + v + '.'); b.addEventListener('click', () => { mfF().mfType = v; schedule(); paintAll(); }); mfSeg.append(b); return b; });
      const mfMode = el('select', 'slim'); MFM.forEach((m) => { const o = el('option', '', 'DRIP · ' + m.toUpperCase()); o.value = m; mfMode.append(o); }); mfMode.title = 'How the drops fall.';
      mfMode.addEventListener('change', () => { mfF().mfMode = mfMode.value; schedule(); paintAll(); });
      mfH.append(mfOnB, mfSeg, mfMode);
      const mfK = el('div', 'ofx-mfk'), kA = el('div', 'knobs'), kB = el('div', 'knobs'), kC = el('div', 'knobs'), kD = el('div', 'knobs');
      addKnob(kA, { path: 'fx.mfCut', label: 'CUTOFF', min: 30, max: 16000, log: true, def: 1200, format: hzF });
      addKnob(kA, { path: 'fx.mfRes', label: 'RES', min: 0, max: 1, def: 0.3, format: pc });
      addKnob(kA, { path: 'fx.mfDrive', label: 'DRIVE', min: 0, max: 1, def: 0, format: pc });
      addKnob(kA, { path: 'fx.mfMix', label: 'MIX', min: 0, max: 1, def: 1, format: pc });
      addKnob(kA, { path: 'fx.mfEnv', label: 'ENV', min: -1, max: 1, def: 0, format: (v) => (v > 0 ? '+' : '') + Math.round(v * 100) });
      addKnob(kA, { path: 'fx.mfDecay', label: 'DECAY', min: 0.02, max: 1.5, log: true, def: 0.18, format: (v) => Math.round(v * 1000) + ' ms' });
      addKnob(kB, { path: 'fx.mfSlope', label: 'SLOPE', min: 0, max: 1, def: 0, format: (v) => (12 + Math.round(v * 12)) + ' dB' });
      addKnob(kB, { path: 'fx.mfComb', label: 'COMB FB', min: 0, max: 0.92, def: 0.5, format: pc });
      addKnob(kB, { path: 'fx.mfVowel', label: 'VOWEL', min: 0, max: 1, def: 0.3, format: (v) => 'AEIOU'[Math.min(4, Math.round(v * 4))] });
      addKnob(kC, { path: 'fx.mfPing', label: 'PING', min: 0, max: 1, def: 0.85, format: pc }); addKnob(kC, { path: 'fx.mfSweep', label: 'SWEEP', min: -4, max: 4, def: 2.2, format: (v) => v.toFixed(1) });
      addKnob(kC, { path: 'fx.mfFall', label: 'FALL', min: 0.02, max: 0.45, def: 0.055, format: (v) => Math.round(v * 1000) + ' ms' }); addKnob(kC, { path: 'fx.mfBubble', label: 'BUBBLE', min: 0, max: 1, def: 0.55, format: pc });
      addKnob(kC, { path: 'fx.mfWob', label: 'WOBBLE', min: 0, max: 1, def: 0.4, format: pc });
      addKnob(kD, { path: 'fx.mfChirp', label: 'CHIRP', min: 0, max: 1, def: 0, format: pc }); addKnob(kD, { path: 'fx.mfWidth', label: 'WIDTH', min: 0, max: 1, def: 0, format: pc });
      addKnob(kD, { path: 'fx.mfDensity', label: 'DENSITY', min: 0, max: 1, def: 0.5, format: pc }); addKnob(kD, { path: 'fx.mfSize', label: 'SIZE', min: 0, max: 1, def: 0.5, format: pc });
      addKnob(kD, { path: 'fx.mfGuard', label: 'GUARD', min: 0, max: 1, def: 0.3, format: pc });
      mfK.append(kA, kB, kC, kD);
      const mfS = el('div', 'ofx-mfs'); mfS.append(el('span', 'ofx-mflab', 'KICKS'));
      const mfSB = [...Array(16)].map((_, i) => { const b = btn('ofx-cell thr', '', 'Step ' + (i + 1) + ': a kick drops a DRIP and opens the cutoff by ENV.');
        b.addEventListener('click', () => { const f = mfF(); const a = Array.isArray(f.mfSteps) && f.mfSteps.length === 16 ? f.mfSteps.slice() : new Array(16).fill(0); a[i] = a[i] ? 0 : 1; f.mfSteps = a; schedule(); paintAll(); }); mfS.append(b); return b; });
      mfCard.append(mfH, mfK, mfS);
      function mfPaint() { const f = state.fx || {}, t = f.mfType || 'lowpass', on = !!f.mfOn, drip = t === 'drip';
        mfOnB.textContent = on ? 'ON' : 'OFF'; mfOnB.classList.toggle('on', on); mfTB.forEach((b, i) => b.classList.toggle('on', MFT[i][0] === t));
        mfMode.style.display = drip ? '' : 'none'; mfMode.value = MFM.includes(f.mfMode) ? f.mfMode : 'both';
        kB.style.display = drip ? 'none' : ''; [...kB.children].forEach((k, i) => { k.style.display = (i === 0 && /pass|notch/.test(t)) || (i === 1 && t === 'comb') || (i === 2 && t === 'formant') ? '' : 'none'; });
        kC.style.display = drip ? '' : 'none'; kD.style.display = drip ? '' : 'none';
        const st = Array.isArray(f.mfSteps) ? f.mfSteps : []; mfSB.forEach((b, i) => { b.textContent = st[i] ? '●' : ''; b.className = 'ofx-cell thr' + (st[i] ? ' set' : '') + (playing && i === curStep ? ' now' : ''); }); }
      widgets.push({ path: 'fx', paint: () => { if (window.MOSAIC_OFX) mfPaint(); } });
      setTimeout(() => { edBar.after(mfCard); mfPaint(); }, 80);
      { let ls = -2; setInterval(() => { if (curStep !== ls) { ls = curStep; if (fxPage && fxPage.classList.contains('on')) mfPaint(); } }, 60); }
      // a corner bank to hear it straight away
      HO_BANKS['Mosaic Filters'] = { names: ['LP SWEEP', 'BANDPASS', 'DRIP RAIN', 'DRIP STORM'], slots: [
        { mfOn: true, mfType: 'lowpass', mfCut: 420, mfRes: 0.62, mfSlope: 1, mfEnv: 0.7, mfDecay: 0.22, mfSteps: [1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1, 0, 1, 0, 0, 0], reverbWet: 0.12 },
        { mfOn: true, mfType: 'bandpass', mfCut: 1400, mfRes: 0.55, mfEnv: 0.35, mfDecay: 0.12, mfSteps: [0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0], dubOn: true, dubDiv: 1, dubFb: 0.5, dubMix: 0.3 },
        { mfOn: true, mfType: 'drip', mfMode: 'rain', mfCut: 820, mfRes: 0.7, mfPing: 0.8, mfSweep: 2.2, mfFall: 0.06, mfBubble: 0.6, mfMix: 0.7, mfGuard: 0.4, reverbWet: 0.25 },
        { mfOn: true, mfType: 'drip', mfMode: 'storm', mfCut: 1100, mfRes: 0.6, mfPing: 0.75, mfDensity: 0.55, mfMix: 0.6, mfGuard: 0.5, mfWidth: 0.6, shimmerOn: true, shimmerLevel: 0.2, reverbWet: 0.35 }] };
      try { fillBk(); } catch (e) { /* the bank list fills when opened */ }
      window.__mf = () => ({ node: !!mfNode, busy: mfBusy, ctx: !!engine.ctx, gate: !!engine.gate, J: mfJ.slice(0, 80) });
"""
import json
JS = JS.replace('__MF_WORKLET__', json.dumps(WORKLET))
at("      window.__ofx = { X, play, stop,", B(JS), cut=0)

if strip(src) != orig: sys.exit('CHECK FAILED: trial 120 without its O5 blocks differs from trial 119')
(D / 'mosaic-formula-trial-120.html').write_text(src, encoding='utf-8'); print('wrote trial 120', len(src))
