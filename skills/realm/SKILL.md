---
name: realm
description: Use when creating, configuring, or repairing a realm, meaning a whole-project clone in a folder suffixed `-alfa`, `-bravo`, and so on, or when the user mentions realms or project instances.
---

# Realm

Some projects have several instances, called realms: whole-project clones side by side in `~/Repositories`. The default is unsuffixed. Any further clone takes a NATO phonetic alphabet word as its suffix: `-alfa`, `-bravo`, `-charlie`, and so on. They let parallel work proceed without collisions, or keep different environments on hand, such as one mirroring production in code and data beside one for development.

An instance is well configured when work in it cannot read or change another instance's state: it has its own databases, caches, and queues, and its parts call each other, not their counterparts elsewhere. A reference to another instance can also sit in committed code as a fallback that applies when no local setting is present. Those count too. Satisfy each with a local setting rather than by editing the committed default. Anything stateless, such as language runtimes and tooling, can stay shared. Where separation is impractical, as with an OAuth redirect URI registered with a provider, leave the decision to the user.

On Herd, every folder in an instance carries the suffix and is served as `<folder>.test`, so both a folder's own hostname and any sibling hostname it refers to take the suffix. Services carry it as well, on the default port plus the word's position in the alphabet: with `mysql` on 3306, `mysql-alfa` listens on 3307 and `mysql-bravo` on 3308. Every project with that suffix shares them, so touch only this project's databases and keys.
