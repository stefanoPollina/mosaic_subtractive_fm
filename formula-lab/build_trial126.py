"""Trial 126 = trial 125 + (tag P6): ORB FX's fourth starter corner is DRIP ECHO (SHIMMER HALL is out, at the owner's request).
DRIP ECHO: MOSAIC FILTER in DRIP rain mode (cutoff 900 Hz, resonance 0.68, mix 0.6, guard 0.4), a dotted ping-pong (3/16, feedback 0.5,
mix 0.32) and a little reverb (0.18). It replaces SHIMMER HALL wherever the starters appear: the corners a fresh ORB FX starts with, the
starters in the corner picker and the HANDS-ON 'Starters' bank. A saved ORB FX session keeps the corners it has.
Removing the P6 blocks gives trial 125 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-125.html').read_text(encoding='utf-8')
orig = src
TAG = 'P6'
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
# right after the starters are defined, before anything uses them
at("      const starter = (i) => Object.assign(STD(), cp(STARTERS[i][2]));",
   B("      STARTERS[3] = ['DRIP ECHO', 'drip filter · ping-pong', { mfOn: true, mfType: 'drip', mfMode: 'rain', mfCut: 900, mfRes: 0.68, mfMix: 0.6, mfGuard: 0.4, mfPing: 0.8, mfBubble: 0.55, ppOn: true, ppSync: '3/16', ppFb: 0.5, ppMix: 0.32, reverbWet: 0.18 }];   // trial 126: SHIMMER HALL out\n"), cut=0)
if strip(src) != orig: sys.exit('CHECK FAILED: trial 126 without its P6 blocks differs from trial 125')
(D / 'mosaic-formula-trial-126.html').write_text(src, encoding='utf-8'); print('wrote trial 126', len(src))
