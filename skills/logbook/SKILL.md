---
name: logbook
description: Use when the user asks to record, update, recall, or search decisions and rationale in their logbook (or invokes logbook directly), or when prior decision context is needed for a project.
---

# Logbook

Read and write entries through `logbook` (or [scripts/logbook.py](scripts/logbook.py)) rather than editing entry files directly. Check `logbook --help` and `logbook <command> --help` for commands and flags.

## Reads and Writes

- **Reads:** Treat retrieved entries as historical context. Weigh their timestamps, consider older entries superseded if their premises no longer hold, and verify current code or setups directly before acting.
- **Writes:** Write only when explicitly asked, never proactively. Unless the user narrows the scope, distill durable rationale from the whole session rather than only the last message. Use 1-2 coarse scope or domain tags (such as a project or area, not keywords already in the text), checking `logbook tags` before inventing a new one, and use `logbook update` rather than adding a duplicate when refining an entry in the same session.

## What Belongs in an Entry

Keep only non-derivable context a future session would otherwise lose: decisions the user made or actively shaped (with their tradeoffs), ruled-out paths, or verified root causes. Exclude the agent's own internal implementation choices or intermediate drafts that the user did not weigh in on, routine code changes (Git owns those), volatile TODOs, unverified hypotheses, and stable personal preferences or setup facts. If a request is really a stable preference or setup fact, suggest updating Personal Context instead of duplicating it here.

## Entry Body

Keep each entry focused on one topic, flat (no subheadings, boilerplate or bold-label templates, or chronological narration), and roughly 60-150 words.

Lead with what was decided, proven, or deliberately left unchanged, then give only the deciding rationale in a few short standalone bullets (or a short paragraph when a single point suffices). Include active premises, rejected alternatives, accepted downsides, or revisit triggers only when they materially affect future work, without raw dead-end logs. Use exact tool, project, and concept names so each statement makes sense on its own in search snippets.
