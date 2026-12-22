"""Trial 107 = trial 106 + (tag C7): MOD page, more room for the two sides (owner's notes).
- The bottom panel's own MOD MATRIX title line goes; its "N of 8 active" count moves down onto the WHAT'S MOVING line.
- The bottom panel is closed up a little (gaps and padding), so the sides get the height.
- Each side's LFO strip stays in view at the top of its side while the rows and CROSSTALK scroll under it.
Removing the C7 blocks gives trial 106 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-106.html').read_text(encoding='utf-8')
orig = src
TAG = 'C7'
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
      { const t7 = setInterval(() => { const pg = document.querySelector('.page-mod.ct-mod'); if (!pg) return; clearInterval(t7); /* trial 107: the count moves down a line, the title line goes */
        const top = pg.querySelector('.matrix > .mx-top'), sum = pg.querySelector('.matrix > .mx-sum');
        if (top && sum) { const cnt = [...top.children].find((c) => c.tagName !== 'H3'); if (cnt) { cnt.classList.add('c7-count'); sum.append(cnt); } top.classList.add('c7-gone'); }
        pg.classList.add('c7'); }, 150); }
"""
at("ln.style.display = ln.__src.style.display; }) });\n        }\n      });\n/*}F*/", B(JS))
CSS = (
  ".page-mod.c7>.matrix{padding:8px 12px!important;gap:6px!important}.page-mod.c7>.matrix>.mx-top.c7-gone{display:none!important}"
  ".page-mod.c7>.matrix>.mx-sum{display:flex!important;align-items:center;gap:6px}.page-mod.c7 .mx-sum>.c7-count{margin-left:auto;white-space:nowrap;flex:0 0 auto}"
  ".page-mod.c7>.matrix>.oh-extra{margin-top:0!important}"
  ".page-mod.c7 .ct-side>.oh-lfo{position:sticky!important;top:-10px;z-index:3;background:var(--panel,#141518)!important;padding:10px 0 4px!important;margin-top:-10px!important}"
)
at(".orb-cards{display:grid;", B(CSS), cut=0)
if strip(src) != orig: sys.exit('CHECK FAILED: trial 103 without its LY blocks differs from trial 106')
out = D / 'mosaic-formula-trial-107.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'C7 blocks; without them: identical to trial 106')
