/* ORB (trial 60): Mosaic's engines on a pad. Each corner is an engine (MOSAIC, WT, FORMULA, ELEMENTS) playing whatever is
   loaded into it; every key plays them all, and the point says how much of each you hear (equal power, so the loudness stays
   even). The point is dragged, or travels by itself (ORBIT) along a path locked to the SEQ: circles, Lissajous, stars, spirals,
   roses, the Lorenz and Rössler attractors, Chaos, a drawn path, or one point per SEQ step.
   How: one gain after each engine's output (before Mosaic's FX, or the master, wherever that engine goes), set a little ahead
   of the audio clock every 15 ms. ORB off: the gains are 1 and nothing else changes. In the plugin the C++ plays the mix
   (it reads state.orb); here the page only draws. */
(function () {
  'use strict';
  const C = window.MosaicORBCore; if (!C) return;
/*F{*//*PC*/
  /* PRESET CORNERS (trial 62): PRESETS ON puts a preset of ONE engine in each corner (MOSAIC's layers, WT, FORMULA or ELEMENTS) and the
     point morphs that engine's settings between them: every number glides by the corners' shares (the same equal-power shares as the
     engine mix, squared: they add up to 1), everything else (instrument, wave, mallet, a switch) comes from the leading corner. The path
     moves the point as before. The engines' gains are not touched (ORB ON still mixes engines; both can be on), so the plugin's mixer is
     unaffected; the morph is written into the patch like a knob turning, ~20 times a second, and the plugin plays what the page writes.
     An empty corner sits out (its share goes to the others). state.orb.pc = { on, engine, slots: [4 settings or null], names: [4] }. */
  const PC_KEYS = { m: 'layers', w: 'wtLab', f: 'formulaLab', e: 'elementsLab'/*F{*//*OX*/, x: 'fx'/*}F*/ };
  // never morphed (they stay as the engine is now): routing, on / mode, counters, phrase data
  const PC_KEEP = new Set(['on', 'mode', 'bus', 'follow', 'voices', 'choke', 'sceneN', 'gesture', 'audition', 'mix', 'dry', 'volume'/*F{*//*RY*/, 'rPos', 'rMs', 'rVel', 'rZone', 'rKind', 'rCycle'/*}F*/]);
  const PC_INT = new Set(['octave', 'semi', 'tonic', 'unison', 'polyphony', 'cycle', 'root', 'f', 'id', 'target']);
  { const s0 = C.sane; C.sane = (o) => { const s = s0(o); const p = (o && o.pc) || {};
      const sl = Array.isArray(p.slots) ? p.slots : [], nm = Array.isArray(p.names) ? p.names : [];
      s.pc = { on: !!p.on, engine: PC_KEYS[p.engine] ? p.engine : 'm', slots: [0, 1, 2, 3].map((k) => (sl[k] && typeof sl[k] === 'object' ? sl[k] : null)), names: [0, 1, 2, 3].map((k) => String(nm[k] || '')) };
      return s; }; }
  function pcMix(vals, w, lead, key) {
    const v0 = vals[lead];
    if (typeof v0 === 'number' && vals.every((v) => v === undefined || typeof v === 'number')) {
      if (PC_KEEP.has(key)) return v0;
      let a = 0, ws = 0; for (let k = 0; k < 4; k++) if (typeof vals[k] === 'number' && isFinite(vals[k])) { a += w[k] * vals[k]; ws += w[k]; }
      const r = ws > 0 ? a / ws : v0; return PC_INT.has(key) ? Math.round(r) : r;
    }
    if (v0 && typeof v0 === 'object' && !Array.isArray(v0)) { const o = {}; for (const k in v0) o[k] = PC_KEEP.has(k) ? v0[k] : pcMix(vals.map((v) => (v && typeof v === 'object' ? v[k] : undefined)), w, lead, k); return o; }
    if (Array.isArray(v0) && vals.every((v) => v === undefined || (Array.isArray(v) && v.length === v0.length)) && v0.every((x) => typeof x !== 'string'))
      return v0.map((_, i) => pcMix(vals.map((v) => (v ? v[i] : undefined)), w, lead, key));
    return v0;   // strings, booleans, arrays of names: the leading corner's
  }
/*F{*//*OX*/
  /* ORB FX (trial 74): the corners hold four FX BUS setups and the point morphs the bus between them. An effect that is on in
     some corners and off in others never jumps: it stays on while any corner that uses it has a share, its mix / wet / level (or
     width, toward 1) fades with that share, and its other settings come only from the corners that use it. An effect with no mix
     control is on while the corners that use it hold half the share or more. Everything else glides by the shares as in PRESET
     CORNERS; names and switches come from the leading corner. */
  const FX_NEUTRAL = { width: 1 };
  const FX_FADE = /(Mix|Wet|Level)$|^(tremDepth|duckDepth|width)$/;
  const FX_INT = /Bits$/;
  function fxMix(vals, w, lead) {
    const ks = new Set(); vals.forEach((v) => { if (v) Object.keys(v).forEach((k) => ks.add(k)); });
    const groups = [...ks].filter((k) => /On$/.test(k) && vals.some((v) => v && typeof v[k] === 'boolean')).map((k) => k.slice(0, -2)).sort((a, b) => b.length - a.length);
    const groupOf = (k) => groups.find((g) => k === g || (k.startsWith(g) && k.length > g.length && /[A-Z]/.test(k[g.length]))) || '';
    const onW = {}, fades = {};
    groups.forEach((g) => { let a = 0; for (let k = 0; k < 4; k++) if (vals[k] && vals[k][g + 'On']) a += w[k]; onW[g] = a; });
    ks.forEach((k) => { const g = groupOf(k); if (g && k !== g + 'On' && FX_FADE.test(k)) fades[g] = true; });
    const L = vals[lead] || {}, out = {};
    ks.forEach((key) => {
      const g = groupOf(key), on = g ? onW[g] : 1;
      if (g && key === g + 'On') { out[key] = fades[g] ? on > 0.001 : on >= 0.5; return; }
      const use = (k) => vals[k] && vals[k][key] !== undefined && (!g || on <= 0 || !!vals[k][g + 'On']);
      let lk = lead; if (!use(lk)) { lk = -1; for (let k = 0; k < 4; k++) if (use(k) && (lk < 0 || w[k] > w[lk])) lk = k; }
      const v0 = lk >= 0 ? vals[lk][key] : L[key];
      if (typeof v0 !== 'number') { out[key] = v0; return; }
      if (g && on > 0 && FX_FADE.test(key)) {
        const nz = FX_NEUTRAL[key] !== undefined ? FX_NEUTRAL[key] : 0; let a = 0;
        for (let k = 0; k < 4; k++) if (vals[k]) a += w[k] * (vals[k][g + 'On'] && typeof vals[k][key] === 'number' ? vals[k][key] : nz);
        out[key] = a; return;
      }
      let a = 0, ws = 0; for (let k = 0; k < 4; k++) if (use(k) && typeof vals[k][key] === 'number' && isFinite(vals[k][key])) { a += w[k] * vals[k][key]; ws += w[k]; }
      const r = ws > 0 ? a / ws : v0; out[key] = FX_INT.test(key) ? Math.round(r) : r;
    });
    return out;
  }
/*}F*/  let pcLast = 0; const pcW = [0, 0, 0, 0], pcG = new Float64Array(4);
/*F{*//*Q4*/  const pcXY = [0, 0];
/*}F*/  function pcMorph(gn) {
    const P = S.pc, slots = P.slots; if (!slots.some(Boolean)) return;
    const now = performance.now(); if (now - pcLast < 50) return;
    let sum = 0, lead = -1; const w = [0, 0, 0, 0];
    for (let k = 0; k < 4; k++) if (slots[k]) { w[k] = gn[k] * gn[k]; sum += w[k]; if (lead < 0 || w[k] > w[lead]) lead = k; }
    if (sum <= 0) return; for (let k = 0; k < 4; k++) w[k] /= sum;
    let moved = 0; for (let k = 0; k < 4; k++) moved = Math.max(moved, Math.abs(w[k] - pcW[k]));/*F{*//*Q4*/ if (S.skin === 'spiral4') { moved = Math.max(moved, Math.abs(live.x - (pcXY[0] || 0)) + Math.abs(live.y - (pcXY[1] || 0))); pcXY[0] = live.x; pcXY[1] = live.y; }/*}F*/ if (moved < 0.003 && pcLast) return;
    pcLast = now; for (let k = 0; k < 4; k++) pcW[k] = w[k];
    const key = PC_KEYS[P.engine], m = /*F{*//*OX*/P.engine === 'x' ? fxMix(slots.map((x) => x || undefined), w, lead) : /*}F*/pcMix(slots.map((x) => x || undefined), w, lead, '');
    if (!m) return;
/*F{*//*RY*/    if (window.__orbLaneHold) window.__orbLaneHold(key, m);
/*}F*//*F{*//*Q4*/    if (S.skin === 'spiral4' && P.engine === 'e') {
      // DEPTH: toward the leading well's eye, that element plays harder (FORCE x0.8 at its rim .. x1.4 at the eye); ETHER (the middle diamond): all four as they are, in 7/8
      const d = C.wellDepth(live.x, live.y, lead); live.depth = d; live.well = lead; live.ether = C.inEther(live.x, live.y); if (typeof m.force === 'number' && !live.ether) m.force = Math.min(1, m.force * (0.8 + 0.6 * d));
      const RC = window.ResonantElementsDSP && window.ResonantElementsDSP.RECore, f = RC && RC.RHYTHMS.find((x) => x[0] === 'Odd Meter 7/8 (2+2+3)');
      if (live.ether && f) Object.assign(m, { rhythm: true, rName: f[0], rText: f[1], rMode: f[2], rDiv: f[3] });
    }
/*}F*/    if (P.engine === 'e') { const E = window.MosaicElements; if (!E || !E.bridge) return; const cur = E.S; E.bridge.write(Object.assign(m, { on: cur.on, mode: cur.mode, bus: cur.bus, follow: cur.follow, voices: cur.voices, choke: cur.choke/*F{*//*RY*/, rCall: cur.rCall/*}F*/ })); }
    else if (window.__orbWriteKey) window.__orbWriteKey(key, m);
  }
/*}F*/  const plugin = () => !!window.MosaicPlugin;
  let S = C.sane({}), eng = null, bpm = 120, t0 = 0, timer = 0, wasOn = false, lastObj = null, offLeft = 0/*F{*//*OP*/, mixWas = false/*}F*/;
  const G = {};                 // engine key -> its gain (in the audio context it was made in)
  const R = new C.Orbit(), g = new Float64Array(4);
  // what the page draws: the point, each corner's share, the beat, and the path's recent trail
  const live = { x: 0.5, y: 0.5, g: [0.5, 0.5, 0.5, 0.5], beat: 0, active: [true, true, true, true], trail: [] };

  const A = {};                 // engine key -> an analyser after its ORB gain (the page draws each engine's star from it)
  function gainFor(key, ctx) {
    if (!G[key] || G[key].context !== ctx) { G[key] = ctx.createGain(); G[key].gain.value = 1; A[key] = ctx.createAnalyser(); A[key].fftSize = 1024; A[key].smoothingTimeConstant = 0.75; G[key].connect(A[key]); }
    return G[key];
  }
  // an engine's output goes through its ORB gain on the way to where it was going
  function tap(key, src, dest) {
    if (plugin() || !src || !dest) return;
    try { src.disconnect(dest); } catch (e) { /* it was not connected there */ }
    const n = gainFor(key, src.context);
    try { n.disconnect(); } catch (e) { /* new */ }
    src.connect(n); n.connect(dest); n.connect(A[key]);
  }

  // which engines are on (the corner's share goes to the others when its engine is off)
  function engineOn(k) {
    try {
      if (k === 'm') { const w = window.MosaicWT, f = window.MosaicFormula, e = window.MosaicElements;
        return !((w && w.shouldReplace && w.shouldReplace()) || (f && f.engine && f.engine().on && f.engine().mode === 'solo') || (e && e.replaces && e.replaces())); }
      if (k === 'w') return !!(window.MosaicWT && window.MosaicWT.S.on);
      if (k === 'f') return !!(window.MosaicFormula && window.MosaicFormula.engine && window.MosaicFormula.engine().on);
      if (k === 'e') return !!(window.MosaicElements && window.MosaicElements.S.on);
    } catch (e) { /* not built yet */ }
    return false;
  }

  // the beat: the SEQ's while it plays, otherwise ORB's own clock (from ORB on, or the first key after a pause)
  function beatAt(t) {
    if (window.__seqOn && eng && eng.l8anchor > 0) return Math.max(0, (t - eng.l8anchor) * bpm / 60);
    return Math.max(0, (t - t0) * bpm / 60);
  }
  function step() {
    if (!S.on/*F{*//*PC*/ && !(S.pc && S.pc.on)/*}F*/) {
      // off: every engine back to full, held there for a moment (the engines re-route as they switch back)
      if (wasOn) offLeft = 40;
      if (offLeft > 0 && eng && eng.ctx && !plugin()) { offLeft--; const t = eng.ctx.currentTime; for (const k in G) if (Math.abs(G[k].gain.value - 1) > 1e-4) { G[k].gain.cancelScheduledValues(t); G[k].gain.setTargetAtTime(1, t, 0.02); } }
      wasOn = false; return;
    }
    const ctx = eng && eng.ctx; const t = ctx ? ctx.currentTime + 0.03 : performance.now() / 1000;
    if (!wasOn) { t0 = t; R.reset(0); wasOn = true; }
    const beat = beatAt(t), p = R.at(S, beat);
    for (let k = 0; k < 4; k++) live.active[k] = engineOn(S.corners[k]);/*F{*//*PC*/ if (!S.on) for (let k = 0; k < 4; k++) live.active[k] = !!S.pc.slots[k];/*}F*/
/*F{*//*Q4*/    const q4x = p[0], q4y = p[1]; let m4x = q4x, m4y = q4y; if (S.skin === 'spiral4') { const q = C.wellMap(q4x, q4y); m4x = q[0]; m4y = q[1]; p[0] = m4x; p[1] = m4y; }   // the wells: the blend on the turned point
/*}F*/    C.gains(p[0], p[1], live.active, g, S.focus);
/*F{*//*Q4*/    p[0] = q4x; p[1] = q4y;
/*}F*/    live.x = p[0]; live.y = p[1]; live.beat = beat; for (let k = 0; k < 4; k++) live.g[k] = g[k];
    // the trail: REPEATS loops of where the point has been (cleared when the path changes)
    live.trail.push(p[0], p[1]); const loopSec = 4 * C.DIVS[S.div] * 60 / bpm, cap = 2 * Math.min(6000, Math.ceil(S.repeats * loopSec / 0.015)); if (live.trail.length > cap) live.trail.splice(0, live.trail.length - cap);
/*F{*//*Q4*/    p[0] = m4x; p[1] = m4y;
/*}F*//*F{*//*PC*/    if (S.pc && S.pc.on) { C.gains(p[0], p[1], S.pc.slots.map(Boolean), pcG, S.focus); pcMorph(pcG); }
/*}F*//*F{*//*OP*/    // trial 65: PRESETS on with the ORB mix off (a preset-corners patch after an ORB-on one): every engine back to full, as when ORB goes off
    if (!S.on && ctx && !plugin()) { if (mixWas) { mixWas = false; offLeft = 40; } if (offLeft > 0) { offLeft--; for (const k in G) if (Math.abs(G[k].gain.value - 1) > 1e-4) { G[k].gain.cancelScheduledValues(t); G[k].gain.setTargetAtTime(1, t, 0.02); } } }
    else if (S.on) mixWas = true;
/*}F*/    if (!ctx || plugin()/*F{*//*PC*/ || !S.on/*}F*/) return;
    for (let k = 0; k < 4; k++) { const n = G[S.corners[k]]; if (n) n.gain.setTargetAtTime(g[k], t, 0.015); }
  }
  function run() { if (!timer) timer = setInterval(() => { try { step(); } catch (e) { console.error('ORB:', e); } }, 15); }

  // ORB on from the page: every engine plays, in BLEND (what was on before comes back when ORB goes off)
  async function engage(on, write) {
    const W = window.MosaicWT, F = window.MosaicFormula, E = window.MosaicElements;
    const st = window.__orbState ? window.__orbState() : null; if (!st) return;
    const o = C.sane(st.orb);
    if (on) {
      o.prev = { w: !!(W && W.S.on), wm: W && W.S.mode, f: !!(F && F.engine().on), fm: F && F.engine().mode, e: !!(E && E.S.on), em: E && E.S.mode };
      o.on = true; write(o);
      if (window.__engApply) await window.__engApply({ m: true, w: true, f: true });
      if (E && E.bridge) E.bridge.write(Object.assign(JSON.parse(JSON.stringify(st.elementsLab || E.S)), { on: true, mode: 'blend' }));
    } else {
      const pv = (st.orb && st.orb.prev) || null; o.on = false; delete o.prev; write(o);
      if (!pv) return;
      if (E && E.bridge) E.bridge.write(Object.assign(JSON.parse(JSON.stringify(st.elementsLab || E.S)), { on: pv.e, mode: pv.em === 'blend' ? 'blend' : 'solo' }));
      if (window.__engApply) { const m = !(pv.w && pv.wm === 'replace') && !(pv.f && pv.fm === 'solo'); await window.__engApply({ m: m || (!pv.w && !pv.f), w: pv.w, f: pv.f }); }
    }
  }

  const O = {
    core: C, live, tap, engage, engineOn, gainNodes: G, analysers: A,/*F{*//*PC*/ PC_KEYS, pcMix,/*}F*/
    get S() { return S; },
    // every state Mosaic sends its engine (presets, projects, the page, SEQ lanes)
    applyState(engine, st) {
      if (!st) return; eng = engine; bpm = Math.max(20, Math.min(400, +(st.seq && st.seq.bpm) || 120));
      // a preset or project without ORB settings, loaded while ORB is on: ORB stays on and mixes what that patch loads into the engines
      if (st !== lastObj && !st.orb && S.on) st.orb = JSON.parse(JSON.stringify(S));
      const prev = S; S = C.sane(st.orb);
      if (S.prev === undefined && st.orb && st.orb.prev) S.prev = st.orb.prev;
      S.osc = C.linkOsc(S.osc, st);   // LINK: the layer's oscillator, as it is now
      if (S.draw.join() !== prev.draw.join()) R.setDraw(S.draw);
      if (S.path.length !== prev.path.length || S.wt !== prev.wt) R.setPath(S.path);
      if (S.shape !== prev.shape || st !== lastObj && !S.on) R.reset(0);
      if (S.shape !== prev.shape || S.div !== prev.div || S.size !== prev.size || S.rot !== prev.rot || S.tilt !== prev.tilt || S.x !== prev.x || S.y !== prev.y || S.motion !== prev.motion) live.trail.length = 0;
      lastObj = st; run();
    },
    // a key after a pause (no SEQ playing): the path starts again from its start
    noteOn() { if (S.on && !window.__seqOn && eng && eng.ctx && eng.ctx.currentTime - (O.lastKey || 0) > 4) { t0 = eng.ctx.currentTime; R.reset(0); } if (eng && eng.ctx) O.lastKey = eng.ctx.currentTime; }
  };
  window.MosaicORB = O;
})();
