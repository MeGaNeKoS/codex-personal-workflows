# Architecture Document

Load when writing or changing a project's architecture document. It owns the document's format. Who decides a change to it is in [Core Practices](./core.md). For a new project, **also load** [Project Layout](./project-layout.md) and the layout its area branch owns before choosing modules. For a backend that is [Backend Project Layout](./areas/backend/project-layout.md): its layers give the modules, and its import column the dependencies.

The document is `ARCHITECTURE.md` at the project root, unless the project's instructions name another file. It is a map of the repository as it is now: no history, no argument for a decision, no plan. It stays short enough to read before the first change in a session, so a module is one table row, never a section of prose.

## Format

One opening paragraph, then five sections with these headings, in this order.

````markdown
# Architecture

Invoicing service: an HTTP API over one database. Execution starts in `cmd`, which builds the service and runs the API or the scheduled jobs. The tests in `tests/` build it the same way, on a test database.

## Modules

| Module | Path | Owns | Tested through |
| --- | --- | --- | --- |
| cmd | `cmd/` | wiring and startup of the API and of the scheduled jobs | a start and stop test |
| rest | `server/rest/` | HTTP routing, request decoding, response encoding | its routes |
| billing | `services/billing/` | invoices, payments, and the rules for both | the billing routes; a table test of the money rules |
| billing store | `repositories/billing/` | SQL queries and row mapping for billing | the billing routes, on the test database |
| csv | `pkg/csv/` | CSV encoding, with no product knowledge | a table test of `csv.Encode` |

## Dependencies

cmd -> rest, billing, billing store
rest -> billing
billing store -> billing
billing -> csv

## Boundaries

| Where | From | To | Converted by |
| --- | --- | --- | --- |
| HTTP request | JSON body | `billing.NewInvoice` | rest |
| Database row | the stored row | `billing.Invoice` | billing store |

## Libraries

| Concern | Library | Used by |
| --- | --- | --- |
| HTTP routing | `chi` | rest |
| SQL | `pgx` | billing store |
| Money | `shopspring/decimal` | billing |

## Function Map

```bash
ctags -R -x --_xformat='%F:%n  %K  %s %N%S %t' --languages=Go --kinds-Go=fsitacv --exclude='*_test.go' <module path>
```
````

## What Each Section Holds

- **Opening paragraph.** What the system is, where execution starts, and how the tests start it, in two or three sentences.
- **Modules.** One row per module. A module is a unit other code depends on as a whole: a package, a crate, or a top level directory. "Owns" states one responsibility. "Tested through" names the entry whose behavior tests cover the module, and any rule with its own table test.
- **Dependencies.** One line for each module that imports another: the module, an arrow, and the modules it may import. Every name on a line is a row of the Modules table. An edge that is not listed is forbidden. The graph has no cycle.
- **Boundaries.** Each place where data changes trust or representation, and the one module that converts.
- **Libraries.** One library per concern, and the modules that use it. A concern with no row has no library yet, and adding one is a decision. Where the code uses two libraries for one concern today, both get a row, and the Concern cell of each says which one new code uses.
- **Function Map.** The command that lists one module's functions and types for this repository, taken from [What Exists](./what-exists.md) with this repository's excludes filled in. Its output is produced when someone needs it and is never pasted into the document.

## Keeping It True

A change that adds a module, an edge, a boundary, or a library changes the document in the same change, once that decision has been made by whoever decides it. A document that disagrees with the code is a defect: report it.
