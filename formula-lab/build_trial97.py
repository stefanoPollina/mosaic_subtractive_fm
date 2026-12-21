"""Trial 97 = trial 96 + (tag OB): the ORB page laid out and the growing pad fixed.
- Fixed: the pad grew as the page scrolled (it measured the room below it from where it sat on screen, so scrolling gave it
  more room, it grew, the page grew, and so on). It now measures from where it sits in the page: the same size at any scroll.
- The four corner cards sit at the pad's four corners (1 TOP LEFT beside the pad's top left, and so on), not in a column on
  the right, so each card is next to the corner it plays.
- The pad keeps its full size: the cards use the space either side of it that was empty.
- The right column holds MORPH and ORBIT inside its width (they were 80 px wider than their column and cut off at the
  window edge), and PRESETS ON no longer sits on top of ENGINE.
Removing the OB blocks gives trial 96 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-96.html').read_text(encoding='utf-8')
orig = src
TAG = 'OB'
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

L = "const avail = Math.floor((pb.bottom - pt.top) / (k || 1) - 18), wide = Math.floor(padP.clientWidth - 24);"
at(L, B(" - pageNode.scrollTop * (k || 1)"), cut=len("const avail = Math.floor((pb.bottom - pt.top"))
L2 = "wide = Math.floor(padP.clientWidth - 24"
at(L2, B(" - (pad.__side || 0)"))
JS = r"""
    { // trial 97: the corner cards at the pad's corners (1 | pad | 2 over 3 | pad | 4)
      const stage = el('div', 'orb-stage'), lc = el('div', 'orb-side'), rc = el('div', 'orb-side');
      const cs = [...cards.children]; if (cs.length === 4) { lc.append(cs[0], cs[2]); rc.append(cs[1], cs[3]); }
      pad.before(stage); stage.append(lc, pad, rc); cards.remove(); pad.__side = 2 * 128 + 16;
    }
"""
at("    const cards = el('div', 'orb-cards'); right.append(cards);\n", "", None)
# the cards are filled after their creation; move them once they exist (after the cEls map)
at("      c.append(h, sel, what, bar, pc); cards.append(c); return { c, sel, what, fill, pc };\n", "", None)
i = src.find("      c.append(h, sel, what, bar, pc); cards.append(c); return { c, sel, what, fill, pc };\n")
j = src.find("});", i) + 3
j = src.find("\n", j) + 1
src = src[:j] + B(JS) + src[j:]
CSS = (".page-orb .orb-right,.page-orb .orb-right *{min-width:0}.page-orb .orb-right .orb-row{flex-wrap:wrap}.page-orb .orb-right .segs{flex-wrap:wrap}.page-orb .orb-right select{max-width:100%}"
       ".orb-stage{display:grid;grid-template-columns:128px auto 128px;gap:8px;justify-content:center;align-items:stretch}"
       ".orb-side{display:flex;flex-direction:column;justify-content:space-between;gap:8px;min-width:0}"
       ".orb-side .orb-card{min-width:0;padding:6px 8px}.orb-side .orb-card h3{font-size:9px;letter-spacing:.08em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.orb-side .orb-card select,.orb-side .orb-card .orb-what{width:100%;min-width:0}"
       ".page-orb .orb-stack:has(.orb-pcon){grid-template-columns:auto auto minmax(0,1fr);align-items:center}"
       ".page-orb .orb-right .orb-panel{min-width:0}")
at(".orb-cards{display:grid;", B(CSS), cut=0)

if strip(src) != orig: sys.exit('CHECK FAILED: trial 97 without its OB blocks differs from trial 96')
out = D / 'mosaic-formula-trial-97.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'OB blocks; without them: identical to trial 96')
