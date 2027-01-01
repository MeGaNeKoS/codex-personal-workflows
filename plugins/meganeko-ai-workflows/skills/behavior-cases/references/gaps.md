# Missing, Double, Contradictory

## What must have a case

The check program of `files.md` prints the missing cases of operations, input classes, callers, and published codes. The rest is found by reading the code and the stored things:

1. every operation, with its ordinary success;
2. every class of every input: omitted, each bound from both sides, each enumeration value;
3. every caller relation the operation tells apart;
4. every error code the operation publishes, and every branch in the code that refuses;
5. every state of the thing acted on, and the thing missing;
6. every dependency down, slow, and back again;
7. the same call repeated, sent twice at once, and sent with an outdated revision.

A pair of dimensions needs its own cases where the code reads both to decide. Not every pair does, so an empty pair is a question, not a gap.

## State between operations

A fuzzer that calls one function cannot see that one operation spoils another. For each stored thing, list the operations that write it and those that read it. Then write a path for:

- each writer followed by each reader that must show the change, or must not;
- each writer followed by each writer whose answer the first one changes: delete then update, disable then create;
- a right taken away while work that needs it is under way;
- a restart between two steps;
- the way back: cancel, restore, retry.

`Rooms.Delete` with a booking still open is a case of `Rooms.Delete`. What `Bookings.Get` and `Reports.Monthly` answer afterwards are its readings.

## Double

The check program prints each set of equal cases on one line. Cases are equal when `do`, `as`, `given`, `with`, `expect`, `after`, and `path` are equal. Keep one and carry the other id and source with it. Cases that differ in `sample` only are near doubles: either the difference decides something and needs a word, or one case goes.

## Contradictory

Cases with equal `do`, `as`, `given`, and `with` and different answers are a fault every time. The most common cause is a state written only in `sample`:

- a word is missing, because something in the source or the sample decides the answer: add it to both; or
- the sources promise opposite things: whoever owns the product decision rules, and the losing source is corrected in the same change.

## Against the contract

Every answer field and error code is published for that operation and status. An unpublished name is a wrong name, a field the program sends and the contract lacks, or a promise nobody built. Read the code to tell which.

## Saying how complete the list is

Give numbers a program counted: promises with a case, operations without one, input classes and error codes without one, contradictions, doubles. A count of cases says nothing about coverage. Converted, runnable, and passed are three numbers; never report one as another.
