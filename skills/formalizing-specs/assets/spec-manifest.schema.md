# Spec manifest: `spec.toml`

The manifest tells the gate runner where the pieces of a spec are. It exists because a script
cannot guess which theorem is the existence proof and which is the uniqueness proof.

This file is the contract. An example is in `clamp/spec.toml`; it illustrates the contract and
does not extend it.

## Shape

A spec project is a directory holding a Lake project, `spec.toml`, `intent.toml` and
`decisions.toml`.

| Key | Required | Value | Why it exists |
|---|---|---|---|
| `module` | yes | Lean module name, such as `Clamp` | What the runner imports |
| `spec` | yes | Name of the predicate over a candidate implementation | The statement of what is required |
| `model` | yes | Name of the executable definition | The implementation the spec is shown to admit |
| `existence` | yes | Name of a theorem of type `<spec> <model>` | Shows the spec can be satisfied |
| `uniqueness` | one of the two | Name of a theorem saying any two candidates satisfying `spec` agree in scope | Shows the spec leaves nothing undecided |
| `freedom` | one of the two | A decision `id` of kind `freedom` | Says the spec leaves something undecided on purpose, and where the reason is |
| `files` | yes | List of paths relative to the project | The spec files hashed at freeze |
| `axiom_exceptions` | no | List of axiom names, default empty | Axioms allowed beyond Lean's standard ones. Each should be traceable to a decision |

`uniqueness` and `freedom` may both be present: a spec can pin down most of the behaviour and
declare one freedom, in which case the uniqueness theorem is stated up to the freedom's
equivalence.

## What the runner does with it

`gates.py check <project-dir>` builds the project, asks Lean which axioms `existence` and
`uniqueness` depend on, checks that `existence` has the type `<spec> <model>`, and checks the
form and the decision log. `gates.py freeze <project-dir>` records a hash of `files` and of
`intent.toml` in `spec.lock`; after that, `check` fails if they changed.

The runner does not check that the uniqueness theorem's statement has the right shape. A
theorem named in `uniqueness` that says something weaker would pass. Reading that statement is
part of review.
