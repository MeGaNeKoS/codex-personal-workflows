# Rust Checks

The Rust side of a project's checks: the commands of each tier, the crates a change reaches, the configs, the pipeline steps, and a checklist to audit a setup against. The rules these serve are in [Build And Gate Pipeline](../../build-pipeline.md): the tiers, the check script, and the pipeline. Read it first.

## Commands

`<crate>` is a workspace crate that holds a changed file.

| Tier | Commands |
| --- | --- |
| Per change | `cargo check -p <crate>` |
| Before a commit | `cargo fmt -p <crate>`; `cargo clippy --fix --allow-dirty --allow-staged -p <crate>`, then `cargo clippy -p <crate> --all-targets -- -D warnings`; one `cargo test` with a `-p` for each crate the change reaches |
| Full | `cargo fmt --all --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test --workspace -- --include-ignored` |

- `cargo clippy --fix` refuses a tree with uncommitted changes unless `--allow-dirty` and `--allow-staged` are passed, and the run before a commit always has such a tree.
- Where the project uses cargo-nextest, the tests are `cargo nextest run -E 'rdeps(=<crate>)'` before a commit and `cargo nextest run --workspace --run-ignored all` in the full run. Nextest runs no doctests, so `cargo test --doc` follows it over the same crates.
- One part of the full run's tests is `cargo nextest run --workspace --run-ignored all --partition slice:<i>/<n>`. `cargo test` has no such flag: without nextest a part is a slice of the workspace's crate list, each crate passed with `-p`.
- A failed test is run again by name: `cargo test -p <crate> <name>`. One part of the behavior tests is `cargo test -p <crate> --test <part>`.

## What A Change Reaches

A changed file belongs to the crate whose `Cargo.toml` is its nearest parent. The change reaches those crates and every workspace crate that depends on one of them, through any number of steps. Cargo holds both facts.

```sh
# the name and the manifest path of each workspace crate
cargo metadata --format-version 1 --no-deps | jq -r '.packages[] | "\(.name) \(.manifest_path)"'

# <crate> and every crate that depends on it, one name on each line
cargo tree --workspace --invert <crate> --prefix none --edges normal,build,dev | awk 'NF { print $1 }' | sort -u
```

- With nextest the second command is not needed: `rdeps(=<crate>)` selects the same crates.
- A file inside a crate that is not Rust source, such as a migration or a template, counts as that crate.
- No crate bounds these: `Cargo.lock`, `rust-toolchain.toml`, `.cargo/config.toml`, the root `Cargo.toml`, and a file outside every crate that a build script or an `include_str!` reads. A change to one is an input the selection cannot bound, and the pipeline reference says what the default run does then.

## Configs

| File | Keys that matter |
| --- | --- |
| `rust-toolchain.toml` | `channel` set to one version, and `components` naming `rustfmt` and `clippy`, so every caller builds with one compiler |
| root `Cargo.toml` | `[workspace] members` lists every crate; `[workspace.lints]`, taken by each crate with `[lints] workspace = true`, holds the lint levels; `[profile.*]` holds every profile setting |
| `.cargo/config.toml` | `[build] target-dir` and `rustflags`, and `[env]`: the one place a flag or a variable that changes the build is set. A value one caller passes and another does not rebuilds everything on each switch |
| `rustfmt.toml`, `clippy.toml` | the format and lint options |
| `.config/nextest.toml` | `[profile.default]`: `slow-timeout = { period = "60s", terminate-after = 3 }` ends a test that hangs, and `test-threads` keeps its default, `"num-cpus"`. `[profile.ci]`, chosen with `--profile ci`: `fail-fast = false`, and `junit.path` where the pipeline reads a report |

- A test that is slow by design carries `#[ignore = "slow"]`. Cargo and nextest leave it out. The full run names it in with `-- --include-ignored` or `--run-ignored all`, and a task that changes its behavior runs it by name: `cargo test -p <crate> <name> -- --ignored`.
- Cargo and nextest use every core by default. No config sets a `jobs` or a `test-threads` number.
- The target directory is the build cache: out of version control, kept between runs. Incremental compilation is on in the dev profile by default and stays on.
- A compiler cache set as `RUSTC_WRAPPER` is not assumed to store clippy's units for workspace crates: read its statistics after a lint run. Where it does not store them, the shared target directory is the lint cache, and keeping it fresh is what makes lint fast.

## Pipeline Steps

The workflow is in the pipeline reference. These are the steps it leaves to the stack.

```yaml
      - uses: actions/cache@v6
        with:
          path: |
            ~/.cargo/registry
            ~/.cargo/git
            target
          key: cargo-${{ runner.os }}-${{ hashFiles('rust-toolchain.toml', '**/Cargo.lock') }}
      - uses: taiki-e/install-action@nextest
```

- The runner's rustup installs the toolchain that `rust-toolchain.toml` names, on the first cargo call.
- The key is the toolchain and the lockfile, so the cache is saved once for each lockfile and restored whole until it changes. What it holds is the built dependencies. Cargo judges a workspace crate fresh by modification time, and a checkout resets that, so the workspace crates compile on every run whatever was cached.
- The install step is only for a project that uses nextest.
- Where compiling costs more than testing, one job builds the tests once with `cargo nextest archive --archive-file tests.tar.zst`, and each part runs `cargo nextest run --archive-file tests.tar.zst --partition slice:<i>/<n>` on the same checkout without compiling.

## Setup Checklist

Audit the check script and the workflow against the pipeline reference first. These items are the Rust part.

1. `rust-toolchain.toml` pins one version and names `rustfmt` and `clippy`.
2. Every crate is a member of one workspace, and `Cargo.lock` is committed.
3. Lint levels are in `[workspace.lints]` or `clippy.toml`, and every crate inherits them.
4. `RUSTFLAGS`, `--features`, `--release`, and `--profile` appear in the check script and the workflow with the same values on every tier, or not at all.
5. The default run takes its crates from the changed files through `cargo metadata` and the reverse dependencies. The script holds no list of crates.
6. For one changed crate, the crates the default run tested equal the crates `cargo tree --invert` prints for it.
7. Each test that is slow by design carries `#[ignore]` with its reason, and the full run includes ignored tests.
8. No `jobs`, `-j`, or `test-threads` number is set anywhere.
9. The target directory is ignored by version control, and nothing in the script or the workflow runs `cargo clean`.
10. The workflow's cache key hashes `Cargo.lock` and `rust-toolchain.toml`, and its paths are the registry, the git checkouts, and the target directory.
