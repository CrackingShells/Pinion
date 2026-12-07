# Assemble

## Context
Third level. It depends on the gate runner's command line and on the references existing under their final names, and produces the entry point an agent loads first.

## Goal
Write `SKILL.md` so that it routes to every reference and names the runner's commands exactly as they work.

## Pre-conditions
- [ ] `gate_runner` and `references` are done; the runner reviewer's findings are fixed or answered

## Success Gates
- ✅ `uv run tools/quick_validate.py skills/formalizing-specs` passes
- ✅ Every file under `skills/formalizing-specs/references/` is linked from `SKILL.md`

## Status
```mermaid
graph TD
    root_skill[Root skill]:::planned
    release[Release]:::planned
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `root_skill.md` | 📄 Leaf Task | ⬜ Planned |
| `release/` | 📁 Directory | ⬜ Planned |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
