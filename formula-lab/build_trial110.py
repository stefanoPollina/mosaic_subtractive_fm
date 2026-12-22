"""Trial 110 = trial 109 + (tag K0): CROSSTALK slots closed up (owner's notes).
- The slot title sits at the top left of its slot, as on the other panels, with its ON switch beside it, in the left column;
  the shape editor starts level with it on the right, so the slot loses a whole row.
- The editor's tools sit in a fixed grid (POINTS and CURVE on one row, INVERT / SNAP / RESET on the next): choosing a curve
  type no longer changes the buttons' widths, so nothing jumps between rows.
- Rows, gaps and the editor are a little tighter, so the sides scroll less; in STEPS the DEPTH and LENGTH choices share one row
  and the step strip runs the full width of the slot underneath, so the two columns stay level.
Removing the K0 blocks gives trial 109 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-109.html').read_text(encoding='utf-8')
orig = src
TAG = 'K0'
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
      { const t0 = setInterval(() => { const sl = [...document.querySelectorAll('.page-mod .ct-slot.ct9')]; if (sl.length < 2) return; clearInterval(t0); /* trial 110: the slot title into the left column */
        sl.forEach((s) => { const h = s.querySelector(':scope > h3'), L = s.querySelector('.ct-body > .ct-left'); if (h && L) { h.classList.add('k0-h'); L.prepend(h); } const st = s.querySelector('.ct-left > .ct-steps'), bd = s.querySelector('.ct-body'); if (st && bd) bd.after(st); s.classList.add('k0'); });
        const d = document.querySelector('.page-fx .ct-dyn.ct9'); if (d) d.classList.add('k0'); }, 150); }
"""
at("ln.style.display = ln.__src.style.display; }) });\n        }\n      });\n/*}F*/", B(JS))
CSS = (
  ".ct-slot.k0{padding:8px 12px 4px!important}.ct-slot.k0 .ct-body{gap:12px}.ct-slot.k0 .ct-left,.ct-slot.k0 .ct-right{gap:5px}"
  ".ct-slot.k0 .ct-left>h3.k0-h{margin:0 0 2px;min-height:24px;padding:0;display:flex;justify-content:flex-start;gap:12px;align-items:center}"
  ".ct-slot.k0 .ct-line{grid-template-columns:72px minmax(0,1fr)}.ct-slot.k0 .ct-line .segs>button{height:24px!important;min-height:0!important}.ct-slot.k0 .ct-line select{height:26px!important;line-height:normal}"
  ".ct-slot.k0 .ct-curve{height:104px}.ct-slot.k0 .ct-strip{height:36px}.ct-slot.k0 .ct-meter{gap:4px 8px}"
  ".ct-tools{display:grid!important;grid-template-columns:repeat(9,minmax(0,1fr));gap:3px}"
  ".ct-tools>.ct-tseg{display:contents!important}.ct-tools>.ct-tseg>button{min-width:0;width:100%;padding:0 2px!important;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:400!important}"
  ".ct-tools>.ct-tseg:nth-child(1)>button{grid-column:span 1}.ct-tools>.ct-tseg:nth-child(2)>button{grid-column:span 2}"
  ".ct-tools>.ct-tseg:nth-child(3)>button{grid-column:span 3}"
  ".ct-tools>.ct-tseg>button.on{font-weight:400!important}"
  ".ct-slot.k0 .ct-knobs{margin-top:2px}"
  ".ct-slot.k0.ct-is-steps>.ct-steps{display:grid!important;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:5px 12px;margin-top:6px}"
  ".ct-slot.k0>.ct-steps>.ct-strip{grid-column:1/-1;grid-row:2}.ct-slot.k0>.ct-steps>.ct-line{grid-row:1}"
)
at(".orb-cards{display:grid;", B(CSS), cut=0)
if strip(src) != orig: sys.exit('CHECK FAILED: trial 103 without its LY blocks differs from trial 109')
out = D / 'mosaic-formula-trial-110.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'K0 blocks; without them: identical to trial 109')
