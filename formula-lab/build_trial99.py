"""Trial 99 = trial 98 + (tag O9): ORB's options either side of the pad, in the space beside it.
- Left of the pad: CORNERS and MORPH (what the pad holds and how it looks). Right of the pad: ORBIT (how the point moves).
- The pad in the middle keeps its full size; each side strip scrolls on its own if it is taller than the page.
Removing the O9 blocks gives trial 98 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-98.html').read_text(encoding='utf-8')
orig = src
TAG = 'O9'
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
JS = r"""
      { /* trial 99: CORNERS and MORPH to the left of the pad, ORBIT stays on the right */
        const lft = el('div', 'orb-right orb-strip orb-lstrip'); [...right.children].filter((p) => !/ORBIT/.test((p.querySelector('h3') || {}).textContent || '')).forEach((p) => lft.append(p));
        padP.before(lft); grid.classList.add('orb-grid3');
      }
"""
at("      right.prepend(cP); stage.replaceWith(pad); pad.__side = 0; right.classList.add('orb-strip');\n", B(JS))
at(".orb-cards{display:grid;", B(".page-orb .orb-grid.orb-grid3{grid-template-columns:minmax(0,1fr) minmax(0,1.55fr) minmax(0,1fr)}"), cut=0)
if strip(src) != orig: sys.exit('CHECK FAILED: trial 99 without its O9 blocks differs from trial 98')
out = D / 'mosaic-formula-trial-99.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'O9 blocks; without them: identical to trial 98')
