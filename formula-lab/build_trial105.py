"""Trial 105 = trial 104 + (tag L5): Resonant keeps one chassis for every instrument (owner: "the chassis needs to remain").
SETUP: the page is a fixed frame: top row fills, second row fixed, PLAYING strip; panels never change size between
instruments; a panel with more in it scrolls inside itself.
PHRASE / RHYTHM: the same frame for wind and struck instruments:
- left: EXCITE (fixed height) above a second panel: BREATH for wind instruments, an empty panel for the others;
- centre: the rhythm or phrase area on top, the LANES box underneath at one fixed size;
- right: MOUTH & VOICE or PERFORM, filling the column.
- BREATH: PULSE GATE and FEEL side by side (owner's note), to cut the panel's height.
Removing the L5 blocks gives trial 104 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-104.html').read_text(encoding='utf-8')
orig = src
TAG = 'L5'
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
      { const t5 = setInterval(() => { const lc = document.querySelector('.re-lcol'); if (!lc) return; clearInterval(t5); /* trial 105: the empty second panel in the left column (struck instruments) */
        const s = document.createElement('section'); s.className = 'panel re-panel re-pside l5-blank'; lc.append(s); }, 250); }
"""
at("ln.style.display = ln.__src.style.display; }) });\n        }\n      });\n/*}F*/", B(JS))
CSS = (
  ".page-elements .re-setup.re-setup72:not([style*=\"none\"]){height:calc(100% - 52px)!important;min-height:0!important;grid-template-rows:minmax(0,1fr) 136px auto!important}"
  ".page-elements .re-setup72 .re-panel{overflow-y:auto;min-height:0}"
  ".page-elements .re-v-rhythm .re-lcol,.page-elements .re-v-rhythm .re-rcol,.page-elements .re-v-rhythm .re-main{min-height:0}"
  ".page-elements .re-v-rhythm .re-lcol>.re-excite{flex:0 0 230px!important;min-height:0;overflow-y:auto}"
  ".page-elements .re-v-rhythm .re-lcol>.re-pleft,.page-elements .re-v-rhythm .re-lcol>.l5-blank{flex:1 1 0!important;min-height:0!important;max-height:none!important;overflow-y:auto}"
  ".page-elements .re-v-rhythm .re-lcol:has(>.re-pleft:not([style*=\"none\"])) > .l5-blank{display:none}"
  ".page-elements .re-v-rhythm .re-rcol>.re-panel{flex:1 1 0!important;min-height:0!important;max-height:none!important;overflow-y:auto}"
  ".page-elements .re-v-rhythm .re-main>.re-lanesbox{flex:0 0 140px!important;min-height:0!important}"
  ".page-elements .re-v-rhythm .re-main>.re-mouth,.page-elements .re-v-rhythm .re-main>.re-ryseq{flex:1 1 0!important;min-height:0!important;overflow-y:auto}"
  ".page-elements .re-v-rhythm .re-main>.re-mouth,.page-elements .re-v-rhythm .re-main>.re-ryseq{align-items:flex-start!important;align-content:flex-start!important;justify-content:flex-start!important}"
  ".page-elements .re-v-rhythm .re-lcol>.re-pleft:not([style*=\"none\"]){display:grid!important;grid-template-columns:minmax(0,1fr) minmax(0,1fr);align-content:start;column-gap:10px}"
  ".page-elements .re-v-rhythm .re-lcol>.re-pleft>*{grid-column:1/-1}.page-elements .re-v-rhythm .re-lcol>.re-pleft>.re-pgrp~.re-pgrp{grid-column:auto}"
  ".page-elements .re-v-rhythm .re-lcol>.re-pleft>.re-pgrp~.re-pgrp .re-dials{grid-template-columns:repeat(auto-fit,minmax(46px,1fr))!important}"
)
at(".orb-cards{display:grid;", B(CSS), cut=0)
if strip(src) != orig: sys.exit('CHECK FAILED: trial 103 without its LY blocks differs from trial 104')
out = D / 'mosaic-formula-trial-105.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'L5 blocks; without them: identical to trial 104')
