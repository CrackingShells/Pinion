# Close

## Context
Level 4, the last. Depends on everything above being merged. `trial_matrix` and `pinion_dogfood` are trials (live runs recorded in findings, not kept tests); `fork_check` is Eliott's own install from the pushed downstream branch. Each writes its own findings report; the coordinator updates the reports README at level close.

## Goal
Thorough local trials and the one remote fork-branch observation recorded, so the PR to `main` can be proposed.

## Pre-conditions
- [ ] `relative/live/local/local_marketplace.md` merged into `claude/goofy-sanderson-b35566`

## Success Gates
- ✅ `02-findings_trial_matrix_v0.md`, `02-findings_pinion_dogfood_v0.md` and `02-findings_fork_check_v0.md` exist, every row with a verdict and no unexplained mismatch
- ✅ the reports README status reads closed

## Status
```mermaid
graph TD
    trial_matrix[Trial matrix]:::done
    pinion_dogfood[Pinion dogfood]:::done
    fork_check[Fork-branch check]:::done
    review_fixes[Integration review fixes]:::done
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `trial_matrix.md` | 📄 Leaf Task | ✅ Done |
| `pinion_dogfood.md` | 📄 Leaf Task | ✅ Done |
| `fork_check.md` | 📄 Leaf Task | ✅ Done |
| `review_fixes.md` | 📄 Leaf Task | ✅ Done |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|
| A1 | 2026-12-16 | integration review after L4 | `review_fixes.md` | coordinator found `check_plugin.py --spec` fails on a fresh clone of a hub+local repo (gitignored files absent), which would turn Pinion's release drift job red after the dogfood merges; trial matrix D1 found the traps.md repair sentence imprecise. Fixed on each lane's branch point so each stacked PR ships correct |

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
| `pinion_dogfood.md` | task/marketplace_sources-pinion_dogfood | 2 | spawn changed only plugin.spec.json and .gitignore; both paths ignored and untracked; checker ok; claude plugin validate passed; all four plugins installed from pinion-local in both hosts, 16/16 SKILL.md sha256 match; SKILL.md 'Test a checkout' commands worked as written; coordinator regenerated pinion-local in the integration worktree after merge (ignored, checker ok) |
| `trial_matrix.md` | task/marketplace_sources-trial_matrix | 1 | 10 rows, 30/30 pairs, every phase as expected in both hosts; upgrade path: traps.md text worked as written (D1 wording nit); three live-suite coverage gaps noted as optional, not blocking |
| `review_fixes.md` | task/marketplace_sources-trap_wording, task/marketplace_sources-fresh_clone | 2 | D1 wording merged at the lane 1 branch point (9d47eeb), fresh-clone fix at the lane 2 point (close-level-3 commit); history rebuilt with rebase --rebase-merges so each stacked PR ships correct; fresh-clone guard seen red on the merged lane 2 code and under its mutation; fresh clone with Pinion's spec: two notes, ok, rc=0 |
| `fork_check.md` | --- | --- | run by the coordinator at Eliott's request (not on his hosts) after he approved pushing the downstream branch (617f8fc) to his fork; throwaway homes, public HTTPS clone; Claude Code and Codex installed all four plugins from the fork branch, 32/32 files equal to the branch, Claude records gitCommitSha 617f8fc, Codex sources the fork checkout; control on fork main shows Codex sourcing upstream |
