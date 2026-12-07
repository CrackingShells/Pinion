# formalizing-specs v0.1.0

## Context
Builds the first version of the `formalizing-specs` skill from the round-00 architecture reports. One author writes every file on `worktree-formal-spec-driven-dev`, one commit per step; subagents are used only as reviewers and for the Candler study groundwork. This level fixes the file contracts and the compiled example that everything below depends on.

## Reference Documents
- [R01 Workflow](../../__reports__/formal_spec_driven_dev/00-workflow_architecture_v0.md) — the loop, roles, assurance ladder, bug triage
- [R02 Intent form](../../__reports__/formal_spec_driven_dev/00-intent_form_architecture_v0.md) — nine questions, line and decision schemas, invariants F1–F8
- [R03 Spec layer and gates](../../__reports__/formal_spec_driven_dev/00-spec_layer_and_gates_architecture_v0.md) — spec shape, completeness, gates G1–G17, foundations S1–S4
- [R04 Skill packaging](../../__reports__/formal_spec_driven_dev/00-skill_packaging_architecture_v0.md) — skill structure, procedure, non-negotiables, status marking P1–P4
- [R05 Positioning](../../__reports__/formal_spec_driven_dev/00-positioning_v0.md) — how the approach differs from Cedar; reuse and build

## Goal
Ship `skills/formalizing-specs` at 0.1.0 (alpha): procedure, references, a compiled `clamp` example presented as one example, and a gate runner for G1, G2, G5, G6, G11 and G14.

## Pre-conditions
- [ ] On branch `worktree-formal-spec-driven-dev` in its worktree; every command runs from the worktree root
- [ ] `lean --version` reports 4.36.0 and `uv --version` works; Lean code uses core only (no Mathlib, no download)
- [ ] R01 to R05 read

## Success Gates
- ✅ `uv run skills/formalizing-specs/scripts/gates.py check skills/formalizing-specs/assets/clamp` reports every gate passed
- ✅ `uv run --with pytest pytest skills/formalizing-specs/evals -q` passes
- ✅ `uv run skills/spawning-agent-plugins/scripts/check_plugin.py --root . --spec plugin.spec.json` passes
- ✅ No `.lake/` directory or scratch file is left in the tree; `git status` is clean

## Gotchas
- `lake build` creates `.lake/` inside the example. It is ignored by git and must be deleted when a step is done, and it must never reach the packaged skill or the assembled plugin.
- A rule's status (`argued` or `tested`) sits in the reference tables. Nothing at the top of the skill casts doubt on it; the alpha notice lives in "Reporting problems".
- `clamp` is an example. No file calls it the reference or the template.

## Status
```mermaid
graph TD
    contracts[Contracts and clamp form files]:::planned
    clamp_lean[Clamp Lean example]:::planned
    build[Build]:::planned
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `contracts.md` | 📄 Leaf Task | ⬜ Planned |
| `clamp_lean.md` | 📄 Leaf Task | ⬜ Planned |
| `build/` | 📁 Directory | ⬜ Planned |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
