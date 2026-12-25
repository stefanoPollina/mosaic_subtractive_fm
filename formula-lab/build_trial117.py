"""Trial 117 = trial 116 + (tag OW): HANDS-ON for ORB FX (the owner's add-on, built in on ORB FX's light paths).
- A HANDS-ON panel (left column, under ORBIT): SPRING, GESTURE REC, FREEZE; LOAD 4-CORNER FX (six banks + the starters + banks you save)
  with + SAVE; PRESS (pen pressure to FOCUS / SIZE / CHAOS / TILT); MIDI (CC1 + CC2 to X / Y, or aftertouch to the PRESS target).
- SPRING: let go of the pad and the point glides back to the centre. GESTURE REC (or Shift + drag): the gesture becomes the DRAWN path and
  loops in time (the same as DRAW ON PAD). FREEZE: the point holds where it is (orbit off); again: the orbit comes back.
- Mouse wheel over the pad: SIZE. Alt + drag: ROTATE and TILT.
- The banks' corners are FX only, on clean FX defaults. A corner that has DUB THROW or FREEZE (granular) holds it while it leads
  (more than half the share); the live buttons still work on top.
- Every hands-on move goes straight to the ORB (no whole-patch write per move); the patch is saved 4 times a second at most.
- Bank values the engine has no setting for are adapted: the ping-pong '3/8' (not a sync value) is '3/16'.
Removing the OW blocks gives trial 116 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-116.html').read_text(encoding='utf-8')
orig = src
TAG = 'OW'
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
.ofx-ho { flex: 0 0 auto !important; }
.ofx-ho .ofx-hrow { display: flex; gap: 5px; align-items: center; margin-top: 6px; min-width: 0; }
.ofx-ho .ofx-hrow > button { flex: 1; font-size: 10px; letter-spacing: .1em; padding: 5px 4px; }
.ofx-ho .ofx-hrow select, .ofx-ho .ofx-hrow input { flex: 1; min-width: 0; }
.ofx-ho .ofx-hrow input { background: #111214; border: 1px solid #343c4e; color: inherit; border-radius: 4px; padding: 4px 8px; font: inherit; font-size: 11px; }
.ofx-ho .ofx-hrow .ofx-lab { min-width: 0; }
.ofx-ho > h3 { display: flex !important; align-items: center; justify-content: space-between; gap: 8px; }
.ofx-ho .ofx-hh { display: flex; gap: 4px; }
.ofx-ho .ofx-hh button { font-size: 9px; letter-spacing: .1em; padding: 3px 8px; height: 24px; min-height: 0; }
.ofx-ho .ofx-hrow { margin-top: 4px; }
.ofx-ho .ofx-hrow > button.ofx-sv { flex: 0 0 auto; padding: 5px 10px; }
"""
at('/*F{*//*PC*/\n.page-orb .orb-pc-slot', B(CSS), cut=0)

