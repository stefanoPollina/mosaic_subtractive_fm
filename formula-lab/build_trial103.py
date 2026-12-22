"""Trial 103 = trial 102 + (tag LY): ORB and Resonant SETUP laid out like the rest of Mosaic (the earlier pages are the brief).
ORB
- Two full-height columns either side of the pad, every panel's on switch in its header (as FILTER / LFO on PLAY).
- CORNERS: the four corners stay nested together, as plain rows (number, engine, preset, share bar), ENGINE under them.
- MORPH: presets and X / Y / FOCUS. MIX (new, under MORPH): the four corners' share of the sound as tall meters, from the
  same values as the thin bars, so the column's spare height shows what is playing.
- Right: ORBIT, then LOOK.
RESONANT SETUP (every instrument)
- Tiled rows of panels as on PLAY: RESONANT ELEMENTS | INSTRUMENT | SPACE, then BODY | TONE (frame drum: BODY | CONDITION |
  TONE), then PLAYING across the full width. Rows share one height and fill the page.
Removing the LY blocks gives trial 102 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-102.html').read_text(encoding='utf-8')
orig = src
TAG = 'LY'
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
JS = r"""
      queueMicrotask(() => queueMicrotask(() => { /* trial 103: ORB like the rest of Mosaic: on switches in headers, corners as rows, MIX meters */
        const pg = document.querySelector('.page-orb'), cP = lft.querySelector('.orb-cornerp'), mP = lft.querySelector('.orb-morph'), oP = right.querySelector('.orb-orbit'), lk = right.querySelector('.orb-look');
        if (!pg || !cP || !mP || !oP || !lk) return;
        pg.classList.add('ly');
        const head = (p, btn) => { const h = p.querySelector(':scope > h3'); if (!h || !btn) return; let w = h.querySelector('.ly-h'); if (!w) { w = el('div', 'ly-h'); h.append(w); } w.append(btn); };
        const lines = (p) => [...p.querySelectorAll(':scope > .orb-line')];
        const relabel = (ln, t) => { if (ln && ln.firstChild) ln.firstChild.textContent = t; };
        const cl = lines(cP); if (cl[0]) { const b = cl[0].querySelector('.orb-lctl > *'); head(cP, b); cl[0].remove(); }
        const ml = lines(mP); if (ml[0]) { const b = ml[0].querySelector('.orb-lctl > .switch, .orb-lctl > button'); head(mP, b); relabel(ml[0], 'PRESETS'); }
        const ol = lines(oP); if (ol[0]) { const b = ol[0].querySelector('.orb-lctl > .switch, .orb-lctl > button'); head(oP, b); relabel(ol[0], 'SHAPE'); }
        const [mx] = panel('orb-mix', 'MIX'); const mg = el('div', 'ly-mix'); mx.append(mg); lft.append(mx);
        const cards = [...cP.querySelectorAll('.orb-card')];
        const cols = cards.map((c) => { const col = el('div', 'ly-mc'), tr = el('div', 'ly-mt'), f = el('i', ''), v = el('b', ''), n = el('span', ''); tr.append(f); col.append(v, tr, n); mg.append(col); return { c, f, v, n, src: c.querySelector('.orb-bar i'), sel: c.querySelector('select'), h: c.querySelector('h3') }; });
        cols.forEach((m) => { const col = m.h ? getComputedStyle(m.h).color : ''; if (col) m.f.style.background = col; });
        const tick = () => { if (pg.classList.contains('on')) cols.forEach((m, k) => { const w = (m.src && m.src.style.width) || '0%'; if (m.f.style.height !== w) { m.f.style.height = w; m.v.textContent = Math.round(parseFloat(w) || 0) + '%'; } const o = m.sel && m.sel.selectedOptions[0], t = (k + 1) + ' ' + (o ? o.textContent : ''); if (m.n.textContent !== t) m.n.textContent = t; }); requestAnimationFrame(tick); };
        requestAnimationFrame(tick);
      }));
