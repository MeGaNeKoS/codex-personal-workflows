# Running Cases

One runner reads every case. It holds the meaning of each word once, so a hundred cases with one state share one setup.

- **Setup:** one function for each word of `given` and `as`. It brings the state about through the program's own operations where it can.
- **Call:** built from the contract, with a valid value for each input, then the classes of `with` put in.
- **Comparison:** the contract's `seen_as` for the result, and one function for each form of a field. A value the runner cannot compare is an error of the runner, never a pass.
- **Result:** `passed`, `failed`, `error`, or `not_runnable` with the word that has no setup. Report all four. `not_runnable` is never left out of a total.

## The runner is tested first

Take cases known to pass and change one expected value in each: every changed case must fail. A runner that passes a changed case proves nothing about the program.

## Order of work

1. Count the cases each missing setup would make runnable, and build the largest first. A state that a single case needs gets a script of its own, named after the case.
2. Cases that change nothing shared run at once. A case that stops a dependency, moves the clock, or changes a setting of the whole installation runs alone and puts it back on every exit, a killed run included.
3. Run the whole list, sort the failures by cause, and separate faults of the runner, the list, and the program before anyone changes code.
4. Fix as one batch, then run the whole list again.

## A result no operation shows

Look for a metric, a log line, a stored row, a queue, a file, or a process before calling a behavior invisible. What nothing outside shows is named as such in the report, with the place in the code.
