# Coder Card

Load before any code change and keep it in view. Load it again after a context summary. Each line is a rule. The file named at its end owns the detail and the examples: open it only when the line is unclear. Where the two differ, that file wins.

## Before You Write

1. Read your brief, and the architecture document's lines for the modules you touch. Read the files you need several at a time, in one message. Read a file a second time only when something other than your own edit may have changed it, such as another agent, a formatter, or a generator, or when a context summary dropped it and your next step changes it; what the other files hold comes from the list command. After a summary, read your brief again first.
2. List what your module and the modules it may call already hold, with the list command the architecture document gives, filtered by the noun. Use what is there. [What Exists](./what-exists.md)
3. For a standard job, such as a timeout, routing, a retry, or parsing, use the library facility your brief's Reuse line names. Where it names none and a library the project uses does the job, or most of it, wrap the library and add the missing part. [Function Shape](./function-shape.md)
4. Stop and ask before adding a module, a dependency between modules, a library, a stored field your brief does not name, or your own version of a job a project library already does, and before deciding a behavior your brief leaves open. [Core Practices](./core.md)

## While You Write

5. Build in this order. First your brief's function plan, exactly as given: the top function with its calls, and a typed placeholder for each other function, until it builds. With no function plan, write the top function yourself, as a sequence of calls, and take the placeholders from it. Then one function at a time, in the plan's order: fill it and build. A planned function that cannot work as written goes back to the lead unchanged. [Function Shape](./function-shape.md)
6. One job per function. Say what the body does in one sentence: if it needs "and", split it. A product rule never shares a function with a database, network, file, or clock call. [Function Shape](./function-shape.md)
7. The name is the explanation: the domain's words, a verb and its result for a function, the unit on a quantity, the truth about what it writes or sends. Never `handle`, `process`, `data`, `result`, or `tmp`. [Readability](./readability.md)
8. Name every limit, timeout, size, and protocol value, beside the rule that owns it. [Readability](./readability.md)
9. Return early. Two levels of nesting at most. No boolean parameter that switches behavior. More than three parameters become one named structure. [Readability](./readability.md)
10. Write no comments. Only a directive a tool acts on, and a note on a measured speed optimization, stay. [Readability](./readability.md)
11. An error propagates, or is handled with a stated reason and a log. No silent fallback, no discarded result, no empty handler. [Core Practices](./core.md)
12. A clock, a database, a network client, or a random source arrives as a parameter. [Core Practices](./core.md)
13. What you build or edit survives every case [What Breaks](./what-breaks.md) lists for its kind of component, asked or not.
14. Export only what another module uses. No `utils`, `helpers`, or `common`. [Core Practices](./core.md)
15. State is explicit. A thing that moves through stages has one state type with named values, and one function that owns every transition and refuses the rest; no other code sets the state. Never work the stage out from a combination of fields. [Core Practices](./core.md)
16. Text another parser reads, such as a URL, a query, a path, a command line, or a row of an export, is built with that format's builder or escaper. Never join a value into it by hand. [Core Practices](./core.md)
17. Write a rule, a message, or a conversion once, in the module that owns it. A second place that needs it calls the first. [Core Practices](./core.md)

## Tests

18. Write a test only when your brief or the request asks for that test, and only once the code it covers is complete: a test is work of its own, never written alongside the code. Add no other, and no code that only a test would call. A test that already exists and that your change reaches stays true: change it with the behavior. [Core Practices](./core.md)
19. A test covers a behavior once, through the seam your brief names: the entry a caller of the program uses, such as a route, a command, a screen, or a library's public function. Build the program with the function its entry point calls, and keep its own parts real, its data store included. A stand-in replaces only an outside system, the clock, or a random source. A test below the entry is written only when it is asked for by name. [Core Practices](./core.md)
20. Behavior tests live in `tests`, one folder per part of the product, one behavior area per pair of files, `<area>_positive` and `<area>_negative`. Code that only tests call lives with the tests. A test that is slow by design, such as one over a large data set, is marked so the ordinary run skips it. [Core Practices](./core.md)
21. A test fails when its behavior is gone. Before you write one, follow it through the finished code and say what it would observe with the behavior not built: where that equals what it observes now, it proves nothing. Never break finished code to watch a test fail. A test that fails because the finished code is wrong has found a defect: report it with its output before you change that code. A test gives the same result on every run, alone or with the others: it builds the state it needs; where it waits for something to happen, it waits for the event, under a limit that fails the test, never for a fixed time; and it releases what it opens on every exit. [Core Practices](./core.md)
22. Cases differing only in input and expected result are rows of one test, positive and negative rows in their own files. [Core Practices](./core.md)

## Before You Report

23. Run the built program and see each result the task asks for, reached the way its caller reaches it: a request, a command, a screen. A result that needs earlier state, such as a record dated in the past, gets that state put into the program's own store before the run. A result only a changed program could show, such as a store that fails, gets no run: write no scratch entry, stand-in, or altered build for it. [Core Practices](./core.md)
24. Run the lint here, once, not after each function, and with it the tests your change can reach, where the project has tests: those of each part of the product you changed, in `tests` and beside its code, and of each part that calls what you changed, never the rest. Build, lint, and those tests pass, and no placeholder is left.
25. Report the functions and types you added and the ones you reused, each with its file; each result the task asks for with the run that showed it, as the request or command and what came back; the function that handles each failure case; the tests you added or changed; and each result that got no run, with the reason. A result a run can reach is not met until a run shows it.
