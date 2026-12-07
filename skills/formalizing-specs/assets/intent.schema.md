# Intent form: `intent.toml`

The form holds what is being asked for, one line per answer to one of the nine questions. It
exists so that the step from free text to a formal statement leaves a record: what the requester
said, what the author inferred, and what nobody had decided yet.

This file is the contract. An example of a filled form is in `clamp/intent.toml`; it illustrates
the contract and does not extend it.

## Shape

The file is a list of `[[line]]` tables.

| Field | Required | Values | Why it exists |
|---|---|---|---|
| `id` | yes | Unique string, such as `L1` | Decisions and Lean statements refer to a line by id |
| `question` | yes | `Q1` to `Q9` | Says which question the line answers, so a missing question is visible |
| `zone` | yes | `formal` or `rationale` | A `formal` line is meant to become a Lean statement; a `rationale` line explains and is never formalized |
| `text` | yes | One sentence | The answer itself |
| `origin` | yes | `stated`, `inferred`, `open`, `gate` | How the line was born (below). It never changes afterwards |
| `status` | yes | `open` or `resolved` | Whether the line still blocks the freeze |
| `decision` | when resolved from `open` | A decision `id` | Points to the entry in `decisions.toml` that settled it |
| `traces_to` | no | List of Lean names | What carries this line in Lean: a theorem, a definition, or a field of the spec predicate. The predicate itself only when its signature is what carries the line (the types involved, the absence of state), with a comment saying so; naming the predicate to cover a line it does not carry empties the trace |

## Origins

| Origin | Meaning |
|---|---|
| `stated` | The requester said it, in words that leave no choice |
| `inferred` | The author derived it. It may be wrong, and it stays marked so a reviewer can check it against the request |
| `open` | The request does not settle it. Someone with authority for the scope has to |
| `gate` | A gate failure showed something about the request that the form did not hold: a hole found by a disagreeing pair, an input nobody placed in or out of scope, an example the spec does not imply. A failure that says nothing about the request (an unfinished proof, a typo) is fixed without a line |

Origin and status are separate on purpose. A line born `open` and later settled keeps
`origin = "open"` and gets `status = "resolved"` with its `decision`. The form then still shows
what the request left undecided, which is what a later reader most needs to know.

## Rules a script can check

- Every `id` is unique.
- Every line has exactly one `origin` from the list.
- A line with `origin = "open"` and `status = "resolved"` names a `decision` that exists in
  `decisions.toml`: something was undecided, so someone decided.
- A line with `origin = "gate"` and `status = "resolved"` names a `decision`, or lists in
  `traces_to` the statement that closed it. A gate can expose a formalization that understated
  the request, which is repaired without any new choice.
- Any `decision` a line names exists in `decisions.toml`.
- A line with `origin` `stated` or `inferred` has `status = "resolved"` unless a review reopened it.
- No line has `status = "open"`. The runner reports open lines on every check, since they are
  what stands between the spec and its freeze.

## Rules that need judgement

- An `inferred` line is not rewritten as `stated` because it looks obvious.
- A `formal` line says one thing. If it needs "and", it is two lines.
- An example given with the request is recorded as a consequence the spec must imply (Q2), not
  as the requirement.
