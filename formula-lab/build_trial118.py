"""Trial 118 = trial 117 + (tag O3): more hands on the ORB (the owner's modules 1-4, where they work).
- Right-drag or Alt-drag on the pad turns the field from where it is (ROTATE across, TILT up and down, held to +-85).
- Two fingers on a touch screen: pinch for SIZE, twist for ROTATE, both moving up or down for TILT; the first finger keeps the point.
- STAB (pad header): hold it and the nearest corner takes over (FOCUS to full); let go and FOCUS comes back. Keys 1-4: hold one and the
  point jumps to that corner; let go and it goes back (Space stays the sequencer's).
- Double-click near a corner: the point latches there (FREEZE lights; FREEZE again lets it go).
- EXPORT / IMPORT beside + SAVE: your saved corner banks to a file and back (merged with what is there).
- CAPTURE with MOSAIC SOUND as the source stores the whole patch you hear (sound and FX) in the corner; with a loop, FX only.
- RANDOM in the corner picker: a random real preset from the category (WHOLE PRESET; KEEP holds LAYERS / WT / FORMULA / ELEMENTS / FX from the
  patch you have), or FX rolled within safe limits (FX ONLY). RANDOM ALL 4 in the CORNERS header.
- MUTATE (picker) / MUTATE 4 (CORNERS header): the patch you have now with each continuous setting nudged up to +-15% (KEEP holds parts;
  with a loop, FX only); tempo, notes, octaves, voices, levels and switches stay.
- The rig controls the owner's add-ons look for, as real controls (MORPH panel): FULL MORPH (MOSAIC SOUND on/off), M1-M4 (the whole patch into a
  corner), CLEAR (the corners' whole patches go), EXPORT 4-RIG / IMPORT 4-RIG (also reads the add-on's own 4-RIG files); KEEP carries the
  add-ons' LOCK class names (orb-ho-lock-LYR / WT / FRM / ELM / FX).
- VELO (pad header): faster moves, more CHAOS and FOCUS. STEP 4 with its rate (1 BAR to 1/16, RND 1/8) on the loop's clock. LANE REC / LANE PLAY:
  your moves on the pad with their timing (16 s), looped. SEQ 4 with S1-S4: a pattern per corner, switched as the point crosses quarters.
  Hotkeys: Shift+1-4 = M1-M4, Shift+F = FULL MORPH, Shift+G = SPRING (F and G play notes).
- + MOSAIC (beside the loop): Mosaic's patterns overdubbed on the loop, started on the same downbeat at the loop's tempo, both through the
  corners (the corners' whole presets, LEAD and SEQ 4 drive what Mosaic plays).
- MIDI: DAW mode: CC1 = X, CC2 / CC11 = Y, CC14 = FOCUS, notes 36-39 (C1-D#1) snap the point to corners 1-4 (FREEZE lights),
  40 (E1) STAB while held, 41 (F1) SPRING on / off, 42 (F#1) STEP 4 on / off.
- SCULPT (pad header, shown when an Elements sound is on): dragging on the pad shapes Resonant Elements as it plays: across, strike
  position and material (soft centre to hard rim); up and down, decay and water. Written 15 times a second at most.
Removing the O3 blocks gives trial 117 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-117.html').read_text(encoding='utf-8')
orig = src
TAG = 'O3'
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

CSS = r"""
.ofx-ho .ofx-hrow > button.ofx-xp { flex: 0 0 auto; padding: 5px 7px; font-size: 9px; }
.ofx-pick .ofx-krow { align-items: center; gap: 4px; } .ofx-pick .ofx-krow > button { font-size: 9px; padding: 4px 4px; letter-spacing: .06em; }
.ofx-pick .ofx-krow > .ofx-lab { flex: 0 0 auto; }
.page-orb .ofx-rig { display: flex; gap: 4px; margin-top: 5px; flex-wrap: nowrap; }
.page-orb .ofx-rig > button { flex: 1; font-size: 9px; letter-spacing: .08em; padding: 4px 4px; min-width: 0; }
.ofx-share i { height: 18px !important; }
.ofx-src .ofx-over { flex: 0 0 auto; font-size: 9px; padding: 4px 7px; letter-spacing: .08em; }
.ofx-col .ofx-corner { grid-template-columns: 18px minmax(0, 1fr) auto !important; gap: 6px !important; padding: 3px 0 !important; }
.ofx-col .ofx-corner .ofx-cn { font-size: 12px; } .ofx-col .ofx-corner .ofx-cn small { display: none; }
.ofx-col .ofx-corner .ofx-cbtns { grid-column: 3 !important; grid-row: 1; }
.ofx-col .ofx-corner .ofx-cbtns button { flex: 0 0 auto !important; font-size: 9px !important; padding: 2px 6px !important; }
.ofx-col .ofx-corner .ofx-pickb { padding: 4px 6px; }
.ofx-rall { font-size: 9px !important; padding: 3px 8px !important; height: 22px; }
.ofx-stab.on, .ofx-sculpt.on { background: var(--amber, #e2a84a); color: #111; border-color: var(--amber, #e2a84a); }
"""
at('/*F{*//*PC*/\n.page-orb .orb-pc-slot', B(CSS), cut=0)

JS = r"""
      // ===== trial 118: twist and pinch, STAB and corner keys, corner latch, bank files, SCULPT
      const padE = pageNode.querySelector('.orb-pad'), padWrap = padE && padE.parentElement;
      const relP = (e) => { const r = padE.getBoundingClientRect(); return [Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)), Math.max(0, Math.min(1, (e.clientY - r.top) / r.height))]; };
      let tw = null; const touches = new Map(); let pinch = null, sculptOn = false, sculptT = 0, keyCorner = -1, stabF = null;
      if (padE && padWrap) {
        padE.addEventListener('contextmenu', (e) => e.preventDefault());
        padWrap.addEventListener('pointerdown', (e) => { if (!padE.contains(e.target)) return;
          if (e.pointerType === 'touch') { touches.set(e.pointerId, [e.clientX, e.clientY]);
            if (touches.size === 2) { const [a, b] = [...touches.values()]; pinch = { d: Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, a: Math.atan2(b[1] - a[1], b[0] - a[0]), m: (a[1] + b[1]) / 2, s: +state.orb.size || 1, r: +state.orb.rot || 0, t: +state.orb.tilt || 0, id: e.pointerId };
              e.stopImmediatePropagation(); e.preventDefault(); return; } }
          if (e.button === 2 || e.altKey) { tw = { x: e.clientX, y: e.clientY, r: +state.orb.rot || 0, t: +state.orb.tilt || 0 }; e.stopImmediatePropagation(); e.preventDefault(); } }, true);
        padWrap.addEventListener('pointermove', (e) => {
          if (e.pointerType === 'touch' && touches.has(e.pointerId)) { touches.set(e.pointerId, [e.clientX, e.clientY]);
            if (pinch && touches.size >= 2) { const [a, b] = [...touches.values()]; const d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, an = Math.atan2(b[1] - a[1], b[0] - a[0]), m = (a[1] + b[1]) / 2;
              orbSet({ size: +Math.max(0.05, Math.min(1, pinch.s * d / pinch.d)).toFixed(3), rot: Math.round(pinch.r + (an - pinch.a) * 180 / Math.PI), tilt: Math.max(-85, Math.min(85, Math.round(pinch.t + (m - pinch.m) * 0.6))) });
              if (e.pointerId === pinch.id) { e.stopImmediatePropagation(); return; } } }
          if (tw) { orbSet({ rot: Math.round(tw.r + (e.clientX - tw.x) * 0.8), tilt: Math.max(-85, Math.min(85, Math.round(tw.t + (e.clientY - tw.y) * 0.6))) }); e.stopImmediatePropagation(); return; }
          if (sculptOn && (e.buttons & 1) && padE.contains(e.target)) { const now = performance.now(); if (now - sculptT > 66) { sculptT = now; const [x, y] = relP(e); const L = state.elementsLab;
              if (L && L.on) { Object.assign(L, { position: +x.toFixed(3), material: +(0.2 + x * 0.75).toFixed(3), decay: +(0.2 + (1 - y) * 0.75).toFixed(3), water: +(y * 0.8).toFixed(3) }); schedule(); } } } }, true);
        const twEnd = (e) => { if (e && e.pointerType === 'touch') { touches.delete(e.pointerId); if (touches.size < 2) pinch = null; } if (tw) { tw = null; if (e) e.stopImmediatePropagation(); } };
        window.addEventListener('pointerup', twEnd, true); window.addEventListener('pointercancel', twEnd, true);
        // double-click near a corner: latch there
        padE.addEventListener('dblclick', (e) => { const [x, y] = relP(e), cx = x < 0.5 ? 0 : 1, cy = y < 0.5 ? 0 : 1; if (Math.hypot(x - cx, y - cy) > 0.3) return;
          const o = state.orb; if (!frz) frz = { orbit: !!o.orbit, x: o.x, y: o.y }; orbSet({ orbit: false, x: cx, y: cy }); bFz.classList.add('on'); schedule(); paintAll(); });
      }
      // keys 1-4: the point to that corner while held; STAB: the nearest corner takes over while held
      { const op = window.__ofxPoint; window.__ofxPoint = (t, p) => { op(t, p); if (keyCorner >= 0) { p[0] = CORN[keyCorner][0]; p[1] = CORN[keyCorner][1]; } }; }
      const typing = () => { const a = document.activeElement; return a && (a.tagName === 'INPUT' || a.tagName === 'SELECT' || a.tagName === 'TEXTAREA' || a.isContentEditable); };
      window.addEventListener('keydown', (e) => { if (e.repeat || typing() || e.metaKey || e.ctrlKey || e.altKey || e.shiftKey) return; const k = '1234'.indexOf(e.key); if (k < 0) return; keyCorner = k; e.preventDefault(); e.stopPropagation(); }, true);
      window.addEventListener('keyup', (e) => { const k = '1234'.indexOf(e.key); if (k >= 0 && k === keyCorner) { keyCorner = -1; e.stopPropagation(); } }, true);
      window.addEventListener('blur', () => { keyCorner = -1; });
      const padHead = pageNode.querySelector('.orb-pad-panel > h3') || (padE && padE.parentElement && padE.parentElement.querySelector('h3'));
      const stab = btn('orb-small ofx-stab', 'STAB', 'Hold: the nearest corner takes over (FOCUS to full); let go and it comes back. Keys 1-4 jump to a corner while held.');
      const stabOn = () => { if (stabF !== null) return; stabF = +state.orb.focus; orbSet({ focus: 1 }); stab.classList.add('on'); };
      const stabOff = () => { if (stabF === null) return; orbSet({ focus: stabF }); stabF = null; stab.classList.remove('on'); };
      stab.addEventListener('pointerdown', (e) => { e.preventDefault(); stabOn(); }); window.addEventListener('pointerup', stabOff); window.addEventListener('pointercancel', stabOff);
      const sculpt = btn('orb-small ofx-sculpt', 'SCULPT', 'Drag on the pad to shape Resonant Elements as it plays: across, position and material; up and down, decay and water.');
      sculpt.addEventListener('click', () => { sculptOn = !sculptOn; sculpt.classList.toggle('on', sculptOn); });
      if (padHead) { const first = [...padHead.querySelectorAll('button')].find((b) => b.textContent.trim() === 'DRAW ON PAD'); if (first) { first.before(stab); first.before(sculpt); } else padHead.append(stab, sculpt); }
      widgets.push({ path: 'elementsLab', paint: () => { if (!window.MOSAIC_OFX) return; const on = !!(state.elementsLab && state.elementsLab.on); sculpt.style.display = on ? '' : 'none'; if (!on && sculptOn) { sculptOn = false; sculpt.classList.remove('on'); } } });
      // bank files
      const bEx = btn('ofx-xp', 'EXPORT', 'Your saved corner banks to a file.'), bIm = btn('ofx-xp', 'IMPORT', 'Corner banks from a file (added to yours).'), bFile = document.createElement('input');
      bFile.type = 'file'; bFile.accept = '.json,application/json'; bFile.style.display = 'none';
      bEx.addEventListener('click', () => { const u = hoUser(); if (!Object.keys(u).length) { tellSrc('NO SAVED BANKS YET'); return; } const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify({ orbFxBanks: 1, banks: u }, null, 1)], { type: 'application/json' })); a.download = 'orb-fx-banks.json'; document.body.append(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1500); });
      bIm.addEventListener('click', () => bFile.click());
      bFile.addEventListener('change', async () => { const f = bFile.files[0]; bFile.value = ''; if (!f) return; try { const d = JSON.parse(await f.text()), add = d && d.banks ? d.banks : d; let n = 0; const u = hoUser();
          Object.keys(add || {}).forEach((k) => { const b = add[k]; if (b && Array.isArray(b.slots) && Array.isArray(b.names)) { u[k] = b; n++; } }); localStorage.setItem(HO_KEY, JSON.stringify(u)); fillBk(); tellSrc(n ? 'IMPORTED ' + n + ' BANK' + (n > 1 ? 'S' : '') : 'NO BANKS IN THAT FILE'); } catch (e) { tellSrc('COULD NOT READ THAT FILE'); } });
      h2.append(bEx, bIm, bFile);
      // the rig controls the owner's add-ons look for: FULL MORPH, M1-M4, CLEAR, EXPORT 4-RIG, IMPORT 4-RIG (MORPH panel), and the LOCK classes on KEEP
      const morP = col.querySelector('.orb-morph');
      const rg1 = el('div', 'orb-row ofx-rig'), rg2 = el('div', 'orb-row ofx-rig');
      const fm = btn('switch', 'FULL MORPH', 'Morph whole patches: the corners\' sounds and FX (MOSAIC SOUND as the source). Off: back to the loop.');
      let fmPrev = 'dub'; fm.addEventListener('click', () => { const o = X(); if (o.src !== 'mosaic') { fmPrev = o.src; o.src = 'mosaic'; } else o.src = fmPrev === 'mosaic' ? 'dub' : fmPrev; if (playing) play(); else { force = true; soundNow(); schedule(); paintAll(); } });
      rg1.append(fm);
      const mBtns = [0, 1, 2, 3].map((k) => { const b3 = btn('switch', 'M' + (k + 1), 'Capture the whole patch you hear now (sound and FX) into corner ' + (k + 1) + '.');
        b3.addEventListener('click', () => { const t = cp(state); ['fx', 'orb', 'ofx', 'ofxSound'].forEach((z) => { delete t[z]; }); const P = PC(), sl = P.slots.slice(), na = P.names.slice(), sn = SND().slice();
          sl[k] = cp(state.fx); sn[k] = t; na[k] = 'M' + (k + 1) + ' · ' + (state.name || 'WHOLE'); P.slots = sl; P.names = na; state.ofxSound = sn; force = true; soundNow(); schedule(); paintAll(); });
        rg1.append(b3); return b3; });
      const clr = btn('switch', 'CLEAR', 'The corners\' whole patches go (their FX stay); FULL MORPH off.');
      clr.addEventListener('click', () => { state.ofxSound = [null, null, null, null]; const o = X(); if (o.src === 'mosaic') o.src = fmPrev === 'mosaic' ? 'dub' : fmPrev; if (playing) play(); else { force = true; schedule(); paintAll(); } });
      const ex4 = btn('switch', 'EXPORT 4-RIG', 'The four corners (sounds, FX, names), the ORB and ORB FX\'s settings to one file.'), im4 = btn('switch', 'IMPORT 4-RIG', 'Four corners from a 4-RIG file.'), f4 = document.createElement('input');
      f4.type = 'file'; f4.accept = '.json,application/json'; f4.style.display = 'none';
      ex4.addEventListener('click', () => { const d = { v: 2, orbFx4Rig: 1, date: new Date().toISOString(), orb: state.orb, ofx: state.ofx, ofxSound: SND(), corners: PC().slots.map((q, k) => (q ? Object.assign({}, SND()[k] || {}, { fx: q, name: PC().names[k] }) : null)) };
        const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(d)], { type: 'application/json' })); a.download = 'orb-fx-4rig-' + Date.now() + '.json'; document.body.append(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1500); });
      im4.addEventListener('click', () => f4.click());
      f4.addEventListener('change', async () => { const f = f4.files[0]; f4.value = ''; if (!f) return; try { const d = JSON.parse(await f.text());
          if (d.orbFx4Rig && d.orb && d.orb.pc) { state.orb = cp(d.orb); if (d.ofx) state.ofx = cp(d.ofx); state.ofxSound = Array.isArray(d.ofxSound) ? cp(d.ofxSound) : [null, null, null, null]; seenX = null; X(); }
          else if (Array.isArray(d.corners)) { const P = PC(), sl = [null, null, null, null], na = ['', '', '', ''], sn = [null, null, null, null];   // the add-on's own 4-RIG files: corners of layers / wtLab / formulaLab / elementsLab / fx
            d.corners.slice(0, 4).forEach((c, k) => { if (!c) return; sl[k] = Object.assign(STD(), cp(c.fx || {})); const t = cp(state); ['fx', 'orb', 'ofx', 'ofxSound'].forEach((z) => { delete t[z]; }); ['layers', 'wtLab', 'formulaLab', 'elementsLab'].forEach((q) => { if (c[q] !== undefined) t[q] = cp(c[q]); }); sn[k] = t; na[k] = c.name || 'RIG ' + (k + 1); });
            P.slots = sl; P.names = na; state.ofxSound = sn; X().src = 'mosaic'; }
          else { tellSrc('NOT A 4-RIG FILE'); return; }
          force = true; soundNow(); schedule(); paintAll(); tellSrc('4-RIG LOADED'); } catch (e) { tellSrc('COULD NOT READ THAT FILE'); } });
      rg2.append(clr, ex4, im4, f4);
      widgets.push({ path: 'ofx', paint: () => { if (!window.MOSAIC_OFX) return; fm.classList.toggle('on', X().src === 'mosaic'); const sn = SND(); mBtns.forEach((b3, k) => b3.classList.toggle('on', !!sn[k])); } });
      setTimeout(() => { const LK = { layers: 'LYR', wtLab: 'WT', formulaLab: 'FRM', elementsLab: 'ELM', fx: 'FX' }; [...kpKeep.querySelectorAll('button')].forEach((b3, i) => { const key = KEEPS[i] && KEEPS[i][0]; if (key) b3.classList.add('orb-ho-lock-' + LK[key]); }); }, 0);
      // + MOSAIC: Mosaic's patterns overdubbed on the loop, both through the corners
      function overStart(ctx) { const o = X(); state.seq.bpm = o.bpm; mStart = performance.now(); try { sequencer.start(); } catch (e) { /* none */ }
        let tries = 0; const wait = () => { if (window.__seqOn && sequencer.startAt && srcN) { loopT0 = sequencer.startAt; try { srcN.start(loopT0); } catch (e) { /* started */ } playing = true; thr.wins = []; thr.lastN = -1; pt0 = null; force = true; soundNow(); schedule(); paintAll(); paintStrip(); }
          else if (++tries < 100) setTimeout(wait, 10); else { loopT0 = ctx.currentTime + 0.05; try { srcN.start(loopT0); } catch (e) { /* started */ } playing = true; paintStrip(); } }; wait(); }
      const ovB = btn('switch ofx-over', '+ MOSAIC', 'Mosaic\'s patterns play over the loop (overdubbed), both through the corners.');
      ovB.addEventListener('click', () => { state.ofxOver = !state.ofxOver; if (!state.ofxOver) { try { sequencer.stop(); } catch (e) { /* none */ } } if (playing && X().src !== 'mosaic') play(); else { force = true; soundNow(); schedule(); paintAll(); } });
      demo.after(ovB);
      widgets.push({ path: 'ofx', paint: () => { if (!window.MOSAIC_OFX) return; ovB.classList.toggle('on', !!state.ofxOver); ovB.style.display = X().src === 'mosaic' ? 'none' : ''; } });
      // DAW MIDI: CC1 = X, CC2 / CC11 = Y, CC14 = FOCUS, notes 36-39 (C1-D#1) = the point to corners 1-4
      { const od = el('option', '', 'DAW: CC1/2/14 + C1-F#1'); od.value = 'daw'; mdS.append(od); }
      let dawOk = false;
      mdS.addEventListener('change', () => { if (mdS.value !== 'daw' || dawOk || !navigator.requestMIDIAccess) return; navigator.requestMIDIAccess().then((acc) => { dawOk = true;
          const bind = (inp) => { if (inp.__ofxDaw) return; inp.__ofxDaw = 1; inp.addEventListener('midimessage', (e) => { if (mdS.value !== 'daw') return; const d = e.data, c = d[0] & 240, a3 = d[1], v = d[2];
            if (c === 176) { if (a3 === 1) orbSet({ orbit: false, x: +(v / 127).toFixed(3) }); else if (a3 === 2 || a3 === 11) orbSet({ orbit: false, y: +(1 - v / 127).toFixed(3) }); else if (a3 === 14) orbSet({ focus: +(v / 127).toFixed(3) }); }
            else if (c === 144 && v > 0 && a3 >= 36 && a3 <= 39) { const o = state.orb; if (!frz) frz = { orbit: !!o.orbit, x: o.x, y: o.y }; orbSet({ orbit: false, x: CORN[a3 - 36][0], y: CORN[a3 - 36][1] }); bFz.classList.add('on'); }
            else if (a3 === 40) { if (c === 144 && v > 0) stabOn(); else if (c === 128 || (c === 144 && v === 0)) stabOff(); }
            else if (c === 144 && v > 0 && a3 === 41) bSp.click(); else if (c === 144 && v > 0 && a3 === 42) s4.click(); }); };
          acc.inputs.forEach(bind); acc.onstatechange = (e) => { if (e.port && e.port.type === 'input') bind(e.port); }; }).catch(() => tellSrc('NO MIDI ACCESS')); });
      // VELO, STEP 4, LANE REC / PLAY, SEQ 4, hotkeys (the owner's later add-ons, on ORB FX's clock and point hook: no patch writes per move)
      const RATES = [['4', '1 BAR'], ['2', '1/2'], ['1', '1/4'], ['0.5', '1/8'], ['0.25', '1/16'], ['rnd', 'RND 1/8']];
      let veloOn = false, vX = 0.5, vY = 0.5, vT = 0, s4On = false, s4Div = 1, s4Rnd = false, s4Last = -1, s4K = 0, laneMode = 'idle', lane = [], laneT0 = 0, laneStart = 0, seq4On = false, q4 = -1, q4Done = -1;
      const beatNow = (t) => { const o = X(); return playing ? (t - loopT0) * o.bpm / 60 : t * o.bpm / 60; };
      { const op = window.__ofxPoint; window.__ofxPoint = (t, p) => { op(t, p);
          if (laneMode === 'play' && lane.length > 1) { const dur = lane[lane.length - 1].t || 1, el = ((performance.now() - laneStart) % dur); let pt = lane[0]; for (let i = 0; i < lane.length; i++) if (lane[i].t >= el) { pt = lane[i]; break; } p[0] = pt.x; p[1] = pt.y; }
          if (s4On && keyCorner < 0) { const bt = beatNow(t), div = s4Rnd ? 0.5 : s4Div, n = Math.floor(bt / div); if (n !== s4Last) { s4Last = n; s4K = s4Rnd ? Math.floor(Math.random() * 4) : ((n % 4) + 4) % 4; } p[0] = CORN[s4K][0]; p[1] = CORN[s4K][1]; }
          q4 = (p[0] > 0.5 ? 1 : 0) + (p[1] > 0.5 ? 2 : 0); }; }
      const velo = btn('orb-small ofx-stab', 'VELO', 'The faster you move on the pad, the more CHAOS and FOCUS.');
      velo.addEventListener('click', () => { veloOn = !veloOn; velo.classList.toggle('on', veloOn); });
      if (padHead) { const first = [...padHead.querySelectorAll('button')].find((q) => q.textContent.trim() === 'DRAW ON PAD'); if (first) first.before(velo); else padHead.append(velo); }
      let vLastW = 0;
      if (padE && padWrap) padWrap.addEventListener('pointermove', (e) => { if (!padE.contains(e.target) || !(e.buttons & 1)) return; const [x, y] = relP(e), now = performance.now();
          if (veloOn) { const dt = Math.max(8, now - vT), spd = Math.min(1, Math.hypot(x - vX, y - vY) / dt * 28); vX = x; vY = y; vT = now; if (now - vLastW > 40) { vLastW = now; orbSet({ chaos: +(spd * 0.85).toFixed(3), focus: +(0.25 + spd * 0.75).toFixed(3) }); } }
          if (laneMode === 'rec') { lane.push({ t: now - laneT0, x, y }); if (lane[lane.length - 1].t > 16000) laneStop(); } }, true);
      const rg3 = el('div', 'orb-row ofx-rig'), s4 = btn('switch', 'STEP 4', 'Step through the four corners in time (the loop\'s BPM).'), s4S = el('select', 'slim');
      RATES.forEach(([v, t]) => { const o = el('option', '', t); o.value = v; s4S.append(o); }); s4S.value = '1'; s4S.title = 'How long each corner lasts.';
      s4.addEventListener('click', () => { s4On = !s4On; s4Last = -1; s4.classList.toggle('on', s4On); });
      s4S.addEventListener('change', () => { s4Rnd = s4S.value === 'rnd'; s4Div = s4Rnd ? 0.5 : +s4S.value; s4Last = -1; });
      const lRec = btn('switch', 'LANE REC', 'Record your moves on the pad, with their timing (up to 16 s).'), lPlay = btn('switch', 'LANE PLAY', 'Loop the recorded moves.');
      function laneStop() { laneMode = 'idle'; lRec.classList.remove('on'); lPlay.classList.remove('on'); }
      lRec.addEventListener('click', () => { if (laneMode === 'rec') { laneStop(); return; } laneStop(); laneMode = 'rec'; lane = []; laneT0 = performance.now(); lRec.classList.add('on'); });
      lPlay.addEventListener('click', () => { if (laneMode === 'play' || lane.length < 2) { laneStop(); return; } laneStop(); laneMode = 'play'; laneStart = performance.now(); lPlay.classList.add('on'); });
      rg3.append(s4, s4S, lRec, lPlay);
      // SEQ 4: a pattern per corner (S1-S4); crossing into a quadrant switches the pattern, playing on
      const rg4 = el('div', 'orb-row ofx-rig'), sq4 = btn('switch', 'SEQ 4', 'Each corner\'s pattern (S1-S4) plays when the point is in its quarter.');
      const SQ = () => { if (!Array.isArray(state.ofxSeq) || state.ofxSeq.length !== 4) state.ofxSeq = [null, null, null, null]; return state.ofxSeq; };
      sq4.addEventListener('click', () => { seq4On = !seq4On; q4Done = -1; sq4.classList.toggle('on', seq4On); }); rg4.append(sq4);
      const sBtns = [0, 1, 2, 3].map((k) => { const b3 = btn('switch', 'S' + (k + 1), 'Capture the pattern playing now for corner ' + (k + 1) + '.'); b3.addEventListener('click', () => { if (!state.seq) return; const a2 = SQ().slice(); a2[k] = cp(state.seq); state.ofxSeq = a2; schedule(); paintAll(); }); rg4.append(b3); return b3; });
      setTimeout(() => { const m = col.querySelector('.orb-morph'); if (m) m.append(rg1, rg2, rg3, rg4); }, 30);
      // the corners on one line each (number, picker, CAPTURE, EDIT, x), so the rig rows fit: the short description moves to the picker's hover text
      [...cP.querySelectorAll('.ofx-corner')].forEach((r, k) => { const cn = r.querySelector('.ofx-cn'); if (cn && cn.firstChild && cn.firstChild.nodeType === 3) cn.firstChild.nodeValue = String(k + 1); });
      widgets.push({ path: 'orb', paint: () => { if (!window.MOSAIC_OFX) return; [...cP.querySelectorAll('.ofx-corner')].forEach((r, k) => { const sm = r.querySelector('.ofx-cn small'), pb = r.querySelector('.ofx-pickb'); if (sm && pb) { const t = (['TOP LEFT', 'TOP RIGHT', 'BOTTOM LEFT', 'BOTTOM RIGHT'][k]) + (sm.textContent ? ' · ' + sm.textContent : ''); if (pb.title !== t) pb.title = t; } }); } });
      widgets.push({ path: 'ofxSeq', paint: () => { if (!window.MOSAIC_OFX) return; const a2 = SQ(); sBtns.forEach((b3, k) => b3.classList.toggle('on', !!a2[k])); } });
      setInterval(() => { try { if (!seq4On || q4 < 0 || q4 === q4Done) return; const a2 = SQ()[q4]; if (!a2) return; q4Done = q4; const sq = cp(a2); sq.bpm = X().bpm; state.seq = sq; if (engine.ready && engine.state === state) engine.setState(state); else schedule(); } catch (e) { console.error('ORB FX SEQ 4:', e); } }, 40);
      // hotkeys: Shift+1-4 capture into M1-M4, Shift+F FULL MORPH, Shift+G SPRING (F and G play notes; 1-4 alone jump to a corner while held)
      window.addEventListener('keydown', (e) => { if (e.repeat || typing() || e.metaKey || e.ctrlKey || e.altKey || !e.shiftKey) return; const c = e.code;
        const d = /^Digit([1-4])$/.exec(c); if (d) { mBtns[+d[1] - 1].click(); e.preventDefault(); e.stopPropagation(); return; }
        if (c === 'KeyF') { fm.click(); e.preventDefault(); e.stopPropagation(); } else if (c === 'KeyG') { bSp.click(); e.preventDefault(); e.stopPropagation(); } }, true);
      // RANDOM: a real preset from the picker's category (WHOLE PRESET, with KEEP holding parts of the patch you have), or FX rolled within safe limits (FX ONLY)
      const KEEPS = [['layers', 'LAYERS'], ['wtLab', 'WT'], ['formulaLab', 'FORMULA'], ['elementsLab', 'ELEMENTS'], ['fx', 'FX']], keepOn = {};
      const rr = (a, b) => +(a + Math.random() * (b - a)).toFixed(3), coin = (p) => Math.random() < p;
      function rollFx() { const f = STD();
        Object.assign(f, { reverbWet: rr(0.08, 0.55), reverbDecay: rr(1.4, 6), drive: coin(0.4) ? rr(0, 0.4) : 0, busFilter: coin(0.35) ? rr(-0.5, 0.35) : 0, busFilterRes: rr(0.15, 0.5),
          dubOn: coin(0.45), dubDiv: Math.floor(Math.random() * 5), dubFb: rr(0.3, 0.72), dubMix: rr(0.2, 0.5), tapeOn: coin(0.45), tapeSat: rr(0.15, 0.55), tapeWow: rr(0, 0.4),
          shimmerOn: coin(0.3), shimmerLevel: rr(0.15, 0.45), gcOn: coin(0.25), gcMix: rr(0.15, 0.45), chorusOn: coin(0.35), chorusMix: rr(0.15, 0.4), chorusDepth: rr(0.15, 0.5),
          ppOn: coin(0.3), ppMix: rr(0.12, 0.38), ppFb: rr(0.2, 0.6), springOn: coin(0.25), springMix: rr(0.15, 0.45), phaserOn: coin(0.2), phaserWet: rr(0.15, 0.45), widthOn: coin(0.35), width: rr(1.1, 1.6),
          lofiOn: coin(0.15), lofiGrit: rr(0.2, 0.6), crushOn: coin(0.1), crushMix: rr(0.15, 0.4), tremOn: coin(0.15), tremDepth: rr(0.2, 0.55) });
        return f; }
      function randomInto(k, kind) {
        if (kind === 'fx') { const P = PC(), sl = P.slots.slice(), na = P.names.slice(); sl[k] = rollFx(); na[k] = 'RANDOM FX'; P.slots = sl; P.names = na; const sn = SND().slice(); sn[k] = null; state.ofxSound = sn; force = true; schedule(); paintAll(); return; }
        const E = ents().filter((e) => pickCat === 'ALL' || e.group === pickCat), q = kpQ.value.trim().toLowerCase(), F = q ? E.filter((e) => String(e.name).toLowerCase().indexOf(q) >= 0) : E; if (!F.length) return;
        const hold = {}; KEEPS.forEach(([key]) => { if (keepOn[key] && state[key] !== undefined) hold[key] = cp(state[key]); });   // what KEEP holds, before the new preset sounds
        const e = F[Math.floor(Math.random() * F.length)]; loadEntry(k, e, 'whole');
        const sn = SND(), t = sn[k]; if (!t) return; let kept = false;
        Object.keys(hold).forEach((key) => { kept = true; if (key === 'fx') PC().slots[k] = hold[key]; else t[key] = hold[key]; });
        if (kept) PC().names[k] = e.name + ' + KEPT'; force = true; soundNow(); schedule(); paintAll();
      }
      const kpRnd = el('div', 'ofx-prow ofx-rrow'), rB = btn('', 'RANDOM', 'A random preset from this category (WHOLE PRESET) or random FX within safe limits (FX ONLY).'); kpRnd.append(rB);
      const kpKeep = el('div', 'ofx-prow ofx-krow'); kpKeep.append(el('span', 'ofx-lab', 'KEEP'));
      KEEPS.forEach(([key, lab]) => { const b2 = btn('', lab, 'Keep this part of the patch you have now when RANDOM picks a whole preset.'); b2.addEventListener('click', () => { keepOn[key] = !keepOn[key]; b2.classList.toggle('on', !!keepOn[key]); }); kpKeep.append(b2); });
      rB.addEventListener('click', () => { if (pickK >= 0) { randomInto(pickK, pickKind); pickRender(); } });
      kpRow.after(kpRnd, kpKeep);
      { const pw = () => { kpKeep.style.display = pickKind === 'whole' ? '' : 'none'; }; kpW.addEventListener('click', pw); kpF.addEventListener('click', pw); const po = pickOpen; pickOpen = (k) => { po(k); pw(); }; }
      // MUTATE: the patch you have now, every continuous setting nudged by up to +-15% of its own value (KEEP holds parts; with a loop, FX only)
      const MSKIP = new Set(['bpm', 'octave', 'voices', 'level', 'volume', 'note', 'length', 'division', 'steps', 'seq', 'orb', 'ofx', 'ofxSound', 'name', 'id', 'master', 'transpose', 'tonic', 'gcSize']);
      const nudge = (v, key) => { if (MSKIP.has(key)) return v;
        if (typeof v === 'number') { if (!isFinite(v) || Number.isInteger(v)) return v; const n = v * (1 + (Math.random() * 2 - 1) * 0.15); return v >= 0 && v <= 1 ? Math.max(0, Math.min(1, n)) : n; }
        if (Array.isArray(v)) return v.length > 64 ? v : v.map((q) => nudge(q, ''));
        if (v && typeof v === 'object') { const o = {}; Object.keys(v).forEach((k2) => { o[k2] = LIVE.has(k2) ? v[k2] : nudge(v[k2], k2); }); return o; }
        return v; };
      function mutateInto(k) {
        const P = PC(), sl = P.slots.slice(), na = P.names.slice(), sn = SND().slice();
        sl[k] = keepOn.fx ? cp(state.fx) : nudge(cp(state.fx), ''); 
        if (X().src === 'mosaic') { const t = cp(state); ['fx', 'orb', 'ofx', 'ofxSound'].forEach((z) => { delete t[z]; }); Object.keys(t).forEach((q) => { if (!keepOn[q]) t[q] = nudge(t[q], q); }); sn[k] = t; na[k] = 'MUTATE · WHOLE'; }
        else { sn[k] = null; na[k] = 'MUTATE · FX'; }
        P.slots = sl; P.names = na; state.ofxSound = sn; force = true; soundNow(); schedule(); paintAll();
      }
      const mB = btn('', 'MUTATE', 'This corner: the patch you have now, each setting nudged up to 15% (KEEP holds parts; with a loop, FX only).'); kpRnd.append(mB);
      mB.addEventListener('click', () => { if (pickK >= 0) { mutateInto(pickK); pickRender(); } });
      const mAll = btn('orb-small ofx-rall', 'MUTATE 4', 'Four nudged variations of the patch you have now, one per corner.');
      mAll.addEventListener('click', () => { for (let k = 0; k < 4; k++) mutateInto(k); });
      const rAll = btn('orb-small ofx-rall', 'RANDOM ALL 4', 'Fill all four corners at random (WHOLE PRESET with MOSAIC SOUND as the source, FX ONLY with a loop), keeping what KEEP holds.');
      rAll.addEventListener('click', () => { const kind = X().src === 'mosaic' ? 'whole' : 'fx'; for (let k = 0; k < 4; k++) randomInto(k, kind); });
      { const ch = cP.querySelector(':scope > h3'); if (ch) { ch.style.display = 'flex'; ch.style.justifyContent = 'space-between'; ch.style.alignItems = 'center'; const cw = el('div', 'ofx-hh2'); cw.style.display = 'flex'; cw.style.gap = '4px'; cw.append(mAll, rAll); ch.append(cw); } else cP.prepend(mAll, rAll); }
      // CAPTURE with MOSAIC SOUND as the source: the whole patch you hear (its sound and its FX) goes into the corner
      [...cP.querySelectorAll('.ofx-corner')].forEach((r, k) => { const cb = [...r.querySelectorAll('button')].find((q) => q.textContent.trim() === 'CAPTURE'); if (!cb) return;
        cb.title = 'Store what you hear now in this corner (with MOSAIC SOUND as the source: the whole patch, sound and FX).';
        cb.addEventListener('click', () => { if (X().src !== 'mosaic') { SND()[k] = null; paintAll(); return; } const t = cp(state); ['fx', 'orb', 'ofx', 'ofxSound'].forEach((z) => { delete t[z]; }); const sn = SND().slice(); sn[k] = t; state.ofxSound = sn; PC().names[k] = 'CAPTURED · WHOLE'; soundNow(); schedule(); paintAll(); }); });
