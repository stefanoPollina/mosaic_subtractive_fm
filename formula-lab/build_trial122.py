"""Trial 122 = trial 121 + (tag P2): the modulation loop stops sending the whole patch 30 times a second.
Presets whose bank modulation reaches the filter or the FX (LFOs on cutoff, resonance, drive, delay, reverb, chorus) ran a 30 Hz loop
that deep-copied the whole patch and sent all of it to the synth worklet on every tick (about 13 KB, which the worklet then rebuilt:
garbage on the audio thread, the dropouts at load and with busy presets). Now each tick sends only the changed filter values as a small
'patch' message (set in place, no rebuild), and the FX offsets go straight to the FX bus from a light copy of the patch. When the
modulation stops, the plain values go back. The sound is the same; the plugin keeps its own path (the light one needs the page's audio).
Removing the P2 blocks gives trial 121 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-121.html').read_text(encoding='utf-8')
orig = src
TAG = 'P2'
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
# the worklet: a small in-place 'patch' message (inside the double-quoted worklet source: one line, single quotes only)
W = (" if (msg.type === 'patch') { const st = this.state; if (st && msg.set) { for (let i = 0; i < msg.set.length; i++) { const e = msg.set[i], ks = e[0].split('.'); let o = st;"
     " for (let k = 0; k < ks.length - 1 && o; k++) o = o[ks[k]]; if (o) o[ks[ks.length - 1]] = e[1]; } } return; }")
assert '"' not in W and '\n' not in W
at("    if (msg.type === 'state') {\\n      this.state = msg.state;", B(W), cut=len("    if (msg.type === 'state') {\\n      this.state = msg.state;") - len("    if (msg.type === 'state') {\\n      this.state = msg.state;"))
# the page: the light modulation path
LITE = r"""
  // trial 122: the modulation loop's light path: the changed filter values as a small in-place 'patch' to the voices, the FX offsets
  // straight to the FX bus from a light copy of the patch (no deep copy, no whole-patch message)
  let modLiteSh = null, modLiteSig = '', modLiteOn = false;
  const modLiteFilter = (offs) => { const set = []; for (const l of ['A', 'B']) { const L = state.layers && state.layers[l]; if (!L || !L.filter) continue;
      set.push(['layers.' + l + '.filter.cutoff', offs && offs.cutoff && L.enabled ? clamp(L.filter.cutoff * Math.pow(2, offs.cutoff), 40, 14000) : L.filter.cutoff]);
      set.push(['layers.' + l + '.filter.res', offs && offs.resonance && L.enabled ? clamp(L.filter.res + offs.resonance, 0, 1) : L.filter.res]); } return set; };
  function modLite(offs) {
    if (window.MosaicPlugin || !engine.node || !engine.ready || window.__modLiteOff) return false;
    if (!offs) { if (modLiteOn) { modLiteOn = false; modLiteSig = ''; modLiteSh = null; engine.node.port.postMessage({ type: 'patch', set: modLiteFilter(null) }); engine.state = state; engine.applyFx(); } if (modShadow) { modShadow = null; modSig = ''; engine.setState(state); } return true; }
    const sig = Object.keys(offs).map((k) => k + ':' + offs[k].toFixed(3)).join('|');
    if (sig === modLiteSig && engine.state === modLiteSh) return true;
    engine.node.port.postMessage({ type: 'patch', set: modLiteFilter(offs) });
    const fx = Object.assign({}, state.fx);
    if (offs.drive) fx.drive = clamp(fx.drive + offs.drive, 0, 1);
    if (offs.delay) fx.delayWet = clamp(fx.delayWet + offs.delay, 0, 0.9);
    if (offs.reverb) fx.reverbWet = clamp(fx.reverbWet + offs.reverb, 0, 0.9);
    if (offs.chorus) { fx.phaserWet = clamp(fx.phaserWet + offs.chorus, 0, 0.85); fx.phaserOn = fx.phaserWet > 0.001; }
    const sh = Object.assign({}, state, { fx }); modShadow = null; modSig = ''; modLiteSh = sh; modLiteSig = sig; modLiteOn = true; engine.state = sh; engine.applyFx();
    return true;
  }
"""
at("  let modSig = '', modShadow = null;\n", B(LITE))
at("    setModulation(offs) {\n      if (!engine.ready) return;\n", B("      if (modLite(offs)) return;\n"))
if strip(src) != orig: sys.exit('CHECK FAILED: trial 122 without its P2 blocks differs from trial 121')
(D / 'mosaic-formula-trial-122.html').write_text(src, encoding='utf-8'); print('wrote trial 122', len(src))
