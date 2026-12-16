# Marketplace source pinning — Findings, Pinion dogfood of the local marketplace (v0)

Date: 2026-12-16

---
type: findings
topic: marketplace_source_pinning
round: 02
leaf: pinion_dogfood (`__roadmap__/marketplace_sources/relative/live/local/close/pinion_dogfood.md`)
feeds: R01 §Verification, Dogfooded Pinion
hosts: codex-cli 0.166.0, 2.1.316 (Claude Code)
---

## Summary

| Gate | Result |
|------|--------|
| `marketplace` is `{"hub": "https://github.com/CrackingShells/Nest", "local": true}`; after `spawn`, `git status --porcelain` lists only the spec and `.gitignore` | Met: ` M .gitignore`, ` M plugin.spec.json` |
| `git check-ignore -v` names a `.gitignore` line for both files; `git ls-files` prints nothing | Met: lines 15 and 16; no tracked file |
| Checker prints `ok`; `claude plugin validate .` recorded | Met: `ok: plugin structure is consistent`; `✔ Validation passed` |
| Both hosts add the worktree root and install four plugins from `pinion-local`; installed `SKILL.md` sha256 equals the worktree's | Met: 8 of 8 installs, 8 of 8 hashes equal |
| Real host configs untouched; throwaway homes deleted | Met: no fixture name or path in the three files; `pd_scratch` homes deleted |
| Documented commands work as written | Yes: no mismatch found in "Test a checkout" |

## Environment

Throwaway homes under the session scratchpad `pd_scratch/`: Claude Code with `CLAUDE_CONFIG_DIR=<pd_scratch>/claude`; Codex with `CODEX_HOME=<pd_scratch>/codex HOME=<pd_scratch>/home`. Each variable was echoed before the host commands and the run aborted on an empty one. No network, auth or login was needed. Commands ran from the worktree root, as "Test a checkout" says.

## Findings

### Spec change and generator output

`plugin.spec.json` gained one line, `"local": true`, in `marketplace`. `spawn_plugin.py --root . spawn --spec plugin.spec.json` printed:

```
wrote   .claude-plugin/marketplace.json
wrote   .agents/plugins/marketplace.json
merged  .gitignore
```

`.gitignore` gained a three-line block as written by `spawn`:

```
# spawning-agent-plugins: local dev marketplace (hub mode)
/.claude-plugin/marketplace.json
/.agents/plugins/marketplace.json
```

No committed manifest changed: the generator rewrote nothing under `plugins/`. Both generated files are named `pinion-local`, list the four siblings, and use relative sources (`"./plugins/<name>"` for Claude; `{"source":"local","path":"./plugins/<name>"}` for Codex, with `category` "Developer Tools").

### Git state

| Check | Output |
|-------|--------|
| `git status --porcelain` after spawn | ` M .gitignore`, ` M plugin.spec.json` |
| `git check-ignore -v .claude-plugin/marketplace.json` | `.gitignore:15:/.claude-plugin/marketplace.json` |
| `git check-ignore -v .agents/plugins/marketplace.json` | `.gitignore:16:/.agents/plugins/marketplace.json` |
| `git ls-files` on both paths | empty |
| `git status --porcelain` after both live trials | empty (after the commit) |

### Checker and validator

| Command | Output |
|---------|--------|
| `check_plugin.py --root . --spec plugin.spec.json` | `ok: plugin structure is consistent` (exit 0) |
| `claude plugin validate .` | `Validating marketplace manifest: <worktree>/.claude-plugin/marketplace.json` then `✔ Validation passed` (exit 0), as probe P8 predicted |

### Live installs

Commands as in SKILL.md: `claude plugin marketplace add ./` then `claude plugin install <plugin>@pinion-local`; `codex plugin marketplace add ./` then `codex plugin add <plugin>@pinion-local`. Both `marketplace add` calls registered `pinion-local` from the worktree root. Installed tree: `<home>/plugins/cache/pinion-local/<plugin>/<version>/` on both hosts (probe P5). Hashes are sha256 of `skills/<plugin>/SKILL.md` in the installed tree, compared with the worktree's `plugins/<plugin>/skills/<plugin>/SKILL.md` and with its source `skills/<plugin>/SKILL.md`; both worktree copies are identical.

| Host | Plugin | Version | Installed `SKILL.md` sha256 (first 16) | Equal to worktree |
|------|--------|---------|-----------------------------------------|-------------------|
| Claude Code | spawning-agent-plugins | 1.1.0 | `1fa74f1a748499f5` | yes |
| Claude Code | waiting-on-processes | 1.1.0 | `53b09cfb9335e3b3` | yes |
| Claude Code | designing-tests | 1.1.0 | `e1e6f6d47c644bc5` | yes |
| Claude Code | formalizing-specs | 0.1.0 | `3086249aaeec7c11` | yes |
| Codex | spawning-agent-plugins | 1.1.0 | `1fa74f1a748499f5` | yes |
| Codex | waiting-on-processes | 1.1.0 | `53b09cfb9335e3b3` | yes |
| Codex | designing-tests | 1.1.0 | `e1e6f6d47c644bc5` | yes |
| Codex | formalizing-specs | 0.1.0 | `3086249aaeec7c11` | yes |

The comparison ran on full 64-hex digests by script and printed `True` for all 16 comparisons (8 installs x 2 worktree copies). Codex `plugin list` showed all four as `installed, enabled` with the worktree path as source.

### Documentation check

Every command in "Test a checkout" ran as written. Null result: no mismatch, no workaround. Two statements were not re-probed here (they rest on probes P7 and P8): that opening the repository shows nothing before `marketplace add ./`; and the `-local` validate result, which this run did reproduce.

## Real configs

Grep of `~/.claude/plugins/known_marketplaces.json`, `~/.claude/plugins/installed_plugins.json` and `~/.codex/config.toml` for `pinion-local`, `pd_scratch`, `pinion_dogfood` and the session id: no match. The hosts' real configs hold Nest's `cracking-shells` marketplace, which is expected and untouched.

| File | mtime before | mtime after |
|------|--------------|-------------|
| `~/.claude/plugins/known_marketplaces.json` | 1797400680 | 1797400680 |
| `~/.claude/plugins/installed_plugins.json` | 1797388626 | 1797388626 |
| `~/.codex/config.toml` | 1794041698 | 1794041698 |

## Cleanup ledger

- Marketplace `pinion-local` removed with each host's own `marketplace remove` in its throwaway home.
- `pd_scratch/{claude,codex,home}` deleted; the scratch dir itself (one mtime note and one commit message file) is removed at the end of the run.
- The generated `.claude-plugin/marketplace.json` and `.agents/plugins/marketplace.json` stay in the worktree. They are gitignored, regenerated by every `spawn`, and let a maintainer run `marketplace add ./` at once. They are not committed.
