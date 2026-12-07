---
name: formalizing-specs
description: Turns a request into a formal specification in Lean 4 that an implementer cannot misread, before any implementation is written. Fills an intent form from nine questions and marks what was stated, inferred or left open; records every choice the request did not make; writes the spec as a predicate with an existence and a uniqueness theorem, so a spec that proves but does not determine the behaviour is caught; and runs mechanical gates until a pass raises nothing new. Use whenever a design must be handed to an implementing agent without relying on its interpretation, when a component's behaviour has to be pinned down before it is built or a spec written this way is reviewed, when asked for a formal, verified or Lean spec, when a requirement is ambiguous or under-specified, when deciding whether a bug is in the spec or in the code, or when setting up differential testing against a model, even if nobody says "formal".
license: AGPL-3.0-or-later
compatibility: The gate runner and the example need Lean 4 with Lake (installed through elan) and uv, or Python 3.11 or later. The method itself needs nothing.
allowed-tools: Bash(uv run *gates.py*)
---

# Formalizing specs

A natural-language spec leaves its reader room to interpret, and an implementing agent fills
that room fluently and silently. This skill puts a formal layer between the request and the
implementation: a spec in Lean that says what the implementation must do, with machine-checked
proofs of the two things prose cannot guarantee, that it can be satisfied and that it leaves
nothing undecided by accident. The proofs are only as good as the statements they prove, which
is why the statements are also read and attacked.

The implementation is then written in any language, with every freedom the spec leaves:
structure, idiom, performance. The spec constrains what the code does and nothing else.

One gap remains and always will: nothing can check a formal statement against what a person
meant. The method does not close that gap. It narrows it to one visible step, records who
closed each part of it, and makes everything after that step mechanical.

Paths such as `references/...` and `scripts/...` are relative to this skill's base directory.

## The loop

```
request
   │
   ▼
 form ──► formalize ──► gates ──► triage ──┐
   ▲                                        │  a gate failed, or a line is open:
   └──────────── decision ◄─────────────────┘  it becomes a line in the form
                                            
 a full pass adds no line and none is open  ──►  freeze  ──►  implement  ──►  check
```

The spec is finished when a pass through every gate raises nothing new. It is not finished
when it looks finished.

## Which part is yours

| You are | Your part |
|---|---|
| Writing the spec | The whole procedure below |
| Orchestrating other agents | The loop itself. An agent asked to "write the spec" will write it once, so you run the gates, send the spec to a reviewer in another thread, carry open lines to whoever holds the decision, and decide when to freeze (steps 5 and 6) |
| Reviewing a spec | [review-by-witness](references/review-by-witness.md) only. You return findings and fix nothing |
| Implementing against a frozen spec | Step 7 and [ladder](references/ladder.md). You do not edit the spec; if it looks wrong, bring evidence ([decisions](references/decisions.md)) |

## Procedure

Do the steps in order. Each ends in a question to ask yourself; if the answer is no, the step
is not done.
Scale each to the problem: a step that is trivially met gets one line saying why, and none is
skipped silently.

1. **Fill the form.** Answer the nine questions about what is being specified. Mark every
   line as stated by the requester, inferred by you, or open. Send open lines to whoever
   holds the decision. If nobody who holds it can be reached, the form with its open lines is
   what you deliver, and the spec waits.
   Ask: does every line have an origin, and is nothing you inferred presented as stated? →
   `references/intent-form.md`, `assets/intent.schema.md`
2. **Fix the foundations.** Settle the definitions and assumptions everything else is stated
   in. Prefer definitions to axioms; make an assumption about the outside world a hypothesis
   with one concrete instance.
   Ask: for each, is there a consequence that holds and a statement that must not follow? →
   `references/foundations.md`
3. **Formalize.** Write the spec as a predicate over a candidate implementation, and an
   executable model. Fill `traces_to`.
   Ask: does every formal line trace to something in Lean, and every top-level statement
   back to a line? → `references/spec-shapes.md`, `references/vocabulary.md`
4. **Establish existence and uniqueness.** Prove the model satisfies the predicate. Prove any
   two candidates satisfying it agree in scope; where a freedom was justified, that they agree
   up to its stated equivalence. Before and during the uniqueness proof, try to build two candidates that
   disagree.
   Ask: is there a model, and can no two satisfying candidates disagree in scope? →
   `references/spec-shapes.md`, `references/decisions.md`
5. **Run the gates and triage.** Run `uv run <skill-dir>/scripts/gates.py check
   <project-dir>`, check by hand the gates the script does not run, and have a reviewer in a
   separate thread try to break the spec. If you cannot start one, say in your report that
   the review was not done; your own reading does not replace it. A failure that says
   something about the request becomes a line in the form; then go back to the step it
   belongs to.
   Ask: did this pass add a line? If yes, another pass is owed. →
   `references/gates-and-triage.md`, `references/review-by-witness.md`
