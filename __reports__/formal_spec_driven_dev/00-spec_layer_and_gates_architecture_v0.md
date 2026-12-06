# Formal-Spec-Driven Development: Spec Layer and Gates — Architecture Analysis (v0)

Date: 2026-12-07

Report 3 of 4. Covers how a spec is shaped in Lean, what "complete" means, and the gate
catalog.

Every decision here is **argued, not tested**. The Lean sketches were not compiled.

## Executive Summary

- **Problem:** a proof can pass while the spec is wrong. The `clamp` lesson's three
  theorems were all provable, yet a function returning `hi` for every out-of-range value
  satisfied them.
- **Proposed change:** every spec carries a predicate over candidate implementations, an
  existence theorem and a uniqueness theorem (or a justified freedom). Completeness is
  three checks: coverage, totality, uniqueness. All are gates run by a script.
- **Non-goals:** verifying idiom or design quality; proving independence of properties as a
  hard requirement.
- **Biggest risks:** uniqueness on stateful specs is unexplored; proof cost; agents
  escaping through `sorry`, axioms or weakened statements.
- **Validation approach:** state and prove existence and uniqueness for the profiler core's
  aggregation, then for a version with `clear` and several threads.

## Current State

```mermaid
graph TD
    S["Property-style spec: a few theorems"] --> P["Proofs pass"]
    P --> OK["Reported as verified"]
    S -. "does not determine the function" .-> H["Hole, unseen"]
```

## Proposed State

```mermaid
graph TD
    CT["Case type, inductive"] --> SP["Spec predicate over a candidate f"]
    FD["Foundations: definitions and world assumptions"] --> SP
    SP --> EX["Existence: the model satisfies it"]
    SP --> UQ["Uniqueness: any two that satisfy it agree"]
    M["Model: executable definition"] --> EX
    UQ -->|"proof fails"| WP["Disagreeing pair, a witness"]
    WP --> FR["Add a property, or justify a freedom"]
    FR --> SP
    EX --> C["Complete on the stated domain"]
    UQ --> C
```

### Two styles and how they meet

| Style | Lean form | Fails by |
|---|---|---|
| Model | `def`: an executable function | Pinning down things nobody cared about |
| Property | A predicate over an arbitrary function, with theorems | Leaving behaviour open |

Existence plus uniqueness states that the properties hold of exactly the model, on the
stated domain.

## Key Flows

### Spanning check

```mermaid
sequenceDiagram
    participant F as Formalizer
    participant R as Reviewer, separate thread
    participant K as Lean kernel
    participant O as Orchestrator
    F->>K: spec predicate, model, existence proof
    R->>K: candidate pair f, g with one input
    alt both satisfy the spec and differ on the input
        K-->>O: witness of non-spanning
        O->>F: line raised: add a property or justify a freedom
    else none found after N attempts
        R-->>O: accepted result, weak evidence
        F->>K: uniqueness proof
        K-->>O: spanning established
    end
```

The pair search is the cheap first pass and the explanation when the proof fails. The
proof is the gate.

## Contracts & Invariants

**Shape of a spec** (signatures only)

```lean
structure Spec (f : Input → Output) : Prop where
  -- one field per case of the case type, each a universally quantified statement

def model : Input → Output

theorem spec_exists : Spec model

theorem spec_unique : Spec f → Spec g → ∀ x, InScope x → f x = g x
```

For a declared freedom, `f x = g x` is replaced by a stated equivalence `f x ≈ g x`.

**Stateful components** (untested extension): a state type, an inductive type of
operations, and a step function. Uniqueness becomes: any two step functions satisfying the
spec give the same observations for every sequence of operations.

**Foundations**

- S1. Prefer definitions to axioms. A literal `axiom` appears only in a listed exception file.
- S2. An assumption about the outside world is a hypothesis, with at least one concrete
  instance showing it is satisfiable.
- S3. The trusted base is short and listed. It is where human attention goes.
- S4. Each foundational item answers the nine questions (report 2), in particular a
  consequence that must hold and a non-theorem that must stay unprovable.

**Completeness**

