# Formal-Spec-Driven Development: Intent Form — Architecture Analysis (v0)

Date: 2026-12-07

Report 2 of 4. Covers the layer between natural language and Lean: the nine questions, the
form, the decision log and the controlled language.

Every decision here is **argued, not tested**.

## Executive Summary

- **Problem:** nothing can formally check a formal statement against an informal intent.
  The translation can understate or overstate what was asked, and examples given on the
  spot get treated as the full requirement.
- **Proposed change:** a structured form, filled by an agent from the request, that answers
  nine questions. Each line carries its origin. The formalizable part is written in a
  controlled language that round-trips exactly with Lean, so the gap is confined to one
  step: free text to controlled text.
- **Non-goals:** a verbalizer for all of Lean; a hand-maintained glossary.
- **Biggest risks:** the question set is incomplete; controlled English becomes unreadable
  as statements grow; lists grow without bound.
- **Validation approach:** fill the form for the profiler core and record which gate-raised
  lines no question would have prompted.

## Current State

```mermaid
graph LR
    U["Request, free text"] --> A["Agent"]
    A --> S["Natural-language spec or report"]
    S --> I["Implementer"]
    E["Examples given on the spot"] -. "treated as the full set" .-> I
```

## Proposed State

```mermaid
graph LR
    U["Request, free text"] --> FA["Form author"]
    FA --> FZ["Formal zone: controlled language"]
    FA --> RZ["Rationale zone: free text"]
    FZ <-->|"exact round trip"| AST["Shared syntax tree"]
    AST <--> L["Lean top-level statements"]
    RZ --> DL["Decision log"]
    G["Gates"] -->|"raised lines"| FA
    L --> GV["Glossary, computed view"]
```

### Data model

```mermaid
erDiagram
    FORM ||--o{ LINE : contains
    LINE ||--o| DECISION : "resolved by"
    LINE }o--o{ STATEMENT : "traces to"
    DECISION }o--|| HOLDER : "taken by"
    LINE {
        string id
        string question
        string zone
        string text
        string origin
        string status
    }
    DECISION {
        string id
        string kind
        string justification
        string evidence
        date taken
    }
    STATEMENT {
        string lean_name
        string kind
    }
```

## The nine questions

Technical vocabulary is kept. Each question is asked of the thing being specified, and
again of each foundational definition or assumption.

| # | Question | What it triggers | `clamp` example |
|---|---|---|---|
| Q1 | What does it let us distinguish? | The cases and what separates them | Below, inside, above the range |
| Q2 | What should follow from it, and what must not? | Consequences and non-theorems | In range; never "always returns `v`" |
| Q3 | What does it assume about the world? | Inputs in scope; each out-of-scope input rejected or undefined | Total order; `lo > hi`; NaN for floats |
| Q4 | Does it have a witness and a non-witness? | Satisfiable, and excludes something | Excludes "return `hi` when out of range" |
| Q5 | What is its role? | Provisional or load-bearing | `lo ≤ hi` load-bearing; `Nat` provisional |
| Q6 | State and time | Dependence on earlier calls, order, concurrency | None; pure |
| Q7 | Relations between calls | Laws: twice, swapped, merged, round trip | Clamping twice equals once |
| Q8 | Observable and free | What counts as the result; what is left unspecified and why | Return value only |
| Q9 | Budgets | Properties that are measured | None |

**Conjecture, to test:** the nine are a hand-filled grid. Parts of a contract (inputs,
outputs, state, environment, time) crossed with three questions (in scope, out of scope,
free). If it holds, the questions are generated, not listed.

## Key Flows

### Filling the form

```mermaid
sequenceDiagram
    participant R as Requester
    participant A as Form author
    participant O as Orchestrator
    participant H as Decision holder
    R->>A: request in free text
    A->>A: answer Q1 to Q9, mark each line stated, inferred or open
    A->>O: form
    O->>H: open lines outside the author's mandate
    H-->>O: decisions, with justification
    O->>A: decisions attached to lines
```

