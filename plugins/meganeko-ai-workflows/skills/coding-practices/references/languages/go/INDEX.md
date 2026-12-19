# Go Language

Use this branch for Go code: error types, test seams, package layout, and domain-sensitive values. The lines about handlers, services, repositories, and outbound clients apply to backend services; a command line tool or a library skips them.

- Keep handlers thin and push orchestration into services/use cases.
- Use handlers as controllers: read dependencies from the handler's constructor fields, call services, and return typed outputs and errors. Request context carries request-scoped values (deadline, trace, authenticated caller), never services.
- Define interfaces at the consuming side when they represent real seams.
- A service declares what it needs from a store or an outbound client as an interface, because it imports neither layer. Tests run on the real store; a stand-in implements an interface only for an outside system, a clock, or a random source.
- Use constructor injection for services.
- A context has one package in each layer, and they share a name. Import each under an alias that names the layer, such as `billingservice` and `billingrepo`.
- Return typed/domain errors where callers need to distinguish behavior.
- Keep database and external client types out of domain logic.
- Keep repositories for owned data stores only. Put third-party APIs and other services under outbound clients.
- Use repository aggregators for owned storage dependencies and outbound aggregators for external services when grouping is useful.
- Keep each domain's errors in that domain's package, and one mapping per protocol (HTTP, gRPC, broker) at that protocol's boundary.
- Avoid services importing transport packages. Avoid repositories importing handlers.
- Avoid global mutable dependencies except deliberate process-level infrastructure.
- Use named types for domain-sensitive primitives when they prevent mistakes, for example different ID types, duration units, token values, or secret values.
- Add constructors when validation is needed.
- A state is a named type with a constant for each value, and one function that returns the next state or an error. A `switch` on it lists every value, and its `default` returns an error.
- Keep DTO and model definitions in their own file once code outside the package uses them. Do not split tiny packages just to mirror a template.
- Use constants for domain rules, protocol values, retry limits, timeout values, and validation bounds. Keep constants near the package that owns the rule.
- Behavior tests are packages under `tests/<part>/` and see exported names only. `package main` cannot be imported, so `main` only calls the function that builds the program, exported from a package the architecture document names. A table test of an unexported rule is a `_test.go` file beside it. Coverage of code run from `tests/` needs `-coverpkg=./...`.
- Every package under `tests/` imports the whole program, so name the parts the change reaches: `go test ./tests/<part>/...`, with `-run` naming one test while it is being written. An unchanged package prints `(cached)`; never pass `-count=1`, which turns the cache off. Pass `-race` once, in the run before the report.
- A test that is slow by design sits in a file that starts with `//go:build slow`. Only a run with `-tags slow` compiles it, so the task that changes its behavior runs it that way, by name.
- Carriers for [Secure Coding](../../secure-coding.md): SQL through placeholder arguments of `database/sql`, a command through `exec.Command` arguments with no shell, a URL through `net/url`, markup through `html/template`, a log value as a `log/slog` attribute, a literal in a pattern through `regexp.QuoteMeta`. Never `fmt.Sprintf`, `+`, or `strings.Replace` into such text.
- A name from outside opens through `os.Root`. A secret or token comes from `crypto/rand` and is compared with `subtle.ConstantTimeCompare`.

```go
// Wrong: both are strings, so a customer ID passes as an order ID.
func findOrder(orderID string) (Order, error)

// Right: passing a CustomerID where an OrderID is expected does not compile.
type OrderID string
type CustomerID string

func findOrder(orderID OrderID) (Order, error)
```
