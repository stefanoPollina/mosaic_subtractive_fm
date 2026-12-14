# Cross-agent protocol: Continuum Mosaic (the detailed rules)

This is the long form of the *Trials, go-live and sign-offs* section of the root `AGENTS.md`. `AGENTS.md` is the master: it covers module ownership, boot order, layout and the BQ contract. Its mirrors are `CLAUDE.md` and `.github/copilot-instructions.md`. The shared handoff is the root `ROLLOUT.md`.

This file sets the rules for any agent working on Mosaic: Claude (web, desktop app, Claude Code), ChatGPT / Codex, Cursor, or a person. Read it before you change anything. It covers two repositories that ship together:

| Repository | What it is | What goes live |
|---|---|---|
| `stefanoPollina/mosaic_subtractive_fm` | The web synth. `index.html` on `main` is the **live page**. New work is built as trial pages in `formula-lab/`. | `index.html` on `main` |
| `stefanoPollina/MOSAIC_PLUGIN` | The JUCE plugin (VST3 / standalone, Windows + Mac). Its page `ui/index.html` is built from the live web page plus `ui/bridge.js`. C++ ports of the engines live in `Source/`. | **Every push builds.** On `main` the build publishes a public Release. On a branch named `trial…` it publishes a test pre-release. |

The owner, Stefano, decides what goes live. Agents prepare the work, prove it and hand it over.

---

## 1. The non-negotiables

1. **Nothing goes live without the owner's OK.** Never edit `index.html` on `main`, never merge to `main`, never push to the plugin's `main` (that publishes a Release) and never tag a release unless the owner has said so in this conversation or task.
2. **Commit and push only when asked.** Work on a branch. If you are not on one, make one first. Ask before pushing, opening a PR or releasing.
3. **A trial file comes first.** A change to the synth is built as `formula-lab/mosaic-formula-trial-NN.html` by a script `formula-lab/build_trialNN.py` from the previous trial (or from the live page). It is never a hand edit of a page.
4. **Mosaic stays bit-identical outside marked blocks.** Every addition is wrapped in a marked block with the trial's tag:
   - JS: `/*F{*//*TAG*/ … /*}F*/`
   - HTML: `<!--F{--><!--TAG--> … <!--}F-->`

   The build script strips its own tag's blocks and must get the previous page back **byte for byte**. If it doesn't, the script stops. Tags used so far: `RE` (Resonant Elements), `XI` (route 11), `BA` / `BM` (Breath & Air, phrases), `MX` (matrix), `OR` (ORB, trial 60), `DV` (drums & voicing, trial 61). Pick a new two-letter tag for a new trial.
5. **Run the go-live checks that apply.** §4 scales them to what the trial touches and to the usage budget. Always run the cheap checks. Run the harness tiers when the change reaches them. Report anything skipped.
6. **Saved patches must keep sounding the same.** Patches store things by index and by key, so:
   - Formula presets (`BQ`) are referenced by number (`formulaLab.rack[].f`). **Only append** new entries, after the last one, and never insert or reorder. The 24-variant matrix (`MX0` … `MXE`) must keep its range.
   - New engine parameters must default to **neutral**: the old sound, exactly. A patch without the new key loads as before.
   - Mosaic patches hold **at most 8** mod-matrix routes. Extra routes are dropped on load.
