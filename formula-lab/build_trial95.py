"""Trial 95 = trial 94 + (tag NI): no instructions written into the synth. The guide line from trial 94 goes (what it
helped with stays: choosing an instrument, a phrase or a lane quick start still switches Elements on, the menu is the
phrase's switch, the tab reads PHRASE for breath instruments). The Didj-Speak key under the phrase line folds into the
line's hover tip. Removing the NI blocks gives trial 94 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-94.html').read_text(encoding='utf-8')
orig = src
TAG = 'NI'
def strip(t):
    out, i, mk = [], 0, '/*F{*//*' + TAG + '*/'
    while True:
        j = t.find(mk, i)
        if j < 0: out.append(t[i:]); break
        out.append(t[i:j]); k = t.find('/*}F*/', j)
        if k < 0: sys.exit('unclosed block')
        i = k + 6
    return ''.join(out)
def at(anchor, add, cut=None):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    i = src.find(anchor) + (len(anchor) if cut is None else cut)
    src = src[:i] + add + src[i:]
B = lambda body: '/*F{*//*' + TAG + '*/' + body + '/*}F*/'
at(".re-dials{display:grid;", B(".page-elements .re-guide{display:none!important}.page-elements .re-mkey{display:none!important}"), cut=0)
at("    const mChips = el('div', 're-mchips');\n", B("    mIn.title = 'Didj-Speak: ' + KEY.textContent.replace(/\\s+/g, ' ').trim() + (KEY.title ? '\\n\\n' + KEY.title : '');\n"), cut=0)
if strip(src) != orig: sys.exit('CHECK FAILED: trial 95 without its NI blocks differs from trial 94')
out = D / 'mosaic-formula-trial-95.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'NI blocks; without them: identical to trial 94')
