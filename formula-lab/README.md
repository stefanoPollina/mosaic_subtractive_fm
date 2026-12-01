# Formula | Theorem lab

A standalone laboratory for a mathematical synthesis engine, to be integrated into Mosaic later (see the schematic). Nothing in this folder is loaded by the live Mosaic page, and no Mosaic code has been changed.

| File | What it is |
|---|---|
| `Mosaic_Formula_Theorem_Lab_032.html` | Current lab: Mosaic styling (knobs, segmented buttons, card layout) |
| `Mosaic_Formula_Theorem_Lab_031.html` | Psy library + Alpha patches in the main list, kept unchanged |
| `Mosaic_Formula_Theorem_Lab_030.html` | Psy library complete, kept unchanged |
| `Mosaic_Formula_Theorem_Lab_029.html` | Psy engine, first batch, kept unchanged |
| `Mosaic_Formula_Theorem_Lab_028.html` | Alpha 001 integration, kept unchanged |
| `Mosaic_Formula_Theorem_Lab_027.html` | Stage I consolidation, kept unchanged |
| `Mosaic_Formula_Theorem_Lab_026.html` | Previous baseline, kept unchanged |
| `Mosaic_Formula_Theorem_Lab_025.html` | Earlier baseline, kept unchanged |
| `Mosaic_Project_Schematic.html` | Project schematic and stages (conceptual reference) |

Open the lab from a web address (for example GitHub Pages) to use its AudioWorklet engine. Opened from disk, it falls back to the heavier compatibility engine.

## 032 changes (style audit: Mosaic visual language)
- **Knobs instead of sliders.** Every continuous control now uses Mosaic's own knob: the same SVG arc, the 42 px dial, an amber mono value over a dim label.
  - Drag up/down, with Shift for fine control; the mouse wheel and arrow keys also work.
  - Double-click resets to the default.
  - Cycle, cutoff and grain use a log scale.
  - Each knob wraps the original range input, so every handler, import/export and the audio path are untouched.
- **Segmented buttons for short choices:** Audio (On / Test / Hold / Panic), Audition, Mix, Mode, Direction, Variant, Time mode and Lock pattern. Long lists (Destination, Target, Source, Root, the library) stay dropdowns, as in Mosaic.
- **Mosaic layout.**
  - **Header:** a 58 px top strip with the preset ◀ ▶ bar, Export/Import, INV and VOL header knobs and BPM, plus a second strip for transport and modes.
  - **Three columns:** Library and Keys on the left, the rack in the middle, Trajectory and the Spectral laboratory on the right.
  - **Cards:** small amber titles, displays on top, pills (Active, Solo, Restore, Fold, ✕).
  - **Folding:** the first instance is open and the others fold to one line with their Depth, Cycle and Level knobs.
- **The audio engine is byte-identical to 031,** so every entry is sample-identical.

## 031 changes
- **Alpha 001 patches in the main preset list.** They're the "Alpha 001 patches" family (category "Patches"), after entry 196. Previous/Next and search include them, and the separate selector is gone.
- **Acidcore Meltdown 303 reworked:**
  - The filter-envelope decay morphs 0.25× → 1.75× over 2 bars.
  - The cutoff sweeps ±1.1 kHz over 4 bars.
  - tanh plus asymmetric overdrive sit after the self-oscillating filter.
  - Its brightness moves about 1.6–2.5 kHz across the 4 bars.
- Every other entry is sample-identical to 030 in all three modes.

## 030 changes (Stage II: psy library complete)
- **35 more psy presets (entries 162–196), 44 in all.** Every written spec, the JSON schema example, the JSON bundle extras and the twelve new-subgenre presets: SA Psy, Morning, Cyber-Psy, Shamanic, Psy-Techno and Acidcore. Tempos and patterns follow each subgenre's rules where the JSON left them blank.
- **Two left out as too similar, measured** by average spectrum and by time–frequency shape over the first 250 ms against every other entry. Both pairs fell well inside the closest 5%:
  - **Goa Acid Ribbon** sounds like the 303 Acid Squelch.
  - **Hollow Wood Kalimba** sounds like the Forest Organic Woody Pluck.
- **Every other suspected overlap measured as clearly different:** Psy-Kick vs both 808s, Swarm and Brass vs both supersaws, the bells vs the DX7 and glass bells, the sitar vs the existing sitars.
- **Engine additions, stored per preset (no new controls):**
  - **Self-oscillating filter mode** for resonance above 1.0, used by the Acidcore Meltdown and the Whistle. Negative damping is limited by tanh, so the filter sings on its own and stays bounded.
  - Smoothed trance-gate mask
  - Legato glides
  - Per-step resonance jitter
- **Effects left to Mosaic's FX bus:** chorus (Euphoria, Brass, Sitar), phaser (Theremin, Nebula) and halls (Temple Bell).

