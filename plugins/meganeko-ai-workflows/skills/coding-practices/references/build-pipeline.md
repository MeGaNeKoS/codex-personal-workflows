# Build And Gate Pipeline

How a project's checks are set up and used: the tiers, the one script that runs them, what each tool's config holds, the pipeline, and the shared build cache. It binds whoever runs a check: a coder, a lead, a pipeline job. It is enough to set a project's checks up from nothing, and it is the standard an existing setup is measured against. A project's own instructions outrank it where they name a command or say what a commit lands on.

## The Tiers

| Tier | What runs | Over what | When |
| --- | --- | --- | --- |
| Per change | the type check or compile | the package, crate, or module being edited | after each function or edit, while writing |
| Before a commit | format, lint, type check, and the tests the change can reach | what changed since the base revision, and the parts that call it | once, before a report, a commit, or a push |
| Full | every check, the whole build, and every test, those marked slow included | the whole tree | once, when development is complete, and on the pipeline's completion and release paths |

- What a change can reach is defined in [Core Practices](./core.md). A tier runs tests only where the project has them, and no tier is a reason to write one.
- The run before a commit is what a task lands on. The full run is what done, a release, or a status change rests on.
- Run the narrowest tier that covers the change. A wider run proves nothing more about that change, and its cost is paid again on every round.
- A failed run is followed by a run of what failed and nothing else: the failed check on the files it named, or the failed tests by name. When that passes, the run that failed is made once more. A full run is never repeated to learn whether a fix worked.
- A change that reaches every part, such as a toolchain version, a lockfile, or a shared type, has the whole suite as its reachable tests. That is the full run: it is made once, when the change is complete. Each step before it lands on format, lint, and type check.
- Before the first run in a project, read its instructions and the usage text of its check script, and use the tier they give.

## The Check Script

One script is the only entry to the project's checks. A person, an agent, a hook, and the pipeline all call it, so a local pass and a pipeline pass mean the same thing.

- Its default run is scoped to the change: the run before a commit, over what changed since the base revision. Nobody asks for that; it is what the script does with no argument.
- The full run is an explicit choice. The pipeline's completion and release paths pass it, and so does whoever closes the work. A script whose default covers the whole tree is a defect in the setup.
- The changed files come from version control, measured from the merge base, with uncommitted and untracked files included. Which packages and tests they reach comes from the build tool's or the test runner's own dependency graph, never from a list kept in the script.
- A scoped selection is trusted only after its file set matched a full run on the same tree. A selection that drops files is not used.
- Where the change touches an input the selection cannot bound, such as the lockfile or the test runner's config, the default run still makes its format, lint, and type check, skips the tests, and prints that they wait for the full run. It neither fails for that nor widens itself to the whole suite.
- The default run applies the formatter's and the linter's own fixes. The full run only checks and writes nothing. So does the default run inside a pipeline, which it knows by the `CI` variable: there it uses the full run's checking commands over the changed files, because a fix nobody commits would let unformatted code pass.
- Checks that do not depend on each other run side by side. Tests run in shards where the suite is large. The full run can be asked for in parts, its static checks or one part of its tests, so a pipeline gives each part a job.
- Every tier runs the tools with the same flags, features, profile, and environment, read from each tool's config. One differing value rebuilds on every switch of tier.
- Each step prints its name, its result, and its seconds, and the last line names the tier that ran. A scoped pass is never printed in the words of a full pass.
- It exits 0 on a pass, 1 on a failed check, and 2 on wrong usage, with the usage text.

```sh
#!/usr/bin/env bash
set -euo pipefail

usage() {
    cat >&2 <<'TEXT'
usage: check [types | full [static | tests <i>/<n>]] [--base <revision>]
  (no argument)       the change since <base>: format, lint, type check, related tests
  types               the type check or compile of the changed packages, nothing else
  full                the whole tree: every check, the build, every test
  full static         of the full run, only the format, lint, type check, and build
  full tests <i>/<n>  of the full run, only part <i> of <n> of the tests
  --base              the revision the change is measured from (default: origin/main)
TEXT
    exit 2
}

tier=change
part=all
shard=1/1
base=origin/main
while [ "$#" -gt 0 ]; do
    case "$1" in
        types | full) tier="$1"; shift ;;
        static) [ "$tier" = full ] || usage; part=static; shift ;;
        tests) [ "$tier" = full ] && [ "$#" -ge 2 ] || usage; part=tests; shard="$2"; shift 2 ;;
        --base) [ "$#" -ge 2 ] || usage; base="$2"; shift 2 ;;
        *) usage ;;
    esac
done

changed_files() {
    git diff --name-only --diff-filter=d "$(git merge-base "$base" HEAD)"
    git ls-files --others --exclude-standard
}

side_by_side() {
    local pids=() failed=0
    for step in "$@"; do "$step" & pids+=("$!"); done
    for pid in "${pids[@]}"; do wait "$pid" || failed=1; done
    return "$failed"
}

case "$tier" in
    types)  types_of_change ;;
    change) fix_format_and_lint_of_change && side_by_side types_of_change tests_of_change ;;
    full)
        case "$part" in
            static) side_by_side format_and_lint_all types_all build_all ;;
            tests)  tests_all "$shard" ;;
            all)    side_by_side format_and_lint_all types_all build_all && tests_all "$shard" ;;
        esac ;;
esac
if [ "$part" = all ]; then
    echo "check=$tier passed"
else
    echo "check=$tier $part passed, one part of the full run"
fi
```

The step functions are the stack's commands, from the language's Checks reference under Per Stack. Each takes its files or packages from `changed_files`, and `tests_all` takes the part it was asked for.

