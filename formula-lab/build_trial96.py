"""Trial 96 = trial 95 + (tag RS): Resonant Elements restructured around playing it (layout only; nothing removed).
- The RESONANT ELEMENTS panel (SETUP) tidied: one label column and one control column, every control the same height and
  shape (POWER, FOLLOW, MODE, FX, VOICES, ENGINES), in place of the assortment of pills, small segments and a select.
- The sub-tabs (SETUP, PHRASE / RHYTHM, SURFACE, PADS, SCENES) stay at the top while the page scrolls, and PHRASE / RHYTHM
  comes straight after SETUP.
- The PHRASE page is built around the phrase and its lanes: they sit in the centre; the playing controls around them, the
  breath on the left (GESTURE, FORCE, RATE, BREATH & MOUTH, PULSE GATE, FEEL), the mouth and voice on the right (MACROS,
  CHAMBER, VOICE & LIPS with VOICE and DUO, GLUE & SPACE). These are SETUP's PLAYER panel itself, moved (the way it is played
  is playing, not setup); SETUP keeps what the instrument is. For struck instruments (RHYTHM) the centre takes the full width.
- The lanes are lighter: ATT and DEC show only on a lane in ENV mode.
Removing the RS blocks gives trial 95 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-95.html').read_text(encoding='utf-8')
orig = src
TAG = 'RS'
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

ENG = r"""
    { // trial 96: the ENGINE panel as one label column and one control column, every control alike
      const k1 = [...r1.children], k2 = [...r2.children];
      const onSw = k1[0], folSeg = k1[2], modeSeg = k2[1], busSw = k2[2], voc = k2[4];
      const gEl = el('div', 're-enggrid');
      const line = (name, ctl, hint) => { const l = lab(name); if (hint) l.title = hint; gEl.append(l); const w = el('div', 're-engctl'); if (ctl) w.append(ctl); gEl.append(w); return w; };
      line('POWER', onSw, 'Resonant Elements on or off.'); line('FOLLOW', folSeg, 'Which of Mosaic\'s layers\' keys play Elements.'); line('MODE', modeSeg, 'BLEND: with Mosaic\'s own sound. SOLO: Mosaic silent.');
      line('FX', busSw, 'On: through Mosaic\'s FX (the SPACE). Off: straight to the master.'); line('VOICES', voc, 'How many notes at once.');
      r1.remove(); r2.remove(); eng.insertBefore(gEl, eng2); eng2.classList.add('re-engline');
    }
