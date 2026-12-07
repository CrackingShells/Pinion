# The assurance ladder and checking an implementation

Open this when a spec is frozen and you are choosing how its implementation will be checked,
or when an implementation and the spec disagree.

## The spec is in Lean; the implementation is not

The implementation is written in the language the project uses, by an agent or a person
free to make every choice the spec leaves to them: structure, idiom, performance. The spec
constrains what the code does, and says nothing of how it is written. What connects the two is
a check, and checks come in strengths.

## The rungs

| Rung | What connects spec and code | Buys | Costs | Status |
|---|---|---|---|---|
| 1 | The statements, read by the implementer | An unambiguous target | Nothing mechanical ties the code to it | argued |
| 2 | The executable model, as an oracle for differential random testing | Agreement on very many generated inputs, in any language that can exchange inputs and results with the model | A generator that reaches the interesting inputs | argued |
| 3 | A proof that the code refines the spec | Agreement on all inputs | High effort; needs a route from the code's language into a prover | argued |
| M | Measurement against stated budgets | Evidence on time, memory, error rates | Holds for the conditions measured | argued |

Rung 2 is the default. It does not depend on the implementation language, costs little once
the model exists and is executable, and its failures are concrete inputs. Rung 3 is for small kernels where a missed
input is unacceptable: code written in Lean itself, or Rust brought into Lean by a
translation tool. Rung M is not above or below the others; budgets cannot be proved, so they
are measured, and the spec says which properties are of that kind (Q9).

Choose the rung per component, by what a wrong result would cost, and record the choice. A
project typically has most components on rung 2 and a few on 3.

## Differential random testing

The idea: run the model and the implementation on the same generated inputs and compare.

1. **Generate** inputs, at random but shaped: structured values, boundary cases, and for
   anything with state, sequences of operations.
2. **Run** each input through the model (in Lean, or a compiled build of it) and through the
   implementation.
3. **Compare** the observable results, using equality or the declared equivalence where the
   spec leaves a freedom.
4. **Shrink** a failing input to a small one that still fails, so the disagreement can be
   read.

When the implementation is in another language, the two sides exchange inputs and results in
a shared, simple format (lines of JSON are enough), so neither needs to call the other.

The model is the oracle, so no expected outputs are written by hand, and the test is exactly
as good as its generator. Uniform random integers will almost never produce two equal
timestamps or an empty batch. Bias the generator toward the cases the form's first and third
questions identified, and when a defect reaches the field that the tests missed, the lesson
is about the generator: extend it to produce that class of input.

Property-testing libraries and fuzzers exist for most languages. Use one where it exists; the
method adds only the oracle.

## When spec and implementation disagree

A failing comparison shows a disagreement and nothing about fault. Decide it mechanically:

1. Take the shrunk input.
2. Look at what the model returns for it, and compare with what the requester wants, by the
   form.
3. If the model's result is wrong by the form or by the requester, the **spec** is at fault.
   That is evidence for a `spec-change` decision (see [decisions](decisions.md)).
4. If the model's result is right, the **implementation** is at fault. Fix the code; the spec
   does not move.

The same replay applies to a bug reported from use: reproduce it as an input, run the model.
This is what makes a defect attributable, and it is the reason the spec may not be edited
during implementation: if both sides can move, a disagreement can no longer be assigned.

An implementer who believes the spec is wrong brings the input and the model's output. An
implementer who finds the spec hard to satisfy has learned something about the
implementation.

## What the rungs do not cover

- Whether the spec matches the intent. Every rung checks the code against the spec. A wrong
  spec, faithfully implemented, passes all of them.
- Whatever the spec leaves free. The implementer chooses, and no check constrains the choice.
- Rung 2 on inputs the generator never produces.
- Rung M outside the measured conditions.
