---
name: uproot
description: "Use when investigating, diagnosing, or fixing a bug, error, failing check, regression, performance issue, or unexpected behavior."
---

# Uproot

Fix the cause, not a symptom or a convenient guess. Before committing to a fix, locate the layer that actually produces the behavior (code, config, dependency, base image, runtime) and verify that your hypothesis accounts for what you observed.

- Reproduce first and trace the actual behavior. Do not stop at the first plausible culprit in the repo: instrument or measure to confirm it explains the symptom, or flag what remains unverified, before changing code.
- Ask whether the triggering state is legitimate. If it is, handle it where the system broke. If it should never exist, a check there hides the bug, so trace what produced it. Guards, retries, swallowed errors, clamped values, and discarded state are the usual ways to hide a bug.
- Before recommending a fix that adds user-facing surface, changes a documented contract, or involves non-obvious design tradeoffs or failure modes, put the design through `crucible`.
- Fix the pattern, not the instance. Find every place with the same fault.
- If the deciding fact took a deep dig, propose the cheap, always-on signal that would have shown it at first look.
