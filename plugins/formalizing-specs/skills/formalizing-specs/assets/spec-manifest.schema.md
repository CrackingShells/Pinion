# Spec manifest: `spec.toml`

The manifest tells the gate runner where the pieces of a spec are. It exists because a script
cannot guess which theorem is the existence proof and which is the uniqueness proof.

This file is the contract. An example is in `clamp/spec.toml`; it illustrates the contract and
does not extend it.

## A spec project

A spec project is a directory holding a Lake project, `spec.toml`, `intent.toml` and
`decisions.toml`. It lives in your repository, wherever the project keeps its specs, not
inside this skill. A minimal Lake project needs two files next to the Lean sources:

```toml
# lakefile.toml
name = "myspec"
defaultTargets = ["MySpec"]

[[lean_lib]]
name = "MySpec"        # the module MySpec.lean, or the folder MySpec/
```

and `lean-toolchain`, one line naming the Lean version, such as `leanprover/lean4:v4.36.0`.
Add `.lake/` to the project's `.gitignore`.

## Shape

| Key | Required | Value | Why it exists |
|---|---|---|---|
| `module` | yes | Lean module name | What the runner builds and imports |
| `spec` | yes | Name of the predicate over a candidate implementation | The statement of what is required |
| `model` | yes | Name of the executable definition | The implementation the spec is shown to admit |
| `existence` | yes | Name of a proof of `<spec> <model>` | Shows the spec can be satisfied |
| `uniqueness` | yes | Name of a theorem saying any two candidates satisfying `spec` agree in scope, up to the declared freedoms | Shows the spec leaves nothing undecided by accident |
| `freedom` | no | A decision `id` of kind `freedom`, or a list of them | Says what the spec leaves undecided on purpose, and where the reasons are |
| `files` | yes | List of paths relative to the project | The files hashed at freeze, with this manifest, the form and the decision log |
| `axiom_exceptions` | no | List of axiom names, default empty | Axioms allowed beyond Lean's standard ones. Each should be traceable to a decision |

A uniqueness theorem is always required. A freedom does not replace it: with a freedom, the
theorem concludes the declared equivalence where it would otherwise conclude equality. A spec
with a freedom and no uniqueness statement would pass while deciding nothing.

## The shape the runner assumes

The runner checks existence by asking Lean to accept `<existence>` at the type
`<spec> <model>`. So `spec` must be a predicate whose one explicit argument is the candidate,
and `model` a constant.

Many specs do not have that shape as first written: a predicate with configuration (a limit,
a window), with type parameters, with hypotheses about a clock or a file system, or several
predicates that together make the spec. For those, define one predicate of the required shape
on top, and name it in the manifest:

```lean
/-- The whole spec, as one predicate over the candidate. -/
def LimiterSpec (step : State → Op → State × Reply) : Prop :=
  ∀ cfg clock, ClockAssumptions clock → Safety cfg clock step ∧ Progress cfg clock step
```

This is a constraint of the script in this version, and no statement about what a spec should
look like.

## What the runner does with it

`gates.py check <project-dir>` builds the module; asks Lean which axioms `existence` and
`uniqueness` depend on; checks that `existence` has the type `<spec> <model>`; checks that
`uniqueness` is a theorem, distinct from `existence`, whose statement names the spec predicate
at least twice; looks for `sorry` and for `axiom` declarations in every Lean file of the
project; and checks the form and the decision log.

`gates.py freeze <project-dir>` records a hash of `files`, `spec.toml`, `intent.toml` and
`decisions.toml` in `spec.lock`, with the ids of the decisions that existed. After that,
`check` fails if any of them changed, and `freeze` accepts a changed spec only when
`decisions.toml` holds a `spec-change` decision that the previous freeze did not know.

`<project-dir>` is any path, absolute or relative to where you run the command. The script
can be run from anywhere by its full path.

Constraints the runner puts on this file:

- `module`, `spec`, `model`, `existence` and `uniqueness` are Lean names (letters, digits,
  underscores, dots). They are written into a Lean file, so a term or anything with a space is
  refused.
- Every entry of `files` is a file inside the project, and the source of `module` is among
  them. Only what is listed is frozen: list every module the spec imports from the project,
  and `lakefile.toml` and `lean-toolchain` too.

## What the runner does not check

- Whether the uniqueness theorem's statement is strong enough. The check on it is textual. A
  theorem that names the spec twice and concludes something weaker than agreement in scope
  passes.
- Whether a declared freedom is the only thing the uniqueness statement gives up.
- Whether the spec predicate says anything. A predicate that is trivially true passes.
- Whether the model can be executed. A noncomputable model passes and cannot serve as a test
  oracle.
- Whether the names in `traces_to` exist in Lean.
- Declarations added by metaprogramming with kernel checking turned off. An independent
  kernel replay is the stronger check and is not run.

Reading the statements named here is part of review.
