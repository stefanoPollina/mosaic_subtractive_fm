"""Trial 91 = trial 90 + (tag LN): the didgeridoo's step sequencer where it is played: a LANES page on Resonant Elements.
Trial 87 let the step LFOs play Elements, but they were only reachable from the LFO page's route menus. LANES puts them on
Elements, next to RHYTHM: five step lanes (they are LFOs 4-8 of layer A, the ones the didj presets use), each with
- a destination: ELEM Force, Vowel, Air, Growl, Tongue, Glottis, Tension, Pulse gate (or FX Echo / Reverb for space on hits),
- DEPTH, LEN (2-16: odd lengths turn against the bar), DIV, GLIDE, and a MODE: STEP (a level per step), ENV (each step a
  swell or a tongued hit, ATT / DEC) or RAND (a new random level per step: with GLIDE, smoothed drift),
- the steps: drag a cell up / down for its level; Shift-click: ratchet x2 / x3 / x4; Alt-click: rest.
Quick starts: GATE (a pulse-gate pattern), DRIFT (smoothed random on the tongue), SWELL (breath swells on force), CLEAR.
Also: Arnhem Gallop (Hybrid)'s gate lane runs in triplet 8ths ('1/8t'; '1/12' is not a division the lanes know).
Removing the LN blocks gives trial 90 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-90.html').read_text(encoding='utf-8')
orig = src
TAG = 'LN'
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

at("['scenes', 'SCENES']/*F{*//*GS*/, ['rhythm', 'RHYTHM']/*}F*/", B(", ['lanes', 'LANES']"))
JS = r"""
    { // LANES (trial 91): the step lanes that play Elements (LFOs 4-8 of layer A), on Elements' own page
      const [, main] = makeView('lanes');
      const G0 = 3, NL = 5, MAXS = 16;
      const DESTS = [['off', 'OFF'], ['elForce', 'FORCE'], ['elVowel', 'VOWEL'], ['elAir', 'AIR'], ['elGrowl', 'GROWL'], ['elTongue', 'TONGUE'], ['elGlottis', 'GLOTTIS'], ['elTension', 'TENSION'], ['elGate', 'PULSE GATE'], ['fxecho', 'FX ECHO'], ['fxverb', 'FX REVERB']];
      const DIVS = ['1/4', '1/8', '1/8t', '1/16', '1/16t', '1/32', '1/2', '1/1'];
      const push = () => { try { if (typeof engine !== 'undefined' && engine.ready) engine.setState(state); } catch (e) { /* not ready */ } };
      const lfoAt = (i) => { if (!state.lfo) return null; let c = state.lfo[G0 + i]; if (!c) return null;
        if (!c.seq) c.seq = { on: false, div: '1/16', length: 16, bi: false, slew: 0, pattern: '', steps: [] };
        if (!Array.isArray(c.seq.steps)) c.seq.steps = []; while (c.seq.steps.length < 64) c.seq.steps.push({ m: 'step', v: 0 });
        if (!Array.isArray(c.routes)) c.routes = []; while (c.routes.length < 6) c.routes.push({ d: 'off', a: 0, t: 'own' });
        return c; };
      const elRoute = (c) => { const k = c.routes.findIndex((r) => r && /^el/.test(r.d)); return k >= 0 ? k : c.routes.findIndex((r) => r && DESTS.some((d) => d[0] === r.d && d[0] !== 'off')); };
      const modeOf = (c) => { const s = c.seq.steps[0] || {}; return s.m === 'env' ? 'env' : s.m === 'rand' ? 'rand' : 'step'; };
      const [hdr] = panel('re-lanes-top', 'LANES', 'Step lanes that play Elements: each moves one control (or gates the sound) step by step at the SEQ tempo. Odd lengths against the bar keep the chamber from looping. These are LFOs 4-8 of layer A (the LFO page shows the same).');
      const qs = el('div', 'segs re-lquick'); hdr.append(qs);
      const quick = (name, tipT, fn) => { const b = btn('', name, tipT); b.addEventListener('click', () => { fn(); push(); paintL(); }); qs.append(b); };
      const setLane = (i, o) => { const c = lfoAt(i); if (!c) return; const k0 = elRoute(c); const k = k0 >= 0 ? k0 : c.routes.findIndex((r) => !r || r.d === 'off');
        if (o.d !== undefined && k >= 0) c.routes[k] = { d: o.d, a: o.a == null ? 0.5 : o.a, t: 'own' };
        Object.assign(c.seq, { on: o.d !== 'off', div: o.div || c.seq.div, length: o.len || c.seq.length, slew: o.slew == null ? c.seq.slew : o.slew, ea: o.ea || c.seq.ea || 0.004, ed: o.ed || c.seq.ed || 0.16 });
        if (o.vals) for (let s = 0; s < 64; s++) c.seq.steps[s] = { m: o.m || 'step', v: o.vals[s % o.vals.length] }; };
      quick('GATE', 'Lane 1: a pulse gate in 16ths, each pulse a tongued hit (ENV), depth 70%. Turn up GATE MOUTH and GATE FEEL on SETUP.', () => setLane(0, { d: 'elGate', a: 0.7, div: '1/16', len: 16, m: 'env', slew: 0, ea: 0.004, ed: 0.16, vals: [1, 0.4, 0.7, 0.45, 1, 0.4, 0.85, 0.5, 1, 0.45, 0.7, 0.4, 1, 0.6, 0.9, 0.35] }));
      quick('DRIFT', 'Lane 2: smoothed random on the tongue, 7 steps of 8ths: the mouth never repeats.', () => setLane(1, { d: 'elTongue', a: 0.35, div: '1/8', len: 7, m: 'rand', slew: 0.35, vals: [1] }));
      quick('SWELL', 'Lane 3: breath swells on force, 5 half-notes (ENV, slow attack, long decay).', () => setLane(2, { d: 'elForce', a: 0.15, div: '1/2', len: 5, m: 'env', slew: 0, ea: 0.12, ed: 1.4, vals: [1, 0.45, 0.75, 0.3, 0.6] }));
      quick('CLEAR', 'All five lanes off.', () => { for (let i = 0; i < NL; i++) { const c = lfoAt(i); if (!c) continue; c.routes.forEach((r, k) => { if (r && DESTS.some((d) => d[0] === r.d)) c.routes[k] = { d: 'off', a: 0, t: 'own' }; }); c.seq.on = false; } });
      main.append(hdr);
      const rows = [];
      for (let i = 0; i < NL; i++) {
        const [p] = panel('re-lane', 'LANE ' + (i + 1));
        const top = row('re-row re-lane-top');
        const dsel = el('select', 'slim'); DESTS.forEach(([k, n]) => { const o = el('option', '', n); o.value = k; dsel.append(o); });
        const msegs = el('div', 'segs'); const mb = {}; [['step', 'STEP'], ['env', 'ENV'], ['rand', 'RAND']].forEach(([k, n]) => { const b = btn('', n); mb[k] = b; msegs.append(b);
          b.addEventListener('click', () => { const c = lfoAt(i); if (!c) return; for (let s = 0; s < 64; s++) { const st = c.seq.steps[s]; if (st.m !== 'off') st.m = k; if (k === 'rand') st.v = 1; } push(); paintL(); }); });
        const lsel = el('select', 'slim'); for (let n = 2; n <= MAXS; n++) { const o = el('option', '', String(n)); o.value = n; lsel.append(o); }
        const vsel = el('select', 'slim'); DIVS.forEach((d) => { const o = el('option', '', d); o.value = d; vsel.append(o); });
        const rng = (lo, hi, st, tipT) => { const r = el('input', 're-lrng'); r.type = 'range'; r.min = lo; r.max = hi; r.step = st; r.title = tipT; return r; };
        const depth = rng(0, 1, 0.01, 'DEPTH: how far the lane moves its control (on PULSE GATE: how deep the troughs dip).');
        const glide = rng(0, 0.95, 0.01, 'GLIDE: how smoothly it slides from step to step.');
        const ea = rng(0.002, 0.3, 0.001, 'ENV ATT: each step\'s rise.'), ed = rng(0.03, 2, 0.01, 'ENV DEC: each step\'s fall.');
        top.append(lab('TO'), dsel, msegs, lab('LEN'), lsel, lab('DIV'), vsel, lab('DEPTH'), depth, lab('GLIDE'), glide, lab('ATT'), ea, lab('DEC'), ed);
        const cells = el('div', 're-lcells'); const cl = [];
        for (let s = 0; s < MAXS; s++) { const c = el('div', 're-lcell'); const f = el('div', 're-lfill'); const t = el('span', 're-lrat'); c.append(f, t); cells.append(c); cl.push([c, f, t]);
          const setV = (ev) => { const L = lfoAt(i); if (!L) return; const r = c.getBoundingClientRect(); const v = Math.max(0, Math.min(1, 1 - (ev.clientY - r.top) / r.height)); const st = L.seq.steps[s]; if (st.m === 'off') st.m = modeOf(L); st.v = Math.round(v * 20) / 20; paintL(); };
          c.addEventListener('pointerdown', (ev) => { const L = lfoAt(i); if (!L) return; const st = L.seq.steps[s];
            if (ev.shiftKey) { st.r = st.r >= 4 ? 1 : (st.r || 1) + 1; push(); paintL(); return; }
            if (ev.altKey) { st.m = st.m === 'off' ? modeOf(L) : 'off'; push(); paintL(); return; }
            c.setPointerCapture(ev.pointerId); setV(ev); });
          c.addEventListener('pointermove', (ev) => { if (c.hasPointerCapture(ev.pointerId)) setV(ev); });
          c.addEventListener('pointerup', () => push()); }
        dsel.addEventListener('change', () => { const c = lfoAt(i); if (!c) return; const k0 = elRoute(c), k = k0 >= 0 ? k0 : c.routes.findIndex((r) => !r || r.d === 'off');
          if (k >= 0) c.routes[k] = { d: dsel.value, a: (k0 >= 0 && c.routes[k0].a) || 0.5, t: 'own' }; c.seq.on = dsel.value !== 'off'; push(); paintL(); });
        lsel.addEventListener('change', () => { const c = lfoAt(i); if (c) { c.seq.length = +lsel.value; push(); paintL(); } });
        vsel.addEventListener('change', () => { const c = lfoAt(i); if (c) { c.seq.div = vsel.value; push(); } });
        depth.addEventListener('input', () => { const c = lfoAt(i); if (!c) return; const k = elRoute(c); if (k >= 0) { c.routes[k].a = +depth.value; push(); } });
        glide.addEventListener('input', () => { const c = lfoAt(i); if (c) { c.seq.slew = +glide.value; push(); } });
        ea.addEventListener('input', () => { const c = lfoAt(i); if (c) { c.seq.ea = +ea.value; push(); } });
        ed.addEventListener('input', () => { const c = lfoAt(i); if (c) { c.seq.ed = +ed.value; push(); } });
        p.append(top, cells); main.append(p);
        rows.push({ dsel, mb, lsel, vsel, depth, glide, ea, ed, cl });
      }
      const paintL = () => {
        for (let i = 0; i < NL; i++) { const c = lfoAt(i), R = rows[i]; if (!c) continue; const k = elRoute(c), on = k >= 0 && c.seq.on;
          R.dsel.value = k >= 0 ? c.routes[k].d : 'off'; const m = modeOf(c); Object.entries(R.mb).forEach(([n, b]) => b.classList.toggle('on', n === m));
          R.lsel.value = String(Math.min(MAXS, Math.max(2, c.seq.length | 0))); R.vsel.value = DIVS.indexOf(c.seq.div) >= 0 ? c.seq.div : '1/16';
          R.depth.value = k >= 0 ? c.routes[k].a : 0; R.glide.value = c.seq.slew || 0; R.ea.value = c.seq.ea || 0.004; R.ed.value = c.seq.ed || 0.16;
          const len = Math.min(MAXS, Math.max(2, c.seq.length | 0));
          R.cl.forEach(([cell, f, t], s) => { cell.style.display = s < len ? '' : 'none'; const st = c.seq.steps[s] || {}; const off = st.m === 'off';
            f.style.height = (off ? 0 : st.m === 'rand' ? 100 : Math.round((st.v || 0) * 100)) + '%'; cell.classList.toggle('re-lrand', st.m === 'rand'); cell.classList.toggle('re-loff', off || !on);
            t.textContent = st.r > 1 ? 'x' + st.r : ''; }); }
      };
      widgets.push({ path: 'lfo', paint: () => { if (view === 'lanes') paintL(); } });
      paintL();
    }
