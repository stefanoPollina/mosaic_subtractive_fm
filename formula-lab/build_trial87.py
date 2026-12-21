"""Trial 87 = trial 86 + (tag EL): Elements on the step sequencer (stage 3, part 1).
- LANES PLAY ELEMENTS: the step LFOs' routes (R1-R6 of every LFO, both layers) get eight Elements destinations:
  ELEM Force, Vowel, Air, Growl, Tongue, Glottis, Tension and Pulse gate. Everything the step LFOs already do (ENV steps,
  ratchets, glide, odd lane lengths, S&H, swing of the grid) now plays Elements. The values travel as audio from the synth
  worklet (a third output, 8 channels) into the Elements worklet (one input), sample-accurate, as the FX-bus lanes do.
- PULSE GATE: a route to ELEM Pulse gate makes that lane Elements' gate: its depth is the route amount (steps dip,
  they need not mute), each step's shape comes from the lane (ENV steps: swell, "ta", spit). Two dials shape it:
  GATE MOUTH (the pulses move the chamber: brighter tongue and less air on the pulse, darker and breathier in the
  troughs) and GATE FEEL (human time: each pulse pushed or pulled up to ~18 ms, the odd pulse skipped).
  Troughs dry or wet and space on the hits: route the same lane to FX Reverb / FX Echo (negative = wet troughs).
- DUO: dual mono legato for the breath instruments: layer A's notes and layer B's notes each get their own legato line
  (two breaths at once, each slurring its own keys). Off = one line, as before.
Defaults are neutral: no routes, no change. Removing the EL blocks gives trial 86 byte for byte (checked).
"""
import pathlib, sys, json
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-86.html').read_text(encoding='utf-8')
orig = src
TAG = 'EL'
def strip(t):
    out, i, mk = [], 0, '/*F{*//*' + TAG + '*/'
    while True:
        j = t.find(mk, i)
        if j < 0: out.append(t[i:]); break
        out.append(t[i:j]); k = t.find('/*}F*/', j)
        if k < 0: sys.exit('unclosed block')
        i = k + 6
    return ''.join(out)
def at(anchor, add, cut=None, nth=None):
    global src
    n = src.count(anchor)
    if nth is None and n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    i = src.find(anchor) if nth is None else [k for k in range(len(src)) if src.startswith(anchor, k)][nth]
    i += len(anchor) if cut is None else cut
    src = src[:i] + add + src[i:]
B = lambda body: '/*F{*//*' + TAG + '*/' + body + '/*}F*/'
def W(body):   # inside the synth worklet's source string: one line, no double quotes or backslashes
    assert '\n' not in body and '"' not in body and '\\' not in body, body
    return B(body)

# 1. the synth worklet: Elements destinations on the lanes' route list, an 8-channel third output
at("const CH0 = { fxecho: 0, fxverb: 1, fxphase: 2, fxdub: 3 }, f0l = [];", W(" let elg = 0;"))
at("const CH0 = { fxecho: 0, fxverb: 1, fxphase: 2, fxdub: 3", W(", elForce: 4, elVowel: 5, elAir: 6, elGrowl: 7, elTongue: 8, elGlottis: 9, elTension: 10, elGate: 11"))
at("if (ro && ro.a && CH0[ro.d] !== undefined) f0l.push(g, CH0[ro.d], +ro.a);", W(" if (ro && ro.a && ro.d === 'elGate') elg += +ro.a;"))
at("} } this.f0L = f0l;", W(" this.elGo = elg;"), cut=len("} } this.f0L = f0l;"))
at("this.f0O = new Float64Array(4);", W(" this.f0O = new Float64Array(12);"))
at("for (let ch = 0; ch < o1.length && ch < 4; ch++) o1[ch][i] = f0o[ch] > 1 ? 1 : f0o[ch] < -1 ? -1 : f0o[ch];",
   W(" { const o2 = outputs[2]; if (o2 && o2.length >= 8) { for (let ch = 4; ch < 11; ch++) o2[ch - 4][i] = f0o[ch] > 1 ? 1 : f0o[ch] < -1 ? -1 : f0o[ch]; const gq = f0o[11] - (this.elGo || 0); o2[7][i] = gq > 0 ? 0 : gq < -1 ? -1 : gq; } }"))
at("outputChannelCount: [2]/*F{*//*F0*/, numberOfOutputs: 2, outputChannelCount: [2, 4]/*}F*/", B(", numberOfOutputs: 3, outputChannelCount: [2, 4, 8]"))
at("['fxdub', 'FX · Dub throw'],/*}F*/", B(" ['elForce', 'ELEM · Force'], ['elVowel', 'ELEM · Vowel'], ['elAir', 'ELEM · Air'], ['elGrowl', 'ELEM · Growl'], ['elTongue', 'ELEM · Tongue'], ['elGlottis', 'ELEM · Glottis'], ['elTension', 'ELEM · Tension'], ['elGate', 'ELEM · Pulse gate'],"))

