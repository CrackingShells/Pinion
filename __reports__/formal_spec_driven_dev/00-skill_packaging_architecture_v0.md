# Formal-Spec-Driven Development: Skill Packaging — Architecture Analysis (v0)

Date: 2026-12-07

Report 4 of 4. Covers how the method is packaged as an agent skill, what a script enforces
and what prose carries, and how it composes with the existing skills.

Every decision here is **argued, not tested**. The skill name is a working name.

## Executive Summary

- **Problem:** the method is a mix of mechanical gates and judgement. Agents follow skills
  literally, so an untested rule written as fact becomes authority.
- **Proposed change:** a skill at version 0.x built like `designing-tests`: a procedure
  whose steps end in a gate question, a few non-negotiables each with its signal, and
  references opened by situation. A gate runner script enforces what is mechanical. Every
  rule carries a status, argued or tested.
- **Non-goals:** reimplementing a prover, a fuzzer or a Rust-to-Lean translator; a general
  Lean tutorial.
- **Biggest risks:** encoding untested rules; overlap with the orchestrator; the skill
  growing by one rule per incident.
- **Validation approach:** dogfood on the profiler core; promote a rule to tested only on
  evidence from a run.

## Current State

```mermaid
graph TD
    MR["managing-roadmaps: leaves, deliverables, success gates"] --> IMP["Implementer"]
    WR["writing-reports: architecture reports"] --> MR
    DT["designing-tests: guards, probes, confirms"] --> IMP
    UM["umbod: cycle state machine and CLI"] --> MR
    SV["spec-verifier agent: reads leaf against diff"] --> IMP
```

No component produces or checks a formal spec. The leaf's success gate is judged by reading.

## Proposed State

```mermaid
graph TD
    SK["Skill: procedure, non-negotiables, reference map"] --> REF["References, by situation"]
    SK --> GR["Gate runner script: run it, do not read it"]
    SK --> AS["Assets: form schema, decision schema, worked example"]
    GR --> LK["Lean toolchain"]
    GR --> FM["Intent form and decision log"]
    ORC["Orchestrator state machine"] --> SK
    ORC --> GR
    MR["managing-roadmaps"] -->|"design leaf delivers a Lean spec"| SK
    GR -->|"mechanical success gate"| MR
    DT["designing-tests"] -->|"guards become differential harness and corollaries"| SK
```

### Contents

| Part | Holds | Freedom |
|---|---|---|
| `SKILL.md` | The loop, the procedure, non-negotiables, reference map | — |
| `references/` | One file per situation (below) | Judgement, with reasons |
| `scripts/` gate runner | Gates G1 to G17 as they become available | Low: run, fix, repeat |
| `assets/` | Form schema, decision schema, the compiled `clamp` example | Read or copy, stated per file |

### Reference map, by situation

| Where you are | Reference |
|---|---|
| Filling the form from a request; marking origins | Intent form and the nine questions |
| Fixing a foundational definition or assumption | Foundations |
| Writing the spec predicate, existence, uniqueness | Spec shapes |
| A gate failed; deciding what the failure means | Gates and triage |
| An ambiguity, a freedom or a spec change | Decisions and mandates |
| Reviewing a spec written by another thread | Review by witness |
| Choosing a rung and wiring an implementation check | Ladder and differential testing |
| Reading Lean statements for the first time | Vocabulary |

## Key Flows

### One roadmap leaf under the method

```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant D as Design agent
    participant G as Gate runner
    participant I as Implementer
    O->>D: design leaf: request and scope
    D->>G: form and Lean spec
    G-->>O: failures as form lines
    O->>D: next pass, until no line is added
    G-->>O: fixed point, spec frozen
    O->>I: implementation leaf, frozen spec
    I->>G: implementation and harness
    G-->>O: implementation gates pass or fail
```

## Contracts & Invariants

**Procedure, each step ending in a gate question**

