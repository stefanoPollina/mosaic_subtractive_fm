"""Trial 128 = trial 127 + (tag Q8): the ORB page's corner LOAD drop-downs list the whole bank (all 1,045: factory, spec, imported and the
owner's own), grouped by category as on the PRESET page, in place of the built-in factory list only. The brief: everything in Mosaic is
available to ORB. For WT / FORMULA / ELEMENTS corners only presets that use that engine are listed (worked out once per engine and bank
size, then cached). ORB FX's corner picker already listed the whole bank.
Also: the RINGS view draws when the corners hold presets (PRESETS ON, and always in ORB FX), as STAR, KALEIDO and DUST already did; it only drew with ORB ON. Removing the Q8 blocks gives trial 127 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-127.html').read_text(encoding='utf-8')
orig = src
TAG = 'Q8'
def strip(t):
    mk, end = '/*F{*//*' + TAG + '*/', '/*}F*/'
    out, i = [], 0
    while True:
        j = t.find(mk, i)
        if j < 0: out.append(t[i:]); break
        out.append(t[i:j]); k = t.find(end, j)
        if k < 0: sys.exit('unclosed block')
        i = k + len(end)
    return ''.join(out)
def at(anchor, add, cut=None):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    i = src.find(anchor) + (len(anchor) if cut is None else cut)
    src = src[:i] + add + src[i:]
B = lambda body: '/*F{*//*' + TAG + '*/' + body + '/*}F*/'
at("o.value = p.name; sel.append(o); }); };\n      sel.addEventListener('focus', fill); sel.addEventListener('pointerdown', fill);",
   B("\n      const hxFill = () => { const e = pcS().engine, H = window.MosaicHelix, A = H && H.all ? H.all() : null; if (!A) return; const key = e + '|' + A.length; if (sel._hxKey === key) return;"
     "\n        const C = window.__pcHx || (window.__pcHx = {}); if (!C[key]) { C[key] = []; A.forEach((x, i) => { if (e !== 'm') { let st; try { st = H.stateOf(x); } catch (_) { return; } if (!st || !usable(st, e)) return; } C[key].push(i); }); }"
     "\n        sel._hxKey = key; sel._hx = A; selFor = e; sel.innerHTML = ''; const o0 = el('option', '', 'LOAD…'); o0.value = ''; sel.append(o0); const G = new Map();"
     "\n        C[key].forEach((i) => { const x = A[i], g = x.group || x.category || 'Other'; if (!G.has(g)) { const og = el('optgroup', ''); og.label = g; G.set(g, og); } const o = el('option', '', x.name); o.value = 'hx:' + i; G.get(g).append(o); });"
     "\n        G.forEach((og) => sel.append(og)); };"
     "\n      sel.addEventListener('focus', hxFill); sel.addEventListener('pointerdown', hxFill);"
     "\n      sel.addEventListener('change', () => { const v = sel.value; if (v.indexOf('hx:') !== 0) return; sel.value = ''; const x = sel._hx && sel._hx[+v.slice(3)]; if (!x) return;"
     "\n        let st; try { st = normalize(clone(window.MosaicHelix.stateOf(x))); } catch (_) { return; } const part = pcPart(st, pcS().engine); if (!part) return;"
     "\n        const sl = pcS().slots.slice(), na = pcS().names.slice(); sl[k] = part; na[k] = x.name; pcPut({ slots: sl, names: na }); });   // trial 128: the whole bank"))
at("if (s.view !== 'off' && s.on) {", B(" || (s.view !== 'off' && s.pc && s.pc.on)"), cut=len("if (s.view !== 'off' && s.on"))
if strip(src) != orig: sys.exit('CHECK FAILED: trial 128 without its Q8 blocks differs from trial 127')
(D / 'mosaic-formula-trial-128.html').write_text(src, encoding='utf-8'); print('wrote trial 128', len(src))
