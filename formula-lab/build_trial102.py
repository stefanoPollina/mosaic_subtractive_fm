"""Trial 102 = trial 101 + (tag OM): ORB's functions laid out methodically either side of the pad.
- The corner indicators stay nested together as one 2 x 2 cluster (the design brief), with their PRESETS and ENGINE lines under
  them in the same CORNERS panel, and MORPH under it (ORB ON, presets, X / Y / FOCUS). Right of the pad: ORBIT, then LOOK
  (view, repeats, skin and the view's own dials), so both sides end level.
- One way of laying out every line: a label column, then the controls filling the rest at one height, buttons of one shape.
Removing the OM blocks gives trial 101 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-101.html').read_text(encoding='utf-8')
orig = src
TAG = 'OM'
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
      queueMicrotask(() => { /* trial 102 (after ORBIT exists): methodical sides. Cards by their corners; every line a label column + controls */
        const P = (side, t) => [...side.children].find((p) => ((p.querySelector('h3') || {}).textContent || '').trim().startsWith(t));
        const mP = P(lft, 'MORPH'), cP = P(lft, 'CORNERS'), oP2 = P(right, 'ORBIT');
        const cards = cP ? [...cP.querySelectorAll('.orb-card')] : [];
        const line = (name, ...els) => { const r = el('div', 'orb-line'); r.append(lab(name)); const c = el('div', 'orb-lctl'); els.filter(Boolean).forEach((e) => c.append(e)); r.append(c); return r; };
        const sub = (t) => el('div', 'orb-sub', t);
        if (mP && cards.length === 4 && oP2) {
          const r1 = mP.querySelector('.orb-morph1'), onB = r1 && r1.querySelector('.orb-on'), preS = r1 && r1.querySelector('.orb-presets'), xyz = mP.querySelector('.orb-dials');
          const stacks = [...mP.querySelectorAll(':scope > .orb-stack')], vr = stacks.find((s) => !s.querySelector('.orb-pcon')), pr = stacks.find((s) => s.querySelector('.orb-pcon'));
          const vk = vr ? [...vr.children] : [], views = [...mP.querySelectorAll(':scope > .orb-viewrow')].map((vrw) => { const kids = [...vrw.children], l0 = kids[0] && kids[0].classList.contains('orb-lab') ? kids.shift().textContent : 'DUST'; const ln = line(l0, ...kids); ln.style.display = vrw.style.display; ln.__src = vrw; return ln; });
          const play = [sub('PLAY'), line('ORB', onB, preS)]; if (xyz) { xyz.style.marginLeft = ''; xyz.classList.add('orb-k3'); play.push(xyz); }
          const look = [sub('LOOK'), line('VIEW', vk[1]), line('REPEATS', vk[3]), line('SKIN', vk[5])].concat(views);
          [...mP.children].forEach((c) => { if (c.tagName !== 'H3') c.remove(); }); play.slice(1).forEach((n) => mP.append(n)); const [lkP] = panel('orb-look', 'LOOK'); look.slice(1).forEach((n) => lkP.append(n)); mP.__look = lkP;
          // ORBIT
          const ok = [...oP2.children], o1 = ok[1], orbOn = o1 && o1.querySelector('.switch'), shape = o1 && o1.querySelector('select');
          const segRow = (i) => ok[i] && ok[i].querySelector('.segs'), sel7 = ok[7] ? [...ok[7].querySelectorAll('select')] : [];
          const keep = [ok[2], ok[3], ok[4]], okn = ok[8];
          const orbit = [line('ORBIT', orbOn, shape)].concat(keep, [line('MOTION', segRow(5)), line('DIRECTION', segRow(6)), line('DIVISION', sel7[0]), line('STEP', sel7[1])]); if (okn) { okn.classList.add('orb-k5'); orbit.push(okn); }
          [...oP2.children].forEach((c, i) => { if (c.tagName !== 'H3' && i !== 9 && i !== 10) c.remove(); }); orbit.forEach((n) => oP2.insertBefore(n, ok[9] || null));
          // CORNER PRESETS stay with the corners: under the 2 x 2 cluster, in the same CORNERS panel
          if (pr) { const pk = [...pr.children]; cP.append(line('PRESETS', pk[0]), line('ENGINE', pk[2])); }
          lft.innerHTML = ''; right.innerHTML = ''; lft.append(cP, mP); right.append(oP2, mP.__look);
          widgets.push({ path: 'orb', paint: () => views.forEach((ln) => { if (ln.__src) ln.style.display = ln.__src.style.display; }) });
        }
      });
"""
at("dl.style.gridTemplateColumns = 'repeat(3,minmax(0,1fr))'; } }\n      }\n/*}F*/", B(JS), cut=len("dl.style.gridTemplateColumns = 'repeat(3,minmax(0,1fr))'; } }\n      }\n/*}F*/"))
CSS = (".page-orb.on{padding-right:16px}.page-orb .orb-strip select{height:26px!important;padding:0 26px 0 8px!important;line-height:26px!important}.page-orb .orb-strip button,.page-orb .orb-strip .switch{height:26px!important;padding-top:0!important;padding-bottom:0!important;display:flex!important;align-items:center;justify-content:center;line-height:1!important}.page-orb .orb-strip .segs button{height:24px!important}"
       ".page-orb .orb-side3>.orb-card{flex:0 0 auto}.page-orb .orb-mid{flex:1 1 auto;min-height:0;overflow-y:auto;display:flex;flex-direction:column;gap:6px}"
       ".page-orb .orb-mid>.orb-panel{flex:0 0 auto}"
       ".orb-line{display:grid;grid-template-columns:64px minmax(0,1fr);gap:6px;align-items:center;min-height:24px}"
       ".orb-lctl{display:flex;gap:4px;min-width:0}.orb-lctl>*{flex:1 1 0;min-width:0}"
       ".orb-lctl>.switch,.orb-lctl>button{height:24px;border-radius:4px!important;padding:0 6px!important;white-space:nowrap}"
       ".orb-lctl>select{height:24px}.orb-lctl>.segs{display:flex;width:100%}.orb-lctl>.segs button{flex:1 1 0;min-width:0!important;height:22px;padding:0 3px!important;font-size:9px}"
       ".orb-sub{font-size:9px;letter-spacing:.14em;color:var(--orb-dim);margin:2px 0 0}"
       ".orb-lctl>.orb-dials{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;margin:0!important;flex:3 1 0}.page-orb .orb-lctl>.orb-dials.orb-k5{grid-template-columns:repeat(5,minmax(0,1fr))!important}.page-orb .orb-k3{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;margin:0!important}"
       ".page-orb .orb-strip .orb-dials.orb-k5{display:grid!important;grid-template-columns:repeat(5,minmax(0,1fr))!important;margin:0!important}"
       ".page-orb .orb-side3 .orb-card{padding:5px 8px;gap:4px}.page-orb .orb-side3 .orb-card h3{font-size:9px;letter-spacing:.08em;margin:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}"
       ".page-orb .orb-side3 .orb-card{display:grid!important;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:4px 6px;align-items:center}"".page-orb .orb-side3 .orb-card>h3{grid-column:1/-1}.page-orb .orb-side3 .orb-card>select,.page-orb .orb-side3 .orb-card>.orb-what{width:100%;min-width:0;height:24px}"".page-orb .orb-side3 .orb-card>.orb-bar{grid-column:1/-1;height:3px}.page-orb .orb-side3 .orb-card>.orb-pc{grid-column:1/-1;min-height:0}.page-orb .orb-side3 .orb-card>.orb-pc:empty{display:none}")
at(".orb-cards{display:grid;", B(CSS), cut=0)
if strip(src) != orig: sys.exit('CHECK FAILED: trial 102 without its OM blocks differs from trial 101')
out = D / 'mosaic-formula-trial-102.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'OM blocks; without them: identical to trial 101')
