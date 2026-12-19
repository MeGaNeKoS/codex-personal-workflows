# Secure Coding

Load when a change takes a value from outside the program, builds text another parser reads, opens a path or a URL a caller named, parses outside data, signs a caller in, checks a permission, holds a secret, uses cryptography or randomness, or adds a library, and when writing its brief or reviewing it. This file owns every security rule of the skill. Each section gives the right mechanism and names the wrong approach. The language and framework branches name the mechanism in each language.

Whoever writes the brief names the mechanism for every line that applies. Whoever builds keeps every line that applies, asked or not.

## Data Stays Data

A value is data. It never becomes part of the code another parser runs. It reaches that parser through the carrier that keeps the two apart, so every character is legal data, a quote included.

| Target | Carrier |
| --- | --- |
| SQL or another query language | a bound parameter |
| A document store query | a typed value in the query object, never an operator or a script built from the value |
| A command | an argument vector, with no shell |
| A directory or XML query, such as LDAP or XPath | the library's filter builder or variable binding |
| A template | a variable of a fixed template; the value is never the template |
| Markup, script, or style | the encoder of that exact context, which the framework's text binding applies |
| A URL | a URL builder, one component at a time |
| A header | the header call of the client or server, which refuses a line break |
| A log | a field of a structured log record |
| A pattern | the library's call that quotes a literal |
| A structured format, such as JSON, CSV, or YAML | its encoder |
| A syntax tree | a typed value node |

- Wrong: formatting, joining, or replacing a value into the text; rejecting or stripping characters; escaping by hand; parsing the built text afterward to check it. Each one lets data become code and then tries to make it harmless.
- What no carrier takes, such as a table or column name, a sort direction, or a command name, is fixed text the code holds. The value selects one; it is never the text.
- Validation is a domain rule: an amount is positive, a date is in range. It is never the defense here, and a value that passed it still goes through the carrier.
- Every value goes this way wherever it came from: a stored row and the program's own earlier output included.

## Paths

- A name from outside is one name inside a root the program chose. It opens through a facility that confines to that root where the platform has one. Elsewhere the joined path is resolved, links included, and confirmed under the root before use.
- Wrong: joining the name to a directory and opening it; removing `..` from the text.
- An entry name in an archive is a name from outside. Each entry, a link included, is confined the same way.
- An uploaded file is stored under a name the program generates. The caller's name is data beside it.

## URLs The Program Fetches

- The program chooses the destination: a fixed host, or one from a list it holds, compared after parsing with the parser the client uses.
- Where a caller may name any host, the address the connection is made to is checked after name resolution against loopback, private, and link local ranges, and each redirect is checked again.
- Wrong: checking the text of the URL; a prefix or substring match; resolving once and connecting later.
- A redirect target a caller supplies is a path inside the site or a member of a fixed list.

## Parsers Of Outside Data

- Outside data is decoded by a decoder that can build data types and nothing else. A format that can construct objects or run code, such as native object serialization or a full YAML loader, never reads outside data.
- An XML parser reads outside data with external entities and document type declarations turned off.
- Decoding is bounded in size, depth, and entity count, and unpacking in total size and ratio.
- The answer of an outside system is outside data.

## Sign In And Sessions

- A password is stored only as the output of a password hashing function built for that job, salted and tunable, from the library. Never a plain hash, never encryption.
- A secret is compared with the library's constant time call.
- A session id, a token, or a reset code comes from the secure random source, is long enough not to be guessed, and expires. A reset code works once. A session ends on sign out and on a password change, and sign in issues a new id.
- A session cookie is unreadable by script, sent only over TLS, and bound to its site. Where a cookie signs the caller in, a state changing request proves it came from the site.
- A signed token is verified with the algorithm and key the server fixed, never the ones the token names, and its expiry, issuer, and audience are checked.
- Sign in and recovery answer a hit and a miss alike, as [What Breaks](./what-breaks.md) says. Header and token syntax is in [HTTP Auth And Security](./protocols/http/auth-and-security.md).

## Authorization

- Every request is checked on the server, at the entry, before any work: who the caller is, and whether this caller may do this action on this object.
- The object is fetched by its id and the caller's right to it together, such as a query scoped to the owner or tenant. Never by id alone.
- Who the caller is comes from the verified session. Never from an id, a role, a tenant, or a price the request carries.
- Wrong: a check only in the client; a hidden route; one check at sign in.
- A route with no rule refuses.
- A request sets only the fields its entry names. A body is never bound whole onto a stored record.

## Secrets

- A key, a password, a token, or a connection string reaches the program from its environment or secret store at start, through the one place that reads configuration.
- Never in code, a committed file, a built image, a URL, a log, an error, a metric, or an answer to a caller.
- A secret sits in a type whose printed form hides it.
- A secret found in the repository is reported. It is replaced, not only deleted.

## Cryptography And Randomness

- Only the primitives of the platform or of the library the project names, in their high level form, such as authenticated encryption. No own algorithm, protocol, mode, padding, or key derivation.
- The algorithm is a decision the brief names.
- Anything secret or not to be guessed comes from the secure random source: a token, a key, a salt, a nonce, an id that grants access. Never the general generator, the time, or a counter.
- A nonce is never used twice with one key.
- Certificate checks are never turned off.

## Limits

[What Breaks](./what-breaks.md) holds the cases of a server and of a client: slow senders, request size, costly work, bounds per target, time limits. This section adds what is not there.

- Every loop, recursion, allocation, and collection that outside data drives has a bound: count, depth, size, or time. A page size has a maximum.
- A pattern run on outside input takes linear time, or the input's length is bounded first.
- Attempts at a secret, such as a sign in or a code, are bounded per account and per caller.

## Errors And Logs

- A caller gets a stable code and a message written for it. Never internal error text, a query, a stack trace, a path, a version, or a secret. The `api` skill owns the body; [Errors And Responses](./areas/backend/errors-and-responses.md) owns where the mapping sits.
- A log record holds no secret, credential, token, session id, or whole payload of personal data.
- A failed sign in and a refused permission are logged with who and what.

## Dependencies

Whether a library is added is decided under [Core Practices](./core.md), and how under [Dependency Management](./dependency-management.md). This section adds what is not there.

- A new library's exact name and publisher are read in the registry before it is added.
- Versions are pinned by the lockfile, and a build installs from the lockfile only.
- Nothing is fetched from a URL and run, in a build or at run time.
- The project's audit command runs when a library is added or updated.

## Check Then Use

- A check and the act it guards are one operation on one thing. A file is opened and the handle is checked; a file that must be new is created with the exclusive flag; a temporary file comes from the library's call for it. Never check a path and then open it.
- A right, a balance, a quota, or a code that works once is checked and consumed in one transaction or one atomic statement. [What Breaks](./what-breaks.md) holds the case of two writers.

## Where Input Becomes Trusted

- Everything from outside the process is untrusted: a request, a header, a cookie, a file, an environment a caller sets, a queue message, a stored row, another service's answer, and anything a client computed.
- A browser or an app is outside. Every rule is enforced on the server.
- A value becomes trusted in one place, the boundary, by being decoded into a domain type. [Backend Boundaries And Values](./areas/backend/boundaries-and-values.md) and [Frontend Boundaries](./areas/frontend/boundaries.md) own where that is and how the value is kept. The language branch owns the parsing.
- Trust decides what a value means, never how it is carried. A trusted value still goes through the carrier.
