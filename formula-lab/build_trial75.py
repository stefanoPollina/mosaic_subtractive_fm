"""Trial 75 = trial 72 + (tag DT): DRIP DE-ESS.
DRIP could not be dialled back at the top: each drop starts up to a few octaves above the cutoff, the second cavity rings 1.5x above
that, a click (every frequency at once) starts each drop, and nothing after the filter takes the edge off. DE-ESS (new dial in the DRIP
strip, 0 = OFF = the sound as it was, bit for bit) is a de-esser after DRIP: FREQ (1-10 kHz, 3.2k at 12 o'clock) sets where it listens; it splits there and pulls the top band down only
while it shouts over the rest, so a quiet drop keeps its sparkle and a screaming one is tamed.
Trial 73 (tabs, on hold) and trial 74 (ORB FX proof of concept, parked) are left out: this builds from trial 72, the live trial.
Removing the DT blocks gives trial 72 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-72.html').read_text(encoding='utf-8')
orig = src
TAGS = ('DT',)
JS = lambda tag, body: '/*F{*//*' + tag + '*/' + body + '/*}F*/'
def strip(t):
    for tag in TAGS:
        out, i, mk = [], 0, '/*F{*//*' + tag + '*/'
        while True:
            j = t.find(mk, i)
            if j < 0: out.append(t[i:]); break
            out.append(t[i:j]); k = t.find('/*}F*/', j)
            if k < 0: sys.exit('unclosed ' + tag + ' block')
            i = k + 6
        t = ''.join(out)
    return t
def at(anchor, add):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    src = src.replace(anchor, anchor + add, 1)
def W(body):   # a block inside the worklet's source string: one line, no double quotes, no backslashes
    if '"' in body or '\\' in body or '\n' in body: sys.exit('worklet block must be one line with no " or \\')
    return JS('DT', body)

# --- audio (the worklet source string) ---
# per-voice state: the high-pass's two integrators (left / mono, right) and the two level followers (top band, whole signal)
at("stW: 0, spW: 0, dripKind: 1, dGuard: 1, dgLvl: 0", W(", dsL: 0, dsR: 0, dsL2: 0, dsR2: 0, dsEH: 0, dsEA: 0"))
# DE-ESS: 0 = off (the sound as it was). FREQ (deessF) 0..1 = 1..10 kHz (3.2k at 0.5); the high-pass's coefficients
at("let dguard = filter.dguard == null ? 0 : clamp(filter.dguard, 0, 1);", W(
    " let deess = filter.deess == null ? 0 : clamp(filter.deess, 0, 1);"
    " let dsF = 1000 * Math.pow(2, (filter.deessF == null ? 0.5 : clamp(filter.deessF, 0, 1)) * 3.32);"
    " let dsat = filter.dsat == null ? 0 : clamp(filter.dsat, 0, 1);"
    " let dsOn = deess > 0.001, dsG = dsOn ? Math.tan(Math.PI * Math.min(dsF, sr * 0.45) / sr) : 0, dsH = 1 / (1 + 1.41421356 * dsG + dsG * dsG);"))
# after DRIP: a 12 dB state-variable high-pass at FREQ picks out the top; when the top band's share of the level goes over the threshold (lower as DE-ESS turns up) the top band
# alone is pulled down, fast in (0.6 ms) and slow out (70 ms), by up to about 22 dB. The 3D pair is split per side and held by one gain.
at("if (Number.isFinite(dripL) && Number.isFinite(dripR)) dripSt = true; else { dl.fill(0); }\\n            }", W(
    " if (dsat > 0.001) { const sk = 0.5 + dsat * 3.5, smk = (1 + dsat * 1.5) / sk, swet = dsat < 0.1 ? dsat * 10 : 1;"
    " if (dripSt) { dripL += (Math.tanh(dripL * sk) * smk - dripL) * swet; dripR += (Math.tanh(dripR * sk) * smk - dripR) * swet; } else shaped += (Math.tanh(shaped * sk) * smk - shaped) * swet; }"
    " if (dsOn) { const atk = 1 - Math.exp(-1 / (0.0006 * sr)), rel = 1 - Math.exp(-1 / (0.07 * sr));"
    " const xl = dripSt ? dripL : shaped, xr = dripSt ? dripR : shaped;"
    " const hl = (xl - (1.41421356 + dsG) * voice.dsL - voice.dsL2) * dsH, al = dsG * hl, bl = al + voice.dsL; voice.dsL = bl + al; const cl = dsG * bl, ll = cl + voice.dsL2; voice.dsL2 = ll + cl;"
    " const hr = (xr - (1.41421356 + dsG) * voice.dsR - voice.dsR2) * dsH, ar = dsG * hr, br = ar + voice.dsR; voice.dsR = br + ar; const cr = dsG * br, lr = cr + voice.dsR2; voice.dsR2 = lr + cr;"
    " const h = Math.max(Math.abs(hl), Math.abs(hr)), a = Math.max(Math.abs(xl), Math.abs(xr));"
    " voice.dsEH += (h - voice.dsEH) * (h > voice.dsEH ? atk : rel); voice.dsEA += (a - voice.dsEA) * (a > voice.dsEA ? atk : rel);"
    " const thr = (0.55 - 0.4 * deess) * voice.dsEA + 1e-6;"
    " let g = voice.dsEH > thr ? Math.pow(thr / voice.dsEH, 0.6 + 1.4 * deess) : 1; const floor = 1 - 0.92 * deess; if (g < floor) g = floor;"
    " const M = Math.sqrt(g); if (dripSt) { dripL = ll + 1.41421356 * M * bl + g * hl; dripR = lr + 1.41421356 * M * br + g * hr; } else shaped = ll + 1.41421356 * M * bl + g * hl;"
    " if (!Number.isFinite(voice.dsL) || !Number.isFinite(voice.dsR) || !Number.isFinite(voice.dsEH) || !Number.isFinite(voice.dsEA) || !Number.isFinite(voice.dsL2) || !Number.isFinite(voice.dsR2)) { voice.dsL = voice.dsR = voice.dsL2 = voice.dsR2 = voice.dsEH = voice.dsEA = 0; } }"))

# --- page ---
# a saved sound without DE-ESS loads with it off (the sound as it was)
at("unit('dguard', 0);", JS('DT', " unit('deess', 0); unit('deessF', 0.5); unit('dsat', 0);"))
# the dial, last in the DRIP strip
at("addKnob(shape, { path: 'layers.$.filter.dguard', label: 'EDGE', min: 0, max: 1, def: 0, format: (v) => (v < 0.01 ? 'OFF' : Math.round(v * 100)) });",
   JS('DT', "\n    addKnob(shape, { path: 'layers.$.filter.deess', label: 'DE-ESS', min: 0, max: 1, def: 0, format: (v) => (v < 0.002 ? 'OFF' : Math.round(v * 100)) });"
            "\n    addKnob(shape, { path: 'layers.$.filter.deessF', label: 'FREQ', min: 0, max: 1, def: 0.5, format: (v) => (Math.pow(2, v * 3.32)).toFixed(1) + 'k' });"))


# --- GLIDE (master scale over every LFO lane's slew; state.glideAll, 0.5 or missing = unchanged) ---
at("this.sCoef[g] = sl > 0.001 ? 1 - Math.exp(-1 / (Math.max(0.0005, sl * sd * (back + 1) / 3) * sr)) : 1;", W(
    " const gAll = state.glideAll; if (gAll != null && gAll !== 0.5 && gAll >= 0 && gAll <= 1) { const sl2 = gAll < 0.5 ? sl * gAll * 2 : sl + (1 - sl) * (gAll - 0.5) * 2;"
    " this.sCoef[g] = sl2 > 0.001 ? 1 - Math.exp(-1 / (Math.max(0.0005, sl2 * sd * (back + 1) / 3) * sr)) : 1; }"))
at("oscFilterDefaults(n, input);", JS('DT', " if (input && typeof input.glideAll === 'number' && input.glideAll >= 0 && input.glideAll <= 1) n.glideAll = input.glideAll;"))
# the GLIDE control on the step sequencer bar, after SLEW
at("$e('lfoSlew').addEventListener('input', (e) => { lfoSeq(lfoSel).slew = Number(e.target.value); recordAuto('lfoX.' + lfoSel + '.seq.slew', Number(e.target.value)); commit(); });", JS('DT', """
    { const sl = $e('lfoSlew').closest('label'), gl = document.createElement('label'); gl.className = 'lfo-glide'; gl.title = 'GLIDE: one control over every LFO lane\\'s slew. Centre = each lane as set; left snaps them all; right melts them all';
      gl.innerHTML = 'GLIDE <input type="range" id="lfoGlide" min="0" max="1" step="0.01"><b id="lfoGlideV"></b>'; sl.after(gl);
      const gi = gl.querySelector('input'); gi.addEventListener('input', () => { let v = Number(gi.value); if (Math.abs(v - 0.5) < 0.025) v = 0.5; state.glideAll = v; commit(); });
      gi.addEventListener('dblclick', () => { state.glideAll = 0.5; commit(); }); }"""))
at("$e('lfoSlewV').textContent = Math.round((q.slew || 0) * 100) + '%';", JS('DT', """
    { const gv = state.glideAll == null ? 0.5 : state.glideAll, gi = $e('lfoGlide'); if (gi) { gi.value = gv; $e('lfoGlideV').textContent = gv === 0.5 ? 'AS SET' : gv < 0.5 ? (gv < 0.01 ? 'SNAP' : '×' + (gv * 2).toFixed(2)) : (gv > 0.99 ? 'MELT' : '+' + Math.round((gv - 0.5) * 200) + '%'); } }"""))

# --- LIQUID quick route ---
at("commit(l + ' → route ' + (i + 1)); })));", JS('DT', """
      qr.append(mbtn('LIQUID', 'Drippy filter movement: LFO 3 steps the cutoff hard, LFO 4 glides the resonance over 7 steps against the beat, the filter envelope splashes DRIP BUBBLE. Uses 3 free routes; LFO 3 and 4 get step patterns only if they are free', () => {
        const M = state.mod || (state.mod = []), free = [];
        for (let i = 0; i < 8; i++) { const m = M[i]; if (!m || !(Math.abs(Number(m.amount) || 0) > 0.001)) free.push(i); }
        if (free.length < 3) { statusNode.textContent = 'LIQUID needs 3 free routes: set some to 0 first'; return; }
        snapM();
        const L = state.lfo || [], used = (c) => !c || (c.seq && c.seq.on) || [...(c.routes || []), ...(c.osc || [])].some((r) => r && r.a && r.d && r.d !== 'off');
        const lane = (vals, o) => Object.assign({ on: true, div: '1/16', length: vals.length, bi: false, slew: 0, pattern: '', steps: Array.from({ length: 64 }, (_, k) => ({ m: 'step', v: vals[k % vals.length] })) }, o);
        const set = [];
        if (!used(L[2])) { L[2].seq = lane([1, 0, 0.6, 0, 0, 0.9, 0, 0.3, 1, 0, 0, 0.7, 0, 0.5, 0, 0.8], { pattern: 'LIQUID drops' }); set.push('LFO 3 (hard steps)'); }
        if (!used(L[3])) { L[3].seq = lane([0.2, 0.5, 0.9, 0.6, 0.3, 0.8, 0.4], { div: '1/8', slew: 0.75, pattern: 'LIQUID glide 7' }); set.push('LFO 4 (7-step glide)'); }
        M[free[0]] = Object.assign({}, M[free[0]], { src: 'lfo3', dest: 'cutoff', amount: 0.5, target: 'both' });
        M[free[1]] = Object.assign({}, M[free[1]], { src: 'lfo4', dest: 'res', amount: 0.3, target: 'both' });
        M[free[2]] = Object.assign({}, M[free[2]], { src: 'filter', dest: 'bubble', amount: 0.45, target: 'both' });
        commit('LIQUID → routes ' + free.slice(0, 3).map((i) => i + 1).join(', ') + (set.length ? '; set ' + set.join(' and ') : '; LFO 3 and 4 were in use, so their steps are left as they are')); }));"""))

# --- DRIP strip: DROP / TAME views, SAT, STEPS link ---
at("strip.append(head, pat, drop, shape);", JS('DT', """
    {   // TAME: EDGE, DE-ESS and FREQ move off the SHAPE row into their own row, with SAT; DROP / TAME swaps which row shows under the drop dials
      const tame = el('div', 'group drip-tame');
      const kn = [...shape.children].slice(4); kn.forEach((k) => tame.append(k));
      addKnob(tame, { path: 'layers.$.filter.dsat', label: 'SAT', min: 0, max: 1, def: 0, format: (v) => (v < 0.002 ? 'OFF' : Math.round(v * 100)) });
      const padK = () => { const d = tame.children[0].cloneNode(true); d.removeAttribute('tabindex'); d.classList.add('drip-pad'); d.setAttribute('aria-hidden', 'true'); return d; };
      shape.append(padK()); tame.append(padK());   // a hidden fifth cell, so four dials sit under the first four drop dials
      strip.append(tame);
      if (!document.getElementById('drip-tame-css')) { const cs = document.createElement('style'); cs.id = 'drip-tame-css'; cs.textContent =
        '.drip-strip.v-tame > .group:nth-child(4){display:none!important}.drip-strip:not(.v-tame) > .drip-tame{display:none!important}' +
        '.pf-drip .drip-strip .group.drip-tame{display:flex;width:100%;justify-content:space-between}.drip-strip .drip-pad{visibility:hidden;pointer-events:none}' +
        '.pf-drip .drip-head{flex-wrap:wrap!important;row-gap:4px!important}.drip-head .segs.drip-view{flex-basis:100%;display:grid!important;grid-template-columns:1fr 1fr;gap:4px;padding:0!important}' +
        '.drip-head .segs.drip-view{contain:inline-size}.drip-head .drip-view button{min-width:0!important;padding:2px 0!important;font-size:9px;letter-spacing:.1em}.drip-head .drip-view button.lit:not(.on){color:var(--accent,#e2a84a)}' +
        '.drip-strip .drip-pattern{position:relative}.drip-strip .drip-pattern .segs.drip-steps{display:block!important;position:absolute;right:0;bottom:0;padding:0!important;margin:0}' +
        '.drip-steps button{width:100%;box-sizing:border-box;padding:0 2px!important;min-width:0!important;white-space:nowrap;opacity:.7}.drip-steps button.lit{color:var(--accent,#e2a84a);border-color:var(--accent,#e2a84a);opacity:1}';
        document.head.append(cs); }
      const vw = el('div', 'segs drip-view');
      const vb = [['drop', 'DROP', 'The drop: shape, width, rain and size'], ['tame', 'TAME', 'Taming: EDGE, DE-ESS, FREQ and SAT']].map(([v, l, t]) => { const b = el('button', '', l); b.type = 'button'; b.title = t; b.addEventListener('click', () => { window.dripView = v; b.blur(); paintView(); }); vw.append(b); return b; });
      const paintView = () => { strip.classList.toggle('v-tame', window.dripView === 'tame'); vb[0].classList.toggle('on', window.dripView !== 'tame'); vb[1].classList.toggle('on', window.dripView === 'tame');
        const busy = (+getPath('layers.$.filter.dguard') || 0) > 0.002 || (+getPath('layers.$.filter.deess') || 0) > 0.002 || (+getPath('layers.$.filter.dsat') || 0) > 0.002; vb[1].classList.toggle('lit', busy); };
      head.append(vw);
      const sw = el('div', 'segs drip-steps'); const sb = el('button', '', 'STEPS'); sb.type = 'button'; sb.title = 'Open the step lanes on the LFO page (lit when a step lane moves this filter)';
      sb.addEventListener('click', () => { const t = document.querySelector('.tabs [data-page="lfo"]'); if (t) t.click(); }); sw.append(sb); pat.append(sw);
      const DRIPD = new Set(['drip', 'ping', 'sweep', 'fall', 'bubble', 'dwob', 'chirp', 'dwidth', 'density', 'dsize', 'dguard']);
      const place = () => { const segs = pat.querySelector('.segs'); if (!segs || !segs.children[3] || !segs.children[4]) return; const w = segs.children[3].offsetWidth, h = segs.children[4].offsetHeight; if (!w) return;
        sw.style.width = w + 'px'; sb.style.height = h + 'px'; };
      widgets.push({ path: 'layers.$.filter.type', paint() { paintView();
        const lanes = new Set(), hit = (d) => DRIPD.has(d) || d === 'cutoff' || d === 'res';
        let lit = false; [state.lfo || [], state.lfoB || []].forEach((arr) => arr.forEach((c, i) => { if (c && c.seq && c.seq.on) { lanes.add('lfo' + (i + 1)); if ((c.routes || []).some((r) => r && r.a && hit(r.d))) lit = true; } }));
        if (!lit) lit = (state.mod || []).some((m) => m && Math.abs(Number(m.amount) || 0) > 0.001 && lanes.has(m.src) && hit(m.dest));
        sb.classList.toggle('lit', lit); requestAnimationFrame(place); } });
      if (window.ResizeObserver) { const ro = new ResizeObserver(place); ro.observe(pat); const sg = pat.querySelector('.segs'); if (sg) ro.observe(sg); }
    }"""))
at("function dripPanel() {", JS('DT', " if (!window.dripView) window.dripView = 'drop';"))

if strip(src) != orig: sys.exit('CHECK FAILED: trial 75 without its DT blocks differs from trial 72')
out = D / 'mosaic-formula-trial-75.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*DT*/'), 'DT blocks; without them: identical to trial 72')
