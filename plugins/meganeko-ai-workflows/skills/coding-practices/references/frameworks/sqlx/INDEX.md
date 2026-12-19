# SQLx Library

Use this branch for Rust database adapters implemented with SQLx.

- Keep SQLx types and row mapping inside the repository adapters.
- Keep repository interfaces in the owning domain or service boundary.
- Validate and convert database rows into domain-safe types before returning from repositories.
- Use transactions explicitly where multiple writes must commit atomically.
- Keep query constants or query files discoverable near the repository that owns them.
- A value reaches SQL only as a bind: an argument of `query!` or `query_as!`, `.bind()`, or `QueryBuilder::push_bind` for a query built at run time. `push` and `format!` take only fixed text the code holds. [Secure Coding](../../secure-coding.md)
- Do not leak connection pools into domain logic.
