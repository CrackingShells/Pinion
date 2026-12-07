# Decisions and who takes them

Open this when a line is open, when you are about to leave something unspecified, or when a
frozen spec looks wrong.

## Why a log

Every spec contains choices the request did not make. They get made anyway: by the requester,
by whoever formalizes, or by an implementer who finds the gap at the moment of writing the
code. The last two usually leave no trace, and the choice is found again only when it turns
out wrong. The log makes each choice an entry with a holder and a reason.

The file format is in `assets/decisions.schema.md`.

## The four kinds

| Kind | Situation | What the justification must say | Status |
|---|---|---|---|
| `ambiguity` | The request allows two readings | Which readings existed and why this one | argued |
| `freedom` | Several results are acceptable and the spec will not choose | Why no one who relies on the result can be hurt by the difference | argued |
| `assumption` | Something about inputs or the outside world is taken as given | Why it holds, or who guarantees it | argued |
| `spec-change` | A frozen spec is changed | The evidence, and why the change is the smallest that removes it | argued |

## Who holds a decision

The holder is whoever has authority over the scope in question. That is often the requester.
It can be an agent, when the scope was delegated to it: an orchestrator that owns a
component's design may settle that component's ambiguities. It is never simply whoever noticed
the gap.

Two consequences:

- When you formalize and meet an ambiguity outside your mandate, you raise an open line. You
  do not pick the reading that makes the proof easier, or the one that seems most likely.
- When nobody in reach holds the decision, the line stays open and the spec does not freeze.
  A spec frozen over an undecided point has decided it without anyone having agreed.

## Freedoms

A freedom is behaviour left unspecified on purpose: the order of equal elements, which of
several shortest paths, the exact text of an error message. Freedoms are legitimate and
common. They are also the easiest way to hide a hole, because "we leave this free" and "we did
not manage to pin this down" look the same in a spec.

So the order is fixed:

1. **Justify.** Write the decision entry first. The justification is about the people who rely
   on the result, and it should survive the question "name a consumer for whom the difference
   matters".
2. **Declare.** Point the manifest's `freedom` key at the entry, or add the entry to its list.
3. **State the equivalence.** Say exactly which results count as the same, as a relation in
   Lean. Uniqueness is then stated up to that relation.

A freedom changes what the uniqueness theorem concludes. It never removes the theorem: a spec
with a freedom and no uniqueness statement has stopped saying how much it decides.

If the uniqueness proof is stuck and a freedom would unstick it, that is a reason to look for
the missing property, and no evidence at all that a freedom exists.

## Spec changes

A frozen spec is what implementers build against and what a failing check is judged by. If it
can be edited whenever it is inconvenient, a disagreement between spec and code gets resolved
by whichever is easier to change, and the spec stops meaning anything.

A change therefore needs evidence that the spec itself is wrong, of a kind someone else can
check:

- a counterexample: an input on which the spec demands something the requester rejects, or
  fails to imply an example the request stated;
- a proof of inconsistency: the spec, or the spec with its assumptions, cannot be satisfied.

Difficulty of implementation is not evidence. Neither is a failing test, until the failure has
been replayed on the model: if the model reproduces it, the spec is at fault; if it does not,
the implementation is (see [ladder](ladder.md)).

The order is: add the `spec-change` entry with its evidence, edit the spec, pass every gate
again like any other pass, then run `gates.py freeze`. The script refreezes a changed spec
only when the log holds a `spec-change` entry that the previous freeze did not know.

## What an entry is for, later

Someone will read the entry when the choice is questioned, without the conversation that
produced it. Write the justification for that reader: the alternatives that existed, and the
reason, in full sentences. "Agreed with requester" records that a decision happened and
nothing about what it was.

## In the worked example

`assets/clamp/decisions.toml` has two entries, an assumption (integers) and an ambiguity (the
reversed range). It has no freedom and no spec change, which are the two kinds that take the
most care.
