# Relative sources

## Context
Level 1 of `marketplace_sources`. Depends on `live_probe` (the Codex half decision, A or D). `relative_sources` changes the generator and checker for same-repo marketplaces and creates the shared fixture module `evals/conftest.py` that every later test leaf builds on; `live/` runs after it.

## Goal
Same-repo marketplace entries resolve inside the checkout, guarded by G1–G3 seen red.

## Pre-conditions
- [ ] `live_probe` done; `__reports__/marketplace_source_pinning/01-findings_live_probe_v0.md` states the Codex half (A or D)

## Success Gates
- ✅ `relative_sources` merged with `--no-ff`; its verifier's findings closed
- ✅ fast suite passes on the integration branch after the merge

## Status
```mermaid
graph TD
    relative_sources[Relative sibling sources]:::done
    live[Live suite and downstream]:::inprogress
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `relative_sources.md` | 📄 Leaf Task | ✅ Done |
| `live/` | 📁 Directory | 🔄 In Progress |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
| `relative_sources.md` | task/marketplace_sources-relative_sources | 8 | G1-G3, G11 seen red on adadf59 and under M1-M7, M18, M19; G2 and G3 cross-repo rows red by mutation only (gate amended); verifier MERGE AFTER FIXES, six survivors (N1, N3, N5, N11, N18, NC) closed and re-verified MERGE; checker no longer crashes on a non-object Codex source; known gap documented: hub-shaped cross-repo git-subdir in a same-repo marketplace |
