"""Trial 70 = trial 69 + the STEP SEQUENCER GRID (tag SG): each step split into 16, 8, 4 or 2 slots, the lane snapping to them
(click a slot = a ghost, click again = gone), QUANTISE, and FREE (the free groove, to the ms). Removing the SG blocks gives trial 69 byte for byte (checked).
"""
_old_doc = """

Elements RHYTHM: RUN WITH SEQ (plays whenever the SEQ plays, on NOTE, no key; the keys and the SEQ's notes leave the drum alone) and KICK ON CENTRE
(LOW only under the centre strokes: a kit off one drum). Presets: the first Full-On Psy renamed Deep Bass Drone; a new Full-On Psy from the reference
grid (kit + rolling bass), Psy Gallop, Psy 303 Hook; kits for Psybreaks Acid and Steppers Skank. ORB: the QUADRUPLE SPIRAL as a path (the skin's
own arms) and Elemental Journey. Removing the Q9 blocks gives trial 68 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
OB = D / 'orb'
src = (D / 'mosaic-formula-trial-69.html').read_text(encoding='utf-8')
orig = src
TAGS = ('SG',)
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
    if n != 1: sys.exit(f'{path.name}: its trial 69 copy found {n} times (expected 1)')
    src = src.replace(old, new, 1)
def at(anchor, add):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    src = src.replace(anchor, anchor + add, 1)
EL = D / 'elements'
swap(EL / 'page-builder.js')
if strip(src) != orig: sys.exit('CHECK FAILED: trial 70 without its SG blocks differs from trial 69')
out = D / 'mosaic-formula-trial-70.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*SG*/'), 'SG blocks; without them: identical to trial 69')
