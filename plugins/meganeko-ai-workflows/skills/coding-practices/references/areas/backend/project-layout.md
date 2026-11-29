# Backend Project Layout

Load when starting a new backend, adding a top-level folder or a context, or deciding which folder a new file goes in. It owns how a backend's responsibilities become folders, in any language. An existing repository that already chose a layout keeps it.

**Also load:** [Project Layout](../../project-layout.md), which owns what holds for the folders of every project.

## Layers At The Top, Contexts Inside

The top-level code folders are the layers. Inside a layer, each context gets one folder. A context is a part of the product with its own rules.

| Folder | Holds | May import |
| --- | --- | --- |
| `server/<transport>` | one folder per way a use case is triggered, such as `rest`, a queue consumer, or a scheduled job: routes, controllers, request and response shapes, error to protocol mapping | `services`, `pkg` |
| `services/<context>` | the context's types, rules, use cases, and errors | another context under `services`, `pkg` |
| `repositories/<context>` | queries, and the mapping between stored rows and the service's types | `services`, `infrastructure`, `pkg` |
| `repositories` itself | an aggregator, only when one is needed: the stores as one group, and a transaction that spans contexts | its own context folders, `services`, `infrastructure`, `pkg` |
| `outbound/<system>` | clients for systems the project does not own | `services`, `infrastructure`, `pkg` |
| `infrastructure/<concern>` | configuration, connections, technology with no product knowledge | `pkg` |
| `pkg/<concern>` | code with no product knowledge that several layers use, such as logging | nothing in the project |

The entry point sits where the language starts a program, outside the layers. It imports every layer: one function builds everything once, and the entry point calls it and starts a transport. The behavior tests in `tests/<context>` call the same function, so it sits where a test can import it. A service imports no other layer but `pkg`: it declares what it needs, and the entry point hands it the implementation. The reasons are in [Architecture And Dependencies](./architecture-and-dependencies.md), the wiring in [Composition And Lifecycle](./composition-and-lifecycle.md).

Two context folders of one layer never import each other, except under `services`. Where one use case writes through several contexts in one transaction, the aggregator of the repository layer owns that transaction, as [Composition And Lifecycle](./composition-and-lifecycle.md) describes.

A reader finds a behavior by its layer and its context: the answer is the path.

A new context is an architecture decision: ask. Once decided, it is a folder of that name in each layer that needs one.

## The Language's Habit Does Not Replace It

Where a language community's habitual project skeleton differs from this layout, this layout wins: the layers sit directly inside whatever folder the language needs, and a folder that is only habit, such as `internal/` in Go, is not created. [Project Layout](../../project-layout.md) owns the rule.

## What Not To Create

- A folder per domain that holds every layer.
- A shared folder for types. A product type lives in its context under `services`; a request or response shape lives with its transport.
