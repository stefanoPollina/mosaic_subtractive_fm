"""Trial 79 = trial 78 + (tag S9): FILTERS IN SERIES.
DRIP gains a second filter after it: the DRIP strip's new INTO view (beside DROP and TAME) picks OFF, LP, HP, BP or NOTCH,
with its own CUT and RES, per layer. OFF (the default) is the sound as it was. Both are parameter-lockable per step
(INTO CUT, INTO RES), so a step can carve a notch pocket or roll the top off while DRIP keeps dripping: a snappy stepped
filter into a smoothed one, as planned. In 3D the pair is filtered per side.
Removing the S9 blocks gives trial 78 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-78.html').read_text(encoding='utf-8')
orig = src
TAGS = ('S9',)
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
    return JS('S9', body)

# ================= audio =================
at("dsEH: 0, dsEA: 0/*}F*/", W(", s9L1: 0, s9L2: 0, s9R1: 0, s9R2: 0"))
# after DRIP (and its SAT and DE-ESS): a state-variable filter of the chosen type, its own cutoff and resonance
at("voice.dsL = voice.dsR = voice.dsL2 = voice.dsR2 = voice.dsEH = voice.dsEA = 0; } }/*}F*/", W(
    " { const ty9 = filter.stype, m9 = ty9 === 'lowpass' ? 1 : ty9 === 'highpass' ? 2 : ty9 === 'bandpass' ? 3 : ty9 === 'notch' ? 4 : 0;"
    " if (m9) { const f9 = clamp(filter.scut > 0 ? filter.scut : 1200, 30, sr * 0.45), r9 = clamp(filter.sres == null ? 0.3 : filter.sres, 0, 0.97);"
    " const g9 = Math.tan(Math.PI * f9 / sr), k9 = 2 - 1.9 * r9, h9 = 1 / (1 + k9 * g9 + g9 * g9);"
    " const x9 = dripSt ? dripL : shaped; let hp = (x9 - (k9 + g9) * voice.s9L1 - voice.s9L2) * h9, bp = g9 * hp + voice.s9L1; voice.s9L1 = g9 * hp + bp; let lp = g9 * bp + voice.s9L2; voice.s9L2 = g9 * bp + lp;"
    " const y9 = m9 === 1 ? lp : m9 === 2 ? hp : m9 === 3 ? bp * k9 : x9 - k9 * bp; if (dripSt) dripL = y9; else shaped = y9;"
    " if (dripSt) { hp = (dripR - (k9 + g9) * voice.s9R1 - voice.s9R2) * h9; bp = g9 * hp + voice.s9R1; voice.s9R1 = g9 * hp + bp; lp = g9 * bp + voice.s9R2; voice.s9R2 = g9 * bp + lp;"
    " dripR = m9 === 1 ? lp : m9 === 2 ? hp : m9 === 3 ? bp * k9 : dripR - k9 * bp; }"
    " if (!Number.isFinite(voice.s9L1) || !Number.isFinite(voice.s9L2) || !Number.isFinite(voice.s9R1) || !Number.isFinite(voice.s9R2)) { voice.s9L1 = voice.s9L2 = voice.s9R1 = voice.s9R2 = 0; } } }"))

# ================= page =================
# saved sounds without it load with INTO off
at("unit('dsat', 0);/*}F*/", JS('S9', " { const c9 = Number(sf && sf.scut), o9 = Number(lay.filter.scut); lay.filter.scut = c9 > 0 ? Math.min(16000, Math.max(30, c9)) : (o9 >= 30 ? Math.min(16000, o9) : 1200); } unit('sres', 0.3); { const T9 = ['lowpass', 'highpass', 'bandpass', 'notch'], v9 = sf && sf.stype; lay.filter.stype = T9.includes(v9) ? v9 : (T9.includes(lay.filter.stype) ? lay.filter.stype : ''); }"))
# the INTO view: a third button beside DROP and TAME, and its row (type, CUT, RES)
at("if (window.ResizeObserver) { const ro = new ResizeObserver(place); ro.observe(pat); const sg = pat.querySelector('.segs'); if (sg) ro.observe(sg); }\n    }/*}F*/", JS('S9', r"""
    {   // INTO: a second filter after DRIP
      const into = el('div', 'group drip-into');
      addSegments(into, { path: 'layers.$.filter.stype', options: [['', 'OFF'], ['lowpass', 'LP'], ['highpass', 'HP'], ['bandpass', 'BP'], ['notch', 'NOTCH']] });
      addKnob(into, { path: 'layers.$.filter.scut', label: 'CUT', min: 30, max: 16000, log: true, def: 1200, format: (v) => (v >= 1000 ? (v / 1000).toFixed(1) + 'k' : Math.round(v)) });
      addKnob(into, { path: 'layers.$.filter.sres', label: 'RES', min: 0, max: 0.97, def: 0.3, format: (v) => Math.round(v * 100) });
      strip.append(into);
      const vw = strip.querySelector('.drip-view'), ib = el('button', '', 'INTO'); ib.type = 'button'; ib.title = 'INTO: a second filter after DRIP (LP, HP, BP or NOTCH, its own CUT and RES)';
      vw.append(ib); vw.classList.add('v3');
      const paint9 = () => { const on = window.dripView === 'into'; strip.classList.toggle('v-into', on); if (on) { strip.classList.remove('v-tame'); [...vw.children].forEach((b) => b.classList.toggle('on', b === ib)); }
        ib.classList.toggle('lit', !!getPath('layers.$.filter.stype')); };
      ib.addEventListener('click', () => { window.dripView = 'into'; ib.blur(); paint9(); });
      [...vw.children].forEach((b) => { if (b !== ib) b.addEventListener('click', () => paint9()); });
      widgets.push({ path: 'layers.$.filter.stype', paint: paint9 });
      if (!document.getElementById('drip-into-css')) { const cs = document.createElement('style'); cs.id = 'drip-into-css'; cs.textContent =
        '.drip-strip.v-into > .group:nth-child(4),.drip-strip.v-into > .drip-tame{display:none!important}.drip-strip:not(.v-into) > .drip-into{display:none!important}' +
        '.pf-drip .drip-strip .group.drip-into{display:flex;width:100%;justify-content:space-between;align-items:center}.drip-into > .segs{display:flex!important;gap:3px;padding:0!important}' +
        '.drip-into > .segs button{padding:3px 4px!important;font-size:9px;letter-spacing:0!important;min-width:0!important;width:auto!important;max-width:none!important;flex:none!important;white-space:nowrap;overflow:visible}'+
        '.pf-drip .drip-strip .group.drip-into{justify-content:flex-start!important;gap:14px}.drip-into > .knob{margin-left:auto}.drip-into > .knob ~ .knob{margin-left:0}.drip-head .segs.drip-view.v3{grid-template-columns:1fr 1fr 1fr!important}' +
        '.drip-head .drip-view.v3 button{letter-spacing:.02em!important;font-size:8.5px!important}.drip-head .drip-view button.lit:not(.on){color:var(--accent,#e2a84a)}';
        document.head.append(cs); }
    }"""))
# INTO CUT and RES can be locked per step
at("if (tag) tag.textContent = lab; } } }/*}F*/", JS('S9', r"""
    { const pk9 = $e('lfoPlK'); if (pk9 && window.__plDefs && !pk9.querySelector('option[value="scut"]')) {
        if (!window.__plDefs.find((d) => d[0] === 'scut')) window.__plDefs.push(['scut', 'INTO CUT', 30, 16000, 1], ['sres', 'INTO RES', 0, 0.97]);
        ['scut', 'sres'].forEach((k) => { const d = window.__plDefs.find((x) => x[0] === k), o = document.createElement('option'); o.value = k; o.textContent = d[1]; pk9.append(o); }); } }"""))

if strip(src) != orig: sys.exit('CHECK FAILED: trial 79 without its S9 blocks differs from trial 78')
out = D / 'mosaic-formula-trial-79.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*S9*/'), 'S9 blocks; without them: identical to trial 78')
