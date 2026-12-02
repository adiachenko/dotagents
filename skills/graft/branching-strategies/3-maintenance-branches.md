# Maintenance branches

Typical for projects that must support several versions in parallel, such as frameworks, runtimes, Docker images, or operating systems.

`main` is the development line. `<major.minor>` version branches (for example, `2.1`) are cut from it for each version that needs ongoing support, and patch releases are tagged from them (for example, `v2.1.1`). They are never merged back and are deleted at end of life.

## Branching

Branch from `main`, for features and fixes alike. If the change does not apply to `main` at all, branch from the newest `<major.minor>` branch where it does.

## Landing

Merge into the target, then cherry-pick into each `<major.minor>` branch that should receive the change through its own PR. Where the code has diverged, reimplement the change in that version's PR. Preserve version-specific differences without introducing unrelated divergence.
