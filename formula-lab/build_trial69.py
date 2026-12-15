"""Trial 69 = trial 68 + RUN WITH SEQ, the psy kits and the QUADRUPLE SPIRAL path (tag Q9).

Elements RHYTHM: RUN WITH SEQ (plays whenever the SEQ plays, on NOTE, no key; the keys and the SEQ's notes leave the drum alone) and KICK ON CENTRE
(LOW only under the centre strokes: a kit off one drum). Presets: the first Full-On Psy renamed Deep Bass Drone; a new Full-On Psy from the reference
grid (kit + rolling bass), Psy Gallop, Psy 303 Hook; kits for Psybreaks Acid and Steppers Skank. ORB: the QUADRUPLE SPIRAL as a path (the skin's
own arms) and Elemental Journey. Removing the Q9 blocks gives trial 68 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
OB = D / 'orb'
src = (D / 'mosaic-formula-trial-68.html').read_text(encoding='utf-8')
orig = src
TAGS = ('Q9',)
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
    if n != 1: sys.exit(f'{path.name}: its trial 68 copy found {n} times (expected 1)')
    src = src.replace(old, new, 1)
def at(anchor, add):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    src = src.replace(anchor, anchor + add, 1)
EL = D / 'elements'
for n in ('elements-dsp.js', 'elements-controller.js', 'page-builder.js'): swap(EL / n)
swap(OB / 'orb-core.js'); swap(OB / 'orb-page.js')
KIT = (OB / 'psy_kits.js').read_text(encoding='utf-8'); PP = (OB / 'psy_presets.js').read_text(encoding='utf-8'); WP = (OB / 'wells_preset.js').read_text(encoding='utf-8')
for n, t in (('psy_kits', KIT), ('psy_presets', PP)):
    if '/*}F*/' in t or '</script' in t: sys.exit(n + ' contains a marker')
at("// trial 66: the ORB chip\n/*}F*/", JS('Q9', "  { const f = typeof Q9_KIT !== 'undefined' && Q9_KIT.fix[state.name]; if (f) f(state); }   // trial 69: the kits; the first Full-On Psy renamed\n"))
i = src.index('function preset(name, edit) {'); src = src[:i] + JS('Q9', KIT + '\n') + src[i:]
at(',\n' + WP + '/*}F*/', JS('Q9', ',\n' + PP))
if strip(src) != orig: sys.exit('CHECK FAILED: trial 69 without its Q9 blocks differs from trial 68')
out = D / 'mosaic-formula-trial-69.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*Q9*/'), 'Q9 blocks; without them: identical to trial 68')
