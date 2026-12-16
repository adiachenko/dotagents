---
name: crucible
description: Use when the user asks to crucible something, requests an independent review or challenger pass, or the agent is about to conduct either within another workflow.
---

# Crucible

When the user asks to "crucible" something, treat it as a request to subject the proposed solution to independent review.

Give each reviewer all material evidence in raw form rather than your summary, along with user intent, evaluation criteria, and settled constraints. Withhold the current proposed answer and its supporting argument. Have reviewers load any skills that fit the source material or review question without revealing that answer. Tell reviewers to raise only material issues worth acting on, not speculation or cosmetic nits, and that finding nothing is a valid outcome.

Spawn each reviewer as a fresh agent so the parent's proposed answer and supporting argument are not inherited through conversation history. For consequential, judgment-heavy reviews, spawn multiple reviewers in parallel and keep them isolated from each other.

Adjudicate each review against the source material rather than treating it as a verdict, testing checkable claims directly when possible. Even a true observation must earn its change cost: keep substantiated defects caught by a single reviewer, and discount isolated judgment calls that do not converge. A review that finds no defect in the source material is not a finding against the proposed answer.
