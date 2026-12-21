"""Trial 98 = trial 97 + (tag O8): ORB as a large pad with its options down the side.
- The options take a narrow strip on the right (about a quarter of the page, 340 px) instead of half: the four CORNERS
  (compact, two by two), MORPH and ORBIT, tightened to fit. The strip scrolls on its own and stays beside the pad, so the
  pad never scrolls away.
- The pad takes the rest: square, as large as the page shows (it no longer shares its width with the corner cards).
Removing the O8 blocks gives trial 97 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-97.html').read_text(encoding='utf-8')
orig = src
TAG = 'O8'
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
    { // trial 98: the corners into the options strip (two by two), the pad on its own
      const [cP] = panel('orb-cornerp', 'CORNERS'); const cg = el('div', 'orb-cgrid');
      [...stage.querySelectorAll('.orb-card')].sort((x, y) => parseInt(x.textContent, 10) - parseInt(y.textContent, 10)).forEach((c) => cg.append(c));   /* 1 2 over 3 4, as on the pad */ cP.append(cg);
      right.prepend(cP); stage.replaceWith(pad); pad.__side = 0; right.classList.add('orb-strip');
    }
"""
at("      pad.before(stage); stage.append(lc, pad, rc); cards.remove(); pad.__side = 2 * 128 + 16;\n", B(JS))
CSS = (".page-orb .orb-grid{grid-template-columns:minmax(0,1fr) 340px}"
       ".page-orb .orb-strip{position:sticky;top:0;max-height:calc(100vh - 230px);overflow-y:auto;overflow-x:hidden;gap:6px}"
       ".page-orb .orb-strip .orb-panel{padding:8px 10px;gap:6px}"
       ".orb-cgrid{display:grid;grid-template-columns:1fr 1fr;gap:6px}"
       ".orb-cgrid .orb-card{padding:5px 7px;gap:4px}.orb-cgrid .orb-card h3{font-size:9px;letter-spacing:.08em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin:0}"
       ".orb-cgrid .orb-card select,.orb-cgrid .orb-card .orb-what{width:100%;min-width:0}"
       ".page-orb .orb-strip .orb-dials{grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:2px 4px}"
       ".page-orb .orb-strip>*{flex:0 0 auto}"
       ".page-orb .orb-strip .orb-stack{grid-template-columns:auto minmax(0,1fr)!important}"
       ".page-orb .orb-strip .orb-stack:has(.orb-pcon){grid-template-columns:auto auto minmax(0,1fr)!important}"
       ".page-orb .orb-strip .segs button{padding:0 4px!important;font-size:9px;min-width:0!important}"
       ".page-orb .orb-strip .orb-draw{height:90px}")
at(".orb-cards{display:grid;", B(CSS), cut=0)

if strip(src) != orig: sys.exit('CHECK FAILED: trial 98 without its O8 blocks differs from trial 97')
out = D / 'mosaic-formula-trial-98.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'O8 blocks; without them: identical to trial 97')
