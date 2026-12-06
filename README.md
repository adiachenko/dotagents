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

## One source of truth across harnesses

Locally, `~/.agents/` is the canonical home for `AGENTS.md` and universal skills. Codex, Antigravity, and OpenCode symlink directly to `~/.agents/AGENTS.md`, while Claude keeps regular-file synced copies of `CLAUDE.md` and universal skills for Cowork compatibility. Harness-specific skills stay in their own directories and mostly work around individual harness quirks like computer use (not very interesting on their own).

## Why not a multi-harness wrapper?

I'd rather use each harness natively than sit behind a wrapper trying to be all of them at once. So far, shared rules and skills in `~/.agents/` have given me plenty of consistency without trading away clean native setups.

## Clones over Git worktrees

I skip Git worktrees because they fall short on multi-repo projects and anything needing isolated runtime state. I just keep a few clones side by side, each with its own environment (managed with the `realm` skill).

## Personal context and automations

`AGENTS.md` points agents to personal context inside my Obsidian vault (`~/Notes`). I curate that context manually with a lightweight index instead of relying on automatic memory so I can decide what gets retained and loaded.

Outside of this setup, I run a small crew of Grok bots (with cute names, obviously) like Planny, Bingey, Recappy and so on. You can probably guess what each one does from the name. The split keeps auto-memory and other noise out of harnesses better suited for precise project work.

## Credits

[`blast-radius`](skills/blast-radius/SKILL.md) and [`reflect`](skills/reflect/SKILL.md) are adapted from [poteto](https://x.com/poteto)'s [pstack](https://github.com/cursor/plugins/tree/main/pstack/skills) skills.
