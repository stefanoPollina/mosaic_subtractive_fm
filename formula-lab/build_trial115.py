"""Trial 115 = trial 114 + (tag OX): ORB FX, trial 1. The same page opens as ORB FX when its file name has 'orbfx' in it
(orbfx-trial-1.html) or its address ends in ?orbfx; the Mosaic page itself is unchanged (every block below checks window.MOSAIC_OFX).
- SOURCE: drop in a loop (any audio file), or play one of three demo loops made in the page (dub bass + skank 72, broken beat 116, house
  groove 124). The loop goes into the start of the FX chain, where the synth's voices go in Mosaic.
- The four corners each hold a whole FX setup (the FX page's settings). The ORB point morphs between them: numbers glide by each corner's
  share; an effect with a mix comes in as soon as a corner that has it gets a share (its mix rising from 0); an effect without one (tape,
  lo-fi, master) switches at the halfway point; names and modes come from the leading corner. Starters: DUB ROOM, TAPE SPACE, FILTER DRIVE,
  SHIMMER HALL. A corner loads a starter, a bus scene or any preset's FX, CAPTUREs what you hear, or opens on the FX tab to edit (EDIT).
- FX tab ('Corners'): editing a corner. While it is open the morph waits and you hear that corner; the edits are its settings.
- ORBIT drifts the point in time with the loop. STICKINGS: 16 steps that send the point to a corner (A-D) or let it back to the orbit (-),
  with patterns, swing and glide. THROWS: 16 steps that open the dub echo (or the ping-pong) for that hit only; the repeats ring on with
  FEEDBACK at TIME. SHARE: how much of each corner you hear.
- Tabs: ORB, FX, MOD, PRESET. The keyboard is replaced by the SOURCE / STICKINGS / THROWS strip.
- ORB FX keeps its own last state in the browser (the Mosaic page's is not touched).
Also (both pages): the ORB page's right edge sat outside the frame; it now has the same 14 px margin as the Resonant pages.
Removing the OX blocks gives trial 114 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-114.html').read_text(encoding='utf-8')
orig = src
TAG = 'OX'
def strip(t):
    for mk, end in (('/*F{*//*' + TAG + '*/', '/*}F*/'), ('<!--F{--><!--' + TAG + '-->', '<!--}F-->')):
        out, i = [], 0
        while True:
            j = t.find(mk, i)
            if j < 0: out.append(t[i:]); break
            out.append(t[i:j]); k = t.find(end, j)
            if k < 0: sys.exit('unclosed block')
            i = k + len(end)
        t = ''.join(out)
    return t
def at(anchor, add, cut=None):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    i = src.find(anchor) + (len(anchor) if cut is None else cut)
    src = src[:i] + add + src[i:]
B = lambda body: '/*F{*//*' + TAG + '*/' + body + '/*}F*/'
H = lambda body: '<!--F{--><!--' + TAG + '-->' + body + '<!--}F-->'

# ---- 1. the mode flag, before any script runs
at('<head>', H('\n<script>window.MOSAIC_OFX = !window.MosaicPlugin && (/orbfx/i.test(location.pathname) || /[?&]orbfx\\b/i.test(location.search));</script>'))

# ---- 2. ORB FX keeps its own last state
at("const LAST = 'continuum-mosaic-last-preset';", B(" window.MOSAIC_OFX ? 'continuum-orbfx-last-preset' :"), cut=len('const LAST ='))
at("const LAST_STATE = 'continuum-mosaic-last-state-v2';", B(" window.MOSAIC_OFX ? 'continuum-orbfx-last-state-v1' :"), cut=len('const LAST_STATE ='))

# ---- 3. a saved or loaded state keeps its ORB FX settings
at("if (input && input.orb && typeof input.orb === 'object') n.orb = JSON.parse(JSON.stringify(input.orb));/*}F*/",
   B("if (input && input.ofx && typeof input.ofx === 'object') n.ofx = JSON.parse(JSON.stringify(input.ofx));"))

# ---- 4. the corners may hold FX setups (engine 'x' = state.fx), ORB FX only
at("  const PC_KEYS = { m: 'layers', w: 'wtLab', f: 'formulaLab', e: 'elementsLab' };",
   B(" if (window.MOSAIC_OFX) PC_KEYS.x = 'fx';   // ORB FX: the corners hold FX setups"))

# ---- 5. the FX morph is ORB FX's own (switches, mixes, the live buttons)
at("  function pcMorph(gn) {", B(" if (S.pc.engine === 'x') { if (window.__ofxMorph) window.__ofxMorph(S.pc.slots, gn); return; }"))

# ---- 6. the ORB clock follows the loop; STICKINGS move the point
at("const beat = beatAt(t), p = R.at(S, beat);", B("(window.__ofxBeat && window.__ofxBeat(t)) ?? "), cut=len('const beat = '))
at("const beat = /*F{*//*OX*/(window.__ofxBeat && window.__ofxBeat(t)) ?? /*}F*/beatAt(t), p = R.at(S, beat);",
   B(" if (window.__ofxPoint) window.__ofxPoint(t, p);"))

# ---- 7. CSS
CSS = r"""
.page-orb .orb-grid { margin-right: 14px; }   /* trial 115: the right edge inside the frame (as the Resonant pages) */
body.ofx-mode .bed { grid-template-rows: 172px !important; }
body.ofx-mode .bed > :not(.ofx-strip) { display: none !important; }
body.ofx-mode .page-orb .orb-on, body.ofx-mode .page-orb .orb-presets, body.ofx-mode .page-orb .orb-lstrip { display: none !important; }
body.ofx-mode .ofx-hide, body.ofx-mode .ofx-col .orb-morph .orb-line:has(.orb-presets) { display: none !important; }
.ofx-strip { margin: 0 14px 4px 0; padding: 10px 12px; display: grid; grid-template-columns: 300px minmax(0, 1fr); gap: 16px; height: 100%; box-sizing: border-box; overflow: hidden; }
.ofx-strip h3 { margin: 0; }
.ofx-src { display: flex; flex-direction: column; gap: 7px; border-right: 1px solid var(--line, #2a2d33); padding-right: 14px; min-width: 0; }
.ofx-drop { border: 1px dashed #3a3d42; border-radius: 6px; padding: 6px; text-align: center; font-size: 10px; letter-spacing: .12em; color: var(--dim); cursor: pointer; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.ofx-drop.over { border-color: var(--amber, #e2a84a); color: var(--amber, #e2a84a); }
.ofx-drop.has { color: var(--amber, #e2a84a); border-style: solid; }
.ofx-row { display: flex; gap: 6px; align-items: center; min-width: 0; }
.ofx-row select { flex: 1; min-width: 0; }
.ofx-lab { font-size: 9px; letter-spacing: .14em; color: var(--dim); min-width: 40px; }
.ofx-play { padding: 6px 12px; font-size: 11px; letter-spacing: .1em; line-height: 1.2; }
.ofx-play.on { background: var(--amber, #e2a84a); color: #111; border-color: var(--amber, #e2a84a); }
.ofx-pat { display: flex; flex-direction: column; gap: 8px; justify-content: center; min-width: 0; }
.ofx-line { display: flex; align-items: center; gap: 10px; min-width: 0; }
.ofx-title { min-width: 92px; font-size: 10px; letter-spacing: .16em; font-weight: 700; padding: 6px 8px; }
.ofx-title.on { color: #111; background: var(--amber, #e2a84a); border-color: var(--amber, #e2a84a); }
.ofx-cells { display: flex; gap: 4px; flex: 1; min-width: 0; }
.ofx-cell { flex: 1; min-width: 0; height: 30px; padding: 0; border-radius: 4px; border: 1px solid #343c4e; background: #111214; color: var(--dim); font-size: 11px; font-weight: 700; letter-spacing: .04em; }
.ofx-cell.set { border-color: var(--amber, #e2a84a); color: var(--amber, #e2a84a); background: #1b1710; }
.ofx-cell.thr.set { background: var(--amber, #e2a84a); color: #111; }
.ofx-cell.c1.set { border-color: #f08a3c; color: #f08a3c; } .ofx-cell.c2.set { border-color: #e0503c; color: #e0503c; } .ofx-cell.c3.set { border-color: #efe2c4; color: #efe2c4; }
.ofx-cell.now { box-shadow: 0 0 0 2px rgba(255,255,255,.55) inset; }
.ofx-cell:nth-child(4n+1) { margin-left: 3px; }
.ofx-tail { display: flex; gap: 8px; align-items: center; flex: 0 0 auto; }
.ofx-tail .knob, .ofx-src .knob { transform: scale(.86); transform-origin: center; }
.ofx-tail select { max-width: 132px; }
.ofx-col .ofx-corner { display: grid; grid-template-columns: 96px minmax(0, 1fr); gap: 3px 8px; align-items: center; padding: 2px 0; border-bottom: 1px solid rgba(255,255,255,.04); }
.ofx-col .ofx-corner:last-child { border-bottom: 0; }
.ofx-col .ofx-cn { font-size: 10px; letter-spacing: .12em; font-weight: 700; color: var(--c, #e2a84a); }
.ofx-col .ofx-cn small { display: block; font-weight: 400; letter-spacing: .06em; color: var(--dim); font-size: 9px; margin-top: 2px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.ofx-col .ofx-corner select { width: 100%; min-width: 0; }
.ofx-col .ofx-cbtns { grid-column: 2; display: flex; gap: 4px; }
.ofx-col .ofx-cbtns button { flex: 1; font-size: 10px; padding: 2px 4px; min-height: 0; height: 22px; }
.ofx-col .ofx-cbtns button.ofx-x { flex: 0 0 26px; }
.ofx-share { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; align-items: end; padding-top: 4px; }
.ofx-share div { display: flex; flex-direction: column; align-items: center; gap: 4px; min-width: 0; }
.ofx-share b { font-family: var(--mono, monospace); font-size: 10px; color: var(--c, #e2a84a); font-weight: 400; }
.ofx-share i { display: block; width: 16px; height: 28px; border-radius: 3px; background: #111214; border: 1px solid #343c4e; position: relative; overflow: hidden; }
.ofx-share i em { position: absolute; left: 0; right: 0; bottom: 0; background: var(--c, #e2a84a); height: 0; }
.ofx-share span { font-size: 9px; letter-spacing: .08em; color: var(--dim); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 100%; }
.ofx-edit { display: flex !important; flex-direction: row !important; flex-wrap: nowrap; gap: 6px; align-items: center; padding: 8px 12px; grid-column: 1 / -1; width: auto; box-sizing: border-box; }
.ofx-edit h3 { margin: 0 8px 0 0; }
.ofx-edit button { flex: 1; font-size: 10px; letter-spacing: .1em; padding: 6px 8px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.ofx-edit button.on { color: #111; background: var(--c, #e2a84a); border-color: var(--c, #e2a84a); }
"""
at('/*F{*//*PC*/\n.page-orb .orb-pc-slot', B(CSS), cut=0)

# ---- 8. the ORB FX page itself, at the end of the ORB page's build
JS = r"""
    // ===== ORB FX (trial 115): the ORB page as an effects morph for a loop. Only when the page opens as ORB FX (window.MOSAIC_OFX).
    if (window.MOSAIC_OFX) (() => {
      const CL = ['A', 'B', 'C', 'D'], CORN = [[0, 0], [1, 0], [0, 1], [1, 1]];
      const cp = (o) => JSON.parse(JSON.stringify(o));
      const STD = () => { try { return cp(defaultState().fx); } catch (e) { return cp(state.fx); } };
      // the starters: the effects here all sit on the bus (the synth-only ones, comb, envelope filter, filter gate and sidechain, would do nothing to a loop)
      const STARTERS = [
        ['DUB ROOM', 'echo · spring · reverb', { dubOn: true, dubDiv: 1, dubFb: 0.62, dubMix: 0.42, springOn: true, springBoing: 0.5, springDecay: 0.55, springMix: 0.3, reverbWet: 0.2, reverbDecay: 2.6, rvToneOn: true, rvHp: 150, rvLp: 6000, busFilter: -0.12, busFilterRes: 0.25 }],
        ['TAPE SPACE', 'tape · chorus · delay', { tapeOn: true, tapeSat: 0.42, tapeHead: 0.5, tapeWow: 0.32, chorusOn: true, chorusRate: 0.3, chorusDepth: 0.35, chorusMix: 0.3, delaySync: '1/4', delayFb: 0.42, delayWet: 0.22, reverbWet: 0.14 }],
        ['FILTER DRIVE', 'filter · drive · chop', { busFilter: -0.5, busFilterRes: 0.6, drive: 0.42, tremOn: true, tremMode: 'trem', tremSync: '1/16', tremDepth: 0.55, reverbWet: 0.06 }],
        ['SHIMMER HALL', 'shimmer · granular · width', { shimmerOn: true, shimmerLevel: 0.28, reverbWet: 0.42, reverbDecay: 5.5, gcOn: true, gcMix: 0.25, gcSize: 220, gcDens: 12, widthOn: true, width: 1.6, rvToneOn: true, rvHp: 250, rvLp: 11000 }]];
      const starter = (i) => Object.assign(STD(), cp(STARTERS[i][2]));
      const TIMES = [['1/16', 0.25, '1/16'], ['1/8', 0.5, '1/8'], ['1/8d', 0.75, '1/8.'], ['1/4', 1, '1/4'], ['1/4d', 1.5, '1/4.'], ['1/2', 2, '1/2']];
      const STICKS = [['PARADIDDLE', 'ABAABABBCDCCDCDD'], ['SINGLES', 'ABABABABCDCDCDCD'], ['DOUBLES', 'AABBAABBCCDDCCDD'], ['OFFBEAT', 'A-B-AAB-C-D-CCD-'], ['FOUR CORNERS', 'A---B---C---D---'], ['CLEAR', '----------------']];
      const toSt = (t) => t.split('').map((c) => CL.indexOf(c));
      const DEMOS = { dub: ['Dub bass + skank', 72], broken: ['Broken beat', 116], house: ['House groove', 124] };
      const nm = (v, a, b, d) => (Number.isFinite(+v) ? Math.max(a, Math.min(b, +v)) : d);
      const sane = (o) => { o = o && typeof o === 'object' ? o : {};
        return { src: DEMOS[o.src] || o.src === 'file' ? o.src : 'dub', bpm: nm(o.bpm, 50, 220, 72), stOn: o.stOn !== false,
          st: Array.isArray(o.st) && o.st.length === 16 ? o.st.map((v) => Math.round(nm(v, -1, 3, -1))) : toSt(STICKS[3][1]), swing: nm(o.swing, 0, 0.6, 0.12), glide: nm(o.glide, 0, 0.5, 0.03),
          thOn: o.thOn !== false, th: Array.isArray(o.th) && o.th.length === 16 ? o.th.map(Boolean) : [0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0].map(Boolean),
          thTo: o.thTo === 'pp' ? 'pp' : 'dub', thFb: nm(o.thFb, 0, 0.95, 0.58), thTime: TIMES.some((t) => t[0] === o.thTime) ? o.thTime : '1/8d' }; };
      let seenX = null; const X = () => { if (!state.ofx || state !== seenX) { seenX = state; state.ofx = sane(state.ofx); } return state.ofx; }; X();
      const PC = () => S0().pc;
      const ensureCorners = () => { const o = S0(), p = o.pc, fresh = !p || p.engine !== 'x' || !p.slots.some(Boolean);
        if (fresh) { o.pc = { on: true, engine: 'x', slots: [0, 1, 2, 3].map(starter), names: STARTERS.map((s) => s[0]) }; o.orbit = true; o.focus = 0.5; }
        else p.on = true;
        o.on = false; return fresh; };

      // ---- the morph: state.fx from the four corners
      const SW = { phaserOn: 'phaserWet', multiOn: 'multiWet', chorusOn: 'chorusMix', fsOn: 'fsMix', dubOn: 'dubMix', springOn: 'springMix', gcOn: 'gcMix', ensOn: 'ensMix', rotOn: 'rotMix',
        apOn: 'apDepth', bpOn: 'bpMix', rtOn: 'rtMix', nyOn: 'nyMix', sirOn: 'sirMix', ppOn: 'ppMix', crushOn: 'crushMix', tremOn: 'tremDepth', shimmerOn: 'shimmerLevel', widthOn: 'width' };
      const NEUTRAL = { width: 1 }, MIXOF = {}; Object.keys(SW).forEach((k) => { MIXOF[SW[k]] = k; });
      const LIVE = new Set(['dubThrow', 'sirHold', 'busBypass', 'djKillLow', 'djKillMid', 'djKillHigh', 'gcFreeze']);   // performance buttons: as they are now
      const LEADN = new Set(['dubDiv', 'sirType']);
      function fxMix(slots, w, lead) {
        const L = slots[lead], cur = state.fx || {}, m = {}, keys = new Set();
        slots.forEach((s) => { if (s) Object.keys(s).forEach((k) => keys.add(k)); });
        keys.forEach((k) => {
          if (LIVE.has(k)) { if (k in cur) m[k] = cur[k]; return; }
          let v0 = L[k]; if (v0 === undefined) { const s = slots.find((q) => q && q[k] !== undefined); v0 = s[k]; }
          if (typeof v0 === 'boolean' && /On$/.test(k)) { let on = 0; for (let i = 0; i < 4; i++) if (slots[i] && slots[i][k]) on += w[i]; m[k] = SW[k] ? on > 0.004 : on >= 0.5; return; }
          if (typeof v0 === 'number' && !LEADN.has(k)) {
            let a = 0, ws = 0;
            for (let i = 0; i < 4; i++) { const s = slots[i]; if (!s || !(w[i] > 0)) continue; let v = s[k]; const sw = MIXOF[k];
              if (sw && !s[sw]) v = NEUTRAL[k] !== undefined ? NEUTRAL[k] : 0;
              if (typeof v !== 'number' || !isFinite(v)) continue; a += w[i] * v; ws += w[i]; }
            m[k] = ws > 0 ? a / ws : v0; return; }
          m[k] = Array.isArray(v0) ? v0.slice() : v0;
        });
        return m;
      }
      let mLast = 0, force = true, editK = -1, editJ = '', pendingEdit = -1, lead = 0; const share = [0, 0, 0, 0];
      window.__ofxMorph = (slots, gn) => {
        let sum = 0, ld = -1; const w = [0, 0, 0, 0];
        for (let k = 0; k < 4; k++) if (slots[k]) { w[k] = gn[k] * gn[k]; sum += w[k]; if (ld < 0 || w[k] > w[ld]) ld = k; }
        if (sum <= 0) return; for (let k = 0; k < 4; k++) w[k] /= sum;
        if (editK >= 0) return;
        const now = performance.now(); if (now - mLast < 45 && !force) return;
        let moved = 0; for (let k = 0; k < 4; k++) moved = Math.max(moved, Math.abs(w[k] - share[k]));
        if (moved < 0.003 && !force) return;
        force = false; mLast = now; lead = ld; for (let k = 0; k < 4; k++) share[k] = w[k];
        const m = fxMix(slots, w, ld); if (window.__orbLaneHold) window.__orbLaneHold('fx', m);
        writeFx(m);
      };
      // the morph's light path: only the FX bus hears it (the synth's voices never need it here); the page repaints at 4 Hz and the
      // browser copy is written every 2 s, instead of the whole patch going to the audio thread and to storage on every move
      let pT = 0, sT = 0;
      function writeFx(m) {
        state.fx = m;
        if (engine.ready && engine.state === state) engine.applyFx(); else schedule();
        if (!pT) pT = setTimeout(() => { pT = 0; paintAll(); }, 250);
        if (!sT) sT = setTimeout(() => { sT = 0; try { saveLastState(state); } catch (e) { /* storage full */ } }, 2000);
      }

      // ---- the loop
      let playing = false, loopT0 = 0, srcN = null, srcG = null, userBuf = null, userName = ''; const demoBuf = {};
      window.__ofxBeat = (t) => (playing && engine.ctx ? Math.max(0, (t - loopT0) * X().bpm / 60) : null);
      const stepT = (n, sd, sw) => loopT0 + n * sd + (n % 2 ? sw * sd * 0.66 : 0);   // SWING: the odd 16ths late
      async function renderDemo(id, sr) {
        const bpm = DEMOS[id][1], b = 60 / bpm, s = b / 4, len = 8 * b, oc = new OfflineAudioContext(2, Math.ceil((len + 3) * sr), sr);
        const bus = oc.createDynamicsCompressor(); bus.threshold.value = -14; bus.ratio.value = 3; bus.attack.value = 0.005; bus.release.value = 0.12; bus.connect(oc.destination);
        const nb = oc.createBuffer(1, sr, sr), nd = nb.getChannelData(0); let z = 22222; for (let i = 0; i < nd.length; i++) { z = (Math.imul(z, 1664525) + 1013904223) >>> 0; nd[i] = z / 2147483648 - 1; }
        const pan = (p) => { const n = oc.createStereoPanner(); n.pan.value = p; n.connect(bus); return n; }, C0 = pan(0);
        const gain = (dst, v) => { const g = oc.createGain(); g.gain.value = v || 0; g.connect(dst); return g; };
        const env = (g, t, a, pk, d) => { g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(pk, t + a); g.gain.exponentialRampToValueAtTime(0.0005, t + a + d); };
        const osc = (type, f, t, dur, dst) => { const o = oc.createOscillator(); o.type = type; o.frequency.setValueAtTime(f, t); o.connect(dst); o.start(t); o.stop(t + dur + 0.05); return o; };
        const noise = (t, dur, dst) => { const q = oc.createBufferSource(); q.buffer = nb; q.connect(dst); q.start(t, (t * 0.37) % 0.5); q.stop(t + dur + 0.05); };
        const filt = (type, f, Q, dst) => { const n = oc.createBiquadFilter(); n.type = type; n.frequency.value = f; n.Q.value = Q; n.connect(dst); return n; };
        const kick = (t, v = 1) => { const g = gain(C0); env(g, t, 0.002, 0.9 * v, 0.38); const o = osc('sine', 150, t, 0.45, g); o.frequency.exponentialRampToValueAtTime(44, t + 0.12);
          const c = gain(C0); env(c, t, 0.0005, 0.22 * v, 0.012); osc('square', 1200, t, 0.02, filt('lowpass', 2500, 0.7, c)); };
        const snare = (t, v = 1) => { const g = gain(pan(0.05)); env(g, t, 0.001, 0.55 * v, 0.2); noise(t, 0.25, filt('bandpass', 1900, 0.7, g)); const h = gain(pan(0.05)); env(h, t, 0.001, 0.35 * v, 0.08); osc('triangle', 190, t, 0.12, h); };
        const rim = (t, v = 1) => { const g = gain(pan(-0.15)); env(g, t, 0.0005, 0.45 * v, 0.045); osc('triangle', 830, t, 0.06, filt('bandpass', 1700, 2, g)); noise(t, 0.02, filt('highpass', 3000, 0.7, g)); };
        const hat = (t, v = 1, open = false) => { const g = gain(pan(0.25)); env(g, t, 0.0005, 0.26 * v, open ? 0.3 : 0.04); noise(t, open ? 0.35 : 0.06, filt('highpass', 7600, 0.8, g)); };
        const clap = (t, v = 1) => { const g = gain(pan(0.1)), p = g.gain; p.setValueAtTime(0, t); [0, 0.011, 0.023].forEach((d) => { p.setValueAtTime(0.5 * v, t + d); p.exponentialRampToValueAtTime(0.05, t + d + 0.009); });
          p.setValueAtTime(0.5 * v, t + 0.034); p.exponentialRampToValueAtTime(0.0005, t + 0.2); noise(t, 0.25, filt('bandpass', 1250, 1.1, g)); };
        const bass = (t, dur, f, v = 1) => { const g = gain(C0), p = g.gain; p.setValueAtTime(0, t); p.linearRampToValueAtTime(0.55 * v, t + 0.006); p.setValueAtTime(0.5 * v, t + Math.max(0.01, dur - 0.04)); p.linearRampToValueAtTime(0, t + dur);
          const lp = filt('lowpass', 520, 0.9, g); osc('sine', f, t, dur, lp); osc('triangle', f * 2, t, dur, gain(lp, 0.22)); };
        const stab = (t, dur, fs, v = 1, p = 0, cut = 2400, keys = false) => { const g = gain(pan(p)); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime((keys ? 0.11 : 0.15) * v, t + 0.004); g.gain.exponentialRampToValueAtTime(0.0008, t + dur);
          const lp = filt('lowpass', cut, 1.2, g); lp.frequency.setValueAtTime(cut, t); lp.frequency.exponentialRampToValueAtTime(Math.max(300, cut * 0.3), t + dur);
          fs.forEach((f) => { if (keys) { osc('sine', f, t, dur, lp); osc('triangle', f * 2, t, dur, gain(lp, 0.25)); } else { osc('sawtooth', f * 1.003, t, dur, lp); osc('sawtooth', f * 0.997, t, dur, lp); } }); };
        for (let bar = 0; bar < 2; bar++) {
          const T = bar * 4 * b;
          if (id === 'dub') {   // one drop: kick and rim on 3, swung hats, the skank on every off-beat, the bass walking under it
            kick(T + 2 * b); rim(T + 2 * b, 0.9); rim(T + 3.75 * b, 0.35);
            for (let i = 0; i < 8; i++) hat(T + i * b / 2 + (i % 2 ? 0.08 * b : 0), i % 2 ? 0.8 : 0.45);
            const ch = bar ? [293.66, 349.23, 440] : [220, 261.63, 329.63]; for (let i = 0; i < 4; i++) stab(T + (i + 0.5) * b, 0.14, ch, 1, 0.25, 2600);
            (bar ? [[0, 0.9, 73.42], [1.5, 0.45, 73.42], [2, 0.45, 87.31], [2.5, 0.45, 110], [3.25, 0.6, 65.41]] : [[0, 0.9, 55], [1.5, 0.45, 55], [2, 0.45, 65.41], [2.5, 0.45, 82.41], [3.25, 0.6, 98]])
              .forEach(([at, d, f]) => bass(T + at * b, d * b, f));
          } else if (id === 'broken') {   // kicks off the grid, snare on 2 and 4 with ghosts, swung 16th hats, Fm9 / Db keys
            const sw = (i) => T + i * s + (i % 2 ? 0.1 * s : 0);
            (bar ? [0, 3, 11] : [0, 6, 10]).forEach((i) => kick(sw(i)));
            [4, 12].forEach((i) => snare(sw(i))); (bar ? [9, 15] : [7]).forEach((i) => snare(sw(i), 0.3));
            for (let i = 0; i < 16; i++) hat(sw(i), [0.6, 0.25, 0.42, 0.25][i % 4], !bar && i === 14);
            (bar ? [[0, 3, 69.3], [3, 2, 69.3], [6, 2, 51.91], [10, 3, 58.27], [13, 2, 65.41]] : [[0, 3, 43.65], [3, 2, 43.65], [6, 2, 51.91], [10, 3, 65.41], [13, 2, 77.78]])
              .forEach(([i, d, f]) => bass(sw(i), d * s * 0.9, f));
            if (bar) { stab(sw(2), 1.4 * b, [138.59, 174.61, 207.65, 261.63], 1, -0.2, 2200, true); stab(sw(10), 0.6 * b, [155.56, 196, 233.08, 311.13], 1, -0.2, 2600, true); }
            else { stab(sw(2), 1.4 * b, [174.61, 207.65, 261.63, 311.13, 392], 1, -0.2, 2200, true); stab(sw(11), 0.5 * b, [174.61, 207.65, 261.63, 311.13, 392], 0.8, -0.2, 2400, true); }
          } else {   // four on the floor, clap on 2 and 4, open hats on the off-beats, an off-beat bass, organ stabs
            for (let i = 0; i < 4; i++) { kick(T + i * b); if (i % 2) clap(T + i * b); hat(T + (i + 0.5) * b, 0.6, true); bass(T + (i + 0.5) * b, 0.38 * b, bar ? (i === 3 ? 43.65 : 58.27) : 49); }
            for (let i = 0; i < 16; i++) if (i % 4 !== 2) hat(T + i * s, i % 2 ? 0.28 : 0.18);
            const ch = bar ? [155.56, 196, 233.08, 293.66] : [196, 233.08, 293.66, 349.23]; (bar ? [3, 10] : [3, 6]).forEach((i) => stab(T + i * s, 0.2 * b, ch, 1, 0.2, 2000));
          }
        }
        const r = await oc.startRendering(), L = Math.round(len * sr), out = new AudioBuffer({ length: L, numberOfChannels: 2, sampleRate: sr }), ch = [];
        let pk = 1e-6; for (let c = 0; c < 2; c++) { const d = r.getChannelData(c), o = new Float32Array(L); for (let i = 0; i < d.length; i++) o[i % L] += d[i]; for (let i = 0; i < L; i++) pk = Math.max(pk, Math.abs(o[i])); ch.push(o); }   // the tail wraps to the start: a seamless loop
        ch.forEach((o, c) => { const k = 0.7 / pk; for (let i = 0; i < L; i++) o[i] *= k; out.copyToChannel(o, c); });
        return out;
      }
      const ready = () => new Promise((res) => onGesture(res));
      async function bufferFor(o) { if (o.src === 'file') return userBuf; if (!demoBuf[o.src]) demoBuf[o.src] = await renderDemo(o.src, engine.ctx.sampleRate); return demoBuf[o.src]; }
      function stopSrc() { if (srcN) { try { srcN.stop(); } catch (e) { /* not started */ } srcN.disconnect(); srcN = null; } if (srcG) { srcG.disconnect(); srcG = null; } }
      async function play() {
        await ready(); const ctx = engine.ctx; if (!ctx || !engine.gate) return; const o = X();
        const buf = await bufferFor(o); if (!buf) { tellSrc('DROP A LOOP FIRST'); return; }
        stopSrc(); try { if (sequencer && sequencer.stop) sequencer.stop(); } catch (e) { /* no sequencer */ }
        srcG = ctx.createGain(); srcG.gain.value = 0.9; srcG.connect(engine.gate); srcN = ctx.createBufferSource(); srcN.buffer = buf; srcN.loop = true; srcN.connect(srcG);
        loopT0 = ctx.currentTime + 0.08; srcN.start(loopT0); playing = true; thr.wins = []; thr.lastN = -1; pt0 = null;
        state.seq.bpm = o.bpm; force = true; schedule(); paintAll(); paintStrip();
      }
      function stop() { stopSrc(); playing = false; thr.wins = []; schedule(); paintAll(); paintStrip(); }
      const guessBpm = (d) => { let best = 120, err = 1e9; [1, 2, 4, 8, 16].forEach((bars) => { const v = bars * 240 / d; if (v >= 70 && v <= 180 && Math.abs(v - 122) < err) { err = Math.abs(v - 122); best = v; } }); return Math.round(best * 10) / 10; };
      async function loadFile(f) {
        if (!f) return; await ready(); let buf = null;
        try { buf = await engine.ctx.decodeAudioData(await f.arrayBuffer()); } catch (e) { tellSrc('COULD NOT READ THAT FILE'); return; }
        userBuf = buf; userName = f.name; const o = X(); o.src = 'file'; o.bpm = guessBpm(buf.duration); state.seq.bpm = o.bpm; schedule(); paintAll(); play();
      }

      // ---- THROWS: the send into the dub echo (or the ping-pong) opens for the marked 16ths only; the repeats ring on
      const thr = { wins: [], lastN: -1 };
      const thrParam = (e) => (X().thTo === 'pp' ? e.ppIn && e.ppIn.gain : e.dubSend && e.dubSend.gain);
      const thrBase = () => { const f = state.fx || {}; return X().thTo === 'pp' ? (f.ppOn ? 1 : 0) : (f.dubOn || f.dubThrow ? 1 : 0); };
      const thrOn = () => { const o = X(); return playing && o.thOn && o.th.some(Boolean); };
      function thrFx(e) {
        if (!thrOn() || !e.ctx || !e.dubSend || !e.ppIn) return;
        const now = e.ctx.currentTime, o = X(), f = state.fx || {}, set = (p, v) => p.setTargetAtTime(v, now, 0.03);
        const tl = Math.min(1.9, 60 / o.bpm * (TIMES.find((t) => t[0] === o.thTime) || TIMES[2])[1]);
        if (o.thTo === 'pp') { const fb = Math.max(f.ppOn ? Math.min(0.85, +f.ppFb || 0) : 0, Math.min(0.85, o.thFb * 0.9)); set(e.ppFb.gain, fb); set(e.ppWet.gain, Math.max(f.ppOn ? +f.ppMix || 0 : 0, 0.45)); set(e.ppL.delayTime, tl); set(e.ppR.delayTime, tl); }
        else { const fb = Math.max(f.dubOn ? (+f.dubFb || 0) * 0.86 : 0, Math.min(0.92, o.thFb * 0.9)); set(e.dubFbL.gain, fb); set(e.dubFbR.gain, fb); set(e.dubWet.gain, Math.max(f.dubOn ? (+f.dubMix || 0) * 1.15 : 0, 0.5)); set(e.dubL.delayTime, tl); set(e.dubR.delayTime, Math.min(1.9, tl * 1.333)); }
        const p = thrParam(e), base = thrBase(); p.cancelScheduledValues(now); p.setTargetAtTime(thr.wins.some(([a, z]) => a <= now && now < z) ? 1 : base, now, 0.004);
        thr.wins.forEach(([a, z]) => { if (a > now) p.setTargetAtTime(1, a, 0.002); if (z > now) p.setTargetAtTime(base, z, 0.008); });
        if (e.gateAll) e.gateAll();
      }
      { const af = engine.applyFx; engine.applyFx = function () { const r = af.apply(this, arguments); try { thrFx(this); } catch (err) { console.error('ORB FX throws:', err); } return r; }; }
      function thrTick() {
        if (!playing || !engine.ctx) return; const e = engine, now = e.ctx.currentTime, o = X(), sd = 60 / o.bpm / 4;
        thr.wins = thr.wins.filter(([, z]) => z > now - 0.05);
        if (!thrOn()) { thr.lastN = Math.floor((now - loopT0) / sd); return; }
        const p = thrParam(e); if (!p) return; const base = thrBase();
        for (let n = Math.max(thr.lastN + 1, Math.floor((now - loopT0) / sd)); ; n++) {
          const t = stepT(n, sd, o.swing); if (t > now + 0.18) break; thr.lastN = n;
          if (t < now - 0.005 || !o.th[((n % 16) + 16) % 16]) continue;
          const z = t + sd * 0.8; thr.wins.push([t, z]); p.setTargetAtTime(1, t, 0.002); p.setTargetAtTime(base, z, 0.008);
        }
      }

      // ---- STICKINGS: the point to a corner on its step, back to the orbit on a rest
      let pt0 = null, ptT = 0, curStep = -1;
      window.__ofxPoint = (t, p) => {
        const o = X(); if (!playing || !engine.ctx) { pt0 = null; curStep = -1; return; }
        const sd = 60 / o.bpm / 4; let n = Math.floor((t - loopT0) / sd); if (n < 0) return; if (n % 2 && t < stepT(n, sd, o.swing)) n--;
        curStep = ((n % 16) + 16) % 16; if (!o.stOn) { pt0 = null; return; }
        const v = o.st[curStep], tg = v >= 0 ? CORN[v] : [p[0], p[1]];
        if (!pt0) { pt0 = [p[0], p[1]]; ptT = t; } const dt = Math.max(0, t - ptT); ptT = t;
        const a = o.glide > 0.001 ? 1 - Math.exp(-dt / (o.glide / 3)) : 1; pt0[0] += (tg[0] - pt0[0]) * a; pt0[1] += (tg[1] - pt0[1]) * a; p[0] = pt0[0]; p[1] = pt0[1];
      };

      // ---- the right-hand column: CORNERS, MORPH, SHARE
      const COLc = ['#e2a84a', '#f08a3c', '#e0503c', '#efe2c4'];
      const col = el('div', 'orb-right orb-strip ofx-col');
      if (C.ENGINE_NAMES) C.ENGINE_NAMES.x = 'FX';
      const [cP, cH] = panel('ofx-corners', 'CORNERS', 'Each corner holds a whole FX setup; the point morphs between them.');
      const loadInto = (k, v) => { const P = PC(); let fx = null, name = '';
        if (v[0] === 's') { const i = +v.slice(2); fx = starter(i); name = STARTERS[i][0]; }
        else if (v[0] === 'b') { const sc = FX_BUS_SCENES[v.slice(2)]; if (sc) { fx = Object.assign(STD(), cp(sc)); name = v.slice(2).toUpperCase(); } }
        else if (v[0] === 'p') { const pr = FACTORY.find((q) => q.name === v.slice(2)); if (pr && pr.fx) { fx = Object.assign(STD(), cp(pr.fx)); name = pr.name; } }
        if (!fx) return; const sl = P.slots.slice(), na = P.names.slice(); sl[k] = fx; na[k] = name; P.slots = sl; P.names = na; if (editK === k) { editK = -1; startEdit(k); } force = true; schedule(); paintAll(); };
      const corners = [0, 1, 2, 3].map((k) => {
        const r = el('div', 'ofx-corner'); r.style.setProperty('--c', COLc[k]);
        const cn = el('span', 'ofx-cn', (k + 1) + ' ' + ['TOP LEFT', 'TOP RIGHT', 'BOTTOM LEFT', 'BOTTOM RIGHT'][k]); const sub = el('small', '', ''); cn.append(sub);
        const sel = el('select', 'slim'); sel.title = 'Load an FX setup into this corner: a starter, a bus scene or a preset\'s FX.'; let filled = false;
        const fill = () => { if (filled) return; filled = true; const keep = sel.options[0]; sel.innerHTML = ''; sel.append(keep);
          const grp = (label, items) => { const g = document.createElement('optgroup'); g.label = label; items.forEach(([v, t]) => { const o = el('option', '', t); o.value = v; g.append(o); }); sel.append(g); };
          grp('STARTERS', STARTERS.map((s, i) => ['s:' + i, s[0]]));
          try { grp('BUS SCENES', Object.keys(FX_BUS_SCENES).map((n) => ['b:' + n, n])); } catch (e) { /* not built yet */ }
          grp('PRESET FX', FACTORY.filter((p) => p.fx).map((p) => ['p:' + p.name, p.name])); };
        const o0 = el('option', '', '—'); o0.value = ''; sel.append(o0);
        sel.addEventListener('focus', fill); sel.addEventListener('pointerdown', fill);
        sel.addEventListener('change', () => { const v = sel.value; sel.value = ''; if (v) loadInto(k, v); });
        const bt = el('div', 'ofx-cbtns');
        const cap = btn('', 'CAPTURE', 'Store what you hear now in this corner.');
        cap.addEventListener('click', () => { const P = PC(), sl = P.slots.slice(), na = P.names.slice(); sl[k] = cp(state.fx); na[k] = 'CAPTURED'; P.slots = sl; P.names = na; force = true; schedule(); paintAll(); });
        const ed = btn('', 'EDIT', 'Open this corner on the FX tab.');
        ed.addEventListener('click', () => { pendingEdit = k; const b = document.querySelector('nav.tabs>button[data-page="fx"]'); if (b) b.click(); });
        const x = btn('ofx-x', '×', 'Empty this corner (its share goes to the others).');
        x.addEventListener('click', () => { const P = PC(); if (P.slots.filter(Boolean).length < 2) return; const sl = P.slots.slice(), na = P.names.slice(); sl[k] = null; na[k] = ''; P.slots = sl; P.names = na; force = true; schedule(); paintAll(); });
        bt.append(cap, ed, x); r.append(cn, sel, bt); cP.append(r);
        return { r, sel, o0, sub };
      });
      const subOf = (k) => { const P = PC(), n = P.names[k]; const s = STARTERS.find((q) => q[0] === n); return P.slots[k] ? (s ? s[1] : '') : ''; };
      widgets.push({ path: 'orb', paint: () => { if (!window.MOSAIC_OFX) return; const P = PC(); if (!P) return;
        corners.forEach((c, k) => { const t = P.slots[k] ? (P.names[k] || 'CORNER ' + (k + 1)) : '— empty —'; if (c.o0.textContent !== t) c.o0.textContent = t; const s = subOf(k); if (c.sub.textContent !== s) c.sub.textContent = s; }); } });
      const [shP] = panel('ofx-sharep', 'SHARE', 'How much of each corner you hear.');
      const shWrap = el('div', 'ofx-share'); const shEls = [0, 1, 2, 3].map((k) => { const d = el('div', ''); d.style.setProperty('--c', COLc[k]); const b = el('b', '', '0%'), i = el('i', ''), em = el('em', ''), sp = el('span', ''); i.append(em); d.append(b, i, sp); shWrap.append(d); return { b, em, sp }; });
      shP.append(shWrap);
      const layout = () => {   // after the ORB page's own layout (it finishes a moment after the build): ORBIT + LOOK | pad | CORNERS, MORPH, SHARE
        const g3 = pageNode.querySelector('.orb-grid'), lft = g3 && g3.querySelector('.orb-lstrip'), orbitCol = g3 && [...g3.children].find((c) => c !== lft && c.classList.contains('orb-right'));
        const mor = lft && lft.querySelector('.orb-morph');
        col.append(cP); if (mor) col.append(mor); col.append(shP);
        if (g3 && orbitCol) { g3.prepend(orbitCol); g3.append(col); }
      };

      // ---- the strip where the keyboard was: SOURCE | STICKINGS / THROWS
      const strip = el('section', 'panel ofx-strip');
      const srcBox = el('div', 'ofx-src'); srcBox.append(el('h3', '', 'SOURCE'));
      const drop = el('div', 'ofx-drop', 'DROP A LOOP HERE'); drop.title = 'Drop an audio file here, or click to choose one.';
      const file = document.createElement('input'); file.type = 'file'; file.accept = 'audio/*,.wav,.mp3,.aif,.aiff,.flac,.ogg,.m4a'; file.style.display = 'none';
      drop.addEventListener('click', () => file.click()); file.addEventListener('change', () => { loadFile(file.files[0]); file.value = ''; });
      drop.addEventListener('dragover', (e) => { e.preventDefault(); drop.classList.add('over'); }); drop.addEventListener('dragleave', () => drop.classList.remove('over'));
      drop.addEventListener('drop', (e) => { e.preventDefault(); drop.classList.remove('over'); const f = e.dataTransfer && e.dataTransfer.files[0]; if (f) loadFile(f); });
      let srcMsg = '', srcMsgT = 0; const tellSrc = (t) => { srcMsg = t; srcMsgT = performance.now(); paintStrip(); };
      const r1 = el('div', 'ofx-row'); const demo = el('select', 'slim'); demo.title = 'The demo loops (made here, in the page).';
      Object.keys(DEMOS).forEach((k) => { const o = el('option', '', DEMOS[k][0] + ' · ' + DEMOS[k][1]); o.value = k; demo.append(o); }); const of = el('option', '', 'Your loop'); of.value = 'file'; demo.append(of);
      demo.addEventListener('change', () => { const o = X(); if (demo.value === 'file' && !userBuf) { file.click(); paintStrip(); return; } o.src = demo.value; if (DEMOS[o.src]) o.bpm = DEMOS[o.src][1]; state.seq.bpm = o.bpm; schedule(); paintAll(); if (playing) play(); else paintStrip(); });
      r1.append(el('span', 'ofx-lab', 'LOOP'), demo);
      const r2 = el('div', 'ofx-row'); const pl = btn('ofx-play', '▶ PLAY', 'Play the loop through the ORB.'), st = btn('ofx-play', '■ STOP', 'Stop the loop.');
      pl.addEventListener('click', () => play()); st.addEventListener('click', () => stop());
      const bk = el('div', 'knobs'); addKnob(bk, { path: 'ofx.bpm', label: 'BPM', min: 50, max: 220, def: 120, format: (v) => (Math.round(v * 10) / 10).toString() });
      r2.append(pl, st, bk); srcBox.append(drop, file, r1, r2);
      const pat = el('div', 'ofx-pat');
      // STICKINGS
      const l1 = el('div', 'ofx-line'); const t1 = btn('ofx-title', 'STICKINGS', 'STICKINGS on or off: each step sends the point to a corner (A-D) or lets it back to the orbit (–).');
      t1.addEventListener('click', () => { const o = X(); o.stOn = !o.stOn; schedule(); paintStrip(); });
      const c1 = el('div', 'ofx-cells'); const stC = [...Array(16)].map((_, i) => { const b = btn('ofx-cell', '–', 'Step ' + (i + 1) + ': click for the next corner (A B C D –); right-click for a rest.');
        b.addEventListener('click', () => { const o = X(); o.st[i] = o.st[i] >= 3 ? -1 : o.st[i] + 1; schedule(); paintStrip(); });
        b.addEventListener('contextmenu', (e) => { e.preventDefault(); const o = X(); o.st[i] = -1; schedule(); paintStrip(); }); c1.append(b); return b; });
      const tl1 = el('div', 'ofx-tail'); const sp = el('select', 'slim'); const sp0 = el('option', '', 'PATTERN…'); sp0.value = ''; sp.append(sp0); STICKS.forEach(([n]) => { const o = el('option', '', n); o.value = n; sp.append(o); });
      sp.title = 'Fill the 16 steps with a sticking.'; sp.addEventListener('change', () => { const s = STICKS.find((q) => q[0] === sp.value); sp.value = ''; if (!s) return; X().st = toSt(s[1]); schedule(); paintStrip(); });
      const k1 = el('div', 'knobs');
      addKnob(k1, { path: 'ofx.swing', label: 'SWING', min: 0, max: 0.6, def: 0.12, format: (v) => Math.round(v * 100) + '%' });
      addKnob(k1, { path: 'ofx.glide', label: 'GLIDE', min: 0, max: 0.5, def: 0.03, format: (v) => Math.round(v * 1000) + ' ms' });
      tl1.append(sp, k1); l1.append(t1, c1, tl1);
      // THROWS
      const l2 = el('div', 'ofx-line'); const t2 = btn('ofx-title', 'THROWS', 'THROWS on or off: the marked hits go into the echo; the repeats ring on.');
      t2.addEventListener('click', () => { const o = X(); o.thOn = !o.thOn; schedule(); paintStrip(); });
      const c2 = el('div', 'ofx-cells'); const thC = [...Array(16)].map((_, i) => { const b = btn('ofx-cell thr', '', 'Step ' + (i + 1) + ': throw this hit into the echo.');
        b.addEventListener('click', () => { const o = X(); o.th[i] = !o.th[i]; schedule(); paintStrip(); }); c2.append(b); return b; });
      const tl2 = el('div', 'ofx-tail'); const seg = el('div', 'segs'); const sD = btn('', 'DUB', 'Throw into the dub echo.'), sP = btn('', 'PING-PONG', 'Throw into the ping-pong.');
      sD.addEventListener('click', () => { X().thTo = 'dub'; schedule(); paintStrip(); }); sP.addEventListener('click', () => { X().thTo = 'pp'; schedule(); paintStrip(); }); seg.append(sD, sP);
      const k2 = el('div', 'knobs'); addKnob(k2, { path: 'ofx.thFb', label: 'FEEDBACK', min: 0, max: 0.95, def: 0.58, format: (v) => Math.round(v * 100) + '%' });
      const tm = el('select', 'slim'); TIMES.forEach(([v, , t]) => { const o = el('option', '', t); o.value = v; tm.append(o); }); tm.title = 'The echo time for the throws.';
      tm.addEventListener('change', () => { X().thTime = tm.value; schedule(); });
      tl2.append(seg, k2, el('span', 'ofx-lab', 'TIME'), tm); l2.append(t2, c2, tl2);
      pat.append(l1, l2); strip.append(srcBox, pat);
      function paintStrip() {
        const o = X(); demo.value = o.src; pl.classList.toggle('on', playing); t1.classList.toggle('on', o.stOn); t2.classList.toggle('on', o.thOn);
        sD.classList.toggle('on', o.thTo === 'dub'); sP.classList.toggle('on', o.thTo === 'pp'); tm.value = o.thTime;
        stC.forEach((b, i) => { const v = o.st[i]; b.textContent = v >= 0 ? CL[v] : '–'; b.className = 'ofx-cell' + (v >= 0 ? ' set c' + v : '') + (playing && i === curStep ? ' now' : ''); });
        thC.forEach((b, i) => { b.textContent = o.th[i] ? '●' : ''; b.className = 'ofx-cell thr' + (o.th[i] ? ' set' : '') + (playing && i === curStep ? ' now' : ''); });
        const msg = srcMsg && performance.now() - srcMsgT < 4000 ? srcMsg : ''; drop.textContent = msg || (userBuf ? userName : 'DROP A LOOP HERE'); drop.classList.toggle('has', !!userBuf && !msg);
      }
      widgets.push({ path: 'ofx', paint: () => { if (window.MOSAIC_OFX) paintStrip(); } });

      // ---- the FX tab edits one corner
      const edBar = el('section', 'panel ofx-edit'); edBar.append(el('h3', '', 'EDITING'));
      const edB = [0, 1, 2, 3].map((k) => { const b = btn('', '', 'Edit corner ' + (k + 1) + '.'); b.style.setProperty('--c', COLc[k]); b.addEventListener('click', () => startEdit(k)); edBar.append(b); return b; });
      const paintEd = () => { const P = PC(); edB.forEach((b, k) => { b.textContent = (k + 1) + '  ' + (P && P.slots[k] ? (P.names[k] || 'CORNER') : '— empty —'); b.classList.toggle('on', k === editK); }); };
      function startEdit(k) { const P = PC(); if (!P) return; const cur = state.fx || {};
        if (!P.slots[k]) { const sl = P.slots.slice(), na = P.names.slice(); sl[k] = cp(cur); na[k] = 'CORNER ' + (k + 1); P.slots = sl; P.names = na; }
        editK = k; const f = cp(P.slots[k]); LIVE.forEach((q) => { if (q in cur) f[q] = cur[q]; }); state.fx = f; editJ = JSON.stringify(f); schedule(); paintAll(); paintEd(); }
      function endEdit() { editK = -1; force = true; paintEd(); }
      function saveEdit() { const j = JSON.stringify(state.fx); if (j === editJ) return; editJ = j; const P = PC(); if (!P || editK < 0) return; const sl = P.slots.slice(); sl[editK] = JSON.parse(j); P.slots = sl; paintEd(); }

      // ---- the page as ORB FX: tabs, title, the strip, its own clock
      const VOICE_ONLY = /^(ENVELOPE FILTER|RESO COMB|PSY FILTER GATE|SIDECHAIN)$/;
      let seen = null, fxPage = null;
      const setup = () => {
        document.body.classList.add('ofx-mode'); document.title = 'Continuum ORB FX'; document.querySelectorAll('.overlay-card em').forEach((e) => { if (e.textContent === 'MOSAIC') e.textContent = 'ORB FX'; });
        const tabs = document.querySelector('nav.tabs'), RL = { orb: ['ORB', 'Morph'], fx: ['FX', 'Corners'], lfo: ['MOD', 'Lanes'], bank: ['PRESET', 'Bank'] };
        if (tabs) { [...tabs.querySelectorAll('button[data-page]')].forEach((b) => { const r = RL[b.dataset.page]; if (!r) { b.classList.add('ofx-hide'); return; }
            const mn = b.querySelector('.tab-main'), sb = b.querySelector('.tab-sub'); if (mn) mn.textContent = r[0]; else b.textContent = r[0]; if (sb) sb.textContent = r[1]; });
          ['bank', 'lfo', 'fx', 'orb'].forEach((k) => { const b = tabs.querySelector('button[data-page="' + k + '"]'); if (b) tabs.prepend(b); });
          [...tabs.querySelectorAll('button:not([data-page])')].forEach((b) => { if (/LAYER|EDIT/.test(b.textContent)) b.classList.add('ofx-hide'); }); }
        const leaves = [...document.querySelectorAll('body *')].filter((e) => !e.children.length);
        leaves.forEach((e) => { const t = e.textContent.trim(); if (t === 'MOSAIC' && e.getBoundingClientRect().top < 70) e.textContent = 'ORB FX'; if (/^(AUDIO · BALANCED|EDITING [AB]|VOICES)$/.test(t)) e.style.visibility = 'hidden'; });
        [...document.querySelectorAll('button')].filter((b) => /^LAYER ?[AB]$/.test(b.textContent.replace(/\s+/g, ' ').trim())).forEach((b) => { b.style.visibility = 'hidden'; });
        layout();
        const bed = document.querySelector('.bed'); if (bed) bed.append(strip);
        fxPage = document.querySelector('.page-fx'); if (fxPage) { fxPage.prepend(edBar); [...fxPage.querySelectorAll('h3')].forEach((h) => { if (VOICE_ONLY.test(h.textContent.trim())) { const c = h.closest('section, .panel, .fx-card'); if (c) c.classList.add('ofx-hide'); } }); }
        try { showPage('orb'); } catch (e) { /* not ready */ }
        paintStrip(); paintEd();
      };
      setTimeout(setup, 0);
      setInterval(() => { try {
        document.querySelectorAll('.overlay-card em').forEach((e) => { if (e.textContent === 'MOSAIC') e.textContent = 'ORB FX'; });
        if (state !== seen) { seen = state; X(); ensureCorners(); if (playing) state.seq.bpm = X().bpm; force = true; schedule(); paintAll(); paintEd(); }
        const o = X(); if (playing && state.seq && state.seq.bpm !== o.bpm) { state.seq.bpm = o.bpm; schedule(); }
        const fxOn = !!(fxPage && fxPage.classList.contains('on'));
        if (fxOn && (editK < 0 || pendingEdit >= 0)) { startEdit(pendingEdit >= 0 ? pendingEdit : lead); pendingEdit = -1; }
        else if (!fxOn && editK >= 0) endEdit();
        if (editK >= 0) saveEdit();
      } catch (e) { console.error('ORB FX:', e); } }, 250);
      setInterval(() => { try { thrTick(); } catch (e) { console.error('ORB FX throws:', e); } }, 25);
      let lastStep = -2; const shPaint = () => { requestAnimationFrame(shPaint);
        const P = PC(), L = O.live; if (!P || !L) return; let s = 0; const v = [0, 1, 2, 3].map((k) => (P.slots[k] ? L.g[k] * L.g[k] : 0)); v.forEach((q) => { s += q; });
        shEls.forEach((e, k) => { const q = s > 0 ? v[k] / s : 0, t = Math.round(q * 100) + '%'; if (e.b.textContent !== t) { e.b.textContent = t; e.em.style.height = (q * 100) + '%'; } const n = P.slots[k] ? (k + 1) + ' ' + (P.names[k] || '') : (k + 1) + ' —'; if (e.sp.textContent !== n) e.sp.textContent = n; });
        if (curStep !== lastStep) { lastStep = curStep; paintStrip(); } };
      requestAnimationFrame(shPaint);
      window.__ofx = { X, play, stop, get playing() { return playing; }, get editK() { return editK; }, share, thr, renderDemo, fxMix };   // tests
    })();
"""
a = src.find('function buildOrbPage()')
b = src.find('\n    return pageNode;\n  }\n/*}F*/  /*F{*/funct', a)
if b < 0: sys.exit('buildOrbPage end not found')
src = src[:b + 1] + B(JS) + src[b + 1:]

if strip(src) != orig: sys.exit('CHECK FAILED: trial 115 without its OX blocks differs from trial 114')
out = D / 'mosaic-formula-trial-115.html'
out.write_text(src, encoding='utf-8')
print('wrote', out.name, len(src))
