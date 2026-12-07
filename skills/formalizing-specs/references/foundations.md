# Foundations

Open this when you are fixing a definition everything else will be stated in terms of, or
recording an assumption about inputs or the outside world.

## What is at stake

Every proof in a spec is relative to its definitions and its assumptions. Lean checks that the
theorems follow; it cannot check that "sorted", "valid", "elapsed time" or "the same request"
mean what the requester means. A wrong foundation makes everything above it wrong and
consistent, which is the failure hardest to notice. This layer is small, so it is where careful
attention pays most.

## Rules

| # | Rule | Reason | Status |
|---|---|---|---|
| S1 | Prefer a definition to an axiom | A definition cannot introduce a contradiction; an axiom can, and from a contradiction everything is provable | argued |
| S2 | State an assumption about the outside world as a hypothesis, and exhibit one concrete instance that satisfies it | The instance shows the assumption can hold. Without it, theorems may be true only because their hypotheses never are | argued |
| S3 | Keep the trusted base short and listed | What nothing checks has to be read by someone. A list that fits on a page gets read | argued |
| S4 | Put each foundational item through the nine questions | A definition can be under-specified exactly like a component can | argued |

### S1: definitions over axioms

When you need a notion, define it: a function, a structure, an inductive type. `axiom`
introduces a fact Lean accepts without proof, and the gate runner fails on any axiom outside
Lean's standard ones, whether a checked theorem depends on it or the project merely declares
it, unless the manifest lists it as an exception. An exception should be
rare, traceable to a decision entry, and never used for something that could have been a
definition or a hypothesis.

### S2: assumptions as hypotheses

An assumption about a clock, a file system, a network or a caller is not something you know.
Make it a hypothesis of the theorems that need it, usually by bundling it in a structure:

```lean
structure ClockAssumptions (now : Nat → Nat) : Prop where
  monotone : ∀ i j, i ≤ j → now i ≤ now j

theorem durations_nonneg (now : Nat → Nat) (h : ClockAssumptions now) : ...
```

Then give one instance, for example a clock that counts, with a proof that it satisfies the
structure. The instance is there to show the hypotheses are not contradictory. It is not a
claim that the real clock behaves that way; that claim stays an `assumption` entry in the
decision log, with a holder.

This shape also keeps the assumption visible at every use. A reader of `durations_nonneg`
sees what it depends on.

### S3: the trusted base

The trusted base is everything a reader must accept without a machine check: the foundational
definitions, the assumption structures, any axiom exception, and the statements of the
top-level theorems. Proofs are not in it, since Lean checks them. List the base in the
project, keep it short, and send review effort there first.

### S4: the nine questions, again

For each foundational definition ask in particular:

- **Q2:** a consequence that must hold of it, and a statement that must not be provable from
  it. Prove the first. For the second, exhibit a model in which it fails.
- **Q4:** something that satisfies it and something that plausibly should not. A definition of
  "sorted" that the empty list fails, or that a list with one inversion satisfies, is found
  here.
- **Q5:** whether it is load-bearing or a provisional choice that another would replace
  without loss.

## Checking the informal step twice

For this layer only, it is worth formalizing the same notion independently in a second thread
and comparing, and translating the formal definition back into prose for the requester to
read. Both are too costly to apply to a whole spec and both can share blind spots, which is
why they are confined to the few definitions everything rests on. Agreement between two
formalizations is evidence, in the way independent derivations of one result are; it is not
proof that either matches the intent.

## In the worked example

`assets/clamp` has one foundational definition, `InScope`, and one recorded assumption, that
the numbers are integers. It has no assumption about the outside world, so it does not show
the hypothesis-and-instance shape described under S2.
