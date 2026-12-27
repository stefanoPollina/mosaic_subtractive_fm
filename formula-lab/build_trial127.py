"""Trial 127 = trial 126 + (tag P7): the PRESET page's ABOUT THIS PRESET card keeps one height whatever preset is playing.
It changed height as the ORB passed between corners (the owner saw the panel bounce): the FX chips wrapped to 1-3 lines, the LAYER B row came
and went, and long lines wrapped. Now: LAYER A and LAYER B rows are always there (dimmed 'off' when a layer is off), the FX row is always two
chip lines tall (chips that don't fit become a '+N' chip whose tooltip lists them; every chip's name is in the row's tooltip), and text rows
stay on one line with an ellipsis.
Also in ORB FX (both lost there since trial 115): the header's LAYER A / LAYER B switch is back (trial 121 brought back the pages but not it),
and the SOURCE strip's KEYBOARD button shows whatever the source is (it only showed with MOSAIC SOUND, so with a loop there was no keyboard). Removing the P7 blocks gives trial 126 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-126.html').read_text(encoding='utf-8')
orig = src
TAG = 'P7'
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
at(".bka-viz small{display:block;font-size:8.5px;letter-spacing:.14em;color:#8a909b;margin-bottom:3px}",
   B("\n.bka-row>span{min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.bka-row.bka-offrow>span{opacity:.35}"
     ".bka-chips.bka-fx{height:43px;overflow:hidden;align-content:flex-start;min-width:0}.bka-chips .bka-more{color:var(--accent,#e2a84a);border-style:dashed}"))
at("BPM</span></div>`;\n  }",
   B("\n    { const rows = [...box.querySelectorAll('.bka-row')], byName = (n) => rows.find((r) => r.firstChild && r.firstChild.textContent === n), eng = byName('ENGINES'), fxR = byName('FX');"
     "\n      const offRow = (n) => { const r = document.createElement('div'); r.className = 'bka-row bka-offrow'; r.innerHTML = '<b>' + n + '</b><span>off</span>'; return r; };"
     "\n      if (!A && eng) eng.after(offRow('LAYER A')); if (!B) { const a = byName('LAYER A') || box.querySelector('.bka-offrow'); if (a) a.after(offRow('LAYER B')); }"
     "\n      const ch = fxR && fxR.querySelector('.bka-chips'); if (ch) { ch.classList.add('bka-fx'); const all = [...ch.children]; fxR.title = all.map((c) => c.textContent).join(' · ');"
     "\n        if (ch.scrollHeight > ch.clientHeight + 1) { const more = document.createElement('span'); more.className = 'bka-chip bka-more'; ch.appendChild(more); const hid = [];"
     "\n          while (all.length && ch.scrollHeight > ch.clientHeight + 1) { const c = all.pop(); hid.unshift(c.textContent); c.remove(); more.textContent = '+' + hid.length; }"
     "\n          more.title = hid.join(' · '); } } }"), cut=len("BPM</span></div>`;"))
at("if (sb) sb.textContent = 'Sequencer'; } }, 40);",
   B("\n      setTimeout(() => { document.querySelectorAll('nav.tabs .layer-edit button').forEach((b) => { b.classList.remove('ofx-hide'); b.style.visibility = ''; });   // trial 127: LAYER A / B back"
     "\n        const pl = document.querySelector('.ofx-strip .ofx-play'); if (pl && !document.querySelector('.ofx-kbd2')) { const k = document.createElement('button'); k.type = 'button'; k.className = 'ofx-kbd2'; k.textContent = 'KEYBOARD'; k.title = 'Show the keyboard in place of this strip.';"
     "\n          k.addEventListener('click', () => document.body.classList.add('ofx-keys')); pl.parentElement.appendChild(k); } }, 60);   // KEYBOARD beside PLAY/STOP when a loop is the source"))
at("body.ofx-mode .bed > :not(.ofx-strip) { display: none !important; }",
   B("\n.ofx-kbd2 { font-size: 10px; padding: 5px 8px; margin-left: auto; align-self: center; } .ofx-strip.ofx-msrc .ofx-kbd2 { display: none !important; }   /* trial 127: KEYBOARD with any source */"))
if strip(src) != orig: sys.exit('CHECK FAILED: trial 127 without its P7 blocks differs from trial 126')
(D / 'mosaic-formula-trial-127.html').write_text(src, encoding='utf-8'); print('wrote trial 127', len(src))