| Check | Meaning | Refers to the requester |
|---|---|---|
| Coverage | Every stated line maps to a Lean statement, and every top-level statement maps back to a line | Yes |
| Totality | Every value of the declared input type is in scope or explicitly out, with a disposition | No |
| Uniqueness | The spec decides the result for every in-scope input, or the freedom is justified | No |

**Gate catalog**

| ID | Gate | Stage | Enforcement |
|---|---|---|---|
| G1 | The build has no `sorry` | Gate | Mechanical |
| G2 | Axiom report shows only Lean's standard axioms, plus listed exceptions | Gate | Mechanical |
| G3 | Every example from the request compiles as a corollary | Gate | Mechanical |
| G4 | Every world assumption has a concrete instance | Gate | Mechanical |
| G5 | Existence: some implementation satisfies the spec predicate | Gate | Mechanical |
| G6 | Uniqueness proved, or freedom justified, declared, with its equivalence | Gate | Mechanical, plus log check |
| G7 | Properties are stated by matching over an inductive case type | Gate | Compile time |
| G8 | Coverage in both directions | Gate | Mechanical, needs the trace links |
| G9 | Totality | Gate | Mechanical |
| G10 | Controlled text and Lean round-trip | Gate | Mechanical |
| G11 | No open form line | Gate | Mechanical |
| G12 | No definition unreachable from a top-level statement | Gate | Mechanical |
| G13 | Each property has a separating witness, or automation fails to derive it | Gate | Optional |
| G14 | Spec files unchanged since freeze | Check | Mechanical, hash |
| G15 | Implementation agrees with the model under differential random testing | Check | Mechanical |
| G16 | Stated budgets hold | Check | Measured |
| G17 | A reviewer attempted a disagreeing pair | Gate | Attempt mechanical, result judged |

**Judgement rules, carried by skill prose**

- J1. The spec is properties and types, not enumerated cases.
- J2. A spec change needs evidence and is a last resort.
- J3. Double formalization and back-translation run on the foundational layer only.
- J4. Ambiguities go to the scope's decision holder and are recorded.

**Error model**

| Failure | Meaning |
|---|---|
| Uniqueness proof stuck, no pair found | Unknown; raise a line, do not freeze |
| Pair found | Spec does not span |
| Existence fails | Spec is unsatisfiable or the model is wrong |
| Differential disagreement | Replay on the model decides spec defect or implementation defect |
| Stated example fails as corollary | Spec or example is wrong; decision holder |

## Alternatives Considered

| Decision | Options | Chosen | Tradeoff accepted |
|---|---|---|---|
| Spanning check | Adversarial pair only; uniqueness theorem | Theorem as gate, pair as first pass | Proof effort on every spec |
| Independence | Required; optional; ignored | Optional | Redundant properties may remain |
| Spec style | Model only; properties only; both tied by existence and uniqueness | Both | Two artefacts per spec |
| Outside-world assumptions | Axioms; hypotheses with an instance | Hypotheses | More parameters on theorems |
| Implementation check | Proof; differential testing | By rung (report 1) | Rung 2 is only as good as its generator |
| Review wording | "Attack"; checkable witness | Witness | — |

## Risks & Mitigations

| Risk | Mitigation |
|---|---|
| Uniqueness is hard or meaningless for stateful specs | Trial on the profiler with `clear` and threads before making it a rule there |
| Proof cost dominates | Automation first; proof rung only for small pure kernels |
| Agent weakens a statement to make it provable | Coverage gate: statement must still trace to its line; hash gate after freeze |
| Unsatisfiable hypotheses make everything provable | G4 and G5 |
| Generator misses the failing inputs | Every field bug that the model does not reproduce extends the generator |
| Floats and other partial orders break assumed properties | Q3 forces the decision; a precondition or a stated result for NaN |
| Shared blind spot between examples and spec | Accepted as residual |

## Roadmap Recommendation

- Milestone 1: existence and uniqueness for `clamp` over integers, compiled, as the worked
  example the skill will ship.
- Milestone 2: the same for the profiler core's fold over events.
- Milestone 3: gate runner for G1 to G6, G11 and G14. The others follow the trace-link and
  grammar work.
- Milestone 4: differential harness against the Python profiler, with a shared trace format.