## Per Stack

The commands of each tier, how the reach of a change is computed, the keys of each config, the steps the pipeline leaves to the stack, and a checklist to audit a setup against are in the language's branch.

**Also load:** the Checks reference of each language the project's checks cover: [Rust](./languages/rust/checks.md), [Go](./languages/go/checks.md), [Python](./languages/python/checks.md), [TypeScript](./languages/typescript/checks.md), which also covers Svelte and React.

## Configs

- Each tool has one config, at the root of what it checks. The editor, the check script, and the pipeline all read it. A flag the config can hold is never passed by the script, or two callers drift apart.
- The test runner's config names what is a test: the include pattern covers `tests/` and the tests beside the code, and the exclude covers dependencies, build output, generated files, and scratch. No test is found by one caller and missed by another.
- A test that is slow by design is marked in the way the runner filters on, such as a tag or a build constraint, and the config leaves it out of the ordinary run. The full run names it in.
- Worker and shard counts come from the host's core count, whole, or divided by the share a run is given where other runs use the host. One environment variable overrides it. No config fixes a small number.
- Each tool's cache has a directory the config names, kept out of version control and kept between runs. Dependencies are installed once per lockfile hash and reused until the lockfile changes.
- Type checker and linter strictness lives in the config and is never loosened by a flag on one tier.
- A file of known failures, where a project keeps one, is read by the runner's config, shrinks only, and is listed in the script's output on every run.

## The Pipeline

- A pipeline job calls the check script and holds no check of its own.
- A push or a change request runs the default, with the merge base passed as the base revision. The full run is passed explicitly, where work is declared complete: the merge that finishes a story, a release candidate, a release, or a manual start.
- Stages go cheapest first, and independent jobs side by side: format, lint, and type check, then the build, then the test shards.
- A job restores the dependency cache by lockfile hash and the build cache by content, and saves them only when they changed.
- A result is recorded against the commit it ran on. A commit with a passing record of a tier is not run again for that tier.
- A release build runs only on the release path, never on every run.

On GitHub Actions that is one workflow. The steps marked for the stack are in the language's Checks reference.

```yaml
name: check
on:
  pull_request:
  push:
    branches: [main]
    tags: ['v*']
  workflow_dispatch:

concurrency:
  group: check-${{ github.ref }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}

jobs:
  change:
    if: github.event_name == 'pull_request' || (github.event_name == 'push' && github.ref_type == 'branch')
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0
      # the stack's setup and cache steps
      - run: ./check --base "$BASE"
        env:
          BASE: ${{ github.event_name == 'pull_request' && format('origin/{0}', github.base_ref) || github.event.before }}

  static:
    if: github.event_name == 'workflow_dispatch' || github.ref_type == 'tag'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      # the stack's setup and cache steps
      - run: ./check full static

  tests:
    needs: static
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        part: [1, 2, 3]
    steps:
      - uses: actions/checkout@v7
      # the stack's setup and cache steps
      - run: ./check full tests ${{ matrix.part }}/3
```

- `fetch-depth: 0` brings the history the merge base is found in. The default depth of 1 has no base, and a selection made without one covers nothing or everything.
- On a change request the base is the target branch. On a push to the main branch it is the commit the branch pointed at before the push.
- Only a change request cancels a run that a newer push replaced. A push to the main branch is measured from the commit before it, so a cancelled run there would leave that push unchecked.
- The full run has no trigger but a manual start and a release tag. `tests` waits for `static`, so the cheap checks fail first, and is skipped when `static` is.
- The matrix length is the number of machines the tests are spread over. A suite one machine finishes in the time a job takes to start needs a single `./check full` job and no matrix. Inside each machine the workers still come from its core count.

## One Shared Cache

- One cache is shared by every run. A build tree is keyed by the content it builds, such as the branch, never handed out from a pool of numbered slots: a slot ties the cache to whoever held it last.
- A new build tree starts as a copy-on-write copy of the newest built tree, sources and build output together, taken while that tree's lock is held. A record the build tool keeps under the tree's own name or path is renamed to the new tree, or every file reads as changed and everything rebuilds.
- Where the build tool judges freshness by modification time, bringing sources into a tree writes only the files whose content differs, and an archive is packed with one fixed modification time. An unchanged rerun then rebuilds nothing.
- A shared cache is pruned by last read, never by age or by owner: a unit unread for a set period is removed. Check first that the filesystem records the access time on every read, at a grain finer than that period.

## Admission

- Admission control queues only the runs that claim the scarce resource, such as memory for started services. A run that claims none never waits.
- A run's own reservation is left out when measuring what is free for it.

## A Setup That Is A Mess

A project whose default run covers the whole tree, or that has several entries to the same checks, is fixed in this order.

1. List every entry that runs a check: scripts, package scripts, make targets, hooks, pipeline jobs, and each tool's config. For each, write what it runs, over what, with which flags, and how long one run took.
2. Choose the one script. Flip its default to the change, and make the full run an argument.
3. In the same change, pass that argument from every caller that needs the whole tree: the pipeline's completion and release paths and the project's instructions.
4. Move every flag a config can hold into the tool's config. Make every other entry call the one script, or remove it.
5. Run the default and the full run on the same tree, and compare the files and tests the default selected with what the full run shows the change reached.

Until the default is scoped, run the tools the script wraps directly, over what changed, where the project's instructions allow that. Never stand in for a missing scoped run by repeating the whole one.

Tidying a setup is its owner's task. Whoever finds the gap reports it to their lead, with the list from step 1 for the entry they used. The lead sends it once, with that evidence, to the owner of the check script, and where the lead owns the script it is a task of its own on that lead's list.
