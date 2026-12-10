"""Trial 57 = trial 56 + BREATH & AIR in Resonant Elements (batch 2): two new cores inside the same engine (no new worklet).

  air  air jet + waveguide bore: Native American flute, fujara (overblowing; CASCADE = the rozfuk), shakuhachi (breath noise, meri)
  lip  lip buzz + bore: didgeridoo (vocal-tract vowel, growl, circular-breath PULSE, toot), conch (a few shell resonances)

Breath from velocity / FORCE, pushed by mod wheel, aftertouch and CC2; gestures BLOW SWELL SIGH PULSE CASCADE (GESTURE lane 6..10);
SNAP to the flutes' minor pentatonic with half-hole bends; a BREATH panel; 14 presets (category Elements) with their SPACEs;
SEQ lanes ELEMENTS AIR, OVERBLOW, VIBRATO, VOWEL, GROWL.

Sources: elements/elements-dsp.js, elements-controller.js, page-builder.js (their additions are BA blocks in the files themselves)
and elements/presets-breath.js. Every addition is a marked block, /*F{*//*BA*/ ... /*}F*/; removing them gives trial 56 byte for
byte (checked below), so Mosaic outside them, and the nine earlier instruments, are untouched.
"""
import pathlib, re, sys

D = pathlib.Path(__file__).resolve().parent
EL = D / 'elements'
src = (D / 'mosaic-formula-trial-56.html').read_text(encoding='utf-8')
orig = src
JS = lambda body: '/*F{*//*BA*/' + body + '/*}F*/'
strip = lambda t: re.sub(r'/\*F\{\*//\*BA\*/.*?/\*\}F\*/', '', t, flags=re.S)
rd = lambda n: (EL / n).read_text(encoding='utf-8')

# 1. the engine, the controller and the page: each embedded file is replaced by its new version, whose only changes are BA blocks
for name in ('elements-dsp.js', 'elements-controller.js', 'page-builder.js'):
    new = rd(name); old = strip(new)
    if '</script' in new: sys.exit(f'{name} contains </script')
    n = src.count(old)
    if n != 1: sys.exit(f'{name}: its trial-56 text found {n} times (expected 1)')
    src = src.replace(old, new, 1)

def after(anchor, add):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    src = src.replace(anchor, anchor + add, 1)

# 2. the presets, after the earlier Elements presets
presets = rd('presets-breath.js')
for bad in ('/*}F*/', '</script', '/*F{*/'):
    if bad in presets: sys.exit(f'presets-breath.js contains {bad!r}')
old_presets = rd('presets.js')
after('/*F{*//*RE*/,\n' + old_presets + '\n/*}F*/', JS(',\n' + presets + '\n'))

# 3. SEQ: the GESTURE lane reaches the breath gestures (6..10); the BREATH dials as knob lanes (AUTO menu, group Elements)
i = src.index("AUTO_DESTS.push(...[['level', 'LEVEL', 0, 1.5], ['gesture', 'GESTURE', 0, 5, 1]")
end = src.index('/*}F*/', i) + len('/*}F*/')
src = src[:end] + JS("""
{ const g = AUTO_DESTS.find((d) => d.path === 'elementsLab.gesture'); if (g) g.max = 10; }
AUTO_DESTS.push(...[['air', 'AIR'], ['overblow', 'OVERBLOW'], ['vibrato', 'VIBRATO'], ['vowel', 'VOWEL'], ['growl', 'GROWL']]
  .map(([k, label]) => ({ path: 'elementsLab.' + k, label: 'ELEMENTS ' + label, min: 0, max: 1, group: 'Elements' })));""") + src[end:]

# Mosaic outside the marked blocks: trial 56, byte for byte
if strip(src) != orig: sys.exit('CHECK FAILED: trial 57 without its BA blocks differs from trial 56')
out = D / 'mosaic-formula-trial-57.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*BA*/'), 'BA blocks; without them: identical to trial 56')
