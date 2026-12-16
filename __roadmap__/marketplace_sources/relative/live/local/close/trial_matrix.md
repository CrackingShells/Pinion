# Trial matrix

**Goal**: Run the pairwise live trial matrix and the upgrade-path trial on the integration branch, in throwaway homes, and record every row, nulls included, in a findings report.
**Pre-conditions**:
- [ ] `local_marketplace` merged into `claude/goofy-sanderson-b35566`
- [ ] adadf59 scripts exported to a scratch dir (for the 1.1.0-spawned repo and the pre-fix rows)
**Success Gates**:
- ⬜ `__reports__/marketplace_source_pinning/02-findings_trial_matrix_v0.md` has one row per trial: mode, host, layout, state, commands, expected, observed, verdict; host versions in its header
- ⬜ the report includes a pair-coverage table showing every pair of factor values (mode, host, layout, state) covered by at least one row
- ⬜ upgrade-path trial recorded: a same-repo two-sibling repo spawned by the adadf59 scripts gets, from the integration branch's checker, exit 0 with the pinning note; the repair text of `traps.md#marketplace-source-pinning`, quoted and applied exactly as written, then gives exit 0 with no note and a live install returning the checkout's sentinel in both hosts
- ⬜ every row whose observed result differs from expected has a root cause and either a fix leaf (Amendment Log) or a stated reason it does not block; no row is dropped
- ⬜ mtimes of the real `~/.claude/plugins/known_marketplaces.json` and `~/.codex/config.toml` unchanged (quoted); throwaway homes and scratch repos deleted and listed; `git status --porcelain` lists only the report
**References**: [R01 §Roadmap sketch, Trial matrix](../../../../../../__reports__/marketplace_source_pinning/01-architecture_both_lanes_v0.md) — the factors and the pairwise rule
**References**: [R06 Probe findings](../../../../../../__reports__/marketplace_source_pinning/01-findings_live_probe_v0.md) — accepted add-from forms and installed-tree paths
**References**: [R07 Live suite fixtures](../../../../../../skills/spawning-agent-plugins/evals/conftest.py) — reuse `sentinel_checkout`, `throwaway_homes`, `host`, `installed_token` from a scratch driver instead of re-implementing them

## Step 1: Run the matrix and the upgrade path
**Goal**: Every pair of factor values observed through the real hosts, recorded honestly.
**Implementation Logic**:
These are trials (confirm role, outside the suite): the driver script lives in the scratchpad and is deleted; only the report is committed.
1. Factors: mode {same-repo, hub+local}; host {Claude Code, Codex}; layout {root, siblings, siblings + dev}; state {fresh spawn, 1.1.0-spawned then repaired}. Added-from is always a local path: `01-findings` P2/P3 found neither host accepts an offline git-branch add, and the remote branch case is `fork_check`'s. Build a pairwise row set (every pair of values at least once; add a full combination only for a named risk) and write it into the report before running.
2. For each row: build the checkout with sentinels, add it in fresh throwaway homes, install every plugin, read each installed token, compare. Pre-fix rows (adadf59 scripts) record the documented failure as their expected result.
3. Upgrade path as in the gate. Write the report, delete the driver and every scratch dir.
**Deliverables**: `__reports__/marketplace_source_pinning/02-findings_trial_matrix_v0.md` (row table, pair-coverage table, upgrade-path trial, cleanup ledger)
**Consistency Checks**: `grep -c '^| ' __reports__/marketplace_source_pinning/02-findings_trial_matrix_v0.md` prints a number greater than 0 and `grep -ci 'upgrade path' __reports__/marketplace_source_pinning/02-findings_trial_matrix_v0.md` prints a number greater than 0 (expected: PASS)
**Commit**: `docs(reports): record the live trial matrix for marketplace sources`
