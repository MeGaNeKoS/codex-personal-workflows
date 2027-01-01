---
name: behavior-cases
description: "Use when writing, checking, merging, or completing a list of everything a program must do: a behavior checklist, a test case list, a coverage list, or the expected results of an API, a command line tool, or a service. Covers writing each case as data instead of a sentence, the closed word list, reaching every branch including states between operations, finding duplicates and contradictions, moving an existing list of sentences into cases, tying each case to the test that shows it, counting what is covered, and running the cases. Includes a check program."
---

# Behavior Cases

A behavior list is data. Each case names an operation, a caller, a starting state, an input class, and the result. Two writers who describe one behavior write the same record, so a program can find what is missing, doubled, or contradictory. Sentences allow none of that.

## Base Rules

- A case is a record in the form of `references/case.md`. A sentence is never the case; it may stand beside it as the source.
- Every word that decides a result comes from one closed list, and each word has a written meaning. A missing word is added to the list before it is used.
- Operations, input names, answer fields, and error codes come from the published contract, never from memory.
- One case is one behaviour and one check: one operation, one situation, one answer. A case never names two operations or two alternative inputs.
- An expected result is never weakened to make a check or a run pass.
- A list of cases asks for no test code. A test is written only when the user asks for it.
- The check program of `references/files.md` runs clean of errors, doubles, and contradictions before a list is called written, merged, or complete.
- Programs check form, names, duplicates, and gaps. Choosing the word for a situation is judgment: give it to a model strong enough for it, and read a sample of each worker's cases against their source before accepting them.

## Reference Routing

Read only the branch that applies:

- Starting a list, its files, running the check program, recording a decision: `references/files.md`
- Writing or reviewing a case: `references/case.md`
- Setting up the word list, adding a word, merging two words: `references/words.md`
- Finding what the list lacks, what it holds twice, and where it contradicts itself; saying how complete it is: `references/gaps.md`
- Linking cases to tests, writing the tests the user asked for, counting what is covered: `references/tests.md`
- Running the cases directly against an installed program: `references/running.md`
- Turning an existing list of sentences into cases, alone or with many workers: `references/moving-a-list.md`
