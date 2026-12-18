"""Trial 80 = trial 79 + (tag F0): LANES REACH THE FX BUS.
Any LFO lane (steps or a plain wave) can route to the FX bus: FX · Echo (the echo's wet), FX · Reverb (wet), FX · Phaser (wet)
and FX · Dub throw (opens the dub delay's send and wet, so a lit step throws that moment into it). Pick them in a lane's
ROUTES like any destination; the amount sets how far. The engine works out each lane once for the whole bus (its steps, ENV
steps, slew and all) and sends it on a second, control output wired straight onto those FX controls, on top of where they
are set: an effect switched off is opened by the lane; switched on, the lane adds to it.
Removing the F0 blocks gives trial 79 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-79.html').read_text(encoding='utf-8')
orig = src
TAGS = ('F0',)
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
    return JS('F0', body)

# ================= audio =================
at("this.lyO[li] = Object.assign({}, baseL, { filter: nf }); this.plSeen[li] = this.lyO[li]; } this.plDirty = false; }/*}F*/", W(
    " if (this.f0St !== state) { this.f0St = state; const CH0 = { fxecho: 0, fxverb: 1, fxphase: 2, fxdub: 3 }, f0l = [];"
    " for (let g = 0; g < 16; g++) { const c = g < 8 ? (state.lfo && state.lfo[g]) : (state.lfoB && state.lfoB[g - 8]); if (!c || !c.routes) continue;"
    " for (let r = 0; r < c.routes.length; r++) { const ro = c.routes[r]; if (ro && ro.a && CH0[ro.d] !== undefined) f0l.push(g, CH0[ro.d], +ro.a); } }"
    " this.f0L = f0l; if (!this.f0S) { this.f0S = new Float64Array(16); this.f0V = new Float64Array(16); this.f0N = new Int32Array(16); this.f0O = new Float64Array(4); this.f0K = 0; } }"
    " { const o1 = outputs[1]; if (this.f0L.length && o1 && o1.length) { const f0l = this.f0L, f0o = this.f0O; f0o.fill(0); const K = ++this.f0K;"
    " for (let z = 0; z < f0l.length; z += 3) { const g = f0l[z]; if (this.f0N[g] !== K) { this.f0N[g] = K; const c = g < 8 ? state.lfo[g] : state.lfoB[g - 8];"
    " const ph = (t - this.l8anchor) * (c.rate || 1); LS[0] = ph - Math.floor(ph); LS[1] = 0; LS[2] = c.morph || 0; LS[3] = c.fold || 0; lfoSampleS(c.wave || 'sine'); const wv = (LS[4] + 1) * 0.5;"
    " if (this.pcf[g] & 16) { const md = this.cMode[g], v = this.cV[g]; let y = 0;"
    " if (!this.sOk[g] || md === 4) y = 0; else if (md === 2) y = v;"
    " else if (md === 6 && this.sT0) { const sq = c.seq || {}, ea = sq.ea > 0 ? sq.ea : 0.003, ed = sq.ed > 0 ? sq.ed : 0.18, el = t - this.sT0[g]; y = v * (el < ea ? el / ea : Math.exp(-4.6 * (el - ea) / ed)); }"
    " else if (md <= 1) y = md === 1 ? wv * v : wv; else y = (this.sRand[g] + 1) * 0.5;"
    " const cf = this.sCoef[g]; this.f0S[g] = cf >= 1 ? y : this.f0S[g] + (y - this.f0S[g]) * cf; } else this.f0S[g] = wv;"
    " this.f0V[g] = this.f0S[g]; } f0o[f0l[z + 1]] += f0l[z + 2] * this.f0V[g]; }"
    " for (let ch = 0; ch < o1.length && ch < 4; ch++) o1[ch][i] = f0o[ch] > 1 ? 1 : f0o[ch] < -1 ? -1 : f0o[ch]; } }"))

# ================= page =================
# the voice node gains a second output: four control channels (echo, reverb, phaser, dub throw)
at("outputChannelCount: [2]\n        });\n        node.port.onmessage", JS('F0', ", numberOfOutputs: 2, outputChannelCount: [2, 4]"), cut=len("outputChannelCount: [2]"))
# wired straight onto the FX controls (summed with where they are set)
at("node.connect(this.gate);", JS('F0', r"""
        try { const sp0 = ctx.createChannelSplitter(4); node.connect(sp0, 1);
          const T0 = [[0, this.delayWet && this.delayWet.gain, 0.6], [1, this.reverbWet && this.reverbWet.gain, 0.6], [2, this.phaserWet && this.phaserWet.gain, 0.6], [3, this.dubSend && this.dubSend.gain, 1], [3, this.dubWet && this.dubWet.gain, 0.5]];
          T0.forEach(([ch, pa, k]) => { if (!pa) return; const gn = ctx.createGain(); gn.gain.value = k; sp0.connect(gn, ch); gn.connect(pa); }); this.f0Split = sp0;
        } catch (error) { console.warn('Continuum Mosaic: lanes to the FX bus unavailable', error); }"""))
at("['dsat', 'DRIP · Sat'],/*}F*/", JS('F0', " ['fxecho', 'FX · Echo'], ['fxverb', 'FX · Reverb'], ['fxphase', 'FX · Phaser'], ['fxdub', 'FX · Dub throw'],"))

if strip(src) != orig: sys.exit('CHECK FAILED: trial 80 without its F0 blocks differs from trial 79')
out = D / 'mosaic-formula-trial-80.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*F0*/'), 'F0 blocks; without them: identical to trial 79')
