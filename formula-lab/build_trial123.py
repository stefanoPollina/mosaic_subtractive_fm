"""Trial 123 = trial 122 + (tag P3): AUTO MORPH, the ORB between automation loops, and light sound updates in ORB FX.
- AUTO MORPH (ORB FX, MORPH panel, on by default): with whole presets in the corners, each step's automation (the SEQ lanes: macros and
  every other lane) is blended from all four corners by their share: corner 1 at 30% and corner 2 at 70% plays 30/70 of their two loops,
  each read at its own length (a 16-step loop against a 64-step one); a corner with no value on a step holds its last. The sequence that
  plays stays the same once it has notes (the leading corner's pattern loads while it has none; no swap when the lead changes), so moving the point morphs between the loops and STICKINGS snap between them in
  time. Off: LEAD as before (the leading corner's sequence plays).
- Light sound updates (ORB FX): the corners' sound morph and each automation step send only the values that changed to the synth worklet
  (the small in-place 'patch' of trial 122), not the whole patch; a whole patch still goes when the structure changes (another wave,
  filter type, layer on or off) and, with Wavetable / Formula / Elements in the corners, at most 4 times a second for those engines.
Removing the P3 blocks gives trial 122 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-122.html').read_text(encoding='utf-8')
orig = src
TAG = 'P3'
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
# saved states keep AUTO MORPH's setting
at("if (input && Array.isArray(input.ofxSound)) n.ofxSound = JSON.parse(JSON.stringify(input.ofxSound));/*}F*/", B("if (input && input.ofxAutoM != null) n.ofxAutoM = !!input.ofxAutoM;"))
# applyAuto's whole-patch send: ORB FX sends only what changed
at("    if (engine.ready) engine.setState(state);\n  }\n\n  function syncStep(col) {", B("    if (window.__ofxLightPush && window.__ofxLightPush()) return;\n"), cut=0)
# the sound morph: light too, and no sequence swap while AUTO MORPH runs
at("if (o.pat !== 'keys' && sts[li].seq)", B(" && !(window.__ofxAutoMorphOn && window.__ofxAutoMorphOn())"), cut=len("if (o.pat !== 'keys'"))
at(" o.bpm; state.seq = sq; } }\n        if (engine.ready && engine.state === state) engine.setState(state); else schedule();", B(" if (window.__ofxLightPush && window.__ofxLightPush()) return;"), cut=len(" o.bpm; state.seq = sq; } }\n       "))
JS = r"""
      // ===== trial 123: AUTO MORPH (the ORB between automation loops) and light sound updates
      const autoMorphOn = () => state.ofxAutoM !== false && (X().src === 'mosaic' || !!state.ofxOver) && SND().some(Boolean);
      // the leading corner's pattern still loads while the sequence that plays has no notes on; after that it stays and only the automation morphs
      const amNotes = (q) => !!(q && Array.isArray(q.steps) && q.steps.slice(0, q.length || 16).some((x) => x && x.on));
      window.__ofxAutoMorphOn = () => autoMorphOn() && (amNotes(state.seq) || !SND().some((t) => t && amNotes(t.seq)));
      const amLast = [{}, {}, {}, {}];
      function autoLanesFor(index) {
        const snd = SND(), P = PC(), g = O.live && O.live.g; if (!g || !P) return null;
        const ix = [0, 1, 2, 3].filter((k) => snd[k] && P.slots[k] && snd[k].seq && snd[k].seq.auto && snd[k].seq.auto.on !== false && snd[k].seq.auto.lanes);
        if (!ix.length) return null;
        let w = ix.map((k) => g[k] * g[k]); const s = w.reduce((a, b) => a + b, 0); if (s <= 1e-9) return null; w = w.map((v) => v / s);
        const paths = new Set(); ix.forEach((k) => Object.keys(snd[k].seq.auto.lanes).forEach((p) => paths.add(p)));
        const lanes = {};
        paths.forEach((p) => { let a = 0, ws = 0;
          ix.forEach((k, j) => { const sq = snd[k].seq, len = Math.max(1, sq.length || 16), lane = sq.auto.lanes[p]; let v = lane ? lane[index % len] : null;
            if (v == null || Number.isNaN(Number(v))) v = amLast[k][p]; else amLast[k][p] = Number(v);
            if (v == null) return; a += w[j] * v; ws += w[j]; });
          if (ws > 0) { const arr = []; arr[index] = a / ws; lanes[p] = arr; } });
        return lanes;
      }
      { const aa0 = applyAuto; applyAuto = function (index) {
          if (window.MOSAIC_OFX && autoMorphOn()) { const L = autoLanesFor(index); if (L) { const sq = state.seq, keepA = sq.auto; sq.auto = { on: true, arm: false, dest: keepA && keepA.dest, lanes: L }; try { aa0(index); } finally { sq.auto = keepA; } return; } }
          return aa0(index); }; }
      // light sound updates: only the changed values to the voices
      const LP_KEYS = ['bendRange', 'detune', 'unison', 'lfo', 'mod', 'layers', 'lfoB', 'lfoSeq'], LP_FXV = ['combOn', 'combTune', 'combFb', 'combMix', 'envOn', 'envSens', 'envRes', 'envRange', 'fgOn', 'fgCut', 'fgRes', 'fgDepth', 'fgSteps', 'duckOn', 'duckDepth', 'duckRelease', 'duckShape', 'duckRate'];
      let lpLast = null, lpFull = 0, lpBpm = 0;
      const lpFlat = (o, pre, out, n) => { if (n.c > 6000) return; if (o && typeof o === 'object') { for (const k of Object.keys(o)) lpFlat(o[k], pre ? pre + '.' + k : k, out, n); return; } out[pre] = o; n.c++; };
      function lightPush() {
        if (!window.MOSAIC_OFX || window.MosaicPlugin || !engine.ready || !engine.node || engine.state !== state || window.__ofxLightOff) return false;
        const flat = {}, n = { c: 0 }; LP_KEYS.forEach((k) => { if (state[k] !== undefined) lpFlat(state[k], k, flat, n); });
        const fx = state.fx || {}; LP_FXV.forEach((k) => { flat['~fx.' + k] = Array.isArray(fx[k]) ? fx[k].join(',') : fx[k]; });
        const bpm = (state.seq && state.seq.bpm) || 120, now = performance.now();
        const labs = ['wtLab', 'formulaLab', 'elementsLab'].some((k) => state[k] && state[k].on);
        if (!lpLast || n.c > 6000 || bpm !== lpBpm || (labs && now - lpFull > 250)) { lpLast = flat; lpBpm = bpm; lpFull = now; return false; }
        const set = []; let structural = false;
        for (const k in flat) { const a = flat[k], b = lpLast[k]; if (a === b) continue; if (typeof a !== 'number' || typeof b !== 'number' || k.charAt(0) === '~') { structural = true; break; } set.push([k, a]); }
        if (!structural) for (const k in lpLast) if (!(k in flat)) { structural = true; break; }
        if (structural) { lpLast = flat; lpFull = now; return false; }
        if (set.length) engine.node.port.postMessage({ type: 'patch', set });
        lpLast = flat; engine.applyFx(); return true;
      }
      window.__ofxLightPush = lightPush;
      // the AUTO MORPH switch (MORPH panel)
      const amB = btn('switch', 'AUTO MORPH', 'Blend the corners\' automation loops by their share, step by step (off: the leading corner\'s sequence plays).');
      amB.addEventListener('click', () => { state.ofxAutoM = state.ofxAutoM === false; amLast.forEach((m) => { for (const k in m) delete m[k]; }); schedule(); paintAll(); });
      rg2.prepend(amB);
      widgets.push({ path: 'ofx', paint: () => { if (window.MOSAIC_OFX) amB.classList.toggle('on', state.ofxAutoM !== false); } });
      window.__ofx.autoLanesFor = autoLanesFor;
"""
at("      rg2.append(clr, ex4, im4, f4);", B(JS.replace("      window.__ofx.autoLanesFor = autoLanesFor;\n", "")) , cut=len("      rg2.append(clr, ex4, im4, f4);"))
at("window.__ofx.keyCorner = () => keyCorner;/*}F*/", B(" window.__ofx.autoLanesFor = autoLanesFor; window.__ofx.lightPush = lightPush;"))
if strip(src) != orig: sys.exit('CHECK FAILED: trial 123 without its P3 blocks differs from trial 122')
(D / 'mosaic-formula-trial-123.html').write_text(src, encoding='utf-8'); print('wrote trial 123', len(src))
