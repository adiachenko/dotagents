---
name: semtag
description: Use when the user asks to semtag, cut, tag, or publish a release, update CHANGELOG.md for a release, or create a GitHub Release. Do not use for deploying or cutting release branches.
---

# Semtag

Cut semantic releases by updating `CHANGELOG.md` and tagging the release commit. Publish a matching GitHub Release when hosted on GitHub. Follow project release guidance where it exists. Leave branch topology untouched unless asked.

## Target and Version

Refresh remote refs and tags before identifying the target branch and its previous tag, and verify the target commit has no failing or pending checks. Under `0.x` versions, breaking changes bump minor unless the user is cutting `1.0.0`. Match the repository's existing tag prefix, defaulting to `v`.

## Changelog

Follow an existing `CHANGELOG.md`'s local conventions where already established. Otherwise put a link-only `## [Unreleased](<compare-url>)` heading at the top and release sections below as `## [<tag>](<compare-url>) - YYYY-MM-DD`. Update the `Unreleased` link each release to compare `<new-tag>...HEAD` on the default branch or `<new-tag>...<target-branch>` on non-default branches. Group entries under `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, and `Security` in that order, omitting empty sections.

Write concise, reader-facing entries that call out breaking changes and omit internal churn. Append the bare PR URL at the end of an entry when a PR exists, without link formatting or author usernames. When creating `CHANGELOG.md` in a repo with existing tags, start from the new release instead of backfilling older releases unless asked.

## Approval

Before committing or publishing, present the release plan and wait for confirmation unless the user already approved those exact details:

- Proposed version and tag
- Target branch and base commit
- Drafted `CHANGELOG.md` entry
- Commit path and GitHub Release plan

## Publishing

Commit the `CHANGELOG.md` update directly on the target branch and push it by default. When branch protection or project rules prohibit direct pushes, use `graft` to target only that branch, keeping opening and landing separately authorized unless both are approved in the current request. If unrelated commits landed on the target branch after the approved base commit before merge, re-confirm before tagging.

Only after the release commit is on the remote target branch, create and push an annotated git tag on that commit. When hosted on GitHub and no tag-triggered workflow manages releases, publish a GitHub Release using the new changelog section, updating a matching draft if one exists. Mark the release as not latest when a newer stable release already exists.