# 2. the Elements worklet: one 8-channel input, read per block (the controls) and per sample (the gate)
at("node = new AudioWorkletNode(ctx, 'resonant-elements', { numberOfInputs: 0, numberOfOutputs: 1, outputChannelCount: [2] });",
   B(" try { node.disconnect(); } catch (e) { /* new */ } node = new AudioWorkletNode(ctx, 'resonant-elements', { numberOfInputs: 1, numberOfOutputs: 1, outputChannelCount: [2], channelCount: 8, channelCountMode: 'explicit', channelInterpretation: 'discrete' });"))
at("route(engine); post({ type: 'params', p: params() }); post({ type: 'expr'", B(" try { const sn = engine.node; if (sn && sn.numberOfOutputs > 2) sn.connect(node, 2, 0); } catch (e) { console.warn('Resonant Elements: lanes unavailable', e); }"), cut=0)
at("        let pos = 0;\n        while (this.q.length) {", B(" const eli = inputs[0]; this.core.elIn(eli);"), cut=len("        let pos = 0;"))
at("          else this.core.render(L, R, pos, n - pos);\n        }\n        return true;", B(" if (eli && eli.length >= 8) this.core.elGate(L, R, n, eli[7]);"), cut=len("          else this.core.render(L, R, pos, n - pos);\n        }\n"))

