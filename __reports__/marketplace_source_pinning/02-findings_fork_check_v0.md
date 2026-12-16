# Marketplace source pinning — Findings, fork-branch install check (v0)

Date: 2026-12-16

---
type: findings
topic: marketplace_source_pinning
round: 02
leaf: fork_check (`__roadmap__/marketplace_sources/relative/live/local/close/fork_check.md`)
feeds: R01 §Verification, Eliott's fork-branch install
hosts: Claude Code 2.1.316, codex-cli 0.166.0
---

## Summary

The downstream fix installs from a pushed fork branch on GitHub in both hosts, and every installed
file comes from that branch. A control on the fork's `main`, which still has the 1.1.0 entries,
shows Codex installing from upstream instead.

| Gate | Result |
|------|--------|
| Claude Code adds `LittleCoinCoin/mcp-biomodelling-servers#fix/relative-codex-marketplace-sources` and installs every plugin; `plugin list` shows them enabled | Met: 4 of 4 installed and enabled; each records `gitCommitSha` `617f8fc`, the fork-only branch commit |
| Codex adds the fork with `--ref fix/relative-codex-marketplace-sources` and installs every plugin | Met: 4 of 4 `installed, enabled`; each plugin's source is `plugins/<name>` inside the marketplace checkout, whose HEAD is `617f8fc` |
| Installed trees equal the branch's | Met: 32 of 32 files (4 plugins × 4 files × 2 hosts) byte-identical to the clone at `617f8fc` |
| Marketplaces removed from the hosts afterwards | Met: throwaway homes only, deleted; the real host configs were not touched |

## Who ran it

The leaf assigned the check to Eliott on his own hosts. At his request the coordinator ran it instead,
from his fork on GitHub, in throwaway homes (`CLAUDE_CONFIG_DIR`; `CODEX_HOME` and `HOME`), each
variable echoed and checked non-empty before the host commands. This was the campaign's one
networked install: public HTTPS clones of the fork, no authentication.

## Branch under test

| Item | Value |
|------|-------|
| Repository | `LittleCoinCoin/mcp-biomodelling-servers` (fork of `marcorusc/mcp-biomodelling-servers`) |
| Branch | `fix/relative-codex-marketplace-sources`, pushed 2026-12-16 |
| Commit | `617f8fc` on upstream `main` `d9079ee`; exists only on the fork |
| Change | Codex entries `git-subdir` + upstream URL → `{"source": "local", "path": "./plugins/<name>"}`; `scripts/check_release.py` expects the new shape |
| PR | not opened yet; draft reviewed by Eliott |

## Claude Code

| Step | Observed |
|------|----------|
| `claude plugin marketplace add 'LittleCoinCoin/mcp-biomodelling-servers#fix/relative-codex-marketplace-sources'` | `✔ Successfully added marketplace: marcorusc`; recorded source `{"source": "github", "repo": "LittleCoinCoin/mcp-biomodelling-servers", "ref": "fix/relative-codex-marketplace-sources"}` |
| `claude plugin install <p>@marcorusc` × 4 | `✔ Successfully installed` for neko, maboss, physicell, biomass |
| `claude plugin list` | all four `✔ enabled` |

| Plugin | Version | `gitCommitSha` | Files | Differing from the branch |
|--------|---------|----------------|------:|---------------------------|
| neko | 2.5.2 | `617f8fc` | 4 | none |
| maboss | 2.5.2 | `617f8fc` | 4 | none |
| physicell | 2.5.2 | `617f8fc` | 4 | none |
| biomass | 2.5.2 | `617f8fc` | 4 | none |

Claude Code's marketplace was already relative upstream, so this half confirms the branch add form
works; the recorded commit shows the bytes came from the fork branch.

## Codex

| Step | Observed |
|------|----------|
| `codex plugin marketplace add LittleCoinCoin/mcp-biomodelling-servers --ref fix/relative-codex-marketplace-sources` | ``Added marketplace `marcorusc` from https://github.com/LittleCoinCoin/mcp-biomodelling-servers.git#fix/relative-codex-marketplace-sources``; config records `source_type = "git"`, the fork URL and the ref |
| marketplace checkout HEAD | `617f8fc` |
| `codex plugin add <p>@marcorusc` × 4 | `Installed plugin root: <home>/plugins/cache/marcorusc/<p>/2.5.2` for each |
| `codex plugin list` | each `installed, enabled`, source `<marketplace checkout>/plugins/<p>` |

| Plugin | Version | Source listed by Codex | Files | Differing from the branch |
|--------|---------|------------------------|------:|---------------------------|
| neko | 2.5.2 | fork checkout `plugins/neko` | 4 | none |
| maboss | 2.5.2 | fork checkout `plugins/maboss` | 4 | none |
| physicell | 2.5.2 | fork checkout `plugins/physicell` | 4 | none |
| biomass | 2.5.2 | fork checkout `plugins/biomass` | 4 | none |

## Control: the fork's `main` (1.1.0 entries)

| Step | Observed |
|------|----------|
| `codex plugin marketplace add LittleCoinCoin/mcp-biomodelling-servers` (no ref) | checkout HEAD `408935c` (fork `main`) |
| neko entry in that marketplace | `{"source": "git-subdir", "url": "https://github.com/marcorusc/mcp-biomodelling-servers.git", "path": "./plugins/neko"}` |
| `codex plugin add neko@marcorusc`, then `plugin list` | source `https://github.com/marcorusc/mcp-biomodelling-servers.git, path plugins/neko`: upstream, although the fork was added |

This is the defect the campaign set out to fix, observed remotely: with the 1.1.0 shape, adding a
fork installs upstream's plugin; with the fix, the fork's branch installs itself.

## Real host configs

| File | Fixture matches | mtime |
|------|-----------------|-------|
| `~/.claude/plugins/known_marketplaces.json` | 0 | rewritten by Claude Code's own auto-update during the day; not evidence |
| `~/.claude/plugins/installed_plugins.json` | 0 | — |
| `~/.codex/config.toml` | 4 lines `[plugins."<p>@marcorusc"]`, Eliott's own earlier installs | 1794041698 (2026-11-07), unchanged all campaign |

## Cleanup

Throwaway homes `fc/claude`, `fc/codex`, `fc/codex_main` under the session scratchpad (9.4 MB)
deleted after the check. The fork branch stays: it is the head of the downstream PR.
