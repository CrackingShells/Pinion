# Fork-branch check

**Goal**: Eliott installs from the pushed downstream PR branch on GitHub, in Claude Code and Codex, so the remote fork-branch case is observed rather than inferred.
**Pre-conditions**:
- [ ] Eliott approved the `downstream_pr` diff and body, and the coordinator pushed branch `fix/relative-codex-marketplace-sources` to `LittleCoinCoin/mcp-biomodelling-servers` and opened the PR
**Success Gates**:
- ⬜ Claude Code: `claude plugin marketplace add LittleCoinCoin/mcp-biomodelling-servers#fix/relative-codex-marketplace-sources` then `claude plugin install <p>@<market>` for each plugin; `claude plugin list` shows them enabled; output recorded
- ⬜ Codex: `codex plugin marketplace add LittleCoinCoin/mcp-biomodelling-servers --ref fix/relative-codex-marketplace-sources` then `codex plugin add <p>@<market>` for each plugin; installed; output recorded
- ⬜ results written by the coordinator from Eliott's report into `__reports__/marketplace_source_pinning/02-findings_fork_check_v0.md`, and the marketplaces removed from Eliott's hosts afterwards (or kept, if Eliott says so)
**References**: [R08 Downstream PR prep](../../downstream_pr.md) — the branch, its diff and the PR body
**References**: [R01 §Decisions](../../../../../../__reports__/marketplace_source_pinning/01-architecture_both_lanes_v0.md) — why this check is Eliott's, on his own hosts

## Step 1: Install from the pushed branch
**Goal**: The one network observation of the campaign, done by the person who owns the hosts and the fork.
**Implementation Logic**:
1. The coordinator gives Eliott the exact commands above with the real marketplace name, and asks for the output.
2. Eliott runs them on his own Claude Code and Codex. The coordinator records the result, including any failure verbatim, in the findings report.
**Deliverables**: `__reports__/marketplace_source_pinning/02-findings_fork_check_v0.md` (commands, outputs, verdict per host)
**Consistency Checks**: `test -f __reports__/marketplace_source_pinning/02-findings_fork_check_v0.md` (expected: PASS)
**Commit**: `docs(reports): record the fork-branch install check`
