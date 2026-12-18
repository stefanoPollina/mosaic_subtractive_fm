# Claude role

Own architecture review, DSP math and load-order safety.

# Continuum Mosaic development protocol

Open the root `index.html` to run the instrument. Its inline CSS, scripts, embedded worklet sources and late prototype hooks form one application. The trial pages, Formula Lab snapshots and backups are separate entry points. Follow the active code path before changing a similarly named function.

## Module ownership

| Boundary | Responsibilities and integration |
| --- | --- |
| `ContinuumRecorder.create` | Owns REC controls, frame-timed stereo capture, MIDI observation, takes, overdubs and export. Use its injected engine, sequencer, gesture and tempo callbacks. Keep synth voices and scheduling in the engine. |
| `initFormulaLab(root, bridge)` | Mounts the Formula Lab in its shadow root and exposes `window.MosaicFormula`. Owns equations, BQ voices and racks, preview and its own worklet. Use `formulaBridge()` for context, tempo and routing. Its engine output can feed the gate or master. |
| `window.MosaicORB` | Owns ORB motion, path state, per-engine gain taps and analysers. Preserve each tap's original downstream destination and state restoration through `applyState`. |
| `HelixBank` | Owns versioned user presets in IndexedDB `HelixSynth`, revisions and bank import/export. Preserve stable IDs, history, bundled factory presets and compatibility with existing local saves. |
| `Engine` and root mount | Own context lifecycle, BANK voices, layer state, worklet registration, FX, master graph and integration with keyboard/MIDI and the sequencer. Keep feature-specific UI and persistence with their owners. |

## Boot and audio

Mount runs before the inline `wt-late` script wraps `Engine.prototype` methods including noteOn and noteOff. Later formula hooks also wrap the chain. An instance wrapper installed during mount can shadow later prototype changes. Keep the recorder's guarded `attachRecorderNoteObserver` at window load (once), or attach immediately when readyState is already complete. Bind the then-current methods, forward arguments, receiver and return values, and preserve scheduled time, layer and note identity. Smoke-test TABLE ONLY and BLEND on A and B, note release and panic with REC armed.

Initialize or resume WebAudio from a user gesture. Await module registration for the same context before constructing nodes. Use audio-context time/currentFrame and the context sample rate for scheduling. New or modified render paths must allocate nothing inside `AudioWorkletProcessor.process()`, including through helpers. Prepare buffers, compiled expressions and state outside rendering. Avoid slice, new arrays, per-block closures, logging and unbounded work. Existing capture flush slices chunks and posts objects, and bqVoice lazily compiles expressions and resizes an echo buffer. These are existing exceptions to address only in a scoped DSP change.

Keep recorder audition and overdub monitoring outside master capture. In REC, the selected master or microphone feeds the capture worklet. Take playback connects its BufferSource directly to `engine.ctx.destination`; this provides isolation without a named audition GainNode. Formula engine and WT instrument playback have their own routing. Trace each preview control before claiming isolation across the application. To verify REC, record a take, loop it, overdub with the synth silent and inspect the new layer alone for leakage.

## Layout

The desktop `.plugin` grid is 1280 by 820 CSS pixels with rows `58px 34px minmax(0, 1fr) 172px`. Preserve scaling and the mobile viewport override. Fit additions into the owning page. Reuse existing `.knob`, `.switch`, panel styles and theme variables such as `--accent`, `--accent-ink` and `--chassis`. Add a top-level panel only on explicit request.

## Formula Lab BQ data contract

The embedded BQ array contains records with these case-sensitive fields. Keep names unique because rack lookup uses the first exact match.

| Field | Meaning |
| --- | --- |
| n, e | Display/lookup name and expression string. Regular voices evaluate x and z. Temporal voices use the temporal evaluator. |
| p | Regular voice tuple [modulation, rate, attack, decay, sustain, repeat beats, pitch drop, MIDI root]. Observed BQ modulation codes are a, e, h, r, s and t. Preserve signed rate. Temporal rows use null. |
| x, g | Optional echo tuple [delay in beats, feedback, wet gain] or null, and numeric voice gain. |
| c, f | Category and family strings. Family participates in Matrix index calculation. |
| r, m, t | Register text, modulation guidance and playing tip. Empty strings display “Play anywhere”, “Coefficient / built-in motion” and an empty tip, respectively. |
| k | Numeric 0 for regular or 1 for temporal. Temporal profiles use [120,10,48]. Regular derived profiles use [120,max(1,rate<0 ? -rate : 16),MIDI root]. |

BQ0 is calculated from names.length. Matrix starts at the first “Boutique · Matrix”. Through trial 60 it was classified through the end of the names array; from trial 61, `MXE` ends it at the last Matrix row, so rows appended after it are ordinary voices. Preserve numeric references, family ordering and the Matrix grouping in blocks of 24. Its voicings are PURE, SUB, 5TH, WIDE, MIN7, PHI and articulations are PLUCK, SWELL, DRIFT, DUB. Check saved indices before inserting rows.

