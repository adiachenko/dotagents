<h1 align="center">dotagents</h1>

<p align="center">
  <em>My portable setup for coding agents</em>
</p>

## Contents

- `instructions/AGENTS.md` holds my global rules: engineering judgment, preferences and guardrails.
- `skills/` contains my universal skills for coding and related work.

## Related projects

These are also part of my setup but live in dedicated repositories:

- ⛳️ [Questline](https://github.com/adiachenko/questline) is an experimental workflow for developing greenfield projects.
- 🪏 [Knotbane](https://github.com/adiachenko/knotbane) finds and simplifies cyclomatic complexity hotspots in PHP code.
- Starters for Laravel [applications](https://github.com/adiachenko/starter-laravel-app) and [packages](https://github.com/adiachenko/starter-laravel-package) that tighten defaults and verification for agents.

## Automatic skill invocation

My skills are designed to be selected automatically, not treated as a command palette. Even workflows like Questline can be driven using special vocabulary like "waypoint" and "compass" rather than slash commands.

## Keeping harnesses in sync

`~/.agents/` holds `AGENTS.md` and all universal skills. Harness-specific skills stay in their own directories and mostly work around individual harness quirks like computer use (not very interesting on their own).

Codex, Antigravity, and OpenCode symlink to `~/.agents/AGENTS.md`, while Claude uses regular-file copies of `CLAUDE.md` and universal skills for Cowork compatibility.

I leave syncing those copies to `AGENTS.md` rules instead of a script, so every harness sees the intent and can use judgment in unclear cases. It's the same principle behind [`write-instructions`](skills/write-instructions/SKILL.md): minimal rules that trust the agent at runtime over rigid procedures to maintain.

## Memory and automations

Instead of relying on automatic memory, I prefer to control what gets saved and when it's used:

- **Personal context:** Curated topic notes on stable preferences, setup, and background in Google Drive, with a short table of contents that `AGENTS.md` points to.
- **Logbook:** Sparse log of important decisions and their rationale, saved only when I ask via the [`logbook`](skills/logbook/SKILL.md) skill in plain Markdown backed by a local SQLite search index.

Outside of this setup, I run a small crew of single-purpose bots for ongoing responsibilities (like searching for things I might like). The split keeps auto-memory and other noise out of harnesses better suited for precise project work.

## Credits

[`reflect`](skills/reflect/SKILL.md) is adapted from [poteto](https://x.com/poteto)'s [pstack](https://github.com/cursor/plugins/tree/main/pstack/skills) skills.