JS = r"""
      // ===== trial 117: HANDS-ON
      const HO_BANKS = {
        'Dub & Space Throw': { names: ['DRY', 'DUB THROW', 'SPRING & SIREN', 'GRAIN FREEZE'], slots: [
          { drive: 0, dubOn: false, springOn: false, gcOn: false, reverbWet: 0.08, delayWet: 0, djOn: false },
          { dubOn: true, dubDiv: 0.75, dubFb: 0.76, dubMix: 0.65, dubThrow: true, tapeOn: true, tapeSat: 0.45, reverbWet: 0.35 },
          { springOn: true, springBoing: 0.78, springDecay: 0.72, springMix: 0.55, sirOn: true, sirDub: 0.65, sirMix: 0.35, reverbWet: 0.42 },
          { gcOn: true, gcFreeze: true, gcRev: true, gcMix: 0.65, gcRegen: 0.62, gcSize: 210, gcDens: 18, gcPitch: 2, reverbWet: 0.55 }] },
        'Psy & Acid Manipulator': { names: ['BYPASS', 'FILTER GATE', 'BARBER PHASER', 'RESO COMB'], slots: [
          { drive: 0, fgOn: false, bpOn: false, combOn: false, fsOn: false },
          { fgOn: true, fgCut: 0.52, fgRes: 0.62, fgDepth: 0.92, drive: 0.35, ppOn: true, ppMix: 0.32, ppFb: 0.48 },
          { bpOn: true, bpRate: 0.72, bpFb: 0.68, bpMix: 0.65, ensOn: true, ensMix: 0.45, widthOn: true, width: 1.5 },
          { combOn: true, combTune: 0.48, combFb: 0.74, combMix: 0.55, drive: 0.62, fsOn: true, fsShift: 7, fsMix: 0.4 }] },
        'Shimmer & Reverse': { names: ['DRY', 'OCTAVE SHIMMER', 'REVERSE GRAINS', 'CATHEDRAL'], slots: [
          { shimmerOn: false, gcOn: false, reverbWet: 0.08, ppOn: false, widthOn: false },
          { shimmerOn: true, shimmerLevel: 0.48, shimmerMotion: 0.55, reverbWet: 0.52, reverbDecay: 4.8, ensOn: true, ensMix: 0.35 },
          { gcOn: true, gcRev: true, gcMix: 0.58, gcRegen: 0.52, gcSize: 260, gcDens: 16, gcPitch: 2, ppOn: true, ppSync: '3/16', ppMix: 0.35, ppFb: 0.55 },
          { shimmerOn: true, shimmerLevel: 0.62, gcOn: true, gcFreeze: true, gcRev: true, gcMix: 0.68, reverbWet: 0.78, reverbDecay: 8.5, widthOn: true, width: 1.65 }] },
        'Tape & Vinyl Lo-Fi': { names: ['CLEAN', 'WARM CONSOLE', '4-TRACK WOW', 'VINYL CRUSH'], slots: [
          { tapeOn: false, lofiOn: false, crushOn: false, tcOn: false, drive: 0 },
          { tcOn: true, tcSub: 0.55, tcTube: 0.52, tcSilk: 0.48, tapeOn: true, tapeSat: 0.32, tapeWow: 0.08, compOn: true },
          { tapeOn: true, tapeSat: 0.58, tapeHead: 0.65, tapeWow: 0.55, chorusOn: true, chorusDepth: 0.42, chorusMix: 0.35, reverbWet: 0.25 },
          { lofiOn: true, lofiGrit: 0.75, lofiBits: 0.62, lofiLp: 0.34, crushOn: true, crushBits: 7, crushMix: 0.38, tapeOn: true, tapeWow: 0.68 }] },
        'Comb & Formant': { names: ['NATURAL', 'VOWEL MORPH', 'METALLIC COMB', 'FREQ SHIFT'], slots: [
          { vowOn: false, combOn: false, fsOn: false, envOn: false },
          { vowOn: true, vowPos: 0.48, vowRate: 0.36, vowRes: 0.72, envOn: true, envSens: 0.7, envRes: 0.55 },
          { combOn: true, combTune: 0.38, combFb: 0.82, combMix: 0.62, phaserOn: true, phaserWet: 0.45, phaserDepth: 0.75 },
          { fsOn: true, fsShift: 12, fsFb: 0.58, fsMix: 0.55, vowOn: true, vowPos: 0.78, vowRes: 0.8, ppOn: true, ppMix: 0.32 }] },
        'DJ Kills & Wash': { names: ['FULL MIX', 'BASS KILL + ECHO', 'LO-FI', 'WASH OUT'], slots: [
          { djOn: false, lofiOn: false, reverbWet: 0.1, delayWet: 0, drive: 0 },
          { djOn: true, djKillLow: true, djHpf: 0.32, dubOn: true, dubFb: 0.68, dubMix: 0.52 },
          { lofiOn: true, lofiGrit: 0.68, lofiBits: 0.55, lofiLp: 0.38, tapeOn: true, tapeWow: 0.45, tapeSat: 0.4 },
          { djOn: true, djHpf: 0.55, reverbWet: 0.72, reverbDecay: 6.5, shimmerOn: true, shimmerLevel: 0.45, ppOn: true, ppFb: 0.65, ppMix: 0.45 }] } };
      const HO_KEY = 'mosaic-orb-fx-banks-v1';
      const hoUser = () => { try { return JSON.parse(localStorage.getItem(HO_KEY) || '{}') || {}; } catch (e) { return {}; } };
      const hoBanks = () => Object.assign({ 'Starters': { names: STARTERS.map((s) => s[0]), slots: STARTERS.map((s) => s[2]) } }, HO_BANKS, hoUser());
      function hoLoadBank(name) {
        const hoBk = hoBanks()[name]; if (!hoBk) return; const P = PC();
        P.slots = [0, 1, 2, 3].map((k) => (hoBk.slots[k] ? Object.assign(STD(), cp(hoBk.slots[k])) : null)); P.names = [0, 1, 2, 3].map((k) => hoBk.names[k] || '');
        state.ofxSound = Array.isArray(hoBk.sound) && hoBk.sound.length === 4 ? cp(hoBk.sound) : [null, null, null, null];
        if (editK >= 0) { const k = editK; editK = -1; startEdit(k); } force = true; soundNow(); schedule(); paintAll();
      }
      // corners that hold DUB THROW / granular FREEZE hold it while they lead; the live buttons work on top
      const HOLDK = ['dubThrow', 'gcFreeze'], hoLatch = { dubThrow: false, gcFreeze: false }, hoOut = { dubThrow: false, gcFreeze: false };
      { const wf0 = writeFx; writeFx = (m) => { const P = PC();
          HOLDK.forEach((k) => { let on = 0; if (P) for (let hoI = 0; hoI < 4; hoI++) if (P.slots[hoI] && P.slots[hoI][k]) on += share[hoI] || 0; m[k] = !!hoLatch[k] || on > 0.5; hoOut[k] = m[k]; });
          wf0(m); }; }
      // the ORB, straight: the point and the field without a whole-patch write per move
      let hoSaveT = 0; const hoSave = () => { if (hoSaveT) return; hoSaveT = setTimeout(() => { hoSaveT = 0; schedule(); paintAll(); }, 250); };
      const orbSet = (o) => { Object.assign(state.orb, o); const S1 = O.S; if (S1) Object.assign(S1, o); hoSave(); };
      // SPRING: the point glides back to the centre when you let go
      let spOn = false, spFrom = null, spT0 = 0, hoDrag = false, gRec = false, frz = null, press = 'focus', midiMode = 'off';
      { const op = window.__ofxPoint; window.__ofxPoint = (t, p) => { op(t, p);
          if (spFrom && !hoDrag) { const k = Math.exp(-(t - spT0) / 0.12); if (k < 0.004) spFrom = null; else { p[0] += (spFrom[0] - 0.5) * k; p[1] += (spFrom[1] - 0.5) * k; } } }; }
      const applyPress = (v) => { v = Math.max(0, Math.min(1, v));
        if (press === 'focus') orbSet({ focus: +(0.15 + v * 0.85).toFixed(3) }); else if (press === 'size') orbSet({ size: +(0.1 + v * 0.9).toFixed(3) });
        else if (press === 'chaos') orbSet({ chaos: +(v * 0.85).toFixed(3) }); else if (press === 'tilt') orbSet({ tilt: Math.round((v - 0.5) * 180) }); };
      let midiOk = false;
      function hoMidi() { if (midiOk || !navigator.requestMIDIAccess) return; navigator.requestMIDIAccess().then((acc) => { midiOk = true;
          const hook = (inp) => { if (inp.__ho) return; inp.__ho = 1; inp.addEventListener('midimessage', (e) => { if (midiMode === 'off') return; const d = e.data, c = d[0] & 240;
            if (midiMode === 'cc12' && c === 176) { if (d[1] === 1) orbSet({ orbit: false, x: +(d[2] / 127).toFixed(3) }); if (d[1] === 2) orbSet({ orbit: false, y: +(1 - d[2] / 127).toFixed(3) }); }
            else if (midiMode === 'at' && (c === 208 || c === 160)) applyPress((c === 208 ? d[1] : d[2]) / 127); }); };
          acc.inputs.forEach(hook); acc.onstatechange = (e) => { if (e.port && e.port.type === 'input') hook(e.port); }; }).catch(() => { tellSrc('NO MIDI ACCESS'); }); }
      // the panel
      const [hoP] = panel('ofx-ho', 'HANDS-ON', 'Hands on the ORB: spring, gestures, freeze, corner banks, pressure and MIDI.');
      const h1 = el('div', 'ofx-hrow'), bSp = btn('switch', 'SPRING', 'Let go of the pad and the point glides back to the centre.'), bRc = btn('switch', 'GESTURE REC', 'Drag on the pad: the gesture loops in time (Shift + drag does the same).'), bFz = btn('switch', 'FREEZE', 'Hold the point where it is (the orbit stops); again: the orbit comes back.');
      h1.append(bSp, bRc, bFz);
      const h2 = el('div', 'ofx-hrow'), hoBk = el('select', 'slim'), bSv = btn('ofx-sv', '+ SAVE', 'Save the four corners as a bank.'), nmIn = document.createElement('input'); nmIn.placeholder = 'BANK NAME'; nmIn.style.display = 'none';
      hoBk.title = 'Load four corners at once.'; const fillBk = () => { hoBk.innerHTML = ''; const hoO0 = el('option', '', 'LOAD 4-CORNER FX…'); hoO0.value = ''; hoBk.append(hoO0); Object.keys(hoBanks()).forEach((n) => { const o = el('option', '', n); o.value = n; hoBk.append(o); }); };
      fillBk(); h2.append(hoBk, nmIn, bSv);
      const h3 = el('div', 'ofx-hrow'), prS = el('select', 'slim'), mdS = el('select', 'slim');
      [['focus', '→ FOCUS'], ['size', '→ SIZE'], ['chaos', '→ CHAOS'], ['tilt', '→ TILT'], ['off', 'OFF']].forEach(([v, t]) => { const o = el('option', '', t); o.value = v; prS.append(o); }); prS.title = 'Pen pressure on the pad moves this.';
      [['off', 'OFF'], ['cc12', 'CC1 + CC2 → X / Y'], ['at', 'AFTERTOUCH → PRESS']].forEach(([v, t]) => { const o = el('option', '', t); o.value = v; mdS.append(o); }); mdS.title = 'A MIDI controller moving the ORB.';
      h3.append(el('span', 'ofx-lab', 'PRESS'), prS, el('span', 'ofx-lab', 'MIDI'), mdS);
      { const hh = hoP.querySelector(':scope > h3'); if (hh) { h1.className = 'ofx-hh'; hh.append(h1); } else hoP.append(h1); } hoP.append(h2, h3);
      const drawBtn = () => [...pageNode.querySelectorAll('button')].find((b) => b.textContent.trim() === 'DRAW ON PAD');
      bSp.addEventListener('click', () => { spOn = !spOn; bSp.classList.toggle('on', spOn); });
      bRc.addEventListener('click', () => { const d = drawBtn(); if (d) d.click(); gRec = !!(d && d.classList.contains('on')); bRc.classList.toggle('on', gRec); });
      bFz.addEventListener('click', () => { const o = state.orb, L = O.live;
        if (!frz) { frz = { orbit: !!o.orbit, x: o.x, y: o.y }; orbSet({ orbit: false, x: +(L ? L.x : o.x).toFixed(3), y: +(L ? L.y : o.y).toFixed(3) }); }
        else { orbSet({ orbit: frz.orbit, x: frz.x, y: frz.y }); frz = null; }
        bFz.classList.toggle('on', !!frz); schedule(); paintAll(); });
      hoBk.addEventListener('change', () => { const v = hoBk.value; hoBk.value = ''; if (v) hoLoadBank(v); });
      bSv.addEventListener('click', () => {
        if (nmIn.style.display === 'none') { nmIn.style.display = ''; hoBk.style.display = 'none'; bSv.textContent = 'OK'; nmIn.value = ''; nmIn.focus(); return; }
        const n = nmIn.value.trim(); nmIn.style.display = 'none'; hoBk.style.display = ''; bSv.textContent = '+ SAVE'; if (!n) return;
        const P = PC(); if (!P || !P.slots.some(Boolean)) return; const u = hoUser(); u[n] = { names: P.names.slice(), slots: cp(P.slots), sound: SND().some(Boolean) ? cp(SND()) : undefined };
        try { localStorage.setItem(HO_KEY, JSON.stringify(u)); tellSrc('SAVED BANK ' + n.toUpperCase()); } catch (e) { tellSrc('NO ROOM TO SAVE (WHOLE PRESETS ARE BIG)'); } fillBk(); });
      nmIn.addEventListener('keydown', (e) => { if (e.key === 'Enter') bSv.click(); if (e.key === 'Escape') { nmIn.value = ''; bSv.click(); } });
      prS.addEventListener('change', () => { press = prS.value; });
      mdS.addEventListener('change', () => { midiMode = mdS.value; if (midiMode !== 'off') hoMidi(); });
      // the pad: Shift + drag records, Alt + drag rotates and tilts, the wheel sizes, pressure presses, letting go springs
      const padEl = pageNode.querySelector('.orb-pad');
      if (padEl) {
        const rel2 = (e) => { const r = padEl.getBoundingClientRect(); return [Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)), Math.max(0, Math.min(1, (e.clientY - r.top) / r.height))]; };
        let altDrag = false;
        padEl.addEventListener('pointerdown', (e) => { hoDrag = true; spFrom = null;
          if (e.altKey) { altDrag = true; e.stopImmediatePropagation(); e.preventDefault(); return; }
          if (e.shiftKey) { const d = drawBtn(); if (d && !d.classList.contains('on')) { d.click(); gRec = true; bRc.classList.add('on'); } }
          if (press !== 'off' && e.pointerType !== 'mouse' && e.pressure > 0) applyPress(e.pressure); }, true);
        padEl.addEventListener('pointermove', (e) => { if (!hoDrag) return;
          if (altDrag) { const [x, y] = rel2(e); orbSet({ rot: Math.round((x - 0.5) * 360), tilt: Math.round((y - 0.5) * 180) }); e.stopImmediatePropagation(); return; }
          if (press !== 'off' && e.pointerType !== 'mouse' && e.pressure > 0) applyPress(e.pressure); }, true);
        const hoEnd = (e) => { if (!hoDrag) return; hoDrag = false; if (altDrag) { altDrag = false; return; }
          if (gRec) { setTimeout(() => { const d = drawBtn(); gRec = !!(d && d.classList.contains('on')); bRc.classList.toggle('on', gRec); }, 30); return; }
          if (spOn && e && e.target && padEl.contains(e.target)) { const [x, y] = rel2(e); setTimeout(() => { spFrom = [x, y]; spT0 = engine.ctx ? engine.ctx.currentTime + 0.03 : 0; orbSet({ x: 0.5, y: 0.5 }); }, 80); } };
        window.addEventListener('pointerup', hoEnd, true); window.addEventListener('pointercancel', hoEnd, true);
        padEl.addEventListener('wheel', (e) => { e.preventDefault(); const sz = Math.max(0.05, Math.min(1, (+state.orb.size || 1) + (e.deltaY < 0 ? 0.06 : -0.06))); orbSet({ size: +sz.toFixed(3) }); }, { passive: false });
      }
      setTimeout(() => { const orbitP = pageNode.querySelector('.orb-orbit'); if (orbitP) orbitP.after(hoP); }, 0);
      setInterval(() => { try {   // a live DUB THROW / FREEZE press (not the corners' hold) latches
        const f = state.fx || {}; HOLDK.forEach((k) => { if (!!f[k] !== hoOut[k]) { hoLatch[k] = !!f[k]; hoOut[k] = !!f[k]; } });
        if (frz && state.orb && state.orb.orbit) { frz = null; bFz.classList.remove('on'); }
      } catch (e) { console.error('ORB FX hands-on:', e); } }, 120);
"""
at("      window.__ofx = { X, play, stop,", B(JS), cut=0)
at("window.__ofx.ents = ents;/*}F*/", B(" window.__ofx.hoLoadBank = hoLoadBank; window.__ofx.hoBanks = hoBanks; window.__ofx.spring = () => spFrom;"))

if strip(src) != orig: sys.exit('CHECK FAILED: trial 117 without its OW blocks differs from trial 116')
out = D / 'mosaic-formula-trial-117.html'
out.write_text(src, encoding='utf-8')
print('wrote', out.name, len(src))
