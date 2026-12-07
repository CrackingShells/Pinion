# Spec shapes

Open this when you are writing the spec itself: the predicate, the model, existence and
uniqueness.

## The failure this guards against

A proof can pass while the spec is wrong. The usual way: a few true properties are stated and
proved, and together they do not determine the behaviour. Several different functions satisfy
them, the implementer builds one of the others, every check passes. The proofs were never the
problem; the spec said too little.

## Two styles, and how each fails

| Style | In Lean | Fails by |
|---|---|---|
| Model | A `def`: an executable function | Saying too much. It fixes details nobody asked for, and a reader cannot tell which ones matter |
| Property | A predicate over an arbitrary candidate, with theorems | Saying too little. It leaves behaviour open without anyone noticing |

Use both and tie them together. The properties say what matters; the model shows they can be
met; a uniqueness theorem shows they leave nothing open that was not meant to be.

## The shape

```lean
/-- What is required of a candidate implementation. -/
structure Spec (f : Input → Output) : Prop where
  -- fields: universally quantified statements about f

/-- An executable definition. -/
def model : Input → Output := ...

/-- Existence: the spec can be satisfied. -/
theorem spec_exists : Spec model := ...

/-- Uniqueness: the spec decides the result for every input in scope. -/
theorem spec_unique {f g : Input → Output} (hf : Spec f) (hg : Spec g) :
    ∀ x, InScope x → f x = g x := ...
```

The predicate takes the candidate as a parameter. That is what lets you state, and prove,
things about every implementation that satisfies the spec, including ones nobody has written.

The names and the single `structure` are one way to write it. A spec with configuration, type
parameters, hypotheses about the outside world or several predicates has the same four parts
in another arrangement. The gate script needs one predicate whose only explicit argument is
the candidate; `assets/spec-manifest.schema.md` shows how to put one on top of a spec written
differently.

| Rule | Reason | Status |
|---|---|---|
| The spec is a predicate over a candidate, not a set of theorems about the model | Theorems about the model say nothing about other implementations | argued |
| Existence is proved | An unsatisfiable spec makes every later statement vacuous | argued |
| Uniqueness is proved, up to the equivalence of each justified freedom | It is the only check that the spec says enough | argued |
| Fields are properties over a case type, not listed input and output pairs | Listed pairs say nothing about the inputs between them | argued |
| Consequences are proved from the predicate, for any candidate | Proved from the model, they would test the model | argued |

## Existence

`spec_exists` rules out the spec that nothing satisfies. Contradictory fields and
unsatisfiable hypotheses both produce a spec under which anything can be proved, and such a
spec looks fine until someone tries to build it. The model is what shows the spec can be met.
It need not be efficient or resemble the eventual implementation; it needs to be simple enough
to trust by reading, and executable (no `noncomputable`), since it will also serve as the
oracle when an implementation is tested.

## Uniqueness

`spec_unique` says any two candidates satisfying the spec agree on everything in scope. If it
is true, the spec has decided every in-scope result. If you cannot prove it, there are two
possibilities and they call for opposite responses:

- The proof is hard. Keep going, or ask for help.
- The statement is false: two functions satisfy the spec and differ. Then no effort will prove
  it, and the pair is the most useful thing you can find. It names exactly what the spec
  forgot.

So before investing in the proof, and again whenever it is stuck, try to build the pair (see
[review by witness](review-by-witness.md)). The search is cheap and its failure is weak
evidence; the proof is the gate.

Uniqueness is stated over the inputs in scope. What happens outside is a decision of its own
(Q3 of the form): rejected with a stated result, in which case that is part of the spec and of
uniqueness, or left undefined. Where it is left undefined, it is worth one small theorem
showing the spec really is silent there: a candidate that satisfies the spec and does
something arbitrary out of scope.

## Case types

When the behaviour splits into cases, make the cases a type:

```lean
inductive Region where
  | below | inside | above
```

and state properties by matching on it. Lean refuses a match that misses a case, so adding a
case later breaks every property that matches without a catch-all until it says something
about the new case. Cases held only in prose
or in the order of `if` branches get no such check. For a split as small as three
comparisons, separate fields with their own hypotheses do the same job; the inductive type
earns its place as cases multiply or carry data.

## Freedoms

Where the spec leaves something free on purpose, uniqueness cannot be equality. State the
relation that says which results count as the same, prove it is an equivalence, and state
uniqueness up to it:

```lean
theorem spec_unique (hf : Spec f) (hg : Spec g) : ∀ x, InScope x → Equiv (f x) (g x)
```

The relation is part of the spec and gets the same scrutiny as a property: too coarse and it
re-opens the hole. The justification comes first and lives in the decision log (see
[decisions](decisions.md)).

## Components with state

| Rule | Status |
|---|---|
| Model the component as a state type, an inductive type of operations, and a step function; state uniqueness over sequences of operations | argued, not yet tried on a real component |

The shape above is for a function. For something whose operations change what later
operations return, the candidate is a step function, the spec constrains what each operation
observes, and uniqueness becomes: any two step functions satisfying the spec give the same
observations for every sequence of operations from the initial state. Internal state is not
compared, only what a caller can see.

Expect this to be harder than the pure case in ways this reference does not yet describe:
choosing what is observable, concurrency, operations such as a reset that interact with
everything. Treat the formulation as a starting point and report what breaks.

## In the worked example

`assets/clamp/Clamp.lean` has this shape for a pure function with three cases: the predicate
`ClampSpec`, the model `clamp`, `clamp_exists`, `clamp_unique`, consequences proved from the
predicate, and a theorem showing the spec is silent out of scope. `ClampHole.lean` shows the
property-style failure on the same request. The example has no state, no freedom and an easy
uniqueness proof, so it illustrates the shape and little of the difficulty.
