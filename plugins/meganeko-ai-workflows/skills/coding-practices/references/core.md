# Core Practices

Load this for every non-trivial change. It owns who decides structure, the change map, and the universal gates: rules that apply regardless of area, language, framework, or protocol.

## Who Decides

Structure is decided before the code, by whoever holds the whole picture. The coder builds inside it.

- **You were given a change map**, in a brief, a ticket, or the request. That map is the decision. Check every edit against it. When the work needs an owner, a dependency, or a boundary crossing the map does not name, stop and ask. Choosing one yourself is deciding architecture.
- **You are a subagent and a non-trivial task came with no map.** Ask the lead for one before editing.
- **You work directly for the user, or you are the lead writing a brief.** Draft the map yourself from the architecture document and the code, and state it before the first edit.

"Ask" in this skill means: ask the lead when you have one, and the user when you do not.

The declared owners and the allowed dependencies live in the project's architecture document: `ARCHITECTURE.md` at the project root, unless the project's instructions name another file. Read it before your first change in a repository. It also names the library the project uses for each concern and the command that lists a module's functions; its format is in [Architecture Document](./architecture-document.md). Where a project has none, the existing code is the declaration: follow its structure and do not invent a second one. A new project gets its architecture document before its first code. If it has none, ask for it.

These are decisions, and you ask before making any of them:

- a new module: a new package, crate, top level directory, or any unit the architecture document lists;
- a responsibility moving from one module to another;
- a new library or service the project depends on;
- a new table, field, or stored record the task did not name;
- your own version of a job that a library the project uses already does.

A new file inside an existing module, for a responsibility that module already has, is not a decision. Create it.

## General Engineering

- Match existing repository style and keep changes scoped to the requested behavior before introducing a new convention.
- Export only what code outside the module uses, in this change or already. Everything else stays private to its file or module.
- Prefer existing language, platform, framework, and repository primitives over a new library. For a concern the architecture document lists a library for, use that library. A new library is a decision under Who Decides: when the work seems to need one the task did not name, report what it is for and what it would replace, and do not add it.
- Do not create vague cross-owner buckets such as `utils`, `helpers`, or `common`. Use a named responsibility or a repository-designated neutral primitive family.
- Code that runs in only one context (server only, browser only, inside a request, inside a transaction) learns that from one named place, such as a parameter or a single `isServer` module, never from checks scattered through the code.
- A job, thread, or worker count for a build, a test run, or a tool comes from the host's core count, divided by the share your brief gives where other runs use that host, and whole where it gives none, never a fixed small number: a fixed cap leaves a large host idle.
- Scratch belongs to its task. A task's scratch, logs, copies, and worktrees go in `.scratch/<task>/` at the project root, which whoever creates it lists as `.scratch/` in `.git/info/exclude` where the project is a git repository, and the folder is removed when the task closes. A benchmark's final report stays, with the setup that produced it: the configuration, the commit, the host, and the command.
- Finished work is shown by a run. Each result the task asks for is seen in the built program, reached the way its caller reaches it: a request, a command, a screen. A result that needs earlier state, such as a record dated in the past, gets that state put into the program's own store before the run. A result only a changed program could show, such as a store that fails, gets no run: no scratch entry, stand-in, or altered build is written for it, and the report names it as not shown, with the reason and the function that handles it. The report gives each run as the request or command and what came back. A result a run can reach is not met until a run shows it. None of this needs a test, and none is written for it.

## The Change Map

Five lines that fix the structure of a non-trivial change before any edit.

```text
Responsibility : which owner gains or loses behavior
Dependency     : each edge added, removed, or relied on, its direction,
                 and any edge that must not be added
Boundary       : where trust or representation changes, and who converts
Seam           : the entry a caller reaches each changed behavior through
Reuse          : the existing functions and types the change calls,
                 each with its file, and the library facility for
                 each standard job
```

Worked example, adding "export invoices as CSV" to a billing feature:

