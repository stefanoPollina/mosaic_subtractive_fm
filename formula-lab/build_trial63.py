"""Trial 63 = trial 62 + RHYTHMS (tag RY).

Hold a key on a struck instrument with RHYTHM on and it plays a rhythm on that note, locked to the SEQ (or from the key): the Journey
Pulse, the Heartbeat, gallops, 6/8 flow, odd meters, syncopated accents, call & response... written as strokes (DUM DUB TA TI KA TEK M)
that each land on their own place on the head, placed to the millisecond (>15 late, <10 early, ~ flam, * ruff, _ muted), HUMAN drift in ms,
the ACCEL wave, a session TIMER and the CALLBACK. The engine plays arrays (the plugin reads the same); the page parses the text.
The ORB's preset corners take a rhythm whole from the leading corner. Removing the RY blocks gives trial 62 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
OB = D / 'orb'
src = (D / 'mosaic-formula-trial-62.html').read_text(encoding='utf-8')
orig = src
JS = lambda body: '/*F{*//*RY*/' + body + '/*}F*/'
def strip(t):
    out, i = [], 0
    while True:
        j = t.find('/*F{*//*RY*/', i)
        if j < 0: out.append(t[i:]); return ''.join(out)
        out.append(t[i:j]); k = t.find('/*}F*/', j)
        if k < 0: sys.exit('unclosed RY block')
        i = k + 6
def swap(path):
    global src
    new = path.read_text(encoding='utf-8'); old = strip(new)
    n = src.count(old)
    if n != 1: sys.exit(f'{path.name}: its trial 62 copy found {n} times (expected 1)')
    src = src.replace(old, new, 1)
def at(anchor, add):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    src = src.replace(anchor, anchor + add, 1)
EL = D / 'elements'
for n in ('elements-dsp.js', 'elements-controller.js', 'page-builder.js', 'presets.js', 'style.css'): swap(EL / n)
swap(OB / 'orb.js'); swap(OB / 'orb-page.js')
# the RHYTHM lanes: on/off and HUMAN record into SEQ knob lanes; CALLBACK is a counter (any lane step that moves it calls back)
at("  .map(([k, label]) => ({ path: 'elementsLab.' + k, label: 'ELEMENTS ' + label, min: 0, max: 1, group: 'Elements' })));\n{ const m = AUTO_DESTS.find((d) => d.path === 'elementsLab.damp'); if (m) m.label = 'ELEMENTS MUTE'; }/*}F*/", JS("\nAUTO_DESTS.push({ path: 'elementsLab.rHuman', label: 'ELEMENTS RHYTHM HUMAN', min: 0, max: 1, group: 'Elements' }, { path: 'elementsLab.rhythm', label: 'ELEMENTS RHYTHM ON', min: 0, max: 1, step: 1, group: 'Elements' }, { path: 'elementsLab.rSel', label: 'ELEMENTS RHYTHM', min: 0, max: 13, step: 1, group: 'Elements' });"))
RP = (D / 'elements' / 'rhythm_presets.js').read_text(encoding='utf-8')
if '/*}F*/' in RP or '</script' in RP: sys.exit('rhythm_presets.js contains a marker')
at("names: ['Centre heartbeat', 'Wood body', 'Rim slap', 'Rattles on the back'] } };\n    })];\n  })()", JS(',\n' + RP))

if strip(src) != orig: sys.exit('CHECK FAILED: trial 63 without its RY blocks differs from trial 62')
out = D / 'mosaic-formula-trial-63.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*RY*/'), 'RY blocks; without them: identical to trial 62')
