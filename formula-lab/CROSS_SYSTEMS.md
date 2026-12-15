# Cross-operable systems — who drives what (as of trial 65)

Several controllers can now write to the same engine at the same time. This map says what each one writes, where they meet, and the house rule for each meeting point. Keep it current with each trial (AGENTS.md: "Trials, go-live and sign-offs").

## The controllers

| Controller | Writes | Engines | Rate |
|---|---|---|---|
| SEQ (step sequencer) | note on/off; knob lanes (AUTO_DESTS) incl. `rSel`, `rhythm`, `rHuman` | all | per step |
| Mod Matrix | offsets on top of the current value (XI slots 17–19: elheat, elwet, elhide) | Mosaic, Formula, Elements | audio/block |
| ORB orbit / attractors | the XY point; the point's mapping | all | per frame |
| ORB PRESETS (corners, t62) | numbers morphed between four corner patches; `PC_KEEP` + non-numbers from the leading corner (rhythm arrays are in `PC_KEEP`, t63) | the selected engine (`pc.engine`) | per frame |
| MACRO XY SOUND pad | macro `m` targets | Mosaic | on drag |
| Elements RHYTHM (t63) | its own strikes to the ms, inside the worklet, locked to the SEQ beat | Elements (struck) | sample-accurate |
| Elements PHRASE (Didj-Speak) | breath/voice steps | Elements (breath) | per SEQ step |
| Session TIMER / CALLBACK (t63) | stops the rhythm / fires the callback roll | Elements | once |

## Meeting points and house rules

1. **ORB PRESETS vs SEQ knob lanes (same Elements key).** *Rule:* a key with a live SEQ lane belongs to the lane; the morph leaves it as it is and morphs the rest. Done in t63 (`__orbLaneHold`, every engine, deep Mosaic paths too). Test: `orb/tests/page63_lanehold.py`.
2. **ORB PRESETS vs other hand-held controls on the same engine** (BANK XY morph pad, knobs). While the ORB point moves, the morph rewrites that engine's numbers every 50 ms, so a hand move only lasts while the point is still. *Rule (for now):* the ORB owns a PRESETS engine while it moves; lock a key you want to keep by giving it a SEQ lane. **To check (t64):** which keys the BANK XY morph pad writes, and whether to grey it out while PRESETS is on.
3. **Mod Matrix vs ORB morph.** Compatible: the matrix adds its offset to whatever the morph wrote. No action.
4. **RHYTHM vs PHRASE.** No overlap: RHYTHM is for struck instruments only and its band is hidden for breath and particle ones; PHRASE is breath only.
5. **RHYTHM vs SEQ notes.** With RHYTHM on, the SEQ step sets the beat (`sync`) and the key held sets the pitch; the controller's `seqStep` note path is off (`!S.rhythm`). Test: `page_rhythm.py`.
6. **RHYTHM vs REPEAT (hold roll).** Strokes force `repeat = 0`. The *Journeying* hold-roll preset does roughly what Journey Pulse does; both are kept: the roll is free-running, the rhythm is on the grid.
7. **ORB corners carrying rhythms.** The leading corner's rhythm is taken whole (never morphed); the HUMAN, heat and hide around it morph. Test: "ORB — Elemental Drum".
8. **SEQ `rSel` lane vs the RHYTHM menu.** The lane switches the rhythm only when the same write doesn't also name one (the menu wins). Fixed in t63.
9. **ENHANCE strips (t64) vs everything that writes the ENHANCE dials.** The dials on SETUP are the strip of the instrument playing; SEQ lanes, the Mod Matrix and ORB morphs move that strip. When a write changes the instrument, the leaving one keeps its dials and the arriving one gets its own back (flat the first time), except a dial the same write moved (a preset, an ORB corner) — that wins.
10. **STEP SEQUENCER vs the RHYTHM text (t64).** One pattern, two editors: the grid writes STEPS text, typing still works, the library still loads. A BEATS rhythm opens in the grid spread over a common step and turns into STEPS on the first grid edit.
11. **GHOST generator vs written ghosts.** GHOST only fills slots with no written stroke; written fingertip ghosts don't block it.
12. **ORB mix vs PRESETS-only patches (fixed t65).** Loading a preset-corners patch (ORB mix off) right after an ORB-on one left every engine at the last ORB mix (a corner could come out near silent); the engines now go back to full, as when ORB goes off.
13. **Plugin.** The host sends `sync` only while PHRASE is on; it must also send it while RHYTHM is on. **To do:** the t63 C++ port.

## The owner's ideas: where they went

| Idea | Status |
|---|---|
| Journey Pulse, Heartbeat, Callback, Gallop, 6/8, 5/4, 7/8, Accelerando, syncopation, call & response | t63 library (14) |
| Articulation zones (centre/edge/rim/muted) | t63 stroke names place the strike |
| Humanize in ms; session timer; auto-callback | t63 |
| Binaural / ambient drone layer | t63 "Shamanic Journey Session" (Formula tanpura drone under the drum) |
| Elemental corners on the ORB | t63 "ORB — Elemental Drum" |
| Multi-drum polyrhythm | needs several Elements instances: later |
| Didj-Speak to the ms (micro-tonal breaths, voice pulses) | next: reuse the RY ms parser for PHRASE |
| Formula modal-membrane source | later |
| The multi-agent nodal workflow | later |
