"""Trial 78 = trial 77 + (tag P8): PARAMETER LOCKS.
Any step of any lane can lock filter and DRIP values for its layers (the step's LAYER: A, B or both): CUT, RES, DRIVE, ENV,
VOWEL, COMB, PING, SWEEP, FALL, BUBBLE, WOBBLE, CHIRP, WIDTH, DENSITY, SIZE, EDGE, DE-ESS, FREQ, SAT. When the step plays,
its layers take those values; the lane's next step without locks gives them back. Locks sit on top of a SHAPE lane's type.
Set in the step inspector: LOCK, pick the control, move the value (it goes into every selected step); x clears them.
A small dot marks a locked step in the grid.
Removing the P8 blocks gives trial 77 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-77.html').read_text(encoding='utf-8')
orig = src
TAGS = ('P8',)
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
    return JS('P8', body)

# ================= audio =================
# at each step start: a step with locks takes its layers over; the lane's next step without locks gives them back
at("for (let li = 0; li < 2; li++) if ((tg & (1 << li)) && this.fsO[li] !== ty) { this.fsO[li] = ty; this.lyDirty = true; } }/*}F*/", W(
    " { if (!this.plO) { this.plO = [null, null]; this.plSeen = [null, null]; } const ly8 = st.l, tg8 = !ly8 || ly8 === 'AB' ? 3 : ly8 === 'A' ? 1 : 2, has8 = this.sOk[g] && st.pl && typeof st.pl === 'object';"
    " for (let li = 0; li < 2; li++) { if (!(tg8 & (1 << li))) continue; const cur = this.plO[li];"
    " if (has8) { if (!cur || cur.g !== g || cur.pl !== st.pl) { this.plO[li] = { g, pl: st.pl }; this.lyDirty = true; this.plDirty = true; } }"
    " else if (cur && cur.g === g) { this.plO[li] = null; this.lyDirty = true; this.plDirty = true; } } }"))
# after the SHAPE rebuild: lay each layer's locks over it (again whenever the rebuild made a new layer object)
at("this.lyO[li] = o && L0 && L0.filter && o !== L0.filter.type ? Object.assign({}, L0, { filter: Object.assign({}, L0.filter, { type: o }) }) : null; } }/*}F*/", W(
    " if (this.plO && this.lyO) { for (let li = 0; li < 2; li++) { const pl = this.plO[li];"
    " if (!pl) { this.plSeen[li] = this.lyO[li]; continue; } if (!this.plDirty && this.plSeen[li] === this.lyO[li] && this.lyO[li]) continue;"
    " const L0 = li ? state.layers.B : state.layers.A; if (!L0 || !L0.filter) continue; const baseL = this.lyO[li] || L0, nf = Object.assign({}, baseL.filter);"
    " for (const k in pl.pl) { const v = pl.pl[k]; if (typeof v === 'number' && Number.isFinite(v)) nf[k] = v; }"
    " this.lyO[li] = Object.assign({}, baseL, { filter: nf }); this.plSeen[li] = this.lyO[li]; } this.plDirty = false; }"))

# ================= page =================
at("$e('lfoShape').addEventListener('change', (e) => { const v = e.target.value; each((s) => { if (v) s.f = v; else delete s.f; }); });", JS('P8', r"""
      { const PL = [['cutoff', 'CUT', 20, 18000, 1], ['res', 'RES', 0, 1], ['drive', 'DRIVE', 0, 1], ['env', 'ENV', -1, 1], ['vowel', 'VOWEL', 0, 1], ['comb', 'COMB', 0, 1],
          ['ping', 'PING', 0, 1], ['sweep', 'SWEEP', -4, 4], ['fall', 'FALL', 0.02, 0.45], ['bubble', 'BUBBLE', 0, 1], ['fm', 'WOBBLE', 0, 1], ['chirp', 'CHIRP', 0, 1],
          ['dwidth', 'WIDTH', 0, 1], ['density', 'DENSITY', 0, 1], ['dsize', 'SIZE', 0, 1], ['dguard', 'EDGE', 0, 1], ['deess', 'DE-ESS', 0, 1], ['deessF', 'FREQ', 0, 1], ['dsat', 'SAT', 0, 1]];
        window.__plDefs = PL;
        const g8 = document.createElement('span'); g8.className = 'grp lfo-p8';
        g8.innerHTML = 'LOCK <select id="lfoPlK" title="PARAMETER LOCK: the control this step locks for its layers">' + PL.map(([k, l]) => '<option value="' + k + '">' + l + '</option>').join('') + '</select>' +
          '<input type="range" id="lfoPlV" min="0" max="1" step="0.001" title="The locked value: moving it locks every selected step"><b id="lfoPlVV"></b>' +
          '<button type="button" id="lfoPlX" title="Clear every lock on the selected steps">×</button>';
        lfoEd.querySelector('#lfoInsp').append(g8);
        const def = (k) => PL.find((d) => d[0] === k) || PL[0];
        const toV = (k, t) => { const d = def(k); return d[4] ? d[2] * Math.pow(d[3] / d[2], t) : d[2] + (d[3] - d[2]) * t; };
        $e('lfoPlV').addEventListener('input', (e) => { const k = $e('lfoPlK').value, v = Math.round(toV(k, Number(e.target.value)) * 10000) / 10000; each((s) => { s.pl = Object.assign({}, s.pl || {}, { [k]: v }); }); });
        $e('lfoPlK').addEventListener('change', () => { lfoEdKey = ''; lfoPaintEditor(); });
        $e('lfoPlX').addEventListener('click', () => each((s) => { delete s.pl; }));
        if (!document.getElementById('lfo-p8-css')) { const cs = document.createElement('style'); cs.id = 'lfo-p8-css';
          cs.textContent = '.lfo-p8 input[type=range]{width:90px}.lfo-p8 b{min-width:46px;display:inline-block}.lfo-p8 b.lk{color:var(--accent,#e2a84a)}.lfo-grid .p8d{position:absolute;left:3px;bottom:2px;width:5px;height:5px;border-radius:50%;background:var(--accent,#e2a84a);pointer-events:none}';
          document.head.append(cs); } }"""))
at("if (tag) tag.textContent = lab; } } }/*}F*/", JS('P8', r"""
    { const pk = $e('lfoPlK'); if (pk && window.__plDefs) { const k = pk.value, d = window.__plDefs.find((x) => x[0] === k), L = state.layers[editLayer] || state.layers.A;
        const locked = s0.pl && typeof s0.pl[k] === 'number', v = locked ? s0.pl[k] : Number((L.filter || {})[k] ?? (d[2] + d[3]) / 2);
        const t = d[4] ? Math.log(Math.max(d[2], v) / d[2]) / Math.log(d[3] / d[2]) : (v - d[2]) / (d[3] - d[2]);
        $e('lfoPlV').value = Math.max(0, Math.min(1, t)); const vv = $e('lfoPlVV'); vv.classList.toggle('lk', locked);
        vv.textContent = (k === 'cutoff' ? (v >= 1000 ? (v / 1000).toFixed(1) + 'k' : Math.round(v)) : k === 'fall' ? Math.round(v * 1000) + 'ms' : (Math.abs(v) < 10 ? v.toFixed(2) : Math.round(v))) + (locked ? '' : ' ·');
        vv.title = locked ? 'Locked on this step' : 'Not locked: the layer\'s own value';
        const cells = $e('lfoGrid').children, stp = q.steps || [];
        for (let k2 = 0; k2 < cells.length; k2++) { const cl = cells[k2]; let dot = cl.querySelector(':scope > .p8d'); const on = !!(stp[k2] && stp[k2].pl && Object.keys(stp[k2].pl).length);
          if (on && !dot) { dot = document.createElement('i'); dot.className = 'p8d'; cl.append(dot); if (getComputedStyle(cl).position === 'static') cl.style.position = 'relative'; }
          if (dot) dot.style.display = on ? '' : 'none'; } } }"""))

if strip(src) != orig: sys.exit('CHECK FAILED: trial 78 without its P8 blocks differs from trial 77')
out = D / 'mosaic-formula-trial-78.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*P8*/'), 'P8 blocks; without them: identical to trial 77')
