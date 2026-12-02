# Gitflow-like

Not recommended. Described so PRs land where such a project expects them.

`main` is production, deployed from its tags. `develop` is the integration line for the next release. A release either goes through a `release/*` branch cut from `develop` and merged into both `main` and `develop`, or merges `develop` into `main` directly. `hotfix/*` is cut from `main` and merged into `main`, `develop`, and any open `release/*` branch.

## Branching

- **Feature work:** branch from `develop`.
- **Hotfix:** branch from `main`.

## Opening

- **Hotfix:** open one PR from the same branch into each of `main`, `develop`, and any open `release/*` branch.

## Landing

- **Feature PR:** squash merge into `develop`.
- **Hotfix:** merge the same branch into each target through its separate PR using merge commits.
- **Releases:** merging `release/*` or `develop` into `main` is the release itself. Leave it to the user.
