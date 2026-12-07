<h1 align="center">dotagents</h1>

<p align="center">
  <em>My portable setup for coding agents</em>
</p>

## Contents

- `instructions/AGENTS.md` holds my global rules: engineering judgment, preferences and guardrails.
- `skills/` contains my universal skills for coding and related work.

## My related projects

These projects are also part of this setup but live in dedicated repositories:

- ⛳️ [Questline](https://github.com/adiachenko/questline) provides a workflow for developing software one bounded, reviewable deliverable at a time.
- 🪏 [Knotbane](https://github.com/adiachenko/knotbane) finds and simplifies cyclomatic complexity hotspots in PHP code.
- I also have agent-ready Laravel starters for [applications](https://github.com/adiachenko/starter-laravel-app) and [packages](https://github.com/adiachenko/starter-laravel-package).

## Automatic skill invocation

My skills are designed to be selected automatically, not treated as a command palette. Even workflows like Questline can be driven using special vocabulary like "waypoint" and "compass" rather than slash commands.

## Keeping harnesses in sync

`~/.agents/` holds `AGENTS.md` and all universal skills. Harness-specific skills stay in their own directories and mostly work around individual harness quirks like computer use (not very interesting on their own).

Codex, Antigravity, and OpenCode symlink to `~/.agents/AGENTS.md`, while Claude uses regular-file copies of `CLAUDE.md` and universal skills for Cowork compatibility. I leave syncing them to `AGENTS.md` rules instead of a script. Keeping it in prose preserves the context across every harness and leaves room for judgment in unclear cases, rather than hiding the intent behind brittle code. It's the same principle behind my [`write-instructions`](skills/write-instructions/SKILL.md) skill: I prefer minimal rules that trust the agent at runtime over rigid, over-specified procedures I have to maintain.

## Why not a multi-harness wrapper?

I'd rather use each harness natively than sit behind a wrapper trying to be all of them at once. So far, shared rules and skills in `~/.agents/` have given me plenty of consistency without trading away clean native setups.

## Clones over Git worktrees

I skip Git worktrees because they fall short on multi-repo projects and anything needing isolated runtime state. I just keep a few clones side by side, each with its own environment (managed with the `realm` skill).

## Memory and automations

Instead of relying on automatic memory, I keep two explicit stores so I can decide what gets retained and loaded. `AGENTS.md` points to manually curated personal context (preferences, setup, background) in my Obsidian vault (`~/Notes`), organized into topic notes with a short table of contents. For project decisions and rationale that accumulate over time, the [`logbook`](skills/logbook/SKILL.md) skill records entries on request in plain Markdown backed by a local SQLite FTS5 search index.

Outside of this setup, I run a small crew of Grok bots (with cute names, obviously) like Planny, Bingey, Recappy and so on. You can probably guess what each one does from the name. The split keeps auto-memory and other noise out of harnesses better suited for precise project work.

## Credits

[`blast-radius`](skills/blast-radius/SKILL.md) and [`reflect`](skills/reflect/SKILL.md) are adapted from [poteto](https://x.com/poteto)'s [pstack](https://github.com/cursor/plugins/tree/main/pstack/skills) skills.
