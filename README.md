<h1 align="center">dotagents</h1>

<p align="center">
  <em>My portable setup for coding agents</em>
</p>

## Contents

- `instructions/AGENTS.md` holds the global rules I share across agents: engineering judgment, preferences and guardrails.
- `skills/` contains my universal skills for coding and related work.

_`sync.sh` is just a helper script I run to update this repo from my local setup._

## My related projects

These projects are also part of this setup but live in dedicated repositories:

- ⛳️ [Questline](https://github.com/adiachenko/questline) provides a workflow for developing software one bounded, reviewable deliverable at a time.
- 🪏 [Knotbane](https://github.com/adiachenko/knotbane) finds and simplifies cyclomatic complexity hotspots in PHP code.
- I also have agent-ready Laravel starters for [applications](https://github.com/adiachenko/starter-laravel-app) and [packages](https://github.com/adiachenko/starter-laravel-package).

## Automatic skill invocation

My skills are designed to be selected automatically from the request, not treated as a command palette. Even workflows like Questline can be driven using special vocabulary like "waypoint" and "compass" rather than slash commands.

## One source of truth across harnesses

Locally, `~/.agents/` is the canonical home for `AGENTS.md` and universal skills. Codex, Antigravity, and OpenCode symlink directly to `~/.agents/AGENTS.md`, while Claude keeps regular-file synced copies of `CLAUDE.md` and universal skills for Cowork compatibility. Harness-specific skills stay in their own directories. They mostly work around individual harness quirks like computer use and aren't interesting on their own.

## Why not a multi-harness wrapper?

I'd rather use each harness natively than sit behind a wrapper trying to be all of them at once. So far, shared rules and skills in `~/.agents/` have given me plenty of consistency without trading away clean native setups for another layer of nonsense.

## Separate clones over Git worktrees

Git worktrees are fine for simple repos, but they can get messy on multi-repo systems or projects with heavy local state and dependencies. Instead of juggling disposable worktrees, I use the `realm` skill to keep a few reusable, isolated clones side by side (`project`, `project-alfa`, `project-bravo`), each with its own runtime state and ordinary Git.

## Personal context and automations

`AGENTS.md` points agents to personal context inside my Obsidian vault (`~/Notes`). I curate that context manually with a lightweight index instead of relying on automatic memory so I can decide what gets retained and loaded.

Outside of this setup, I run a small crew of Grok bots (with cute names, obviously) like Planny, Bingey, Recappy and so on. You can probably guess what each one does from the name. The split keeps auto-memory and other noise out of harnesses better suited for precise project work.
