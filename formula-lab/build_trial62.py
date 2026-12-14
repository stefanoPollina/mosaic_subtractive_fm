"""Trial 62 = trial 61 + PRESET CORNERS on the ORB (tag PC).

PRESETS ON puts a preset of one engine (MOSAIC's layers, WT, FORMULA or ELEMENTS) in each of the ORB's corners; the point (dragged, or
travelling along its path, locked to the SEQ) morphs that engine's settings between them: numbers glide by the corners' equal-power
shares, everything else comes from the leading corner. Each corner card: LOAD a factory preset, CAPTURE the sound as it is, CLEAR.
ORB ON (the engine mix) is untouched and can be on too; the plugin's mixer is unaffected (the morph is written into the patch).
First example: ORB — Shamanic Drum Zones (Elements: centre heartbeat, wood body, rim slap, rattles; a rose orbit; a heartbeat SEQ).
Sources: orb/orb.js, orb/orb-page.js, orb/orb.css, orb/orb_presets.js. Removing the PC blocks gives trial 61 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
OB = D / 'orb'
src = (D / 'mosaic-formula-trial-61.html').read_text(encoding='utf-8')
orig = src
JS = lambda body: '/*F{*//*PC*/' + body + '/*}F*/'
def strip(t):
    out, i = [], 0
    while True:
        j = t.find('/*F{*//*PC*/', i)
        if j < 0: out.append(t[i:]); return ''.join(out)
        out.append(t[i:j]); k = t.find('/*}F*/', j)
        if k < 0: sys.exit('unclosed PC block')
        i = k + 6
def swap(path):
    global src
    new = path.read_text(encoding='utf-8'); old = strip(new)
    n = src.count(old)
    if n != 1: sys.exit(f'{path.name}: its trial 61 copy found {n} times (expected 1)')
    src = src.replace(old, new, 1)
def at(anchor, add):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    src = src.replace(anchor, anchor + add, 1)
for n in ('orb.js', 'orb-page.js', 'orb.css'): swap(OB / n)
PR = (OB / 'orb_presets.js').read_text(encoding='utf-8')
if '/*}F*/' in PR or '</script' in PR: sys.exit('orb_presets.js contains a marker')
# after trial 61's MOSAIC / Formula drum patches, at the end of FACTORY
at("level: 0.9, coef: 0.5, pan: 0, direction: 'forward', on: true }] };\n  })\n", JS(',\n' + PR))
if strip(src) != orig: sys.exit('CHECK FAILED: trial 62 without its PC blocks differs from trial 61')
out = D / 'mosaic-formula-trial-62.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*PC*/'), 'PC blocks; without them: identical to trial 61')
