"""Trial 113 = trial 112 + (tag RV): Resonant's SURFACE, PADS and SCENES on SETUP's chassis.
- Every view ends on the same line as SETUP: the main panel on the left fills the height, PERFORM on the right is the same on all three
  (SUSTAIN and CHOKE at its foot), and PLAYING is SETUP's one-row strip in the same place on every view. SURFACE gets PLAYING too.
- The pads and the surface grow to fill their panel; on SCENES the six scene cards grow into the space that sat empty.
- The Resonant page no longer runs past the frame's right edge (SETUP's SPACE and TONE panels lost their right border; SCENES slid sideways).
Removing the RV blocks gives trial 112 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-112.html').read_text(encoding='utf-8')
orig = src
TAG = 'RV'
def strip(t):
    out, i, mk = [], 0, '/*F{*//*' + TAG + '*/'
    while True:
        j = t.find(mk, i)
        if j < 0: out.append(t[i:]); break
        out.append(t[i:j]); k = t.find('/*}F*/', j)
        if k < 0: sys.exit('unclosed block')
        i = k + 6
    return ''.join(out)
def at(anchor, add, cut=None, nth=1):
    global src
    n = src.count(anchor)
    if n != nth: sys.exit(f'anchor found {n} times (expected {nth}): {anchor[:90]!r}')
    i = src.find(anchor) + (len(anchor) if cut is None else cut)
    src = src[:i] + add + src[i:]
B = lambda body: '/*F{*//*' + TAG + '*/' + body + '/*}F*/'
V = '.page-elements .re-view.on:is(.re-v-surface,.re-v-pads,.re-v-scenes)'
CSS = f"""
.page-elements .re-views,.page-elements .re-view,.page-elements .re-setup{{margin-right:14px!important}}
{V}{{grid-template-columns:minmax(0,1fr) 236px!important;grid-template-rows:minmax(0,1fr) auto!important;height:calc(100% - 52px)!important;min-height:0!important;gap:8px!important;align-items:stretch!important;overflow:hidden}}
{V}>.re-main{{display:contents!important}}
{V}>.re-main>.panel:first-child{{grid-column:1;grid-row:1;min-height:0;overflow:auto;display:flex;flex-direction:column}}
{V}>.panel{{grid-column:2;grid-row:1;min-height:0;height:auto!important}}
{V}>.re-main>.re-playpanel{{grid-column:1/-1;grid-row:2;margin:0!important;display:grid!important;grid-template-columns:auto minmax(0,1fr) minmax(0,1fr);align-items:center;gap:6px 12px}}
{V}>.re-main>.re-playpanel .re-row .segs{{max-width:none}}
{V}>.re-main>.re-playpanel .re-meter{{padding:3px 6px 5px}}
{V} .re-surf{{flex:1 1 auto;height:auto!important;min-height:0!important}}
{V} .re-pads{{flex:1 1 auto;grid-auto-rows:minmax(0,1fr)!important;min-height:0}}
{V} .re-scenes{{flex:1 1 auto;min-height:0;grid-auto-rows:minmax(0,1fr)!important;align-items:stretch!important;align-content:stretch!important;margin-bottom:8px}}
{V} .re-scenes>*{{height:auto!important;display:flex;flex-direction:column;justify-content:center;gap:6px}}
"""
at("/*F{*//*L5*/.page-elements .re-setup.re-setup72:not([style*=\"none\"]){", B(CSS), cut=0)
at("c.append(surf); main.append(c);", B(" main.append(playPanel());   // trial 113: SURFACE gets PLAYING like the other views"))
if strip(src) != orig: sys.exit('CHECK FAILED: trial 113 without its RV blocks differs from trial 112')
out = D / 'mosaic-formula-trial-113.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'RV blocks; without them: identical to trial 112')
