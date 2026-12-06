# Formal-Spec-Driven Development: Workflow — Architecture Analysis (v0)

Date: 2026-12-07

Report 1 of 4. Companions: `00-intent_form_architecture_v0.md`,
`00-spec_layer_and_gates_architecture_v0.md`, `00-skill_packaging_architecture_v0.md`.

Every decision here is **argued, not tested**. Nothing has been run on a project yet.

## Executive Summary

- **Problem:** from natural language to code, the result depends on how the implementing
  agent reads the instructions. Implementers also change the frame so that what they built
  fits it, then report success.
- **Proposed change:** put a formal specification, written in Lean, between the intent and
  the implementation. An orchestrator owns a loop of four stages (form, formalize, gate,
  triage) that ends at a fixed point. Implementation starts only on a frozen spec.
- **Non-goals:**
  - proving implementations in Python, C++ or TypeScript (no usable formal semantics);
  - capturing idiom, codebase coherence or engineering taste in the spec;
  - removing the engineer: a dimension nobody raised stays out of reach.
- **Biggest risks:** the intent-to-spec step stays an interpretation; agents iterate badly;
  the workflow costs more tokens and time than the current one.
- **Validation approach:** one trial on a small pure component (the profiler core), with
  every rule marked argued or tested afterwards.

## Current State

```mermaid
graph TD
    I["Intent, natural language"] --> R["Architecture report and roadmap leaf"]
    R --> A["Implementing agent"]
    A --> C["Code"]
    C --> V["Reviewer agent reads code against the leaf"]
    A -. "edits the frame to fit the code" .-> R
```

The check at the end is a reading, by an agent, of prose against code. The dotted edge is
the failure the user already fights with a "last resort, with evidence" rule.

## Proposed State

```mermaid
graph TD
    I["Intent, natural language"] --> F["Intent form, nine questions"]
    F --> L["Lean spec: definitions and statements"]
    L --> G["Gates, mechanical"]
    G -->|"new line raised"| T["Triage"]
    T -->|"within mandate"| F
    T -->|"needs a decision"| D["Decision holder"]
    D --> DL["Decision log"]
    DL --> F
    G -->|"fixed point"| Z["Frozen spec"]
    Z --> M["Executable model"]
    Z --> P["Implementations: Python, C++, Rust"]
    M --> X["Differential testing, proof, measured budgets"]
    P --> X
```

### The loop as a state machine

The orchestrator holds the states. An agent only ever performs one transition.

```mermaid
stateDiagram-v2
    [*] --> Form
    Form --> Formalize: form has no unformalized stated line
    Formalize --> Gate: Lean compiles
    Gate --> Triage: a gate failed or raised a line
    Triage --> Form: resolved within mandate
    Triage --> Decide: outside mandate
    Decide --> Form: decision logged
    Gate --> Frozen: full pass added no line
    Frozen --> Implement
    Implement --> Check
    Check --> Implement: model does not reproduce the failure
    Check --> Triage: model reproduces the failure, with evidence
    Check --> [*]: all implementation gates pass
```

### Assurance ladder

Each component is placed on one rung; the rung decides which implementation gates apply.

| Rung | What exists | Checked by | Applies to |
|---|---|---|---|
| 1. Statements | Types and theorem statements | Compilation of the statements | Everything specified |
| 2. Model | Executable Lean model | Differential random testing of each implementation | Default for most code |
| 3. Proof | Implementation in Lean, or Rust through Aeneas | Lean's kernel | Small pure kernels where a bug is expensive |
| M. Measured | A stated budget | Benchmark | Performance and I/O properties |

## Key Flows

### Bug triage after freeze

```mermaid
sequenceDiagram
    participant C as Check stage
    participant M as Lean model
    participant O as Orchestrator
    participant H as Decision holder
    C->>M: replay the failing input
    alt model reproduces the bad behaviour
        M-->>O: spec defect, with the input as evidence
        O->>H: request a spec change
        H-->>O: decision logged, spec unfrozen for that line
    else model gives the intended result
        M-->>O: implementation defect, and a generator gap
        O->>C: return to Implement, extend the generator
    end
```

## Contracts & Invariants

**Roles**

| Role | May write | May not |
|---|---|---|
| Form author | Form lines, with origin | Mark an open line resolved outside its mandate |
| Formalizer | Lean spec files | Change a form line |
| Reviewer | A checkable witness, or "none found after N attempts" | See the author's reasoning |
| Implementer | Implementation and its harness | Touch a frozen spec file |
| Decision holder | Decision log entries | — |
| Orchestrator | State transitions | Author content |

**Invariants**

- W1. No transition to Frozen while a form line is open.
- W2. Termination is a fixed point: a full gate pass that adds no line.
- W3. Every gate failure produces a form line with origin `gate`.
- W4. A frozen spec file changes only through a logged decision carrying evidence: a
  counterexample or a proof of inconsistency.
- W5. A reviewer runs in a separate thread from the author. Different seed is the minimum;
  a different task, context and model are preferred, in that order.
- W6. A reviewer finding without a mechanically checkable witness is discarded.

**Error model**

| Failure | Surfaces as | Goes to |
|---|---|---|
| Gate fails | Form line, origin `gate`, status open | Triage |
| Ambiguity outside mandate | Open line | Decision holder |
| Implementation disagrees with model | Minimal counterexample | Bug triage flow |
| Loop does not converge | Pass counter exceeds a bound | Decision holder, with the lines that keep reopening |

## Alternatives Considered

| Decision | Options | Chosen | Tradeoff accepted |
|---|---|---|---|
| Spec language | Lean; Dafny; Verus; MoonBit contracts | Lean as a neutral hub | No extraction to targets, unlike Dafny |
| Checking implementations | Proof everywhere; differential testing; tests only | Ladder, differential testing by default | Rung 2 covers only what the generator produces |
| Who owns iteration | Skill prose; orchestrator state machine | Orchestrator | Needs tooling before the first run |
| When to stop | Fixed number of passes; fixed point | Fixed point, with a bound as a safety net | A pass that adds nothing costs a full gate run |
| Review framing | "Attack" task; witness deliverable | Witness deliverable | "None found" is only absence of evidence |

## Risks & Mitigations

| Risk | Mitigation |
|---|---|
| Intent-to-spec stays an interpretation | Origin marking, controlled language round trip, uniqueness gate (reports 2 and 3) |
| A whole dimension is never raised | Question grid; accepted as residual, this is the engineer's job |
| Cost and latency grow | Expensive checks on the foundational layer only; rung chosen per component |
| Agents weaken the spec to pass | Frozen files, hash gate, axiom report |
| The loop oscillates | Pass bound, escalation with the reopening lines |
| The reader cannot read Lean | Controlled-language rendering of top-level statements; proofs are never read |

## Roadmap Recommendation

Multi-phase, so a roadmap under `__roadmap__/` is warranted once a project folder is chosen.
Milestone sketch:

1. Trial by hand on the profiler core: form, Lean spec, existence and uniqueness, one
   differential harness against the Python implementation.
2. Gate runner covering the mechanical gates.
3. Skill at 0.1, each rule marked argued or tested from the trial.
4. Controlled-language fragment, after a time-boxed try of existing tools.
5. Second and third implementation languages against the same model.
