"""Trial 53 = trial 52 + RESONANT ELEMENTS.

Every addition is a marked block, /*F{*//*RE*/ ... /*}F*/ in scripts and <!--F{--><!--RE--> ... <!--}F--> in HTML, inserted at
an anchor that occurs exactly once. Removing the RE blocks gives trial 52 byte for byte (checked below), so Mosaic outside
them is untouched. Sources: elements/ (the engine, its controller, the page, hooks, presets, styles).
"""
import pathlib, re, sys

D = pathlib.Path(__file__).resolve().parent
EL = D / 'elements'
src = (D / 'mosaic-formula-trial-52.html').read_text(encoding='utf-8')
orig = src
rd = lambda n: (EL / n).read_text(encoding='utf-8')
dsp, ctl, page, hooks, presets, css = rd('elements-dsp.js'), rd('elements-controller.js'), rd('page-builder.js'), rd('hooks.js'), rd('presets.js'), rd('style.css')
for name, text in (('dsp', dsp), ('controller', ctl), ('page', page), ('hooks', hooks), ('presets', presets), ('css', css)):
    for bad in ('/*}F*/', '<!--}F-->', '</script', '/*F{*/', '<!--F{-->'):
        if bad in text: sys.exit(f'{name} contains {bad!r}: it would break the marked blocks')

JS = lambda body: '/*F{*//*RE*/' + body + '/*}F*/'
HT = lambda body: '<!--F{--><!--RE-->' + body + '<!--}F-->'

def after(anchor, add):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:70]!r}')
    src = src.replace(anchor, anchor + add, 1)

def before(anchor, add):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:70]!r}')
    src = src.replace(anchor, add + anchor, 1)

# 1. the engine (also the AudioWorklet's source), its controller and the page's styles: in <head>, after Formula's engine
fe = src.index('<script id="formula-engine">')
end = src.index('</script><!--}F-->', fe) + len('</script><!--}F-->')
head = HT('<style id="elements-style">\n' + css + '</style><script id="elements-dsp">\n' + dsp + '</script>'
          '<script id="elements-controller">\nwindow.__RE_DSP_SRC = document.getElementById(\'elements-dsp\').textContent;\n' + ctl + '</script>')
src = src[:end] + head + src[end:]

# 2. the tab, its sub-label, the page, its icon
after("/*F{*/['formula', 'FORMULA'], /*}F*/", JS("['elements', 'RESONANT'], "))
after("/*F{*/, formula: 'Theorem'/*}F*/", JS(", elements: 'Elements'"))
after("buildBank()/*F{*/, buildFormulaPage()/*}F*/", JS(', buildElementsPage()'))
after("    return pageNode;\n  }\n/*}F*/", JS('\n' + page))
after("/*F{*/ pageIcon(id);/*}F*/", JS(' elementsIcon(id);'))

# 3. its settings in the patch: read before it exists (the live settings), created on the first change, kept by normalize
gp = "  function getPath(path) {\n    if(path.startsWith('wtLab.')&&!state.wtLab)state.wtLab=clone(MosaicWT.S);"
after(gp, JS("\n    if (path.startsWith('elementsLab.') && !state.elementsLab && window.MosaicElements) return window.MosaicElements.S[path.slice(12)];"))
sp = "  function setPath(path, value) {\n    if(path.startsWith('wtLab.')&&!state.wtLab)state.wtLab=clone(MosaicWT.S);"
after(sp, JS("\n    if (path.startsWith('elementsLab.') && !state.elementsLab && window.MosaicElements) state.elementsLab = clone(window.MosaicElements.S);"))
after("if (input && input.formulaLab && typeof input.formulaLab === 'object') n.formulaLab = JSON.parse(JSON.stringify(input.formulaLab));/*}F*/",
      JS("if (input && input.elementsLab && typeof input.elementsLab === 'object') n.elementsLab = JSON.parse(JSON.stringify(input.elementsLab));"))

# 3b. its knobs in SEQ's knob lanes (AUTO menu, group Elements): recorded with ARM, played back live
after("  { path: 'master', label: 'VOLUME', min: 0, max: 1 }\n];", JS("""
AUTO_DESTS.push(...[['level', 'LEVEL', 0, 1.5], ['gesture', 'GESTURE', 0, 5, 1], ['sceneN', 'SCENE', 0, 5, 1], ['cutoff', 'CUTOFF', 0, 1], ['reso', 'RESO', 0, 1], ['force', 'FORCE', 0, 1], ['rate', 'RATE', 0, 1], ['octave', 'OCTAVE', -3, 2, 1], ['size', 'SIZE', 0, 1],
  ['material', 'MATERIAL', 0, 1], ['decay', 'DECAY', 0, 1], ['position', 'POSITION', 0, 1], ['damp', 'DAMP', 0, 1], ['beat', 'BEAT', 0, 1], ['water', 'WATER', 0, 1]]
  .map(([k, label, min, max, step]) => Object.assign({ path: 'elementsLab.' + k, label: 'ELEMENTS ' + label, min, max, group: 'Elements' }, step ? { step } : {})));"""))

# 4. the presets (category Elements) and its icon in the preset drop-down
before("\n];\n\nconst BANK = [];", JS(',\n' + presets + '\n'))
new_cat = re.search(r"    'New': \[18, '[^']*'\],/\*\}F\*/", src)
if not new_cat: sys.exit('preset drop-down: New category not found')
after(new_cat.group(0), JS("\n    'Elements': [150, '<circle cx=\"10\" cy=\"10\" r=\"1.6\"/><circle cx=\"10\" cy=\"10\" r=\"4.6\" opacity=\".8\"/><circle cx=\"10\" cy=\"10\" r=\"7.6\" opacity=\".45\"/>'],"))

# 5. the hooks, after Formula's
fh = src.index('<script id="formula-hooks">')
end = src.index('</script><!--}F-->', fh) + len('</script><!--}F-->')
src = src[:end] + HT('<script id="elements-hooks">' + hooks + '</script>') + src[end:]

# Mosaic outside the marked blocks: trial 52, byte for byte
stripped = re.sub(r'/\*F\{\*//\*RE\*/.*?/\*\}F\*/', '', src, flags=re.S)
stripped = re.sub(r'<!--F\{--><!--RE-->.*?<!--\}F-->', '', stripped, flags=re.S)
if stripped != orig: sys.exit('CHECK FAILED: trial 53 without its RE blocks differs from trial 52')
out = D / 'mosaic-formula-trial-53.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*RE*/') + src.count('<!--F{--><!--RE-->'), 'RE blocks; without them: identical to trial 52')
