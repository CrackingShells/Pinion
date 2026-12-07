# Listing

## Context
Last level. It depends on the plugin's `displayName`, `description` and category being final in Pinion's `plugin.spec.json`, and produces the marketplace entry in the Nest repository.

## Goal
Prepare the Nest listing on a branch that is held until the Pinion release is on `main`.

## Pre-conditions
- [ ] `registration` is done

## Success Gates
- ✅ `claude plugin validate .` passes in Nest on `feat/list-formalizing-specs`
- ✅ Nest's `main` is unchanged and nothing is pushed

## Status
```mermaid
graph TD
    nest_listing[Nest listing]:::planned
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `nest_listing.md` | 📄 Leaf Task | ⬜ Planned |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
