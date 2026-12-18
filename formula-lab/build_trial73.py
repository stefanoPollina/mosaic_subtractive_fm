"""Trial 73 = trial 72 + the page names in a panel (tag TB): the twelve page buttons (PLAY .. REC) in one outlined panel like the others (the same
edge, background and rounded ends), the open page lit inside it; the status on the right (AUDIO, EDITING, LAYER A / B, full screen) set apart
from it. CSS only: the buttons stay where the page's (and the plugin bridge's) code finds them. Removing the TB block gives trial 72 byte for byte.
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
OB = D / 'orb'
src = (D / 'mosaic-formula-trial-72.html').read_text(encoding='utf-8')
orig = src
TAGS = ('TB',)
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
def swap(path):
    global src
    new = path.read_text(encoding='utf-8').rstrip('\n'); old = strip(new)
    n = src.count(old)
    if n != 1: sys.exit(f'{path.name}: its trial 72 copy found {n} times (expected 1)')
    src = src.replace(old, new, 1)
def at(anchor, add):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    src = src.replace(anchor, anchor + add, 1)
at(".tabs .spacer { flex: 1; }", JS('TB', '\n/* trial 73: the page names in a panel; the status on the right set apart */\nnav.tabs { gap: 0; align-items: center; padding-top: 4px; padding-bottom: 4px; }\nnav.tabs > button[data-page] { background: linear-gradient(180deg, #17181a, #101113); box-shadow: inset 0 1px 0 var(--line), inset 0 -1px 0 var(--line); border-radius: 0; }\nnav.tabs > button[data-page="play"] { box-shadow: inset 1px 0 0 var(--line), inset 0 1px 0 var(--line), inset 0 -1px 0 var(--line); border-radius: 8px 0 0 8px; }\nnav.tabs > button[data-page="rec"] { box-shadow: inset -1px 0 0 var(--line), inset 0 1px 0 var(--line), inset 0 -1px 0 var(--line); border-radius: 0 8px 8px 0; }\nnav.tabs > button[data-page].on { background: linear-gradient(180deg, #221e17, #15130f); }\nnav.tabs > button[data-page] { padding-left: 11px; padding-right: 11px; }\nnav.tabs > button[data-page="rec"] { padding-right: 25px; }   /* room for the REC light inside the panel */\nnav.tabs > .spacer { min-width: 14px; }'))
if strip(src) != orig: sys.exit('CHECK FAILED: trial 73 without its TB block differs from trial 72')
out = D / 'mosaic-formula-trial-73.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*TB*/'), 'TB block; without it: identical to trial 72')