For the sentence "inside the range gives the number, below gives the lower bound, above
gives the upper bound": Q1 is fully stated, Q2 and Q4 are inferred, and Q3 is open (which
kind of number, and what if the lower bound exceeds the upper). The open lines are what
reaches the decision holder.

## Contracts & Invariants

**Line**

| Field | Values |
|---|---|
| `question` | Q1 to Q9 |
| `zone` | `formal` (controlled language) or `rationale` (free text) |
| `origin` | `stated`, `inferred`, `open`, `gate` |
| `status` | `open`, `resolved` |

**Decision**

| Field | Values |
|---|---|
| `kind` | `ambiguity`, `freedom`, `assumption`, `spec-change` |
| `justification` | Required for every kind |
| `evidence` | Required for `spec-change`: a counterexample or a proof of inconsistency |
| `holder` | Whoever holds decision authority for the scope; may be an agent |

**Controlled language**

- Defined by an external grammar (BNF or PEG), independent of the formal backend.
- One syntax tree, two printers: controlled English and Lean.
- Covers top-level statements and definitions only. Proofs and helper lemmas are
  unrestricted Lean and are never verbalized.

**Invariants**

- F1. Every line has exactly one origin. `inferred` is never silently promoted to `stated`.
- F2. A formalizer never resolves an ambiguity silently: it raises an open line.
- F3. A freedom is justified, then declared, then given its equivalence, in that order.
- F4. Round trip: printing a tree to controlled English and parsing it returns the same tree.
- F5. The grammar is unambiguous: no sentence parses two ways.
- F6. Every top-level statement in the reviewed layer falls inside the fragment.
- F7. Examples are corollaries the spec must imply. They test the spec and are never the spec.
- F8. Nothing list-shaped is hand-maintained. The glossary is the set of definitions
  reachable from top-level statements; unused grammar rules are flagged.

**Error model**

| Failure | Surfaces as |
|---|---|
| Sentence outside the grammar | Parse rejection; the author rewrites or raises a line |
| Statement outside the fragment | Gate failure; extend the fragment by decision, or restate |
| Example not implied by the spec | Gate failure; spec defect or wrong example, decided by the holder |

## Alternatives Considered

| Decision | Options | Chosen | Tradeoff accepted |
|---|---|---|---|
| Who answers the questions | Requester; agent with origin marking | Agent, origins marked | Inferred lines may be wrong; they are visible |
| Wording of questions | Plain rewording; technical vocabulary | Technical vocabulary | Assumes a trained reader |
| Translation back to natural language | LLM back-translation; grammar verbalizer | Verbalizer for the formal zone; back-translation kept for the foundational layer | Stilted English |
| Where the grammar lives | External BNF; syntax defined inside Lean | External BNF | A second parser to maintain |
| Vocabulary | Maintained glossary; computed view | Computed view | Needs reachability tooling |
| Examples | As the requirement; as corollaries | Corollaries | Examples no longer drive design |

## Risks & Mitigations

| Risk | Mitigation |
|---|---|
| The nine questions miss a dimension | Record every gate-raised line no question prompted; revise the set from that record |
| Controlled English unreadable at scale | Keep the fragment small; restrict the reviewed layer to top-level statements |
| Fragment too narrow for real specs | Extension by logged decision; unused rules flagged for removal |
| Form author over-infers | Reviewer checks inferred lines against the request, in a separate thread |
| No existing verbalizer fits software specs | Time-boxed try of Grammatical Framework and Verbose Lean, then a small own grammar |
| Grammar-constrained generation unavailable on the chosen runtime | Parse-and-reject loop, at the cost of retries |

## Roadmap Recommendation

- Milestone 1: form schema and the nine questions as a plain file, filled by hand for the
  profiler core. No grammar yet.
- Milestone 2: decision log format, shared with freedom justifications.
- Milestone 3: time-boxed evaluation of existing controlled-language tools.
- Milestone 4: grammar for the fragment actually used in the trial, with the round-trip
  property tested on random trees.
