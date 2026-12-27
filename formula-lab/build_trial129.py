"""Trial 129 = trial 128 + (tag T9): every page fits the frame again, in Mosaic and ORB FX.
The frame is laid out at 1280 px and scaled to the window; its one grid column grew to fit the menu bar (ORB FX 1317 px since trial 127
brought back LAYER A / B; Mosaic 1300 px), so every page ran 13-37 px under the right border and the menu moved. Now the frame's children
may be narrower than their content (the menu bar scrolls sideways, as it was built to, rather than widening the synth), and the menu tabs'
side padding goes from 13 px to 10 px so everything in the bar fits without scrolling. Removing the T9 blocks gives trial 128 byte for byte.
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-128.html').read_text(encoding='utf-8')
orig = src
TAG = 'T9'
def strip(t):
    mk, end = '/*F{*//*' + TAG + '*/', '/*}F*/'
    out, i = [], 0
    while True:
        j = t.find(mk, i)
        if j < 0: out.append(t[i:]); break
        out.append(t[i:j]); k = t.find(end, j)
        if k < 0: sys.exit('unclosed block')
        i = k + len(end)
    return ''.join(out)
def at(anchor, add, cut=None):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    i = src.find(anchor) + (len(anchor) if cut is None else cut)
    src = src[:i] + add + src[i:]
B = lambda body: '/*F{*//*' + TAG + '*/' + body + '/*}F*/'
at(src[2066:src.find('}', 2066) + 1],
   B(".plugin { grid-template-columns: minmax(0, 1fr); } .plugin > * { min-width: 0; } .plugin > .tabs > button { padding-left: 10px !important; padding-right: 10px !important; }"))
if strip(src) != orig: sys.exit('CHECK FAILED: trial 129 without its T9 blocks differs from trial 128')
(D / 'mosaic-formula-trial-129.html').write_text(src, encoding='utf-8'); print('wrote trial 129', len(src))
