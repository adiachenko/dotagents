# Trunk-based development

Typical for small, well-tested codebases with modest change rates, such as libraries and lightweight applications.

`main` is the only long-lived branch. All work reaches it through PRs from short-lived branches. Production deploys from semver tags on `main` (for example, `v1.4.0`). Production issues are fixed on `main` and shipped as a new patch tag, together with whatever else has landed since.

## Branching

Branch from `main`, for features and fixes alike.

## Landing

Squash merge into `main`.
