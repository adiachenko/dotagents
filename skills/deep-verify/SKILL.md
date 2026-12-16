---
name: deep-verify
description: "Use when seeking stronger proof or better verification beyond the regular test suite, or choosing a verification method for high-risk behavior. Do not use for routine checks or regular tests."
---

# Deep Verify

Prove high-risk behavior with a stronger verification method when regular tests and code reading leave a real blind spot.

State the guarantee at risk and what regular tests miss. Recommend the best-fitting method and briefly outline how it will work, or conclude the regular test suite suffices. Wait for confirmation before building a spec or harness unless asked to run one.

Before trusting a clean run, confirm it exercises target paths and fails when the guarantee is broken.

Consider methods such as:

- TLA+ model checking (TLC)
- Stateful property testing
- Stateless property testing or fuzzing
- Differential testing
- Live concurrency or fault injection
- Soak testing
- Mixed-version compatibility testing
- Exhaustive enumeration or surface sweeps
- Constraint solving (such as Z3)
