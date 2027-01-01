# From Cases To Tests

The list is the plan of the test files. A test is written only when the user asks for tests.

## The map

Each case has at most one line in `map/<area>.tsv`, four columns with a tab between them: case id, state, test, note. A case without a line is open.

| State | Means | Needs |
| --- | --- | --- |
| `test` | a test of the repository shows it | in `test`, the test's full name as the run prints it |
| `installed_run` | only an installed system shows it: the package manager, a reboot, a full disk, load | in `test`, the script or the result file |
| `defect` | the test is right and the program is wrong | in `note`, the number of the defect |
| `wrong_case` | the case contradicts its source or a ruling | in `note`, the source that decides |
| `not_testable` | nothing can be observed | in `note`, the reason |

Case ids stay out of the code. The map alone ties the two together.

A case is covered when its state is `test` and that test passed in the last run. Covered, `installed_run`, and open are separate numbers and are never added into one. The list is finished when nothing is open, `defect`, or `wrong_case`, every named test passed, and every `installed_run` names a result.

## Linking tests that exist

A name that fits is a candidate, never proof. Read the body. It shows the case when it goes through the entry a caller uses, sets up the case's `given`, sends its `with`, and compares everything `expect` and `after` state. A test that lacks one check gets that check. A test below the entry does not count.

## Writing

- Cases that differ only in class and answer become rows of one table test. It runs every row and fails once with all the failures. Each case still has its own line in the map.
- A refusal test changes one thing from a call that a positive test of the same operation shows accepted. Otherwise the refusal may have another cause.
- Write the value a case depends on in the test, even where the shared default holds the same one.
- Before writing, follow the test through the code and say what it would see with the behavior gone. Where that equals what it sees with the behavior there, it proves nothing.
- Write about 20 cases of an area, run them, mend the pattern, then write the rest. A mistake in a pattern is repeated in every case made from it.
- When a test shows a difference, check in this order: the setup, the record against its source, the source against later rulings. Only then is it a defect. Keep the right test, mark it with the defect, and never weaken it.

## Sharing the work

One area has one writer and its own files. Rules that hold for many operations, such as rights, limits, and missing things, are one family that one writer covers across all operations. Read one mapped case in 20 against its test before accepting a writer's map.

## Keeping it true

While the user keeps the list in use, a change of behavior changes its case, its test, and its map line together. A fault found outside the list adds the missing case first, then its test. Run the check of `files.md` with the names of the passed tests after each full run: a renamed or removed test shows up as a case that is not covered.
