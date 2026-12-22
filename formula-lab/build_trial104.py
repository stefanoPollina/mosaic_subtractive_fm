"""Trial 104 = trial 103 + (tag L4): ORB tidy, from the owner's notes.
- ORB ON is the master switch: it moves out of MORPH into the ORB pad's header, beside DRAW ON PAD and CLEAR.
- PRESETS ON no longer opens a tall stack: each corner keeps one row (number, slot name, slot, CAPTURE, clear, preset).
- Anything taller than the screen scrolls inside its own panel; the columns never push the page down.
Removing the L4 blocks gives trial 103 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-103.html').read_text(encoding='utf-8')
orig = src
TAG = 'L4'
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
      queueMicrotask(() => queueMicrotask(() => queueMicrotask(() => { /* trial 104: ORB ON into the pad header */
        const pg = document.querySelector('.page-orb'), mP = lft.querySelector('.orb-morph'), padH = pg && pg.querySelector('.orb-pad-panel > h3');
        const on = mP && mP.querySelector(':scope > h3 .ly-h > *'); if (!padH || !on) return;
        const first = padH.querySelector('button'); if (first && first.parentElement) first.parentElement.insertBefore(on, first); else padH.append(on);
        on.classList.add('l4-on');
      })));
"""
at("ln.style.display = ln.__src.style.display; }) });\n        }\n      });\n/*}F*/", B(JS))
CSS = (
  ".page-orb.ly .orb-strip{contain:size;min-height:0}.page-orb.ly .orb-strip>.orb-panel{min-height:0}"
  ".page-orb.ly .orb-strip>.orb-cornerp{flex:0 1 auto;overflow-y:auto}.page-orb.ly .orb-strip>.orb-morph{flex:0 0 auto}"
  ".page-orb.ly .orb-strip>.orb-orbit,.page-orb.ly .orb-strip>.orb-look{overflow-y:auto}"
  ".page-orb.ly .orb-pad-panel>h3 .l4-on{height:26px!important;width:auto!important;padding:0 14px!important;flex:0 0 auto}"
  ".page-orb.ly .orb-cgrid>.orb-card>h3,.page-orb.ly .orb-cgrid>.orb-card>select,.page-orb.ly .orb-cgrid>.orb-card>.orb-what{grid-row:1}"
  ".page-orb.ly .orb-cgrid>.orb-card>.orb-pc-slot:not([style*=\"none\"]){grid-row:1;grid-column:2/4;display:flex!important;flex-direction:row!important;align-items:center;gap:4px;min-width:0;margin:0!important}"
  ".page-orb.ly .orb-card>.orb-pc-slot>.orb-pc-name{flex:1 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:11px}"
  ".page-orb.ly .orb-card>.orb-pc-slot>.orb-row{display:flex!important;gap:3px;flex:0 0 auto;margin:0!important;flex-wrap:nowrap!important}"
  ".page-orb.ly .orb-card>.orb-pc-slot>.orb-row>*{height:24px!important;min-height:0!important;margin:0!important}"
  ".page-orb.ly .orb-card>.orb-pc-slot select{width:44px!important;padding:0 14px 0 4px!important}.page-orb.ly .orb-card .orb-pc-cap{padding:0 7px!important}.page-orb.ly .orb-card .orb-pc-clr{width:24px!important;padding:0!important}"
  ".page-orb.ly .orb-cgrid>.orb-card>.orb-bar{grid-row:2}"
)
at(".orb-cards{display:grid;", B(CSS), cut=0)
if strip(src) != orig: sys.exit('CHECK FAILED: trial 103 without its LY blocks differs from trial 103')
out = D / 'mosaic-formula-trial-104.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'L4 blocks; without them: identical to trial 103')
