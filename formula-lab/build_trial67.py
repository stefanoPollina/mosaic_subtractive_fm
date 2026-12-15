"""Trial 67 = trial 66 + the QUADRUPLE SPIRAL pad (tag Q4).

SKIN: GRID or QUADRUPLE SPIRAL. The pad turned 45 degrees: four wells (NORTH EAST WEST SOUTH = corners 1-4) on ORB's own corner blend;
the skin's arms swell with each engine's output level and share (no glow, no motion of its own); toward a well's eye = DEPTH (Elements FORCE);
the middle diamond = ETHER (7/8), double-tap it for the CALLBACK; the corner cards become wells. Preset: ORB — Elemental Wells.
Removing the Q4 blocks gives trial 66 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
OB = D / 'orb'
src = (D / 'mosaic-formula-trial-66.html').read_text(encoding='utf-8')
orig = src
TAGS = ('Q4', 'ST')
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
    if n != 1: sys.exit(f'{path.name}: its trial 66 copy found {n} times (expected 1)')
    src = src.replace(old, new, 1)
def at(anchor, add):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    src = src.replace(anchor, anchor + add, 1)
swap(OB / 'orb-core.js'); swap(OB / 'orb.js'); swap(OB / 'orb-page.js')
WP = (OB / 'wells_preset.js').read_text(encoding='utf-8')
if '/*}F*/' in WP or '</script' in WP: sys.exit('wells_preset.js contains a marker')
SP = (OB / 'style_presets.js').read_text(encoding='utf-8')
at(',\n' + SP + '/*}F*/', JS('Q4', ',\n' + WP))
if strip(src) != orig: sys.exit('CHECK FAILED: trial 67 without its Q4 / ST blocks differs from trial 66')
out = D / 'mosaic-formula-trial-67.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*Q4*/'), 'Q4 /', src.count('/*F{*//*ST*/'), 'ST blocks; without them: identical to trial 66')
