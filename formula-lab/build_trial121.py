"""Trial 121 = trial 120 + (tag O6): every Mosaic page in ORB FX.
- ORB FX showed four tabs (ORB, FX, MOD, PRESET); Mosaic's pages (PLAY, SEQ, WAVE, FORMULA, RESONANT, MACRO, REC ...) were hidden. They are
  all back, after ORB FX's four, as in Mosaic.
- The sound you edit there is the sound you hear: while a Mosaic page is open the corners' sound morph waits, and with whole presets in
  the corners the edits go into the leading corner's sound (EDITING CORNER n shows which, in the tab bar). Leaving the page, the morph
  carries on with the edited corner.
- A preset loaded from the header while + MOSAIC plays over a loop keeps + MOSAIC, the loop and its tempo; the loop and the preset's
  sequence (its macro lanes with it) restart together on the next downbeat.
Removing the O6 blocks gives trial 120 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-120.html').read_text(encoding='utf-8')
orig = src
TAG = 'O6'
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
# the sound morph waits while a Mosaic page is open
at("function soundMorph(gn) {", B(" if (window.__ofxSoundHold) return;"))
CSS = r"""
.ofx-sedit { align-self: center; margin-left: 10px; font-size: 9px; letter-spacing: .14em; padding: 3px 8px; border-radius: 3px; color: #111; background: var(--c, #e2a84a); white-space: nowrap; }
"""
at('/*F{*//*PC*/\n.page-orb .orb-pc-slot', B(CSS), cut=0)
JS = r"""
      // ===== trial 121: every Mosaic page in ORB FX; edits on them go into the leading corner's sound
      setTimeout(() => { const tabs = document.querySelector('nav.tabs'); if (!tabs) return; [...tabs.querySelectorAll('button[data-page]')].forEach((b) => b.classList.remove('ofx-hide'));
        const lf = tabs.querySelector('button[data-page="lfo"]'); if (lf) { const mn = lf.querySelector('.tab-main'), sb = lf.querySelector('.tab-sub'); if (mn) mn.textContent = 'LFO'; if (sb) sb.textContent = 'Sequencer'; } }, 40);   // two MOD tabs otherwise (Mosaic's matrix)
      const SOUND_SKIP = ['fx', 'orb', 'ofx', 'ofxSound', 'ofxSeq', 'ofxOver'];
      const sTag = el('span', 'ofx-sedit', ''); sTag.style.display = 'none';
      setTimeout(() => { const tabs = document.querySelector('nav.tabs'); if (tabs) tabs.append(sTag); }, 50);
      let sEditK = -1, sEditJ = '', sOn = false, sLastSave = 0;
      const soundJ = () => { const o = {}; Object.keys(state).forEach((k) => { if (!SOUND_SKIP.includes(k)) o[k] = state[k]; }); return JSON.stringify(o); };

      // a preset loaded from the header while + MOSAIC plays over a loop: + MOSAIC, the loop, its tempo and SEQ 4's patterns stay, and the
      // loop and the new preset's sequence restart together on the next downbeat
      let keep2 = null;
      setInterval(() => { try { const P = PC(); if (P && P.engine === 'x' && P.slots.some(Boolean)) keep2 = { over: !!state.ofxOver, seqs: state.ofxSeq, src: X().src, bpm: X().bpm, playing: !!playing }; } catch (e) { /* not ready */ } }, 250);
      { const kc0 = keepCorners; keepCorners = function () { const k2 = keep2, had = state.orb && state.orb.pc && state.orb.pc.engine === 'x' && state.orb.pc.slots.some(Boolean); kc0();
          if (had || !k2 || !k2.over) return;
          state.ofxOver = true; if (k2.seqs) state.ofxSeq = cp(k2.seqs); const x = X(); x.src = k2.src; x.bpm = k2.bpm; if (state.seq) state.seq.bpm = k2.bpm;
          if (k2.playing) setTimeout(() => { try { sequencer.stop(); } catch (e) { /* none */ } play(); }, 60); }; }
      setInterval(() => { try {
        const pg = [...document.querySelectorAll('.page.on, [data-page].page.on')].map((p) => p.dataset.page).find(Boolean) || '';
        const mosaicPage = !!pg && !['orb', 'fx', 'bank'].includes(pg);
        if (mosaicPage && !sOn) { sOn = true; window.__ofxSoundHold = true; const snd = SND(); sEditK = (X().src === 'mosaic' || state.ofxOver) && sLead >= 0 && snd[sLead] ? sLead : -1;
          if (sEditK >= 0) { sEditJ = soundJ(); sTag.textContent = 'EDITING CORNER ' + (sEditK + 1) + ' · ' + (PC().names[sEditK] || ''); sTag.style.setProperty('--c', COLp[sEditK]); sTag.style.display = ''; } }
        else if (!mosaicPage && sOn) { sOn = false; window.__ofxSoundHold = false; sTag.style.display = 'none'; if (sEditK >= 0) { sEditK = -1; soundNow(); } }
        if (sOn && sEditK >= 0 && performance.now() - sLastSave > 450) { sLastSave = performance.now(); const j = soundJ(); if (j !== sEditJ) { sEditJ = j; const sn = SND().slice(), t = JSON.parse(j); sn[sEditK] = t; state.ofxSound = sn; } }
      } catch (e) { console.error('ORB FX sound edit:', e); } }, 250);
"""
at("      window.__ofx = { X, play, stop,", B(JS), cut=0)
if strip(src) != orig: sys.exit('CHECK FAILED: trial 121 without its O6 blocks differs from trial 120')
(D / 'mosaic-formula-trial-121.html').write_text(src, encoding='utf-8'); print('wrote trial 121', len(src))