| Step | Gate question |
|---|---|
| 1. Fill the form | Does every line have an origin, and is nothing inferred presented as stated? |
| 2. Fix the foundations | Does each have a consequence that holds and a non-theorem that does not? |
| 3. Formalize | Does every stated line trace to a statement, and back? |
| 4. Establish existence and uniqueness | Is there a model, and can no two satisfying functions disagree? |
| 5. Run the gates and triage | Did this pass add a line? |
| 6. Freeze | Are there zero open lines? |
| 7. Implement and check, by rung | When they disagree, does the model reproduce the failure? |

**Non-negotiables, each with its signal**

| Rule | Signal that it is being broken |
|---|---|
| A spec that was never shown to exclude something specifies nothing | No non-witness can be named |
| No silent resolution | A Lean statement with no form line behind it |
| The spec changes last, and on evidence | A spec edit in the same change as the code that needed it |
| A freedom is justified before it is declared | An equivalence with no decision entry |
| Examples never define the requirement | A property written as a list of input and output pairs |
| Lists are computed, not maintained | A glossary or rule list edited by hand |

**Status marking**

- P1. Every rule in the skill carries `argued` or `tested`.
- P2. A rule becomes `tested` only with a pointer to the run that tested it.
- P3. An `argued` rule that a run contradicts is removed or rewritten, not kept with a caveat.
- P4. Catalogs in the references are samples: the reader is told to look for the case they
  do not name.

**Composition**

| Existing skill | Relation |
|---|---|
| `managing-roadmaps` | A design leaf delivers a form and a Lean spec; an implementation leaf's success gate is the gate runner's result |
| `designing-tests` | Its guards map to corollaries and the differential harness; its mutation check maps to the non-witness; budgets map to rung M |
| `writing-reports` | Architecture reports stay the place for alternatives and risks; the form replaces prose requirements |
| `umbod` | Candidate host for the loop's state machine |
| `spec-verifier` agent | Keeps the judgement rules; the mechanical part moves to the gate runner |

**Error model**

| Failure | Handling |
|---|---|
| Gate runner missing a toolchain | Report which gates were skipped; never report a skipped gate as passed |
| Rule contradicted by a run | P3 |
| Step trivially met | One line saying why; no gate skipped silently |

## Alternatives Considered

| Decision | Options | Chosen | Tradeoff accepted |
|---|---|---|---|
| When to write the skill | After a trial; now at 0.x with status marking | Now, 0.x | Some argued rules will be wrong |
| Enforcement | Prose only; script only; split | Split | Two things to keep in step |
| Loop host | Inside the skill; extend umbod; new CLI | Open, see below | — |
| Build or reuse | Own tooling throughout; reuse mechanics, build the method layer | Reuse mechanics | Dependence on outside tools |
| One skill or several | One; one per layer | One, with references by situation | A long reference set |

**Reuse:** Lean and its build tool, property-testing libraries, fuzzers, Aeneas for Rust,
Cedar's differential harness pattern. **Build:** gate runner, skill, controlled-language
fragment.

## Risks & Mitigations

| Risk | Mitigation |
|---|---|
| Argued rules treated as fact | Status marking, P1 to P3 |
| The skill grows by one rule per incident | An incident leads to the question or gate that should have caught its class |
| Skill and orchestrator overlap | The skill never describes state transitions as agent duties; it names the stage it is in |
| Readers cannot read Lean | Vocabulary reference; controlled-language rendering |
| Lean toolchain absent on a machine | Gate runner states what it could not run |

## Open Decisions

| # | Question | Needed before |
|---|---|---|
| 1 | Skill name (working name: `formalizing-specs`) | 0.1 |
| 2 | Loop host: umbod extension or a separate runner | Milestone 2 |
| 3 | Which project folder holds the skill and the trial | The trial |
| 4 | Whether the nine questions become a generated grid | After the trial |
| 5 | Which controlled-language tool, if any, is reused | Milestone 4 |

## Roadmap Recommendation

- Milestone 1: skill 0.1 with the procedure, non-negotiables, vocabulary and the `clamp`
  worked example, all rules `argued`.
- Milestone 2: trial on the profiler core; knowledge-transfer report; rules re-marked.
- Milestone 3: gate runner, first mechanical gates.
- Milestone 4: skill 0.2 from the trial's evidence.
