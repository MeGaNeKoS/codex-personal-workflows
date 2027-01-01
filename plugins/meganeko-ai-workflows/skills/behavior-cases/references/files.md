# Files And The Check Program

One folder in the repository holds the list:

| File | Holds | Written by |
| --- | --- | --- |
| `contract.json` | each operation with its inputs, fields, results, and callers | a program where a schema exists, else a person, from the help text, the public functions, or the screens |
| `words.jsonl` | the word list of `words.md` | its one owner |
| `cases/<area>.jsonl` | the cases, one on a line | the writers |
| `map/<area>.tsv` | what shows each case, by `tests.md`. Only once tests are tied to the list | whoever writes the tests |
| `rulings.md` | decisions where the sources were silent or disagreed, each with a number | whoever decides |

```json
{"operations": {"Bookings.Create": {
  "inputs": {"title": ["omitted", "empty", "at_max", "over_max"], "hour": ["omitted", "unknown_value"]},
  "fields": ["id", "title", "hour"],
  "results": {
    "created": {"outcome": "ok", "seen_as": {"status": 201}},
    "overlap": {"outcome": "refused", "seen_as": {"status": 409, "code": "booking.overlap"}},
    "invalid": {"outcome": "refused", "seen_as": {"status": 400}, "fields": ["field"]}},
  "callers": ["allowed", "no_right", "signed_out"]}}}
```

`inputs` lists for each input the classes that apply to it, and each of them needs a case. A result may have `fields` of its own. `seen_as` is free: it says how this kind of program shows the result, once, so no case repeats it. Leave out what the program does not have, such as `callers`.

| Program | Operation | Inputs | Fields | `seen_as` |
| --- | --- | --- | --- | --- |
| service | route or call | parameters, body members | answer members, headers | status, error code |
| command line tool | command | arguments, flags, standard input | output, files written | exit code, error text |
| library | public function | parameters | return value, changed arguments | error type |
| app with screens, game | action on a screen | typed values, choices, keys | what the screen shows | message, screen reached |
| job, pipeline | run | configuration, incoming data | records written, metrics | end state, log line |

## The check

`python <this skill>/scripts/check_cases.py <folder> [--passed <file>]`. `--passed` takes the names of the tests that passed in the last run, one on a line.

It prints errors, doubles, contradictions, gaps, and the counts of `tests.md`. A record of the wrong shape is an error and takes no part in the other checks. It exits with 1 for an error, a double, or a contradiction. A gap is printed and does not fail the check. Run it before every commit that touches the folder.

It cannot tell whether a record says what its source says, and it finds only the gaps of operations, input classes, results, and callers. Comparing with the source, and finding the states between operations, stays work for a reader.

## Rulings

A decision is written in `rulings.md` once, and the cases it decides are rewritten in the same change, with the ruling as their `source`. A case is always the current truth, so no reader has to know that a ruling overrides it.
