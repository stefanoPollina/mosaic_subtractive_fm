# Solo sessions: the owner with one agent

The cross-agent steps in `AGENTS.md` (and its mirrors `CLAUDE.md` and `.github/copilot-instructions.md`) are for node-based runs, where several agents work together. When Stefano works directly with a single agent, those steps are off (owner, 18 Dec 2026).

## Off in a solo session

- **`ROLLOUT.md`:** no claims, handoff updates or live-status edits.
- **Harness sign-offs:** `formula-lab/harness/statcheck.py`, Tier 1 and Tier 2 are not required for a go-live. Don't ask the "Are you sure?" question about skipping them.
- **Pull request notes:** no list of skipped sign-offs is needed.

## Instead, the agent's own checks

The agent runs checks scaled to the change and reports them in the conversation:

- the trial build's strip check;
- regression renders of each engine touched, at defaults, against the previous live trial;
- tests of every new feature;
- the page in a browser: no script errors, and the audio starts.

## Still on, always

- **The owner decides what goes live.** Get his OK in the current conversation before editing root `index.html` on `main`, merging to `main`, pushing the plugin's `main` or tagging a release.
- **Commit and push only when asked.** Work on a branch, and read the pull request number back before merging.
- **A trial file comes first.** Build it with `build_trialNN.py` from the previous trial, with additions in marked blocks; stripping them must give the previous trial byte for byte.
- **Saved patches keep sounding the same.** New parameters default to the old sound exactly.
- **Live builds follow `formula-lab/GO_LIVE_NOTES.md`** (presets kept out or held back) through `formula-lab/build_live.py`.
- **Say what the plugin still lacks** when web features get ahead of its C++ engine.
