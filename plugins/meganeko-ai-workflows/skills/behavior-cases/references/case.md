# The Case

One JSON object on one line. Empty members and default values are left out.

| Member | Holds |
| --- | --- |
| `id` | a stable name, never reused |
| `do` | one operation, by its published name |
| `as` | the caller's relation to the operation: `required` (holds the right it needs), `no_right`, `signed_out`, `revoked` |
| `given` | the state before the call, one word for each dimension |
| `with` | the class of each input that decides the result, under its published name |
| `expect` | the answer: `status`, `code`, `body` fields, `headers`, or `outcome` (`ok`, `refused`) where the source gives no number |
| `after` | readings with other operations, or `{"unchanged": operation}` |
| `sample` | example values that decide nothing |
| `source` | file and line of the promise |
| `path`, `step` | the sequence a case belongs to, and its place in it |

```json
{"id": "BOOK-07", "do": "Bookings.Create", "given": {"room": "booked_same_hour"}, "expect": {"status": 409, "code": "booking.overlap"}, "after": [{"unchanged": "Bookings.List"}], "sample": {"hour": "09:00"}, "source": {"file": "booking.md", "line": 41}}
{"id": "BOOK-08", "do": "Bookings.Create", "with": {"title": "over_max"}, "expect": {"status": 400, "code": "request.invalid", "body": {"errors.field": "title"}}, "sample": {"length": 121}, "source": {"file": "booking.md", "line": 44}}
```

## Rules

1. **One answer, one record.** One record is one behaviour is one check: one operation, one caller, one input, one answer. The same rule on ten operations is ten records, so the count of the list is the count of behaviours. Success and refusal, two error codes, or two moments are separate records.
2. **The state decides in `given`, `with`, or `as`, never only in `sample`.** Cover the sample: the record must still say why this answer comes.
3. **The caller is `as`, the thing acted on is `given`, the input is `with`.** A thing that does not exist is `given`, not an input. The state of a thing an input refers to is a class of that input.
4. **The answer is compared by a program.** Each value is a literal or a form from the table below, never a sentence and never a summary such as `valid: true`.
5. **`expect.body` names published fields only.** A promised field the contract lacks is a finding, not a name to invent.
6. **What another operation shows is a reading in `after`.** What no operation shows stands in `expect.seen`, at one of a few places: `log`, `store`, `queue`, `host`, `time`.
7. **`status` is a number, exactly one.** Where the protocol names its statuses, as gRPC does, the name is the `code`. A source that allows two answers is undecided: get a ruling.
8. **An answer the source does not state is not added.** With no number given, write `{"outcome": "refused"}`, never a guessed status.
9. **A sequence is a path.** Each step is an ordinary record that starts in the state the step before it left. Its `given` names only what differs from that.

| Meaning | Form |
| --- | --- |
| a field is there | `"present"` |
| in the list, not in the list | `{"contains": {...}}`, `{"absent": {...}}` |
| how many | `{"count": 2}`, `{"min": 1}`, `{"max": 500}` |
| in this order | `{"order": ["starts_at", "asc"]}` |
| the same as before, as another value | `{"unchanged": operation}`, `{"same_as": "$first"}` |
| different, later | `{"not_same_as": "$first"}`, `{"later_than": "created_at"}` |
| nowhere in the whole answer | `{"absent_anywhere": "$secret"}` |
| within a time | `"within": "30 s"` beside the reading |

`$name` stands for a value the setup made.
