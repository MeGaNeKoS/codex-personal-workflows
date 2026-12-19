# Go Checks

The Go side of a project's checks: the commands of each tier, the packages a change reaches, the configs, the pipeline steps, and a checklist to audit a setup against. The rules these serve are in [Build And Gate Pipeline](../../build-pipeline.md): the tiers, the check script, and the pipeline. Read it first.

## Commands

`<package>` is the directory of a package that holds a changed file, and `<changed>` the changed Go files.

| Tier | Commands |
| --- | --- |
| Per change | `go build ./<package>/...` and `go vet ./<package>/...` |
| Before a commit | `gofmt -l -w <changed>`; `go vet` over the changed packages; `go test -race` over the packages the change reaches |
| Full | `gofmt -l .`, failing when it prints a file; `go vet -tags slow ./...`; `go build ./...`; `go test -race -tags slow ./...` |

- `go test` keeps a passed package's result and prints `(cached)` for it. Never pass `-count=1`, which turns that off.
- `-race` is on both test runs, so the two tiers build the same binaries.
- One test while it is being written: `go test ./tests/<part>/... -run <Name>`.
- One part of the full run's tests is a slice of the package list: `go list ./... | awk -v i=<i> -v n=<n> 'NR % n == i - 1' | xargs go test -race -tags slow`.

## What A Change Reaches

A changed file belongs to the package of its directory. The change reaches those packages and every package that imports one of them, through any number of steps, in its code or in its tests. `go list` holds the graph, and `-test` is what makes it include the imports of test files: a package under `tests/` holds only test files and has no dependency without it.

```sh
# the packages that hold a changed file
changed_files | awk '/\.go$/' | xargs -r -n1 dirname | sort -u | sed 's|^|./|' | xargs -r go list > "$changed_packages"

# those packages and every package whose code or tests import one
go list -test -f '{{.ImportPath}}{{range .Deps}} {{.}}{{end}}' ./... |
    awk 'NR == FNR { changed[$1]; next }
         { for (i = 1; i <= NF; i++) if ($i in changed) { sub(/(_test|\.test)$/, "", $1); print $1; break } }' "$changed_packages" - |
    sort -u | xargs -r go test -race
```

- A file that is not Go source but sits in a package's directory, such as an embedded file or a file under `testdata`, counts as that package.
- Each package under `tests/` builds the whole program, so a change to code the program runs through selects all of them. That is what the graph says, not a fault in the selection. A coder who was told the part runs `go test ./tests/<part>/...`.
- No package bounds `go.mod` and `go.sum`. A change to one is an input the selection cannot bound, and the pipeline reference says what the default run does then.

## Configs

| Where | What matters |
| --- | --- |
| `go.mod` | the `go` line, and the `toolchain` line where one is set, name the compiler for every caller; `go.sum` is committed beside it |
| a test file's first line | `//go:build slow` marks a test that is slow by design. Only a run with `-tags slow` compiles it, so the full run passes that tag to `go vet` and `go test`, and a task that changes its behavior runs it by name: `go test -tags slow ./tests/<part>/... -run <Name>` |
| the check script | `go test` reads no config file. The flags every tier shares are written once, in the script, and no other caller passes its own |

- `-p` and `-parallel` default to the core count. Pass neither.
- The build cache, which also holds test results, is at `go env GOCACHE`, and the module cache at `go env GOMODCACHE`. Both are outside the repository and kept between runs. Nothing runs `go clean -cache`.
- Where the project has a linter beyond `go vet`, it reads its own config file, and it runs where `go vet` runs.

## Pipeline Steps

The workflow is in the pipeline reference. This is the step it leaves to the stack.

```yaml
      - uses: actions/setup-go@v7
        with:
          go-version-file: go.mod
          cache-dependency-path: go.sum
```

- The action installs the version `go.mod` names, and restores the modules and the build outputs. Its cache is on by default, and `cache-dependency-path` makes the lockfile's hash the key.

## Setup Checklist

Audit the check script and the workflow against the pipeline reference first. These items are the Go part.

1. `go.mod` names the Go version, and `go.sum` is committed.
2. `-count=1` and `go clean` appear nowhere in the script, a make target, or the workflow.
3. `-race` is on the test run before a commit and on the full run, and the two differ only in `-tags slow`.
4. Each test that is slow by design is in a file that starts with `//go:build slow`, and the full run passes `-tags slow` to both `go vet` and `go test`.
5. The default run takes its packages from the changed files through `go list -test`. The script holds no list of packages.
6. For one changed package, the packages the default run tested include every package under `tests/` that the `go list` command above prints for it.
7. No `-p` or `-parallel` number is set anywhere.
8. `go list -test ./...` prints no error, with and without `-tags slow`.
9. The workflow takes the Go version from `go.mod` and keys its cache by `go.sum`.
