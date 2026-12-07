# Review by witness

Open this when you are reviewing a spec someone else wrote, or about to ask for such a review.

## A finding is an object

A review that ends in "this looks incomplete" or "this looks fine" has produced an opinion,
and two reviewers will produce two. The reviews that settle something end in an object anyone
can check:

| Claim | Witness |
|---|---|
| The spec does not determine the behaviour | Two functions that both satisfy it, and one in-scope input on which they differ |
| The spec is unsatisfiable | A proof of `False` from its fields and hypotheses |
| The spec excludes nothing it should | A plausible wrong implementation, with a proof that it satisfies the spec |
| A statement is weaker than its form line | A candidate that satisfies the statement and violates the sentence |
| An assumption cannot hold | A proof that no instance exists |
| A foundational definition is wrong | Something it accepts that it should not, or the reverse |

Most of these can be written in Lean and compiled. The fourth cannot be compiled whole: the
candidate and the proof that it satisfies the statement can, and that it violates the sentence
is shown by a concrete input a reader can check.

A concern without such an object is not a finding. Put it to the author as a question; it does
not block the freeze, and it does not become an open line unless it turns out to be about
something the request left undecided.

| Rule | Reason | Status |
|---|---|---|
| A finding comes with a checkable witness | Otherwise the author can only agree or disagree, and nothing is settled | argued |
| The reviewer works in a separate thread from the author | An author's blind spots are in their context; a reviewer who shares the context shares them | argued |
| The reviewer is given the files, not the author's conclusions | A reviewer told what to confirm tends to confirm it | argued |
| "None found" is recorded as an attempt, with what was tried | So its weight can be judged | argued |

## The disagreeing pair

The most useful single attempt is against uniqueness. Try to build `f` and `g` with `Spec f`,
`Spec g`, and `f x ≠ g x` for some `x` in scope.

Where to look:

- Take the model and change its result in one region the fields do not mention: between two
  cases, at a boundary, for an input the request never discussed.
- Take each field and ask what else satisfies it. A field that says the result is "in the
  range" is satisfied by a constant.
- Look at hypotheses. A field guarded by a condition says nothing where the condition fails.
- For anything with state: two step functions that agree on single operations and differ
  after a particular sequence.

If you find a pair, prove both satisfy the spec and prove they differ. That is a complete
finding. It usually also says what to add.

If you do not find one, say what you tried. That is weak evidence the spec spans. It becomes
strong only when the uniqueness theorem is proved, and then your attempt has served its other
purpose, which is that someone other than the author tried to break it.

## The non-witness

Ask the author which plausible wrong implementation the spec is meant to stop, then check
that it does: prove the wrong implementation does not satisfy the predicate. If the proof
fails, try to prove it does satisfy it. A spec for which nobody can name an excluded
implementation has not yet been shown to specify anything.

## Reading statements against lines

For each formal line, open the statement it traces to and compare:

- Is the statement about every candidate, or only about the model? A claim about what the
  spec implies has to quantify over candidates.
- Does it have a hypothesis the sentence does not mention?
- Is its scope the scope the form declares?
- Does the line say one thing and the statement another, both true?

Then go the other way: for each top-level statement, find its line. A statement with no line
is a decision someone made alone.

Also check the inferred lines against the request itself. They are the author's reading, and
the origin mark exists so that you can do this.

## What a reviewer does not do

A reviewer does not fix. The finding goes back to the author, who records it as a line where
it says something about the request, and the author, or the decision
holder if a choice is involved, resolves it. This keeps one account of why the spec is as it
is, and it keeps the reviewer's judgement independent for the next pass.

## In the worked example

`assets/clamp/ClampHole.lean` contains a disagreeing pair for a first formalization
(`hole_real`, `hole_hi`, `hole_differ`), and `Clamp.lean` a proof that the repaired spec
excludes the wrong function (`clampHi_excluded`). In that case the pair was easy to find because the missing
property was one the request had stated outright. A pair is usually harder to find than that,
and its absence after a short search means little.
