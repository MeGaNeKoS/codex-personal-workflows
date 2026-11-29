# Project Layout

Load when starting a new project, adding a top-level folder, or deciding which folder a new file goes in. It owns what holds for the folders of every project, in any language and any area. The area branch owns the folders themselves: [Backend Project Layout](./areas/backend/project-layout.md), the owner table in [Frontend Ownership And Dependencies](./areas/frontend/ownership-and-dependencies.md), or the Layout section of [Command Line And Library](./areas/cli/INDEX.md). Where no area branch fits, propose the folders from the rules below, in the architecture document. An existing repository that already chose a layout keeps it.

## The Path Is The Answer

- Every responsibility has one folder or file, named for it. A reader finds a behavior by its path, without searching.
- Code that adapts a framework, a transport, or a store holds no product rule. The rule lives with its owner, and the adapter calls it.
- What lives as long as the program, such as a connection or a client, is built once, where the program starts, and handed to what needs it.
- A new top-level folder, or a new part of the product, is an architecture decision: ask.
- A folder that holds no product code sits beside the code folders: migrations, and `tests`, which holds the behavior tests in one folder per part of the product.

## The Language's Habit Does Not Replace It

Where the habitual project skeleton of a language or a framework differs from the layout, the layout wins.

- A folder the language or the framework needs stays, such as the source root a build expects, the package that names the imports, or a folder the framework reads routes from, and the layout sits directly inside it.
- A folder that is only habit is not created: a wrapper that hides the layout, a catch-all source folder the build does not need, or a folder whose only job is to stop other projects importing code that nothing imports (`internal/` in Go is one).

## What Not To Create

- A folder that postpones an ownership decision, such as `models`, `dto`, `entities`, `types`, `utils`, `helpers`, `common`, or `shared`. A type or a helper lives with the responsibility that owns it.
