# Files And The Check Program

One folder in the repository holds the list:

| File | Holds | Written by |
| --- | --- | --- |
| `contract.json` | each operation with its inputs, answer fields, codes, and callers | a program, from the published contract |
| `words.jsonl` | the word list of `words.md` | its one owner |
| `cases/<area>.jsonl` | the cases, one on a line | the writers |
| `map/<area>.tsv` | what shows each case, by `tests.md` | whoever writes the tests |
| `rulings.md` | decisions where the sources were silent or disagreed, each with a number | whoever decides |

```json
{"operations": {"Bookings.Create": {
  "inputs": {"title": ["omitted", "empty", "at_max", "over_max"], "hour": ["omitted", "unknown_value"]},
  "fields": ["id", "title", "hour"],
  "codes": {"booking.overlap": 409, "request.invalid": 400},
  "callers": ["required", "no_right", "signed_out"]}}}
```

An input lists the classes that apply to it, and each of them needs a case. A command line tool is described the same way: a command is an operation and a flag is an input. An exit status or an error text stands in `body`, under a name listed in `fields`.

## The check

`python <this skill>/scripts/check_cases.py <folder> [--passed <file>]`. `--passed` takes the names of the tests that passed in the last run, one on a line.

It prints errors, doubles, contradictions, gaps, and the counts of `tests.md`. A record of the wrong shape is an error and takes no part in the other checks. It exits with 1 for an error, a double, or a contradiction. A gap is printed and does not fail the check. Run it before every commit that touches the folder.

It cannot tell whether a record says what its source says, and it finds only the gaps of operations, input classes, codes, and callers. Comparing with the source, and finding the states between operations, stays work for a reader.

## Rulings

A decision is written in `rulings.md` once, and the cases it decides are rewritten in the same change, with the ruling as their `source`. A case is always the current truth, so no reader has to know that a ruling overrides it.