7. **Browser and plugin must match.** DSP that also runs in the plugin uses the engine's own deterministic maths:
   - No `Math.random`. Use the seeded generators.
   - On the audio path, no per-sample `Math.sin` / `Math.cos` / `Math.exp` where the file has its own (`baSin`, `baExp`, the ORB's own sine). Coefficients may use `Math.*` when a control moves, as the existing code does.
   - C++ ports are compiled with `-ffp-contract=off`, and parity tests compare the two.

## 2. The code guardrails

These are the patterns that have broken things before.

- **Hooks after load.** Don't shadow `Engine.prototype.noteOn` / `noteOff` / `setState` early. `wt-late` installs the wavetable hooks after `mount()`. A new note observer hooks after `window.load`, or wraps the existing method and calls it.
- **The plugin overrides `setState`.** PluginEngine replaces `Engine.prototype.setState` and `noteOn`. Anything hooked there on the web page must also be called from `ui/bridge.js`: the ORB was silent in plugin v0.1.0.114 because of this.
- **Presets are pure data.** A `BQ` entry fills in the preset menu, BANK search, ORB corner selectors and the Formula recents by itself. Don't touch DOM layout or CSS grids to add one.
- **Nothing is allocated in an audio loop.** No objects, arrays or closures inside `process()` or a per-sample render (garbage-collection clicks). Allocate once per voice and reuse.
- **Field names on a voice must be unique.** Engines share voice objects (Elements' modal, membrane and breath paths, for example). Before adding `v.something`, check that no other path uses that name. A clash with `v.bb` once made a drum voice play as a flute.
- **No hi-hat register by accident.** Elements' drums are meant to be dark. Any new noise or buzz layer is filtered below the hi-hat range: check what's above 4 kHz against the previous voicing.
- **Watch for side effects in shared paths.** A change aimed at one instrument must be gated to it (`I.core === 'membrane'`, `!P.bright`, …), and a regression render of every other instrument must stay identical.

## 3. Branches, commits, PRs

| Work | Branch | Merges to |
|---|---|---|
| A trial (web) | `trial-NN-topic` (or the running work branch) | Doesn't merge as such. The trial page is the deliverable. |
| Going live (web) | `golive-trial-NN` | `main`, by PR, **owner merges** |
| Plugin work | a descriptive branch (`elements-…`, `orb-…`) | `main`, by PR. Merging releases. **Owner says when.** |
| Plugin test build | `trial…` | Doesn't merge. It publishes a pre-release. |
| This protocol | `cross-agent-protocol` | `main`, by PR |

- **Going live on the web:**
  1. Copy the trial page to `index.html` on `golive-trial-NN`.
  2. Run the harness against the current live page.
  3. Open a PR with the harness results in the body.
- **Following on in the plugin:**
  1. Rebuild `ui/index.html` with `python3 tools/build_ui.py <path to the live index.html>`.
  2. Port the engine changes to C++.
  3. Run the plugin's parity tests.
  4. Open a PR.
- **Commit messages** say what changed for the player, then how, then what proves it, for example: *"Trial 61: CONDITIONS on skin drums (heat, damp, hide); defaults identical (84/84 renders); strip check passes"*.
- **One agent per trial at a time.** Claim it in [ROLLOUT.md](../../ROLLOUT.md) before you start (who, when, what). If a trial is claimed and the claim is less than a day old, leave it alone and work on something else.

## 4. The go-live gate: checks scaled to the change and the budget

The harness is in `formula-lab/harness/` (see its README). Its full run is expensive: Tier 2 is about 25 minutes of rendering, plus a re-baseline. Usage limits are real, so the checks are tiered. **Always** run the cheap ones. Run the expensive ones when the change reaches what they cover, and the budget allows.

| Check | Cost | When |
|---|---|---|
| The trial's own strip check (`build_trialNN.py`) | seconds | **always**: the build won't finish without it |
| **Static** (`harness/statcheck.py live/index.html trial.html`): with every marked block removed, byte-identical to the live page | seconds | **always** |
| Regression render of each engine the trial touches (e.g. Elements: every instrument, old voicing = previous trial, sample for sample) | a minute | **always** |
| The trial's page tests (`formula-lab/*/tests/`): no console errors, the new controls reach the engine | a few minutes | **always** |
| **Tier 1**: `mrender.mjs` renders every preset through Mosaic's voice worklet. Every sha1 must match the live page. | CPU minutes, few tokens | when the trial touches **Mosaic's voice worklet** (`WORKLET_SOURCE`) or the mod matrix |
| **Tier 2**: `fchain.py` / `run_t2.sh`, the whole chain in Chrome, within its measured noise | ~25 min + baseline | when the trial touches **Mosaic's FX bus, master or audio graph**, or the owner asks |

- **Heavy sign-offs run early in a usage window.** Tier 1, Tier 2, baseline recaptures and full plugin parity runs:
  - Start them early in a fresh 5-hour window, or early in the week's allowance. Never at the tail of a long build session, where a usage cut can leave a run half-done and unreported.
  - If the window is already well used, don't start one. List it under **Pending sign-offs** in ROLLOUT.md (trial, which checks, why they apply) and finish the build work.
  - The first agent to start in a fresh window runs the pending sign-offs before new building.
- **Skipping is allowed, hiding it is not.** If a check that applies is skipped because of the usage ceiling, the PR says so in one line ("Tier 2 not run: usage ceiling; the trial doesn't touch the FX bus"). The owner then decides whether to go live without it, run it later, or have another agent run it.
- **The harness is a script, not a conversation.** Tier 1 and Tier 2 are long renders that need few tokens. Start them in the background, or hand them to whichever agent or machine has budget (the owner's own machine through the desktop app counts). Report only the pass/fail lines.
- Recapture `states.json` / `fullstates.json` whenever the live preset bank changes (new factory presets count). The recapture costs about the same as a Tier 2 baseline, so do it in the same run.

Put what ran, what passed and what was skipped, with the numbers, in the PR.

## 5. Handing over

At the end of a session, or when you stop part-way, update [ROLLOUT.md](../../ROLLOUT.md):
- what is done (with commit hashes)
- what is in progress and exactly where it stands (file, function, what's left)
- what is next in the queue
- anything you found that someone else must know (a bug, a limit, a decision the owner made)

**Never leave work only on your own machine or session.** Commit it to the branch, even if unfinished, saying so in the message. Pushing that branch still needs the owner's OK.

If you're a fresh agent picking this up:
1. Read this file and ROLLOUT.md.
2. Fetch every branch: `git fetch origin '+refs/heads/*:refs/remotes/origin/*'`.
3. Check out the branch HANDOFF names.
4. Rebuild the current trial from its script, which must print "identical to trial NN-1".

## 6. When the owner questions or overrides a sign-off

The owner may question a check or override it: go live without a tier, run a heavy check late in a window, skip the plugin parity, and so on.

1. **Ask once: "Are you sure?"** In one line, name what would be skipped and what it guards against. For example: *"Go live without Tier 1? It's what proves Mosaic's own presets are unchanged after the matrix edit."*
2. **If yes:** carry on as he said. Record the override in the PR and in ROLLOUT.md (what was skipped, his decision, the date). Don't ask again.
3. **If no:** offer the faster rollout options, so he can pick one:
   - **Web live now, plugin later:** go live on the web with the cheap checks. The heavy sign-offs and the plugin follow as *pending sign-offs* early in the next window.
   - **Plugin test build first:** push a `trial…` branch. It publishes a pre-release he can install and play, never marked latest. Go live once he's happy.
   - **Staged:** go live with only the safe part. Ship what doesn't touch the shared engine now, and hold back the rest.
   - **Hand the heavy check off:** run it on his machine through the desktop app, or let another agent with budget run it, then go live.
   - **Hold:** keep the trial ready and go live in the next fresh window, after the full sign-off.

## 7. Talking to the owner

- Say what you're about to do in one line, then do it.
- Ask before anything costly to undo. Put the question first and make it stand on its own.
- When asked for options, don't give him narrow ones. Say what you recommend and why.
- Demos are WAVs he can listen to, rendered from the real engine.
- Tell him plainly what you did **not** do or could not verify. Headless tests have missed real problems: the bounce in trial 60, and the ORB in the plugin.
