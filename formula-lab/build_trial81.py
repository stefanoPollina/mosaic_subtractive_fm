"""Trial 81 = trial 80 + (tag O1): OLD SKOOL shows every scene's presets.
Typing "oldskool" in the bank search opened the OLD SKOOL panel but kept any filter already set (a group chip such as LFO SEQ,
FAV, the rating, the source, the USER or TABLE bank), so the scenes showed only the overlap. Now, the moment the panel opens,
the bank snaps to ALL: group ALL, FAV off, ANY rating, ALL SOURCES, bank ALL. Clearing the search leaves those as they are.
Removing the O1 blocks gives trial 80 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-80.html').read_text(encoding='utf-8')
orig = src
TAGS = ('O1',)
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
def at(anchor, add, cut=None):
    """insert add after anchor (or after its first `cut` characters)"""
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    i = src.find(anchor) + (len(anchor) if cut is None else cut)
    src = src[:i] + add + src[i:]
def W(body):   # a block inside the worklet's source string: one line, no double quotes, no backslashes
    if '"' in body or '\\' in body or '\n' in body: sys.exit('worklet block must be one line with no " or \\')
    return JS('O1', body)

at("const entries = bankEntries(); bankView = entries; oldskoolRender(entries); const egg = oldskoolOn();", JS('O1', r"""
    if (egg && !BK.__osOn) { BK.__osOn = true; let again = false;
      if (BK.view.category !== 'All' || BK.view.fav) { BK.view.category = 'All'; BK.view.fav = false; again = true; }
      if (BK.view.min) { BK.view.min = 0; const m = $b('#bkMin'); if (m) m.value = '0'; again = true; }
      if (BK.view.tag) { BK.view.tag = ''; const t = $b('#bkSrc'); if (t) t.value = ''; again = true; }
      if (BK.view.bank && BK.view.bank !== 'all') { BK.view.bank = 'all'; if (typeof helixPaintBankSwitch === 'function') helixPaintBankSwitch(); again = true; }
      if (again) { bankRenderChips(); bankRenderList(); return; } }
    else if (!egg) BK.__osOn = false;"""))

if strip(src) != orig: sys.exit('CHECK FAILED: trial 81 without its O1 blocks differs from trial 80')
out = D / 'mosaic-formula-trial-81.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*O1*/'), 'O1 blocks; without them: identical to trial 80')
