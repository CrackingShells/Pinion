# Local dev marketplace

## Context
Level 3. Depends on `relative_sources` (source builders) and `live_suite` (`evals/test_live_install.py` and its fixtures, which this level extends with G10). `local_marketplace` adds the opt-in `marketplace.local` key for hub mode. `close/` runs after it.

## Goal
Hub-mode repos can opt into a gitignored `<name>-local` marketplace pair that installs the checkout in each host, guarded by G4–G8 and G10.

## Pre-conditions
- [ ] `relative/live/live_suite.md` merged into `claude/goofy-sanderson-b35566`

## Success Gates
- ✅ `local_marketplace` merged with `--no-ff`; its verifier's findings closed
- ✅ coordinator's integration review: lane 2 reuses `_claude_source`/`_codex_source` and `build_*_marketplace`; one git wrapper; checker's hub-mode and same-repo rules consistent

## Status
```mermaid
graph TD
    local_marketplace[Opt-in local marketplace]:::done
    close[Close]:::inprogress
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `local_marketplace.md` | 📄 Leaf Task | ✅ Done |
| `close/` | 📁 Directory | 🔄 In Progress |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
| `local_marketplace.md` | task/marketplace_sources-local_marketplace | 8 | G4-G8, G10 seen red on adadf59 (new-behavior rows) and under M8-M17 plus invented X/G mutations; verifier pass 1 MERGE AFTER FIXES (F1 fail-open without git, F2 later negation, F3 --force untested), pass 2 MERGE AFTER FIXES (R1 GIT_DIR env, R2 worktree row, S1 post-write check unexercised, S2 non-UTF-8), all closed with rows seen red; M13 reworded (git anchors any pattern with '/'); without --spec the checker recognises a tracked local marketplace by its -local name only (documented); coordinator re-checked R1 by hand and ran fast 57+6 skipped, live 63, live on adadf59 6 failed, Pinion ok and dry-run nothing to do after merge |
