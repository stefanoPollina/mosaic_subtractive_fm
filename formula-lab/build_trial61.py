"""Trial 61 = trial 60 + DRUMS & VOICING (Resonant Elements).

1. The frame / shamanic drum's high click is gone: the skin slap (the beater brushing the skin) keeps its 200-800 Hz band but no
   longer leaks noise into the hi-hat range (above 2 kHz: -57 dB, was -35 dB). BRIGHT (engine param, off by default) gives the old
   voicing bit for bit.
2. CONDITIONS on skin drums: HEAT (cold .. too hot: dries and tightens the rawhide), DAMP (parched .. soaked: slackens it, soaks up
   the highs, a dead thud), HIDE (deer, goat, calf, elk, horse, buffalo: thin and quick .. thick, low and long). A membrane's modes
   go as sqrt(tension / mass per area); every dial at its default multiplies by exactly 1. BODY's DAMP (a hand muting it on release)
   reads MUTE now (same control, same patches). HEAT, DAMP and HIDE record into SEQ knob lanes.

Every change is a marked block (/*F{*//*DV*/ ... /*}F*/) inside the Elements sources; this script swaps the trial 60 copies of
elements-dsp.js, elements-controller.js and page-builder.js in the page for the new ones and adds the SEQ lanes. Removing the DV
blocks gives trial 60 byte for byte (checked below).
"""
import json, pathlib, re, sys

D = pathlib.Path(__file__).resolve().parent
E = D / 'elements'
src = (D / 'mosaic-formula-trial-60.html').read_text(encoding='utf-8')
orig = src
JS = lambda body: '/*F{*//*DV*/' + body + '/*}F*/'

def strip(t):
    """remove every DV block (they may hold other F blocks' markers only as text, never nested blocks)"""
    out, i = [], 0
    while True:
        j = t.find('/*F{*//*DV*/', i)
        if j < 0: out.append(t[i:]); return ''.join(out)
        out.append(t[i:j]); k = t.find('/*}F*/', j)
        if k < 0: sys.exit('unclosed DV block')
        i = k + 6

def swap(name):
    """the new file in place of its trial 60 copy (found by stripping the new file's DV blocks)"""
    global src
    new = (E / name).read_text(encoding='utf-8')
    old = strip(new)
    n = src.count(old)
    if n != 1: sys.exit(f'{name}: its trial 60 copy found {n} times (expected 1)')
    src = src.replace(old, new, 1)

def at(anchor, add):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    src = src.replace(anchor, anchor + add, 1)

for n in ('elements-dsp.js', 'elements-controller.js', 'page-builder.js', 'presets.js', 'presets-breath.js', 'style.css'): swap(n)
# the SEQ knob lanes: HEAT, DAMP, HIDE; BODY's DAMP lane reads MUTE
at("  .map(([k, label, min, max]) => ({ path: 'orb.' + k, label: 'ORB ' + label, min, max, group: 'ORB' })));/*}F*/",
   JS("\nAUTO_DESTS.push(...[['heat', 'HEAT'], ['wet', 'DAMP'], ['hide', 'HIDE'], ['lowAmt', 'LOW'], ['skin', 'SKIN'], ['presence', 'PRESENCE'], ['warmth', 'WARMTH'], ['tail', 'TAIL'], ['rsWet', 'ROOM REVERB'], ['rsSize', 'ROOM DECAY'], ['rsEcho', 'ROOM ECHO'], ['rsTone', 'ROOM TONE']]\n"
      "  .map(([k, label]) => ({ path: 'elementsLab.' + k, label: 'ELEMENTS ' + label, min: 0, max: 1, group: 'Elements' })));\n"
      "{ const m = AUTO_DESTS.find((d) => d.path === 'elementsLab.damp'); if (m) m.label = 'ELEMENTS MUTE'; }"))

