"""Trial 82 = trial 81 + (tag EX): EXPERIMENTAL shows everything marked experimental.
The Experimental category held only the presets filed there (2), while 83 carry "experimental" in their tags, genre,
library folder, name or description. Now the category shows all of them, in both the header preset menu and the PRESET
panel: a preset keeps its own category and also appears under Experimental. (Owner's choice: all 83, auto-tags included.)
Removing the EX blocks gives trial 81 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-81.html').read_text(encoding='utf-8')
orig = src
TAGS = ('EX',)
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
    return JS('EX', body)

# one test for both lists: the same words the bank search reads (name, description haystack, category, tags)
EXP = "/experimental/i.test([e.name, typeof helixHay === 'function' ? helixHay(e) : '', e.category, e.tag, e.genre].concat(e.spec && e.spec.metadata ? e.spec.metadata.tags || [] : [], typeof helixTagsFor === 'function' ? helixTagsFor(e) : []).join(' '))"
# header menu: tagged presets also go in the Experimental bucket
at("all.forEach((e) => push(pmKey(e), e));", JS('EX', " all.forEach((e) => { if (pmKey(e) !== 'Experimental' && " + EXP + ") push('Experimental', e); });"))
# PRESET panel: with the EXPERIMENTAL chip lit, tagged presets count as Experimental
at("metadata: { tags: [e.category, e.tag].concat(e.spec ? e.spec.metadata.tags : [], helixTagsFor(e)), rating: ratingOf(e), author: '' } }));",
   JS('EX', " if (BK.view.category === 'Experimental') pseudo.forEach((q, qi) => { const e = entries[qi]; if (q.category !== 'Experimental' && " + EXP + ") q.category = 'Experimental'; });"))

if strip(src) != orig: sys.exit('CHECK FAILED: trial 82 without its EX blocks differs from trial 81')
out = D / 'mosaic-formula-trial-82.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*EX*/'), 'EX blocks; without them: identical to trial 81')
