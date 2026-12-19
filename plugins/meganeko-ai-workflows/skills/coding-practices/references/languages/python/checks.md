# Python Checks

The Python side of a project's checks: the commands of each tier, the tests a change reaches, the configs, the pipeline steps, and a checklist to audit a setup against. The rules these serve are in [Build And Gate Pipeline](../../build-pipeline.md): the tiers, the check script, and the pipeline. Read it first.

## Commands

`<changed>` is the changed Python files, `<package>` a package that holds one, and `<part>` a part of the product under `tests/`.

| Tier | Commands |
| --- | --- |
| Per change | the project's type checker on the package, such as `mypy <package>`, and `ruff check <changed>` |
| Before a commit | `ruff format <changed>`; `ruff check --fix <changed>`; the type checker on the package; `pytest tests/<part>` for each part the change reaches |
| Full | `ruff format --check .`; `ruff check .`; the type checker over the whole tree; `pytest -m "slow or not slow"` |

- After a failure, `pytest --lf` reruns only the tests that failed in the last run.
- One test while it is being written: `pytest tests/<part>/<file>::<name>`.
- One part of the full run's tests is a slice of the test files pytest collects: `pytest --collect-only -q -m "slow or not slow" | sed -n 's/::.*//p' | sort -u | awk -v i=<i> -v n=<n> 'NR % n == i - 1' | xargs pytest -m "slow or not slow"`.

## What A Change Reaches

Python has no build graph, so the selection comes from one of two places.

- Where the project uses pytest-testmon, `pytest --testmon` runs only the tests whose recorded code changed. It records which code each test ran in `.testmondata`, and a run with no such file runs every test. The file is kept between runs like a cache and out of version control. Adding the plugin to a project that lacks it is a new library, decided under Who Decides in [Core Practices](../../core.md).
- Otherwise the selection is by part: the part each changed file belongs to, and each part whose code imports the changed module. `rg -l "^\s*(from|import)\s+<package>\.<module>\b" <source folder>` lists the importing files, and the tests of a file's part are `tests/<part>`.
- Nothing bounds these: `pyproject.toml`, the lockfile or the pinned requirements, a `conftest.py`, and a data file a test reads. A change to one is an input the selection cannot bound, and the pipeline reference says what the default run does then.

## Configs

Every tool reads `pyproject.toml`.

```toml
[tool.pytest.ini_options]
testpaths = ["tests", "src"]
markers = ["slow: slow by design, left out of the ordinary run"]
addopts = ["--strict-markers", "-m", "not slow"]

[tool.ruff]
target-version = "py311"

[tool.mypy]
strict = true
files = ["src", "tests"]
```

- `testpaths` names `tests` and the source folder, where the table tests beside the code are. A run with no path then finds the same tests for every caller.
- A test that is slow by design carries `@pytest.mark.slow`. `addopts` leaves it out of every run that does not say otherwise. The full run passes `-m "slow or not slow"`, and a task that changes its behavior runs it by name with `-m slow`. `--strict-markers` makes a mistyped marker an error.
- The interpreter version is in `.python-version`, and the dependencies are pinned in a lockfile or a requirements file that is committed.
- Each tool keeps its cache in the project root by default: `.pytest_cache`, `.ruff_cache`, `.mypy_cache`. They are ignored by version control and kept between runs. The keys `cache_dir` for pytest and mypy and `cache-dir` for ruff move them.
- pytest runs in one process. Where the project uses pytest-xdist, `-n auto` in `addopts` uses every core.
- Strictness is `strict` under `[tool.mypy]` and the rule selection under `[tool.ruff.lint]`. No tier passes a flag that loosens either.

## Pipeline Steps

The workflow is in the pipeline reference. These are the steps it leaves to the stack.

```yaml
      - uses: actions/setup-python@v7
        with:
          cache: pip
          cache-dependency-path: requirements.txt
      - run: python -m pip install -r requirements.txt
```

- The action reads the interpreter version from `.python-version`, and restores pip's download cache keyed by the hash of the file `cache-dependency-path` names. Name the project's lockfile there, and install with the project's own command.
- Where the project uses pytest-testmon, `.testmondata` is restored by an `actions/cache` step before the tests and saved after them.

## Setup Checklist

Audit the check script and the workflow against the pipeline reference first. These items are the Python part.

1. `.python-version` names the interpreter, and a lockfile or a pinned requirements file is committed.
2. pytest, ruff, and the type checker are configured in `pyproject.toml` and nowhere else: no `pytest.ini`, `setup.cfg`, `tox.ini`, `ruff.toml`, or `mypy.ini` holds a second copy.
3. `testpaths` covers `tests` and the tests beside the code, and `pytest --collect-only -q` from the root lists the same tests the full run runs, less the slow ones.
4. `slow` is registered under `markers`, `--strict-markers` is on, `addopts` deselects it, and the full run selects it.
5. The default run picks its tests through testmon or by part. The script holds no list of test files.
6. The check script and the workflow pass ruff and the type checker no option that `pyproject.toml` could hold.
7. The cache directories are ignored by version control.
8. The workflow's cache key hashes the same file the install step installs from.
