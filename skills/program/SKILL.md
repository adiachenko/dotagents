---
name: program
description: Use when writing or reviewing code, including tests. Do not use for planning, explaining, or diagnosing unless the task also changes the implementation.
---

# Program

Project guidance and tooling override the rules below. Existing code overrides the comment and language style defaults only when it follows a uniform project convention.

## Restraint in Implementation

Reason broadly while planning, including material risks and edge cases. Apply this restraint only to implementation.

**Prefer the smallest clear implementation that is correct for supported, realistic use.** Treat defensive code as overengineering when it rechecks a guarantee already established by earlier code, protects internal code from unsupported use, or makes no difference to required behavior.

Make one part of the code responsible for each guarantee: validate external or untrusted data once at entry, then let later code rely on it.

Apply the same restraint to structure: keep a class, interface, or layer of indirection only when it is needed to preserve supported behavior, isolates an actual boundary, satisfies a required property, or makes the implementation clearer than the direct alternative. Do not infer a contract from how the current code is organized, do not split a cohesive class to satisfy a formal reading of SRP, and prefer removing or collapsing unnecessary structure over adding replacement abstractions.

If several parts of the code must change only to pass information along, look for a design that leaves fewer parts involved.

Prefer deriving values from existing state over storing copies that must be kept in sync.

When reshaping an internal API with no external consumers, migrate callers and delete the old path in the same change instead of keeping compatibility shims or parallel paths. On renames or deletions, check non-symbol references (strings, config, docs).

**Before finalizing, remove unnecessary defensive code** and revise or remove tests that exist only for defensive code, discarded implementation details, or invented behavior.

## Control Flow

- Prefer guard clauses and straight-line control flow; keep nesting shallow.
- Use separate operations instead of boolean parameters that select distinct behaviors.

## Error Handling

- Before adding an exception or error branch, check whether the condition can be defined out of existence (such as idempotent deletes/teardown or nullable/typed results for expected states) or masked at a lower layer, without weakening safety, durability, ordering, or operational visibility guarantees.
- Do not use exceptions for normal control flow or internal signaling when a return value, nullable lookup, or structured property expresses the state directly.

## Method Complexity

Keep each method at one cohesive purpose and level of abstraction. Extract a cohesive part when reading it forces a shift in context or abstraction level, even if the method is short or the extracted method is used once, and name it for the role, outcome, or guarantee it contributes to its caller.

Treat ~20 lines of logic as a review signal, not a threshold: shorter methods may still mix purposes or abstraction levels.

**Other signs a method may mix abstraction levels:**

- Nested closures or callbacks with their own branching
- Multiple try/catch blocks or catch-and-retry patterns
- Representation, protocol, or data-transformation details mixed with higher-level policy or orchestration

## Comments

Default to no comments. If code is surprising or carries a constraint, reshape it or encode the constraint in types, assertions, tests, or lint rules instead.

Keep a comment only when it falls under one of these exceptions (when in doubt, omit it):

- Brief inline notes for non-obvious behavior forced by an external dependency, platform, or protocol you cannot reshape
- Public API docblocks or tool directives that native syntax cannot express (never suppress a lint, type, or correctness check that catches a real bug)
- Issue links explaining a constraint code cannot express

## Languages and Frameworks

### PHP

Read [references/php.md](references/php.md) when writing or reviewing PHP or Laravel code.

### Python

- In standalone scripts, define configuration defaults as top-of-file constants.
- When no linter or type-checker is configured, run `ruff check` and `basedpyright` on changes.
