"""Trial 64 = trial 63 + ENHANCE per instrument, as an EQ bus (tag EQ) + the RHYTHM page and its STEP SEQUENCER with micro ghosts (tag GS).

EQ: ENHANCE is a channel strip per instrument (each keeps its own LOW, LVL, SKIN, PRESENCE, WARMTH, TAIL; a new one starts flat), and
every dial works on every instrument: 808 / KICK / SUB on the breath and particle ones, TAIL on the breath ones.
GS: RHYTHM and PHRASE move to their own RHYTHM page; the STEP SEQUENCER (a cell per step, the micro lane to the ms) edits the same text
as the RHYTHM line; micro ghosts DUM+(ta)>40@20 (fingertip strokes that add to the ring), @N loudness, GHOST / G-LVL / G-FEEL / G-DIV.
Removing the EQ and GS blocks gives trial 63 byte for byte (checked).
"""
import pathlib, sys, re
D = pathlib.Path(__file__).resolve().parent
EL, OB = D / 'elements', D / 'orb'
src = (D / 'mosaic-formula-trial-63.html').read_text(encoding='utf-8')
orig = src
TAGS = ('EQ', 'GS')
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
    new = path.read_text(encoding='utf-8'); old = strip(new)
    n = src.count(old)
    if n != 1: sys.exit(f'{path.name}: its trial 63 copy found {n} times (expected 1)')
    src = src.replace(old, new, 1)
def at(anchor, add):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    src = src.replace(anchor, anchor + add, 1)
for n in ('elements-dsp.js', 'elements-controller.js', 'page-builder.js', 'style.css'): swap(EL / n)
# the GHOST dials record into SEQ knob lanes
at("{ path: 'elementsLab.rSel', label: 'ELEMENTS RHYTHM', min: 0, max: 13, step: 1, group: 'Elements' });/*}F*/",
   JS('GS', "\nAUTO_DESTS.push({ path: 'elementsLab.rGhost', label: 'ELEMENTS GHOST', min: 0, max: 1, group: 'Elements' }, { path: 'elementsLab.rGhLvl', label: 'ELEMENTS GHOST LVL', min: 0, max: 1, group: 'Elements' }, { path: 'elementsLab.rGhFeel', label: 'ELEMENTS GHOST FEEL', min: -40, max: 40, group: 'Elements' });"))
if strip(src) != orig: sys.exit('CHECK FAILED: trial 64 without its EQ/GS blocks differs from trial 63')
out = D / 'mosaic-formula-trial-64.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', ', '.join(f"{src.count('/*F{*//*' + t + '*/')} {t}" for t in TAGS), 'blocks; without them: identical to trial 63')
