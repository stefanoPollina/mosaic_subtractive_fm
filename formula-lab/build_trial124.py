"""Trial 124 = trial 123 + (tag P4): the page stops jamming its own main thread (Mosaic and ORB FX).
- The last-state save (the whole patch as JSON into the browser's storage) ran on every change: with a busy preset or an ORB FX rig of
  whole presets that was ~110 writes a second, hundreds of MB in seconds, and the page stalled for up to 1.3 s at a time (late notes).
  Now it is written at most every 1.5 s, always the latest, and straight away when the tab is hidden or closed.
- ORB FX: a morphing reverb length rebuilds its impulse only on a 20% change, at most every 0.7 s (it rebuilt every ~0.25 s while gliding).
- paintAll (every knob and view of the page) runs at most once per screen frame: an automation step repainted the whole page once per
  automated lane (a complex pattern: dozens of full repaints per step, the lag on complex patterns).
- A knob only redraws when its value changed (paintAll used to rewrite every knob of every page).
Removing the P4 blocks gives trial 123 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-123.html').read_text(encoding='utf-8')
orig = src
TAG = 'P4'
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
SAVE = r"""
// trial 124: the last-state save at most every 1.5 s (the latest), and at once when the tab is hidden or closed
let lsPend = null, lsTimer = 0;
function lsFlush() { lsTimer = 0; if (!lsPend) return; const v = lsPend; lsPend = null; try { localStorage.setItem(LAST_STATE, JSON.stringify(v)); } catch (err) { /* private mode or full */ } }
window.addEventListener('pagehide', lsFlush); document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden') lsFlush(); });
"""
at("function saveLastState(value) {\n  try {\n    localStorage.setItem(LAST_STATE, JSON.stringify(value));", B(SAVE), cut=0)
at("function saveLastState(value) {\n", B("  if (!window.__lsNow) { lsPend = value; if (!lsTimer) lsTimer = setTimeout(lsFlush, 1500); return; }\n"))
# knobs: redraw only when the value changed
at("      const n = clamp(norm(current), 0, 1);\n      arc.style.strokeDashoffset = String(sweep * (1 - n));", B(" if (paint.__n === n && paint.__v === current) return; paint.__n = n; paint.__v = current;"), cut=len("      const n = clamp(norm(current), 0, 1);"))
# ORB FX: a morphing reverb length rebuilds its impulse only on a 20% change, at most every 0.7 s
at("    if (Math.abs(decay - this.reverbSeconds) > 0.25) this.setReverbDecay(decay);", B(" && (!window.MOSAIC_OFX || (Math.abs(decay - this.reverbSeconds) > this.reverbSeconds * 0.2 && performance.now() - (this.__rvT || 0) > 700 && (this.__rvT = performance.now())))"), cut=len("    if (Math.abs(decay - this.reverbSeconds) > 0.25"))
# paintAll: at most one full repaint per screen frame (an automation step used to repaint the whole page once per automated lane)
at("  function paintAll() {\n    widgets.forEach((widget) => widget.paint());", B("  { const paintAll0 = paintAll; let paintQ = 0; paintAll = function () { if (window.__paintNow) return paintAll0(); if (paintQ) return; paintQ = requestAnimationFrame(() => { paintQ = 0; paintAll0(); }); }; }\n"), cut=0)
if strip(src) != orig: sys.exit('CHECK FAILED: trial 124 without its P4 blocks differs from trial 123')
(D / 'mosaic-formula-trial-124.html').write_text(src, encoding='utf-8'); print('wrote trial 124', len(src))
