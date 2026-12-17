# Trial 74 · ORB FX — a concept, not for live

**Status:** prototype concept, kept for later revising. Not a go-live candidate.

**Why it is parked:** it works, but it borrows Mosaic's one ORB. While the FX STARTER is on, ORB morphs the FX bus,
and its usual job (morphing an engine's presets) is lost. ORB FX goes ahead as a stand-alone effect with its own
ORB (see the product roadmap). This trial stays as the proof that the morph works.

## What it does (tag OX, built from trial 72 by `build_trial74.py`)

- **Preset Corners gains an FX BUS engine** (`x`). The four corners hold whole FX setups: Bus scenes
  (Dub Space, Ambient Wash, Lo-Fi Tape, …), Dry, or saved presets' FX.
- **`fxMix`** (`orb/orb.js`) blends the four setups with ORB's corner shares. An effect on in some corners and off in
  others fades its mix, wet or level with the share of the corners that use it, and switches off only at zero.
  Its other settings come only from the corners where it is on. Bit-depth values are rounded.
- **FX STARTER** (`orb/orb-page.js`): one button sets ORBIT on and loads Dry, Dub Space, Ambient Wash and
  Lo-Fi Tape into the corners, on its own row: "ORB FX · MORPH THE FX BUS".
- **Tracer fix:** the dot and its line now draw when only PRESETS ON is lit (a trial 62 bug). This fix is worth
  taking into Mosaic on its own.

Removing the OX blocks gives trial 72 byte for byte.

## Ideas for revising it in Mosaic later

- **Two, three or more ORB instances in Mosaic.** Each ORB gets its own target (an engine's presets, the FX bus,
  a layer, the step lanes), its own path, size and clock, and its own pad view. Then the FX-bus ORB no longer
  takes over the preset ORB, and the conflict that parked this trial goes away.
- Points to settle then: how the instances are shown (tabs, a stacked view, small pads beside one large one),
  whether one can follow another (locked, offset, or at a ratio), saving them in a patch, and CPU on the
  plugin.
- The ORB FX work (stickings, throws, echo chains, sequenced filtering) can come back into Mosaic through
  a second ORB, without changing the first.
