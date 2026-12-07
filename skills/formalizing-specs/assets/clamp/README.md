# Clamp: one worked example

This folder is one small spec taken from a request to a spec that passes the gates. It is here so the
contracts in `../intent.schema.md`, `../decisions.schema.md` and `../spec-manifest.schema.md`
can be seen in use once. Those files are the contract. This is an example, chosen because it is
small enough to read in a few minutes, and its smallness hides most of what makes real specs
hard (see the last section).

## The path

The files are best read as a sequence of events, because the order is the point.

1. **The request.** "Clamp a number to a range: inside the range gives the number, below gives
   the lower bound, above gives the upper bound."
2. **The form, first pass** (`intent.toml`). The three cases were stated. Two things were not:
   what kind of number, and what a reversed range gives. Both lines were born `open` and went
   to the requester, whose answers are `D1` and `D2` in `decisions.toml`. They keep
   `origin = "open"` so a reader can still see what the request left undecided.
3. **A first formalization** (`ClampHole.lean`, written down after the repair to keep the
   record, and importing `Clamp.lean` for the model). Three properties: the result is in the range,
   a value inside the range is returned unchanged, clamping twice equals clamping once. All
   three are true and all three were proved.
4. **The witness.** A second function, `clampHi`, returns the upper bound for every value
   outside the range. It satisfies the same three properties (`hole_hi`) and differs from the
   real one at `-1` in `[0, 3]` (`hole_differ`). The proofs had passed and the spec still did
   not say which function was wanted. That raised line `L9`, born `gate`.
5. **The repair** (`Clamp.lean`). The spec became a predicate with one field per case,
   `ClampSpec`. `clamp_exists` shows the model satisfies it. `clamp_unique` shows any two
   functions satisfying it agree on every range in scope, which is what the first attempt could
   not show. The three earlier properties are now consequences, proved from `ClampSpec` alone,
   and `clampHi_excluded` shows the function from step 4 no longer satisfies the spec.
6. **The gates.** Copy this folder somewhere outside the skill, then
   `uv run <skill-dir>/scripts/gates.py check <the-copy>`. Running it in place leaves build
   output inside the skill.

Line `L9` needed no decision. The request had already said what a value below the range gives;
the first formalization had understated it. Not every hole is like that. When a disagreeing
pair exposes something the request never settled, the line goes to whoever holds the decision.

## What this example does not show

Read this before borrowing anything from the files above.

- **No state.** The result depends on three arguments. A component with operations that change
  what later operations return needs a state type, a type of operations and a statement about
  sequences of them. Nothing here has that shape.
- **No ordering or concurrency.** There is one call, so there is no question of what order
  means.
- **No declared freedom.** Everything in scope is pinned down, so uniqueness is plain equality.
  Many real specs leave something free on purpose (the order of equal elements, which of
  several valid answers), and then the work is in justifying the freedom and stating the
  equivalence that replaces equality.
- **No assumption about the outside world.** There is no clock, no file system, no hardware.
  Such assumptions enter as hypotheses and need an instance showing they can hold.
- **No budget.** Nothing is measured.
- **An obvious case split.** The request named its three cases. Most requests do not, and
  finding the cases is the hard part of the first question.
- **A domain where uniqueness is easy.** Integers, a total order, linear arithmetic that Lean's
  automation decides. A uniqueness proof this short says nothing about how long yours will be.
- **A spec that is one predicate with one argument.** `ClampSpec f` has no configuration, no
  type parameter, no hypothesis argument, and it is the whole spec. A spec with any of those,
  or made of several predicates, is arranged differently (see `../spec-manifest.schema.md`).
- **A model that runs.** `clamp` is three comparisons. A model that needs care to make
  executable, or to trust by reading, is a different piece of work.
- **A cooperative request.** One sentence, two gaps, a requester at hand. The form here is
  short; its length means nothing for another problem.

The shape of `ClampSpec` (one field per case, each an equation) fits a pure function with a
case split. It is one shape a spec predicate can take. Start from the nine questions and the
contracts for your own problem, and let its shape follow from the answers.

## Files

| File | Holds |
|---|---|
| `intent.toml` | The form, with origins |
| `decisions.toml` | The two decisions the request needed |
| `spec.toml` | Where the gate runner finds the pieces |
| `Clamp.lean` | Predicate, model, existence, uniqueness, the excluded wrong function, consequences |
| `ClampHole.lean` | The first attempt and the pair of functions that showed its hole. It is history, so it is not among the files `spec.toml` lists for freezing |
| `lakefile.toml`, `lean-toolchain` | The Lake project, core Lean only |

Building in place creates `.lake/` and `lake-manifest.json` here. Both are ignored by git;
delete them when you are done.
