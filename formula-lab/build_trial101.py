"""Trial 101 = trial 100 + (tag R1): one RHYTHM / PHRASE page layout for every instrument; only the lanes scroll.
- The page keeps the same three columns whatever the instrument: the playing on the left, the rhythm or phrase and its lanes
  in the centre, the sound on the right. Switching between a drum and the didj no longer rearranges the page.
- LEFT, every instrument: EXCITE (gesture, mallet, force, rate, hold, roll gap, pressure, bend), moved here from SETUP (it
  is how it is played); the breath instruments add BREATH & MOUTH, PULSE GATE and FEEL under it.
- RIGHT: the breath instruments: MOUTH & VOICE (as before); the others: PERFORM (force, position, mute, water, cutoff,
  reso, SUSTAIN, CHOKE), in the same place.
- The page itself no longer scrolls: the columns fit the window, and only the LANES scroll (the side columns scroll on
  their own if a window is very short). The syllable chips under the phrase line fold away (the grid shows the same
  steps) to give the lanes room.
- The sub-tab bar is solid: nothing shows behind it.
Removing the R1 blocks gives trial 100 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-100.html').read_text(encoding='utf-8')
orig = src
TAG = 'R1'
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
JS = r"""    { /* trial 101: one layout for every instrument; EXCITE to the left; PERFORM on the right for the struck ones; only the lanes scroll */
      const rv = views.rhythm, rm = rv && rv.querySelector('.re-main'), left = rv && rv.querySelector('.re-pleft'), right = rv && rv.querySelector('.re-pright');
      if (rv && rm && left && right) {
        const exP = grid.querySelector('.re-excite');
        { const kids = [...left.children], h = kids[0]; let i = 1; while (i < kids.length && !kids[i].classList.contains('re-pgrp')) { kids[i].style.display = 'none'; i++; } }   /* the copies of gesture, force and rate */
        if (exP) { exP.classList.add('re-pside'); left.after(exP); exP.querySelectorAll('.re-dials').forEach((d) => d.style.setProperty('--cols', 3)); }
        const lcol = el('div', 're-lcol'); rv.insertBefore(lcol, rm); if (exP) lcol.append(exP); lcol.append(left);
        const perf = performCol(); perf.classList.add('re-pside', 're-pperf'); const rcol = el('div', 're-rcol'); rv.append(rcol); rcol.append(right, perf);
        left.querySelector('h3') && (left.querySelector('h3').textContent = 'BREATH');
        const lw = el('div', 're-lanesbox'); [...rm.querySelectorAll(':scope > .re-lanes-top, :scope > .re-lane')].forEach((p) => lw.append(p)); rm.append(lw);
        const fit = () => { if (!rv.classList.contains('on')) return; const top = rv.getBoundingClientRect().top - pageNode.getBoundingClientRect().top + pageNode.scrollTop, k = pageNode.offsetHeight ? pageNode.getBoundingClientRect().height / pageNode.offsetHeight : 1;
          const h = Math.max(320, Math.floor(pageNode.clientHeight - top / (k || 1) - 10)); rv.style.height = h + 'px'; };
        try { new ResizeObserver(fit).observe(pageNode); } catch (e) { /* old browser: the page scrolls as before */ }
        widgets.push({ path: 'elementsLab', paint: () => { const br = E.isBreath(L0().inst); rv.classList.remove('re-v-wide'); left.style.display = br ? '' : 'none'; right.style.display = br ? '' : 'none'; perf.style.display = br ? 'none' : ''; requestAnimationFrame(fit); } });
        viewBar.addEventListener('click', () => requestAnimationFrame(fit));
      }
    }
"""
at("    showView(view);\n    return pageNode;\n  }", B(JS), cut=0)
CSS = (".page-elements .re-views{top:-8px;margin-top:-8px;padding-top:12px;background:var(--bg,#0b0c0e)}"
       ".re-view.on.re-v-play{grid-template-columns:290px minmax(0,1fr) 290px;align-items:stretch;overflow:hidden}"
       ".re-v-play .re-lcol,.re-v-play .re-rcol{display:flex;flex-direction:column;gap:8px;min-height:0;overflow-y:auto;overflow-x:hidden}"
       ".re-v-play .re-lcol>.re-panel,.re-v-play .re-rcol>.re-panel{flex:0 0 auto}"
       ".re-v-play .re-excite .segs{display:flex;flex-wrap:wrap}.re-v-play .re-excite .segs button{flex:1 1 auto;min-width:0!important;padding:0 4px!important;font-size:9px}"
       ".re-v-play .re-excite .re-row{grid-template-columns:52px minmax(0,1fr)}"
       ".re-v-play>.re-main{min-height:0;overflow:hidden}.re-v-play>.re-main>*{flex:0 0 auto}.re-v-play .re-lanesbox>*{flex:0 0 auto}.re-v-play .re-lcol>.re-panel,.re-v-play .re-rcol>.re-panel{align-self:stretch;width:auto;max-width:none}.re-v-play>.re-main>.re-lanesbox{flex:1 1 auto;min-height:120px;overflow-y:auto;display:flex;flex-direction:column;gap:8px}"
       ".re-v-play .re-mchips{display:none}")
at(".re-dials{display:grid;", B(CSS), cut=0)
if strip(src) != orig: sys.exit('CHECK FAILED: trial 101 without its R1 blocks differs from trial 100')
out = D / 'mosaic-formula-trial-101.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'R1 blocks; without them: identical to trial 100')