# the MOD matrix: HEAT, DAMP and HIDE as destinations (three more slots after the 17 of route 11, so nothing routed moves); Elements Damp reads Mute
def inner(anchor, add_after_text, ins):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    src = src.replace(anchor, anchor.replace(add_after_text, add_after_text + ins, 1), 1)
inner("wtlevel: 16 }; ", "wtlevel: 16", JS(", elheat: 17, elwet: 18, elhide: 19"))
inner("new Float64Array(17)))[XI_D[dest]]", "Float64Array(17", JS(" + 3"))
at("SOURCES.push(['ellevel', 'Elements Level']);/*}F*/", JS(" DESTS.push(['elheat', 'Elements Heat'], ['elwet', 'Elements Damp'], ['elhide', 'Elements Hide']); { const d = DESTS.find((x) => x[0] === 'eldamp'); if (d) d[1] = 'Elements Mute'; }"))
inner("let xiEl = XI_EL.map(() => 0), xiElBase", "let xiEl", "")
src = src.replace("let xiEl = XI_EL.map(() => 0), xiElBase", JS("XI_EL.push('heat', 'wet', 'hide'); ") + "let xiEl = XI_EL.map(() => 0), xiElBase", 1)
inner("el = XI_EL.map((_, i) => (x ? x[i] : 0));", "x[i", JS(" < 10 ? i : i + 7"))
inner("x[XI_EL.length + i]", "XI_EL.length", JS(" - 3"))

# the Formula library (BQ): three drum formulas (pure data: the preset menu, BANK search, ORB corners and recents pick them up)
BQ_DRUMS = json.loads((E / 'formula_drums.json').read_text(encoding='utf-8'))
for q in BQ_DRUMS:
    for bad in ('/*', '*/', '</script'):
        if bad in json.dumps(q): sys.exit('formula entry contains ' + bad)
# after the last entry, so no saved patch's formula number moves; the matrix (MX0 .. MXE, 24 variants each) gets an end, so these are not read as matrix variants
inner('"k":0}],BQR=', '"k":0}', JS(''.join(',' + json.dumps(q, ensure_ascii=False, separators=(',', ':')) for q in BQ_DRUMS)))
inner("let BQ0=1e9,MX0=1e9;", "MX0=1e9", JS(",MXE=1e9"))
inner("MX0=BQ0+BQ.findIndex(P=>P.f==='Boutique · Matrix');", "'Boutique · Matrix');", JS("{let j=BQ.length;while(j>0&&BQ[j-1].f!=='Boutique · Matrix')j--;MXE=BQ0+j;}"))
for a, t, ins in [("filter(i=>!(i>=MX0&&(i-MX0)%24)", "i>=MX0", "&&i<MXE"),
                  ("i>=MX0?'Matrix · 24 variants each'", "i>=MX0", "&&i<MXE"),
                  ("escapeNote(i>=MX0?names[i].split", "i>=MX0", "&&i<MXE"),
                  ("(libCur>=MX0&&ids.includes(", "libCur>=MX0", "&&libCur<MXE"),
                  ("(MX0<1e9?(names.length-MX0)/24*23:0)", "(names.length", "-(names.length-MXE)"),
                  ("if(typeof i==='number'&&i>=MX0)i=MX0+", "i>=MX0", "&&i<MXE"),
                  ("return v>=MX0?names[v].split", "v>=MX0", "&&v<MXE"),
                  ("function isMx(f){return f>=MX0&&f<names.length}", "f<names.length", "&&f<MXE")]:
    inner(a, t, JS(ins))

# MOSAIC's own synth: two shamanic drum patches at the end of FACTORY (Percussion)
MD = (E / 'mosaic_drums.js').read_text(encoding='utf-8')
for bad in ('/*}F*/', '</script'):
    if bad in MD: sys.exit('mosaic_drums.js contains ' + bad)
at("    P('Conch — Pumping Call', 'conch', 'Trance Pump', { excite: 'blow', force: 0.6, human: 0.3 }, 'open')\n  ];\n})()\n\n/*}F*/", JS(',\n' + MD))

if strip(src) != orig: sys.exit('CHECK FAILED: trial 61 without its DV blocks differs from trial 60')
out = D / 'mosaic-formula-trial-61.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*DV*/'), 'DV blocks; without them: identical to trial 60')
