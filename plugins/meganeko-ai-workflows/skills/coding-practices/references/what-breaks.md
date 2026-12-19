# What Breaks

Load when a change adds or changes a component of a kind below, or code that does what a section names, and when writing its brief or reviewing it. Each line is a case the component survives.

Whoever writes the brief turns every line that applies into a requirement. Whoever builds handles every line that applies, asked or not, and names in the report the function that handles each. A line that does not apply is named as such, with the reason.

## A Server That Accepts Requests

- A handler crashes: the cause is logged and the server keeps serving. The request gets an error response when no output has started, and a response cut off, never finished as a success, when it has.
- A client sends its headers or body slowly, or never finishes: the connection is cut after a bounded time.
- A request is larger than allowed, by its declared length or as it streams: it is refused before it is read whole.
- A request is refused: its log line carries the status the caller was answered with, and a refusal the server chose logs no error and no trace.
- The process is told to stop: requests in flight finish within a bounded time, and what is left is cut.
- Input the caller controls reaches a response, a log, or a metric label: its length is bounded first, and it goes in as data, through the carrier [Secure Coding](./secure-coding.md) names.
- Many requests arrive at once: shared state is safe. A test of it runs under the language's race checker where it has one.
- Many costly requests arrive at once, such as password hashes: how many run at once is bounded, and the rest wait or are refused.
- A caller probes for a hidden record, such as an account behind an address: a hit and a miss get the same answer in the same time.
- A caller not signed in makes the server act on one target again and again, such as mailing an address: the action is bounded per target, not only per caller.

## A Client Of An Outside System

- The system is slow or never answers: every call has a time limit.
- The system fails once and then works: a retry is bounded, backs off, and is used only for a call that is safe to repeat.
- The system keeps failing: the caller gets a typed error, and nothing is left half written.
- The system answers with something unexpected: the answer is decoded and checked, not trusted.

## A Store

- Two writers race for the same record or slot: one wins, by a constraint or a transaction, never by a check in code alone.
- A write that spans several records fails midway: nothing of it remains.
- A record written by an older version is read: it still decodes.

## A Background Job

- The process stops mid-run: the work is picked up again, and doing it twice is harmless.
- One item keeps failing: it is set aside after a bounded number of tries, and the rest go on.
- Nothing is due: the job waits without spinning.

## A Command

- Required input is missing or invalid: it exits nonzero and names what is wrong.
- It is interrupted: it leaves nothing half done.

## A Screen

- The user repeats an action before the first has answered, such as a second click on submit: it runs once.
- An answer arrives after a newer request was made: it is dropped, and the screen shows the newest.
- The screen is left, or its window closes, while work runs: the work is cancelled or its result dropped, and nothing is written to a screen that is gone.
- Work takes longer than a moment: the screen keeps answering input, and shows that the work runs.
- A load is pending, fails, or comes back empty: the screen shows which, and a failure can be tried again.
- A submission is refused: what the user entered stays, and the message names the field.
- Text from outside the program is shown: it is shown as text, never run as markup or code.

## Text Built For Another Parser

A URL, a connection string, a query, a command line, a path, a header.

- A value holds the format's own separators or quotes: it is carried as data, through the carrier [Secure Coding](./secure-coding.md) names for that format, and reads back as the same value.

## A Duty Owed On Every Exit

The release of a transaction, a lock, a file, or a connection; a log line or a count for each call; the answer a caller waits for.

- The code leaves by any exit, an error and a crash included: the duty still runs, registered once, before the code that can exit, in the construct the language runs on every exit, never once per exit path.
- The run is cancelled from outside while a child it started, a process or a container, holds the duty: cancelling ends and removes the child, so nothing outlives the run holding its lock.

## Input Checked By A Library Call

- The call accepts a value the rule does not allow, such as a special name or an empty string: each value its documentation lists that the rule excludes is refused.

## Work Started Alongside Its Caller

A thread, a task, or a goroutine that runs while its starter goes on or waits. Work that only bounds a call's time is not started: pass the deadline to the call.

- It crashes: the process survives, and its starter gets an error.
- It returns an error: its starter gets it.
- Its starter stops waiting: it ends within a bounded time, and what it produces late is dropped.
- The process is told to stop: it ends within the time the process gives work to stop.
