"""Trial 119 = trial 118 + (tag O4): ORB FX's FX tab shows every card again.
Trial 115 hid PSY FILTER GATE, ENVELOPE FILTER, RESO COMB and SIDECHAIN on ORB FX's FX tab (they work on Mosaic's own voices, not on a
loop), which left gaps in the page. Since MOSAIC SOUND and + MOSAIC (trials 116 and 118) they do work in ORB FX, so they are back, each
with a small MOSAIC ONLY tag (they shape Mosaic's sound, not the loop). The Mosaic page is unchanged (it always showed all of them).
Removing the O4 blocks gives trial 118 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-118.html').read_text(encoding='utf-8')
orig = src
TAG = 'O4'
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
CSS = r"""
.ofx-voice-tag { font-size: 8px; letter-spacing: .14em; color: var(--dim); border: 1px solid #343c4e; border-radius: 3px; padding: 1px 5px; margin: 0 auto 0 8px; white-space: nowrap; flex: 0 0 auto; }
"""
at('/*F{*//*PC*/\n.page-orb .orb-pc-slot', B(CSS), cut=0)
JS = r"""
      // ===== trial 119: the FX tab's synth-voice cards back (they shape Mosaic's sound), tagged MOSAIC ONLY
      // the FX page places its cards by their title text, so the tag goes beside the title (not in it), once the page has placed them
      let vTries = 0; const vTag = setInterval(() => { const pf = document.querySelector('.page-fx'); if (!pf || (!pf.dataset.mosaic && ++vTries < 60)) return; clearInterval(vTag);
        [...pf.querySelectorAll('.fx-head h3')].forEach((h) => { if (!VOICE_ONLY.test(h.textContent.trim())) return; const c = h.closest('.fx-card') || h.closest('section, .panel'); if (!c) return;
          c.classList.remove('ofx-hide'); const hd = h.parentElement; if (hd && !hd.querySelector('.ofx-voice-tag')) { const t = el('span', 'ofx-voice-tag', 'MOSAIC ONLY'); t.title = 'Works on Mosaic\'s own sound (MOSAIC SOUND or + MOSAIC), not on the loop.'; h.after(t); } }); }, 250);
"""
at("      window.__ofx = { X, play, stop,", B(JS), cut=0)
if strip(src) != orig: sys.exit('CHECK FAILED: trial 119 without its O4 blocks differs from trial 118')
(D / 'mosaic-formula-trial-119.html').write_text(src, encoding='utf-8'); print('wrote trial 119', len(src))