```text
Responsibility : billing feature owns the export command and its UI trigger.
                 CSV encoding is a neutral primitive (no billing knowledge).
Dependency     : billing/export -> csv primitive        (allowed, neutral)
                 billing/export -> billing/invoice types (allowed, same owner)
                 csv primitive  -> billing               (FORBIDDEN, would invert)
Boundary       : Invoice (domain-safe) -> CSV rows (external representation),
                 converted in billing/export, not inside the csv primitive.
Seam           : the export command, run on stored invoices.
Reuse          : csv/encode encodeRows; billing/invoice Invoice, InvoiceLine,
                 listInvoices.
```

The forbidden edge is the point. If the CSV primitive needed to know about invoices, it is not a neutral primitive and the split is wrong.

The Reuse line is written from the list of what the module holds, never from memory. It is a floor: whoever builds still looks before adding a function, as [Function Shape](./function-shape.md) says. For a standard job, such as a timeout, routing, a retry, or parsing, the line names the library facility to use or wrap, looked up in the library: a coder left to choose writes its own.

The map uses four words in a fixed sense:

- **Owner**: the one module or file that holds a responsibility. Every behavior has exactly one.
- **Dependency**, or **edge**: one module importing or calling another. A third-party package the project installs is a library, and the map's Dependency line does not list it.
- **Boundary**: a place where data changes trust or representation, such as a request body becoming a domain type, or a database row becoming an entity.
- **Seam**: the entry a caller of the program reaches a behavior through: a route, a command, a screen, a library's public function. A test of the behavior goes through it.

## Universal Gates

Stop if a change requires any of these, and resolve it by asking, under Who Decides. Do not pick an answer and move on.

- **Undefined owner.** Every changed responsibility has exactly one named owner before editing.
- **Forbidden dependency.** An edge the change map or the architecture document forbids stays forbidden however it is reached. A barrel, alias, callback, context, store, cast, or service locator does not make an inverted edge valid.
- **Weak promotion.** Promotion is moving code out of the module that owns it into a shared one. Promote only when a second production caller, outside the module that owns the code, needs it today, and only to an owner the architecture names. A generic name, a repeated import, a large file, a test that calls it, or predicted reuse is not evidence.
- **Lost domain-safe value.** A value that was validated or parsed into a domain type stays in that type through internal code. Convert it to a raw string, number, or map only at a boundary that needs the raw form. Decode where trust or representation changes, not where a directory is named `api`.
- **Unjustified abstraction.** Add an interface, trait, or type parameter only when the code has two implementations today, when the allowed dependencies make a module declare what it needs instead of importing what provides it, when a test must replace an outside system, a clock, or a random source, or when one algorithm is reused over several types. Otherwise there is no abstraction.
- **Hidden runtime service.** A database, a network client, a clock, a random source, or any other runtime service reaches the code that uses it as an explicit parameter or constructor field, wired in one place. Do not inject a pure deterministic helper for symmetry.
- **Missing seam.** Each changed behavior has one entry a caller reaches it through, named in its change map. A test of it goes through that entry: a test of a private helper, or of one layer against a stand-in for the layer under it, checks the structure and passes while the behavior breaks.
- **Silent failure.** Every error either propagates, or is handled with a stated reason and a structured log carrying context. `.ok()`, `unwrap_or_default()`, `let _ =`, an empty catch, or any other quiet fallback standing in for an error is not a substitute for handling it unless the design states why. A default in place of an error is never improvised.
- **Implied state.** A thing that moves through stages, such as an order, a job, or a connection, has one state type with named values. One function owns the transitions: it takes the current state and what happened, and returns the next state or a refusal. No other code sets the state, and none works the stage out from a combination of fields, such as an empty timestamp beside a flag: two fields can disagree, one state value cannot. Code that branches on the state names every value, and an unknown value is an error, never a default branch that carries on. A wrong state the code cannot express needs no test to catch it.
- **Hand-joined text.** A value is data and never becomes part of text another parser reads, such as a query, a command line, a URL, a file path, a header, markup, or a row of an export. It reaches that parser through the carrier that keeps data apart from code, never by formatting, joining, or replacing it in, and never by rejecting or escaping characters. [Secure Coding](./secure-coding.md) owns the carriers and every other security rule.
- **One rule, two places.** A product rule, a limit, a message, or a conversion is written once, in the module that owns it, and every other place calls it. A copy drifts: when the rule changes, one place keeps the old one. A second module that needs it gets an edge to the owner, decided under Who Decides, never a copy.

