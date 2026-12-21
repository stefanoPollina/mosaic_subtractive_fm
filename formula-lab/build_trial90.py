"""Trial 90 = trial 89 + (tag TY): Resonant Elements' SETUP tidied: shorter, no dead space. Layout only (no sound changes).
- Panels sit at the top of their columns at their own height: no more stretching to the tallest column, no content pushed
  to the middle of a tall empty box (ENGINE, TONE, SPACE, INSTRUMENT).
- The PLAYER panel leaves the middle column and becomes one full-width row under the three columns, its families side by side
  (MACROS, BREATH & MOUTH, CHAMBER, VOICE & LIPS, PULSE GATE, FEEL, GLUE & SPACE) instead of stacked: wide and short.
- TONE · ENHANCE moves under BODY so the three columns end level; SPACE's room buttons slimmer.
Removing the TY blocks gives trial 89 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-89.html').read_text(encoding='utf-8')
orig = src
TAG = 'TY'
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

CSS = (".page-elements .re-setup.re-setup72{align-items:start;grid-template-rows:auto;min-height:0}"
       ".page-elements .re-setup72>.re-col{align-self:start}"
       ".page-elements .re-setup72>.re-col>.re-panel{flex:0 0 auto}"
       ".page-elements .re-setup72>.re-col>.re-panel>:nth-child(2){margin-top:0}"
       ".page-elements .re-setup72>.re-col>.re-panel>:last-child{margin-bottom:0}"
       ".page-elements .re-setup72 .re-panel .re-dials{margin-top:0;margin-bottom:0}"
       ".page-elements .re-setup72 .re-space .segs.re-grid3{gap:3px}"
       ".page-elements .re-setup72 .re-space .segs.re-grid3 button{height:19px;font-size:9px;letter-spacing:.04em}"
       ".page-elements .re-setup72>.re-breath.re-span{display:block}"
       ".re-pgrid{display:flex;flex-wrap:wrap;gap:6px 0;align-items:flex-start}"
       ".re-pgrp{flex:0 1 auto;padding:0 12px;border-left:1px solid rgba(255,255,255,.07);min-width:0}"
       ".re-pgrp:first-child{border-left:0;padding-left:0}"
       ".re-pgrp>.re-sub{border-top:0;margin:0 0 2px;padding-top:0}"
       ".re-pgrp>.re-dials{gap:4px 4px}"
       ".re-pgrp>.re-row{margin-top:2px}")
at(".page-elements .re-setup72>.re-col>.re-panel>:last-child{margin-bottom:auto}", B(CSS))

JS = r"""
    { // trial 90: the PLAYER panel as one full-width row of families under the columns (wide and short, not a tall stack)
      const h = brth.querySelector(':scope > h3'), grp = el('div', 're-pgrid'); let g = null;
      [...brth.children].forEach((c) => { if (c === h) return; if (c.classList && c.classList.contains('re-sub')) { g = el('div', 're-pgrp'); grp.append(g); }
        if (!g) { g = el('div', 're-pgrp'); grp.append(g); } g.append(c); });
      grp.querySelectorAll('.re-pgrp > .re-dials').forEach((d) => d.style.setProperty('--cols', Math.max(1, d.children.length)));
      brth.append(grp); brth.classList.add('re-span'); grid.append(brth);
      c2.append(tone);   // TONE · ENHANCE under BODY: the three columns end level
    }
"""
at("      c1.append(eng, ins); c2.append(exc, body, cnd, brth); c3.append(tone, sp); grid.classList.add('re-setup72'); }\n", B(JS))

if strip(src) != orig: sys.exit('CHECK FAILED: trial 90 without its TY blocks differs from trial 89')
out = D / 'mosaic-formula-trial-90.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'TY blocks; without them: identical to trial 89')
