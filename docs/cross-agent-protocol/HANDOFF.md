# Handoff: where the work stands

Update this at the end of every session (see [README.md](README.md) §5). Newest first.

## Claims

| Trial / task | Claimed by | Since | Branch |
|---|---|---|---|
| Trial 61: drums & voicing (Elements): build done, sign-offs pending | Claude (cloud session) | 2026-12-14 | `trial-61-drums` (web) |
| Trial 62: ORB preset corners: build done, sign-offs pending | Claude (cloud session) | 2026-12-14 | `trial-62-orb-corners` (web) |

## Pending sign-offs (run early in a fresh usage window: README §4)

| Trial | Checks | Why they apply |
|---|---|---|
| 61 | Tier 1 (harness) | The voice worklet's matrix (route 11) gained three Elements slots, HEAT / DAMP / HIDE. |
| 61 | States recapture + Tier 2 | New factory presets (4 Mosaic, 2 Elements) change the preset bank. The FX bus is untouched, so Tier 2 is optional. |
| 61 | Plugin parity (Elements C++) | Every DV change in `elements-dsp.js` must be ported and compared. |

## Live now

- **Web:** trial 60 (ORB engine morph pad). `index.html` on `main` is the trial 60 build from before the 02:34 Dec 13 changes, so bounce works. PR #7 (`golive-trial-60`) has been superseded by the owner's own upload.
- **Plugin:** v0.1.0.116 (`main`). The ORB hears every state; path, pad and ORB ON work.

## In progress: trial 61, Resonant Elements drums & voicing (tag `DV`)

Sources: `formula-lab/elements/` (`elements-dsp.js`, `elements-controller.js`, `page-builder.js`, `presets.js`, `mosaic_drums.js`, `formula_drums.json`). Build: `python3 formula-lab/build_trial61.py`. It checks that stripping DV gives trial 60.

**Done:**
- **The frame / shamanic drum's high click is gone.** The skin slap's noise no longer leaks above 2 kHz. `bright: 1` gives trial 60's voicing exactly.
- **CONDITIONS panel (skin drums):**
  - HEAT, DAMP (param `wet`) and HIDE (deer … buffalo), physics √(tension/mass).
  - FUR switch.
  - BACK: open / brace / lacing / rattles.
  - BODY's old DAMP now reads MUTE.
- **Re-voiced drum** (default; BRIGHT gives the old one):
  - the (0,1) mode dies first and the higher modes hum on
  - open-back roll-off
  - Bessel J_m strike weights over a mallet-sized patch
  - per-hit scatter
  - velocity changes the stroke (accents to the rim)
  - a re-hit damps the ring
  - uneven-hide mode pairs
  - hand PRESSURE raises the pitch and damps
- **Matrix and SEQ:** HEAT / DAMP / HIDE are mod-matrix destinations (worklet slots 17–19) and SEQ knob lanes. "Elements Damp" reads Mute.
- **Elements presets:** Shamanic Drum — Meditative Pulse; — Journeying (hold a key: a roll at about 4.5 hits/s).
- **Formula library:** 3 drum formulas appended (#1060–1062, after the matrix; `MXE` closes the matrix range).
- **Mosaic factory (Percussion):**
  - Shamanic Heartbeat — Meditative Pulse; — Journeying (MOSAIC oscillators)
  - Shamanic Heartbeat — Formula Drum
  - Shamanic Tribal Journey — Formula Drum
- **Tests, all passing:**
  - `formula-lab/elements/tests/page_cond.py`, `page_bq61.py`, `page_mdrums.py`
  - the regression (every instrument, bright = trial 60, sample for sample)

**Also done (build complete, `trial-61-drums` at 2604f1f):**
- **ENHANCE panel:** LOW 808 / KICK / SUB / BASS + amount, SKIN, PRESENCE, WARMTH, TAIL. All flat by default; SEQ lanes.
- **ROOM reshape in SPACE:** REVERB, DECAY, ECHO, TONE. These scale each room's own preset; the middle is the room exactly. SEQ lanes.
- **Drone flute and triple drone flute:** a melody pipe plus 1 or 2 drone pipes on one breath (DRONE 1/2: tonic / oct / fifth / off; DRONE LVL). 4 presets.
- **Hand PRESSURE on the re-voiced skin:** raises the pitch, damps.
- **Tests, all passing:** `page_cond.py`, `page_drone.py`, `page_bq61.py`, `page_mdrums.py`. The regression (`work/cond_test.js`) is 81/81 identical with BRIGHT.

**Left for trial 61:**
- The pending sign-offs above: run them early in a fresh window.
- The plugin port.
- Go-live, with the owner's OK.

## Trial 62: ORB preset corners (tag `PC`): build done

Built from trial 61 by `formula-lab/build_trial62.py`. It checks that stripping PC gives trial 61.
- **PRESETS ON:** one engine's preset in each corner. Numbers glide by equal-power shares; everything else comes from the leading corner.
- **Corner cards:** LOAD / CAPTURE / CLEAR.
- **ORB ON is untouched**, so the plugin needs no C++ change.
- **Example:** ORB — Shamanic Drum Zones.
- **Tests:** `formula-lab/orb/tests/page62.py` and the trial 60 ORB test on trial 62 both pass.
- **Pending sign-offs:** the states recapture (a new factory preset). Tier 1 doesn't apply: the worklet is untouched.

## Queue

2. **Trial 63: a modal membrane source in the Formula engine.**
   - It shares the Elements membrane core; z / SCAN is the strike radius.
   - Fixes from the review of the proposed `ModalMembrane` class:
     - Bessel orders `[0,1,2,0,3,1]`
     - accurate J_m, not the short series
     - a smooth strike: no 0 ms impulse into the real part
     - the engine's own maths
3. **Later:** several instances of each engine (owner: "if possible").

## Decisions the owner has made

- **Brightness:** re-voice by default, with the old voicing kept behind BRIGHT.
- **Drone pipes:** selectable.
- **Room:** an automated preset per room, with the option to reshape it.
- **CONDITIONS:** HEAT · DAMP · HIDE, with all hides (deer, goat, calf, elk, horse, buffalo).
- **Drum physics:** everything proposed: decays, open back, uneven hide, FUR, BACK.
- **Go-live checks:** depend on the usage ceiling. Skip when needed, and say so.
