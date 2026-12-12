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
  const plugin = () => !!window.MosaicPlugin;
  // an engine's audio processor that stops (an error inside it) is silent from then on: say so on screen, naming the engine
  const stopped = [];
  if (window.AudioWorkletNode && !window.AudioWorkletNode.__orb) {
    const W = window.AudioWorkletNode, nameOf = (n) => (/elem|reson/i.test(n) ? 'ELEMENTS' : /formula|fe-|lab/i.test(n) ? 'FORMULA' : /wt|wave/i.test(n) ? 'WT' : /mosaic|synth|voice/i.test(n) ? 'MOSAIC' : n);
    const N = function (ctx, name, opts) { const n = new W(ctx, name, opts);
      n.addEventListener('processorerror', () => { const e = nameOf(String(name)); stopped.push(e); console.error('ORB: the ' + e + ' engine stopped (' + name + ')');
        try { const t = document.createElement('div'); t.className = 'orb-toast'; t.textContent = 'The ' + e + ' engine\'s audio stopped (an error inside it). Reload the page to bring it back.'; document.body.append(t); setTimeout(() => t.remove(), 12000); } catch (x) { /* no page */ } });
      return n; };
    N.prototype = W.prototype; N.__orb = true; window.AudioWorkletNode = N;
  }
  let S = C.sane({}), eng = null, bpm = 120, t0 = 0, timer = 0, wasOn = false, lastObj = null, offLeft = 0;
  const G = {};                 // engine key -> its gain (in the audio context it was made in)
  const R = new C.Orbit(), g = new Float64Array(4);
  // what the page draws: the point, each corner's share, the beat, and the path's recent trail
  const live = { x: 0.5, y: 0.5, g: [0.5, 0.5, 0.5, 0.5], beat: 0, active: [true, true, true, true], trail: [] };

  const A = {};                 // engine key -> an analyser after its ORB gain (the page draws each engine's star from it)
  const P = {};                 // engine key -> an analyser before its ORB gain (is the engine itself sounding?)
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
    if (!P[key] || P[key].context !== src.context) { P[key] = src.context.createAnalyser(); P[key].fftSize = 1024; } src.connect(P[key]);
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
    if (!S.on) {
      // off: every engine back to full, held there for a moment (the engines re-route as they switch back)
      if (wasOn) offLeft = 40;
      if (offLeft > 0 && eng && eng.ctx && !plugin()) { offLeft--; const t = eng.ctx.currentTime; for (const k in G) if (Math.abs(G[k].gain.value - 1) > 1e-4) { G[k].gain.cancelScheduledValues(t); G[k].gain.setTargetAtTime(1, t, 0.02); } }
      wasOn = false; return;
    }
    const ctx = eng && eng.ctx; const t = ctx ? ctx.currentTime + 0.03 : performance.now() / 1000;
    if (!wasOn) { t0 = t; R.reset(0); wasOn = true; }
    const beat = beatAt(t), p = R.at(S, beat);
    for (let k = 0; k < 4; k++) live.active[k] = engineOn(S.corners[k]) && !quiet(S.corners[k], t);
    C.gains(p[0], p[1], live.active, g, S.focus);
    live.x = p[0]; live.y = p[1]; live.beat = beat; for (let k = 0; k < 4; k++) live.g[k] = g[k];
    // the trail: REPEATS loops of where the point has been (cleared when the path changes)
    live.trail.push(p[0], p[1]); const loopSec = 4 * C.DIVS[S.div] * 60 / bpm, cap = 2 * Math.min(6000, Math.ceil(S.repeats * loopSec / 0.015)); if (live.trail.length > cap) live.trail.splice(0, live.trail.length - cap);
    if (!ctx || plugin()) return;
    for (let k = 0; k < 4; k++) { const n = G[S.corners[k]]; if (n) n.gain.setTargetAtTime(g[k], t, 0.015); }
  }
  /* an engine that is on but has gone silent (2 s under -80 dB while another engine sounds) gives up its share until it sounds
     again, so a stalled engine does not take its part of the mix with it. Read every 150 ms from each engine's own output, before its ORB gain. */
  const lvl = {}, lastHeard = {}; let lvlAt = 0; const buf = new Float32Array(1024);
  function quiet(key, t) {
    if (plugin() || !P[key]) return false;
    if (t - lvlAt > 0.15) { lvlAt = t; for (const k in P) { P[k].getFloatTimeDomainData(buf); let m = 0; for (let i = 0; i < buf.length; i++) { const v = buf[i] < 0 ? -buf[i] : buf[i]; if (v > m) m = v; } lvl[k] = m; if (m > 1e-4) lastHeard[k] = t; } }
    if (lastHeard[key] === undefined) lastHeard[key] = t;
    let others = false; for (const k in lvl) if (k !== key && lvl[k] > 3e-3) others = true;
    return others && t - lastHeard[key] > 2;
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
    core: C, live, tap, engage, engineOn, gainNodes: G, analysers: A, stopped,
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
