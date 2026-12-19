# TypeScript/JavaScript Language

Use this branch for TypeScript/JavaScript code in frontend or backend contexts, API clients, validation, state modules, component props, event contracts, generated client usage, type safety, build configuration, and library choices.

## Routing

| Changed concern | Load |
| --- | --- |
| External runtime data, schemas/parsers, canonicalization, domain-safe values, brands, or trusted construction | [Runtime And Domain Values](./runtime-and-domain-values.md) |
| Finite internal variants, discriminated unions, or exhaustive behavior | [Closed States](./closed-states.md) |
| `any`, assertions, direct casts, double casts, or external/framework typing gaps | [Casts And Escape Hatches](./casts-and-escape-hatches.md) |
| Generic API relationships, constraints, or inference | [Generics](./generics.md) |
| A requested test of a static non-assignability, inference, schema-output, or exhaustiveness guarantee | [Type Contract Tests](./type-contract-tests.md) |
| File layout, `type` versus `interface`, barrels, strictness settings, or client responsibilities | [Module Shape](./module-shape.md) |
| Running, setting up, or auditing the checks, in plain TypeScript, Svelte, or React: the commands of each tier, the tests a change reaches, the configs, the pipeline steps | [Checks](./checks.md) |

## Processing Order

Apply in this order; a later step never substitutes for an earlier one.

1. Treat data without a runtime guarantee as `unknown` and establish its contract through Runtime And Domain Values.
2. Model finite internal behavior through Closed States, only after boundary validation established the variant.
3. Use Casts And Escape Hatches only for a contained external typing limitation.
4. Use Generics only when callers depend on a real relationship.
5. Use Type Contract Tests when a test of a static guarantee is asked for.

## Gates

- Untrusted input is `unknown` until a runtime parser establishes its contract.
- No `any`, direct assertion, or double cast hides a boundary, product-model, or generic-relationship problem.
- A declaration, generated interface, assertion, or `enum` does not validate runtime data.
- Carriers for [Secure Coding](../../secure-coding.md): SQL through the driver's parameter array or a tagged template that binds, a command through `execFile` or `spawn` with an argument array and no `shell`, a URL through `URL` and `URLSearchParams`, markup through the framework's text binding or `textContent`. Never an untagged template literal, `+`, or `replace` into such text, and never `innerHTML`, `eval`, or `new Function` on a value.
- A token comes from `crypto.randomBytes`, `crypto.randomUUID`, or `crypto.getRandomValues`, never `Math.random`, and is compared with `crypto.timingSafeEqual`.
- When the correct contract requires a product or API decision, ask instead of encoding an assumption: the lead when you have one, the user when you do not.
- Behavior tests are `tests/<part>/<area>_positive.test.ts` and `<area>_negative.test.ts`, `.tsx` where the test renders a component, as [Core Practices](../../core.md) places them, and the test runner's include pattern covers `tests/`. A table test of a pure rule is a `.test.ts` file beside it. How they are selected and run is in [Checks](./checks.md).