"""
at("      window.__ofx = { X, play, stop,", B(JS), cut=0)
# Mosaic over the loop: the sequencer and the loop start together; the corners' sounds morph over the loop too
at("        loopT0 = ctx.currentTime + 0.08; srcN.start(loopT0);", B(" if (state.ofxOver) { overStart(ctx); return; }"), cut=0)
at("const o = X(); if (o.src !== 'mosaic') return; const snd = SND()", B(" && !state.ofxOver"), cut=len("const o = X(); if (o.src !== 'mosaic'"))
at("try { if (X().src === 'mosaic') sequencer.stop(); }", B(" || state.ofxOver"), cut=len("try { if (X().src === 'mosaic'"))

at("if (input && Array.isArray(input.ofxSound)) n.ofxSound = JSON.parse(JSON.stringify(input.ofxSound));/*}F*/", B("if (input && Array.isArray(input.ofxSeq)) n.ofxSeq = JSON.parse(JSON.stringify(input.ofxSeq)); if (input && input.ofxOver) n.ofxOver = true;"))
at("window.__ofx.spring = () => spFrom;/*}F*/", B(" window.__ofx.keyCorner = () => keyCorner;"))

if strip(src) != orig: sys.exit('CHECK FAILED: trial 118 without its O3 blocks differs from trial 117')
out = D / 'mosaic-formula-trial-118.html'
out.write_text(src, encoding='utf-8')
print('wrote', out.name, len(src))
