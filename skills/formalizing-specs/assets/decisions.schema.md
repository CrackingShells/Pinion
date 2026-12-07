# Decision log: `decisions.toml`

The log records every choice the request did not make. It exists so that a choice is taken by
someone entitled to take it, with a reason, and can be found again when the spec is questioned.

This file is the contract. An example is in `clamp/decisions.toml`; it illustrates the contract
and does not extend it.

## Shape

The file is a list of `[[decision]]` tables.

| Field | Required | Values | Why it exists |
|---|---|---|---|
| `id` | yes | Unique string, such as `D1` | Form lines and the manifest refer to a decision by id |
| `kind` | yes | `ambiguity`, `freedom`, `assumption`, `spec-change` | The four situations in which something is decided (below) |
| `holder` | yes | Who took it | The person or agent with authority for this scope. An agent may hold a decision when the scope was delegated to it |
| `justification` | yes | Prose | Why this choice and not the others. Required for every kind |
| `evidence` | for `spec-change` | A counterexample, or a proof of inconsistency | A frozen spec changes only when something checkable shows it must |
| `taken` | yes | Date | Orders the log |

## Kinds

| Kind | When |
|---|---|
| `ambiguity` | The request allows two readings and one is chosen |
| `freedom` | Something is left unspecified on purpose: several results are acceptable. The justification says why the difference does not matter to anyone who relies on the result |
| `assumption` | Something about the inputs or the outside world is taken as given |
| `spec-change` | A frozen spec is changed |

## Rules a script can check

- Every `id` is unique.
- `justification` is present and not empty.
- A `spec-change` has non-empty `evidence`.
- Every `decision` named by a form line, and every `freedom` named by a manifest, exists here.
- Freezing a spec again after a change needs a `spec-change` entry that is new since the
  last freeze.

## Rules that need judgement

- A freedom is justified first, then declared, then given the equivalence that replaces
  equality in the uniqueness statement. A freedom declared because uniqueness was hard to prove
  is a hole with a label on it.
- A spec change is the last resort. An implementer who finds the spec inconvenient changes the
  implementation; one who finds it wrong brings the evidence.
- The holder is whoever has authority, not whoever was closest. If nobody in reach holds it,
  the line stays open.
