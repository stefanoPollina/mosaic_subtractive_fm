"""Trial 125 = trial 124 + (tag P5): ORB FX's tempo goes both ways; the ORB pad is centred.
- ORB FX's BPM (SOURCE strip) used to force the sequencer's tempo several times a second, so 130 set on Mosaic's SEQ page or BPM control
  snapped back to it. With MOSAIC SOUND as the source a tempo set on Mosaic's side now wins and the BPM knob follows; with a loop the
  loop's tempo still leads (the loop plays at its own speed).
- The ORB page's grid sat 11 px left of centre (9 px gap left, 32 px right): the gaps are equal now, so the pad is centred (Mosaic and ORB FX).
Removing the P5 blocks gives trial 124 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-124.html').read_text(encoding='utf-8')
orig = src
TAG = 'P5'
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
at("        const o = X(); if (playing && state.seq && state.seq.bpm !== o.bpm) { state.seq.bpm = o.bpm; schedule(); }", B(" ofxBpmSync();"), cut=0)
at("      await ready(); stopSrc(); const o = X(); state.seq.bpm = o.bpm;", B(" ofxBpmSync();"), cut=len("      await ready(); stopSrc();"))
JS = r"""
      // ===== trial 125: the tempo both ways (MOSAIC SOUND: a tempo set on Mosaic's side wins, the BPM knob follows)
      let bpmForced = null;
      function ofxBpmSync() { const o = X(), sb = state.seq && +state.seq.bpm;
        if (X().src === 'mosaic' && bpmForced !== null && Number.isFinite(sb) && sb !== bpmForced && sb !== o.bpm) { o.bpm = Math.max(50, Math.min(220, sb)); paintAll(); }
        bpmForced = o.bpm; }
"""
at("      window.__ofx = { X, play, stop,", B(JS), cut=0)
CSS = "\n.page-orb .orb-grid { margin-left: 23px; }   /* trial 125: the same gap both sides (9 + 23 = 32), the pad centred */\n"
at('/*F{*//*PC*/\n.page-orb .orb-pc-slot', B(CSS), cut=0)
if strip(src) != orig: sys.exit('CHECK FAILED: trial 125 without its P5 blocks differs from trial 124')
(D / 'mosaic-formula-trial-125.html').write_text(src, encoding='utf-8'); print('wrote trial 125', len(src))
