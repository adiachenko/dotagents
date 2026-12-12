---
name: bughunt
description: "Use when the user asks to proactively hunt for bugs across a codebase."
---

# Bughunt

Hunt for critical and major bugs across a codebase, staying read-only unless asked to fix, then fix through the `uproot` skill. Skip medium and low priority bugs unless they significantly degrade normal usage experience. Treat finding nothing as the expected baseline, especially on follow-up passes, and do not stretch edge cases to avoid returning empty-handed.

Verify every candidate against real code, documented contracts, and dependency behavior before reporting it. When a finding depends on how a remote service behaves at runtime, observe it against the real service or label the premise unverified. Search results and local emulators do not establish production behavior. Keep a finding only when all of these hold:

- **Realistic, in-contract trigger:** Reachable through supported usage, documented contracts, or common operational mistakes. Do not raise failures that require synthetic, adversarial, or out-of-contract inputs. A capability the documentation promises but the code silently ignores is in contract: treat it as a bug, not a feature gap.
- **High impact and high likelihood:** Do not rate severity by blast radius alone. A severe failure mode (hang, crash, data loss, poison pill) with a remote or contrived trigger is still low priority.
- **Worth the fix cost:** Do not propose new machinery, extra layers, or end-user behavior changes to defend against a narrow edge case. If the fix adds lasting complexity for a rarely hit path, drop the finding.

Verify findings in the code, then leave the internals behind when reporting them. Explain each bug from the perspective of someone using or operating the software rather than tracing how the code breaks under the hood, so the reader can judge whether it matters and weigh any visible tradeoff of fixing it without having to translate implementation details back into real-world behavior. When a bug involves multiple steps or interacting constraints, ground it in a concrete scenario showing what the user does and where it breaks rather than describing the failure in the abstract.

When a plausible candidate is disproved by non-obvious external factors that future readers cannot infer from the code, propose a brief note at the misleading site so the same false positive is not raised again.
