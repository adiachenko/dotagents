---
name: logbook
description: Use when the user asks to record, update, recall, or search decisions and rationale in their logbook (or invokes logbook directly), or when prior decision context is needed for a project.
---

# Logbook

Read and write entries through `logbook` (or [scripts/logbook.py](scripts/logbook.py)) rather than editing the entry files directly. Run `logbook --help` and `logbook <command> --help` for commands and flags. The local search index syncs automatically from the Markdown files, so `reindex` is only needed for recovery.

## Reads and Writes

- **Reads:** Weigh the UTC timestamp on retrieved entries, treat older entries as potentially superseded if their stated premises no longer hold, and verify referenced code or setups directly before acting.
- **Writes:** Never write proactively. Only add or update entries when explicitly asked to record or update something in the logbook. Unless the user narrows the scope, distill durable rationale from the whole session rather than just the last message. Use 1-2 coarse scope or domain tags (such as a project or area, not topic keywords already in the text), check `logbook tags` before inventing a new one, and use `logbook update <filename>` when refining an entry during the same session.

## What Belongs in an Entry

Keep only non-derivable context a future session would otherwise lose: a decision and its tradeoffs, a ruled-out path, or a verified root cause.

Exclude routine code changes (Git owns those), volatile TODOs, unverified hypotheses, and stable personal preferences or setup facts (those belong in `~/Notes/Ongoing/Context/`). If a requested entry is really a stable preference or setup fact, suggest updating `Ongoing/Context/` instead of duplicating it here.

## Entry Body

Pipe only the Markdown body on stdin (the CLI adds frontmatter and `# title`). Keep each file to one topic and roughly 60-150 words, with no body subheadings (`## ...`) and no chronological narration ("First we tried...").

- **Lead paragraph (1-2 sentences):** State what was decided, proven, or deliberately left unchanged.
- **2-5 standalone bullets (no bold-label templates):** Explain why, distinguishing primary drivers from secondary factors. Include the active constraints or premises that define when the verdict still holds, any rejected alternatives in one terse line each (never raw dead-end logs), and any accepted downside or revisit trigger.
- **Concrete nouns:** Use exact tool, project, and concept names so each bullet makes sense on its own in search hits.
