# Trial 36: agreed edits (live page untouched)

1. Formula page built natively from Mosaic's own cards, knobs and buttons; no second header, logo, preset bar, VOL, BPM or AUDIO row. All Formula content kept (214 presets, instances, mix modes, psy, temporal shaping, visualisers).
2. Logo badge icon shows the current page (PLAY = waveform as now, MOD = matrix, ..., FORMULA = italic f). Tabs themselves unchanged; no new buttons.
3. Tab order: PLAY · MOD · LFO · FX · SEQ · WAVE · FORMULA · PRESET · MACRO · REC (engines together; REC Live stays last as the final output option).
4. Carry over from 35c: Formula only / Formula + Mosaic, dry / Mosaic FX, preset-root keys, Mosaic never muted unless Formula audio is running.
5. Formula on/off: no oversized pill. Use Mosaic's standard small on/off switch, same size and style as its other switches.
6. Visualisers: fast views first (waveform, spectrum); Trajectory (slow, cycle-length) goes last, not at the top.
7. Formula presets: one selector only, in the left-hand column as a browsable list (like the PRESET bank page), not a second preset bar under Mosaic's.
8. Waveform view zoomed to about three cycles of the note being played, triggered so it holds still (done in 36).

# Trial 37: WAVE harmonic editor (from the user's Fourier Synthesizer Engine file)
- Harmonic editor in WAVE (HARMONICS button beside LANE / TABLE BANK); output is a WAVE table, so keyboard, SEQ, filter, envelopes, matrix and FX apply.
- Per-harmonic level and phase (Mosaic knobs); hover highlights that harmonic's wave. Starts: sine, square, saw, triangle, organ, clear. Frames A/B with morph.
- Scope (full original): SHOW INDIVIDUAL HARMONICS toggle (on by default): each harmonic a faint wave, hue n x 32, 28% opacity, 1.25 px; composite 3 px on top; fixed 0.34 scale; soft limit at the edge.
- Motion as in the original: phase-locked travel, leftward, speed = (note Hz / 220) x 0.035 per 60 fps frame; MOTION toggle (on by default), timed by the clock; SPEED multiplier default 1.
- Oscilloscope grid as in the original: 12 time x 8 amplitude divisions, brighter centre line; drawn first, in Mosaic's scope colours.
- Each harmonic card shows its frequency (n x the note being played, e.g. 220 / 440 / 660 Hz) and updates with the note; level readout to 2 decimals, phase in degrees.
- Editing any harmonic un-highlights the starting-shape button (the sound is now custom). CLEAR is set apart, as in the original's red button.
- Volume control (the original's 0-100%, default 25%) becomes the WAVE voice level that already exists; play/stop becomes Mosaic's keyboard / HOLD NOTE.
