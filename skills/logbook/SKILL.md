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

Keep only non-derivable context a future session would otherwise lose: a decision and its tradeoffs, a ruled-out path, or a verified root cause. Exclude routine code changes (Git owns those), volatile TODOs, unverified hypotheses, and stable personal preferences or setup facts. If a request is really a stable preference or setup fact, suggest updating Personal Context instead of duplicating it here.

## Entry Body

Keep each entry brief, focused on one topic, and flat (no subheadings, boilerplate or bold-label templates, or chronological narration).

Lead with what was decided, proven, or deliberately left unchanged, then explain the deciding rationale in a few standalone bullets (or a short paragraph when a single point suffices). Capture the active premises that determine when the conclusion still holds, plus any rejected alternatives, accepted downsides, or revisit triggers worth remembering, without raw dead-end logs. Use exact tool, project, and concept names so each statement makes sense on its own in short full-text search snippets.
