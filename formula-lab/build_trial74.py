"""Trial 74 = trial 72 + (tag OX). (Trial 73, the page-names panel, is on hold; this builds on the live trial 72.)
- ORB FX: PRESET CORNERS gains FX BUS. Each corner holds a whole FX bus (a Bus scene laid over a dry bus, any preset's FX, or
  CAPTURE of the bus as it is now) and the point morphs the bus between them. An effect on in some corners and off in others
  fades its mix with their share instead of switching; its other settings come only from the corners that use it.
- FX STARTER: Dry, Dub Space, Ambient Wash and Lo-Fi Tape in the corners, PRESETS ON, ORBIT on.
Removing the OX blocks gives trial 72 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
OB = D / 'orb'
src = (D / 'mosaic-formula-trial-72.html').read_text(encoding='utf-8')
orig = src
TAGS = ('OX',)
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
    if n != 1: sys.exit(f'{path.name}: its trial 72 copy found {n} times (expected 1)')
    src = src.replace(old, new, 1)
def at(anchor, add):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    src = src.replace(anchor, anchor + add, 1)
swap(OB / 'orb.js'); swap(OB / 'orb-page.js')
if strip(src) != orig: sys.exit('CHECK FAILED: trial 74 without its OX blocks differs from trial 72')
out = D / 'mosaic-formula-trial-74.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*OX*/'), 'OX blocks; without them: identical to trial 72')
