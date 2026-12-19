# Rust Language

Use this branch for Rust crates, async services, traits, ports/adapters, repositories, outbound clients, error types, newtypes, validation boundaries, tests, and backend code.

## Routing

| Changed concern | Load |
| --- | --- |
| Trait seams, generic versus dynamic dispatch, service construction, module or `lib.rs` shape | [Service Shape](./service-shape.md) |
| Newtypes, domain values, boundary parsing, validated constructors, error types, test fakes | [Values And Boundaries](./values-and-boundaries.md) |
| Async runtime, task structure, cancellation, or concurrency | [Async](./async.md) |

## Gates

- Traits exist for real external or test seams, not for every struct.
- Domain modules stay free of web framework, RPC framework, database client, vendor SDK, and tracing types.
- Untrusted input is validated at the boundary through `TryFrom`, `FromStr`, serde validation, or an explicit constructor.
- Unchecked conversion helpers never substitute for that validation.
- Carriers for [Secure Coding](../../secure-coding.md): SQL as a bind parameter, a command through `std::process::Command` and `arg` with no shell, a URL through the `url` crate's setters, a log value as a `tracing` field, a literal in a pattern through `regex::escape`. Never `format!`, `+`, or `replace` into such text.
- A secret comes from the operating system's generator, is compared in constant time, and sits in a type whose `Debug` hides it, each through the crate the architecture document names.

## Build Loop

- While writing, check only the crate you changed, `cargo check -p <crate>`, with incremental compilation on, as the dev profile has it by default. The workspace build, `cargo clippy --all-targets`, `cargo fmt`, and the tests run once, before the report.
- In that run, apply `cargo fmt` and `cargo clippy --fix` first, then fix what is left; never rerun only to see them clean.
- Before adding a variant to an enum other code matches on, list those matches with `rg` and change each in the same edit.
- Never `cargo clean` or touch the source tree to force a rebuild. A stale build is a defect in the build setup: report it rather than work around it.

## Build Setup

- A compiler cache set as `RUSTC_WRAPPER` is not assumed to store clippy's units for workspace crates: read its statistics after a lint run. Where it does not store them, the shared target directory is the lint cache, and keeping it fresh is what makes lint fast.