6. **Freeze.** `uv run <skill-dir>/scripts/gates.py freeze <project-dir>`. From here the spec changes
   only through a recorded decision backed by evidence.
   Ask: are there zero open lines, and did the last full pass add none? →
   `references/gates-and-triage.md`
7. **Implement and check.** Choose how strongly each component's implementation is tied to
   the spec; the default is differential random testing against the model. When they
   disagree, replay the input on the model to decide which is at fault.
   Ask: when spec and implementation disagreed, did the model's answer decide it? →
   `references/ladder.md`

## Non-negotiables

Few on purpose. Everything else is judgement, with its reasons in the references. Each comes
with the signal that you are breaking it.

- **A spec never shown to exclude something specifies nothing.** Proofs passing says the
  statements are true, and true statements can be satisfied by the wrong implementation.
  Signal: you cannot name a plausible wrong implementation and show the spec rejects it.
- **No silent resolution.** When the request does not settle something, the choice belongs to
  whoever holds the decision, and an ambiguity resolved while formalizing is invisible
  afterwards. Signal: a Lean statement with no form line behind it, or a first pass on a
  non-trivial request with no open line.
- **The spec changes last, and on evidence.** If either side of a disagreement can move, the
  disagreement can no longer be assigned, and the spec drifts toward whatever was built.
  Signal: a spec edit in the same change as the code that needed it.
- **A freedom is justified before it is declared.** "We leave this free" and "we did not pin
  this down" look identical in a spec. Signal: an equivalence in a uniqueness statement with
  no decision entry, or a freedom introduced when the proof got stuck.
- **Examples never define the requirement.** Examples are what came to mind; they are silent
  between themselves, and a spec built from them inherits the silence. Signal: a property
  written as a list of input and output pairs.
- **Lists are computed, not maintained.** A glossary or a rule list kept by hand grows without
  bound and drifts from what it describes. Signal: you are about to add an entry by hand to
  something that could be derived from the spec.

## How much to trust each rule

This skill is an alpha release. Its rules come from a worked-out argument and we expect them
to hold, but it has had little use on real projects so far, and use is what will confirm or
correct them. The status column in the references' rule tables keeps track of that: `argued`
for a rule that rests on reasoning, `tested` for one that a run on a project has supported,
with a pointer to that run.

Follow an argued rule as you would any other; the status says where evidence is still owed,
not that the rule is doubtful. When a run contradicts one, follow what the run showed and say
so; the rule is then rewritten or removed, not kept with a caveat. Catalogs in the
references (failure modes, gates, places to look) are samples: look for the case they do not
name.

## Reference map

Read by where you are, not in order. Open only what the moment needs.

| Where you are | Open |
|---|---|
| Filling the form from a request; marking origins; handling examples | [intent-form](references/intent-form.md) |
| An ambiguity, a freedom, an assumption, or a change to a frozen spec; who decides | [decisions](references/decisions.md) |
| Fixing a foundational definition or an assumption about the outside world | [foundations](references/foundations.md) |
| Writing the predicate, the model, existence, uniqueness; case types; state | [spec-shapes](references/spec-shapes.md) |
| Reading Lean statements without being a Lean programmer | [vocabulary](references/vocabulary.md) |
| Running the gates; a gate failed; deciding whether the spec can be frozen | [gates-and-triage](references/gates-and-triage.md) |
| Reviewing a spec written in another thread, or asking for such a review | [review-by-witness](references/review-by-witness.md) |
| Choosing how an implementation is checked; spec and code disagree | [ladder](references/ladder.md) |

Files that are not references:

- `scripts/gates.py`: **run it, do not read it.** `check <project-dir>` runs the mechanical
  gates and prints `RESULT=PASS`, `FAIL` or `INCOMPLETE`, then one line per gate; `freeze
  <project-dir>` records the spec's hashes once the gates pass. INCOMPLETE means a gate could
  not run and is not a pass. Details in [gates-and-triage](references/gates-and-triage.md).
- `assets/intent.schema.md`, `assets/decisions.schema.md`, `assets/spec-manifest.schema.md`:
  the contracts for the three files a spec project carries. **Read them** when writing those
  files.
- `assets/clamp/`: one small spec taken from a request to a spec that passes the gates, including the first
  attempt that proved and did not specify. **Read it as an example**, starting with its
  README, which lists what it does not show. Start your own spec from the nine questions and
  the contracts, and let its shape follow from the answers.

## Reporting problems

`formalizing-specs` is an alpha release and in active development: expect its rules and its
files to change. If any part of it proves wrong or misleads you, follow the evidence, say so
in your report, and report it to `CrackingShells/Pinion` by following
[CONTRIBUTING.md](CONTRIBUTING.md).
