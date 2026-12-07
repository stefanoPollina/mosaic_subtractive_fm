# RESONANT ELEMENTS

Mosaic's dry physical-modelling engine. `elements-dsp.js` is the whole engine: the page's AudioWorklet registers it as
`resonant-elements`; these Node scripts load the same file; the plugin's C++ port follows it line by line.

Cores: **modal** (bowl, gong, handpan, kalimba, tingsha), **membrane** (frame / shamanic drum), **particles** (ocean drum,
rainstick, wind chimes). Air column (didgeridoo) comes after the event.
Controls: instrument, excite (strike / rub / breathe), force, size, material, decay, level, voices.

- `node render.js` : every instrument x excite to `out/*.wav`, with peak, ring time, NaN count and CPU per voice
- `node calibrate.js` : loudness check (target: strike peak 0.31, rub / breathe RMS 0.20 at level 0.5, notes C1 / C2 / C3)
- `node controls.js` : Size lowers and lengthens, Decay lengthens, Material and Force brighten, Force is louder; deterministic
- `python3 spec.py out.png name...` : spectrograms and envelopes of rendered WAVs

Measured (Node, one core): 0.3 - 3.8 % of real time per voice; the particle instruments are the heaviest.

## In the page (trial 53)
`python3 ../build_trial53.py` builds `mosaic-formula-trial-53.html` from trial 52 and checks that removing its 12 RE blocks gives
trial 52 byte for byte. Page sources: `elements-controller.js` (Mosaic <-> engine), `page-builder.js` (the tab), `hooks.js`,
`presets.js` (22 presets, category Elements), `style.css`.

Checks run on trial 53 (tests/, Chrome via Playwright; paths in them point at this checkout):
- `page_play.py`: the tab, presets load (SOLO, their SPACE), keys sound, SOLO sends Mosaic no notes, BLEND does; no errors
- `page_behaviour.py`: a preset's Elements turns off at a preset without it; switched on by hand it stays on; SPACE writes
  Mosaic's reverb / delay; the ENGINES row button; an instrument change loads its starting settings
- `worklet_parity.py` (+ `off.html`): Chrome's AudioWorklet against the Node core, 27 cases: 12 bit-identical, the rest within 1.5e-8
- Mosaic with Elements off: harness tier 2 on 30 presets (trial 52 twice for Chrome's noise, trial 53 once): 29 / 29 pass

## Expressive play (keys stay pitch)

How a key is played picks the gesture, so notes are never used up as switches:
- velocity sets the force (as before);
- HOLD: a struck note still held after 0.5 s goes on into the held gesture: AUTO (rub for bowl, ocean drum, rainstick, chimes;
  roll for gong, frame drum, handpan; none for kalimba and tingsha) or one chosen on the PLAYING panel;
- REPEAT ROLLS: the same key again within 0.2 s rolls while held;
- mod wheel / aftertouch: pressure on rubs, rolls and scrapes (x1 at rest, x2.5 at full);
- pitch bend: POSITION +-0.5 (centre to edge);
- SEQ: a GESTURE lane (AUTO menu, group Elements) records the EXCITE choice with ARM, so sequences can change technique.
With HOLD none and REPEAT off the engine renders exactly as before (bit-identical). `node expressive.js` checks each behaviour.
