---
name: blast-radius
description: "Use when checking what a diff, PR, or change could break outside itself, assessing blast radius, or auditing a risky change before merge."
---

# Blast Radius

Find what a change breaks somewhere else before it ships. Listing callers is not the job, grep does that in a second. The job is the breakage grep won't show you.

## Don't trust your own writeup

A blast-radius writeup that sounds right is worthless. It reads as convincing whether or not it's true. Find the one or two facts safety depends on and prove them by running real code.

### How sure are you

For each fact safety depends on, push it as far down this ladder as is cheap, and state where it stopped:

1. You said so. Worthless on its own.
2. You pointed at the line. A real `file:line`, or the library's own source.
3. You showed the bad case can't happen. You walked the failure step by step and it doesn't reach.
4. You ran it. A script or test that calls the real code and fails loud if you're wrong.
5. You reproduced it in the running app.

Step 4 is usually one small script that uses the same library the app ships and calls the exact function you're worried about.

## How to check

1. Read the change: the diff (and PR commits when relevant), symbols added, changed, or deleted, and what now behaves differently, including what the diff doesn't spell out.
2. Find the one fact it's safe because of. Most risky-looking changes are safe because of a single fact, like "this call only drops already-dead cache entries and does nothing else". If that fact holds, most risky cases clear at once. Spend your time here, not on a long list of maybes.
3. Look where grep stops. Read the source of libraries you call, checking pinned versions and local patches. Trace timing and lifecycle: async boundaries, teardown, transactions, retries. Follow what symbol search misses: API payloads, DB columns, serialized jobs or cache keys, wire formats, config or feature flags, and code three hops downstream.
4. Be honest about each risk. Give it a real likelihood and cost. Keep confirmed risks and list cleared ones separately. Cite a real `file:line`, treat an empty search as an answer, and never invent a caller or API.
5. Prove the one fact. Run a script or test against the real code and include what happened.

## What to hand back

- **What it does.** What changed, including what isn't obvious.
- **The one fact it's safe because of.** State it, say which rung it reached, and show the proof. If you couldn't prove it, mark it unproven.
- **Risks.** How it breaks, `file:line`, likelihood and impact, how to check, and proof for the ones that matter.
- **Cleared.** What you checked and why it's fine.
- **Before you merge.** The cheapest test or repro that catches the real bug, including any script you ran.
