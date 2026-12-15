"""Trial 68 = trial 67 + LIVING STARS, STAR SHAPE per corner and the CELESTIAL EYE at ETHER (tag S8).

STAR view: each corner's star {n/m} (its own menu; a warning when two stand on the same points), filled, its whole shape moving with its engine:
the points with the spectrum (mirrored), the valleys sharper on hits and rounder when steady, the edges bowing with the mids, a twist with the
brightness, the size its share. QUADRUPLE SPIRAL: the eye at ETHER, looking back at the point, three deep. Visual only: no sound changes.
Removing the S8 blocks gives trial 67 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
OB = D / 'orb'
src = (D / 'mosaic-formula-trial-67.html').read_text(encoding='utf-8')
orig = src
TAGS = ('S8',)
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
def swap(path):
    global src
    new = path.read_text(encoding='utf-8').rstrip('\n'); old = strip(new)
    n = src.count(old)
    if n != 1: sys.exit(f'{path.name}: its trial 67 copy found {n} times (expected 1)')
    src = src.replace(old, new, 1)
def at(anchor, add):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    src = src.replace(anchor, anchor + add, 1)
swap(OB / 'orb-core.js'); swap(OB / 'orb-page.js')
if strip(src) != orig: sys.exit('CHECK FAILED: trial 68 without its S8 blocks differs from trial 67')
out = D / 'mosaic-formula-trial-68.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*S8*/'), 'S8 blocks; without them: identical to trial 67')
