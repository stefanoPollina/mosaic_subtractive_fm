"""Trial 116 = trial 115 + (tag OQ): ORB FX corners can hold whole presets, from the whole bank.
- Each corner's picker (the button with the corner's name) opens the whole bank by category, with a search box, as WHOLE PRESET (its sound
  and its FX) or FX ONLY (its FX; the starters and bus scenes are here too). MACRO ACTIVE presets included.
- A third SOURCE: MOSAIC SOUND. With whole presets in the corners their sounds morph by the point's shares (numbers glide, everything else
  from the leading one), their FX morph with the FX-only corners'. With no whole presets, the patch loaded from the header plays.
- PATTERN (with MOSAIC SOUND): LEAD = the leading corner's pattern plays (the tempo stays on BPM); KEYS = no pattern, you play from the
  computer keys or MIDI while the ORB clock runs for ORBIT, STICKINGS and THROWS. KEYBOARD swaps the strip for the keyboard (ORB FX back).
- Loading a preset from the header no longer resets the corners: it becomes the Mosaic sound.
- The sound morph is written at most 8 times a second and only when the shares move.
Removing the OQ blocks gives trial 115 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-115.html').read_text(encoding='utf-8')
orig = src
TAG = 'OQ'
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

# the whole bank for the corner picker
at("entries: () => bankEntries(),", B(" all: () => bankEntriesAll(), stateOf: (e) => (String(e.id).indexOf('spec:') === 0 ? professionalStateFromSpec(e.spec) : recall(e.id, user)),"))
# a saved or loaded state keeps the corners' sounds
at("if (input && input.ofx && typeof input.ofx === 'object') n.ofx = JSON.parse(JSON.stringify(input.ofx));/*}F*/",
   B("if (input && Array.isArray(input.ofxSound)) n.ofxSound = JSON.parse(JSON.stringify(input.ofxSound));"))
# ORB FX: a hand-written ORB file (an orb section, no synth patch) loads; the rest comes from the patch that is loaded now
at("      if (!body.layers) throw new Error('Not a Continuum preset');", B("      if (!body.layers && window.MOSAIC_OFX && body.orb && typeof body.orb === 'object') Object.keys(state).forEach((k) => { if (!(k in body)) body[k] = clone(state[k]); });\n"), cut=0)
# hooks in trial 115's ORB FX
at("return { src: DEMOS[o.src] || o.src === 'file' ? o.src : 'dub',", B("pat: o.pat === 'keys' ? 'keys' : 'lead', "), cut=len('return { '))
at("pat: o.pat === 'keys' ? 'keys' : 'lead', /*}F*/src: DEMOS[o.src] || o.src === 'file' ? o.src : 'dub',", B(" || o.src === 'mosaic'"),
   cut=len("pat: o.pat === 'keys' ? 'keys' : 'lead', /*}F*/src: DEMOS[o.src] || o.src === 'file'"))
at("      async function play() {", B(" if (X().src === 'mosaic') return playMosaic();"))
at("      function stop() {", B(" try { if (X().src === 'mosaic') sequencer.stop(); } catch (e) { /* no sequencer */ }"))
at("        if (state !== seen) { seen = state;", B(" keepCorners();"))

CSS = r"""
body.ofx-mode .ofx-col .ofx-corner select { display: none !important; }
.ofx-pickb { width: 100%; min-width: 0; display: flex; align-items: center; gap: 6px; justify-content: space-between; padding: 5px 8px; font-size: 11px; letter-spacing: .06em; text-align: left; }
.ofx-pickb span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.ofx-pickb em { font-style: normal; font-size: 9px; letter-spacing: .12em; color: var(--dim); flex: 0 0 auto; }
.ofx-pickb em.w { color: var(--amber, #e2a84a); }
.ofx-pick { position: fixed; z-index: 60; right: 44px; top: 118px; width: 400px; max-height: 72vh; display: flex; flex-direction: column; gap: 8px; padding: 12px; box-shadow: 0 18px 40px rgba(0,0,0,.6); }
.ofx-pick[hidden] { display: none !important; }
.ofx-pick .ofx-ph { display: flex; align-items: center; justify-content: space-between; }
.ofx-pick .ofx-ph h3 { margin: 0; color: var(--c, #e2a84a); }
.ofx-pick .segs { display: flex; gap: 4px; } .ofx-pick .segs button { flex: 1; }
.ofx-pick .ofx-prow { display: flex; gap: 6px; } .ofx-pick .ofx-prow > * { flex: 1; min-width: 0; }
.ofx-pick input[type=search] { background: #111214; border: 1px solid #343c4e; color: inherit; border-radius: 4px; padding: 5px 8px; font: inherit; font-size: 11px; }
.ofx-plist { overflow-y: auto; min-height: 120px; display: flex; flex-direction: column; gap: 1px; }
.ofx-plist b { font-size: 9px; letter-spacing: .16em; color: var(--dim); padding: 8px 4px 3px; font-weight: 700; }
.ofx-plist button { text-align: left; border: 0; background: transparent; padding: 5px 6px; font-size: 11px; letter-spacing: .04em; border-radius: 3px; display: flex; justify-content: space-between; gap: 8px; }
.ofx-plist button:hover { background: #1d2026; color: var(--amber, #e2a84a); }
.ofx-plist button small { color: var(--dim); font-size: 9px; letter-spacing: .1em; flex: 0 0 auto; }
.ofx-pat-row { display: none; }
.ofx-strip.ofx-msrc .ofx-pat-row { display: flex; }
.ofx-strip.ofx-msrc .ofx-drop { display: none; }
.ofx-pat-row .segs { display: flex; gap: 4px; flex: 1; } .ofx-pat-row .segs button { flex: 1; padding: 5px 6px; font-size: 10px; }
.ofx-pat-row .ofx-kbd { font-size: 10px; padding: 5px 8px; }
body.ofx-mode.ofx-keys .bed { grid-template-rows: 34px 119px 18px !important; }
body.ofx-mode.ofx-keys .bed > .arpbar { display: flex !important; }
body.ofx-mode.ofx-keys .bed > .bed-main { display: grid !important; }
body.ofx-mode.ofx-keys .bed > .hint { display: block !important; }
body.ofx-mode.ofx-keys .bed > .ofx-strip { display: none !important; }
.ofx-back { display: none; }
body.ofx-mode.ofx-keys .ofx-back { display: inline-flex; margin-right: 8px; }
"""
at('/*F{*//*PC*/\n.page-orb .orb-pc-slot', B(CSS), cut=0)

JS = r"""
      // ===== trial 116: whole presets in the corners, the whole bank, MOSAIC SOUND as a source, LEAD / KEYS
      const SND = () => { if (!Array.isArray(state.ofxSound) || state.ofxSound.length !== 4) state.ofxSound = [null, null, null, null]; return state.ofxSound; };
      const ENT = () => { try { return window.MosaicHelix.all() || []; } catch (e) { return []; } };
      let keep = null, mStart = 0;
      function keepCorners() {   // a preset loaded from the header keeps the corners (and becomes the Mosaic sound)
        const o = state.orb, has = o && o.pc && o.pc.engine === 'x' && o.pc.slots.some(Boolean);
        if (!keep || has) return;
        state.orb = cp(keep.orb); state.ofx = cp(keep.ofx); state.ofxSound = cp(keep.snd); seenX = null;
        const x = X(); if (!state.ofxSound.some(Boolean)) { if (x.src !== 'mosaic') { stopSrc(); if (x.src !== 'mosaic') playing = false; } x.src = 'mosaic'; if (state.seq && state.seq.bpm) x.bpm = state.seq.bpm; }
        if (sequencer.playing && x.src === 'mosaic') { playing = true; loopT0 = sequencer.startAt || engine.ctx.currentTime; mStart = performance.now(); }
      }
      // the sound morph: the whole presets' patches by their shares
      const SKIPK = new Set(['fx', 'orb', 'ofx', 'ofxSound', 'seq', 'name', 'id']);
      let sLast = 0, sLead = -1, sW = null;
      function dmix(vals, w, li) {
        const v0 = vals[li];
        if (typeof v0 === 'number') { let a = 0, ws = 0; for (let i = 0; i < vals.length; i++) if (typeof vals[i] === 'number' && isFinite(vals[i])) { a += w[i] * vals[i]; ws += w[i]; } return ws > 0 ? a / ws : v0; }
        if (Array.isArray(v0)) { if (v0.length > 64 || !vals.every((v) => Array.isArray(v) && v.length === v0.length)) return v0; return v0.map((_, j) => dmix(vals.map((v) => v[j]), w, li)); }
        if (v0 && typeof v0 === 'object') { const o = {}; Object.keys(v0).forEach((k) => { o[k] = dmix(vals.map((v) => (v && typeof v === 'object' ? v[k] : undefined)), w, li); }); return o; }
        return v0;
      }
      function soundMorph(gn) {
        const o = X(); if (o.src !== 'mosaic') return; const snd = SND(), ix = [0, 1, 2, 3].filter((k) => snd[k] && PC().slots[k]); if (!ix.length) return;
        let w = ix.map((k) => gn[k] * gn[k]); const s = w.reduce((a, b) => a + b, 0); if (s <= 1e-9) return; w = w.map((v) => v / s);
        let li = 0; w.forEach((v, i) => { if (v > w[li]) li = i; });
        const now = performance.now(), leadNow = ix[li], leadChanged = leadNow !== sLead;
        if (!leadChanged) { if (now - sLast < 125) return; if (sW && sW.length === w.length && w.every((v, i) => Math.abs(v - sW[i]) < 0.002)) return; }
        sLast = now; sW = w;
        const sts = ix.map((k) => snd[k]), keys = new Set(); sts.forEach((t) => Object.keys(t).forEach((k) => keys.add(k)));
        keys.forEach((k) => { if (SKIPK.has(k) || sts[li][k] === undefined) return; let v = dmix(sts.map((t) => t[k]), w, li); if (window.__orbLaneHold) v = window.__orbLaneHold(k, v); state[k] = v; });
        if (leadChanged) { sLead = leadNow; if (o.pat !== 'keys' && sts[li].seq) { const sq = cp(sts[li].seq); sq.bpm = o.bpm; state.seq = sq; } }
        if (engine.ready && engine.state === state) engine.setState(state); else schedule();
      }
      { const kpom = window.__ofxMorph; window.__ofxMorph = (slots, gn) => { try { soundMorph(gn); } catch (e) { console.error('ORB FX sound:', e); } kpom(slots, gn); }; }
      const soundNow = () => { sLead = -1; sW = null; sLast = 0; try { const g = O.live && O.live.g; if (g) soundMorph(g); } catch (e) { /* not yet */ } };
      async function playMosaic() {
        await ready(); stopSrc(); const o = X(); state.seq.bpm = o.bpm; soundNow(); mStart = performance.now();
        if (o.pat === 'keys') { try { sequencer.stop(); } catch (e) { /* none */ } playing = true; loopT0 = engine.ctx.currentTime + 0.05; }
        else { sequencer.start(); playing = true; loopT0 = engine.ctx.currentTime + 0.06; setTimeout(() => { if (sequencer.startAt) loopT0 = sequencer.startAt; }, 150); }
        thr.wins = []; thr.lastN = -1; pt0 = null; force = true; schedule(); paintAll(); paintStrip();
      }
      // the corner picker
      const COLp = ['#e2a84a', '#f08a3c', '#e0503c', '#efe2c4'];
      const pick = el('section', 'panel ofx-pick'); pick.hidden = true;
      const kpH = el('div', 'ofx-ph'), kpT = el('h3', '', ''), kpX = btn('', '×', 'Close.'); kpH.append(kpT, kpX);
      const kpSeg = el('div', 'segs'), kpW = btn('', 'WHOLE PRESET', 'The preset\'s sound and its FX.'), kpF = btn('', 'FX ONLY', 'Only the preset\'s FX (the sound comes from SOURCE or the other corners).'); kpSeg.append(kpW, kpF);
      const kpRow = el('div', 'ofx-prow'), kpQ = document.createElement('input'); kpQ.type = 'search'; kpQ.placeholder = 'SEARCH'; const kpC = el('select', 'slim'); kpRow.append(kpQ, kpC);
      const kpL = el('div', 'ofx-plist'); pick.append(kpH, kpSeg, kpRow, kpL);
      let pickK = -1, pickKind = 'whole', pickCat = 'ALL', entCache = null;
      const ents = () => entCache || (entCache = ENT().filter((e) => !e.backup && e.id));
      function pickRender() {
        kpT.textContent = 'CORNER ' + (pickK + 1); pick.style.setProperty('--c', COLp[pickK] || '#e2a84a');
        kpW.classList.toggle('on', pickKind === 'whole'); kpF.classList.toggle('on', pickKind === 'fx');
        const E = ents(), groups = []; E.forEach((e) => { if (!groups.includes(e.group)) groups.push(e.group); });
        if (kpC.options.length !== groups.length + 1) { kpC.innerHTML = ''; ['ALL'].concat(groups).forEach((g) => { const o = el('option', '', g === 'ALL' ? 'ALL CATEGORIES' : g); o.value = g; kpC.append(o); }); }
        kpC.value = pickCat; const q = kpQ.value.trim().toLowerCase(); kpL.innerHTML = '';
        const item = (t, tag, fn) => { const b = el('button', '', ''); b.type = 'button'; b.append(el('span', '', t), el('small', '', tag || '')); b.addEventListener('click', () => { fn(); pickClose(); }); kpL.append(b); };
        if (pickKind === 'fx' && !q && pickCat === 'ALL') {
          kpL.append(el('b', '', 'STARTERS')); STARTERS.forEach((s, i) => item(s[0], s[1], () => { loadInto(pickK, 's:' + i); SND()[pickK] = null; }));
          try { const bs = Object.keys(FX_BUS_SCENES); if (bs.length) { kpL.append(el('b', '', 'BUS SCENES')); bs.forEach((n) => item(n.toUpperCase(), 'BUS', () => { loadInto(pickK, 'b:' + n); SND()[pickK] = null; })); } } catch (e) { /* not built */ }
        }
        let n = 0, lastG = null;
        for (const e of E) { if (pickCat !== 'ALL' && e.group !== pickCat) continue; if (q && String(e.name).toLowerCase().indexOf(q) < 0) continue; if (++n > 400) break;
          if (pickCat === 'ALL' && e.group !== lastG) { lastG = e.group; kpL.append(el('b', '', String(e.group).toUpperCase())); }
          item(e.name, e.tag || '', () => loadEntry(pickK, e, pickKind)); }
        if (!n && !(pickKind === 'fx' && !q && pickCat === 'ALL')) kpL.append(el('b', '', 'NOTHING FOUND'));
      }
      function pickOpen(k) { pickK = k; pickKind = SND()[k] ? 'whole' : (X().src === 'mosaic' ? 'whole' : 'fx'); entCache = null; pick.hidden = false; pickRender(); kpQ.focus(); }
      function pickClose() { pick.hidden = true; pickK = -1; }
      kpX.addEventListener('click', pickClose); kpW.addEventListener('click', () => { pickKind = 'whole'; pickRender(); }); kpF.addEventListener('click', () => { pickKind = 'fx'; pickRender(); });
      kpQ.addEventListener('input', pickRender); kpC.addEventListener('change', () => { pickCat = kpC.value; pickRender(); });
      document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !pick.hidden) pickClose(); });
      document.addEventListener('pointerdown', (e) => { if (!pick.hidden && !pick.contains(e.target) && !e.target.closest('.ofx-pickb')) pickClose(); }, true);
      function loadEntry(k, e, kind) {
        let st = null; try { st = window.MosaicHelix.stateOf(e); } catch (err) { console.error('ORB FX: could not read', e.name, err); } if (!st) return;
        const P = PC(), sl = P.slots.slice(), na = P.names.slice(), sn = SND().slice();
        sl[k] = Object.assign(STD(), cp(st.fx || {})); na[k] = e.name;
        if (kind === 'whole') { const t = cp(st); ['fx', 'orb', 'ofx', 'ofxSound'].forEach((q) => { delete t[q]; }); sn[k] = t;
          const x = X(); if (x.src !== 'mosaic') { stopSrc(); playing = false; x.src = 'mosaic'; if (t.seq && t.seq.bpm) x.bpm = t.seq.bpm; } }
        else sn[k] = null;
        P.slots = sl; P.names = na; state.ofxSound = sn; if (editK === k) { editK = -1; startEdit(k); }
        force = true; soundNow(); schedule(); paintAll();
      }
      // the corner buttons (in place of the starter lists)
      const kpbs = [...cP.querySelectorAll('.ofx-corner')].map((r, k) => { const b = btn('ofx-pickb', '', 'Choose what this corner holds: a whole preset or a preset\'s FX, from the whole bank.');
        const t = el('span', '', ''), g = el('em', '', ''); b.append(t, g); b.addEventListener('click', () => (pickK === k && !pick.hidden ? pickClose() : pickOpen(k)));
        const sel = r.querySelector('select'); if (sel) sel.after(b); else r.append(b); return { t, g }; });
      // SOURCE: MOSAIC SOUND, PATTERN, KEYBOARD
      { const kpom = el('option', '', 'Mosaic sound (the corners)'); kpom.value = 'mosaic'; demo.insertBefore(kpom, demo.querySelector('option[value="file"]')); }
      const kpr = el('div', 'ofx-row ofx-pat-row'), kpsg = el('div', 'segs'), kpLd = btn('', 'LEAD', 'The leading corner\'s pattern plays.'), kpKy = btn('', 'KEYS', 'No pattern: play from the computer keys or MIDI; the ORB clock runs on.');
      kpsg.append(kpLd, kpKy); const kpkb = btn('ofx-kbd', 'KEYBOARD', 'Show the keyboard in place of this strip.'); kpr.append(el('span', 'ofx-lab', 'PATTERN'), kpsg, kpkb); srcBox.insertBefore(kpr, srcBox.querySelector('.ofx-row'));
      const setPat = (v) => { const o = X(); o.pat = v; if (playing && o.src === 'mosaic') playMosaic(); else { schedule(); paintStrip(); } };
      kpLd.addEventListener('click', () => setPat('lead')); kpKy.addEventListener('click', () => setPat('keys'));
      kpkb.addEventListener('click', () => document.body.classList.add('ofx-keys'));
      const kpback = btn('ofx-back', '◀ ORB FX', 'Back to the ORB FX strip.'); kpback.addEventListener('click', () => document.body.classList.remove('ofx-keys'));
      setTimeout(() => { const ab = document.querySelector('.bed > .arpbar'); if (ab) ab.prepend(kpback); }, 0);
      widgets.push({ path: 'ofx', paint: () => { if (!window.MOSAIC_OFX) return; const o = X(), P = PC(), snd = SND();
        strip.classList.toggle('ofx-msrc', o.src === 'mosaic'); kpLd.classList.toggle('on', o.pat !== 'keys'); kpKy.classList.toggle('on', o.pat === 'keys');
        if (P) kpbs.forEach((b, k) => { const nm = P.slots[k] ? (P.names[k] || 'CORNER ' + (k + 1)) : '— empty —'; if (b.t.textContent !== nm) b.t.textContent = nm;
          const tg = !P.slots[k] ? '' : snd[k] ? 'WHOLE' : 'FX'; if (b.g.textContent !== tg) { b.g.textContent = tg; b.g.className = snd[k] ? 'w' : ''; } }); } });
      setTimeout(() => { document.body.append(pick); paintAll(); }, 0);
      setInterval(() => { try {
        const P = PC(); if (!P) return; const snd = SND();
        for (let k = 0; k < 4; k++) if (!P.slots[k] && snd[k]) snd[k] = null;
        if (P.engine === 'x' && P.slots.some((q) => q && (q.layers || (q.fx && typeof q.fx === 'object')))) {   // a file whose corners hold whole presets: each splits into its sound and its FX
          const sl = P.slots.slice(); let any = false;
          for (let k = 0; k < 4; k++) { const q = sl[k]; if (!q || !(q.layers || (q.fx && typeof q.fx === 'object'))) continue; let t = q; try { t = normalize(cp(q)); } catch (e) { t = cp(q); }
            sl[k] = Object.assign(STD(), cp(t.fx || {})); ['fx', 'orb', 'ofx', 'ofxSound'].forEach((z) => { delete t[z]; }); snd[k] = t; any = true; if (!P.names[k]) P.names[k] = q.name || 'CORNER ' + (k + 1); }
          P.slots = sl; if (any) { const x = X(); if (x.src !== 'mosaic') { stopSrc(); playing = false; x.src = 'mosaic'; } force = true; soundNow(); schedule(); paintAll(); } }
        if (P.engine === 'x' && P.slots.some(Boolean)) keep = { orb: state.orb, ofx: state.ofx, snd };
        const o = X(); if (o.src === 'mosaic' && o.pat !== 'keys' && performance.now() - mStart > 700) {
          if (sequencer.playing && !playing) { playing = true; loopT0 = sequencer.startAt || engine.ctx.currentTime; thr.wins = []; thr.lastN = -1; pt0 = null; paintStrip(); }
          else if (!sequencer.playing && playing) { playing = false; thr.wins = []; paintStrip(); } }
      } catch (e) { console.error('ORB FX:', e); } }, 250);
"""
at("      window.__ofx = { X, play, stop,", B(JS), cut=0)
at("renderDemo, fxMix };", B(" window.__ofx.loadEntry = loadEntry; window.__ofx.pickOpen = pickOpen; window.__ofx.ents = ents;"))

if strip(src) != orig: sys.exit('CHECK FAILED: trial 116 without its OQ blocks differs from trial 115')
out = D / 'mosaic-formula-trial-116.html'
out.write_text(src, encoding='utf-8')
print('wrote', out.name, len(src))
