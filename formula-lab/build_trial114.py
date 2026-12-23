"""Trial 114 = trial 113 + (tag PF): effects that are off leave the audio graph.
- The page builds about 340 Web Audio nodes, most of them the FX bus, and Chrome works through every one on every audio block, even for an
  effect that is off (off only turns its wet level to 0). On a dual-engine preset that kept the audio thread near its limit, so loading a
  preset or moving controls made the sound cut out.
- Now each effect's wet branch is unplugged once it is off and its tail has died (a hold per effect, long for echoes and reverb), and plugged
  back in the moment it is turned on, before its level rises. Chrome then skips everything behind it. The sound does not change.
- The page already did this for SHIMMER, AIR and MULTI-TAP (gateFx); those are left as they are.
Removing the PF blocks gives trial 113 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-113.html').read_text(encoding='utf-8')
orig = src
TAG = 'PF'
def strip(t):
    out, i, mk = [], 0, '/*F{*//*' + TAG + '*/'
    while True:
        j = t.find(mk, i)
        if j < 0: out.append(t[i:]); break
        out.append(t[i:j]); k = t.find('/*}F*/', j)
        if k < 0: sys.exit('unclosed block')
        i = k + 6
    return ''.join(out)
def at(anchor, add, cut=None):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    i = src.find(anchor) + (len(anchor) if cut is None else cut)
    src = src[:i] + add + src[i:]
B = lambda body: '/*F{*//*' + TAG + '*/' + body + '/*}F*/'
JS = r"""
// trial 114: effects that are off leave the audio graph. Every connect is remembered per node, and every level a param is sent to, so a
// wet branch can be unplugged (all its outputs) once its level is 0 and its tail has died, and plugged back the moment its level rises.
(() => {
  if (typeof AudioNode === 'undefined' || AudioNode.prototype.__pfWrapped) return;
  const E = new WeakMap(), oc = AudioNode.prototype.connect;
  AudioNode.prototype.connect = function (dest, o, i) { let l = E.get(this); if (!l) E.set(this, l = []); if (!l.some((e) => e[0] === dest && e[1] === o && e[2] === i)) l.push([dest, o, i]); return oc.apply(this, arguments); };
  AudioNode.prototype.__pfWrapped = true;
  for (const k of ['setTargetAtTime', 'setValueAtTime', 'linearRampToValueAtTime', 'exponentialRampToValueAtTime']) {
    const f = AudioParam.prototype[k]; if (!f) continue;
    AudioParam.prototype[k] = function (v) { this.__pfT = v; return f.apply(this, arguments); };
  }
  const vd = Object.getOwnPropertyDescriptor(AudioParam.prototype, 'value');
  if (vd && vd.set) Object.defineProperty(AudioParam.prototype, 'value', { get: vd.get, set(v) { this.__pfT = v; vd.set.call(this, v); }, configurable: true });
  window.__pfEdges = E;
})();
if (typeof Engine === 'function' && !Engine.prototype.gateAll) {
  // [wet branch, tail hold in ms]: the hold is how long the branch stays in after it is turned off, so echoes and reverb ring out
  const PF_GATES = [['driveWet', 300], ['phaserWet', 1500], ['delayWet', 7000], ['reverbWet', 12000], ['busWet', 7000], ['crushWet', 300], ['chWet', 600],
    ['ppWet', 7000], ['fsWet', 1500], ['tpWet', 600], ['dubWet', 9000], ['lfWet', 300], ['spWet', 6000], ['enWet', 600], ['srWet', 7000], ['mstWet', 300],
    ['tcWet', 300], ['nyWet', 600], ['tlWet', 300],
    ['rot.wet', 600], ['vow.wet', 600], ['ap.wet', 600], ['bp.wet', 1500], ['rt.wet', 600], ['djBands', 300]];
  const pfNode = (e, k) => k.split('.').reduce((o, p) => o && o[p], e);
  Engine.prototype.gateAll = function () {
    const E = window.__pfEdges; if (!E || !this.ctx) return;
    if (!this.pfG && !this.driveWet) return;
    if (!this.pfG) { this.pfG = {}; for (const [k] of PF_GATES) { const n = pfNode(this, k); if (n) this.pfG[k] = { live: true, off: 0, edges: (E.get(n) || []).slice() }; } }
    const t = performance.now(); let wait = 0;
    for (const [k, hold] of PF_GATES) {
      const g = this.pfG[k], n = pfNode(this, k); if (!g || !n || !g.edges.length) continue;
      const tg = n.gain.__pfT == null ? n.gain.value : n.gain.__pfT;
      if (tg > 1e-6) {   // wanted: back in at once (its level is still rising from 0)
        g.off = 0;
        if (!g.live) { g.edges.forEach(([d, o, i]) => { try { o == null ? n.connect(d) : i == null ? n.connect(d, o) : n.connect(d, o, i); } catch (e) { /* already in */ } }); g.live = true; }
      } else if (g.live) {
        if (!g.off) g.off = t;
        if (t - g.off >= hold && Math.abs(n.gain.value) < 1e-5) { try { n.disconnect(); } catch (e) { /* already out */ } g.live = false; }
        else wait = Math.max(wait, 1);
      }
    }
    clearTimeout(this.pfTimer); if (wait) this.pfTimer = setTimeout(() => this.gateAll(), 250);
  };
  const pfApply = Engine.prototype.applyFx;
  Engine.prototype.applyFx = function () { const r = pfApply.apply(this, arguments); try { this.gateAll(); } catch (e) { /* never in the way of the sound */ } return r; };
}
"""
at("\nconst engine = new Engine();\n", B(JS), cut=1)
if strip(src) != orig: sys.exit('CHECK FAILED: trial 114 without its PF blocks differs from trial 113')
out = D / 'mosaic-formula-trial-114.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'PF blocks; without them: identical to trial 113')