## 029 changes (Stage II: psy engine, batch 1)
- **One shared psy engine**, with each preset stored as a set of settings. It covers:
  - PolyBLEP saw, square and pulse
  - phase reset on every trigger
  - pitch envelopes (semitone, multiplier, sag, damped "boing", 3-octave drop, additive Hz), tape wow and flutter
  - 2- and 3-operator FM with decaying or swelling index, hard sync and ring mod
  - the supplied ZDF state-variable filter (LP, BP, HP and notch, saturated feedback), serial and parallel paths, formant banks
  - shapers: tanh, wavefold, hard clip, asymmetric, atan, jivari
  - bitcrush and downsample, comb, Karplus and dub-echo resonators
- **Built-in 16-step sequencer.** A held note plays the preset's pattern in time with the BPM: off-beats, Euclidean, break grids and ratchets. Scales: Phrygian Dominant, Bhairav, Hungarian Minor, Locrian, Whole Tone, Chromatic, Minor Pentatonic, Lydian, natural minor. Notes are seeded, with random octaves, glides and velocity accents. Multi-layer presets can duck one layer under another.
- **Lock psy pattern** keeps one preset's rhythm while you switch sounds. **Mutate notes** steps to a new seeded note sequence.
- **Entries 153–161:**
  - Laser Grid Zap
  - 303 Acid Squelch
  - Sub-Drop Psy-Kick
  - Rolling K-B-B-B Low End
  - Off-Beat Rubber Pluck
  - Swamp Frog FM Croak
  - Tape-Wobble Dub Chord
  - Reese Neuro-Wobble
  - Cosmic Radio Telemetry
- **Each preset sets its own BPM and root.** The coefficient sets intensity (FM index and filter envelope); 0.5 plays the preset as specified.
- **Long effects stay in Mosaic's FX bus:** reverb, chorus, phaser, ping-pong, the stem exporter and the lookahead sequencer.
- **Filter note:** the supplied ZDF filter stays bounded at any resonance and rings for a long time above 1.0, but it doesn't truly self-oscillate.

