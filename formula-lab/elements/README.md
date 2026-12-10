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

## Breath & Air (trial 57)
`python3 ../build_trial57.py` builds `mosaic-formula-trial-57.html` from trial 56 and checks that removing its 16 BA blocks gives
trial 56 byte for byte. The additions live as BA blocks inside `elements-dsp.js`, `elements-controller.js` and `page-builder.js`
themselves (the builder swaps each embedded file for its new version), plus `presets-breath.js` (14 presets).

Two cores in the same engine (no new worklet); the struck cores' methods are wrapped, never edited, so the nine earlier instruments
render bit-identically (the plugin's 229 parity cases, before and after):
- **air** (Native American flute, fujara, shakuhachi): breath x jet curve (cubic clamped at +-2/3) over a waveguide bore. The breath
  picks the register with hysteresis; the jet delay is half that register's period. The bore delay is the period minus the reflection
  low-pass's phase delay at the sounding frequency; a period tracker removes what the jet still pulls (first register only).
- **lip** (didgeridoo, conch): a mass-spring lip resonator with the Bernoulli flow solved exactly against the bore each sample,
  a bell that inverts, radiation high-pass; didgeridoo: vowel formants (oo oh ah eh ee), growl, circular-breath PULSE, toot;
  conch: three shell resonances. Lips that will not start on a slow breath are nudged until a tone is heard.
- Own sine / exp / atan (only + - * / sqrt floor), coefficients from the sample rate, buffers made in the constructor,
  states below 1e-15 flushed; the C++ port is bit-exact when built without FMA contraction.
- Breath = max(velocity x FORCE x gesture, pressure x PRESSURE) where pressure is the mod wheel, aftertouch or CC2.
  Gestures BLOW SWELL SIGH PULSE CASCADE (GESTURE lane 6..10). Mono with legato (slurs glide; release falls back to the held key).
  SNAP to the minor pentatonic with half-hole bends; shakuhachi meri on bend down.

Checks (tests/): `breath_tuning.js` (every instrument across its range within ~2 cents), `breath_features.js` (13 behaviours),
`breath_fuzz.js` (90 random sessions at 44.1 / 48 / 96 kHz: no NaN, no hung voice), `page_breath.py` (trial 57 in Chrome:
menu, panels, every preset sounds with its SPACE, SOLO sends Mosaic no notes, GESTURE lane 10, no console errors).

## Rhythmic mouth (trial 58)
`python3 ../build_trial58.py` builds `mosaic-formula-trial-58.html` from trial 57; removing its 16 BM blocks gives trial 57 byte for byte.
The didgeridoo's MOUTH panel: a 16-step pattern at the SEQ tempo (8ths, 8th triplets, 16ths, 16th triplets; LEN 1..16), each
step = vowel (oo oh ah eh ee) + voice syllable (dah gah bark) + tongue (stop, push), stored as one number: vowel + 6 x voice + 24 x tongue.
Built-in patterns: Wah Wah, Oo Ee Ah, Diddly, Dingo Bark, Kookaburra, Gallop; 3 presets. Clock: the hooks see each SEQ step's gate;
at a downbeat the engine gets `{ type: 'sync', beat, time }` (the beat from the SEQ's anchor and BPM), so the pattern sits on the SEQ
grid; without the SEQ the pattern starts on the note. `RECore.idle(n)` keeps the clock running through silence.
With MOUTH off the didgeridoo renders exactly as in trial 57 (the 91 breath cases, byte for byte). The RESONANT tab also gets the
on-light (●) that WAVE and FORMULA have. Checks: `tests/mouth_features.js` (7), `page_breath.py` on trial 58.
