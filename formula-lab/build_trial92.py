"""Trial 92 = trial 91 + (tag SD): LANES becomes the place to shape the didj: its sound controls sit beside the lanes, so
there is no swapping back to SETUP to tweak the body or the player while the lanes play.
- A SOUND column on the right of LANES (in place of PERFORM there): the gesture (BLOW .. CASCADE), TRACT, and the dials by
  family: MACROS, BREATH (force, air, overblow, vibrato), MOUTH (vowel, tongue, glottis, cheek), VOICE (growl, tension,
  flare, glue), FEEL (humanize, gate mouth, gate feel), BODY (octave, material, decay, position). Each is the same setting as
  on SETUP (move one, the other follows).
- The lanes are a little more compact to make room.
Removing the SD blocks gives trial 91 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-91.html').read_text(encoding='utf-8')
orig = src
TAG = 'SD'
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
      { // trial 92: the SOUND column beside the lanes (the same settings as SETUP), in place of PERFORM on this page
        const v = main.parentElement, perf = v && v.children[1]; if (perf) perf.style.display = 'none';
        v.classList.add('re-v-lanes2');
        const [sc] = panel('re-lsound', 'SOUND', 'The didj\'s sound, beside its lanes: every dial is the same setting as on SETUP.');
        const sub2 = (t) => el('div', 're-sub', t);
        const g = row('re-row'); segs(g, 'elementsLab.excite', [['blow', 'BLOW'], ['swell', 'SWELL'], ['sigh', 'SIGH'], ['pulse', 'PULSE'], ['cascade', 'CASCADE']], 're-even'); sc.append(sub2('GESTURE'), g);
        const t = row('re-row'); addSwitch(t, { path: 'elementsLab.tract', label: 'TRACT' }); addSwitch(t, { path: 'elementsLab.duo', label: 'DUO' }); sc.append(t);
        const fam = (name, keys) => { sc.append(sub2(name)); dials(sc, keys, keys.length > 4 ? 6 : 4); };
        fam('MACROS', ['mPulse', 'mFeel', 'mChamber', 'mBreath', 'mVoice', 'mSpace']);
        fam('BREATH', ['force', 'air', 'overblow', 'vibrato']);
        fam('MOUTH', ['vowel', 'tongue', 'glottis', 'cheek']);
        fam('VOICE', ['growl', 'tension', 'flare', 'glue']);
        sc.append(sub2('FEEL')); { const f = dials(sc, ['pgMouth', 'pgFeel'], 4); const hk = addKnob(f, { path: 'elementsLab.human', label: 'HUMANIZE', min: 0, max: 1, def: 0.4, format: (x) => Math.round(x * 100) + '%' }); if (hk) { hk.title = 'PHRASE: each syllable a little off the grid in time and loudness.'; f.prepend(hk); } }
        fam('BODY', ['octave', 'material', 'decay', 'position']);
        v.append(sc);
      }
"""
at("      widgets.push({ path: 'lfo', paint: () => { if (view === 'lanes') paintL(); } });", B(JS), cut=0)
at(".re-dials{display:grid;", B(".re-view.on.re-v-lanes2{grid-template-columns:minmax(0,1fr) 400px}"
   ".page-elements .re-lsound{gap:2px!important;align-self:start}.re-lsound .re-sub{margin:4px 0 1px;padding-top:4px}"
   ".re-lsound .re-dials{gap:2px 4px}.re-lsound .segs button{padding:0 4px!important;min-width:0!important;font-size:9px}"
   ".page-elements .re-v-lanes2 .re-lanes-top{flex-direction:row;align-items:center;gap:12px}.re-v-lanes2 .re-lanes-top .re-lquick{flex:1}.re-v-lanes2 .re-lane>h3{margin:0}.re-v-lanes2 .re-lcells{height:38px}.re-v-lanes2 .re-lrng{width:56px}"), cut=0)

if strip(src) != orig: sys.exit('CHECK FAILED: trial 92 without its SD blocks differs from trial 91')
out = D / 'mosaic-formula-trial-92.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'SD blocks; without them: identical to trial 91')
