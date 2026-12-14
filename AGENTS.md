# Agents: read this first

Before changing anything in this repository, read **[docs/cross-agent-protocol/README.md](docs/cross-agent-protocol/README.md)**: the rules, the guardrails, branches and the go-live checks. Then read **[docs/cross-agent-protocol/HANDOFF.md](docs/cross-agent-protocol/HANDOFF.md)**: what's live, what's in progress, and who has claimed what.

In short:
- `index.html` on `main` is the live synth. Nothing goes live, and nothing is pushed or merged, without the owner's OK.
- New work is a trial page built by a script, with marked blocks that strip back to the previous page byte for byte.
- Saved patches must keep sounding the same.
- Update HANDOFF.md before you stop.

The plugin (`stefanoPollina/MOSAIC_PLUGIN`) follows the same protocol.