BQR is a separate keyed rack table. Each record has title t, wave, mix, MIDI root and an i array. Each i row is [name or numeric formula index, mode, destination, depth, cycle, level, coefficient, pan, direction]. Current racks use wave “harmonic morph” or “formula only”, mix “both” or “lab”, mode “generation” or “modulation”, destination “feedback”, “scan”, “depth” or “filter”, and direction “forward” or “ping-pong”. These are observed rack values. loadBqRack initializes on=true, target=0, tempo=120 and inversion=0, and reads root from the rack. Validate every string reference before auditioning a rack.

## Trials, go-live and sign-offs

The detailed rules are in `docs/cross-agent-protocol/README.md`. In short:

- **The owner decides what goes live.** Never edit root `index.html` on `main`, merge to `main`, push the plugin's `main` (that publishes a Release) or tag a release without his OK in the current conversation. Commit and push only when asked. Work on a branch.
- **A trial file comes first.** A change is built as `formula-lab/mosaic-formula-trial-NN.html` by `formula-lab/build_trialNN.py` from the previous trial, not by hand-editing a page.
- **Additions go in marked blocks**, tagged per trial: JS `/*F{*//*TAG*/ … /*}F*/`, HTML `<!--F{--><!--TAG--> … <!--}F-->`. Stripping a trial's blocks must give the previous page byte for byte; the build script checks this. Tags so far: RE, XI, BA, BM, MX, OR (60), DV (61), PC (62).
- **Saved patches keep sounding the same.**
  - Append BQ rows after the last one; never insert. Trial 61 closes the Matrix range with `MXE`, so rows after the Matrix are ordinary voices.
  - New engine parameters default to neutral: the old sound exactly.
  - Mosaic patches hold at most 8 mod-matrix routes.
- **Browser and plugin match.** DSP that the plugin also runs uses the engine's own deterministic maths (no `Math.random`; no per-sample `Math.sin`, `Math.cos` or `Math.exp` where the file has its own). C++ ports compile with `-ffp-contract=off` and have parity tests. The plugin's PluginEngine overrides `setState` and `noteOn`, so anything hooked there must also be called from `ui/bridge.js`.
- **Field names on shared voice objects are unique.** Check before adding `v.something`.
- **Elements drums stay dark.** Check new noise and buzz layers above 4 kHz against the previous voicing.
- **Go-live checks scale to the change and the usage budget.** Always run:
  - the build's strip check
  - `formula-lab/harness/statcheck.py`
  - a regression render of each engine touched
  - the trial's page tests

  Run harness Tier 1 when the voice worklet or the mod matrix changes, and Tier 2 when the FX bus, master or audio graph changes. **Heavy sign-offs run early in a fresh 5-hour or weekly usage window.** Otherwise list them under *Pending sign-offs* in ROLLOUT.md. Skipping is allowed; hiding it is not. Say so in the PR.
- **If the owner questions or overrides a sign-off,** ask once: "Are you sure?" Name what is skipped and what it guards against.
  - Yes: carry on, and record the override in the PR and ROLLOUT.md.
  - No: offer the faster rollout options:
    - web live now, with the plugin and heavy checks pending
    - a plugin `trial…` test pre-release first
    - a staged rollout of the safe part
    - hand the heavy check to his machine or another agent
    - hold for the next fresh window
- **One agent per trial at a time.** Claim it in ROLLOUT.md. Never leave work only in your own session: commit it to the branch.
- **Solo sessions are different.** When the owner works with one agent alone, the cross-agent steps (ROLLOUT.md, harness sign-offs, PR notes on skipped checks) are off: see `SOLO_SESSIONS.md`.

## Shared handoff and mirror sync

Codex, Claude and Copilot read ROLLOUT.md before editing and update the same handoff at the end of an authorized feature or session. Record the active scope, claims, locked modules, completed changes and evidence, and pending sign-offs. Then leave one concrete next action.

Edit AGENTS.md first. From the repository root in PowerShell, rebuild both mirrors with the following commands. The Claude role header is its only extra content.

```powershell
$master = [IO.File]::ReadAllText((Resolve-Path AGENTS.md))
$utf8 = [Text.UTF8Encoding]::new($false)
$header = "# Claude role`n`nOwn architecture review, DSP math and load-order safety.`n`n"
[IO.File]::WriteAllText((Join-Path $PWD CLAUDE.md), $header + $master, $utf8)
Copy-Item -LiteralPath AGENTS.md -Destination .github/copilot-instructions.md
if ([IO.File]::ReadAllText((Resolve-Path CLAUDE.md)) -cne ($header + $master)) { throw "Claude mirror differs" }
if ((Get-FileHash AGENTS.md).Hash -ne (Get-FileHash .github/copilot-instructions.md).Hash) { throw "Copilot mirror differs" }
```
