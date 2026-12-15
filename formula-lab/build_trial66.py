"""Trial 66 = trial 65 + the SACRED shapes and the ORB style presets (tag SL).

ORB: seven SACRED shapes (Seed of Life, Vesica Stack, Twisted Ring, Nautilus, Spirit Vortex, Whirlpool, Pinwheel) with BLOOM, BREATHE and
PETALS; six spirals off the menu (Vogel, Doyle, hyperbolic, helix, Nielsen, Doppler: a patch that has one still shows and plays it).
Presets: every 'ORB — ' preset in the ORB category (its own chip in the bank), an ORB PRESETS menu on the ORB page, and seven style
presets (Full-On Psy, Psybreaks Acid, Psydub Garden, Steppers Skank, One Drop Ritual, Kirtan, Devotional Bloom).
Removing the SL blocks gives trial 65 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
OB = D / 'orb'
src = (D / 'mosaic-formula-trial-65.html').read_text(encoding='utf-8')
orig = src
TAGS = ('SL',)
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
    if n != 1: sys.exit(f'{path.name}: its trial 65 copy found {n} times (expected 1)')
    src = src.replace(old, new, 1)
def at(anchor, add):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    src = src.replace(anchor, anchor + add, 1)
swap(OB / 'orb-core.js'); swap(OB / 'orb-page.js')
# every 'ORB — ' preset goes in the ORB category
at("  state.name = name;\n  edit(state);\n", JS('SL', "  if (/^ORB — /.test(name)) state.category = 'ORB';   // trial 66: the ORB chip\n"))
SP = (OB / 'style_presets.js').read_text(encoding='utf-8')
if '/*}F*/' in SP or '</script' in SP: sys.exit('style_presets.js contains a marker')
OPR = (OB / 'rollout_presets.js').read_text(encoding='utf-8')
at(',\n' + OPR + '/*}F*/', JS('SL', ',\n' + SP))
if strip(src) != orig: sys.exit('CHECK FAILED: trial 66 without its SL blocks differs from trial 65')
out = D / 'mosaic-formula-trial-66.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*SL*/'), 'SL blocks; without them: identical to trial 65')
