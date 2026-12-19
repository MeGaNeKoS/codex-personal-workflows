# TypeScript Checks

The TypeScript side of a project's checks, in plain TypeScript, Svelte, or React: the commands of each tier, the tests a change reaches, the configs, the pipeline steps, and a checklist to audit a setup against. The rules these serve are in [Build And Gate Pipeline](../../build-pipeline.md): the tiers, the check script, and the pipeline. Read it first.

## Commands

`<changed>` is the changed files of the language, and `<package>` a package that holds one.

| Tier | Commands |
| --- | --- |
| Per change | `tsc --noEmit -p <package>`; in a Svelte project `svelte-check --tsconfig ./tsconfig.json --incremental`, which checks the whole project and reuses its disk cache |
| Before a commit | `biome check --write --no-errors-on-unmatched <changed>`, or the project's linter and formatter over the same files; the type check above; `vitest related --run --passWithNoTests <changed>` |
| Full | `biome ci . --error-on-warnings`; the type check; the production build; `RUN_SLOW=1 vitest run` |

- `--run` makes `vitest related` end instead of watching. `--passWithNoTests` is there because a change may reach no test. With no changed file of the language, the step is skipped, never called with an empty list.
- `--no-errors-on-unmatched` is there because the changed files may hold none that Biome handles.
- One part of the full run's tests is `RUN_SLOW=1 vitest run --shard=<i>/<n>`.
- One test while it is being written: `vitest run tests/<part>/<file>`.

## What A Change Reaches

Vitest takes reach from the module graph: `vitest related` runs the test files whose imports lead to one of the files it is given, and a changed test file in that list runs too.

- A repository of several packages needs a second step, because the module graph of one package does not see the others. The workspace tool selects the changed packages and the packages that depend on them, and the test step runs inside each. With pnpm that is `pnpm --filter "...[<merge base>]" run <script>`. With Turborepo it is `turbo run <task> --affected`, with `TURBO_SCM_BASE` set to the base revision; on a shallow checkout it treats every package as changed.
- The type check has no form for a list of files. `tsc -p` checks the whole project of that package, and its incremental state is what makes a second run cheap.
- No import bounds these: the lockfile, `package.json`, `vitest.config.*`, `vite.config.*`, `tsconfig*.json`, and a file a test reads from disk. A change to one is an input the selection cannot bound, and the pipeline reference says what the default run does then.

## Configs

```ts
import { configDefaults, defineConfig } from 'vitest/config'

const slow = process.env.RUN_SLOW ? [] : ['**/*.slow.test.{ts,tsx}']

export default defineConfig({
    test: {
        include: ['tests/**/*.test.{ts,tsx}', 'src/**/*.test.{ts,tsx}'],
        exclude: [...configDefaults.exclude, '**/dist/**', '**/.scratch/**', ...slow],
    },
})
```

| File | Keys that matter |
| --- | --- |
| `vitest.config.ts` | `test.include` covers `tests/` and the tests beside the code; `test.exclude` spreads the defaults and adds build output, generated files, and scratch; `maxWorkers` and `pool` are left at their defaults, which use every core but one; `cacheDir` is where the result cache is kept |
| `tsconfig.json` | `strict` is never turned off; `noEmit`; `incremental` with `tsBuildInfoFile` in an ignored directory; `include` names the source and the tests, so the tests are type checked |
| `biome.json` | the formatter and linter rules, the ignored files, and `vcs`, so Biome skips what version control ignores |
| `package.json` | `packageManager` pins the package manager, and one lockfile is committed. A script that runs a check calls the check script and passes no flags of its own |
| `.node-version` | the Node version for every caller |

- A test that is slow by design is in a file named `<area>_positive.slow.test.ts`. The config leaves it out unless `RUN_SLOW` is set, the full run sets it, and a task that changes its behavior runs the file by name with `RUN_SLOW=1`.
- In a Svelte project the type check is `svelte-check`, which reads the same `tsconfig.json`.

## Pipeline Steps

The workflow is in the pipeline reference. These are the steps it leaves to the stack.

```yaml
      - uses: actions/setup-node@v7
        with:
          node-version-file: .node-version
          cache: npm
      - run: npm ci
```

- The action restores the package manager's download cache, keyed by the hash of the lockfile. It does not cache `node_modules`: `npm ci` installs exactly what the lockfile names on every run.
- With pnpm, pnpm is installed before this step, `cache` is `pnpm`, and the install is `pnpm install --frozen-lockfile`.

## Setup Checklist

Audit the check script and the workflow against the pipeline reference first. These items are the TypeScript part.

1. `.node-version` and `packageManager` pin Node and the package manager, and exactly one lockfile is committed.
2. One `vitest.config.ts`, one `tsconfig.json`, and one linter config for each package. No `package.json` script passes a flag that a config could hold.
3. `test.include` covers `tests/` and the tests beside the code, and `test.exclude` covers dependencies, build output, generated files, and scratch.
4. `tsconfig.json` includes the test files and leaves `strict` on.
5. Each test that is slow by design is in a `.slow.test` file, the config leaves those out unless `RUN_SLOW` is set, and the full run sets it.
6. The default run selects its tests with `vitest related` over the changed files, and in a repository of several packages through the workspace tool first. The script holds no list of test files.
7. For one changed source file, the test files `vitest related` ran include every test file that imports it.
8. No `maxWorkers`, `--maxWorkers`, or `pool` setting lowers the worker count.
9. The incremental state of the type check and the cache directory are ignored by version control.
10. The workflow installs with the frozen lockfile and keys its cache by that lockfile.
