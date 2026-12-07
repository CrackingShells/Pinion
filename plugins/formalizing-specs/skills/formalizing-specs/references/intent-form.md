# The intent form and the nine questions

Open this when you are turning a request into a form, or checking a form someone else filled.

## Why a form at all

Nothing can check a formal statement against what a person meant. The step from free text to
Lean can understate the request, overstate it, or settle something the requester never
considered, and a proof will pass in all three cases. The form does not remove that gap. It
confines it to one visible step, and it records who closed each part of it: the requester, the
author, or nobody yet.

The file format is in `assets/intent.schema.md`. This reference is about filling it well.

## The nine questions

Ask each question of the thing being specified. Then ask them again of each foundational
definition and each assumption it rests on (see [foundations](foundations.md)).

| # | Question | What a good answer gives you | Status |
|---|---|---|---|
| Q1 | What does it let us distinguish? | The cases, and what separates one from the next: of inputs, of operations, of what can be observed. The spec's properties are stated over them | argued |
| Q2 | What should follow from it, and what must not? | Consequences to prove from the spec, and non-theorems whose refutation you can state | argued |
| Q3 | What does it assume about the world? | The inputs in scope, and for every other input whether it is rejected or left undefined | argued |
| Q4 | Does it have a witness and a non-witness? | Something that satisfies it, and something plausible that must not | argued |
| Q5 | What is its role? | Which parts are load-bearing and which are provisional choices | argued |
| Q6 | State and time | Whether the result depends on earlier calls, on order, on concurrency | argued |
| Q7 | Relations between calls | Laws: doing it twice, swapping arguments, merging, round trips | argued |
| Q8 | Observable and free | What counts as the result, and what is left unspecified and why | argued |
| Q9 | Budgets | Properties that are measured, not proved: time, memory, error rates | argued |

A question with nothing to say still gets a line ("no state", "no budget stated"). An absent
line and a line saying "none" are different facts: the first means nobody asked.

The nine are a working set. When a gate raises a line that no question would have prompted,
note which, because that is how the set gets corrected.

## Where each question tends to fail

- **Q1** is answered with the cases the request happened to name. Look for the case between
  two named ones, and the one outside all of them.
- **Q2** gets consequences and no non-theorem. A spec that was never shown to exclude anything
  may exclude nothing. Write at least one statement that must not follow.
- **Q3** is where most open lines are born. Requests describe the expected input and say
  nothing about the rest. For each input type ask what the full set of its values is, then
  place every part of it: in scope, rejected, or undefined.
- **Q4** gets a witness only. The non-witness should be a mistake someone would plausibly
  make, since that is the one the spec has to stop.
- **Q6** is skipped for anything that looks like a function. Ask whether a second call can
  see the first.
- **Q8** hides freedoms. If two different results would both be acceptable, that is a freedom,
  and it needs a justification before it is declared (see [decisions](decisions.md)).

## Origins

Every line records how it was born: `stated`, `inferred`, `open` or `gate`.

The distinction that matters most is between `stated` and `inferred`. Agents fill gaps
fluently, and a gap filled fluently reads exactly like something the requester said. Marking
the line `inferred` costs nothing and lets a reviewer check it against the request. Promoting
an inference to `stated` because it seems obvious removes the only trace that a choice was
made.

`open` means the request does not settle it and you are not entitled to. It goes to whoever
holds the decision for that scope. Until they answer, the line blocks the freeze. An open line
is a result, the most useful thing the first pass produces. A first pass with no open line on
a non-trivial request usually means the author decided things silently.

`gate` means a gate failure raised the line. A failure that shows something about the request
becomes a line, including when the fix seems obvious, so the form stays the complete account
of what was asked. An unfinished proof or a typo is fixed without one.

An origin never changes. When an open line is settled it keeps `origin = "open"` and gains a
decision.

## Filling the form from a request

1. Read the request once for what it says, and write the `stated` lines in its own terms.
2. Go through Q1 to Q9. For each, write what the request implies as `inferred`, and what it
   leaves undecided as `open`. When unsure which of the two a line is, it is `open`.
3. Mark each line `formal` if it should become a Lean statement, `rationale` if it explains.
4. Send the open lines to the decision holder. Do not start the Lean with lines open on
   anything the spec predicate will mention; the cases you would write depend on the answers.
   If the holder cannot be reached, deliver the form with its open lines and say the spec
   waits on them. Do not answer them yourself to keep going.
5. After formalizing, fill `traces_to`. A formal line with nothing carrying it, and a
   top-level statement with no line behind it, are both defects.

One sentence per line, one claim per sentence. A line that needs "and" is two lines, because
the two halves will be carried by different statements and may get different origins.

## Examples are consequences, never the requirement

When a requester gives examples, record each as a consequence the spec must imply (Q2) and
compile it as a corollary. Do not write the spec as the list of examples, and do not derive
the cases from them. Examples are what came to mind on the spot; they sample the requirement
and are silent about everything between them. A spec built from them reproduces exactly that
silence. If an example and the spec disagree, one of them is wrong, and deciding which is the
decision holder's call.

## In the worked example

`assets/clamp/intent.toml` shows origins of all four kinds on a one-sentence request: three
stated cases, several inferred lines, two lines born open (the number type, the reversed
range), one born from a gate. That request named its own cases and had a requester at hand, so
the form came out short and Q1 was easy. Neither is typical; see the example's README for what
it leaves out.
