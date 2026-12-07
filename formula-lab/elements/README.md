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
