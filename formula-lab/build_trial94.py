"""Trial 94 = trial 93 + (tag PO): the phrase in one move. The PHRASE menu is the switch: its first entry is OFF; choosing
a phrase turns the phrase on (it did before, except for the phrase the menu already showed, which needed the separate
switch); choosing OFF turns it off; CUSTOM plays the text in the line. The separate PHRASE switch is hidden.
Easier for someone new to Resonant Elements:
- Choosing an instrument (SETUP's menu) while Elements is off turns Elements on: picking it means wanting to hear it.
  So do choosing a phrase and the lanes' GATE / DRIFT / SWELL.
- The RHYTHM tab reads PHRASE when a breath instrument is chosen (that is what it holds for them).
- A guide line at the top of that page says what to do next: turn Elements on, pick a breath instrument for phrases, choose a
  phrase, or hold a key; each with its button where there is one.
Removing the PO blocks gives trial 93 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-93.html').read_text(encoding='utf-8')
orig = src
TAG = 'PO'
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
    { // trial 94: the menu is the switch (OFF / a phrase / CUSTOM); the PHRASE switch hidden
      const sw = mr0.firstElementChild; if (sw && sw !== mSel) sw.style.display = 'none';
      mSel.title = 'Choose a phrase to play it on every note (OFF: no phrase). CUSTOM plays the text in the line below.';
      mSel.addEventListener('change', () => { if (mSel.value === '__off') put({ mouth: false }); else if (mSel.value === 'Custom') put({ mouth: true }); });
      widgets.push({ path: 'elementsLab', paint: () => Promise.resolve().then(() => { const L = L0(); if (!E.isBreath(L.inst)) return;
        if (!mSel.querySelector('option[value="__off"]')) { const o = el('option', '', 'OFF · CHOOSE A PHRASE'); o.value = '__off'; mSel.prepend(o); }
        if (!L.mouth) mSel.value = '__off'; }) });   // after the menu's own paint, in the same frame
    }
"""
at("    const mIn = el('input', 're-mtext'); mIn.type = 'text'; mIn.spellcheck = false; mIn.setAttribute('aria-label', 'Phrase');\n", B(JS), cut=0)

JS2 = r"""    { // trial 94: a guide for someone new, Elements switched on by choosing what to play, the tab named for what it holds
      const on1 = () => { if (!L0().on) put({ on: true }); };
      const isel = ins.querySelector('select'); if (isel) isel.addEventListener('change', on1);
      mSel.addEventListener('change', () => { if (mSel.value !== '__off') on1(); });
      const rv = views.rhythm, rm = rv && rv.querySelector('.re-main');
      [...((rm && rm.querySelectorAll('.re-lquick button')) || [])].forEach((b) => { if (b.textContent.trim() !== 'CLEAR') b.addEventListener('click', on1); });
      const guide = el('div', 're-guide'); const gt = el('span', ''); const gb = btn('', ''); guide.append(gt, gb); if (rm) rm.prepend(guide);
      let act = null; gb.addEventListener('click', () => { if (act) act(); });
      const rB = [...viewBar.querySelectorAll('button')].find((b) => b.textContent.trim() === 'RHYTHM');
      widgets.push({ path: 'elementsLab', paint: () => { const L = L0(), br = E.isBreath(L.inst);
        if (rB) rB.textContent = br ? 'PHRASE' : 'RHYTHM';
        let t = '', b = '';
        if (!L.on) { t = 'Resonant Elements is off: switch it on to hear it.'; b = 'SWITCH ON'; act = () => put({ on: true }); }
        else if (!br && !L.rhythm) { t = 'Phrases are for the breath instruments (didgeridoo, flutes, conch). For this one: RHYTHM, or the lanes below.'; b = 'DIDGERIDOO'; act = () => put({ inst: 'didgeridoo', excite: 'blow' }); }
        else if (br && !L.mouth) { t = 'Choose a phrase in the menu below (or leave it OFF and just play), then hold a key.'; b = ''; act = null; }
        else { t = 'Hold a key: it plays at the SEQ tempo. Shape it with the lanes below and the SOUND dials on the right.'; b = ''; act = null; }
        gt.textContent = t; gb.textContent = b; gb.style.display = b ? '' : 'none'; } });
    }
"""
at("    showView(view);\n    return pageNode;\n  }", B(JS2), cut=0)
at(".re-dials{display:grid;", B(".re-guide{display:flex;align-items:center;gap:12px;padding:8px 12px;border:1px solid rgba(226,166,74,.35);border-radius:8px;background:rgba(226,166,74,.06);font-size:12px}.re-guide button{margin-left:auto}"), cut=0)

if strip(src) != orig: sys.exit('CHECK FAILED: trial 94 without its PO blocks differs from trial 93')
out = D / 'mosaic-formula-trial-94.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'PO blocks; without them: identical to trial 93')