"""
at("ln.style.display = ln.__src.style.display; }) });\n        }\n      });\n/*}F*/", B(JS))
CSS = (
  # ORB: columns full height, panels tight, the last panel of each column takes the spare height
  ".page-orb.ly .orb-strip{display:flex!important;flex-direction:column;gap:6px;align-self:stretch!important;position:static!important;max-height:none!important;height:auto!important;overflow:visible!important}"
  ".page-orb.ly .orb-strip>.orb-panel{flex:0 0 auto;margin:0!important}.page-orb.ly .orb-strip>.orb-mix{flex:1 1 0;min-height:0}.page-orb.ly .orb-strip>.orb-orbit,.page-orb.ly .orb-strip>.orb-look{flex:1 1 auto;min-height:0;display:flex;flex-direction:column}.page-orb.ly .orb-orbit>.orb-dials,.page-orb.ly .orb-look>.orb-line:last-child{margin-top:auto!important}"
  ".page-orb.ly .orb-grid3{margin-bottom:-1px}.page-orb.ly .orb-panel>h3{display:flex;justify-content:space-between;align-items:center;min-height:26px}"
  ".page-orb.ly .ly-h{display:flex;gap:4px}.page-orb.ly .ly-h>*{height:26px!important;width:auto!important;min-width:96px;padding:0 12px!important;flex:0 0 auto}"
  # corners as rows: number, engine, preset, share bar
  ".page-orb.ly .orb-cgrid{display:flex!important;flex-direction:column;gap:7px}"
  ".page-orb.ly .orb-cgrid>.orb-card{display:grid!important;grid-template-columns:108px minmax(0,1fr) 84px;gap:3px 6px;align-items:center;border:0!important;background:none!important;padding:0!important;box-shadow:none!important;min-height:0!important}"
  ".page-orb.ly .orb-cgrid>.orb-card>h3{grid-column:1!important;font-size:10px!important;margin:0}.page-orb.ly .orb-cgrid>.orb-card>select{grid-column:2}.page-orb.ly .orb-cgrid>.orb-card>.orb-what{grid-column:3}"
  ".page-orb.ly .orb-cgrid>.orb-card>.orb-bar{grid-column:2/4!important;height:3px}.page-orb.ly .orb-cgrid>.orb-card>.orb-pc{display:none!important}"
  # MIX meters
  ".page-orb.ly .ly-mix{flex:1 1 auto;min-height:60px;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;padding:2px 6px 0}"
  ".page-orb.ly .ly-mc{display:flex;flex-direction:column;align-items:center;gap:4px;min-height:0}.page-orb.ly .ly-mc>b{color:var(--orb-acc,#e0a43a);font-weight:400;font-size:10px}"
  ".page-orb.ly .ly-mc>span{font-size:9px;letter-spacing:.1em;color:var(--orb-dim,#8d8f94);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}"
  ".page-orb.ly .ly-mt{flex:1 1 auto;width:22px;min-height:20px;border:1px solid rgba(255,255,255,.08);border-radius:3px;background:rgba(0,0,0,.25);display:flex;align-items:flex-end;overflow:hidden}"
  ".page-orb.ly .ly-mt>i{display:block;width:100%;height:0;background:#e0a43a;transition:height .08s linear}"
  # RESONANT SETUP: tiled rows (every instrument)
  ".page-elements .re-setup.re-setup72:not([style*=\"none\"]){display:grid!important;grid-template-columns:repeat(12,minmax(0,1fr))!important;grid-template-rows:minmax(0,1fr) auto auto!important;gap:8px!important;align-items:stretch!important;min-height:calc(100% - 52px)!important}"
  ".page-elements .re-setup.re-setup72>.re-col{display:contents!important}"
  ".page-elements .re-setup72 .re-panel{margin:0!important;min-width:0;align-self:stretch!important}"
  ".page-elements .re-setup72 .re-engine{grid-area:1/1/2/4!important}.page-elements .re-setup72 .re-inst{grid-area:1/4/2/8!important}.page-elements .re-setup72 .re-space{grid-area:1/8/2/13!important}"
  ".page-elements .re-setup72 .re-body{grid-area:2/1/3/7!important}.page-elements .re-setup72 .re-tone{grid-area:2/7/3/13!important}"
  ".page-elements .re-setup72:has(.re-cond:not([style*=\"none\"])) .re-body{grid-area:2/1/3/6!important}.page-elements .re-setup72 .re-cond{grid-area:2/6/3/9!important}.page-elements .re-setup72:has(.re-cond:not([style*=\"none\"])) .re-tone{grid-area:2/9/3/13!important}"
  ".page-elements .re-setup72 .re-playpanel{grid-area:3/1/4/13!important}"
  ".page-elements .re-setup72>.re-col>.re-panel>:nth-child(2){margin-top:0!important}.page-elements .re-setup72>.re-col>.re-panel>:last-child{margin-bottom:0!important}"
  ".page-elements .re-setup72 .re-body .re-dials,.page-elements .re-setup72 .re-tone .re-dials{grid-template-columns:repeat(auto-fit,minmax(46px,1fr))!important}"
  ".page-elements .re-setup72 .re-inst>.re-chips,.page-elements .re-setup72 .re-space>.re-dials{margin-top:auto!important}"
)
at(".orb-cards{display:grid;", B(CSS), cut=0)
if strip(src) != orig: sys.exit('CHECK FAILED: trial 103 without its LY blocks differs from trial 102')
out = D / 'mosaic-formula-trial-103.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'LY blocks; without them: identical to trial 102')