# 3. the core: lane values applied around each control tick; the gate; DUO legato lines
CORE = r"""
  /* LANES PLAY ELEMENTS (trial 87): the step LFOs' values (8 channels from the synth) move Elements' controls, gate it, and
     DUO gives the breath instruments two legato lines (layer A, layer B). */
  {
    const R0 = RECore.prototype, sp = R0.setParams, ctl = R0.baControl, bOn = R0.baOn, bOff = R0.baOff, pan = R0.panic;
    const EL_K = ['force', 'vowel', 'air', 'growl', 'tongue', 'glottis', 'tension'], EL_D = [0.5, 0.35, 0.5, 0, 0.5, 0.5, 0.5];
    const elH = (k, s) => { let x = Math.imul(k ^ s, 0x9e3779b1) >>> 0; x ^= x >>> 15; x = Math.imul(x, 0x85ebca6b) >>> 0; x ^= x >>> 13; return (x >>> 8) / 16777216; };
    R0.setParams = function (p) {
      sp.call(this, p);
      const q = this.p;
      for (const [k, d0] of [['pgMouth', 0], ['pgFeel', 0]]) { if (q[k] === undefined) q[k] = d0; if (p && p[k] !== undefined) q[k] = clamp(num(p[k], q[k]), 0, 1); }
      if (q.duo === undefined) q.duo = 0; if (p && p.duo !== undefined) q.duo = p.duo ? 1 : 0;
      if (!this.elM) {   // once, never in the audio loop
        this.elM = new Float64Array(8); this.elSv = new Float64Array(8); this.elRB = new Float32Array(4096); this.elW = 0; this.elG = 1; this.elGv = 1; this.elGA = 0;
        this.elUp = false; this.elK = 0; this.elDl = 0; this.elSk = false; this.elTr = 1; this.elMin = 1; this.curLine = 0;
        this.elIds = new Array(16).fill(null); this.elNotes = new Int32Array(16); this.elLns = new Int8Array(16); this.elInst = new Array(16).fill(null); this.elN = 0;
      }
    };
    R0.elIn = function (li) {
      const M = this.elM; if (!M) return;
      if (!li || li.length < 8) { M.fill(0); return; }
      for (let c = 0; c < 7; c++) { const a = li[c]; M[c] = a && a.length ? a[0] : 0; }
      const g = li[7]; let mn = 0; if (g && g.length) for (let i = 0; i < g.length; i++) if (g[i] < mn) mn = g[i];
      this.elGA = mn < -0.001 ? 1 : this.elGA * 0.98;   // the gate is in use while its lane dips
    };
    R0.baControl = function (v, I) {
      const P = this.p, M = this.elM;
      let on = false; if (M) for (let c = 0; c < 7; c++) if (M[c] !== 0) { on = true; break; }
      const nudge = M && this.elGA > 0.01 && P.pgMouth > 0;
      if (!on && !nudge) return ctl.call(this, v, I);
      const S = this.elSv;
      for (let c = 0; c < 7; c++) { const k = EL_K[c], b = P[k] === undefined ? EL_D[c] : P[k]; S[c] = b; let x = b + M[c];
        if (nudge && c === 4) x += P.pgMouth * 0.5 * (this.elGv - 0.5);          // the pulse lifts the tongue (brighter), the trough lowers it
        if (nudge && c === 2) x += P.pgMouth * 0.4 * (1 - this.elGv);            // and the troughs breathe
        P[k] = x < 0 ? 0 : x > 1 ? 1 : x; }
      try { ctl.call(this, v, I); } finally { for (let c = 0; c < 7; c++) P[EL_K[c]] = S[c]; }
    };
    // the gate: the lane's dip as a level (route amount = depth), with human time (push / pull, skipped pulses), 1 ms smoothed
    R0.elGate = function (L, R, n, gch) {
      if (!this.elM || this.elGA < 0.001) { this.elG = 1; this.elGv = 1; return; }
      const P = this.p, sr = this.sr, rb = this.elRB, fe = P.pgFeel, k1 = 1 - baExp(-1 / (0.001 * sr));
      let sum = 0, g = this.elG;
      for (let i = 0; i < n; i++) {
        const x = 1 + gch[i];
        rb[this.elW] = x; const w = this.elW; this.elW = (w + 1) & 4095;
        if (x < this.elMin) this.elMin = x;
        if (!this.elUp && x > 0.5 + 0.5 * this.elMin + 0.02) {   // a pulse begins
          this.elUp = true; this.elK++; this.elTr = this.elMin;
          this.elDl = fe > 0 ? Math.round(fe * sr * 0.018 * elH(this.elK, 0x51)) : 0;
          this.elSk = fe > 0 && elH(this.elK, 0xa7) < fe * 0.12;
        } else if (this.elUp && x < 0.5 + 0.5 * this.elMin - 0.02) { this.elUp = false; this.elMin = x; }
        let y = rb[(w - this.elDl) & 4095];
        if (this.elSk && this.elUp) y = this.elTr;
        g += (y - g) * k1; sum += g;
        L[i] *= g; if (R !== L) R[i] *= g;
      }
      this.elMin += (1 - this.elMin) * 0.0005 * n;   // forgets an old trough slowly
      this.elG = g; this.elGv = sum / n;
    };
    // DUO: each layer its own legato line
    R0.baOn = function (id, note, vel) {
      const P = this.p;
      if (!P.duo || !this.elIds) return bOn.call(this, id, note, vel);
      const I = INSTRUMENTS[P.inst], v01 = clamp(num(vel, 100) / 127, 0, 1), ln = this.curLine | 0;
      let k = 0; for (let i = 0; i < this.elN; i++) if (this.elIds[i] !== id) { this.elIds[k] = this.elIds[i]; this.elNotes[k] = this.elNotes[i]; this.elLns[k] = this.elLns[i]; this.elInst[k] = this.elInst[i]; k++; }
      this.elN = k; if (this.elN >= 16) { for (let i = 1; i < 16; i++) { this.elIds[i - 1] = this.elIds[i]; this.elNotes[i - 1] = this.elNotes[i]; this.elLns[i - 1] = this.elLns[i]; this.elInst[i - 1] = this.elInst[i]; } this.elN = 15; }
      this.elIds[this.elN] = id; this.elNotes[this.elN] = note; this.elLns[this.elN] = ln; this.elInst[this.elN] = P.inst; this.elN++;
      let v = null; for (const x of this.voices) if (x.active && x.ba && !(x.fade > 0) && x.inst === P.inst && (x.elLn | 0) === ln) { v = x; break; }
      const legato = !!v && v.held;
      if (!v) { v = this.alloc(); this.baInit(v, I); }
      v.elLn = ln; v.id = id; v.note = note; v.age = ++this.age; v.inst = P.inst; v.active = true; v.fade = 0; v.gainNow = 1; v.sustained = false;
      v.excite = BA_FROM_OLD[P.excite] || P.excite;
      v.semiT = this.baSemi(I, note, v);
      if (!v.started) v.semi = v.semiT;
      if (!legato) { v.vel = v01; v.gT = 0; v.tongue = 1; v.pph = 0; v.started = true; }
      v.held = true;
    };
    R0.baOff = function (id) {
      if (!this.p.duo || !this.elIds) return bOff.call(this, id);
      let at = -1; for (let i = 0; i < this.elN; i++) if (this.elIds[i] === id) { at = i; break; }
      if (at >= 0) { for (let i = at + 1; i < this.elN; i++) { this.elIds[i - 1] = this.elIds[i]; this.elNotes[i - 1] = this.elNotes[i]; this.elLns[i - 1] = this.elLns[i]; this.elInst[i - 1] = this.elInst[i]; } this.elN--; this.elIds[this.elN] = null; this.elInst[this.elN] = null; }
      let any = false;
      for (const v of this.voices) {
        if (!(v.active && v.ba && v.held && v.id === id)) continue;
        any = true;
        let j = this.elN - 1; while (j >= 0 && (this.elInst[j] !== v.inst || this.elLns[j] !== (v.elLn | 0))) j--;
        if (j >= 0) { v.id = this.elIds[j]; v.note = this.elNotes[j]; v.semiT = this.baSemi(INSTRUMENTS[v.inst], v.note, v); }
        else if (this.sustainOn) v.sustained = true; else this.release(v);
      }
      return at >= 0 || any || bOff.call(this, id);
    };
    R0.panic = function () { this.elN = 0; return pan.apply(this, arguments); };
  }
"""
at("/*F{*//*DV*/\n  /* DRUMS & VOICING (trial 61).", B(CORE), cut=0)

