"""Trial 77 = trial 76 + (tag E7):
- ENV steps: a new step mode, ENV. A step in ENV mode fires an attack-decay envelope when it starts; its VALUE is how hard
  (the accent). Each lane has its own ENV attack and decay (the step sequencer bar). Short decays pluck, long attacks swell.
  Ratchets re-fire it on every sub-step.
- SHAPE steps: a lane switched to SHAPE STEPS sets the filter type of its layers (A, B or both, from the step's LAYER) on
  every step that names one: LP, HP, BP, NOTCH or DRIP; a step with no shape gives the layer its own type back. Between
  the four state-variable shapes the filter keeps its state (no reset), so the switch is a snap, not a dropout.
  This is how the droplets get their hollow mid pockets: NOTCH steps between DRIP steps.
Removing the E7 blocks gives trial 76 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-76.html').read_text(encoding='utf-8')
orig = src
TAGS = ('E7',)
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
    return JS('E7', body)

# ================= audio =================
# ENV mode = 6
at("this.cMode[g] = m === 'wave' ? 0 : m === 'mul' ? 1 : m === 'step' ? 2 : m === 'rand' ? 3 : m === 'off' ? 4 : 5;", W(" if (m === 'env') this.cMode[g] = 6;"))
# at each step start: its time (for ENV) and, on a SHAPE lane, the filter type it sets for its layers
at("this.sCoef[g] = sl2 > 0.001 ? 1 - Math.exp(-1 / (Math.max(0.0005, sl2 * sd * (back + 1) / 3) * sr)) : 1; }/*}F*/", W(
    " if (!this.sT0) { this.sT0 = new Float64Array(16); this.fsO = [null, null]; this.lyO = [null, null]; this.lyDirty = true; } this.sT0[g] = t;"
    " if (q.fs) { const ly = st.l, tg = !ly || ly === 'AB' ? 3 : ly === 'A' ? 1 : 2, ty = this.sOk[g] && st.f ? st.f : null;"
    " for (let li = 0; li < 2; li++) if ((tg & (1 << li)) && this.fsO[li] !== ty) { this.fsO[li] = ty; this.lyDirty = true; } }"))
# once per sample after the lanes: rebuild the layers a SHAPE lane is overriding (only when something changed)
at("const l8On = matUse > 3 || anyCf !== 0;", W(
    " if (this.sT0 && (this.lyDirty || this.lyState !== state)) { if (this.lyState !== state) { let any = false;"
    " for (let g2 = 0; g2 < 16; g2++) { const c2 = g2 < 8 ? (state.lfo && state.lfo[g2]) : (state.lfoB && state.lfoB[g2 - 8]); if (c2 && c2.seq && c2.seq.on && c2.seq.fs) any = true; }"
    " this.fsAny = any; if (!any) { this.fsO[0] = null; this.fsO[1] = null; } }"
    " this.lyDirty = false; this.lyState = state;"
    " for (let li = 0; li < 2; li++) { const L0 = li ? state.layers.B : state.layers.A, o = this.fsO[li];"
    " this.lyO[li] = o && L0 && L0.filter && o !== L0.filter.type ? Object.assign({}, L0, { filter: Object.assign({}, L0.filter, { type: o }) }) : null; } }"))
# the voice plays its layer's override when one is set
at("const layer = voice.layer === 1 ? state.layers.B : state.layers.A;", W("this.lyO && this.lyO[voice.layer] ? this.lyO[voice.layer] : "), cut=len("const layer = "))
# between the state-variable shapes the filter keeps its state while a SHAPE lane is switching it
at("          if (voice.lastType !== filter.type) {", W(" { const SV = 'lowpass highpass bandpass notch'; if (this.fsAny && voice.lastType !== filter.type && voice.lastType && SV.indexOf(voice.lastType) >= 0 && SV.indexOf(filter.type) >= 0) voice.lastType = filter.type; }"), cut=len("          "))
# ENV output: value x an attack-decay envelope from the step's start (or each ratchet's)
at("else y = open ? (bi ? this.sRand[g] : (this.sRand[g] + 1) * 0.5) : 0;\\n                }", W(
    " if (mode === 6 && this.sT0 && this.sOk[g] && layerOk) { const sq = c.seq || {}, ea = sq.ea > 0 ? sq.ea : 0.003, ed = sq.ed > 0 ? sq.ed : 0.18, rat6 = this.cRat[g];"
    " let el = t - this.sT0[g]; if (rat6 > 1) el = (this.sFrac[g] * rat6 - Math.floor(this.sFrac[g] * rat6)) * this.pSd[g] / rat6;"
    " const en = el < ea ? el / ea : Math.exp(-4.6 * (el - ea) / ed); y = this.cV[g] * en; }"))
at("if (stepLike || mode === 4 || !this.sOk[g] || !layerOk) voice.luni[p] = bi ? 0 : 1;", W(" if (mode === 6) voice.luni[p] = 1;"))

# ================= page =================
at("const LFO_MODES = [['wave', 'WAVE', 'W'], ['step', 'STEP', 'S'], ['mul', 'WAVE×STEP', '×'], ['rand', 'RANDOM', 'R'], ['off', 'OFF', '–']];", JS('E7', " LFO_MODES.push(['env', 'ENV', 'E']);"))
# lane controls (bar, after GLIDE): SHAPE STEPS, ENV attack and decay
at("gi.addEventListener('dblclick', () => { state.glideAll = 0.5; commit(); }); }/*}F*/", JS('E7', r"""
    { const gl = lfoEd.querySelector('.lfo-glide'), box = document.createElement('span'); box.className = 'lfo-e7';
      box.innerHTML = '<button type="button" id="lfoFs" title="SHAPE STEPS: this lane sets the filter type of its layers on every step that names one (the step\'s SHAPE)">SHAPE STEPS</button>' +
        '<label title="ENV steps: how fast each fires (attack)">ENV A <input type="range" id="lfoEa" min="0" max="1" step="0.01"><b id="lfoEaV"></b></label>' +
        '<label title="ENV steps: how long each rings out (decay)">D <input type="range" id="lfoEd" min="0" max="1" step="0.01"><b id="lfoEdV"></b></label>';
      gl.after(box);
      const pat = lfoEd.querySelector('#lfoPat'); if (pat && pat.closest('label')) pat.closest('label').after(box);
      $e('lfoFs').addEventListener('click', () => { const q = lfoSeq(lfoSel); q.fs = !q.fs; commit(); });
      $e('lfoEa').addEventListener('input', (e) => { lfoSeq(lfoSel).ea = Math.round(0.001 * Math.pow(2000, Number(e.target.value)) * 10000) / 10000; commit(); });
      $e('lfoEd').addEventListener('input', (e) => { lfoSeq(lfoSel).ed = Math.round(0.02 * Math.pow(200, Number(e.target.value)) * 1000) / 1000; commit(); });
      // the step's SHAPE (inspector)
      const insp = lfoEd.querySelector('#lfoInsp'), g7 = document.createElement('span'); g7.className = 'grp lfo-e7s';
      g7.innerHTML = 'SHAPE <select id="lfoShape" title="On a SHAPE STEPS lane, the filter type this step sets (— = the layer\'s own)"><option value="">—</option><option value="lowpass">LP</option><option value="highpass">HP</option><option value="bandpass">BP</option><option value="notch">NOTCH</option><option value="drip">DRIP</option></select>';
      insp.append(g7);
      $e('lfoShape').addEventListener('change', (e) => { const v = e.target.value; each((s) => { if (v) s.f = v; else delete s.f; }); });
      if (!document.getElementById('lfo-e7-css')) { const cs = document.createElement('style'); cs.id = 'lfo-e7-css';
        cs.textContent = '.lfo-e7{display:inline-flex;align-items:center;gap:10px;margin-left:10px}.lfo-e7 input[type=range]{width:70px}.lfo-e7 button.on{background:var(--accent,#e2a84a);color:var(--accent-ink,#2a1c08);border-color:var(--accent,#e2a84a)}.lfo-grid .e7f{position:absolute;right:3px;top:1px;font-size:8px;letter-spacing:.06em;color:var(--accent,#e2a84a);pointer-events:none}';
        document.head.append(cs); } }"""))
# paint the lane controls and the step's shape
at("$e('lfoSlV').textContent = s0.s != null ? Math.round(s0.s * 100) + '%' : 'LFO';", JS('E7', r"""
    { const fsB = $e('lfoFs'); if (fsB) { fsB.classList.toggle('on', !!q.fs);
        const ea = q.ea > 0 ? q.ea : 0.003, ed = q.ed > 0 ? q.ed : 0.18;
        $e('lfoEa').value = Math.log(ea / 0.001) / Math.log(2000); $e('lfoEaV').textContent = ea < 0.1 ? Math.round(ea * 1000) + 'ms' : ea.toFixed(2) + 's';
        $e('lfoEd').value = Math.log(ed / 0.02) / Math.log(200); $e('lfoEdV').textContent = ed < 1 ? Math.round(ed * 1000) + 'ms' : ed.toFixed(2) + 's';
        $e('lfoShape').value = s0.f || ''; $e('lfoShape').disabled = !q.fs;
        const SH = { lowpass: 'LP', highpass: 'HP', bandpass: 'BP', notch: 'N', drip: 'D' }, cells = $e('lfoGrid').children, stp = q.steps || [];
        for (let k = 0; k < cells.length; k++) { const cl = cells[k]; let tag = cl.querySelector(':scope > .e7f'); const lab = q.fs && stp[k] && stp[k].f ? SH[stp[k].f] || '' : '';
          if (lab && !tag) { tag = document.createElement('span'); tag.className = 'e7f'; cl.append(tag); if (getComputedStyle(cl).position === 'static') cl.style.position = 'relative'; }
          if (tag) tag.textContent = lab; } } }"""))

if strip(src) != orig: sys.exit('CHECK FAILED: trial 77 without its E7 blocks differs from trial 76')
out = D / 'mosaic-formula-trial-77.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*E7*/'), 'E7 blocks; without them: identical to trial 76')
