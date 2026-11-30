# Mosaic bit-identical harness

Proves that a Formula build of Mosaic sounds **exactly the same as the live Mosaic when Formula is switched off**.
This is the safeguard agreed before Stage III: *Mosaic engine output must be proven bit-identical with Formula off.*

The harness has three checks. A trial page must pass all three before it can go live.

## 1. Static check: `statcheck.py`
Every Formula addition is wrapped in markers: `/*F{*/ … /*}F*/` in code (including inside the worklet source) and `<!--F{--> … <!--}F-->` in HTML.
Once those blocks are removed, the trial page must be **byte-identical** to the live `index.html`.
Any change to Mosaic's own code, however small, shows up here.

    python3 statcheck.py live/index.html trial/index.html

## 2. Tier 1, the audio engine (Node): exact
- **What it renders:** `mrender.mjs` decodes Mosaic's own `WORKLET_SOURCE` (the `mosaic-voice` processor) from a page and renders every preset offline:
  - all 699 presets in Mosaic's ▶ catalog, from the exact state each sends to the audio engine (`states.json`)
  - a fixed note script on Layer A and B: overlapping notes, releases, a high accent note
  - 2.5 s per preset at 48 kHz
- **Randomness:** seeded with mulberry32, the same generator and seed as the plugin's `compare_voice.py`.
- **Coverage:** voices, both layers, the 16 LFOs, the modulation matrix and the in-engine effects (sidechain, psy gate, reso comb, envelope filter, granular). That's every place Formula's code goes in.
- **Repeatable:** identical run to run, so the rule is **every preset's sha1 must match**.
- **Cross-checked with the plugin:** the same renders match the plugin's C++ voice engine (`tests/render_voice.cpp`) at 0 to 3e-14. So this tier also anchors the later C++ port.

```
node mrender.mjs live/index.html states.json base.json  (or runall.sh for both CPU cores)
node mrender.mjs trial/index.html states.json trial.json
python3 compare.py tier1 base.json trial.json
```

## 3. Tier 2, the whole chain (Chrome): within Chrome's own noise
- **What it renders:** `fchain.py` opens the real page with `AudioContext` replaced by an `OfflineAudioContext`, then renders the complete graph:
  - the voice worklet
  - the wavetable engine
  - the FX bus (drive, phaser, delay, reverb, shimmer, air, DJ filter, crush, chorus, tremolo)
  - compressor, limiter and master
- **Coverage:** 274 presets: all 213 wavetable presets plus every 8th of the rest (`tier2.json`).
- **Setup per preset:**
  - a fresh page
  - the exact captured state (`fullstates.json`)
  - randomness seeded on the page and in the worklets
  - the sequencer, timers and animation frames stopped
  - the render paused after 256 samples so the audio thread receives every message
- **Why not exact:** Chrome's offline render doesn't fully repeat itself, because its convolution reverb runs on a background thread. Two renders of the **same** page differ by up to about 1e-4, around 80 dB below the signal. The plugin's `compare_fx.py` hits the same thing.
- **How the noise is handled:** `compare.py noise` measures it per preset from two baseline runs. `compare.py tier2` then passes a trial only if every preset stays within that noise and below −60 dB.

```
run_t2.sh <dir> index.html baseA 8791 ; run_t2.sh <dir> index.html baseB 8792
python3 compare.py noise /tmp/mh/baseA /tmp/mh/baseB noise.json
run_t2.sh <trialdir> index.html trial 8793
python3 compare.py tier2 /tmp/mh/baseA /tmp/mh/trial noise.json
```

## Tolerance (tier 2)
- **Pass:** a preset passes if it's identical, or differs by less than −66 dB (about 0.05%, or 0.004 dB), or stays within its own measured Chrome noise.
- **Retries:** failures are re-rendered twice (`tier2_trial.sh`), and the preset passes if any render is within tolerance. Real changes fail every time.
- **Left out of tier 2:** 10 presets that Chrome itself can't render the same twice, listed in `tier2_excluded.json`. They're shimmer, granular and wavetable-blend pads where the voice engine frequency-modulates the wavetable oscillators across the audio graph. Tier 1 still checks their engine sound exactly.

## Proof that the harness works (30 November 2026, live = trial 33)
| Check | Harmless marked Formula placeholders | 0.002% engine mix change, unmarked | 0.1% master-gain change, unmarked |
|---|---|---|---|
| Static | pass (3 marked blocks) | **caught** | **caught** |
| Tier 1, engine (exact) | 120/120 identical | **caught on 120/120** | 120/120 identical (outside the engine, as expected) |
| Tier 2, full chain | 264/264 pass | — | **caught on 60/60** (−60 to −20 dB) |

**Baseline:**
- Tier 1: all 699 presets render with no errors or NaNs (157 wavetable presets are silent in this tier, because their sound comes from the main-thread wavetable engine).
- Tier 1 matches the plugin's C++ voice engine at 0–3e-14.
- Tier 2: two runs of 271 presets; 104 repeat exactly, and the rest stay within the noise measured for each preset.

## Files
| File | What it is |
|---|---|
| `capture.py` | Recaptures `states.json` and `fullstates.json` from a page |
| `mrender.mjs`, `runall.sh` | Tier 1 |
| `fchain.py`, `run_t2.sh`, `tier2_trial.sh` | Tier 2 |
| `compare.py` | `tier1`, `noise`, `tier2` |
| `statcheck.py` | The static check |
| `baseline/` | Tier-1 hashes (`tier1_trial33.json`), tier-2 noise (`noise.json`), the tier-2 preset list and exclusions, and the gzipped captures |

The scripts work in `/tmp/mh`: copy this folder there and gunzip the captures. Then rebuild the tier-2 list:
`python3 -c "import json;F={x['i']:x for x in json.load(open('fullstates.json'))};json.dump([F[i] for i in json.load(open('baseline/tier2_ids.json'))],open('tier2.json','w'))"`
and split it into `t2a.json` and `t2b.json` (first and second half). The tier-2 baseline audio (about 250 MB) isn't committed. Regenerate it with `run_t2.sh` (two runs, about 25 minutes).

## Captures
`states.json` (the state each preset sends to the audio engine) and `fullstates.json` (the full page state) are captured from the live page by stepping through every preset with Mosaic's own ▶ button. See `capture` in the session notes. Recapture them whenever the live preset bank changes.
