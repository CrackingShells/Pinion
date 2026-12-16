# marketplace_source_pinning reports

`spawn` writes sibling plugins' marketplace sources as `git-subdir` + the spec's repository URL. That pins
every install to the upstream default branch and breaks installs from a fork, a branch or a local checkout.
Found while packaging `marcorusc/mcp-biomodelling-servers` (PR marcorusc/mcp-biomodelling-servers#10).

## Round 00 (2026-10-09)

| Report | Covers | Latest |
|:-------|:-------|:------:|
| [00-observation_git_subdir_pins_installs_v0.md](00-observation_git_subdir_pins_installs_v0.md) | The defect, the install evidence across Claude Code, Codex and VS Code, and the location map | ✓ |
| [00-architecture_relative_marketplace_sources_v0.md](00-architecture_relative_marketplace_sources_v0.md) | Fix: relative sources in both marketplaces, checker advisory, trap entry; gate G1 for Codex | ✓ |
| [00-test_definition_marketplace_sources_v0.md](00-test_definition_marketplace_sources_v0.md) | 5 regression tests and a 3-host live install matrix | ✓ |

## Round 01 (2026-12-16)

| Report | Covers | Latest |
|:-------|:-------|:------:|
| [01-architecture_both_lanes_v0.md](01-architecture_both_lanes_v0.md) | Approved plan for both lanes: relative sibling sources (same-repo mode) and an opt-in gitignored local marketplace (hub mode); probes P1–P8, guards G1–G10, trials, code-health gates, execution model | ✓ |
| [01-findings_live_probe_v0.md](01-findings_live_probe_v0.md) | Live probe P1–P8 on Codex 0.166.0 and Claude Code 2.1.316 in throwaway homes: Codex half decided (A), no offline branch form on either host, offline `git-subdir` red baseline reproducible, installed-tree paths | ✓ |

Round 01 supersedes round 00's architecture and test definition where they differ.

## Status

- In progress. Campaign roadmap: [`__roadmap__/marketplace_sources/`](../../__roadmap__/marketplace_sources/README.md).
- Next step: leaf `relative_sources`. Probes P1–P8 are answered in `01-findings_live_probe_v0.md` (Codex half: A).
- Tracked by the macOS reminder `id: skills-spawning-plugins-marketplace-source-pinning` (list *Agent Skills*).
