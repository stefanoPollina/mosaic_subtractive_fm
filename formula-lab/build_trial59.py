"""Trial 59 = trial 57 + BREATH PHRASES: every breath instrument articulated like a drummer's bols, in DIDJ-SPEAK (supersedes trial 58).

PHRASE panel (RESONANT page, every breath instrument): PHRASE on, a phrase menu (33 built in), RHYTHM (BEATS: each | group fills a
beat; STEPS: each syllable a step, | only groups them, for 7/8, 9/8, 10/8, 11/8), STEP, HUMANIZE, the phrase as text with its key,
the syllables as chips (lit as they sound) and a grid view (STROKE, VOWEL, EXTRA) that edits the text.
Strokes T D (tongue), K G (throat, with a bounce), P B (cheek pop), W Y (glides), R (roll); vowels oo oh aw uh ah eh ih ee (the
didgeridoo's formants, elsewhere the breath's colour); CAPS voice, ! toot, * circular breath, [Silence], ~ holds, (annotations).
Locked to the SEQ while it plays (the hooks see each step's gate; at a downbeat the engine gets the beat at that sample); without the
SEQ the phrase starts on the note. 10 presets (category Elements). The RESONANT tab's on-light.

Sources: elements/elements-dsp.js, elements-controller.js, page-builder.js, style.css (their additions are BM blocks in the files)
and elements/presets-mouth.js. Every addition is a marked block, /*F{*//*BM*/ ... /*}F*/; removing them gives trial 57 byte for
byte (checked below). With PHRASE off every instrument renders exactly as in trial 57.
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

if strip(src) != orig: sys.exit('CHECK FAILED: trial 59 without its BM blocks differs from trial 57')
out = D / 'mosaic-formula-trial-59.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*BM*/'), 'BM blocks; without them: identical to trial 57')
