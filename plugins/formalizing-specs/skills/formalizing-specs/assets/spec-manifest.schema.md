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

`gates.py check <project-dir>` builds the module, asks Lean which axioms `existence` and
`uniqueness` depend on, checks that `existence` is a theorem of type `<spec> <model>` and that
`uniqueness` is a different theorem that assumes `<spec>` of two candidates, looks for `sorry`
in every Lean file of the project, and checks the form and the decision log.
`gates.py freeze <project-dir>` records a hash of `files`, `spec.toml`, `intent.toml` and
`decisions.toml` in `spec.lock`; after that, `check` fails if any of them changed.

Constraints the runner puts on this file:

- `module`, `spec`, `model`, `existence` and `uniqueness` are Lean names (letters, digits,
  underscores, dots). They are written into a Lean file, so a term or anything with a space is
  refused.
- Every entry of `files` is a file inside the project, and the source of `module` is among
  them. Otherwise the spec could change after freeze without being noticed.

What the runner does not check:

- Whether the uniqueness theorem's statement is strong enough. A theorem that assumes the
  spec of two candidates and concludes something weaker than agreement in scope passes.
- Whether the spec predicate says anything. A predicate that is trivially true passes.
- Whether the names in `traces_to` exist in Lean.
- Declarations added by metaprogramming with kernel checking turned off. An independent
  kernel replay is the stronger check and is not run.

Reading the statements named here is part of review.
