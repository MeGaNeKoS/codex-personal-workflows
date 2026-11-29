# Backend Testing

Load when a backend test is asked for. [Core Practices](../../core.md) owns the rules: a test is written only when it is asked for, once the code it covers is complete, and it covers a behavior once, through the entry a caller uses, with the program's own parts real. This reference owns what that means in a backend.

## Through The Transport

- A use case is tested through the transport that triggers it: a request to its route, a message to its consumer, a run of its scheduled job. The test builds the program with the function the entry point calls, under a test configuration.
- The program's own store is real: a test instance of the same engine, migrated by the program's own migrations, holding no rows another test left. One test then covers the query, the row mapping, and the transaction along with the rule.
- The test asserts what the caller sees: the response, its error body, and what a later request returns. It reads the store directly only for a state no request shows.
- A system the program does not own is replaced at the outbound client's transport, so the client's request building, decoding, time limit, and retry run for real. The clock and the source of identifiers are stand-ins the test controls.

## Below The Transport

A test below the transport is written only when the user asks for it by name, and it is one of two kinds.

- A table test beside the code of a pure rule with many cases, such as a price or a state transition.
- A test, at the function that owns it, of a guarantee no request can trigger: a write that fails midway, a row an older version wrote, a migration over existing data.

Nothing else is tested there. A service tested against a fake repository, and a repository tested apart from the route that uses it, test one behavior twice and the wiring between them never.

## Applied

| Risk | Tested through | Stand-in |
| --- | --- | --- |
| A refused payment leaves a saved order | the place order route | the payment system, refusing |
| SQL returns wrong rows, or mapping loses a field | the route that reads them | none |
| The 404 body is not problem+json | the route, asked for a missing record | none |
| Two requests take the same slot | two requests at once to the route | none |
| Retry fires twice on a 503 | the route that calls the system | the system's transport, answering 503 |
| Order total math is wrong | a table test of the total rule | none |
| Old rows fail to decode after a schema change | the store's read, over rows seeded in the old form | none |

```ts
// Wrong: asserts call order and private structure. Passes while the product breaks.
expect(repo.save).toHaveBeenCalledBefore(payments.charge)
expect(service._buildRow).toHaveBeenCalled()

// Right: one request through the built program, asserting what the caller sees.
payments.refuseNext()
const placed = await app.request('/orders', { method: 'POST', body: JSON.stringify(order) })
expect(placed.status).toBe(402)
const fetched = await app.request(`/orders/${order.id}`)
expect(fetched.status).toBe(404)
```

The last assertion is the point: it tests the invariant, no saved order after a refused payment, not the call sequence that implements it today.
