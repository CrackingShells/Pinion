# Build

## Context
Second level of the campaign. It depends on the file contracts and the compiled `clamp` example from the level above, and produces the gate runner and the eight references that the root skill routes to.

## Goal
Build the mechanical part (the gate runner, guarded) and the judgement part (the references) of the skill.

## Pre-conditions
- [ ] `contracts` and `clamp_lean` are done; the spec reviewer's findings on `clamp_lean` are fixed or answered

## Success Gates
- ✅ `uv run --with pytest pytest skills/formalizing-specs/evals -q` passes
- ✅ Each of the eight reference files exists and states the general rule before any use of `clamp`

## Status
```mermaid
graph TD
    gate_runner[Gate runner]:::planned
    references[References]:::planned
    assemble[Assemble]:::planned
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `gate_runner.md` | 📄 Leaf Task | ⬜ Planned |
| `references.md` | 📄 Leaf Task | ⬜ Planned |
| `assemble/` | 📁 Directory | ⬜ Planned |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
