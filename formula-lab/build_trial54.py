"""Trial 54 = trial 53 + tidy preset names (display only).

The names in preset_display_names.json (old -> new, approved by the owner) are shown in place of the stored names
wherever Mosaic draws a preset's name: the header, the preset menu, the bank browser. The stored names stay as they
are, because Mosaic decides how a preset behaves from its name (_SEQ, _MACRO_ACTIVE, LFOSEQ, v2 ...) and saves,
favourites and recents refer to them. Searching finds a preset by either name.

Every addition is a marked block, /*F{*//*NM*/ ... /*}F*/ in scripts and <!--F{--><!--NM--> ... <!--}F--> in HTML.
Removing the NM blocks gives trial 53 byte for byte (checked below).
"""
import json, pathlib, re, sys

D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-53.html').read_text(encoding='utf-8')
orig = src
names = json.loads((D / 'preset_display_names.json').read_text(encoding='utf-8'))
data = json.dumps(names, ensure_ascii=False)
for bad in ('/*}F*/', '<!--}F-->', '</script', '/*F{*/', '<!--F{-->'):
    if bad in data: sys.exit(f'names contain {bad!r}')

JS = lambda body: '/*F{*//*NM*/' + body + '/*}F*/'
HT = lambda body: '<!--F{--><!--NM-->' + body + '<!--}F-->'

def after(anchor, add):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:70]!r}')
    src = src.replace(anchor, anchor + add, 1)

# 1. the names, and a watcher that shows the tidy name wherever a stored one is drawn as a whole text
script = r"""<script id="preset-display-names">
(function () {
  const SHOWN = %s;
  window.__presetShown = (n) => SHOWN[n] || n;
  const skip = (p) => !p || /^(INPUT|TEXTAREA|SCRIPT|STYLE|OPTION)$/.test(p.nodeName) || p.isContentEditable;
  const fix = (t) => { const v = t.nodeValue; if (!v) return; const k = v.trim(); const s = SHOWN[k]; if (s && !skip(t.parentNode)) t.nodeValue = v.replace(k, s); };
  const walk = (n) => { if (n.nodeType === 3) return fix(n); if (n.nodeType !== 1 || skip(n)) return; const w = document.createTreeWalker(n, NodeFilter.SHOW_TEXT); let t; while ((t = w.nextNode())) fix(t); };
  const start = () => { walk(document.body); new MutationObserver((ms) => { for (const m of ms) { if (m.type === 'characterData') fix(m.target); else m.addedNodes.forEach(walk); } }).observe(document.body, { childList: true, subtree: true, characterData: true }); };
  if (document.body) start(); else document.addEventListener('DOMContentLoaded', start);
})();
</script>""" % data
after('</head>', '')  # the anchor must be unique
i = src.index('</head>')
src = src[:i] + HT(script) + src[i:]

# 2. search finds a preset by its shown name too: the preset menu and the bank browser
after("const q = PM.q.toLowerCase(); return (", JS("(window.__presetShown ? window.__presetShown(e.name) + ' ' : '') + "))
after("description: helixHay(e)", JS(" + ' ' + (window.__presetShown ? window.__presetShown(e.name) : '')"))

# check: without the NM blocks it is trial 53
strip = re.sub(r'<!--F\{--><!--NM-->.*?<!--\}F-->', '', src, flags=re.S)
strip = re.sub(r'/\*F\{\*//\*NM\*/.*?/\*\}F\*/', '', strip, flags=re.S)
if strip != orig: sys.exit('removing the NM blocks does not give trial 53')
out = D / 'mosaic-formula-trial-54.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', len(names), 'display names; without them: identical to trial 53')
