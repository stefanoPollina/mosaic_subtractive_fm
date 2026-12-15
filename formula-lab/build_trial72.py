"""Trial 72 = trial 71 + (tag SU):
- SETUP in the order it is used and level, filling its frame: the engine and the instrument | how it is played (EXCITE) and the body (BODY,
  CONDITIONS or BREATH) | the sound out (TONE · ENHANCE, SPACE); each panel takes its share of its column's height.
- STEP SEQUENCER: in GRID mode each slot is a box, lit (filled to its loudness) when it plays; a step's first box is its stroke (click = on / off),
  the others fingertip ghosts; STROKE (was GHOST STROKE, DUM added) picks what a click adds. Every step that plays has an OFF (✕), right-click
  = off too, and CLEAR ALL. FREE keeps the free lane.
Removing the SU blocks gives trial 71 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
OB = D / 'orb'
src = (D / 'mosaic-formula-trial-71.html').read_text(encoding='utf-8')
orig = src
TAGS = ('SU',)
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
    if n != 1: sys.exit(f'{path.name}: its trial 71 copy found {n} times (expected 1)')
    src = src.replace(old, new, 1)
def at(anchor, add):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    src = src.replace(anchor, anchor + add, 1)
EL = D / 'elements'
swap(EL / 'page-builder.js'); swap(EL / 'style.css')
if strip(src) != orig: sys.exit('CHECK FAILED: trial 72 without its SU blocks differs from trial 71')
out = D / 'mosaic-formula-trial-72.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*SU*/'), 'SU blocks; without them: identical to trial 71')