"""
at("    const makeView = (k) => { const v = el('div', 're-view re-v-' + k); const main = el('div', 're-main'); v.append(main, performCol()); views[k] = v; pageNode.append(v); return [v, main]; };\n", B(JS))
at(".re-dials{display:grid;", B(".re-lane{gap:4px!important}.re-lquick{max-width:420px}.page-elements .re-v-lanes .re-panel{padding:6px 10px}.re-lanes-top .re-lquick button{flex:1}.re-lane-top{flex-wrap:wrap;gap:4px 6px;align-items:center}.re-lane-top select.slim{min-width:0}.re-lrng{width:70px}"
   ".re-lcells{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:3px;height:44px}"
   ".re-lcell{position:relative;background:rgba(255,255,255,.05);border-radius:3px;cursor:ns-resize;overflow:hidden;touch-action:none}"
   ".re-lfill{position:absolute;left:0;right:0;bottom:0;background:#e2a64a;opacity:.85}"
   ".re-lcell.re-lrand .re-lfill{background:repeating-linear-gradient(45deg,#e2a64a 0 4px,transparent 4px 8px);opacity:.5}"
   ".re-lcell.re-loff .re-lfill{opacity:.18}"
   ".re-lrat{position:absolute;top:2px;left:0;right:0;text-align:center;font-size:9px;color:#fff;opacity:.85;pointer-events:none}"), cut=0)
# Arnhem Gallop (Hybrid): triplet 8ths
at("  window.__D4N = N; window.__D4X = X;", B(" X.forEach((p) => { if (/Arnhem Gallop \\(Hybrid\\)/.test(p.name) && p.lfo && p.lfo[3] && p.lfo[3].seq) p.lfo[3].seq.div = '1/8t'; });"), cut=0)

if strip(src) != orig: sys.exit('CHECK FAILED: trial 91 without its LN blocks differs from trial 90')
out = D / 'mosaic-formula-trial-91.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'LN blocks; without them: identical to trial 90')
