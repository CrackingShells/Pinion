# Gates and triage

Open this when you are about to run the gates, when one failed, or when deciding whether a
spec can be frozen.

## What the gates are for

Left to itself, an agent writes a spec once and declares it done. The gates are the part of
the method that does not depend on anyone's sense of being finished: each is a check with a
definite outcome, and a spec is complete when a full pass raises nothing new.

"Complete" has three parts, and only the first refers to the requester:

| Check | Meaning |
|---|---|
| Coverage | Every stated line is carried by a Lean statement, and every top-level statement has a line behind it |
| Totality | Every value of the declared input types is in scope, or explicitly out with a disposition |
| Uniqueness | The spec decides the result for every in-scope input, or the freedom is justified |

Totality and uniqueness are defined without reference to what the requester thought to say.
That is what lets the method find gaps the request never mentioned. In this version
uniqueness is checked by proof and totality by a reader.

## Running the script

```
uv run <skill-dir>/scripts/gates.py check <project-dir>
uv run <skill-dir>/scripts/gates.py freeze <project-dir>
```

`<skill-dir>` is this skill's base directory and `<project-dir>` is your spec project,
wherever it lives; how to lay one out is in `assets/spec-manifest.schema.md`. Without uv,
`python3` 3.11 or later runs the script as well.

Run it; there is no need to read it. For `check` the first line is `RESULT=PASS`,
`RESULT=FAIL` or `RESULT=INCOMPLETE`, followed by one line per gate with `passed`, `failed`,
`skipped` or `not_applicable` and the reason. For `freeze` it is `RESULT=FROZEN` or
`RESULT=NOT_FROZEN`. The exit code is 0 for PASS and FROZEN, 1 otherwise, 64 for a bad
argument. `--json` gives the same content as JSON.

INCOMPLETE means a gate could not run, typically because Lean is not installed or the project
does not build. It is not a pass. Report which gates were skipped; do not describe the spec as
checked.

The script leaves a `.lake/` build directory and a `lake-manifest.json` in the project, and
`freeze` writes `spec.lock`. Keep `spec.lock`; the other two are build output. To try the
script on the example, copy `assets/clamp` out of the skill first, so the skill stays clean.

PASS means the scripted gates passed, and no more. The script cannot tell whether the
uniqueness statement is strong enough, whether a declared freedom is all that statement gives
up, whether the predicate says anything, whether the model can be executed, or whether the
names in `traces_to` exist; and a declaration slipped into Lean's environment by
metaprogramming with kernel checking turned off would not show in its axiom report. Those are
for the reader gates and the reviewer. A spec with `RESULT=PASS` and no review has had half
its checks.

## The catalog

"Script" means `gates.py` runs it. For the others, the last column says how to check by hand
until a script does.

| ID | Gate | Run by | Status | By hand |
|---|---|---|---|---|
| G1 | The build has no `sorry` | Script | argued | |
| G2 | Only Lean's standard axioms, plus listed exceptions: none under the existence and uniqueness theorems, none declared in the project's files | Script | argued | |
| G3 | Every example from the request compiles as a corollary | Reader | argued | One named `theorem` per example given, proved from the spec predicate, so the form can trace to it |
| G4 | Every assumption about the outside world has a concrete instance | Reader | argued | For each assumption structure, find the instance and its proof |
| G5 | Existence: the model satisfies the spec | Script | argued | |
| G6 | Uniqueness proved, up to the freedoms that are justified and declared | Script, in part | argued | The script checks that the theorem is clean and names the spec twice, and that each declared freedom has a justified decision. Read the statement: scope, hypotheses, conclusion, and that any equivalence in it is the one the freedom's decision justifies |
| G7 | Properties are stated over a case type where cases exist | Reader | argued | Look for cases that live only in prose or in the order of `if` branches |
| G8 | Coverage in both directions | Reader | argued | Walk `traces_to` for each formal line; then list top-level statements and find each one's line |
| G9 | Totality | Reader | argued | For each input type, account for every value: in scope, rejected, or undefined by decision |
| G10 | Controlled text and Lean agree | Not available | argued | Compare each formal line's sentence with its statement, by reading |
| G11 | The form and the decision log are well formed, with no open line and no dangling decision | Script | argued | |
| G12 | No definition unreachable from a top-level statement | Reader | argued | A definition nothing uses is either dead or a missing statement |
| G13 | Each property is needed | Optional | argued | For a property, a candidate satisfying all the others and not it |
| G14 | Spec files unchanged since freeze | Script | argued | |
| G15 | The implementation agrees with the model under differential random testing | Project | argued | See [ladder](ladder.md) |
| G16 | Stated budgets hold | Project | argued | Measured, with the measurement recorded |
| G17 | A reviewer attempted a disagreeing pair | Reader | argued | See [review by witness](review-by-witness.md) |

A catalog like this is a sample of what can go wrong. When you see a way for a spec to be
wrong that no gate names, that is a finding: raise the line, and report the missing gate.

## What a failure means

| Failure | Meaning | What to do |
|---|---|---|
| G1 or G2 | A proof is missing, or something was assumed without being listed | Finish the proof, or record the axiom as a decision and an exception. Do not weaken the statement to make it provable |
| G5 | The spec is unsatisfiable, or the model is wrong | Find out which. A contradiction between two fields is a spec defect and raises a line |
| G6, pair found | The spec does not determine the behaviour | The pair names what is missing. Add the property if the request settles it; otherwise raise an open line |
| G6, proof stuck, no pair found | Unknown | Raise a line saying so. Do not freeze, and do not declare a freedom to get past it |
| G3 | The spec and an example disagree | One is wrong. The decision holder says which |
| G9 | Some inputs were never placed | One open line per unplaced region |
| G11 | A line is still open, or the form or the log breaks its contract | For an open line, get the decision or stop. For the rest, the reason names what to repair |
| G14 | A frozen spec was edited | Revert the edit. Or, if the spec is wrong: add a `spec-change` decision with its evidence, pass the other gates, and run `freeze` again, which accepts the change only with such a new decision (see [decisions](decisions.md)) |
| G15 | Spec and implementation disagree on an input | Replay the input on the model (see [ladder](ladder.md)) |

Three things not to do, each of which makes a gate pass and the spec worse: replace a hard
statement by a weaker one; add a hypothesis that happens to exclude the counterexample; mark a
line resolved because the pass is taking long. A statement changed during triage must still
say what its form line says.

## A failure that says something about the request becomes a line

Most gate failures are information about the request: something it did not say, or something
the formalization lost. Write each of those into the form as a line with `origin = "gate"`,
even when the fix is obvious. Otherwise the fix lives only in the Lean, the form stops being
the full account of what was asked, and the next reader cannot tell why the spec has the shape
it has.

A failure that says nothing about the request needs no line: a proof not yet finished, a
malformed file, an edit that is simply reverted.

## The loop and when it ends

```
form → formalize → gates → triage → (decision) → form → ...
```

Each pass either adds a line to the form or does not. The spec may be frozen after a pass
that ran every gate that applies before freeze (G1 to G13 and G17; G14 to G16 concern the
frozen spec and its implementation) and added nothing, with no line open: a fixed point.
Declaring it done earlier, because the remaining gates "would surely pass", is the habit the
loop exists to replace.

If passes keep adding lines without converging, stop and escalate to the decision holder. A
request that generates open lines indefinitely is usually several requests, or one whose
scope was never agreed.

Then freeze: `gates.py freeze` refuses unless the scripted gates pass, and records hashes of
the spec files, the manifest, the form and the decision log. From then on the spec changes
only through a `spec-change` decision.
