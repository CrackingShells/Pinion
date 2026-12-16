# Live suite and downstream

## Context
Level 2. Depends on `relative_sources` (lane 1 code and `evals/conftest.py`). `live_suite` adds the opt-in live guard G9 and its host fixtures; `downstream_pr` prepares the `mcp-biomodelling-servers` fix in a scratch clone. They share no files. `local/` runs after both.

## Goal
Host behavior observed by a kept live guard, and the downstream fix ready for Eliott's review.

## Pre-conditions
- [ ] `relative/relative_sources.md` merged into `claude/goofy-sanderson-b35566`

## Success Gates
- ✅ `live_suite` merged; `SPAWN_LIVE=1` suite green on the integration branch and red on `adadf59` scripts (coordinator's integration review)
- ✅ `downstream_pr` branch prepared and validated in its scratch clone, not pushed; or the leaf is `blocked` under Codex half D

## Status
```mermaid
graph TD
    live_suite[Live install suite]:::done
    local[Local dev marketplace]:::inprogress
    downstream_pr[Downstream PR prep]:::done
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `live_suite.md` | 📄 Leaf Task | ✅ Done |
| `local/` | 📁 Directory | 🔄 In Progress |
| `downstream_pr.md` | 📄 Leaf Task | ✅ Done |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
| `live_suite.md` | task/marketplace_sources-live_suite | 1 | G9 green live (26 passed), red on adadf59 export and under M1 (both hosts install the file:// upstream's sentinels); skips cleanly without SPAWN_LIVE or a CLI; host() refuses homes outside tmp_path; coordinator re-ran live and pre-fix on the integration branch after merge |
| `downstream_pr.md` | --- | --- | prepared in a scratch clone of the fork, branch fix/relative-codex-marketplace-sources (617f8fc), not pushed: Codex entries to local sources plus their scripts/check_release.py guard, which asserted the old shape (spec defect, would have failed their next release); checker ok, all four plugins install through Codex with matching plugin.json sha256, two through Claude; push and PR await Eliott's OK |
