# ORB (trial 60)

Mosaic's engines on a pad. Each corner is an engine (MOSAIC, WT, FORMULA, ELEMENTS) playing whatever is loaded into it; ORB ON makes
every engine play every key (BLEND) and the point mixes them at equal power. Drag the point, or turn ORBIT on and it travels by itself
around the X / Y point, locked to the SEQ.

Paths (orb-core.js): circle, figure 8, Lissajous 3:2, star, rose; Archimedean, Fermat, Vogel (sunflower, along its 21 arms), Doyle,
hyperbolic, logarithmic, helix, Nielsen (ci / si by Simpson steps), Doppler and galactic spirals; Lorenz, Rössler, Aizawa and Thomas
attractors; Chaos; a drawn path; a wavetable (12 of its frames stacked as a 3D waterfall). TILT shows the 3D ones; ROTATE, SIZE,
DIRECTION (forward, reverse, ping-pong), DIVISION (one loop), CHAOS (a wander on top). MOTION: SMOOTH, or SEQ STEPS (one point on the
curve per step, gliding by GLIDE, until the loop comes round).

How it plays: one gain after each engine's output, set 30 ms ahead every 15 ms (orb.js). The arithmetic is own sine / exp, no
Math.random: a beat lands on one spot whatever the update rate (the attractors re-run their last 64 loops after a jump), so the
plugin can follow the same path. State: `state.orb` (presets and projects carry it; a patch without it keeps the ORB that is on).
SEQ knob lanes: ORB X, Y, SIZE, ROTATE, TILT, CHAOS.

Files: orb-core.js (paths, gains), orb.js (the engine gains, the beat, ORB ON / OFF), orb-page.js (the page), orb.css.
Build: `python3 ../build_trial60.py` (every addition is an OR block; without them the page is trial 59 byte for byte).
Tests: `node tests/orb_core_test.js` (every shape in both motions, gains), `python3 tests/page60.py` (the page in Chrome).
