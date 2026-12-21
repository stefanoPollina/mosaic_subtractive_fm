"""Trial 100 = trial 99 + (tag OZ): ORB on one screen.
- No separate drawing box: drawing happens on the pad (DRAW ON PAD), so the box under ORBIT goes, and CLEAR sits next to
  DRAW ON PAD at the top of the pad.
- MORPH's first line holds ORB ON, the ORB PRESETS menu and the X / Y / FOCUS dials together.
- The side strips' dials and spacing a little smaller, so the page fits without scrolling.
- Resonant's RHYTHM menu in the theme (it was a plain browser menu), like the PHRASE menu.
Removing the OZ blocks gives trial 99 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-99.html').read_text(encoding='utf-8')
orig = src
TAG = 'OZ'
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
at("    oP.append(or1, wtRow, oscBox, mo, or2, or3, okn, dr, db); right.append(oP);\n",
   B("    { /* trial 100: draw on the pad only; CLEAR beside DRAW ON PAD */ dr.style.display = 'none'; db.style.display = 'none'; clB.textContent = 'CLEAR'; clB.className = 'orb-small orb-clear'; drB.after(clB); }\n"))
CSS = (".page-orb .orb-clear{margin-left:6px}.page-orb .orb-cgrid{gap:4px}.page-orb .orb-cgrid .orb-pc{min-height:0}.page-orb .orb-strip .orb-dials .knob{padding:0;margin:0}.page-orb .orb-lstrip{gap:5px}"
       ".re-rysel{background:#18191b;color:var(--re-text);border:1px solid var(--re-line);border-radius:4px;font:inherit;font-size:10px;letter-spacing:.08em;padding:3px 6px;max-width:240px}"
       ".page-orb .orb-lstrip .orb-panel:has(.orb-pcon)>.orb-row:first-of-type,.page-orb .orb-morph1{flex-wrap:nowrap!important}"
       ".page-orb .orb-strip .knob svg{width:33px;height:33px}.page-orb .orb-strip .knob .kv{font-size:9px}.page-orb .orb-strip .knob .kl{font-size:8px}"
       ".page-orb .orb-strip .orb-panel{padding:6px 9px;gap:5px}.page-orb .orb-strip .orb-panel h3{margin:0}"
       ".page-orb .orb-cgrid .orb-card{padding:4px 7px;gap:3px}.page-orb .orb-cgrid .orb-what{height:22px}"
       ".page-orb .orb-strip .segs button{min-height:20px;height:auto;line-height:1.1;padding-top:2px!important;padding-bottom:2px!important}.page-orb .orb-morph1 .orb-on,.page-orb .orb-morph1 button{white-space:nowrap;padding:0 10px;height:30px}")
at(".orb-cards{display:grid;", B(CSS), cut=0)
JS = r"""
      { /* trial 100: MORPH's first line: ORB ON, presets and X / Y / FOCUS together */
        const mp = [...lft.children].find((p) => /MORPH/.test((p.querySelector('h3') || {}).textContent || ''));
        if (mp) { const r1 = mp.querySelector('.orb-row'); const dl = mp.querySelector('.orb-dials'); if (r1 && dl && !r1.contains(dl)) { r1.append(dl); } if (r1) r1.classList.add('orb-morph1'); if (dl) { dl.style.marginLeft = 'auto'; dl.style.gridTemplateColumns = 'repeat(3,minmax(0,1fr))'; } }
      }
"""
at("        padP.before(lft); grid.classList.add('orb-grid3');\n", B(JS))
if strip(src) != orig: sys.exit('CHECK FAILED: trial 100 without its OZ blocks differs from trial 99')
out = D / 'mosaic-formula-trial-100.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'OZ blocks; without them: identical to trial 99')
