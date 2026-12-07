# References

**Goal**: Write the eight references the root skill routes to, each opened by situation, each giving the reason behind its rules.
**Pre-conditions**:
- [ ] `contracts` and `clamp_lean` are done
- [ ] R01 to R04 read
**Success Gates**:
- ⬜ The eight files exist under `skills/formalizing-specs/references/`
- ⬜ Every rule table in a reference has a status column whose values are `argued` or `tested`
- ⬜ Each reference states the general rule before using `clamp`, and where it uses `clamp` it says what the example does not cover
- ⬜ A reference longer than 300 lines has a `## Contents` section
**References**: [R04 §Reference map](../../../__reports__/formal_spec_driven_dev/00-skill_packaging_architecture_v0.md) — the eight situations; [R02](../../../__reports__/formal_spec_driven_dev/00-intent_form_architecture_v0.md), [R03](../../../__reports__/formal_spec_driven_dev/00-spec_layer_and_gates_architecture_v0.md), [R01](../../../__reports__/formal_spec_driven_dev/00-workflow_architecture_v0.md) — the content

## Step 1: From request to form
**Goal**: Cover the step where intent becomes checkable lines and decisions.
**Implementation Logic**:
`intent-form.md`: the nine questions with what each triggers; origin marking and why an inferred line is never promoted silently; how to fill the form from a request; what reaches the decision holder; why examples are corollaries and never the requirement. `decisions.md`: the four kinds; why a freedom is justified before it is declared and then given its equivalence; why a spec change needs evidence and comes last; who holds a decision (whoever has authority for the scope, which may be an agent); what a decision entry must contain.
**Deliverables**: `skills/formalizing-specs/references/intent-form.md` (sections: the nine questions, origins, filling the form, examples as corollaries); `skills/formalizing-specs/references/decisions.md` (sections: kinds, freedoms, spec changes, holders)
**Consistency Checks**: `d=skills/formalizing-specs/references; grep -q 'Q9' $d/intent-form.md && grep -q 'inferred' $d/intent-form.md && grep -q 'spec-change' $d/decisions.md` (expected: PASS)
**Commit**: `feat(formalizing-specs): document the intent form and the decision log`

## Step 2: From form to Lean
**Goal**: Cover writing the spec itself and reading it.
**Implementation Logic**:
`foundations.md`: definitions over axioms; an assumption about the outside world as a hypothesis with one concrete instance; a short, listed trusted base; each foundational item answering the nine questions. `spec-shapes.md`: model style and property style and how each fails; the predicate over a candidate; existence and uniqueness and what each rules out; case types for exhaustiveness; how a freedom replaces equality with a stated equivalence; the stateful formulation, marked as untried. `vocabulary.md`: `def`, `theorem`, `structure`, `inductive`, `axiom`, `sorry`, propositions as types in one paragraph, and when things are checked (at build time, by the kernel).
**Deliverables**: `skills/formalizing-specs/references/foundations.md`; `skills/formalizing-specs/references/spec-shapes.md` (sections: two styles, the predicate, existence, uniqueness, case types, freedoms, state); `skills/formalizing-specs/references/vocabulary.md`
**Consistency Checks**: `d=skills/formalizing-specs/references; grep -qi 'uniqueness' $d/spec-shapes.md && grep -q 'sorry' $d/vocabulary.md && grep -qi 'hypothes' $d/foundations.md` (expected: PASS)
**Commit**: `feat(formalizing-specs): document foundations, spec shapes and the Lean vocabulary`

## Step 3: From spec to verdict
**Goal**: Cover what happens after a spec is written: gates, review, and the check of an implementation.
**Implementation Logic**:
`gates-and-triage.md`: the gate catalog with a column saying whether `gates.py` runs the gate, a reader's procedure for the others, what each failure means, why every failure becomes a form line, and the fixed point (a pass that adds no line). `review-by-witness.md`: a finding is a checkable object; the disagreeing pair; the non-witness; what "none found" is worth (weak evidence, the proof is the gate); the reviewer works in a separate thread. `ladder.md`: rungs 1, 2, 3 and M; choosing a rung; differential random testing against the model; replaying a failure on the model to decide between a spec defect and an implementation defect.
**Deliverables**: `skills/formalizing-specs/references/gates-and-triage.md` (gate table with columns id, gate, run by `gates.py`, status); `skills/formalizing-specs/references/review-by-witness.md`; `skills/formalizing-specs/references/ladder.md`
**Consistency Checks**: `d=skills/formalizing-specs/references; test $(ls $d/*.md | wc -l) -eq 8 && grep -q 'G14' $d/gates-and-triage.md && grep -q 'gates.py' $d/gates-and-triage.md && grep -qi 'differential' $d/ladder.md` (expected: PASS)
**Consistency Checks**: `for f in skills/formalizing-specs/references/*.md; do [ "$(wc -l < $f)" -le 300 ] || grep -q '^## Contents' $f || exit 1; done` (expected: PASS)
**Commit**: `feat(formalizing-specs): document gates, review by witness and the assurance ladder`
