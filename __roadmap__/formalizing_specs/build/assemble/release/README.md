# Release

## Context
Fourth level. The skill is complete; this level makes it installable and releasable on a 0.x line, has it reviewed as a whole, and plans its behavioural study on a branch of its own. The three leaves touch different files and can proceed in any order.

## Goal
Register the plugin, set up 0.x releases, review the whole skill against the reports, and write the Candler study's analysis plan.

## Pre-conditions
- [ ] `root_skill` is done

## Success Gates
- ✅ `uv run skills/spawning-agent-plugins/scripts/check_plugin.py --root . --spec plugin.spec.json` passes and `git status --porcelain plugins/` is empty after re-assembly
- ✅ The baseline tag `formalizing-specs@0.0.0` exists on `origin`
- ✅ The consistency reviewer's findings are fixed or answered
- ✅ `studies/formalizing-specs/analysis-plan.md` exists on `study/formalizing-specs-candler` and not on the integration branch

## Gotchas
- The study branch is never merged. Nothing of the study is built or run before Candler v0.22.0.

## Status
```mermaid
graph TD
    registration[Registration and 0.x release config]:::planned
    consistency_review[Consistency review]:::planned
    study_plan[Candler study plan]:::planned
    listing[Listing]:::planned
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `registration.md` | 📄 Leaf Task | ⬜ Planned |
| `consistency_review.md` | 📄 Leaf Task | ⬜ Planned |
| `study_plan.md` | 📄 Leaf Task | ⬜ Planned |
| `listing/` | 📁 Directory | ⬜ Planned |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
