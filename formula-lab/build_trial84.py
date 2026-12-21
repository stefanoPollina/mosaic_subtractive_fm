"""Trial 84 = trial 83 + (tag G4): THE GROOVE in the breath phrases (Didj-Speak), all on the HUMAN control (0 = as before).
Repetition stays (it is the groove); what changes is how it is played:
- TIME THAT DRIFTS: a slow, connected push and pull (up to ~0.1 beat at full HUMAN, gliding from one pair of cycles to
  the next), the off syllables leaning ahead or behind (swapping every two cycles), a little scatter, and the entry after a
  breath landing late. HUMAN now reaches about eight times further than before.
- ALTERNATING ACCENTS: strong syllables take turns, and swap every cycle (call and response); a slow swell and fall over
  about four cycles.
- PASSES THAT DIFFER: now and then a ghost syllable is barely touched; vowels shift slightly from pass to pass.
Removing the G4 blocks gives trial 83 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-83.html').read_text(encoding='utf-8')
orig = src
TAGS = ('G4',)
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
    return JS('G4', body)



# where the phrase is, with the drifting feel (HUMAN > 0); the original line stays for HUMAN 0
at("for (let i = 0; i < this.mN; i++) if (this.mPos[i] + bpHash(i, cyc, 0x51) * P.human * 0.035 <= c) idx = i;", JS('G4',
   " if (P.human > 0) { const H = P.human, seg = Math.floor(cyc / 2), d0 = bpHash(0, seg, 0x61) * 2 - 1, d1 = bpHash(0, seg + 1, 0x61) * 2 - 1, lean = ((cyc >> 1) & 1) ? 1 : -1; idx = -1;"
   " for (let i = 0; i < this.mN; i++) { let fr = ((cyc & 1) + this.mPos[i] / this.mCycle) * 0.5; fr = fr * fr * (3 - 2 * fr);"
   " const weak = this.mVel[i] < 0.85, pb = i > 0 && ((Math.floor(this.mCode[i - 1] / 90) % 128) & 4);"
   " const off = H * (0.1 * (d0 + (d1 - d0) * fr) + (weak ? 0.06 * lean : 0) + 0.03 * (bpHash(i, cyc, 0x51) - 0.5)) + (pb ? 0.05 * H : 0);"
   " if (this.mPos[i] + off <= c) idx = i; } }"))
# the syllable as played: alternating accents, the slow arc, the barely-touched ghost, the vowel's small shift
at("v.pTr = (fl & 2) && v.reg < A.regs[1] ? v.reg + 1 : 0;   // a toot: one register up for the syllable\n", JS('G4',
   "        if (P.human > 0) { const H = P.human, strong = v.pV >= 0.85, alt = ((idx + cyc) & 1) ? 1 : -1;"
   " v.pG *= (1 + H * (strong ? 0.4 : 0.16) * alt) * (1 + H * 0.25 * baSin(BA_TAU * cyc / 3.7));"
   " if (!strong && !(v.pFl & 132) && bpHash(idx, cyc, 0xd3) > 1 - 0.3 * H) { v.pV = 0.3; v.pG *= 0.5; }"
   " if (vo > 0) { v.f1T *= 1 + H * 0.1 * (bpHash(idx, cyc, 0xb9) - 0.5); v.f2T *= 1 + H * 0.12 * (bpHash(idx, cyc, 0xc1) - 0.5); } }\n"))

if strip(src) != orig: sys.exit('CHECK FAILED: trial 84 without its G4 blocks differs from trial 83')
out = D / 'mosaic-formula-trial-84.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*G4*/'), 'G4 blocks; without them: identical to trial 83')
