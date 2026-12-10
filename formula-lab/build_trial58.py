"""SUPERSEDED by build_trial59.py (the BM sources now build trial 59; this script built the trial-58 file from them).

Trial 58 = trial 57 + the didgeridoo's RHYTHMIC MOUTH: its mouth and voice on a step pattern at Mosaic's SEQ tempo.

MOUTH (RESONANT page, didgeridoo): ON, a pattern (Wah Wah, Oo Ee Ah, Diddly, Dingo Bark, Kookaburra, Gallop, or your own), STEP
(8ths, 8th triplets, 16ths, 16th triplets), LEN (1..16) and a 16-step grid with three rows: VOWEL (oo oh ah eh ee), VOICE (dah gah
bark) and TONGUE (stop, push). Locked to the SEQ while it plays (the hooks see each step's gate; at a downbeat the engine is told which
beat it is, at that sample); without the SEQ the pattern starts on the note. 3 presets (category Elements).

Sources: elements/elements-dsp.js, elements-controller.js, page-builder.js, style.css (their additions are BM blocks in the files)
and elements/presets-mouth.js. Every addition is a marked block, /*F{*//*BM*/ ... /*}F*/ (also in CSS); removing them gives trial 57
byte for byte (checked below). With MOUTH off the didgeridoo renders exactly as in trial 57.
Also: the RESONANT tab gets the on-light (●) WAVE and FORMULA have, while Elements is on.
"""
import pathlib, re, sys

D = pathlib.Path(__file__).resolve().parent
EL = D / 'elements'
src = (D / 'mosaic-formula-trial-57.html').read_text(encoding='utf-8')
orig = src
JS = lambda body: '/*F{*//*BM*/' + body + '/*}F*/'
strip = lambda t: re.sub(r'/\*F\{\*//\*BM\*/.*?/\*\}F\*/', '', t, flags=re.S)
rd = lambda n: (EL / n).read_text(encoding='utf-8')

# 1. the engine, the controller, the page and the styles: each embedded file swapped for its new version (only BM blocks differ)
for name in ('elements-dsp.js', 'elements-controller.js', 'page-builder.js', 'style.css'):
    new = rd(name); old = strip(new)
    if '</script' in new or '</style' in new: sys.exit(f'{name} contains a closing tag')
    n = src.count(old)
    if n != 1: sys.exit(f'{name}: its trial-57 text found {n} times (expected 1)')
    src = src.replace(old, new, 1)

def after(anchor, add):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    src = src.replace(anchor, anchor + add, 1)

# 2. the presets, after the breath presets
presets = rd('presets-mouth.js')
for bad in ('/*}F*/', '</script', '/*F{*/'):
    if bad in presets: sys.exit(f'presets-mouth.js contains {bad!r}')
after('/*F{*//*BA*/,\n' + rd('presets-breath.js') + '\n/*}F*/', JS(',\n' + presets + '\n'))

# 3. the hooks: every SEQ step's gate (with its time) tells Elements where the beat is
after("P.sustain=function(on){const r=o.sustain.apply(this,arguments);safe(()=>E.sustain(on));return r};",
      JS("\nif(typeof P.setGate==='function'){const sg=P.setGate;P.setGate=function(v,time){const r=sg.apply(this,arguments);if(time!==undefined&&time!==null&&E.seqStep)safe(()=>E.seqStep(this,time));return r}}\n"))

if strip(src) != orig: sys.exit('CHECK FAILED: trial 58 without its BM blocks differs from trial 57')
out = D / 'mosaic-formula-trial-58.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*BM*/'), 'BM blocks; without them: identical to trial 57')
