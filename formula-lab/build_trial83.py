"""Trial 83 = trial 82 + (tag E1): RESONANT ELEMENTS, STAGE 1: the engine faults on the lip instruments (didgeridoo, conch).
- ONE BREATH. A phrase's circular breaths (* or ^) come at most once every 1.6 s, as lungs refill; a closer one keeps the cheek
  push and loses the sniff. While a phrase plays, the PULSE gesture's own sniff cycle stands down (the phrase breathes).
- RING WITHOUT SHRIEK. Accented syllables threw the top end 20-32 dB over the phrase and peaks to 0.95-0.99 (measured).
  The hi-Q bloop's F2 drops from Q 28 to Q 12; a chamber tamer (a 2.4 kHz high shelf that comes down only while the top band
  jumps far above the body, fast in, slow out, at most -14 dB) and a soft ceiling from 0.6 (peaks can't reach full scale).
Flutes and the struck instruments are untouched.
Removing the E1 blocks gives trial 82 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-82.html').read_text(encoding='utf-8')
orig = src
TAGS = ('E1',)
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
    """insert add after anchor (or after its first `cut` characters)"""
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    i = src.find(anchor) + (len(anchor) if cut is None else cut)
    src = src[:i] + add + src[i:]
def W(body):   # a block inside the worklet's source string: one line, no double quotes, no backslashes
    if '"' in body or '\\' in body or '\n' in body: sys.exit('worklet block must be one line with no " or \\')
    return JS('E1', body)


# PULSE stands down while a phrase breathes
at("// circular breathing: the cheeks' push, then the quick sniff\n", JS('E1', "    if (ex === 'pulse' && !air && P.mouth && this.mN > 0) g = 0.92;   // a phrase plays: it does the breathing\n"))
# a sniff at most every 1.6 s; a closer one keeps only the cheek push (flag 128)
at("v.pDur = this.mDur[idx] * 60 / P.bpm; v.pFl = fl; v.pV = this.mVel[idx]; v.pGl = this.mGl[idx]; v.pBT = this.mBend[idx];",
   JS('E1', " if (v.pFl & 4) { const now = v.gT / sr; if (v.brT !== undefined && now >= v.brT && now - v.brT < 1.6) v.pFl = (v.pFl & ~4) | 128; else v.brT = now; }"))
at("// the sniff, then the cheeks (+40 cents)\n", JS('E1', "      if (v.pFl & 128) { const s0 = 0.55 * v.pDur; if (t >= s0) rise = 0.4 * baExp(-(t - s0) / 0.1); }   // no breath left: only the cheeks\n"))
# the hi-Q bloop at Q 12, not 28
at("k2 = hq ? 1 / 28 : 1 / 8;\n        v.fA1 = 1 / (1 + g1 * (g1 + k1)); v.fA2 = g1 * v.fA1; v.fA3 = g1 * v.fA2; v.fB1 = 1 / (1 + g2 * (g2 + k2)); v.fB2 = g2 * v.fB1; v.fB3 = g2 * v.fB2;",
   JS('E1', " if (hq) { const k2b = 1 / 12; v.fB1 = 1 / (1 + g2 * (g2 + k2b)); v.fB2 = g2 * v.fB1; v.fB3 = g2 * v.fB2; }"))
# the chamber tamer and the soft ceiling (lip instruments only), coefficients once per block
at("const G = I.gain * A.out * 0.25, nb = A.bell.length;\n    let rng = v.vrng, peak = 0;",
   JS('E1', " const tmG = baTan(BA_PI * 2400 / sr), tmK = 1.41421356, tmH = 1 / (1 + tmK * tmG + tmG * tmG), tmA = 1 - baExp(-1 / (0.0008 * sr)), tmR = 1 - baExp(-1 / (0.06 * sr));"))
at("      let y = d * G;\n", JS('E1', "      if (!air) { if (v.tm1 === undefined) { v.tm1 = 0; v.tm2 = 0; v.tmEh = 0; v.tmEa = 0; }"
   " const hp = (y - (tmK + tmG) * v.tm1 - v.tm2) * tmH, bp = tmG * hp + v.tm1; v.tm1 = tmG * hp + bp; const lp = tmG * bp + v.tm2; v.tm2 = tmG * bp + lp;"
   " const ah = hp < 0 ? -hp : hp, aa = y < 0 ? -y : y; v.tmEh += (ah - v.tmEh) * (ah > v.tmEh ? tmA : tmR); v.tmEa += (aa - v.tmEa) * (aa > v.tmEa ? tmA : tmR);"
   " const thr = 0.45 * v.tmEa + 1e-7; let tg = v.tmEh > thr ? thr / v.tmEh : 1; if (tg < 0.2) tg = 0.2; y = lp + tmK * Math.sqrt(tg) * bp + tg * hp;"
   " const ay2 = y < 0 ? -y : y; if (ay2 > 0.6) { const ex2 = (ay2 - 0.6) / 0.4; y = (y < 0 ? -1 : 1) * (0.6 + 0.4 * ex2 / (1 + ex2)); }"
   " if (!(v.tm1 === v.tm1) || !(v.tm2 === v.tm2)) { v.tm1 = 0; v.tm2 = 0; v.tmEh = 0; v.tmEa = 0; } }\n"))

if strip(src) != orig: sys.exit('CHECK FAILED: trial 83 without its E1 blocks differs from trial 82')
out = D / 'mosaic-formula-trial-83.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*E1*/'), 'E1 blocks; without them: identical to trial 82')