If a change cannot proceed without violating a gate, report the structural conflict rather than routing around it.

## File Growth And Test Files

- Split along stable lines of responsibility. File size, file count, and directory count are audit signals, not reasons to split code that exists.
- A file over 1000 lines is full, whatever it holds, tests included. The gate applies to additions only. New behavior goes to the file that owns that responsibility, existing or new. A fix or small change to code already there stays put.
- A function reworked end to end moves to its owner, with its tests and call sites, unless moving it drags private state out or forces visibility open. Then it stays, and the report says why.
- Cohesion decides both ways: one function per file is as wrong as a huge file. A file holds one responsibility, usually several functions that change together.
- Splitting or reorganizing code you were not already changing is a sweep. It waits for the user to ask: name it in your report and leave it. Extracting the function you were already changing is not a sweep.
- A change adds a test only when the user, the ticket, or the brief asks for that test. It adds no other, and no code that only a test would call. Correct behavior comes from the plan, the types, and explicit state, never from a test that catches the defect afterward. A test that already exists and that the change reaches stays true: it changes with the behavior.
- Nobody proposes a test or asks whether to add one. A test that was asked for is written once the code it covers is complete, as work of its own and never alongside that code. A test below the entry is written only when the user asks for it by name.
- A test protects a behavior: something a caller of the program can observe. It goes through the entry that caller uses, such as a route, a command, a screen, or a library's public function, with the program built by the function its entry point calls and its own parts real, its data store included. A stand-in replaces only what the program does not own or control: an outside system, the clock, a random source. A behavior is tested once; the layers under the entry get no test of their own for it.
- A test below the entry is one of two kinds: a table test beside the code of a pure rule with many cases, values in and a value out; or a test, at the function that owns the guarantee, of a case no caller can cause through the entry, such as a write that fails midway.
- A test fails when the behavior it protects is removed. It is written against finished code, so that is settled before it is written: follow the test through the code and say what it would observe with the behavior not built. Where that equals what it observes now, the test proves nothing. Never break finished code to watch a test fail. A test that fails because the finished code is wrong has found a defect: it is reported with its output before that code changes.
- A test gives the same result on every run, alone or with the others: it builds the state it needs and relies on nothing another test left. Where it waits for something to happen, it waits for the event itself, under a limit that fails the test, and never sleeps for a fixed time and assumes the event happened. It releases what it opens on every exit, a failed assertion included.
- Cases of one behavior that differ only in input and expected result are rows of one test, each row named for its case; positive and negative rows sit in separate tests, each in its own file. A case that needs its own setup or its own assertions is its own test.
- A test run covers what the change can reach, and it happens once, before the report: the tests of every part of the product the change touched, in `tests` and beside its code, and of every part that calls the changed code; code that every part runs through reaches them all. A change that reaches no code, such as a typo in text nothing parses, runs no test.
- A test that is slow by design, such as one over a large data set, is marked so the ordinary run skips it, and is run by name when the behavior it protects changes.
- Code that only tests call lives with the tests. A production file holds nothing that production code never calls.
- Behavior tests live in a `tests` folder beside the code folders, one folder per part of the product. A test file holds one behavior area with every case of it: positive cases in one file, negative cases in a sibling file, and never one file per case. The pair is named `<area>_positive` and `<area>_negative`, in the language's test file form. Parsing a config file is one area; a missing key, a wrong type, and an empty file are cases of it and share the negative file. A second behavior area means a second file, however short the current one is. A test file that reaches 1000 lines splits by sub-behavior, positive and negative still apart. The rule binds tests that exist as it binds new ones: a test file a task adds, or reworks end to end, takes this layout, and one it only repairs stays where it is. Moving a suite that is off this layout is a sweep the user asks for: one part of the product per batch, each test moved whole, and the same count of tests, and of passing tests, after the batch as before it. Where a language keeps unit tests inside the source file, its language branch says how this rule applies there.
