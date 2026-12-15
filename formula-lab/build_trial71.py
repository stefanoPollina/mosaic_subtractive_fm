"""Trial 71 = trial 70 + the SAVE window on top (tag MZ): the Save preset window opens over every panel. It was at z-index 6, under the SEQ page's
ARP view (20), its STEPS | ARP switch (25) and the PERFORMANCE page's strips and drop-downs (30-41), so Save there seemed to do nothing. Now 60:
above them all, still under the preset guide (100) and the file drop (200). And the WT page header no longer shows two stray build markers
("/*F{*//*WI*/" and "/*}F*/" round INIT, since trial 65). Removing the MZ blocks gives trial 70 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
OB = D / 'orb'
src = (D / 'mosaic-formula-trial-70.html').read_text(encoding='utf-8')
orig = src
TAGS = ('MZ',)
JS = lambda tag, body: '/*F{*//*' + tag + '*/' + body + '/*}F*/'
def strip(t):
    for tag in TAGS:
        out, i, mk = [], 0, '/*F{*//*' + tag + '*/'
        while True:
            j = t.find(mk, i)
            if j < 0: out.append(t[i:]); break
            out.append(t[i:j]); k = t.find('/*}F*/', j)
            if k < 0: sys.exit('unclosed ' + tag + ' block')
            i = k + 6
        t = ''.join(out)
    return t
def swap(path):
    global src
    new = path.read_text(encoding='utf-8').rstrip('\n'); old = strip(new)
    n = src.count(old)
    if n != 1: sys.exit(f'{path.name}: its trial 70 copy found {n} times (expected 1)')
    src = src.replace(old, new, 1)
def at(anchor, add):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    src = src.replace(anchor, anchor + add, 1)
at(""".modal {
  position: absolute;
  inset: 0;
  z-index: 6;
  display: grid;
  place-items: center;
  background: rgba(5, 7, 10, .62);
}""", JS('MZ', "\n.modal { z-index: 60; }   /* trial 71: the Save window over every panel (the ARP view, the PERFORMANCE strips and drop-downs) */"))
# the WT page's header: trial 65's INIT button went into the page's HTML text with its block markers round it, which then showed as text
# ("/*F{*//*WI*/" and "/*}F*/" either side of INIT); take those two stray text pieces out as the page is built
at("${motionHTML()}</div>`;", JS('MZ', r" pg.querySelectorAll('.wtp-head').forEach((h) => [...h.childNodes].forEach((n) => { if (n.nodeType === 3 && /^\/\*(F\{\*\/\/\*[A-Z0-9]{2}\*|\}F\*)\/$/.test(n.textContent.trim())) n.remove(); }));   /* trial 71: no stray block markers on the WT header */"))
if strip(src) != orig: sys.exit('CHECK FAILED: trial 71 without its MZ blocks differs from trial 70')
out = D / 'mosaic-formula-trial-71.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*MZ*/'), 'MZ blocks; without them: identical to trial 70')
