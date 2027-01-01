# The Word List

The list is `words.jsonl`. Each entry has a dimension, a word, and a meaning in one sentence. The default of a dimension carries `"default": true`, and a case leaves it out.

```json
{"dimension": "given.room", "word": "booked_same_hour", "meaning": "another booking holds the room for at least part of the asked time"}
{"dimension": "given.room", "word": "free", "meaning": "no booking holds the room at the asked time", "default": true}
{"dimension": "as", "word": "allowed", "meaning": "holds the right the operation needs", "default": true}
{"dimension": "as", "word": "no_right", "meaning": "signed in without the right the operation needs"}
{"dimension": "with.*", "word": "at_max", "meaning": "the largest value the contract accepts"}
{"dimension": "with.*", "word": "over_max", "meaning": "the smallest value above the largest accepted one"}
```

## Where words come from

1. The contract file gives operations, inputs, results, and fields. Where a schema exists, a program reads them out.
2. The type and bounds of an input give its classes: omitted, empty, at the smallest and largest accepted value, one step outside each, wrong type, each enumeration value, an unknown value.
3. The permission model, where there is one, gives the words of `as`.
4. The states of each stored thing, and what can happen to a dependency (down, slow, full, restarted), give the words of `given`.

## Rules

- A word names a class of situations. It never names a case, a value, or the result. `refused_by_quota` is a result; `quota: used_up` is a state.
- Look for a word that fits before adding one. Compare meanings, not spellings.
- One place owns the list. Workers ask for a word with its dimension, its meaning, and why no other fits; the owner adds it, or names the one to use.
- Two words with one meaning are merged at once: keep one, rename the other in every case, and run the duplicate check again.
- No word means "other". A catch-all hides exactly the cases the list exists to show.
- A word used by a single case is normal for rare states. Many of them in one dimension mean that the dimension is wrong.
