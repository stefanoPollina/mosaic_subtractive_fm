"""Trial 76 = trial 75 + (tag DU):
- GLIDE (every lane's slew, from trial 75) becomes a target: automation and MIDI learn list it, and the MACRO X Y page's
  ACCENT MORPH pad gains a LIQUID mode that plays it.
- LIQUID MORPH: X goes from tight droplets (left: every lane snaps, short filter-envelope decay) to an underwater wash
  (right: every lane melts, long decay); Y adds drip (resonance, BUBBLE and PING on both layers). The centre is the sound
  as set. Like ACCENT MORPH it is a send: let go and it all returns, unless HOLD is lit.
- DE-ESS, its FREQ and SAT become destinations in the mod matrix and in the LFO routes.
- The ORB tracer: the dot and its line now draw when only PRESETS ON is lit (found in trial 74; a trial 62 bug).
- Two presets for LIQUID MORPH's ends: Liquid Droplets and Underwater Wash (plain names, kept in live builds).
- Anti-click: tested (hard 0-slew steps to cutoff at high resonance); see the trial notes for the result.
Removing the DU blocks gives trial 75 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-75.html').read_text(encoding='utf-8')
orig = src
TAGS = ('DU',)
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
def at(anchor, add, cut=None):
    """insert add after anchor (or after its first `cut` characters)"""
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    i = src.find(anchor) + (len(anchor) if cut is None else cut)
    src = src[:i] + add + src[i:]
def W(body):   # a block inside the worklet's source string: one line, no double quotes, no backslashes
    if '"' in body or '\\' in body or '\n' in body: sys.exit('worklet block must be one line with no " or \\')
    return JS('DU', body)

# --- audio: DE-ESS, FREQ and SAT as destinations 40, 41, 42 ---
at("this.xd = new Float64Array(40);", W(" this.xd = new Float64Array(48);"))
at("density: 37, dsize: 38, dguard: 39 };", W(" X_DEST.deess = 40; X_DEST.deessf = 41; X_DEST.dsat = 42;"))
at("if (xd[39]) dguard = clamp(dguard + xd[39], 0, 1);\\n            }", W(
    " if (xGate && (xd[40] || xd[41] || xd[42])) { if (xd[40]) deess = clamp(deess + xd[40], 0, 1); if (xd[42]) dsat = clamp(dsat + xd[42], 0, 1);"
    " if (xd[41]) dsF = 1000 * Math.pow(2, clamp((filter.deessF == null ? 0.5 : clamp(filter.deessF, 0, 1)) + xd[41], 0, 1) * 3.32);"
    " dsOn = deess > 0.001; dsG = dsOn ? Math.tan(Math.PI * Math.min(dsF, sr * 0.45) / sr) : 0; dsH = 1 / (1 + 1.41421356 * dsG + dsG * dsG); }"))

# --- page: the destinations in the lists ---
at("['dguard', 'DRIP · Edge'],", JS('DU', " ['deess', 'DRIP · De-ess'], ['deessf', 'DRIP · De-ess Freq'], ['dsat', 'DRIP · Sat'],"))
at("['dguard', 'Drip Edge']", JS('DU', ", ['deess', 'Drip De-ess'], ['deessf', 'Drip De-ess Freq'], ['dsat', 'Drip Sat']"))
at("const MOD_DRIP_DESTS = new Set(['ping', 'sweep', 'fall', 'bubble', 'dwob', 'chirp', 'dwidth', 'density', 'dsize', 'dguard'", JS('DU', ", 'deess', 'deessf', 'dsat'"))
at("const DRIP_DESTS = new Set(['drip', 'ping', 'sweep', 'fall', 'bubble', 'dwob', 'chirp', 'dwidth', 'density', 'dsize', 'dguard'", JS('DU', ", 'deess', 'deessf', 'dsat'"))
at("dguard: ['filter.dguard'],", JS('DU', " deess: ['filter.deess'], deessf: ['filter.deessF'], dsat: ['filter.dsat'],"))

# --- GLIDE as a target: always present in the state (0.5 = as set), listed for automation and MIDI learn ---
at("oscFilterDefaults(n, input);", JS('DU', " if (!(n.glideAll >= 0 && n.glideAll <= 1)) n.glideAll = 0.5;"))
at("out.push({ path: 'wtLab.motion.scene', label: 'TABLE MOTION SCENE', min: 0, max: 1, group: 'TABLE MOTION' });",
   JS('DU', "\n  out.push({ path: 'glideAll', label: 'GLIDE · ALL LANES', min: 0, max: 1, group: 'LFO SEQ' });"))

# --- LIQUID MORPH: a mode of the ACCENT MORPH pad ---
at("acw.append(ah, abox); pads.append(acw);", JS('DU', r"""
      {   // LIQUID: X droplets -> wash (GLIDE over every lane, the filter envelope's decay), Y drip (resonance, BUBBLE, PING). A send, like ACCENT.
        const LQ = { on: false, snap: null, x: 0.5, y: 0.5, drag: false };
        const title = ah.querySelector('b');
        const mode = btn('pf-hold pf-lq', 'LIQUID', 'LIQUID MORPH: left to right goes from tight droplets (every step lane snaps, short filter decay) to an underwater wash (every lane melts, long decay); up adds drip (resonance, BUBBLE, PING). Let go and it returns, unless HOLD is lit. Click again for ACCENT MORPH');
        ah.insertBefore(mode, acRead);
        const LBL = [['WASH · DRIP', 'WASH', 'DROPLETS', 'DROPLETS · DRIP']];   // in acCorner's order: top right, bottom right, bottom left, top left
        const accentLbl = acCorner.map((c) => c.firstChild.textContent);
        const lays = () => ['A', 'B'].filter((k) => state.layers[k] && state.layers[k].filter && state.layers[k].filt);
        const begin = () => { if (LQ.snap) return; LQ.snap = { g: state.glideAll == null ? 0.5 : state.glideAll, L: {} };
          lays().forEach((k) => { const L = state.layers[k]; LQ.snap.L[k] = { d: L.filt.d, res: L.filter.res, bubble: L.filter.bubble, ping: L.filter.ping }; }); };
        const n = (v, d) => (Number.isFinite(Number(v)) ? Number(v) : d);
        const apply = (x, y) => { begin(); const s = LQ.snap, g = s.g;
          state.glideAll = x < 0.5 ? g * x * 2 : g + (1 - g) * (x - 0.5) * 2;
          const dk = Math.pow(2, (x - 0.5) * 3), dy = y - 0.5;
          Object.keys(s.L).forEach((k) => { const L = state.layers[k], b = s.L[k];
            L.filt.d = clamp(n(b.d, 0.3) * dk, 0.005, 8);
            L.filter.res = clamp(n(b.res, 0) + dy * 0.6, 0, 0.97); L.filter.bubble = clamp(n(b.bubble, 0.55) + dy * 0.9, 0, 1); L.filter.ping = clamp(n(b.ping, 0.85) + dy * 0.6, 0, 1); });
          acRead.textContent = 'G ' + Math.round(state.glideAll * 100) + ' · D ' + (dy >= 0 ? '+' : '') + Math.round(dy * 200); acRead.title = 'G = GLIDE over every lane (50 = as set), D = drip added'; acRead.classList.add('on');
          schedule(); paintAll(); };
        const end = () => { const s = LQ.snap; LQ.snap = null; if (!s) return; state.glideAll = s.g;
          Object.keys(s.L).forEach((k) => { const L = state.layers[k], b = s.L[k]; if (!L) return; L.filt.d = b.d; L.filter.res = b.res; L.filter.bubble = b.bubble; L.filter.ping = b.ping; });
          acRead.textContent = LQ.on ? 'LIQUID' : 'OFF'; acRead.classList.remove('on'); schedule(); paintAll(); };
        const dot = () => { adot.style.left = (LQ.x * 100).toFixed(1) + '%'; adot.style.top = ((1 - LQ.y) * 100).toFixed(1) + '%'; abox.style.setProperty('--px', (LQ.x * 100).toFixed(1) + '%'); abox.style.setProperty('--py', ((1 - LQ.y) * 100).toFixed(1) + '%'); };
        const move = (x, y) => { LQ.x = clamp(x, 0, 1); LQ.y = clamp(y, 0, 1); dot(); apply(LQ.x, LQ.y); };
        const release = () => tween([LQ.x, LQ.y], [0.5, 0.5], 300, ([x, y]) => { LQ.x = x; LQ.y = y; dot(); if (LQ.snap) apply(x, y); }, end);
        const atE = (e) => { const r = abox.getBoundingClientRect(); move((e.clientX - r.left) / r.width, 1 - (e.clientY - r.top) / r.height); };
        abox.addEventListener('pointerdown', (e) => { if (!LQ.on) return; e.stopImmediatePropagation(); e.preventDefault(); LQ.drag = true; abox.setPointerCapture(e.pointerId); atE(e); }, true);
        abox.addEventListener('pointermove', (e) => { if (!LQ.on) return; e.stopImmediatePropagation(); if (LQ.drag) atE(e); }, true);
        ['pointerup', 'pointercancel'].forEach((ev) => abox.addEventListener(ev, (e) => { if (!LQ.on) return; e.stopImmediatePropagation(); if (!LQ.drag) return; LQ.drag = false; if (!isOn(acHold)) release(); }, true));
        acHold.addEventListener('click', () => { if (LQ.on && !isOn(acHold) && !LQ.drag && LQ.snap) release(); });
        mode.addEventListener('click', () => {
          if (LQ.snap) { LQ.x = 0.5; LQ.y = 0.5; end(); }
          if (!LQ.on && AC.snap) acEnd();
          LQ.on = !LQ.on; mode.classList.toggle('on', LQ.on); mode.setAttribute('aria-pressed', String(LQ.on));
          if (title) title.textContent = LQ.on ? 'LIQUID MORPH' : 'ACCENT MORPH';
          acCorner.forEach((c, i) => { c.firstChild.textContent = LQ.on ? LBL[0][i] : accentLbl[i]; c.lastChild.textContent = ''; c.classList.remove('on'); });
          LQ.x = 0.5; LQ.y = 0.5; dot(); acRead.textContent = LQ.on ? 'LIQUID' : 'OFF'; acRead.classList.remove('on'); });
        mode.setAttribute('aria-pressed', 'false');
      }"""))

# --- the ORB tracer when only PRESETS ON is lit ---
at("if (s.on) { x.strokeStyle = 'rgba(255,255,255,.4)';", JS('DU', ' || (s.pc && s.pc.on)'), cut=len('if (s.on'))


# --- two presets for LIQUID MORPH (the XY corners as sounds): plain names, kept in live builds ---
at("PSY_LFOSEQ_PRESETS.forEach((p) => { MOSAIC_LIBRARY_DEST[mosaicSignatureKey(p.name)] = 'LFO SEQ'; });", JS('DU', r"""
(() => {   // trial 76: LIQUID MORPH's two ends as sounds. Each has the LIQUID lanes and routes, DE-ESS and a touch of SAT, so the pad has something to play.
  const lane = (vals, o) => Object.assign({ on: true, div: '1/16', length: vals.length, bi: false, slew: 0, pattern: '', steps: Array.from({ length: 64 }, (_, k) => ({ m: 'step', v: vals[k % vals.length] })) }, o || {});
  const M = (src, dest, amount) => ({ src, dest, amount, target: 'both' });
  const mods = (s, list) => { while (s.mod.length < 8) s.mod.push({ src: 'off', dest: 'off', amount: 0, target: 'both' }); list.forEach((m, i) => { s.mod[2 + i] = m; }); };
  const notes = (s, bpm, pat, root, sc) => { s.seq.bpm = bpm; s.seq.division = 0.25; s.seq.target = 'both'; s.seq.length = 16;
    s.seq.steps = pat.map((on, i) => ({ on: !!on, note: root + sc[i % sc.length], vel: i % 4 === 0 ? 112 : 88, accent: i % 8 === 0, slide: false })); };
  const drops = preset('Liquid Droplets', (s) => {
    s.polyphony = 4; s.unison = 1; s.glide = 0;
    s.layers.A.level = 0.84;
    s.layers.A.osc = [osc('saw', 0, 0, 0, 0.7, 0.5), osc('square', 1, 0, 4, 0.25, 0.4), osc('sine', -1, 0, 0, 0.4, 0.5)];
    s.layers.A.filter = { type: 'drip', cutoff: 620, res: 0.8, comb: 0.5, env: 0.55, lfo: 0, key: 0.3, ping: 0.9, sweep: 2.0, fall: 0.045, bubble: 0.6, fm: 0.3,
      dripMode: 'rain', chirp: 0.3, dwidth: 0.7, density: 0.55, dsize: 0.35, dguard: 0.4, deess: 0.4, deessF: 0.3, dsat: 0.15 };
    s.layers.A.amp = env(0.002, 0.16, 0.1, 0.12); s.layers.A.filt = env(0.002, 0.12, 0, 0.1);
    s.layers.B = layer({ enabled: true, level: 0.5, osc: [osc('sine', -1, 0, 0, 0.9, 0.5), osc('sine', 0, 0, 0, 0, 0.5), osc('sine', 0, 0, 0, 0, 0.5)],
      filter: { type: 'lowpass', cutoff: 300, res: 0.1, env: 0.2, lfo: 0, key: 0.1 }, amp: env(0.003, 0.2, 0.3, 0.12) });
    s.lfo[2] = lfoFill({ seq: lane([1, 0, 0.6, 0, 0, 0.9, 0, 0.3, 1, 0, 0, 0.7, 0, 0.5, 0, 0.8], { pattern: 'Droplet steps' }) }, 2);
    s.lfo[3] = lfoFill({ seq: lane([0.2, 0.5, 0.9, 0.6, 0.3, 0.8, 0.4], { div: '1/8', slew: 0.35, pattern: 'Glide 7' }) }, 3);
    mods(s, [M('lfo3', 'cutoff', 0.45), M('lfo4', 'res', 0.2), M('filter', 'bubble', 0.4)]);
    s.glideAll = 0.15;
    Object.assign(s.fx, { ppOn: true, ppSync: '3/16', ppFb: 0.38, ppMix: 0.2, ppLp: 2600, ppHp: 300, reverbWet: 0.2, reverbDecay: 1.8 });
    notes(s, 124, [1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 0, 0, 1, 0, 1], 48, [0, 7, 12, 3, 10, 7, 0, 15]);
  });
  drops.category = 'Sequenced & Active';
  const wash = preset('Underwater Wash', (s) => {
    s.polyphony = 6; s.unison = 3; s.detune = 12; s.glide = 0.05;
    s.layers.A.level = 0.56;
    s.layers.A.osc = [osc('triangle', 0, 0, 0, 0.8, 0.5), osc('saw', -1, 0, 6, 0.35, 0.5), osc('pink', 0, 0, 0, 0.08, 0.85)];
    s.layers.A.filter = { type: 'drip', cutoff: 420, res: 0.82, comb: 0.5, env: 0.5, lfo: 0.15, key: 0.25, ping: 0.75, sweep: 1.4, fall: 0.14, bubble: 0.9, fm: 0.55,
      dripMode: 'both', chirp: 0.5, dwidth: 1, density: 0.4, dsize: 0.75, dguard: 0.5, deess: 0.6, deessF: 0.22, dsat: 0.1 };
    s.layers.A.amp = env(0.08, 1.2, 0.7, 2.2); s.layers.A.filt = env(0.05, 1.4, 0.35, 1.8);
    s.layers.B = layer({ enabled: true, level: 0.32, osc: [osc('saw', -1, 0, -7, 0.6, 0.5), osc('saw', -1, 0, 7, 0.6, 0.5), osc('sine', -2, 0, 0, 0.5, 0.5)],
      filter: { type: 'lowpass', cutoff: 520, res: 0.3, env: 0.25, lfo: 0.3, key: 0.2 }, amp: env(0.9, 1.5, 0.8, 2.5) });
    s.lfo[2] = lfoFill({ seq: lane([0.8, 0.2, 0.6, 0.1, 0.9, 0.4, 0.7, 0.3], { div: '1/8', slew: 0.6, pattern: 'Slow tide' }) }, 2);
    s.lfo[3] = lfoFill({ seq: lane([0.2, 0.5, 0.9, 0.6, 0.3, 0.8, 0.4], { div: '1/4', slew: 0.9, pattern: 'Glide 7' }) }, 3);
    mods(s, [M('lfo3', 'cutoff', 0.35), M('lfo4', 'res', 0.25), M('filter', 'bubble', 0.3)]);
    s.glideAll = 0.85;
    Object.assign(s.fx, { chorusOn: true, chorusMix: 0.35, delaySync: '1/8d', delayFb: 0.55, delayWet: 0.3, reverbWet: 0.55, reverbDecay: 6 });
    notes(s, 96, [1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0], 45, [0, 0, 0, 0, 0, 0, 0, 0, 7, 0, 0, 0, 0, 0, 3, 0]);
  });
  wash.category = 'Atmosphere';
  MOSAIC_LIBRARY_PRESETS.push(drops, wash);
  [drops, wash].forEach((p) => { MOSAIC_LIBRARY_DEST[mosaicSignatureKey(p.name)] = 'LFO SEQ'; });
})();"""))

if strip(src) != orig: sys.exit('CHECK FAILED: trial 76 without its DU blocks differs from trial 75')
out = D / 'mosaic-formula-trial-76.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*DU*/'), 'DU blocks; without them: identical to trial 75')
