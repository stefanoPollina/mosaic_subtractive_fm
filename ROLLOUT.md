# Shared handoff

Codex, Claude and Copilot read this before editing and update it at the end of a feature or session (AGENTS.md; detailed rules in `docs/cross-agent-protocol/README.md`). Newest first.

## Claims

| Scope | Claimed by | Since | Branch |
|---|---|---|---|
| Trial 61: Elements drums & voicing. Build done, sign-offs pending. | Claude (cloud) | 2026-12-14 | `trial-61-drums` |
| Trial 62: ORB preset corners. Build done, sign-offs pending. | Claude (cloud) | 2026-12-14 | `trial-62-orb-corners` |

## Live now

- **Web:** trial 60 (ORB engine morph pad). Root `index.html` on `main` is the trial 60 build from before the 02:34 Dec 13 changes, so bounce works.
- **Plugin:** v0.1.0.116 (`MOSAIC_PLUGIN` `main`).

## Active Feature

**Trial 61** (tag `DV`): Resonant Elements drums & voicing. Built by `formula-lab/build_trial61.py` from trial 60. Sources are in `formula-lab/elements/`.

- **The high click is fixed:** the skin slap's noise no longer leaks above 2 kHz. BRIGHT gives trial 60's voicing exactly.
- **CONDITIONS panel (skin drums):**
  - HEAT, DAMP (param `wet`) and HIDE (deer … buffalo)
  - FUR switch
  - BACK: open / brace / lacing / rattles
  - BODY's old DAMP now reads MUTE
- **Re-voiced skin:**
  - the (0,1) mode dies first and the higher modes hum on
  - open-back roll-off
  - Bessel strike weights
  - per-hit scatter
  - velocity changes the stroke
  - a re-hit damps the ring
  - uneven-hide mode pairs
  - hand PRESSURE
- **ENHANCE panel:** LOW 808 / KICK / SUB / BASS, SKIN, PRESENCE, WARMTH, TAIL. Flat by default.
- **ROOM reshape in SPACE:** REVERB, DECAY, ECHO, TONE. The middle is the room exactly.
- **Drone flute and triple drone flute:** a melody pipe plus 1 or 2 drone pipes on one breath.
- **Matrix and SEQ:** HEAT / DAMP / HIDE are mod-matrix destinations (worklet slots 17–19). Everything new has SEQ knob lanes.
- **Presets:**
  - Elements: 2 drum presets and 4 drone-flute presets.
  - Mosaic factory (Percussion): Shamanic Heartbeat — Meditative Pulse / — Journeying / — Formula Drum, and Shamanic Tribal Journey — Formula Drum.
  - BQ rows 1060–1062 appended after the Matrix: Bessel Frame Drum, Trance Pulse, Heartbeat Lub-Dub.

**Trial 62** (tag `PC`): ORB preset corners. Built by `formula-lab/build_trial62.py` from trial 61.
- **PRESETS ON:** one engine's preset in each corner (MOSAIC layers, WT, FORMULA or ELEMENTS). Numbers glide; the rest comes from the leading corner.
- **Corner cards:** LOAD / CAPTURE / CLEAR.
- **ORB ON is untouched**, so the plugin needs no C++ change.
- **Example:** ORB — Shamanic Drum Zones.

## Locked Modules

- `ContinuumRecorder`, `HelixBank` and `wt-late` are untouched by trials 61 and 62.
- `MosaicORB` changes only inside PC blocks (trial 62).
- The voice worklet changes only inside trial 61's DV blocks: the three XI slots.

## Completed Steps

All tests pass:
- **Trial 61:**
  - the strip check
  - every Elements instrument with BRIGHT renders identical to trial 60
  - `formula-lab/elements/tests/page_cond.py`, `page_drone.py`, `page_bq61.py`, `page_mdrums.py`
- **Trial 62:**
  - the strip check
  - `formula-lab/orb/tests/page62.py`
  - `page60.py` run on trial 62

## Pending sign-offs (run early in a fresh usage window)

| Trial | Checks | Why they apply |
|---|---|---|
| 61 | Harness Tier 1 | The voice worklet's mod matrix gained three Elements slots. |
| 61, 62 | States recapture (and Tier 2: optional, since the FX bus is untouched) | New factory presets change the bank. |
| 61 | Plugin parity (Elements C++) | Every DV change in `elements-dsp.js` must be ported and compared. |

## Queue

1. The trial 61 and 62 sign-offs above, then go-live, with the owner's OK.
2. **The plugin port of trial 61.** Release only with the owner's OK.
3. **Trial 63: a modal membrane source in the Formula engine.**
   - It shares the Elements membrane core; z / SCAN is the strike radius.
   - Use Bessel orders `[0,1,2,0,3,1]`, accurate J_m, and a smooth strike (no 0 ms impulse into the real part).
4. **Later:** several instances of each engine.

## Owner decisions

- **Brightness:** re-voice, with BRIGHT keeping the old voicing.
- **Drone pipes:** selectable.
- **Room:** an automated preset per room, plus reshape.
- **CONDITIONS:** HEAT · DAMP · HIDE, with all six hides.
- **Drum physics:** every option proposed.
- **Go-live checks:** scaled to the usage ceiling. Heavy sign-offs early in a window. If he questions a sign-off, ask once whether he's sure.

## Next Agent Action

Early in a fresh usage window, run harness Tier 1 on `formula-lab/mosaic-formula-trial-61.html` against the live `index.html`, and record the result here.
