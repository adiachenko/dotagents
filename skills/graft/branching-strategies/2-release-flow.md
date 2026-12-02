# Release flow

Typical for products that benefit from a short stabilization or QA window before shipping.

`main` is the only long-lived branch. Development deploys its head. Unfinished features that must merge before they are done go behind a feature flag.

`release/<name>` is cut from `main`, with the same name across every repo that makes up the system (for example, `release/39`). Staging deploys its head. Production deploys from semver tags created on the release branch. Unlike the branch name, tags follow each repo's own version line (for example, `v1.42.0`). At any time one release branch serves production and a newer one may be stabilizing. After the cut, only bug fixes and other small, safe changes reach a release branch, always landed on `main` first and cherry-picked over once approved. It is never merged back and is deleted once no supported production deployment uses it.

## Branching

Branch from `main`, for features and fixes alike. If the change does not apply to `main` at all, branch from the newest release branch where it does.

## Landing

Merge into the target. Open a cherry-pick PR into each active release branch that should receive the change. Land each only once the user confirms the change is ready for that release. Where the code has diverged, reimplement the change in that PR. Preserve release-specific differences without introducing unrelated divergence.
