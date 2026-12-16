# marketplace_sources

## Context
`spawning-agent-plugins` 1.1.0 writes every `plugins[]` sibling's marketplace source as `git-subdir` + the spec's `repository`, which pins installs from a fork, a branch or a local checkout to upstream's default branch (failure before merge, upstream's copy silently after). Hub-mode repos (all of CrackingShells) have the opposite gap: no way to install a checkout at all, since Nest follows each repo's default branch. This campaign fixes both in Pinion's `skills/spawning-agent-plugins/`, dogfoods lane 2 on Pinion, and prepares the downstream PR for `mcp-biomodelling-servers`. It produces generator and checker changes, guards G1–G10, findings reports, and one PR to `main` (released by CI as spawning-agent-plugins 1.2.0).

## Reference Documents
- [R01 Architecture, both lanes](../../__reports__/marketplace_source_pinning/01-architecture_both_lanes_v0.md) — the approved plan: lane designs, probes P1–P8, guards G1–G10 with their mutations, trials, code-health gates, execution model. Wins over any leaf prose.
- [R02 Observation](../../__reports__/marketplace_source_pinning/00-observation_git_subdir_pins_installs_v0.md) — the defect, downstream evidence, location map
- [R03 Round 00 architecture](../../__reports__/marketplace_source_pinning/00-architecture_relative_marketplace_sources_v0.md) — first design; superseded by R01 where they differ
- [R04 designing-tests](../../skills/designing-tests/SKILL.md) — roles (guard, confirm, probe), the mutation check, false-safety catalog; every test in this campaign follows it
- [R05 Skill under change](../../skills/spawning-agent-plugins/SKILL.md) — the generator's own documentation and verify procedure

## Goal
Same-repo marketplaces install the checkout they were added from, and hub-mode repos can opt into a gitignored `<name>-local` marketplace, both proven by guards seen red and by live installs in throwaway homes, before anything reaches `origin`.

## Pre-conditions
- [x] R01 approved by Eliott (2026-12-16)
- [x] Environment measured in this worktree: `uv run --with pytest pytest skills/spawning-agent-plugins/evals -q` imports `spawn_plugin`/`check_plugin` from this tree; with `COLGREP_MCP_ROOT=/Users/hacker/Documents/src/CrackingShells/colgrep-mcp` the existing `test_regeneration` passes (1 passed); without it, it skips
- [x] `codex --version` → `codex-cli 0.166.0`; `claude --version` → `2.1.316 (Claude Code)`

## Success Gates
- ✅ `COLGREP_MCP_ROOT=/Users/hacker/Documents/src/CrackingShells/colgrep-mcp uv run --with pytest pytest skills/spawning-agent-plugins/evals -q` passes, and `SPAWN_LIVE=1` added to it passes too
- ✅ `uv run --with pytest pytest skills/spawning-agent-plugins/evals -q -m confirm --collect-only` selects no test
- ✅ Every guard G1–G10 has its seen-red output quoted in its leaf's Progress note (on `adadf59` scripts and under its named mutations), and both verifiers' independent mutation runs are recorded
- ✅ `__reports__/marketplace_source_pinning/` holds the `01-findings` (probe), `02-findings` (trial matrix, dogfood, fork check) reports, and its README status reads closed
- ✅ `uv run skills/spawning-agent-plugins/scripts/check_plugin.py --root . --spec plugin.spec.json` prints `ok`, and `git ls-files .claude-plugin/marketplace.json .agents/plugins/marketplace.json` prints nothing
- ✅ `git worktree list` shows no `task/marketplace_sources-*` worktree, and `git branch --list 'task/marketplace_sources-*'` prints nothing
- ✅ Nothing pushed to `origin` before Eliott approves the PR to `main`

## Gotchas
- Work only in this worktree, branch `claude/goofy-sanderson-b35566`, based on `origin/main` `adadf59`. The local `main` checkout of Pinion is 29 commits behind: never base anything on it.
- The pre-commit hook is not active in worktrees (`core.hooksPath` unset; it is shared git config, leave it). Before every commit that touches `skills/spawning-agent-plugins/`, run `uv run tools/assemble_plugin.py spawning-agent-plugins` and include the `plugins/spawning-agent-plugins/` changes in the same commit.
- Never hand-edit `skills/spawning-agent-plugins/CHANGELOG.md` or `package.json`'s version: semantic-release writes both from commit types on `main`.
- Pre-fix code for seen-red runs: export it once with `git show adadf59:skills/spawning-agent-plugins/scripts/spawn_plugin.py` (and `check_plugin.py`) into a scratch dir and point `SPAWN_SCRIPTS_DIR` at it (the switch lives in `evals/conftest.py`). Never use `git stash`.
- Every host command runs with `CLAUDE_CONFIG_DIR`, `CODEX_HOME` and `HOME` set to throwaway dirs. Never touch the real `~/.claude` or `~/.codex`; record their marketplace files' mtimes before and after any live work.
- No network except the read-only clone in `downstream_pr` and Eliott's `fork_check`. No push, no PR, no release, no auto-memory writes.
- Codex half: `01-findings` decides A (`{"source":"local","path":"./<dir>"}`) or D (Codex keeps `git-subdir`). Every later leaf reads that answer before starting; under D, `downstream_pr` is blocked.
- Code health is a gate, not a wish: one source builder per ecosystem, one git wrapper (in `check_plugin.py`), one shared fixture module (`evals/conftest.py`), no dead code, and no leftovers (scratch repos, throwaway homes, probe scripts, debug prints) at report time.
- Verified leaves (adversarial verifier dispatched): `relative_sources`, `local_marketplace`. All others merge on the implementer's report plus a findings read.
- Real-config check, amended after L2: Claude Code's own marketplace auto-update rewrites `~/.claude/plugins/known_marketplaces.json` (observed 14:26:05, `lastUpdated` on auto-updating GitHub marketplaces), so its mtime is not evidence. The check is now: neither `~/.claude/plugins/known_marketplaces.json`, `~/.claude/plugins/installed_plugins.json` nor `~/.codex/config.toml` names any fixture marketplace, plugin or temp path (grep), plus the mtimes for the record.
- Amended 2026-12-16 after `live_probe` (coordinator, on the probe's spec defect 1): guard G11, "a generated Claude marketplace always has an `owner`, and the checker reports one without it", joins R01's guard table as `relative_sources` step 4 (mutations M18, M19). Every fixture spec sets `author`. The CLI takes `--root` before the subcommand: `spawn_plugin.py --root <dir> spawn --spec <file>`.

## Status
```mermaid
graph TD
    live_probe[Live probe P1-P8]:::done
    relative[Relative sources]:::inprogress
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `live_probe.md` | 📄 Leaf Task | ✅ Done |
| `relative/` | 📁 Directory | 🔄 In Progress |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
| `live_probe.md` | task/marketplace_sources-live_probe | 1 | P1–P8 answered in 01-findings_live_probe_v0.md; Codex half A; G9 limited to local-path adds (P2/P3 refused); offline red baseline via file:// upstream (P4); spec defects: fixture needs `author` (owner-less Claude marketplace refused), `--root` precedes `spawn` |