## 028 changes (Alpha 001 integration)
- **Cross-functional outputs.** Five new modulation destinations: gate, filter, scan (moves the target's coefficient and the harmonic-morph carrier), feedback (bounded at 0.78) and pan. The 17 original identities send Alpha 001's own field maths wherever it defines that output, and their own control curve everywhere else. Every other preset sends its control curve.
- **Shared inversion.** One header slider that mirrors the cycle phase (0 = off, 1 = fully inverted). It acts on anything driven by the cycle: modulators, identities and Alpha variants. Entries that run on their own clocks (most expressions, temporal formulas, signature voices) are unaffected.
- **Carrier sources.** Harmonic morph, additive and formula-only join the waveform list. Like the existing carriers, they shape the 17 identities and blend in as depth drops below 1. Formula-only silences identity 11, which is a pure gate on the carrier.
- **Alpha 001 identity variants.** A Variant selector (027 / alpha) on identities 1–17 plays the Alpha 001 version. Identities 1 and 12 are the same maths in both versions at depth 1, so they differ only once depth is lowered.
- **Alpha 001 patches.** A selector under the preset list loads Alpha's start-up patch (Aether on scan, Liquid Fractal generating, Echo Chamber on gate, Dub Recursion on feedback; harmonic morph, 124 BPM, A2) and an audition patch for each of the 17 identities, set up the way Alpha's "Audition alone" did. The four control-only identities (Spectral Migration, Dub Recursion, Echo Chamber, Accelerando) play over the harmonic-morph carrier, routed to filter, feedback, gate and gate. The patches sit outside the 152 entries, so no index moves.
- **Mix: Instances / Average / Both.** Instances is the 027 behaviour, where each generator stands on its own. Average is Alpha 001's way: carrier and formula are averaged, and generators share the level. Both is an even blend. Loading a patch switches Instances to Average and leaves Both as it is.
- **Cycle up to 1024 beats** (was 256), as in Alpha.
- **Scan bends the FM carrier** too, as in Alpha. With nothing on scan, the FM carrier is unchanged.
- The rack shows the Alpha name next to any identity set to the alpha variant.
- Alpha 001's front-end GUI was not used.

## 027 changes (Stage I)
- **Names, sounds and settings realigned.** In 026, six "5-second" temporal variants had been inserted at 127–132. That shifted every signature voice's name by six. Entries 147–152 played a plain sine, and the settings and inspector text were misaligned too. Signature voices are now 127–146 (808 = 140 … Solar Aurora = 146), and the six temporal variants are 147–152, playing as temporal formulas.
- **Lighter signature voices.** The saw and formant harmonics are generated by rotation, and the helpers are no longer rebuilt on every sample. Alpha Juno Hoover went from about 72% to 18% of a CPU core, Astral Supersaw from about 39% to 12%. Output is sample-identical.
- **Trajectory for every preset.** The engine reports each instance's slow line, fast line and envelope. The display draws that live, with a simulated preview before any sound. Fixed rates inside formulas are read from the formula itself. A future model can report its own cycles via `st.tz` (slow) and `st.tg` (fast).
- **Mosaic styling.** Panels, headings, controls and the temporal-engine heading now match Mosaic. The 026 layout is unchanged.

## Verification
**030:** entries 1–152 are sample-identical to 027 and entries 153–161 to 029, in all three modes. All 35 new presets render with no NaNs, peak level-matched, follow their patterns, and cost at most 7.6% of a core each.

**029:** entries 1–152 are sample-identical to 027 in all three modes. The 9 psy voices render with no NaNs, peak at the same level as the signature voices, follow their step patterns, and cost about 3–5.5% of a core each.

**028:** all 152 entries are sample-identical to 027 in all three modes with the new controls at their defaults. Every new destination, carrier and Alpha variant was rendered with no NaNs and bounded peaks, and checked live in AudioWorklet.

**027:** All 152 entries render offline in all three modes (Performance, Integration, Foundation) with no NaNs and no errors. Entries 1–126 are sample-identical to 026. The trajectory work is reporting only: audio is sample-identical before and after it.

## Known
- **Entry 65 (Polyrhythmic Dub Chord Stab)** is silent in Foundation mode at the default coefficient of 0.5: `max(0, sin(3πz)·sin(5πz))` = 0.
- **Entries 122–126** use hand-written revised models in Performance and Integration modes. Macro and grain don't drive them; the trajectory shows their own beat-locked cycles.
- **To review by ear:** 808 vs French House (both deep sub basses) and DX7 vs Kalimba (both tines).

## Integration notes (Stage III)
- **Trial 35 (`mosaic-formula-trial-35.html`, built by `build_trial35.py`):** the complete Formula | Theorem engine inside Mosaic, wired like WAVE (TABLE).
  - **Engine and interface:** the Lab 032 engine and interface run unchanged in content on the FORMULA › ENGINE page. The interface sits in its own shadow root, so neither side's styles leak.
  - **Content:** all 196 sounds, plus the Alpha 001 patches as numbered presets 197–214 ("Alpha: …"). The rack, the temporal and psy engines, Lock and Mutate, the trajectory, the spectral laboratory and the inspector are all included.
  - **Playing:** Mosaic's keyboard, MIDI, SEQ and arpeggiator play it, timed to each note's scheduled time. It follows Mosaic's BPM, and choosing a Formula preset sets Mosaic's tempo (60–180, as Mosaic's own BPM buttons do).
  - **Output:** into Mosaic's FX bus, compressor, limiter and master.
  - **Layers:** plays layer A, B or A + B, and BLENDs with or REPLACEs the layer's oscillators and wavetable.
  - **Voices:** 1–8, each a complete engine, so every preset keeps its behaviour.
  - **Presets:** saved inside the Mosaic preset (`formulaLab`). Presets without it load with Formula off.
  - **Checks:** static identical outside 13 marked blocks; tier 1 699/699; tier 2 263/263. Forest Canopy Choir was added to the Chrome-unstable list: the live page itself varies by 20 dB on it.
  - **Layer source:** the trial 34 layer source is kept under FORMULA › LAYER SOURCE.
- **Trial 34 (`mosaic-formula-trial-34.html`, built by `build_formula_trial.py` from the live page):** Formula as a poly source in Layer A and B, beside oscillators 1–3 and ahead of the layer's filter, envelopes and pan.
  - **What it plays:** the 17 identities and the Foundation forms of models 18–111.
  - **Matrix:** three destinations (Formula Coef, Depth, Level) and three sources (Formula Cycle, Beat, Wave). Cycles follow Mosaic's BPM.
  - **Interface:** a FORMULA tab.
  - **Checks:** static check identical outside 11 marked blocks; tier 1 699/699 sample-identical; tier 2 264/264 within Chrome's noise.
  - **Plugin:** web only for now. The plugin ignores the formula field until the C++ port.
- **Lab-only parts:** the Keys card and its Root header. Mosaic's own keyboard, octave/pitch controls and SEQ drive Formula's note input.
- **Lab-only test tools:** Audition modes, Test tone, Panic and the spectral monitors. Mosaic has its own transport, scope and spectrum.
- **Carried into Mosaic:**
  - the library and presets, including the Alpha 001 patches and the psy engine
  - the instance cards (knobs, segmented buttons, folding)
  - the trajectory display
  - Lock pattern / Mutate

## Next
- **Stage II:** expand the library.
- **Before Stage III:** a test harness proving Mosaic's engine output is bit-identical with Formula switched off.
- **Stage III:** native integration into Layers A and B.
