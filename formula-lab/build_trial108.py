"""Trial 108 = trial 107 + (tag A8): everything a page can do is visible on it (owner: "extended discoverable
functionality is not great DNA for Mosaic").
- PHRASE: the syllable line and the phrase grid always show, not only once a phrase is chosen.
- RHYTHM: the rhythm panel is no longer folded: its division, pattern, CALLBACK, HUMAN and RUN WITH SEQ row and the
  rhythm line always show.
- LANES: ATT and DEC show on every lane, not only in ENV mode.
- ORB: each corner shows its engine menu and its preset slot together (PRESETS ON still decides whether the slots apply).
Removing the A8 blocks gives trial 107 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-107.html').read_text(encoding='utf-8')
orig = src
TAG = 'A8'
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
CSS = (
  ".page-elements .re-main .re-mouth>.re-mtext{display:block!important}.page-elements .re-main .re-mouth>.re-mgrid{display:block!important}"
  ".page-elements .re-main .re-rhythm .re-ryrest{display:flex!important;flex-wrap:wrap;align-items:center;gap:6px 10px}.page-elements .re-main .re-rhythm>.re-rytext{display:block!important}"
  ".page-elements .re-lane .re-lrng[title^=\"ENV \"]{display:block!important}.page-elements .re-lane .re-lab:has(+ .re-lrng[title^=\"ENV \"]){display:block!important}"
  ".page-orb.ly .orb-cgrid>.orb-card>select{display:block!important;grid-row:1;grid-column:2}.page-orb.ly .orb-cgrid>.orb-card>.orb-what{display:flex!important;grid-row:1;grid-column:3}"
  ".page-orb.ly .orb-cgrid>.orb-card>.orb-pc-slot{display:flex!important;flex-direction:row!important;grid-row:2!important;grid-column:2/4!important;align-items:center;gap:4px;min-width:0;margin:0!important}"
  ".page-orb.ly .orb-cgrid>.orb-card>.orb-bar{grid-row:3!important}"
  ".page-orb.ly .orb-strip>.orb-mix{overflow:hidden!important}.page-orb.ly .ly-mix{min-height:30px!important}.page-orb.ly .ly-mt{min-height:12px!important}"
  ".page-orb.ly .orb-cgrid{gap:6px!important}.page-orb.ly .orb-cgrid>.orb-card{gap:3px 6px!important}.page-orb.ly .orb-cgrid>.orb-card>h3{grid-row:1/3!important;align-self:center}"
  ".page-orb.ly .orb-card>.orb-pc-slot>.orb-row>*,.page-orb.ly .orb-card>.orb-pc-slot>.orb-pc-name{height:22px!important;line-height:22px}.page-orb.ly .orb-card>.orb-pc-slot>.orb-pc-name{font-size:10px!important}"
)
at(".orb-cards{display:grid;", B(CSS), cut=0)
if strip(src) != orig: sys.exit('CHECK FAILED: trial 103 without its LY blocks differs from trial 107')
out = D / 'mosaic-formula-trial-108.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'A8 blocks; without them: identical to trial 107')
