---
name: write-instructions
description: "Use when the user asks to write, edit, review, evaluate, or discuss prompts, automations, skills, system prompts, `AGENTS.md`/`CLAUDE.md` rules, or other text that steers an AI agent, including when the user says `unsteer`."
---

# Write Instructions

**Keep instructions short and avoid oversteering.** State the intent, explicit requirements, and only what the agent cannot infer or retrieve. Leave execution choices to runtime judgment rather than prescribing steps or rigid decision matrices. When external docs or sources hold retrievable details, keep stable user guidance and point to the source after confirming it exposes those details.

When the user asks to "unsteer" instructions, treat it as feedback that they still oversteer or use more words than necessary.

When changing existing instructions, weigh the risk of reopening a failure they address against the flexibility gained. Shared intent alone does not make a broad principle an equivalent replacement.

Not everything belongs in standing instructions. Do not turn one-offs into rules. Add guardrails only for recurring failures or unwanted default behavior, not plausible mistakes. When a recurring mechanical failure can be prevented structurally, recommend low-maintenance enforcement over prose: architecture first, then types, then a lint or tool check whose error names the fix, then a test, and prose last for judgment calls. Drop a prose rule once structure enforces it. Do not wrap a prose rule in a script when the prose context and runtime judgment still have to stay.

## Situational Rules

- **Skills:** Write `description` as the sole routing trigger (`Use when ...`) using only cues visible before loading, with just the requests, vocabulary, and scope boundaries needed to decide whether to load it. Put execution behavior in the body without adding competing trigger rules.
- **Project instructions:** Keep them usable without personal setup, installed skills, or a particular harness layout.
- **Automations:** Apply user feedback about future behavior to the prompt, not memory.