"""
at("    eng.append(r1, r2, eng2);\n", B(ENG))

PAGE = r"""    { // trial 96: tabs (PHRASE / RHYTHM straight after SETUP); the PHRASE page with the phrase and lanes in the centre
      const bs = [...viewBar.querySelectorAll('button')], setupB = bs.find((b) => b.textContent.trim() === 'SETUP'), phB = bs.find((b) => /^(PHRASE|RHYTHM)$/.test(b.textContent.trim()));
      if (setupB && phB) setupB.after(phB);
      const rv = views.rhythm, snd = rv && rv.querySelector('.re-lsound'), rm = rv && rv.querySelector('.re-main');
      if (rv && snd && rm) {
        // the playing moves here from SETUP: the PLAYER panel's families go round the phrase (breath left, mouth and voice right)
        const brP = grid.querySelector('.re-breath'), groups = {};
        if (brP) brP.querySelectorAll('.re-pgrp').forEach((gq) => { const t = gq.querySelector('.re-sub'); if (t) groups[t.textContent.trim()] = gq; });
        const [left] = panel('re-pside re-pleft', 'PLAYING'), [right] = panel('re-pside re-pright', 'MOUTH & VOICE');
        { const kids = [...snd.children]; let cur = null; kids.forEach((c) => { if (c.classList.contains('re-sub')) cur = c.textContent.trim(); if (cur === 'GESTURE' && !/TRACT|DUO/.test(c.textContent)) left.append(c); }); }
        { const fb = dials(left, ['force', 'rate'], 3); fb.style.marginBottom = '2px'; }
        ['BREATH & MOUTH', 'PULSE GATE', 'FEEL'].forEach((n) => { if (groups[n]) left.append(groups[n]); });
        ['MACROS', 'CHAMBER', 'VOICE & LIPS', 'GLUE & SPACE'].forEach((n) => { if (groups[n]) right.append(groups[n]); });
        if (brP) brP.classList.add('re-moved');
        { const tr = [...snd.children].find((c) => c.classList.contains('re-row') && /TRACT/.test(c.textContent)); if (tr) { [...tr.children].forEach((x) => { if (/DUO/.test(x.textContent)) x.style.display = 'none'; }); (groups.CHAMBER || right).append(tr); } }   // TRACT with the chamber
        snd.remove(); rv.classList.remove('re-v-lanes2'); rv.classList.add('re-v-play');
        rv.insertBefore(left, rm); rv.append(right);
        [left, right].forEach((p) => p.querySelectorAll('.re-dials').forEach((d) => d.style.setProperty('--cols', Math.min(3, Math.max(1, d.children.length)))));
        widgets.push({ path: 'elementsLab', paint: () => { const br = E.isBreath(L0().inst); left.style.display = right.style.display = br ? '' : 'none'; rv.classList.toggle('re-v-wide', !br);
          // the lanes: ATT / DEC only on a lane in ENV mode
          rm.querySelectorAll('.re-lane').forEach((ln) => { const env = !!ln.querySelector('.segs button.on') && ln.querySelector('.segs button.on').textContent.trim() === 'ENV';
            ln.querySelectorAll('.re-lrng').forEach((r) => { if (/^ENV /.test(r.title)) { r.style.display = env ? '' : 'none'; const l = r.previousElementSibling; if (l) l.style.display = env ? '' : 'none'; } }); }); } });
        rm.addEventListener('click', () => Promise.resolve().then(() => rm.querySelectorAll('.re-lane').forEach((ln) => { const b = ln.querySelector('.segs button.on'), env = !!b && b.textContent.trim() === 'ENV';
          ln.querySelectorAll('.re-lrng').forEach((r) => { if (/^ENV /.test(r.title)) { r.style.display = env ? '' : 'none'; const l = r.previousElementSibling; if (l) l.style.display = env ? '' : 'none'; } }); })));
      }
    }
"""
at("    showView(view);\n    return pageNode;\n  }", B(PAGE), cut=0)

CSS = (".page-elements .re-views{position:sticky;top:0;z-index:6;background:var(--panel,#141516);padding:4px 0;margin:0 0 6px;box-shadow:0 6px 10px -8px rgba(0,0,0,.8)}"
       ".re-enggrid{display:grid;grid-template-columns:64px minmax(0,1fr);gap:6px 10px;align-items:center}"
       ".re-engctl{display:flex;min-width:0}.re-engctl>*{flex:1 1 auto;min-width:0}"
       ".re-engctl .segs{display:flex;width:100%}.re-engctl .segs button{flex:1 1 0;height:24px;min-width:0!important;padding:0 6px!important}"
       ".re-engctl .switch,.re-engctl>button{width:100%;height:24px;border-radius:4px!important;padding:0 6px}"
       ".re-engctl select{width:100%;height:24px}"
       ".re-engline{display:grid!important;grid-template-columns:64px minmax(0,1fr);gap:6px 10px;align-items:center;margin-top:6px}"
       ".re-engline .segs{display:flex;width:100%}.re-engline .segs button{flex:1 1 0;height:24px;min-width:0!important}"
       ".re-view.on.re-v-play{grid-template-columns:290px minmax(0,1fr) 290px}.page-elements .re-breath.re-moved{display:none!important}.re-pside .re-pgrp{border-left:0;padding:0;margin-top:4px;border-top:1px solid rgba(255,255,255,.07);padding-top:4px}.re-pside .re-pgrp>.re-sub{margin:0 0 2px}.re-engline .segs button{flex:1 1 0}"
       ".re-view.on.re-v-play.re-v-wide{grid-template-columns:minmax(0,1fr)}"
       ".page-elements .re-pside{align-self:start;gap:2px!important;padding:8px 10px}"
       ".re-pside .re-sub{margin:4px 0 1px;padding-top:4px}.re-pside .re-dials{gap:2px 4px}"
       ".re-pside .segs button{padding:0 3px!important;min-width:0!important;font-size:9px}"
       ".re-pside .segs{display:flex;flex-wrap:wrap}")
at(".re-dials{display:grid;", B(CSS), cut=0)

if strip(src) != orig: sys.exit('CHECK FAILED: trial 96 without its RS blocks differs from trial 95')
out = D / 'mosaic-formula-trial-96.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'RS blocks; without them: identical to trial 95')
