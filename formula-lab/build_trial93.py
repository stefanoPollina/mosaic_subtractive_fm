"""Trial 93 = trial 92 + (tag RL): RHYTHM and LANES become one page. What a player does over time is one job: the
rhythm or phrase (which strokes or syllables, when) and the lanes (how the chamber, the breath and the gate move under it).
- The RHYTHM tab now holds, top to bottom: RHYTHM or PHRASE (as before), the STEP SEQUENCER (struck instruments), then the
  LANES; and on the right the SOUND column (gesture, macros, breath, mouth, voice, feel, body) in place of PERFORM.
- The separate LANES tab is gone (a page left on LANES opens on RHYTHM).
Removing the RL blocks gives trial 92 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-92.html').read_text(encoding='utf-8')
orig = src
TAG = 'RL'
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

# the lanes' painter, reachable from the merged page
at("      widgets.push({ path: 'lfo', paint: () => { if (view === 'lanes') paintL(); } });", B(" views.lanes.__paint = paintL;"))
JS = r"""    { // trial 93: RHYTHM + LANES on one page
      const lv = views.lanes, rv = views.rhythm;
      if (lv && rv) {
        const lm = lv.querySelector('.re-main'), rm = rv.querySelector('.re-main'), snd = lv.querySelector('.re-lsound'), perf = rv.children[1];
        if (lm && rm) [...lm.children].forEach((c) => rm.append(c));
        if (snd) { rv.append(snd); if (perf && perf !== snd) perf.style.display = 'none'; rv.classList.add('re-v-lanes', 're-v-lanes2'); }
        const tabB = [...viewBar.querySelectorAll('button')].find((b) => b.textContent.trim() === 'LANES'); if (tabB) tabB.style.display = 'none';
        const rB = [...viewBar.querySelectorAll('button')].find((b) => b.textContent.trim() === 'RHYTHM'); if (rB) rB.title = 'The rhythm or phrase, its step sequencer, and the lanes that move the sound under it, with the SOUND controls beside them.';
        delete views.lanes; lv.remove();
        const lp = lv.__paint; if (lp) { widgets.push({ path: 'lfo', paint: () => { if (view === 'rhythm') lp(); } }); }
        if (view === 'lanes') view = 'rhythm';
      }
    }
"""
at("    showView(view);\n    return pageNode;\n  }", B(JS), cut=0)
at("    const showView = (k) => {", B(" if (k === 'lanes' && !views.lanes) k = 'rhythm';"), cut=len("    const showView = (k) => {"))

if strip(src) != orig: sys.exit('CHECK FAILED: trial 93 without its RL blocks differs from trial 92')
out = D / 'mosaic-formula-trial-93.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'RL blocks; without them: identical to trial 92')
