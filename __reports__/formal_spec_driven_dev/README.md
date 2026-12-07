# Formal-spec-driven development — reports

## Round 00 (2026-12-07)

Architecture set for the candidate skill. All four are the latest versions.

| Report | Covers |
|---|---|
| [00-workflow_architecture_v0.md](00-workflow_architecture_v0.md) | The loop as a state machine, roles, the assurance ladder, bug triage |
| [00-intent_form_architecture_v0.md](00-intent_form_architecture_v0.md) | The nine questions, origin marking, decision log, controlled language |
| [00-spec_layer_and_gates_architecture_v0.md](00-spec_layer_and_gates_architecture_v0.md) | Spec shape in Lean, existence and uniqueness, completeness, gate catalog |
| [00-skill_packaging_architecture_v0.md](00-skill_packaging_architecture_v0.md) | Skill structure, status marking, composition with existing skills, open decisions |

Positioning note: [00-positioning_v0.md](00-positioning_v0.md) (how the approach differs
from AWS Cedar, what to reuse and what to build).

## Status

- The reports record decisions argued from discussion. They are not revised here; where the
  skill departs from them, the skill is current.
- The skill exists: `skills/formalizing-specs`, first release 0.1.0 (alpha). Its `clamp`
  example compiles, and its gate runner covers G1, G2, G5, G6, G11 and G14. The Lean sketches
  inside the reports themselves were not compiled.
- Of the five open decisions in the skill packaging report, the name is settled
  (`formalizing-specs`); the loop host, the trial's folder, the question grid and the
  controlled-language tool remain open.
- The work plan is in `__roadmap__/formalizing_specs/`.
- Next steps: a trial on the profiler core, and the Candler study of the skill (its analysis
  plan is on branch `study/formalizing-specs-candler`, not merged; nothing is run before
  Candler v0.22.0).
