# Build And Gate Pipeline

How a builder, a gate, and a shared build cache are set up so a run rebuilds only what changed.

## One Shared Cache

- One cache is shared by every run. A build tree is keyed by the content it builds, such as the branch, never handed out from a pool of numbered slots: a slot ties the cache to whoever held it last.
- A new build tree starts as a copy-on-write copy of the newest built tree, sources and build output together, taken while that tree's lock is held. A record the build tool keeps under the tree's own name or path is renamed to the new tree, or every file reads as changed and everything rebuilds.
- Where the build tool judges freshness by modification time, bringing sources into a tree writes only the files whose content differs, and an archive is packed with one fixed modification time. An unchanged rerun then rebuilds nothing.
- Every mode that shares a build directory (lint, check, test, and gate) runs with the same flags, features, profile, and build environment variables. One differing value rebuilds on every switch of mode.
- A shared cache is pruned by last read, never by age or by owner: a unit unread for a set period is removed. Check first that the filesystem records the access time on every read, at a grain finer than that period.

## Admission

- Admission control queues only the runs that claim the scarce resource, such as memory for started services. A run that claims none never waits.
- A run's own reservation is left out when measuring what is free for it.

## Gate Scope

- Dependencies are installed once per lockfile hash and reused until the lockfile changes.
- Lint and format run on the changed files only.
- A gate runs the tests the changed files can reach, split into shards, and the whole suite only where it cannot tell.
- Checks that do not depend on each other run side by side, never one after the other.
- An incremental or changed-only mode is used only after its file set matched a full run on the same tree; one that drops files is not used.