# 4. host: DUO's note lines (layer B = line 1; with DUO the two layers' copies of a key both play), params, dials, automation
at("      if (r && Math.abs(r.t - t) < 0.004 && r.id !== id) { alias.set(id, r.id); return; }", B("if (!S.duo) "), cut=len("      "))
at("      post({ type: 'on', id, note, vel, time: t });", B(" post({ type: 'line', line: (opts.layer || 'A') === 'B' ? 1 : 0, time: t });\n"), cut=0)
at("      if (!node) { const p = ensureNode(engine); if (p) p.then(() => post({ type: 'on', id, note, vel, time: 0 })); return; }", B(" post({ type: 'line', line: (opts.layer || 'A') === 'B' ? 1 : 0, time: 0 }), "), cut=len("      if (!node) { const p = ensureNode(engine); if (p) p.then(() => "))
at("          if (m.type === 'on') this.core.noteOn(m.id, m.note, m.vel);", B("          else if (m.type === 'line') this.core.curLine = m.line | 0;\n"), cut=len("          if (m.type === 'on') this.core.noteOn(m.id, m.note, m.vel);\n"))
at("  PKEYS.push('air', 'overblow', 'vibrato', 'vowel', 'growl', 'snap', 'tonic');\n", B(" PKEYS.push('pgMouth', 'pgFeel', 'duo');\n"))
at("  Object.assign(DEF, { air: 0.5, overblow: 0.5, vibrato: 0.2, vowel: 0.35, growl: 0, snap: false, tonic: -1 });\n", B(" Object.assign(DEF, { pgMouth: 0, pgFeel: 0, duo: false });\n"))
at("d('tonic', -1, -1, 11); q.tonic = Math.round(q.tonic); q.snap = !!q.snap;\n", B(" d('pgMouth', 0, 0, 1); d('pgFeel', 0, 0, 1); q.duo = !!q.duo;\n"))
at("/*F{*//*C2*/\nAUTO_DESTS.push(...[['tension', 'TENSION']", B("\nAUTO_DESTS.push({ path: 'elementsLab.pgMouth', label: 'ELEMENTS GATE MOUTH', min: 0, max: 1, group: 'Elements' }, { path: 'elementsLab.pgFeel', label: 'ELEMENTS GATE FEEL', min: 0, max: 1, group: 'Elements' });"), cut=0)
at("        glue: { label: 'GLUE',", B("""        pgMouth: { label: 'GATE MOUTH', min: 0, max: 1, def: 0, format: (v) => (v < 0.02 ? 'OFF' : pct(v)), tip: 'PULSE GATE (route a step LFO to ELEM · Pulse gate): the pulses move the mouth too, brighter on the pulse, darker and breathier in the troughs.' },
        pgFeel: { label: 'GATE FEEL', min: 0, max: 1, def: 0, format: (v) => (v < 0.02 ? 'GRID' : pct(v)), tip: 'PULSE GATE: human time. Each pulse pushed or pulled a little, the odd pulse skipped.' },
"""), cut=0)
at("    brth.append(c2r); dials(brth, ['tension', 'tongue', 'glottis', 'cheek', 'flare', 'glue'], 6);\n", B("""    addSwitch(c2r, { path: 'elementsLab.duo', label: 'DUO' }); tip(c2r.lastElementChild, 'Dual mono legato: layer A and layer B each play their own breath line, each slurring its own keys.');
    dials(brth, ['pgMouth', 'pgFeel'], 6);
"""))

if strip(src) != orig: sys.exit('CHECK FAILED: trial 87 without its EL blocks differs from trial 86')
out = D / 'mosaic-formula-trial-87.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'EL blocks; without them: identical to trial 86')
